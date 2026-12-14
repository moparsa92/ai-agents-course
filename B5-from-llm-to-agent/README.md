# Course B5 · From LLM to agent

This course connects the inside of the model (Courses B1–B4) to everything agents do.
B5.1 runs a real tool-calling loop on your own computer with nothing hidden. It shows
the exact text the model receives, the exact text it writes to call a tool, and what
your program does in between. It also shows what goes wrong when the model is too
small. B5.2 sets out the architectures, from fixed workflows to multi-agent research
systems, with a guide to choosing between them.

| Lesson | Topic | Status |
|---|---|---|
| [B5.1](lessons/01-tool-calling-token-by-token.md) | Tool calling, token by token: a local agent loop on a real BIDS EEG file | ready for review |
| [B5.2](lessons/02-agent-architectures.md) | Agent architectures: workflows, ReAct, planners, multi-agent systems | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

## Setup

```bash
pip install torch transformers
```

B5.1 downloads Qwen2.5-1.5B-Instruct (about 3 GB), and optionally Qwen2.5-3B-Instruct
(about 6 GB). The two small data files in `code/data` come from OpenNeuro dataset
ds004408 (CC0), participant sub-001, run 1.
