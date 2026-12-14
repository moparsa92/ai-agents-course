# Lesson B4.3 · Reasoning models

*Code for this lesson: [`code/b4_03_reasoning.py`](../code/b4_03_reasoning.py). It needs
`pip install torch transformers` and downloads Qwen3-0.6B (about 1.5 GB). With thinking
switched on it takes several minutes on a CPU.*

## In plain words

A Transformer does a fixed amount of computation per token (Lesson B3.2). For a hard
problem, that may not be enough to jump straight to the answer. A **reasoning model**
gets around this by writing out its thinking first, often thousands of tokens of it,
and only then giving the answer. Every token it writes is another full pass through the
network, so writing more means computing more. This is called **test-time compute**.

OpenAI's o1 (2024) made this approach famous. DeepSeek-R1 (2025) showed openly how to
train it: reinforcement learning on problems whose answers a program can check. Today
the "thinking" or "extended thinking" modes of ChatGPT, Claude and Gemini all work this
way, and most strong agents use a reasoning model to plan.

## The experiment

The program gives Qwen3-0.6B, a small open model that can think or not think, a
practical EEG question:

> An EEG recording lasts 7 minutes and 24 seconds and is sampled at 512 Hz. We cut it
> into non-overlapping 2-second epochs and reject 13 of them for artefacts. How many
> epochs are left, and how many samples per channel do they contain in total?

The correct answer is 444 s / 2 = 222 epochs, minus 13 = **209 epochs**, and 209 × 1,024
= **214,016 samples**.

| Mode | Tokens written | Time on a 4-core CPU | Answer |
|---|---|---|---|
| Thinking **off** | 311 | 30 s | 209 epochs ✓, **228,000 samples ✗** |
| Thinking **on** | 2,986, of which 2,518 hidden reasoning | 382 s | 209 epochs ✓, **214,016 samples ✓** |

Without thinking, the model made two mistakes in the second number. It counted the
samples of the whole recording instead of the epochs that were kept, and then it
miscalculated 512 × 444 (which is 227,328) as "228,000". With thinking, it converted the
units, checked itself ("Wait, actually, let me double-check that"), computed 1,024
samples per epoch, and got both numbers right.

This is one run of one problem, with random sampling, so it is an illustration, not
a measurement. Exercise 3 asks you to repeat it and count. The pattern itself is
well established: reasoning improves accuracy on multi-step problems, and it costs
about ten times more tokens and time.

## How it works inside

### 1. Chain of thought, before training for it

Wei and colleagues (2022) showed that adding worked examples *with their reasoning*
to a prompt made large models much better at maths word problems. Kojima and colleagues
(2022) found that simply adding "Let's think step by step" helped. **Self-consistency**
(Wang et al., 2022) samples several chains of thought and takes the majority answer.
These are prompting tricks, and they work with any model (Lesson C4).

### 2. Training a model to reason: RL with verifiable rewards

DeepSeek-R1's recipe (DeepSeek-AI, 2025):

1. Take a strong base model.
2. Give it thousands of problems whose answers a program can check: maths with a known
   number, code with unit tests.
3. For each problem, sample a group of answers, each written as
   `<think> … </think> answer`.
4. Reward is 1 if the final answer is correct and 0 if not, plus a small reward for the
   right format. No human labels the reasoning.
5. Update the model so that answers better than the group average become more likely
   and worse ones less likely. The algorithm is called **GRPO** (group relative policy
   optimisation).

In the version trained with RL alone (R1-Zero), accuracy on AIME 2024 maths problems
rose from 15.6% to 71.0% during training. The model's reasoning also got longer, and
behaviours such as re-checking and trying another approach appeared without anyone
programming them. The authors describe one such moment as the model saying, in effect,
"wait, let me re-evaluate". The final R1 adds some supervised examples to make the
reasoning readable, plus a general post-training stage.

This is the same idea as AlphaEvolve in Lesson A7.1: **when a computer can check the
answer, search and learning can go much further than human labels allow.**

### 3. Thinking budgets

| Product | How it is controlled |
|---|---|
| OpenAI (o-series, GPT-5 family) | a `reasoning effort` setting (minimal / low / medium / high) |
| Claude | "extended thinking" with a token budget for thinking |
| Gemini | a `thinking budget` in tokens; some models can switch it off |
| Qwen3, DeepSeek | open models; Qwen3 switches with `enable_thinking`, as in the program |

Lesson C1 shows the exact API parameters. Thinking tokens are billed as output tokens,
even when you don't see them.

### 4. Reasoning models in agents

