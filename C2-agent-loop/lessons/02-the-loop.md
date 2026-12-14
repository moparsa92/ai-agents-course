# C2.2 The loop, from scratch, on a real EEG dataset

## In plain words

An agent is a loop. The model looks at everything so far and either answers or asks for a tool. If it asks, your code runs the tool and adds the result to the conversation. Then the model looks again. That is all. Every agent product you used in Track A (ChatGPT's agent mode, Claude Code, Cursor, deep research) is this loop with better tools, better prompts and more guard rails.

In this lesson you build the loop yourself, about 200 lines of Python with no framework, and point it at a real neuroscience dataset with three questions whose answers we know. Then we read the trace step by step to see exactly where a small model goes wrong. You will learn more from that trace than from any diagram.

![The agent loop](../figures/agent-loop.png)

## The harness, step by step

All the code is in `code/mini_agent.py`. Here is `Agent.run`, shortened only by removing the printing:

```python
def run(self, task):
    by_name = {t.name: t for t in self.tools}
    messages = [{"role": "user", "content": task}]
    for step in range(1, self.max_steps + 1):
        reply = self.model(self.system, messages, self.tools)          # 1  model call
        messages.append(reply.raw)
        if not reply.tool_calls:                                       # 2  no call: finished
            return reply.text
        results = []
        for c in reply.tool_calls:
            t = by_name.get(c["name"])
            if t is None:                                              # 3  known tool?
                out, err = f"Error: unknown tool {c['name']!r}. Available tools: {list(by_name)}", True
            elif (problem := validate(t, c["arguments"])) is not None: # 4  valid arguments?
                out, err = f"Error: {problem}. Fix the arguments and call {t.name} again.", True
            elif t.needs_approval and not self.approve(t.name, c["arguments"]):   # 5  approval
                out, err = "The user declined this action. Do not retry it; continue another way or explain.", True
            else:
                try:                                                   # 6  run it
                    out, err = str(t.fn(**c["arguments"])), False
                except Exception as e:
                    out, err = f"Error: {type(e).__name__}: {e}", True
            if len(out) > self.max_result_chars:                       # 7  shape the result
                out = out[:self.max_result_chars] + f"\n... [truncated, {len(out)} characters in total]"
            results.append({"id": c["id"], "name": c["name"], "content": out, "is_error": err})
        messages += self.model.tool_result_messages(results)           # 8  append, go round again
    return f"[stopped after {self.max_steps} steps without a final answer]"
```

Go through it slowly. Each numbered line is a decision someone had to make.

**1. The model call.** The model gets the system prompt, the tool list and the *whole* message list, every time. Nothing is remembered on the provider's side (Course C1). So the input grows with every step. You will see this in the token counts below.

**2. The stop condition.** The loop ends when the model writes no tool call. That is the model's own judgement that it is done. It is not a check that the answer is right. Keep that distinction; it is the most important idea in this course.

**3 and 4. Checks before anything runs.** An unknown tool name or a bad argument becomes an error message that goes back to the model. The program never crashes because of something the model wrote.

**5. Approval.** Tools marked `needs_approval=True` stop and ask a person. This is where "human in the loop" actually lives: one `if`.

**6. Running the tool.** Inside `try`/`except`. An exception is information for the model ("that file doesn't exist"), not a reason to stop the agent.

**7. Shaping the result.** Long results are cut, and the cut is announced. A result that silently drops half the data is worse than an error.

**8. Appending.** The model's own reply goes in first (so it can see what it asked for), then all the results in one turn, each tied to the id of its call. With Claude, sending the results for two parallel calls in two separate messages is an error; the backend class takes care of this.

Around the loop are two guards. **`max_steps`** stops a model that keeps going round in circles; without it, an agent can burn money all night. **The trace** writes every model call, every tool call, every result and every token count to a JSONL file. You will use the trace more than any other debugging tool.

### Two backends, one loop

The loop talks to the model through one function: `model(system, messages, tools) → ModelReply(text, tool_calls, usage, stop_reason, raw)`. Two backends are included:

| | `LocalQwen` | `Claude` |
|---|---|---|
| Where it runs | your own CPU or GPU, through Hugging Face `transformers` | Anthropic's servers |
| How tools reach the model | the chat template writes them into the prompt (lesson C2.1) | `tools=[...]` in the API call |
| How calls come back | we parse `<tool_call>{...}</tool_call>` out of the text ourselves | structured `tool_use` blocks |
| What can break | invalid JSON, the model writing its own fake tool result, stopping too early | much less; still wrong answers |
| Cost | electricity and time (30 to 120 s per step on a laptop CPU) | per token (Course C1) |

The local backend stops generation at `<tool_response>` and cuts everything after the last `</tool_call>`. Without that, a small model often writes a call *and then invents the result of the call* in the same breath, and goes on to reason from its own invention.

## The task: three questions about ds004408

OpenNeuro dataset **ds004408** (Di Liberto and colleagues) has 128-channel EEG recorded while people listened to an audiobook, plus Praat TextGrid files that mark where every word and phone starts and stops. It is a typical speech-neuroscience dataset in BIDS format. `run_bids_agent.py` downloads five small files from OpenNeuro's public storage (about 190 KB, CC0 licence) and gives the agent three general tools: `list_dir`, `read_text` (up to 200 lines at a time) and `run_python` (needs approval).

The task:

> (1) What is the sampling rate and the number of EEG channels of sub-001, run 1?
> (2) How many words are spoken in the stimulus audio01, according to its TextGrid?
> (3) What is the speech rate of audio01 in words per minute?

### The ground truth, and why it has traps

Before running any agent, work the answer out yourself. An agent evaluation without a known answer is a demo, not an evaluation (Course C8).

| Question | Answer | Where it comes from | The trap |
|---|---|---|---|
| Sampling rate | **512 Hz** | `eeg.json`, `SamplingFrequency` | none; it's on line 5 |
| EEG channels | **128** | `eeg.json`, `EEGChannelCount` (line 12); `channels.tsv` has 128 rows of type EEG | `read_text` with 10 lines shows 9 channel rows; the file has 129 lines including the header; 5 channels are marked `bad` |
| Words | **581** | `words` tier of `audio01.TextGrid`: 654 intervals, of which 71 are `sp` (short pause) and 2 are `sil` (silence) | the first tier is `phones` (1,882 intervals); the words tier contains pause markers |
| Audio duration | **177.54 s** | TextGrid `xmax` | the EEG recording is longer: `RecordingDuration` is 196.0 s |
| Speech rate | **196.4 words per minute** (581 / 177.54 × 60) | | 654 words gives 221; speaking time only (137.11 s) gives 254, which is articulation rate, a different measure |

These traps are not invented for the exercise. The dataset's README says its TextGrids were made with the forced aligner Prosodylab-Aligner and checked by eye; aligners of this family (the Montreal Forced Aligner too) write `sp` and `sil` into the words tier. Anyone who has counted words in a TextGrid has met this. A good research assistant, human or not, needs to notice it.

Checking the answer with code takes four lines:

```python
from praatio import textgrid
tg = textgrid.openTextgrid("data/ds004408/stimuli/audio01.TextGrid", includeEmptyIntervals=False)
words = [e for e in tg.getTier("words").entries if e.label not in ("sp", "sil", "")]
print(len(tg.getTier("words").entries), len(words), tg.maxTimestamp)   # 654 581 177.54
```

## Run 1: a 3-billion-parameter model, three general tools

```bash
cd C2-agent-loop/code
python run_bids_agent.py            # Qwen2.5-3B-Instruct on the CPU, about 6 GB of RAM
```

The model stopped by itself after 10 model calls. Here is the trace, one row per step:

| Step | Tokens in | What the model did | What came back |
|---|---|---|---|
| 1 | 576 | `list_dir(".")`, then `list_dir("sub-001/run-1")` **twice** in the same reply | the root listing; two `FileNotFoundError`s (it guessed a folder name instead of reading the listing it had just asked for) |
| 2 | 1,174 | `list_dir("sub-001")` | `[dir] sub-001/eeg` |
| 3 | 1,335 | `list_dir("sub-001/eeg")` | the two files |
| 4 | 1,575 | `read_text(eeg.json, lines 1–10)` | the first 10 of 18 lines, including `SamplingFrequency: 512.0`. `EEGChannelCount` is on line 12, which it never read |
| 5 | 1,894 | wrote *"likely 64 channels"* without evidence, then `list_dir("stimuli")` | the TextGrid |
| 6 | 2,140 | `read_text(TextGrid, lines 1–10)` | header: two tiers, `phones` first, 1,882 intervals |
| 7 | 2,338 | `read_text(TextGrid, n_lines=1000)` | 200 lines (the maximum) of 10,164 |
| 8 | 4,245 | announced **1,882 words** and **600 wpm**, then `read_text(channels.tsv, lines 1–10)` | header + 9 channel rows, and `[lines 1-10 of 129]` |
| 9 | 4,853 | the same call again | the same 10 lines |
| 10 | 5,166 | final answer | |

The final answer:

| | Agent | Truth | |
|---|---|---|---|
| Sampling rate | 512 Hz | 512 Hz | ✓ |
| EEG channels | **9** ("as indicated by the number of rows in the table") | 128 | ✗ |
| Words | **1,882** | 581 | ✗ |
| Speech rate | **≈ 600 wpm** | 196.4 | ✗ |

In total: 10 model calls, 25,296 input tokens, 2,081 output tokens, about 9 minutes on a 4-core CPU. One of four answers right, and the answer was delivered with complete confidence.

### Reading the failures

Every wrong number has a specific, nameable cause. Learn to name them, because you will meet the same causes in agents built on the largest models:

1. **Counting what it saw, not what exists.** The tool said `[lines 1-10 of 129]`. The model counted the 9 rows on screen. The information to get it right was in the result; the model did not use it.
2. **Counting the wrong thing.** 1,882 is the number of *phone* intervals, from the first tier in the file. The model never reached the words tier, so it used the number it had.
3. **Mixing up which recording a number describes.** For 600 wpm the model divided 1,882 by **196.0 s**, the length of the *EEG recording* from `eeg.json`, not the 177.54 s of the audio. (1,882 / 196.0 × 60 = 576; its arithmetic was also off.) Two wrong inputs and a wrong sum.
4. **Guessing instead of looking.** `sub-001/run-1` came from the model's expectations, not from the listing in front of it. "Likely 64 channels" came from nowhere.
5. **Repeating a call.** Steps 1 and 9 each repeat a call that had just been made. A loop has no memory of "I already tried that" unless the model reads its own history carefully, and small models often don't.
6. **Never using the right tool.** `run_python` was available the whole time and the system prompt said "never guess a number: count or compute it with a tool". It was never called.

Notice what did **not** go wrong: no crash, no invalid argument, no file outside the dataset, nothing run without approval. The harness did its job. The failures are all failures of judgement, and they are invisible unless you compare against a known answer.

### Watching the cost grow

The input tokens went 576 → 1,174 → … → 5,166. Each step resends the whole history, so total input over a run grows roughly with the *square* of the number of steps. Step 8 alone was 4,245 tokens because the 200-line TextGrid chunk from step 7 was still in the history, and stayed there for every later step. On a paid API that is where the money goes. Course C3 deals with this (summarising, dropping old tool results, caching).

## Hands-on

1. Run it: `python run_bids_agent.py`. Your trace may differ slightly from ours if your `transformers` version differs; the kinds of failures will be the same.
2. Open `trace_Qwen2.5-3B-Instruct.jsonl`. Find the step where the model first saw `SamplingFrequency`. Find every result that contained the information needed for a right answer the model didn't give.
3. Print the token growth:

```python
import json
steps = [json.loads(l) for l in open("trace_Qwen2.5-3B-Instruct.jsonl")]
for e in steps:
    if e["event"] == "model":
        print(e["step"], e["usage"]["input_tokens"], e["usage"]["output_tokens"], e["seconds"])
```

4. Set `max_steps=4` and run again. What does the agent return? Is a stopped agent better or worse than a confidently wrong one?
5. Change `approve` so that it asks you (`input()`), run again, and decline the first `run_python` call. Read what the model does next.

## Common mistakes

| Mistake | Why it hurts | What to do |
|---|---|---|
| No ground truth | you can't tell a good run from a fluent wrong one | work out the answers first, by hand or with a script |
| Reading only the final answer | the final answer hides *why* it is wrong | read the trace, every step |
| No step limit | a confused agent loops forever and you pay for every loop | `max_steps`, plus a budget in tokens or money (Course C10) |
| Trusting "done" | the stop condition is the model's opinion | verify against data, tests or a second check (C2.3, C8) |
| Letting the model write tool results | it invents results and reasons from them | stop generation at the result marker; only your code writes results |
| Raising exceptions out of the loop | one bad call kills the whole run | catch, turn into an error result, continue |

## Exercises

1. Draw the message list after step 3 of run 1: which roles, in which order, with which content? Check your drawing against the trace.
2. Why does the loop append the model's reply *before* the tool results? What would the model see on the next step if you forgot it?
3. Write a function that reads a trace file and prints, for each step, the share of input tokens that came from tool results. Which result cost the most over the whole run?
4. Add a `budget_tokens` field to `Agent` that stops the run when total input tokens pass a limit. Where in the loop does the check go?
5. The model asked for the same thing twice inside one reply (step 1). Should the harness run duplicate calls in the same reply? Argue both ways, then implement your choice.

## Read more

- Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models*, arXiv:2210.03629: the paper that named this loop
- Anthropic, *Building effective agents*: anthropic.com/engineering
- Di Liberto et al., the ds004408 dataset page on openneuro.org, and the BIDS EEG specification (bids-specification.readthedocs.io)
- Gorman, Howell and Wagner, *Prosodylab-Aligner: A tool for forced alignment of laboratory speech*, Canadian Acoustics (the aligner used for this dataset), and McAuliffe et al., *Montreal Forced Aligner*, Interspeech: where `sp` and `sil` come from
- praatio documentation: github.com/timmahrt/praatIO

**Next:** [C2.3 Making the loop reliable: five runs, one harness at a time](03-making-it-reliable.md)
