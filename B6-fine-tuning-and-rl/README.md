# Course B6 · Fine-tuning and reinforcement learning for agents

Courses B1–B5 explained what is inside a model and how it becomes an agent. This course
is about changing the model itself. B6.1 fine-tunes a small open model with LoRA so that
it calls a tool correctly, measures the gain on questions it never saw, and then reads
every remaining error. The errors point to a lesson about tool design that matters more
than the training. B6.2 explains reinforcement learning, the method labs now use to make
models better at long agent tasks, with a worked GRPO example and the practical routes
open to a research group.

| Lesson | Topic | Status |
|---|---|---|
| [B6.1](lessons/01-lora-fine-tuning.md) | Fine-tuning a model to use a tool, with LoRA: the maths, a real run on a CPU, and error analysis | ready for review |
| [B6.2](lessons/02-reinforcement-learning-for-agents.md) | Reinforcement learning for agents: rewards, GRPO, reward hacking, when to use it | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

## Setup

```bash
pip install torch transformers peft matplotlib
```

B6.1 downloads Qwen2.5-0.5B-Instruct (about 1 GB). Each training script runs in about
15–25 minutes on a laptop CPU, or about a minute on a GPU. No API key is needed.

| File | What it does |
|---|---|
| `code/b6_01_lora_tool_use.py` | baseline test, LoRA training, test again, saves the adapter and the figure |
| `code/b6_01b_error_analysis.py` | loads the adapter and groups the errors by question type |
| `code/b6_01c_better_tool.py` | the same experiment with a tool that takes minutes and seconds separately |
| `../_tools/make_b6_lora.py` | draws the LoRA diagram |
