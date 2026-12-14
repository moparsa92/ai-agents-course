# Lesson B5.1 · Tool calling, token by token

*Code for this lesson: [`code/b5_01_tool_calling_raw.py`](../code/b5_01_tool_calling_raw.py).
It needs `pip install torch transformers`. It runs an open model on your own computer
(3 GB or 6 GB download) with no API key.*

## In plain words

Everything so far has been about a model that writes text. An **agent** is a model that
can *act*: read a file, run code, search, query a database, click in a browser. But a
language model can't do any of that. It can only write the next token. So how does an
agent act?

The trick is simple, and once you see it the mystery goes away. The model is trained
(Lesson B4.2) to write a special, structured piece of text when it wants something
done, for example `<tool_call>{"name": "count_channels", "arguments": {...}}</tool_call>`.
Then it stops. **Your program**, called the *harness*, reads that text, runs the real
function, and pastes the result back into the conversation. Then it calls the model
again. Repeat until the model writes an answer without a tool call. That repetition is
the **agent loop**.

This lesson runs that loop with nothing hidden. It uses a small open model on your
laptop, a real BIDS EEG file from OpenNeuro, and three Python functions as tools.

## The diagram

![The agent loop at the level of text](../figures/agent-loop-raw.png)

The left column is everything the model wrote, word for word. The right column is
what the harness did with it. The model never touched a file. It asked, the program
acted, and the program reported back. The orange box shows what happened with a model
half the size.

## How it works inside

### 1. Tools are described with JSON Schema

Each tool is an ordinary Python function plus a description the model can read. The
description has a name, a sentence on what the tool does, and its parameters in
**JSON Schema**, a standard format for describing JSON data:

```json
{"type": "function", "function": {
  "name": "epoch_calculator",
  "description": "Number of non-overlapping epochs that fit, how many remain after rejection, and the samples they hold.",
  "parameters": {"type": "object",
    "properties": {
      "duration_s": {"type": "number", "description": "recording length in seconds"},
      "sfreq":      {"type": "number", "description": "sampling frequency in Hz"},
      "epoch_s":    {"type": "number", "description": "epoch length in seconds"},
      "rejected":   {"type": "integer", "description": "number of epochs rejected"}},
    "required": ["duration_s", "sfreq", "epoch_s", "rejected"]}}}
```

Every major API uses this same format: OpenAI, Anthropic, Google, and the MCP
protocol (Lesson C5). The description is not documentation for humans. **It is the
prompt that tells the model when and how to use the tool**, so write it as carefully as
you would write instructions for a new lab member.

### 2. What the model actually receives

The chat template (Lesson B4.2) pastes the tool descriptions into the system turn,
together with instructions on the call format. This is the exact text Qwen receives, in
shortened form:

```
<|im_start|>system
You are a careful EEG analysis assistant. Use the tools to get facts; never guess numbers.

# Tools
You may call one or more functions to assist with the user query.
You are provided with function signatures within <tools></tools> XML tags:
<tools>
{"type": "function", "function": {"name": "read_eeg_sidecar", ...}}
{"type": "function", "function": {"name": "count_channels", ...}}
{"type": "function", "function": {"name": "epoch_calculator", ...}}
</tools>
For each function call, return a json object with function name and arguments within
<tool_call></tool_call> XML tags ...<|im_end|>
<|im_start|>user
The recording data/sub-001_task-listening_run-01_eeg.json has its channel list in ...
How many EEG channels are there? If we cut the recording into 2-second epochs and
reject 5, how many samples per channel remain?<|im_end|>
<|im_start|>assistant
```

That is 484 tokens before the model writes anything. The tool descriptions cost
tokens on **every** call of the loop, which is one reason agents with 50 tools are slow
and expensive (Lesson C3).

### 3. The loop, turn by turn (Qwen2.5-3B-Instruct)

