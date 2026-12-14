# Lesson B3.2 · The Transformer block, and GPT-2's 124 million parameters

*Code for this lesson: [`code/b3_02_gpt2_by_hand.py`](../code/b3_02_gpt2_by_hand.py). It
needs `pip install torch transformers`.*

## In plain words

Attention (Lesson B3.1) lets tokens exchange information. A full language model needs
three more things. It needs a way to *process* that information inside each token
(the MLP). It needs a way to keep training stable through dozens of layers
(normalisation and residual connections). And it needs a way to turn the final vectors
into a prediction (the output layer). Packaging attention and the MLP together gives a
**Transformer block**. Stack the same block 12 times and you have GPT-2 small. Stack a
wider version 32 to over 100 times and you have the models behind today's agents.

In this lesson the program rebuilds GPT-2 small from its raw weights in about 40 lines of
PyTorch. It runs a sentence through it and checks that the answer matches the official
implementation. It also counts every one of the 124,439,808 parameters and says where
each one lives. After this, an LLM is a short program plus a large file of numbers.

## The diagram

![GPT-2 architecture](../figures/gpt2-architecture.png)

Read it from top to bottom. The grey vertical bar is the **residual stream**: one
768-number vector per token that runs through the whole model. Each block reads from
the stream, computes something, and adds its result back (the ⊕ circles). Nothing ever
overwrites the stream. Each block only adds to it.

## How it works inside

### 1. The residual stream

In a plain stacked network, each layer *replaces* its input: x ← f(x). A Transformer
block instead *adds*: x ← x + f(x). This was borrowed from ResNets (He et al., 2015),
and it matters for two reasons:

- **Training.** The gradient has a direct path back through the "+" to every earlier
  layer, so it doesn't vanish (Lesson B1.4, section 7).
- **Communication.** The stream works like a shared workspace. An early layer can write
  a feature, such as "this token is a noun", and a much later layer can still read it,
  because everything in between only added to it. Elhage and colleagues (2021) describe
  the whole model this way.

The program prints the average length of the stream vectors after each block. It grows
from about 59 after block 0 to about **430** after block 11. Each block adds more,
and the last blocks add the most. That growth is one reason every sub-layer reads the
stream through a normalisation first.

### 2. LayerNorm

For each token separately, LayerNorm subtracts the mean of its 768 numbers, divides by
their standard deviation, then multiplies by a learned scale γ and adds a learned shift
β (768 each, so 1,536 parameters):

LN(x) = γ · (x − mean(x)) / √(var(x) + ε) + β

GPT-2 uses **pre-norm**. The normalisation happens before each sub-layer, on the copy
that goes into attention or the MLP, while the stream itself is left untouched. The
original 2017 Transformer normalised *after* the addition. Pre-norm trains more stably
in deep models, and nearly all current LLMs use it.

### 3. The MLP: where most parameters live

After attention has moved information between tokens, the MLP processes each token on
its own. It is a two-layer network exactly like the ones in Course B1:

768 → 3,072 (GELU) → 768

**GELU** is a smooth version of ReLU: x · Φ(x), where Φ is the normal cumulative
distribution. The program uses GPT-2's tanh approximation of it.

The MLP holds **two thirds** of each block's parameters. Research suggests MLPs act
largely as *key–value memories*: the first layer detects patterns in the stream, and
the second writes associated information back (Geva et al., 2021). Much of a model's
factual knowledge, such as "Paris is in France", appears to be stored in MLP weights.

### 4. Every parameter, counted

| Part | Shape | Parameters |
|---|---|---|
| Token embeddings | 50,257 × 768 | 38,597,376 |
| Position embeddings | 1,024 × 768 | 786,432 |
| **Per block:** LayerNorm 1 | 2 × 768 | 1,536 |
| Attention W_Q, W_K, W_V (with biases) | 768 × 2,304 + 2,304 | 1,771,776 |
| Attention output W_O | 768 × 768 + 768 | 590,592 |
| LayerNorm 2 | 2 × 768 | 1,536 |
| MLP up | 768 × 3,072 + 3,072 | 2,362,368 |
| MLP down | 3,072 × 768 + 768 | 2,360,064 |
| **One block** | | **7,087,872** |
| 12 blocks | | 85,054,464 |
| Final LayerNorm | 2 × 768 | 1,536 |
| Output layer | shares the token embedding (weight tying) | 0 |
| **Total** | | **124,439,808** |

The total matches the Hugging Face count exactly. Inside a block, attention takes 33%
of the parameters, the MLP 67% and LayerNorm 0.04%.

### 5. The forward pass, written out

The core of the program, for one block:

```python
h = layer_norm(x, ln1_g, ln1_b)
q, k, v = (h @ W_qkv + b_qkv).split(768, dim=1)
q, k, v = (t.view(T, 12, 64).transpose(0, 1) for t in (q, k, v))   # 12 heads of size 64
a = softmax((q @ k.transpose(1, 2) / 8).masked_fill(mask, -inf))   # √64 = 8
x = x + (a @ v).transpose(0, 1).reshape(T, 768) @ W_o + b_o        # attention, added back
h = layer_norm(x, ln2_g, ln2_b)
x = x + gelu(h @ W_up + b_up) @ W_down + b_down                    # MLP, added back
```

Run that 12 times, apply the final LayerNorm, and multiply by the transposed token
embedding matrix to get one score per vocabulary entry. The program's logits differ
from the official implementation by at most **6 × 10⁻⁵**, which is ordinary rounding
error.

On "The participants listened to the story while the EEG tracked the speech", the model
predicts `.` (0.21), ` and` (0.10), `,` (0.07), ` patterns` (0.07) and ` in` (0.04).
These are sensible continuations, from a model with no explicit grammar at all.

