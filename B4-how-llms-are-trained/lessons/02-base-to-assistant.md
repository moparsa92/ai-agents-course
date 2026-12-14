# Lesson B4.2 · From base model to assistant

*Code for this lesson: [`code/b4_02_base_vs_assistant.py`](../code/b4_02_base_vs_assistant.py).
It needs `pip install torch transformers` and downloads about 5 GB of models the first
time. Runs on a CPU.*

## In plain words

A base model (Lesson B4.1) continues text. An assistant answers you, follows
instructions, stops when it's done, refuses harmful requests, and calls tools in a
fixed format. The step in between is called **post-training**. It is much cheaper than
pretraining, but it decides how a model *behaves*, so it decides whether the model can
be used as an agent at all.

This lesson runs the same network before and after post-training: Qwen2.5-0.5B and
Qwen2.5-0.5B-Instruct. You'll see the special tokens that make a chat, and how little
the weights change. You'll also see something every scientist should know: post-training
teaches a model *how* to answer. It does not teach it what is *true*.

## How it works inside

### 1. The base model, asked a question

Given "In one or two sentences, what is the speech envelope?" as plain text, the base
model continued with:

> The speech envelope is a formal document that outlines the content, structure, and
> style of a speech. It typically includes the title of the speech, the date, the
> speaker's name, the venue…

It didn't stop after two sentences, because it wasn't trained to stop. It treated the
question as the start of some web page. And it confused the term with an envelope you
put a letter in.