| Turn | Tokens in | The model writes | The harness does |
|---|---|---|---|
| 1 | 484 | `<tool_call>{"name": "read_eeg_sidecar", "arguments": {"path": "data/…_eeg.json"}}</tool_call>` | reads the JSON file and returns all fields: 512 Hz, 195.998 s, 128 EEG channels |
| 2 | 689 | `<tool_call>{"name": "count_channels", …}</tool_call>` | counts the TSV rows by type: `{"EEG": 128}` |
| 3 | 749 | a short calculation of its own (*97.999 epochs*, which is wrong, since epochs are whole) and then `<tool_call>{"name": "epoch_calculator", "arguments": {"duration_s": 195.998, "sfreq": 512, "epoch_s": 2, "rejected": 5}}</tool_call>` | runs the function: 97 epochs, 92 kept, 1,024 samples each, **94,208** per channel |
| 4 | 858 | "There are 128 EEG channels … 92 epochs remain … each channel retains 94,208 samples." | no tool call, so the loop ends |

The answer matches the ground truth computed directly from the files. Look at turn 3.
The model's own arithmetic in its text was wrong, but it handed the calculation to a
tool, and the tool was right. This is the main reason agents are more reliable than
chat for science: **facts come from files and calculations come from code, not from
the model's memory.**

Notice also that the input grows on every turn (484 → 689 → 749 → 858 tokens). Each
call resends the whole conversation, including all earlier tool results. In a long agent
run this growth dominates cost and eventually fills the context window. Lesson C3 is
about managing it.

### 4. What went wrong with a smaller model

The program's default is Qwen2.5-**1.5B**-Instruct. Same tools, same question:

**Without a stop sequence**, the first reply was:

```
<tool_call>
{"name": "count_channels", "arguments": {"path": "data/sub-001_task-listening_run-01_channels.tsv"}}
</tool_call>
<tool_call>
{ "name": "count_channels", ... }               <- the same call again
</tool_call>
<tool_call>
{ "result": {"num_channels": 384}, "status": "success" }   <- a tool RESULT it made up
</tool_call>
```

The model wrote its own fake tool output, and the number was wrong. This is why every
harness **stops generation right after `</tool_call>`** (the program uses
`stop_strings`). Hosted APIs do this for you.

**With the stop sequence**, it called `count_channels` correctly (128). Then, instead of
calling the other two tools, it wrote an answer with invented numbers, "Recording
duration: 30 minutes… Sampling frequency: 256 Hz", and concluded **230,400** samples.
The correct answer is 94,208. The system prompt said "never guess numbers". The model
guessed anyway, confidently, after correctly using one tool.

Three practical lessons:

1. **Model choice matters most for agents.** The 1.5 B model can produce the format
   but can't plan reliably. The 3 B model did the job here. Frontier models do much
   longer tasks reliably.
2. **The harness must validate.** The program checks that each tool name exists before
   running anything and returns errors as text so the model can recover. Production
   harnesses also check arguments against the schema.
3. **Check the answer against the data.** The ground-truth line at the end of the
   program is the habit to keep.

### 5. The same thing through an API

With hosted models you don't see `<tool_call>` tags. The provider applies the template,
stops generation, parses the call and gives you a structured object:

| | Anthropic Messages API | OpenAI Responses API | Google Gemini API |
|---|---|---|---|
| You send | `tools=[{name, description, input_schema}]` | `tools=[{type: "function", name, parameters}]` | `tools=[{function_declarations: [...]}]` |
| Model asks for a tool | content block `{"type": "tool_use", "id", "name", "input"}`, stop reason `tool_use` | output item `{"type": "function_call", "call_id", "name", "arguments"}` | part `{"function_call": {name, args}}` |
| You send the result | content block `{"type": "tool_result", "tool_use_id", "content"}` | input item `{"type": "function_call_output", "call_id", "output"}` | part `{"function_response": {name, response}}` |

Underneath, every one of them does what you just saw in raw text. Lesson C2 writes the
same loop against these APIs. Some options exist in all of them:

| Option | What it does |
|---|---|
| Tool choice: auto / required / a named tool / none | lets the model decide, forces some call, forces one specific tool, or forbids calls |
| Parallel tool calls | several calls in one turn, which the harness can run at the same time |
| Strict mode / structured outputs | the provider limits sampling so that only tokens valid under your JSON Schema can be produced (**constrained decoding**), which guarantees valid arguments |

### 6. Where tool calling came from

