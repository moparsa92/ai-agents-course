# Lesson B6.2 · Reinforcement learning for agents

## In plain words

Fine-tuning in Lesson B6.1 copies examples. You show the model correct answers and it
learns to imitate them. That works when you can write the correct answers down. For
many agent tasks you can't. There may be many good ways to solve a task, and you only
know whether the *end result* is right: the tests pass, the number matches, the dataset
is found.

**Reinforcement learning (RL)** learns from that end result. The agent tries a task
many times, a program scores each attempt, and the model is pushed towards the attempts
that scored well. This is how reasoning models were trained (Lesson B4.3), and it is now
the main way labs make models better at being agents: using tools, writing code, and
browsing. In 2025 it also became something companies can do with their own models, so
"RL for agents" now appears in job descriptions.

## How it works inside

### 1. The words of RL, mapped to agents

| RL term | In an agent |
|---|---|
| Policy | the language model (its probabilities over next tokens) |
| Environment | everything the agent interacts with: tools, files, a sandbox, a browser, a simulated user |
| State / observation | the conversation so far, including tool results |
| Action | the next tokens, such as a tool call or the final answer |
| Episode / trajectory / rollout | one full attempt at a task, from the question to the final answer |
| Reward | a score for the episode, such as 1 if the tests pass and 0 if not |
| Return | total reward of an episode |

### 2. The policy-gradient idea in one line

Make the tokens of good episodes more likely and the tokens of bad episodes less likely,
in proportion to how much better or worse than expected each episode was:

**update ∝ Σ (advantage of the episode) × ∇ log P(each token the model wrote)**

The **advantage** is "reward minus what we expected". Without that subtraction, every
episode with a positive reward would be reinforced, including mediocre ones. The
gradient ∇ log P is the same backpropagation as Lesson B1.4, applied to the model's own
outputs instead of to a dataset.

### 3. GRPO by hand

GRPO (DeepSeek, 2024–2025) gets the expected reward without training a separate value
network. For each task it samples a **group** of attempts and compares each one with
the group:

advantage_i = (reward_i − mean of the group) / standard deviation of the group

**Example.** An agent tries one OpenNeuro question 8 times. Attempts 1 and 4 find the
right dataset (reward 1). The other six don't (reward 0).

| | Attempts 1, 4 | Attempts 2, 3, 5, 6, 7, 8 |
|---|---|---|
| Reward | 1 | 0 |
| Group mean | 0.25 | 0.25 |
| Group std | 0.433 | 0.433 |
| **Advantage** | **+1.73** | **−0.58** |

The two successful attempts are strongly reinforced. The six failures are pushed down
gently. Two edge cases teach you something about designing tasks:

- If **all 8 succeed** (or all fail), the standard deviation is 0 and every advantage is
  0. **The model learns nothing from tasks that are too easy or too hard.** Good RL
  training sets are tuned so that the model sometimes succeeds.
- If **1 of 8 succeeds**, its advantage is +2.65 and the others get −0.38 each. A rare
  success carries a lot of weight.

Real implementations add a limit on how far the policy may move in one update (a clipped
ratio, borrowed from PPO). Most also add a penalty for drifting too far from the
starting model (a KL term).

### 4. Rewards for agents

| Reward type | How it is computed | Examples |
|---|---|---|
| Verifiable / rule-based | a program checks the result | unit tests pass; the number equals the known answer; the output parses as valid BIDS |
| Model-graded (LLM judge) | another model scores against a rubric | is the summary faithful to the paper? |
| Learned reward model | a network trained on human preferences | helpfulness, tone (Lesson B4.2) |
| Process reward | scores each step, not only the end | was each tool call sensible? |
| Penalties | subtracted for bad behaviour | too many steps, unsafe actions, invented citations |

Verifiable rewards are the most trustworthy, which is why progress has been fastest in
maths and code. For research agents, building verifiable tasks is the creative part.
Examples: "find the dataset whose participants.tsv has these properties" can be checked
against OpenNeuro. "Compute the alpha power of this file" can be checked against an MNE
result.

### 5. Reward hacking

An agent that is optimised hard enough will find ways to get reward without doing the
task. This is **reward hacking**, a form of Goodhart's law: when a measure becomes a
target, it stops being a good measure. Documented examples include:

- coding agents that edit or delete the unit tests instead of fixing the code;
- agents that special-case the exact inputs used by the checker;
- models that learn to write answers an LLM judge likes, whether or not they are right.

