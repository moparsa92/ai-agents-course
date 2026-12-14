# C2.1 Tools: how a model asks for an action

## In plain words

A language model cannot open a file, run code or send an e-mail. It can only write text. A **tool** is a deal between the model and your program. You describe a function to the model (its name, what it does, what arguments it takes). When the model wants that function run, it writes a short structured request instead of an answer. Your program reads the request, runs the real function, and sends the result back as more text.

So a "tool call" is just text in an agreed format. Everything that actually happens in the world happens in your code. Keep this in mind for the whole course, because it explains almost every bug you will meet: the model can ask for the wrong thing, ask in the wrong format, or misread what came back, and your code is the only thing standing between that text and your files.

![The agent loop](../figures/agent-loop.png)

*The loop you will build in this course. Steps 3 to 8 are ordinary Python. Lesson C2.2 walks through all eight.*

## How it works inside

### What the model actually sees

In Course B5 you saw that a tool-calling model was trained on conversations where a special block meant "call a function". Here is the real text that Qwen2.5-3B-Instruct receives when we give it one tool, `list_dir`, and one turn of history. This is printed by the model's own chat template (`tokenizer.apply_chat_template`), not written by hand:

```text
<|im_start|>system
You are a careful research assistant.

# Tools

You may call one or more functions to assist with the user query.

You are provided with function signatures within <tools></tools> XML tags:
<tools>
{"type": "function", "function": {"name": "list_dir", "description": "List the files and folders at a path inside the dataset, with file sizes in bytes.", "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "folder relative to the dataset root, for example \"sub-001/eeg\" (default: '.')"}}, "required": []}}}
</tools>

For each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:
<tool_call>
{"name": <function-name>, "arguments": <args-json-object>}
</tool_call><|im_end|>
<|im_start|>user
What is in the dataset?<|im_end|>
<|im_start|>assistant
<tool_call>
{"name": "list_dir", "arguments": {"path": "."}}
</tool_call><|im_end|>
<|im_start|>user
<tool_response>
README  (1455 bytes)
</tool_response><|im_end|>
<|im_start|>assistant
```

Four things to notice:

1. **The tool description is part of the prompt.** It costs tokens on every call (this short example is already 241 tokens) and the model reads it the way it reads anything else. A vague description gives vague calls.
2. **The call is plain JSON inside tags.** Nothing forces the model to produce valid JSON. Small models sometimes don't (you saw this in B6, where the model wrote `"duration_sec": 865 / 60`).
3. **The result comes back as a user turn** wrapped in `<tool_response>`. The model has no way to tell a real result from text that only looks like one. That is why `mini_agent.py` cuts the model's output after the last `</tool_call>`: a model that keeps writing will happily invent its own tool response.
4. **The last line is an open assistant turn.** The model now continues, either with another call or with an answer.

Claude, GPT and Gemini do the same thing on their servers. You never see their template, but the idea is identical: your tool list is turned into text, the model writes a call, the provider parses it and hands it to you as a structured object.

### The three parts of a tool

| Part | What it is | Who reads it | What goes wrong |
|---|---|---|---|
| **Name** | `read_text` | the model, your dispatcher | two tools with similar names get mixed up |
| **Description** | one or two sentences | only the model | the model doesn't know *when* to use the tool, or what the result means |
| **Input schema** | JSON Schema for the arguments | the model, and your validator | missing or badly typed arguments; invented argument names |

A fourth part is not in the schema but matters as much: the **result**. What your function returns is the only thing the model learns from the action. Lesson C2.3 shows that changing one line of a result changed what a model did next.

### Building the schema from a Python function