| Year | Work | Step |
|---|---|---|
| 2021 | WebGPT (OpenAI) | a model trained to issue search and browse commands |
| 2022 | ReAct (Yao et al.) | interleaving reasoning ("Thought") with actions ("Action") and results ("Observation") in plain text |
| 2023 | Toolformer (Schick et al.) | a model that taught itself when to call APIs |
| June 2023 | OpenAI function calling | JSON-Schema tools in a commercial API; others followed |
| 2024 | Anthropic's Model Context Protocol (MCP) | a standard way to plug tools into any agent (Lesson C5) |
| 2025 | Agent2Agent (A2A) protocol, Google | a standard for agents to call other agents (Lesson C5) |

## Every term in one table

| Term | Meaning |
|---|---|
| Tool / function | an action the harness can run on the model's request |
| Tool schema | name, description and JSON-Schema parameters given to the model |
| Tool call | the structured text the model writes to ask for an action |
| Tool result / observation | what the harness sends back after running the tool |
| Harness | the program around the model that runs tools, manages the loop and enforces rules |
| Agent loop | call the model, run any tool calls, add results, repeat until a final answer |
| Stop sequence | text at which generation is cut off |
| Constrained decoding | sampling that only allows tokens consistent with a grammar or schema |
| Tool choice | a setting that allows, forces or forbids tool calls |
| Parallel tool calls | several tool calls in one model turn |

## Hands-on

```bash
python code/b5_01_tool_calling_raw.py                              # 1.5 B model
python code/b5_01_tool_calling_raw.py Qwen/Qwen2.5-3B-Instruct     # 3 B model
```

Then:

1. Remove the `epoch_calculator` tool. Does the 3 B model compute the answer itself?
   Is it right?
2. Make one tool description vague, for example "does stuff with files". What changes?
3. Make `count_channels` raise an error (give it a wrong path). Does the model recover
   from the error message?
4. Add a fourth tool, `list_bad_channels`, that reads the `status` column.

## Common mistakes

- **Letting the model keep writing after a tool call.** It will invent results. Always
  stop at the end of the call.
- **Running a tool before validating its name and arguments.** Treat model output like
  user input: check it.
- **Throwing away tool errors.** Return them as text, because models often fix their own
  mistakes when they see the error.
- **Vague tool descriptions.** The description is the model's only guide.
- **Assuming a model that can produce the format can also plan.** Test it on your task.

## Exercises

1. Why can't a language model run a tool itself? What exactly does it produce?
2. The input grew from 484 to 858 tokens over four turns. Estimate the input tokens of
   turn 20 if each tool result adds about 100 tokens, and the total input over all 20
   turns.
3. Explain why the 1.5 B model's fake `{"num_channels": 384}` is dangerous, and which
   two lines of the harness prevent it.
4. Write a JSON Schema for a tool `bandpower(path, fmin, fmax, channels)`. Which fields
   are required?
5. Compare the three APIs in section 5. What do the `id`, `call_id` and
   `tool_use_id` fields do, and why are they needed with parallel calls?

## Read more

1. Yao, S. et al. (2022). ReAct: synergizing reasoning and acting in language models.
   [arXiv:2210.03629](https://arxiv.org/abs/2210.03629).
2. Schick, T. et al. (2023). Toolformer: language models can teach themselves to use
   tools. [arXiv:2302.04761](https://arxiv.org/abs/2302.04761).
3. Anthropic, *Tool use* documentation:
   [docs.anthropic.com](https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview).
4. OpenAI, *Function calling* guide:
   [platform.openai.com/docs/guides/function-calling](https://platform.openai.com/docs/guides/function-calling).
5. Google, *Function calling with the Gemini API*:
   [ai.google.dev/gemini-api/docs/function-calling](https://ai.google.dev/gemini-api/docs/function-calling).
6. JSON Schema: [json-schema.org](https://json-schema.org/).
7. Hugging Face, *Tool use* in chat templates:
   [huggingface.co/docs/transformers/chat_extras](https://huggingface.co/docs/transformers/chat_extras).

Next: [B5.2 · Agent architectures](02-agent-architectures.md)
