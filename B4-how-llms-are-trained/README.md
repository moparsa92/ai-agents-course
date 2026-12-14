# Course B4 · How an LLM is trained

How does a next-token predictor become an assistant that follows instructions, refuses
harm, reasons through problems and calls tools? This course follows the three stages:
pretraining at enormous scale, post-training into an assistant, and reinforcement
learning into a reasoning model. Each stage is shown with real models you can run on a
laptop. The results include a few uncomfortable ones, such as fluent and confident
assistants that are wrong about a basic speech-science term.

| Lesson | Topic | Status |
|---|---|---|
| [B4.1](lessons/01-pretraining-and-scaling.md) | Pretraining: data, compute (6ND) and scaling laws | ready for review |
| [B4.2](lessons/02-base-to-assistant.md) | From base model to assistant: chat templates, SFT, RLHF, DPO | ready for review |
| [B4.3](lessons/03-reasoning-models.md) | Reasoning models: chain of thought, RL with verifiable rewards, thinking budgets | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

## Setup

```bash
pip install numpy matplotlib torch transformers
```

B4.2 downloads Qwen2.5-0.5B, Qwen2.5-0.5B-Instruct and Qwen2.5-1.5B-Instruct (about 5 GB
in total). B4.3 downloads Qwen3-0.6B (about 1.5 GB). All of them run on a CPU.
