# Course B3 · The Transformer, layer by layer

This is the course where the black box opens. Every large language model behind
today's agents, from GPT and Claude to Gemini, Llama and Qwen, is a Transformer. Here you
compute attention by hand, measure what real attention heads in GPT-2 do, rebuild GPT-2
from its raw weights, train your own small GPT from random numbers, and watch a
prediction form layer by layer during generation.

Every number in these lessons comes from running the code on the real models.

| Lesson | Topic | Status |
|---|---|---|
| [B3.1](lessons/01-attention.md) | Attention by hand, and what GPT-2's 144 heads do | ready for review |
| [B3.2](lessons/02-transformer-block.md) | The Transformer block, and GPT-2's 124,439,808 parameters one by one | ready for review |
| [B3.3](lessons/03-train-a-tiny-gpt.md) | Build and train a tiny GPT on Shakespeare | ready for review |
| [B3.4](lessons/04-generation.md) | How a model generates: temperature, top-p, KV cache, logit lens | ready for review |
| [Test](test.md) | 12 questions with an answer key | ready for review |

## Setup

```bash
pip install numpy torch transformers matplotlib
```

GPT-2 small (about 550 MB) downloads from Hugging Face the first time. B3.3 downloads
the 1 MB tiny-Shakespeare text from GitHub.
