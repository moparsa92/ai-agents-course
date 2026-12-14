# Course C1 · Talking to a language model in code

Track C builds agents from scratch, and every agent is built from one operation: a call
to a language model. This course takes that call apart. C1.1 runs a small open model on
your own computer and measures what goes in, what comes out, why the model forgets,
what temperature does and what a too-small `max_tokens` does. C1.2 sends the same
question to Claude, GPT and Gemini through their official Python SDKs, and covers keys,
errors, costs and the services that put many models behind one interface.

| Lesson | Topic | Status |
|---|---|---|
| [C1.1](lessons/01-one-call-to-a-model.md) | One call to a language model, measured on a local model | ready for review |
| [C1.2](lessons/02-three-apis.md) | Claude, GPT and Gemini from Python: SDKs, keys, errors, cost, gateways | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

## Setup

```bash
pip install torch transformers                              # C1.1, no key needed
pip install anthropic openai google-genai python-dotenv     # C1.2
```

C1.1 downloads Qwen2.5-1.5B-Instruct (about 3 GB). C1.2 needs at least one API key in a
`.env` file next to the code (see the lesson); providers without a key are skipped.

| File | What it does |
|---|---|
| `code/c1_01_local_chat.py` | the five measurements of C1.1 |
| `code/c1_02_three_apis.py` | the same question to Claude, GPT and Gemini |
| `../_tools/make_c1.py` | draws the request/response diagram |
