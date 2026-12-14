# Lesson B4.1 · Pretraining and scaling laws

*Code for this lesson: [`code/b4_01_scaling.py`](../code/b4_01_scaling.py). It needs only
NumPy and Matplotlib.*

## In plain words

In Lesson B3.3 you trained a model with 0.8 million parameters on 1 million characters
for 10 minutes. **Pretraining** a frontier model is the same procedure with every number
made enormous. The model has tens or hundreds of billions of parameters. It reads about
15 trillion tokens of text. Training runs for months on tens of thousands of GPUs. The
objective doesn't change: predict the next token.

Two facts make this worth the cost. First, loss falls smoothly and predictably as you
add parameters, data and compute. These relationships are the **scaling laws**, and
labs use them to plan training runs before spending the money. Second, as loss falls,
new abilities appear that nobody programmed: translation, arithmetic, code, following
examples in the prompt. Everything in Course B5 and Track C builds on a model that went
through this stage.

## The diagram

![Scaling](../figures/scaling.png)

**Left:** predicted loss for six compute budgets, from 10²⁰ to 10²⁵ operations, using the
scaling law published by Hoffmann and colleagues (2022). On each curve you can spend the
budget on a bigger model trained on fewer tokens (right), or a smaller model trained on
more tokens (left). Each curve has a best point (the dots).

**Right:** six real models by parameters and training tokens. GPT-3 (2020) was very
large for its data. After the Chinchilla paper (2022), labs moved to many more tokens
per parameter. Llama 3 8B was trained on about 1,900 tokens per parameter.

## How it works inside

### 1. The data

| Step | What happens |
|---|---|
| Collect | web crawls (Common Crawl), books, Wikipedia, scientific papers (arXiv, PubMed Central), code (GitHub), maths, forums, and more and more synthetic data written by other models |
| Extract | turn HTML and PDF into clean text |
| Filter | language identification; quality classifiers (often trained to recognise text that looks like reference material); removal of spam, adult content and boilerplate |
| Deduplicate | remove exact and near-duplicate documents; repeated text gets memorised and wastes compute |
| Decontaminate | remove benchmark questions, so evaluation stays fair |
| Mix | choose proportions of web, code, maths, science and languages; this is one of the most important and least published decisions |
| Tokenize | BPE, as in Lesson B2.1 |

Two open references show the whole pipeline in detail: FineWeb from Hugging Face
(15 trillion tokens of filtered web text, with every step published) and Dolma from AI2.

### 2. The compute: C ≈ 6·N·D

Lesson B3.2 showed that a forward pass costs about 2 operations per parameter per
token. The backward pass costs about twice that. So training costs about **6
operations per parameter per token**:

| Model | Parameters N | Tokens D | Tokens per parameter | Compute C = 6ND |
|---|---|---|---|---|
| Tiny GPT (Lesson B3.3) | 0.8 M | 12 M | 15 | 6.0 × 10¹³ |
| GPT-3 (2020) | 175 B | 300 B | 2 | 3.2 × 10²³ |
| Chinchilla (2022) | 70 B | 1.4 T | 20 | 5.9 × 10²³ |
| Llama 2 70B (2023) | 70 B | 2.0 T | 29 | 8.4 × 10²³ |
| Llama 3 8B (2024) | 8 B | 15 T | ~1,900 | 7.2 × 10²³ |
| Llama 3 405B (2024) | 405 B | 15.6 T | 39 | 3.8 × 10²⁵ |

The Llama 3 paper reports 3.8 × 10²⁵ operations for the 405B model, which matches the
formula. To get a feel for the scale: one modern GPU sustains roughly 4 × 10¹⁴ useful
operations per second in 16-bit arithmetic. At that rate, 3.8 × 10²⁵ operations is
about 3,000 GPU-years. Meta used up to 16,000 H100 GPUs, for roughly two months.

### 3. Scaling laws

Kaplan and colleagues at OpenAI (2020) found that loss falls as a **power law** in
parameters, data and compute, over many orders of magnitude, as long as none of them is
the bottleneck. Hoffmann and colleagues at DeepMind (2022) fitted this form:

**L(N, D) = E + A / N^α + B / D^β**

with E = 1.69, A = 406.4, B = 410.7, α = 0.34 and β = 0.28. E is the irreducible loss,
the randomness of language itself. The other two terms are the penalties for a finite
model and finite data.

Their key finding: for a fixed budget, parameters and tokens should grow **in equal
proportion**. Their main analyses gave roughly **20 tokens per parameter**. They tested
this by training Chinchilla, a 70 B model on 1.4 T tokens. With the same compute as the
280 B model Gopher, it was better on almost every benchmark.

A note for careful readers. If you minimise the fitted formula above, as the program
does, the optimum comes out at 40 to 120 tokens per parameter, not 20. The paper's
three estimation methods did not fully agree, and a later replication (Besiroglu et al.,
2024) found problems with this particular fit. After correcting them, the result came
out closer to 20. Treat "20 tokens per parameter" as a rule of thumb, not a constant.

### 4. Why labs now train far past "optimal"

Chinchilla-optimal means the lowest loss *for the training budget*. But a model is
trained once and then used billions of times, and a smaller model is cheaper for every
one of those uses. The program asks: with Llama 3 8B's training budget, what if we had
trained a larger model on fewer tokens?