| Use | Why reasoning helps |
|---|---|
| Planning a multi-step task | it can try out the plan internally before acting |
| Choosing the right tool and arguments | fewer wrong calls, and each wrong call costs a loop iteration |
| Debugging code and analyses | it can trace the error step by step |
| Interleaved thinking | some models think *between* tool calls, reading each result before deciding the next step (Lesson C2) |

The cost is real. In our experiment thinking took 10× the tokens and 13× the time. A
common design is to use a reasoning model for the planner and a fast model for simple
steps such as extraction and formatting (Lesson C6).

### 5. Can you trust the written reasoning?

Not completely. Several studies show that the visible chain of thought is not always
a faithful account of how the model reached its answer. Turpin and colleagues (2023)
biased models with hints in the prompt. The models followed the hints, but their stated
reasoning didn't mention them. Anthropic researchers (Chen et al., 2025) found that
reasoning models also often fail to mention hints they used. For a scientist, the rule
is the same as for a student's lab report. The reasoning is useful for finding errors.
It is not proof. Verify the result, as Track A did with the OpenNeuro participant counts.

## Every term in one table

| Term | Meaning |
|---|---|
| Chain of thought (CoT) | intermediate reasoning written before the answer |
| Reasoning / thinking model | a model trained to produce long chains of thought before answering |
| Test-time compute | extra computation spent while answering, as opposed to during training |
| Thinking budget, reasoning effort | settings that limit how much the model thinks |
| Verifiable reward | a reward computed by a program that checks the answer |
| GRPO | DeepSeek's RL algorithm: compare each answer with the average of its group |
| Outcome / process reward | rewarding only the final answer, or each step |
| Self-consistency | sampling several reasoning chains and voting |
| Faithfulness | whether the written reasoning reflects what actually drove the answer |

## Hands-on

```bash
python code/b4_03_reasoning.py
```

Then:

1. Replace the problem with a calculation from your own work: filter order and
   transition band, number of permutations, or sample size.
2. Change the seed and run thinking-off five times. How often is it right?
3. Ask a reasoning model from Course A1 the same question with thinking on and off,
   and compare cost and time.

## Common mistakes

- **Using a reasoning model for everything.** It is slow and expensive for simple
  steps. Use a fast model for those.
- **Setting very low thinking budgets on hard problems** and blaming the model.
- **Treating the visible reasoning as an audit trail.** It is a hint, not proof.
- **Ignoring the cost of hidden tokens** when budgeting an agent.

## Exercises

1. Why does writing more tokens give a Transformer more computation per problem?
2. GRPO compares each answer with its group's average. Why is that useful when the
   reward is only 0 or 1?
3. Run the program 10 times in each mode (change the seed). Report the accuracy and its
   uncertainty (Lesson B1.5).
4. Name one research task where a verifiable reward is easy to define, and one where it
   is hard.
5. A reasoning model's chain of thought says it checked the units, but the answer has a
   unit error. What does this tell you about faithfulness?

## Read more

1. Wei, J. et al. (2022). Chain-of-thought prompting elicits reasoning in large language
   models. [arXiv:2201.11903](https://arxiv.org/abs/2201.11903).
2. Kojima, T. et al. (2022). Large language models are zero-shot reasoners.
   [arXiv:2205.11916](https://arxiv.org/abs/2205.11916).
3. Wang, X. et al. (2022). Self-consistency improves chain of thought reasoning.
   [arXiv:2203.11171](https://arxiv.org/abs/2203.11171).
4. DeepSeek-AI (2025). DeepSeek-R1: incentivizing reasoning capability in LLMs via
   reinforcement learning. [arXiv:2501.12948](https://arxiv.org/abs/2501.12948); also in
   *Nature* (2025).
5. Lightman, H. et al. (2023). Let's verify step by step (process rewards).
   [arXiv:2305.20050](https://arxiv.org/abs/2305.20050).
6. Snell, C. et al. (2024). Scaling LLM test-time compute optimally can be more effective
   than scaling model parameters. [arXiv:2408.03314](https://arxiv.org/abs/2408.03314).
7. Turpin, M. et al. (2023). Language models don't always say what they think.
   [arXiv:2305.04388](https://arxiv.org/abs/2305.04388).
8. Chen, Y. et al. (2025). Reasoning models don't always say what they think.
   [arXiv:2505.05410](https://arxiv.org/abs/2505.05410).
9. Qwen Team (2025). Qwen3 technical report. [arXiv:2505.09388](https://arxiv.org/abs/2505.09388).

Next: [B4 test](../test.md), then Course B5 · From LLM to agent.
