# Lesson B6.1 · Fine-tuning a model to use a tool, with LoRA

## In plain words

In Lesson B5.1 a small model was asked a question about an EEG recording. Sometimes it
called the tool correctly and sometimes it invented the answer. Prompting can only go so
far with a small model. The next step is to **change the model's weights** so that the
behaviour you want becomes its habit. That is fine-tuning.

Full fine-tuning updates every weight. For a 0.5-billion-parameter model that means
holding the weights, their gradients and two Adam statistics for each of them in memory,
and saving a new 2 GB copy of the model at the end. For a 70-billion-parameter model it
needs a cluster.

**LoRA** (Low-Rank Adaptation, Hu et al., 2021) is the trick almost everyone uses
instead. It freezes the original weights and trains a small correction beside each
weight matrix. In this lesson we:

1. measure how well Qwen2.5-0.5B-Instruct calls an `epoch_calculator` tool on 50 new
   questions;
2. write 320 correct example conversations by program (synthetic agent traces);
3. train LoRA adapters for 80 steps on a laptop CPU;
4. measure again, then look at every remaining error and ask *why*.

The result is a useful surprise. Fine-tuning fixed what it was supposed to fix, and the
errors that were left taught us more about **tool design** than about training.

![LoRA on one weight matrix](../figures/lora.png)

## How it works inside

### 1. Why a small correction is enough

A weight matrix `W` in a transformer (Lesson B3.2) maps an input vector `x` to an
output: `y = W x`. Fine-tuning finds a change `ΔW` so that the new output is
`(W + ΔW) x`.

Hu and colleagues built on a finding by Aghajanyan et al. (2020): when a pre-trained
model is adapted to a new task, the change it needs has a low *intrinsic dimension*. In
plain words, the useful change lives in a few directions, not in all 802,816 numbers of
the matrix. So they wrote the change as a product of two thin matrices:

```
ΔW = (α / r) · B A        A is r × d_in,   B is d_out × r,   r is small (8, 16, 64)
```

For the `q_proj` matrix of Qwen2.5-0.5B, `d_in = d_out = 896`. With `r = 16`:

| | Shape | Numbers |
|---|---|---|
| W (frozen) | 896 × 896 | 802,816 |
| A (trained) | 16 × 896 | 14,336 |
| B (trained) | 896 × 16 | 14,336 |
| A + B | | 28,672, which is 3.6% of W |

`A x` squeezes the 896-number input into 16 numbers. `B` expands those 16 back to 896.
The product `B A` is a full 896 × 896 matrix, but its **rank** is at most 16: it can only
push the output along 16 directions. That is the "low-rank" in the name.

Three details matter in practice:

- **B starts at zero, A starts random.** So at step 0, `B A = 0` and the model is
  *exactly* the original model. Training starts from the working model, not from noise.
- **α (alpha) is a volume knob.** The update is scaled by `α / r`. We used `α = 32`,
  `r = 16`, so the scale is 2. A common rule is `α = 2r`. If you change `r`, the scale
  keeps the size of the update roughly comparable.
- **After training you can merge.** `W' = W + (α/r) B A` is an ordinary matrix of the
  same shape. The merged model runs at exactly the original speed. If you keep them
  separate, you can load one base model and swap many small adapters (one per lab task,
  say) in and out.

### 2. Where the adapters go

Each of Qwen2.5-0.5B's 24 layers has seven linear layers: the four in attention
(`q_proj`, `k_proj`, `v_proj`, `o_proj`) and the three in the MLP (`gate_proj`,
`up_proj`, `down_proj`). They have different shapes. The model uses grouped-query
attention, so `k_proj` and `v_proj` output only 128 numbers, and the MLP widens to 4,864.
The LoRA parameters per layer with `r = 16` are:

| Matrix | Shape (out × in) | LoRA numbers: r × (in + out) |
|---|---|---|
| q_proj, o_proj | 896 × 896 | 28,672 each |
| k_proj, v_proj | 128 × 896 | 16,384 each |
| gate_proj, up_proj | 4,864 × 896 | 92,160 each |
| down_proj | 896 × 4,864 | 92,160 |
| **one layer** | | **366,592** |

24 layers × 366,592 = **8,798,208** trainable numbers. The script prints exactly this:

