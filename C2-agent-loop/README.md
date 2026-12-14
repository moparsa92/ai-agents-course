# Course C2 · The agent loop, from scratch

Every agent is a loop: the model asks for a tool, your code checks and runs it, the result goes
back, and the model looks again. In this course you write that loop yourself, about 200 lines of
plain Python with no framework, and run it on a real speech-neuroscience dataset (OpenNeuro
ds004408: 128-channel EEG recorded while people listened to an audiobook, with Praat TextGrids
for every word and phone). The questions have known answers, so every run is scored, and you
read the traces step by step to see exactly where and why an agent goes wrong.

| Lesson | Topic | Status |
|---|---|---|
| [C2.1](lessons/01-tools.md) | Tools: what the model really sees, schemas from Python functions, validation, safe error messages, approval, the same tool in the Claude, OpenAI and Gemini APIs | ready for review |
| [C2.2](lessons/02-the-loop.md) | The loop line by line, two model backends, the ds004408 task and its traps, run 1 read step by step | ready for review |
| [C2.3](lessons/03-making-it-reliable.md) | Six runs, one change at a time: prompts, result warnings, a file map, a stronger model, exact tools, a defined task | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

![The agent loop](figures/agent-loop.png)

## Setup

```bash
pip install torch transformers          # local models, no key needed
pip install anthropic python-dotenv     # only for the Claude backend
pip install praatio                     # only to check the ground truth yourself
```

The scripts download the five small dataset files they need (about 190 KB, CC0) from OpenNeuro's
public storage into `code/data/`. The local models are Qwen2.5-3B-Instruct (about 6 GB) and
Qwen3-4B-Instruct-2507 (about 8 GB); a CPU with 16 GB of RAM is enough.

| File | What it does |
|---|---|
| `code/mini_agent.py` | the harness: tool decorator, validation, local Qwen and Claude backends, the loop, the trace |
| `code/run_bids_agent.py` | run 1: three general tools on ds004408 |
| `code/run_bids_agent_v2.py` | run 2: partial-view warning, repeat warning, stricter prompt |
| `code/run_bids_agent_v3.py` | runs 3 and 4: a file map in the first message |
| `code/run_bids_agent_v4.py` | runs 5 and 6: `table_summary` and `textgrid_summary` tools; `--define` adds the speech-rate definition |
| `code/trace_*.jsonl` | the traces of the six runs in the lessons |
| `../_tools/make_c2.py`, `make_c2_runs.py` | draw the two figures |

Add `claude` after any script name to use Claude instead of the local model (needs an API key, see Course C1).