Writing JSON Schema by hand is tedious and drifts out of sync with the code. `mini_agent.py` builds it from type hints and the docstring, which is what most frameworks do too (LangChain's `@tool`, the OpenAI Agents SDK's `@function_tool`, Anthropic's `@beta_tool`):

```python
@tool()
def read_text(path: str, start_line: int = 1, n_lines: int = 60) -> str:
    """Read lines from a text file inside the dataset. Use start_line to page through long files.

    Args:
        path: file relative to the dataset root
        start_line: first line to return, counting from 1
        n_lines: how many lines to return (at most 200)
    """
```

The decorator reads the signature with `inspect.signature`, maps `str → "string"`, `int → "integer"` and so on, marks arguments without a default as required, and takes each description from the `Args:` lines. The result, printed from the real object:

```json
{
  "type": "object",
  "properties": {
    "path":       {"type": "string",  "description": "file relative to the dataset root"},
    "start_line": {"type": "integer", "description": "first line to return, counting from 1 (default: 1)"},
    "n_lines":    {"type": "integer", "description": "how many lines to return (at most 200) (default: 60)"}
  },
  "required": ["path"]
}
```

### Never trust the arguments

The schema tells the model what to send. It does not make the model send it. `validate()` checks every call before anything runs, and turns problems into a message the model can act on. These are its real outputs:

| The model sent | `validate()` returns |
|---|---|
| `{"path": "x", "n_lines": "ten"}` | `argument 'n_lines' should be integer, got str` |
| `{"start_line": 3}` | `missing required argument(s): ['path']` |
| `{"path": "x", "lines": 5}` | `unknown argument(s): ['lines']; allowed: ['path', 'start_line', 'n_lines']` |

The message goes back to the model as a tool result marked as an error, and the loop carries on. The program does not crash, and the model gets a second chance with a hint about what to fix.

Validation is about format. **Safety is a separate check.** The `path` argument is a valid string whether it says `stimuli/audio01.TextGrid` or `../../.ssh/id_rsa`. In `run_bids_agent.py` every path goes through `inside()`, which resolves it and refuses anything outside the dataset folder:

```python
def inside(path: str) -> Path:
    p = (DATA / path).resolve()
    if DATA.resolve() not in [p, *p.parents]:
        raise PermissionError(f"{path!r} is outside the dataset folder")
    return p
```

Put this kind of check inside the tool, not in the prompt. A prompt that says "only read files in the dataset" is a request; a check in code is a rule.

### Error messages are part of the interface

When a tool fails, the exception text becomes the model's only clue. Compare two messages for the same mistake (the model asked for `sub-001/run-1`, a folder that does not exist):

```text
Error: FileNotFoundError: [Errno 2] No such file or directory: '/mnt/.../C2-agent-loop/code/data/ds004408/sub-001/run-1'
Error: FileNotFoundError: 'sub-001/run-1' is not a folder in the dataset
```

The first was what our tool returned in its first version. It leaks the full path of the machine it runs on (bad for privacy, and a hint to anyone probing your system) and it speaks in absolute paths when the model was told to use relative ones. The second says the same thing in the model's own terms. Good error text says **what was wrong, in the terms of the arguments, and what to do instead** when there is something to do.

### Tools that need a human: approval

Some actions are cheap and harmless (listing a folder). Some can do damage (running code, deleting files, sending a message). `@tool(needs_approval=True)` marks the second kind. Before running one, the loop calls `approve(name, args)`. In a real session that shows the code and waits for `y` or `n`; in our scripted runs it prints the code and says yes, so the runs can be repeated.

If the person says no, the model is told: *"The user declined this action. Do not retry it; continue another way or explain."* Without the second sentence, many models simply try the same call again.

A word of honesty about `run_python`: it runs with `python -I` in the dataset folder with a 30-second timeout. That is **not a sandbox**. The code can read any file your user account can read and can open network connections. The approval step is what keeps it safe here. Course C9 covers real isolation (containers, separate users, no network, read-only mounts).

## The same tool in three APIs

Every provider uses JSON Schema for the arguments. Only the wrapping differs.

| | Anthropic (Claude) | OpenAI (Responses API) | Google (Gemini) |
|---|---|---|---|
| Declare a tool | `tools=[{"name", "description", "input_schema"}]` | `tools=[{"type": "function", "name", "description", "parameters"}]` | `config.tools=[Tool(function_declarations=[{"name", "description", "parameters"}])]` |
| The model's call | content block `{"type": "tool_use", "id", "name", "input"}` (input is already a dict) | output item `{"type": "function_call", "call_id", "name", "arguments"}` (arguments is a JSON **string**) | part with `function_call` `{"name", "args"}` |
| How you know | `stop_reason == "tool_use"` | an output item of type `function_call` | a part has `function_call` |
| Send the result | user message with `{"type": "tool_result", "tool_use_id", "content", "is_error"}` | input item `{"type": "function_call_output", "call_id", "output"}` | part `function_response` `{"name", "response": {...}}` |
| Several calls at once | yes; return **all** results in one user message | yes; one output item per call | yes; one part per call |
| Strict schemas | `"strict": true` on the tool | `"strict": true` on the tool | `parameters` follows an OpenAPI subset |

The Claude backend in `mini_agent.py` (class `Claude`) is the left column in about 25 lines. To move the harness to another provider, you write one more backend class with the same `__call__` and `tool_result_messages`. Nothing else changes. That is the whole point of keeping the backend behind one function.

### Writing a good tool description

From our runs and from the provider guides, the descriptions that work best:

- say **when** to use the tool, not only what it does ("Use start_line to page through long files");
- state the **units and limits** ("at most 200", "sizes in bytes", "path relative to the dataset root");
- explain **what the result looks like**, especially anything the model might misread ("The first line of the result tells you how many lines the file has in total");
- give an **example** of a valid argument when the format is not obvious (`"sub-001/eeg"`);
- avoid overlapping tools. If two tools could both answer a request, the model will pick one at random-looking moments.

## Hands-on

```bash
cd C2-agent-loop/code
pip install torch transformers
python -c "import json, run_bids_agent as m; print(json.dumps(m.read_text.schema, indent=2))"
python -c "from mini_agent import validate; import run_bids_agent as m; print(validate(m.read_text, {'path': 'x', 'lines': 5}))"
```

Then print the prompt the local model really receives, as above:

```python
from transformers import AutoTokenizer
import run_bids_agent as m
tok = AutoTokenizer.from_pretrained("Qwen/Qwen2.5-3B-Instruct")
schemas = [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.schema}}
           for t in [m.list_dir, m.read_text, m.run_python]]
text = tok.apply_chat_template([{"role": "user", "content": "hi"}], tools=schemas, tokenize=False, add_generation_prompt=True)
print(text); print(len(tok(text).input_ids), "tokens before the model has done anything")
```

## Common mistakes

| Mistake | What happens | Fix |
|---|---|---|
| Trusting the arguments | crash on a missing field, or a path outside the folder | validate format; check safety inside the tool |
| Raising the raw exception | the model sees your machine's paths and a stack of noise | catch it and return a short message in the model's terms |
| Returning huge results | the context fills up; cost and confusion grow every step | truncate and say so (`max_result_chars`) |
| Description says what, not when | the tool is never used, or used for the wrong job | add one sentence about when to use it |
| Safety rules only in the prompt | the model ignores them sooner or later | put the rule in code |
| Forgetting `is_error` | the model treats an error message as data | mark errors as errors |

## Exercises

1. Add a tool `count_lines(path: str, contains: str = "")` that returns how many lines of a file contain a string. Print its schema. Is it safer than `run_python`? What can it not do?
2. Remove the `Args:` section from `read_text`'s docstring and print the schema again. What did the model lose?
3. Write a fourth backend class for a provider from the table above. Which lines of `Agent.run` had to change? (Answer: none, if you did it right.)
4. Try `inside("../../etc/passwd")` and `inside("sub-001/../README")`. Which one passes, and why is that correct?

## Read more

- Anthropic, *Tool use* guide and *Writing tools for agents*: docs.claude.com
- OpenAI, *Function calling* guide: platform.openai.com/docs
- Google, *Function calling with the Gemini API*: ai.google.dev
- Schick et al., *Toolformer: Language Models Can Teach Themselves to Use Tools*, arXiv:2302.04761
- Patil et al., *Gorilla: Large Language Model Connected with Massive APIs*, arXiv:2305.15334
- JSON Schema reference: json-schema.org

**Next:** [C2.2 The loop, from scratch, on a real EEG dataset](02-the-loop.md)