| Same compute as Llama 3 8B | Predicted loss |
|---|---|
| 8 B parameters, 15 T tokens (what Meta did) | 1.949 |
| 20 B parameters, 6 T tokens | 1.926 |
| 70 B parameters, 1.7 T tokens | 1.928 |

The 8 B model loses only about 0.02 nats, and it is 2.5 to 9 times cheaper to run. That
is why small models today are "over-trained" on huge amounts of data, and why an 8 B
model in 2024 could beat the 175 B GPT-3 of 2020.

### 5. Emergent abilities, and a debate

As models grew, some abilities seemed to appear suddenly, such as multi-step arithmetic
and following instructions from a few examples (Wei et al., 2022). Schaeffer and
colleagues (2023) argued that much of this suddenness comes from all-or-nothing metrics
such as exact match. Measured with a continuous metric, the same abilities often improve
smoothly. Both views agree that larger models can do things smaller ones can't. They
disagree about whether the change is abrupt. For you as a user the lesson is practical:
test a model on *your* task, because general benchmarks don't predict it well.

### 6. The engineering of a training run

| Problem | Solution |
|---|---|
| The model doesn't fit on one GPU | split it: data parallelism (copies of the model, different data), tensor parallelism (split each matrix), pipeline parallelism (split the layers), ZeRO/FSDP (split optimiser state) |
| Memory and speed | 16-bit (bfloat16) or 8-bit (FP8) arithmetic, FlashAttention, activation checkpointing |
| Loss spikes | gradient clipping, lower learning rate, restarting from a checkpoint and skipping the bad data |
| Hardware failures | with 16,000 GPUs, something fails every few hours; frequent checkpoints and automatic restarts |
| Long context | train mostly at 8 K tokens, then extend to 128 K at the end |

### 7. What the base model is, and isn't

The result of pretraining is a **base model**. It is an excellent text predictor that
knows a great deal. But it is not an assistant. Ask it a question and it may continue
with more questions, or with a web page that happened to contain your question. Lesson
B4.2 shows this with a real model, and how post-training turns a base model into an
assistant.

## Every term in one table

| Term | Meaning |
|---|---|
| Pretraining | next-token prediction on a very large, general corpus |
| Base model | the model after pretraining only |
| Tokens per parameter | D / N; about 20 is "compute-optimal" by the Chinchilla rule of thumb |
| FLOPs | floating-point operations; training compute ≈ 6ND |
| Scaling law | a fitted formula that predicts loss from N, D or C |
| Compute-optimal | the split of N and D that gives the lowest loss for a fixed budget |
| Over-training | training past compute-optimal to get a smaller, cheaper-to-run model |
| Data contamination | benchmark questions that leaked into the training data |
| Emergent ability | an ability that appears only above some scale |
| Data, tensor and pipeline parallelism | ways to spread training across many GPUs |

## Hands-on

```bash
python code/b4_01_scaling.py figures
```

Then:

1. Add a compute budget of 10²⁷ and see the predicted optimal size.
2. Put your lab's GPU into the numbers. A single RTX 4090 sustains very roughly 10¹⁴
   operations per second in 16-bit. How long would GPT-2 small (124 M parameters, about
   10 B tokens) take to train on it?
3. Read the FineWeb blog post and list three filtering choices that would affect
   scientific text.

## Common mistakes

- **Confusing parameters with tokens.** "Trained on 15 T" refers to tokens. "8 B" refers
  to parameters.
- **Assuming bigger always wins.** A smaller model trained on more and better data often
  beats a larger one.
- **Treating 20 tokens per parameter as a law of nature.** It depends on data quality,
  architecture and the fitting method.
- **Trusting benchmark scores without asking about contamination.** If test questions
  were on the web, the model may have seen them.

## Exercises

1. Compute C = 6ND for a 1 B model trained on 2 T tokens. How many tokens per parameter
   is that?
2. Using the fitted formula, what loss does it predict for N → ∞ and D → ∞? What does
   this number represent?
3. Why might a company choose to train a 7 B model on 15 T tokens instead of a 30 B model
   on 3.5 T tokens with the same compute?
4. Name two reasons why scientific papers are a small share of pretraining data, and one
   consequence for an agent answering questions about EEG methods.
5. Read the summary of Schaeffer et al. (2023). In your own words, how can a metric
   create the appearance of a sudden jump?

## Read more

1. Kaplan, J. et al. (2020). Scaling laws for neural language models.
   [arXiv:2001.08361](https://arxiv.org/abs/2001.08361).
2. Hoffmann, J. et al. (2022). Training compute-optimal large language models
   (Chinchilla). [arXiv:2203.15556](https://arxiv.org/abs/2203.15556).
3. Besiroglu, T. et al. (2024). Chinchilla scaling: a replication attempt.
   [arXiv:2404.10102](https://arxiv.org/abs/2404.10102).
4. Grattafiori, A. et al. (2024). The Llama 3 herd of models.
   [arXiv:2407.21783](https://arxiv.org/abs/2407.21783).
5. Penedo, G. et al. (2024). The FineWeb datasets.
   [arXiv:2406.17557](https://arxiv.org/abs/2406.17557).
6. Wei, J. et al. (2022). Emergent abilities of large language models.
   [arXiv:2206.07682](https://arxiv.org/abs/2206.07682).
7. Schaeffer, R., Miranda, B. and Koyejo, S. (2023). Are emergent abilities of large
   language models a mirage? [arXiv:2304.15004](https://arxiv.org/abs/2304.15004).

Next: [B4.2 · From base model to assistant](02-base-to-assistant.md)