### 6. Compute per token

Each weight is used once per token, for one multiplication and one addition. So
generating one token costs about **2 × (number of non-embedding parameters)**
operations (Kaplan et al., 2020). For GPT-2 small that is about 170 million operations
in the blocks, plus 77 million for the output layer, plus attention, which grows with
the context. A 70-billion-parameter model needs about 140 billion operations per token.
This is why model size sets both the price and the speed of every agent step.

### 7. What changed between GPT-2 (2019) and current models

Open models publish their architecture, so this table is exact for them. Commercial
models such as GPT, Claude and Gemini are believed to use similar ingredients, but their
makers do not publish full details.

| Part | GPT-2 | Llama 3, Qwen, Mistral, Gemma | Why |
|---|---|---|---|
| Normalisation | LayerNorm | **RMSNorm** (scale only, no mean subtraction) | cheaper, works as well |
| Position | learned table, 1,024 positions | **RoPE** inside attention | handles longer contexts |
| MLP | GELU, 4× width | **SwiGLU** (a gated MLP with three matrices) | better quality for the same compute |
| Attention | 12 full heads | **grouped-query attention** | smaller memory during generation |
| Biases | yes | mostly removed | simpler, no loss in quality |
| Embedding tying | tied | often untied in large models | more flexible output layer |
| Experts | none | **Mixture of Experts** in some (Mixtral, DeepSeek-V3, Qwen3-MoE, Llama 4) | many MLPs per layer, and a router picks a few per token, so the model has many parameters but uses only some for each token |
| Context | 1,024 tokens | 128,000 tokens or more | RoPE scaling, efficient attention |

The block's structure is the same in all of them: normalise, attend, add, normalise,
MLP, add.

## Every term in one table

| Term | Meaning |
|---|---|
| Transformer block / layer | attention sub-layer plus MLP sub-layer, each with normalisation and a residual connection |
| Residual stream | the running per-token vector that every block reads from and adds to |
| Residual connection | x + f(x) instead of f(x) |
| LayerNorm, RMSNorm | per-token normalisation; RMSNorm only rescales |
| Pre-norm / post-norm | normalising before / after the sub-layer |
| MLP, feed-forward network | the per-token two-layer network in each block |
| GELU, SwiGLU | activation functions used in Transformer MLPs |
| Logits | raw scores for every vocabulary entry, before softmax |
| Weight tying | using the embedding matrix as the output layer |
| Mixture of Experts (MoE) | several MLPs per layer, with a router choosing a few for each token |
| Decoder-only | a Transformer with causal attention that predicts the next token (GPT, Llama, Claude) |
| Encoder-only, encoder–decoder | BERT-style (bidirectional, for embeddings) and T5- or Whisper-style (encoder reads, decoder writes) |

## Hands-on

```bash
python code/b3_02_gpt2_by_hand.py
```

Then:

1. In `gpt2_forward`, skip the MLP in every block. What does the model now predict?
2. Skip only block 11. How much do the top predictions change? Then skip only block 0.
3. Replace `x = x + ...` with `x = ...` (no residual) in every block. What happens to the
   predictions?
4. Change the text to a sentence from your own field and look at the five most likely
   next tokens.

## Common mistakes

- **Confusing "layers" counts.** GPT-2 small has 12 blocks. Each contains several
  layers in the Course B1 sense (normalisation, linear, activation).
- **Thinking attention is where the parameters are.** In most models the MLPs hold
  about two thirds of the block parameters.
- **Comparing model sizes with and without embeddings.** Scaling papers often count only
  non-embedding parameters. Model cards usually count everything.
- **Assuming a "70B MoE" model costs as much per token as a dense 70B one.** Only the
  active experts count for compute.

## Exercises

1. Compute the parameters of one GPT-2 XL block: d = 1,600, MLP width 6,400, with biases
   and two LayerNorms.
2. Why can a block only *add* to the residual stream? What would break if it could also
   erase it?
3. A model has 8 B parameters, of which 0.5 B are embeddings. Roughly how many operations
   does it need per generated token, ignoring attention?
4. In your own words, why does the MLP work on each token separately while attention
   mixes tokens?
5. Look up the configuration file (`config.json`) of an open model on Hugging Face, for
   example Qwen or Llama. Identify d, the number of layers, the number of heads, the number
   of key/value heads, the MLP width and the vocabulary size.

## Read more

1. Radford, A. et al. (2019). Language models are unsupervised multitask learners
   (GPT-2).
2. Elhage, N. et al. (2021). A mathematical framework for transformer circuits (the
   residual stream view).
3. Geva, M. et al. (2021). Transformer feed-forward layers are key-value memories.
   [arXiv:2012.14913](https://arxiv.org/abs/2012.14913).
4. Xiong, R. et al. (2020). On layer normalization in the Transformer architecture
   (pre-norm vs post-norm). [arXiv:2002.04745](https://arxiv.org/abs/2002.04745).
5. Shazeer, N. (2020). GLU variants improve Transformer (SwiGLU).
   [arXiv:2002.05202](https://arxiv.org/abs/2002.05202).
6. Kaplan, J. et al. (2020). Scaling laws for neural language models (the 2N rule).
   [arXiv:2001.08361](https://arxiv.org/abs/2001.08361).
7. Grattafiori, A. et al. (2024). The Llama 3 herd of models.
   [arXiv:2407.21783](https://arxiv.org/abs/2407.21783).

Next: [B3.3 · Build and train a tiny GPT](03-train-a-tiny-gpt.md)