```
LoRA: training 8,798,208 of 502,830,976 parameters (1.75%)
```

(The total includes the LoRA numbers themselves. The base model has 494,032,768.) The
saved adapter file is 35,237,104 bytes, about 35 MB in float32. The base model is not
copied.

The original LoRA paper put adapters only on the attention matrices. Later work,
including QLoRA (Dettmers et al., 2023), found that adapting **all** linear layers works
better for the same budget, and that is now the default advice.

### 3. The training data: synthetic agent traces

You cannot fine-tune without examples. For tool use, each example is a conversation:
system prompt, tool schema, user question, and the ideal assistant reply, which here is a
single tool call. We generate them by program, so every answer is known to be correct:

```python
dur_text = random.choice([f"{m} minutes and {s} seconds", f"{m} min {s} s",
                          f"{m*60+s} seconds", f"{m}:{s:02d} (min:s)"])
ep_text  = random.choice([f"{ep}-second", f"{int(ep*1000)} ms"])
args = {"duration_s": m*60 + s, "sfreq": sf, "epoch_s": ep, "rejected": rej}
```

Four ways to write the recording length, two ways to write the epoch length, three
question templates, and random numbers. We made 320 for training and 50 for testing, and
removed any test question that also appeared in training.

This is a real method. Labs and companies build tool-use training sets in the same way,
with a program or a larger model writing the traces and a checker keeping only the
correct ones. The danger is also real: the model learns the *templates*. A question
phrased in a way the generator never produced may not benefit. Exercise 3 asks you to
test exactly this.

### 4. Loss only on the answer

The training input is the prompt plus the ideal reply, run through the chat template
(Lesson B4.2). We only want the model to learn to *write the reply*, not to predict the
system prompt or the tool schema. So the labels for the prompt tokens are set to -100,
which PyTorch's cross-entropy ignores:

```python
labels = [-100] * len(prompt_ids) + answer_ids    # loss only on the answer
```

This is called **completion-only loss** or **loss masking**. Without it, most of the
gradient would be spent on memorising the long, identical system prompt.

Training settings: AdamW, learning rate 2e-4 (LoRA tolerates much higher rates than full
fine-tuning, where 1e-5 is typical), batch of 4 examples, one pass over the 320 examples
(80 steps), dropout 0.05 on the LoRA input. On a CPU each step took about 10 seconds.
The loss on the answer tokens fell from 0.33 to between 0.01 and 0.07 (left panel below).

### 5. Results on 50 questions the model never saw

![LoRA results](../figures/lora-results.png)

| | Calls the tool | All four arguments correct |
|---|---|---|
| Before (prompt only) | 40 / 50 | 5 / 50 |
| After LoRA, 80 steps | **50 / 50** | **18 / 50** |

Before training, the model skipped the tool on 10 questions, and 35 of its 40 tool calls
had at least one wrong argument. The most common mistake was copying "1000 ms" as
`"epoch_s": 1000`, even though the schema says SECONDS:

```
Q: ... 1357 seconds, sampled at 250 Hz. With 1000 ms epochs and 13 rejected ...
before: {"duration_s": 1357, "sfreq": 250, "epoch_s": 1000, "rejected": 13}   WRONG
after:  {"duration_s": 1357, "sfreq": 250, "epoch_s": 1,    "rejected": 13}   correct
```

After 80 steps it always calls the tool, and the milliseconds problem is gone.

### 6. Read the errors, not just the score

18 out of 50 is better, but it is not good. A score alone tells you nothing about *what*
to fix. The script `b6_01b_error_analysis.py` sorts the 50 test questions by how the
recording length was written, and counts which argument was wrong:

| Length written as | Correct after LoRA | Wrong argument |
|---|---|---|
| "1357 seconds" | **12 / 12** | none |
| "25 minutes and 49 seconds" / "25 min 49 s" | 3 / 30 | `duration_s` every time |
| "23:14 (min:s)" | 3 / 8 | `duration_s` every time |

Every remaining error is the same error: the conversion `60 × m + s`.

```
25 min 49 s   model: 1589   correct: 1549
23:14         model: 1494   correct: 1394
```