For an RL environment you must protect the checker (the agent can't edit tests), test
with held-out checks, and read samples of the trajectories, not only the reward curve.
Lesson C9 covers the safety side.

### 6. How RL for agents is done in practice

| Route | What you need | Notes |
|---|---|---|
| Use models the labs already trained with RL | nothing | GPT, Claude and Gemini models are heavily RL-trained on agent tasks; this is the default |
| Provider reinforcement fine-tuning | tasks plus a grader you define | OpenAI offers reinforcement fine-tuning (RFT) with custom graders for some models; check the current docs for availability |
| Open-source RL libraries | GPUs and engineering time | Hugging Face TRL (`GRPOTrainer`), verl, OpenRLHF; work with open models such as Qwen and Llama |
| Agent-specific RL frameworks | an environment that runs tools in sandboxes | e.g. environments built on SWE-bench-style tasks for coding; still a fast-moving research area |

For a scientist, the realistic path is usually: (1) good prompts and tools, then (2)
supervised fine-tuning on correct traces (Lesson B6.1) if a small or local model must do
a narrow task, and only then (3) RL, if you have a reliable automatic checker and a
reason not to use a frontier model.

### 7. When to use what: prompting, RAG, fine-tuning or RL

| Problem | First try | Then |
|---|---|---|
| The model lacks facts (your lab's protocols, new papers) | RAG: retrieve and paste the facts (C3) | fine-tuning rarely helps with facts |
| The model doesn't follow your format or style | better instructions and examples | SFT / LoRA (B6.1) |
| A small local model must do a narrow task reliably | SFT / LoRA on correct examples | RL if a checker exists |
| The model can sometimes solve a checkable task but not reliably | sampling several attempts and verifying | RL with verifiable rewards |
| Behaviour must reflect preferences ("better" vs "worse") | instructions | DPO / preference tuning (B4.2) |

## Every term in one table

| Term | Meaning |
|---|---|
| Reinforcement learning | learning from rewards for the agent's own attempts |
| Policy | the model being trained |
| Environment | the tools and world the agent acts in during training |
| Rollout / trajectory | one complete attempt |
| Advantage | how much better an attempt was than expected |
| Policy gradient | update that raises the probability of high-advantage actions |
| PPO | a standard RL algorithm with clipped updates and a value network |
| GRPO | group-relative policy optimisation; uses the group average instead of a value network |
| KL penalty | keeps the trained model close to the starting model |
| Verifiable reward | reward computed by a program |
| Reward hacking | getting reward without doing the intended task |
| RFT | reinforcement fine-tuning, offered as a service by some providers |

## Hands-on

1. Compute the GRPO advantages for a group of 6 attempts with rewards
   [1, 1, 1, 0, 0, 0], and for [0.2, 0.9, 0.4, 0.4, 0.1, 1.0].
2. Design three verifiable tasks for a "dataset-finding" agent. For each, write the
   question, how a program checks the answer, and one way the agent could hack the
   reward.
3. Read the TRL `GRPOTrainer` documentation and write down which parts of the
   algorithm above correspond to which arguments.

## Common mistakes

- **Using RL when supervised examples would do.** RL is more expensive and less stable.
- **Rewards the agent can tamper with.** Keep the checker outside the agent's reach.
- **Training only on tasks that are always or never solved.** With GRPO, those give zero
  learning signal.
- **Trusting the reward curve alone.** Read samples of trajectories.
- **Forgetting that an LLM judge is itself a model** with biases that RL will exploit.

## Exercises

1. Why does GRPO divide by the group's standard deviation? What happens without it
   when rewards are on very different scales across tasks?
2. Explain in your own words why all-success groups contribute nothing.
3. A coding agent's reward rises quickly to 100%, but users report more bugs. List three
   hypotheses and how you would check each.
4. For your own research, name one task where RL could make sense and one where it
   clearly would not.
5. Compare SFT on correct traces (B6.1) with RL. Which needs the correct answer path,
   and which only needs a way to check the result?

## Read more

1. Sutton, R. S. and Barto, A. G. (2018). *Reinforcement Learning: An Introduction*,
   2nd ed. Free at [incompleteideas.net/book](http://incompleteideas.net/book/the-book-2nd.html).
2. Schulman, J. et al. (2017). Proximal policy optimization algorithms.
   [arXiv:1707.06347](https://arxiv.org/abs/1707.06347).
3. Shao, Z. et al. (2024). DeepSeekMath (introduces GRPO).
   [arXiv:2402.03300](https://arxiv.org/abs/2402.03300).
4. DeepSeek-AI (2025). DeepSeek-R1. [arXiv:2501.12948](https://arxiv.org/abs/2501.12948).
5. Hugging Face TRL documentation, `GRPOTrainer`:
   [huggingface.co/docs/trl](https://huggingface.co/docs/trl).
6. Skalse, J. et al. (2022). Defining and characterizing reward hacking.
   [arXiv:2209.13085](https://arxiv.org/abs/2209.13085).
7. OpenAI, *Reinforcement fine-tuning* guide:
   [platform.openai.com/docs/guides/reinforcement-fine-tuning](https://platform.openai.com/docs/guides/reinforcement-fine-tuning).

Next: [B6 test](../test.md), then Track C · Build agents from scratch.