With one question-and-answer example in front of the question (**few-shot prompting**),
the base model switched into question–answer format. After one short answer, it wrote a
new question of its own and then got stuck in a loop ("a stimulus event is a stimulus
event is…"). A base model *can* be steered by the shape of the text, and before 2022 that
was the only way to use these models. It is fragile.

### 2. The chat template

The instruct model never sees "a conversation". It sees one string, with special tokens
that mark the roles. This is what the program's message list becomes for Qwen:

```
<|im_start|>system
You are a helpful assistant for neuroscientists.<|im_end|>
<|im_start|>user
In one or two sentences, what is the speech envelope?<|im_end|>
<|im_start|>assistant
```

The model's job is to continue after `assistant`, and to end its turn with `<|im_end|>`.
Every chat model has a template like this. They use different tokens: Llama 3 uses
`<|start_header_id|>`, and OpenAI's models use their own internal format. API providers
apply the template for you. When you run open models yourself, `tokenizer.apply_chat_template`
does it. Tool definitions and tool calls go through the same template, as you'll see
in Lesson B5.1.

### 3. The three stages of post-training

| Stage | Data | What the model learns |
|---|---|---|
| **SFT**: supervised fine-tuning | tens of thousands to millions of example conversations, written by people or by stronger models, in the chat template | the format: answer the question, follow instructions, stop at the end of the turn, call tools in the right syntax |
| **Preference tuning**: RLHF, DPO | pairs of answers to the same prompt, labelled "better" and "worse" by people or by an AI judge with written principles | which answers people prefer: helpful, honest, harmless, well-formatted |
| **RL with verifiable rewards** | problems whose answers a program can check: maths, code with tests, tool tasks | to reason step by step and get the answer right (Lesson B4.3) |

**RLHF** (Christiano et al., 2017; InstructGPT, Ouyang et al., 2022) first trains a
*reward model*, a network that scores an answer the way the human labellers would.
Then it updates the language model with reinforcement learning (PPO) to get higher
reward, with a penalty for moving too far from the SFT model. InstructGPT's 1.3 B model
was preferred by labellers over the 175 B GPT-3 base model. Post-training mattered more
than a 100× difference in size.

**DPO** (Rafailov et al., 2023) gets a similar result without a separate reward model or
RL. A clever rearrangement of the RLHF objective turns it into a simple classification
loss on the preference pairs. It is popular for open models because it is simple and
stable.

**Constitutional AI** (Bai et al., 2022, Anthropic) replaces many human labels with AI
feedback guided by a written list of principles. The model critiques and revises its own
answers, and an AI judge picks between pairs. This is part of how Claude is trained.

### 4. What changed, and what didn't

The instruct model answered in the expected format. But its answer was:

> The speech envelope refers to the enclosed space within which a speaker's words are
> delivered and heard by an audience. It includes everything from the physical
> environment (e.g., room temperature, lighting)…

That is wrong. In speech science, the **envelope** is the slow fluctuation of a speech
signal's amplitude over time, mostly below about 10 Hz. It tracks syllables and
stresses, and auditory cortex follows it (Lesson S4). This 0.5 B model also ignored
"one or two sentences".

The program then runs **Qwen2.5-1.5B-Instruct**, three times larger and trained the same
way. It answered in two sentences and stopped properly. Its answer was also wrong: "the
physical structure of the vocal tract… lips, tongue, teeth, palate". Both were fluent
and both were confident.

Two lessons come from this:

1. **Post-training gives behaviour, not knowledge.** Format, length control and when to
   stop all improved. Domain knowledge comes from pretraining and scale. A niche
   technical term defeats small models. Large frontier models answer it correctly, which
   you can check with any of the assistants from Course A1.
2. **Small local models are attractive for privacy and cost**, for example to process
   participant data on a lab computer. But you must test them on your own terms and
   tasks first. Lesson C8 shows how.

The program also compares the weights. On average a weight matrix changed by only
**4.5%** (at most 11%) between base and instruct. Post-training is a small adjustment
on top of what pretraining built.

### 5. Known side effects of post-training

| Effect | What happens | What to do as a user |
|---|---|---|
| Sycophancy | the model tends to agree with you, because people rate agreement highly | ask for criticism explicitly; don't reveal the answer you hope for |
| Confident tone | it states guesses as facts | ask for sources and uncertainty; verify (Course A1 did) |
| Verbosity | longer answers got higher ratings | ask for a length limit |
| Over-refusal | sometimes refuses harmless scientific requests (toxicology, drug doses in research) | give the research context; rephrase |
| Miscalibration | base models' probabilities are often well calibrated, and RLHF can make them less so (GPT-4 technical report, 2023) | don't read token probabilities from assistants as reliable confidence |

## Every term in one table

| Term | Meaning |
|---|---|
| Post-training | everything after pretraining: SFT, preference tuning, RL |
| Instruct / chat model | a model after post-training, as opposed to the base model |
| Chat template | the exact text format with special tokens that marks system, user, assistant and tool turns |
| System prompt | instructions placed in the system turn, applied to the whole conversation |
| Few-shot prompting | putting worked examples in the prompt |
| SFT | supervised fine-tuning on example conversations |
| Reward model | a network trained to predict human preference scores |
| RLHF, PPO | reinforcement learning from human feedback, and the RL algorithm it usually uses |
| DPO | direct preference optimisation, preference tuning without a reward model |
| Constitutional AI, RLAIF | AI feedback guided by written principles |
| Sycophancy | telling users what they want to hear |

## Hands-on

```bash
python code/b4_02_base_vs_assistant.py
```

Then:

1. Replace the question with a term from your own field. Do the 0.5 B and 1.5 B models
   get it right?
2. Give the base model a better few-shot prompt: three examples instead of one. Does
   the loop go away?
3. Ask the instruct model the same question with the system prompt removed. Does the
   answer change?
4. Ask one of the large assistants from Course A1 the same question, and compare.

## Common mistakes

- **Sending raw text to a chat model** or a chat template to a base model. Use the right
  input for each.
- **Writing the chat template by hand** for an open model. Small mistakes, such as a
  missing newline or a missing end token, quietly degrade quality. Use
  `apply_chat_template`.
- **Taking a fluent, well-formatted answer as evidence that it is correct.**
- **Choosing a small local model for privacy** without testing it on your own domain.

## Exercises

1. In your own words, what does each of SFT, RLHF and DPO add?
2. Why did the base model keep writing after its answer?
3. InstructGPT 1.3 B was preferred over GPT-3 175 B. What does that say about what users
   value?
4. Write a system prompt for a lab assistant agent that reduces sycophancy. Test it on a
   flawed analysis plan.
5. The weights changed by only 4.5% on average. Why can such a small change alter the
   behaviour so much?

## Read more

1. Ouyang, L. et al. (2022). Training language models to follow instructions with
   human feedback (InstructGPT). [arXiv:2203.02155](https://arxiv.org/abs/2203.02155).
2. Christiano, P. et al. (2017). Deep reinforcement learning from human preferences.
   [arXiv:1706.03741](https://arxiv.org/abs/1706.03741).
3. Rafailov, R. et al. (2023). Direct preference optimization.
   [arXiv:2305.18290](https://arxiv.org/abs/2305.18290).
4. Bai, Y. et al. (2022). Constitutional AI: harmlessness from AI feedback.
   [arXiv:2212.08073](https://arxiv.org/abs/2212.08073).
5. Sharma, M. et al. (2023). Towards understanding sycophancy in language models.
   [arXiv:2310.13548](https://arxiv.org/abs/2310.13548).
6. Qwen Team (2024). Qwen2.5 technical report. [arXiv:2412.15115](https://arxiv.org/abs/2412.15115).
7. Hugging Face, chat templates documentation:
   [huggingface.co/docs/transformers/chat_templating](https://huggingface.co/docs/transformers/chat_templating).

Next: [B4.3 · Reasoning models](03-reasoning-models.md)