The format, the tool name, the sampling rate, the epoch length in seconds and the number
of rejected epochs were all right. The model is a 0.5B network doing two-digit
multiplication and addition in its head, one token at a time. You saw in B4.3 that even
reasoning models need many tokens to do arithmetic reliably. Eighty steps of LoRA cannot
install an arithmetic unit.

**Fine-tuning teaches behaviour and conventions. It does not teach reliable
computation.**

### 7. The fix is in the tool, not the model

The `epoch_calculator` tool asked for `duration_s`, so the model had to do the conversion
before it could call the tool. That is a design flaw. The whole point of a tool is that
the *program* does the arithmetic.

`b6_01c_better_tool.py` runs the identical experiment (same seed, same 320 and 50
questions, same LoRA settings, same 80 steps) with one change to the schema: the length
is given as two numbers, `duration_min` and `duration_sec`, exactly as people write it.
A question that gives only seconds uses `duration_min: 0`. Now the model only has to
copy numbers out of the question.

| Tool design | Before LoRA | After LoRA |
|---|---|---|
| `duration_s` (model converts) | 5 / 50 | 18 / 50 |
| `duration_min` + `duration_sec` (tool converts) | 4 / 50 | **50 / 50** |

![Results with the better tool](../figures/lora-results-split.png)

Two things happened, and both are worth understanding.

**Before training, the new tool was slightly *worse* (4 instead of 5).** The model had
never seen this schema, and it improvised. For "865 seconds" it wrote
`"duration_min": 865, "duration_sec": 865 / 60`, which is not even valid JSON. For
"1357 seconds" it wrote `"duration_min": 6, "duration_sec": 1357`. A better tool does
not help a model that has not learned how to use it.

**After the same 80 training steps, every one of the 50 test questions was correct.**
All four ways of writing the length, both ways of writing the epoch length, every
template. The training loss also went lower (mostly below 0.01, against 0.01 to 0.07 before),
because copying numbers is a much easier pattern to learn than doing arithmetic.

So the answer is neither "fine-tune" nor "fix the tool". It is both: design the tool so
that the model only has to copy and choose, and then teach the model the convention.

This is the most transferable lesson in the course for anyone building agents in a lab:

- Let tools accept data in the form it appears in the world (minutes and seconds,
  milliseconds, channel names), and convert inside the tool.
- Never ask the model to compute an argument when a program can compute it.
- Before you spend GPU hours on training, read twenty errors. Often the cheapest fix is
  in the schema, the description or the prompt.

### 8. How people actually fine-tune

The script in this lesson is written out in plain PyTorch so that nothing is hidden. In
practice you would use one of these:

| Route | What it is | When to use it |
|---|---|---|
| Hugging Face **PEFT** + **TRL** (`SFTTrainer`) | the libraries under this lesson; TRL handles chat templates, packing and loss masking | open models, your own GPU or a cloud GPU |
| **Unsloth** | faster, memory-saving LoRA and QLoRA for popular open models | a single consumer GPU, or free Colab |
| **Axolotl**, **LLaMA-Factory** | fine-tuning driven by a config file | repeatable runs with many settings |
| **QLoRA** | the base model is stored in 4-bit, the LoRA adapters train in 16-bit | large models on small GPUs: a 7–8B model fits on one 24 GB card |
| OpenAI fine-tuning API | upload JSONL conversations, get a fine-tuned model ID | closed models; supports tool-call examples |
| Google Vertex AI, Amazon Bedrock, Azure AI Foundry | managed fine-tuning for the models each cloud hosts | when your organisation already lives on that cloud (Track E) |

Claude models cannot be fine-tuned by the public through Anthropic's own API. Some
fine-tuning of Claude models has been offered through Amazon Bedrock; check the current
Bedrock documentation before planning around it.

A tool-use training example in the JSONL format used by the OpenAI API and by TRL looks
like this (one line per example, shown wrapped):

```json
{"messages": [
  {"role": "system", "content": "You are an EEG analysis assistant. Always use the tool for calculations."},
  {"role": "user", "content": "We recorded EEG for 25 min 49 s at 500 Hz ..."},
  {"role": "assistant", "tool_calls": [{"type": "function", "function": {
      "name": "epoch_calculator",
      "arguments": "{\"duration_s\": 1549, \"sfreq\": 500, \"epoch_s\": 2, \"rejected\": 7}"}}]}],
 "tools": [ ...the same schema the agent will see... ]}
```

### 9. When to fine-tune at all

| Problem | First try | Fine-tune when |
|---|---|---|
| Model doesn't know facts from your papers | retrieval (RAG, Track C) | almost never for facts: they change, and RAG can cite |
| Wrong output format | a clearer schema, examples in the prompt, strict mode | the prompt is long and costly, or a small model must run locally |
| Wrong conventions (units, labels, lab jargon) | description and examples | you have hundreds of examples and the errors persist |
| Unreliable arithmetic or logic | **move it into a tool** | don't |
| You want a small cheap model to copy a big one on a narrow task | | yes: this is *distillation*, a very common use |
| Long tasks with a checkable result | | consider RL (Lesson B6.2) |

## Hands-on

```bash
pip install torch transformers peft matplotlib
cd B6-fine-tuning-and-rl/code
python b6_01_lora_tool_use.py ../figures     # about 15–25 minutes on a CPU
python b6_01b_error_analysis.py              # loads the saved adapter, groups the errors
python b6_01c_better_tool.py ../figures      # same experiment with the better tool
```

On a GPU, add `.to("cuda")` to the model and the inputs and it takes about a minute.
Greedy decoding is deterministic, but the exact count can move by one or two questions
across PyTorch versions and hardware.

## Common mistakes

- **Training on the whole sequence.** Without loss masking the model spends its updates
  on the system prompt.
- **A different template at training and at use.** If you train with one chat template
  and serve with another, or train without the tool schema and serve with it, the gain
  disappears. Always build training prompts with the same `apply_chat_template` call.
- **Testing on the training questions.** We removed overlaps. With templated data you
  should also test with phrasings the generator never used.
- **Only reporting accuracy.** Read the errors. Here they all pointed at one argument.
- **Expecting fine-tuning to add knowledge.** It is poor at that. Use retrieval.
- **Forgetting.** Heavy fine-tuning on a narrow task can damage other skills. LoRA with
  small rank and few steps limits the damage, and keeping the base model separate means
  you can always switch the adapter off.

## Exercises

1. Compute by hand the LoRA parameter count for `r = 8`, adapters on `q_proj` and
   `v_proj` only (the setting from the original paper). What percentage of the model is
   that?
2. Train with `r = 4` and with `r = 64`. Does the score change? What about the training
   time and the adapter size?
3. Write five questions in a style the generator never produced ("the session lasted
   just under half an hour, 29 min 40 s ..."). Does the fine-tuned model still help?
4. Remove the loss mask (train on the whole sequence) and compare the result after the
   same 80 steps.
5. Add a sixth argument to the tool, `overlap` (fraction from 0 to 0.9). Change the
   generator and the tool, retrain, and report what the errors look like.

## Read more

1. Hu, E. J. et al. (2021). LoRA: Low-rank adaptation of large language models.
   [arXiv:2106.09685](https://arxiv.org/abs/2106.09685).
2. Aghajanyan, A., Zettlemoyer, L. and Gupta, S. (2020). Intrinsic dimensionality
   explains the effectiveness of language model fine-tuning.
   [arXiv:2012.13255](https://arxiv.org/abs/2012.13255).
3. Dettmers, T. et al. (2023). QLoRA: Efficient finetuning of quantized LLMs.
   [arXiv:2305.14314](https://arxiv.org/abs/2305.14314).
4. Schick, T. et al. (2023). Toolformer: Language models can teach themselves to use
   tools. [arXiv:2302.04761](https://arxiv.org/abs/2302.04761).
5. Patil, S. G. et al. (2023). Gorilla: Large language model connected with massive APIs.
   [arXiv:2305.15334](https://arxiv.org/abs/2305.15334).
6. Biderman, D. et al. (2024). LoRA learns less and forgets less.
   [arXiv:2405.09673](https://arxiv.org/abs/2405.09673).
7. Hugging Face PEFT and TRL documentation:
   [huggingface.co/docs/peft](https://huggingface.co/docs/peft),
   [huggingface.co/docs/trl](https://huggingface.co/docs/trl).

Next: [Lesson B6.2 · Reinforcement learning for agents](02-reinforcement-learning-for-agents.md).
