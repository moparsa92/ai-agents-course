# Lesson B3.1 · Attention, by hand and inside GPT-2

*Code for this lesson: [`code/b3_01_attention.py`](../code/b3_01_attention.py). It needs
`pip install numpy torch transformers matplotlib`.*

## In plain words

After Course B2, every token is a vector. But the vector for " field" starts out the
same in "electric field" and "field of study". The model needs a way for each token
to look at the other tokens and pull in what it needs. **Attention** is that
mechanism. It is the one idea that makes a Transformer a Transformer.

Think of each token asking a question. The **query** says "what am I looking for?".
Every earlier token offers a **key**, "what do I contain?", and a **value**, "what
I will hand over if you pick me". A token compares its query with all the keys, turns
the match scores into weights that add up to 1, and takes the weighted average of the
values. That's all one attention head does. GPT-2 small has 144 of them, and this lesson
measures what several of them actually do.

## The diagram

![What GPT-2's attention heads do](../figures/gpt2-heads.png)

**Top row:** three scores for every one of GPT-2's 144 heads (12 layers × 12 heads),
measured by the program. The scores show how much each head attends to the previous
token, how much it acts as an "induction head" (explained below), and how much it parks
its attention on the first token.

**Bottom row:** real attention patterns on one sentence. Each row is a token that
looks; each column is a token it looks at. Head L4.H11 (layer 4, head 11) always looks
exactly one token back. Head L5.H5 is an induction head. In this sentence nothing
repeats, so it has nothing to copy and rests on the first token. Head L0.H1 looks at
the token itself, and also links each "the" to the earlier "the"s.

## How it works inside

### 1. One attention head, with numbers

The program computes one head by hand for the tokens "The EEG tracked speech", with
4-dimensional embeddings X and a head size of 2. Three weight matrices, all learned in
a real model, turn each embedding into a query, a key and a value:

Q = X·W_Q,  K = X·W_K,  V = X·W_V

**Step 1: scores.** Each query is compared with each key by a dot product, then divided
by √d_k (here √2):

| query ↓ / key → | The | EEG | tracked | speech |
|---|---|---|---|---|
| The | 0.00 | 4.24 | 2.83 | 2.83 |
| EEG | 4.24 | 0.00 | 2.12 | 2.12 |
| tracked | 2.83 | 2.12 | 2.83 | 2.83 |
| speech | 2.83 | 2.12 | 2.83 | 2.83 |

**Step 2: the causal mask.** A model that writes text left to right must not see the
future while it is training, or it would learn to cheat. Every score above the
diagonal is set to −∞, which becomes 0 after the softmax.

**Step 3: softmax, row by row.** The scores become weights that sum to 1:

| token | The | EEG | tracked | speech |
|---|---|---|---|---|
| The | **1.00** | – | – | – |
| EEG | **0.99** | 0.01 | – | – |
| tracked | 0.40 | 0.20 | 0.40 | – |
| speech | 0.29 | 0.14 | 0.29 | 0.29 |

**Step 4: mix the values.** Each token's output is its row of weights times V. For
example, "tracked" gets 0.40 × V(The) + 0.20 × V(EEG) + 0.40 × V(tracked) = [1.40, 1.80].

The whole head fits in one formula:

**Attention(Q, K, V) = softmax(Q·Kᵀ / √d_k + mask) · V**

### 2. Why divide by √d_k?

If the entries of q and k are random with variance 1, their dot product over d_k
dimensions has variance d_k. With d_k = 64 (GPT-2), raw scores would often be ±16 or
more. Softmax of such large numbers is almost one-hot, and its gradient is almost zero,
so the head would barely learn (B1.4, vanishing gradients). Dividing by √d_k brings the
variance back to about 1.

### 3. Many heads

One head can only follow one kind of relation at a time. So each layer runs several
heads in parallel, each with its own W_Q, W_K and W_V and a smaller head size. Their
outputs are joined side by side and mixed by one more matrix, W_O:

| Model | Layers | Heads per layer | Head size | Model width d |
|---|---|---|---|---|
| GPT-2 small | 12 | 12 | 64 | 768 |
| GPT-2 XL | 48 | 25 | 64 | 1,600 |
| Llama 3 8B | 32 | 32 query heads, 8 key/value heads | 128 | 4,096 |

Llama 3 uses **grouped-query attention** (GQA): groups of 4 query heads share one key
and one value head. This saves memory during generation (Lesson B3.4) with little loss
in quality.

### 4. What real heads do: measured, not assumed

To find out what a head does, you need a test where only one rule can explain good
behaviour. The program builds one. It takes 50 random tokens and repeats them, so the
input is `[A B C … A B C …]`. Random tokens carry no meaning, so a head that scores
well must be following a rule about *positions* or about *copying*.

| Score | Measures | Strongest heads in GPT-2 small |
|---|---|---|
| Previous-token | attention from each token to the one just before it | **L4.H11 (0.97)**, L6.H8 (0.64), L3.H7 (0.51) |
| Induction | attention from a token in the second copy to the token that *followed* it in the first copy | **L5.H5 (0.94), L5.H1 (0.94), L6.H9 (0.93), L7.H10 (0.92)** |
| First token | attention to position 0 | 56 of 144 heads put more than half their attention there |

**Induction heads** carry out a simple rule: "find where the current token appeared
before, and predict whatever came next". They work together with a previous-token head
in an earlier layer, which is why they appear from layer 5 on, after L4.H11. Olsson and
colleagues (2022) showed that induction heads form suddenly during training, at the
same moment the model gains the ability to learn from examples in its prompt
(**in-context learning**). This is part of why you can show an agent two examples of a
format and it follows the format.

The program measures the effect directly:

| Part of the repeated sequence | GPT-2's loss |
|---|---|
| First copy (random tokens) | 12.98 nats per token, worse than guessing uniformly (10.8), because the model expects real text |
| Second copy | **0.45 nats per token**: it copies almost perfectly from the first copy |

The **first-token** pattern is the attention sink from Lesson B2.2. A softmax must give
out weights that sum to 1. When a head has nothing useful to attend to, it parks that
weight on the first token, whose value vector has learned to contribute almost nothing.
That is what L5.H5 does in the bottom-middle panel.

A caution for scientists: attention weights show where information is *read from*. They
are not a full explanation of the model's decision. The values, W_O and every later layer
also matter. This field of analysis is called **mechanistic interpretability**, and it
uses carefully controlled inputs like the repeated sequence above, much as a
neurophysiologist uses controlled stimuli.

### 5. The cost of attention

Every token compares itself with every earlier token, so the work and memory of the
score matrix grow with **T²**, the length squared. Doubling the context makes this part
four times as expensive. This is why long contexts are costly, and why so much
engineering goes into it:

| Technique | What it does |
|---|---|
| FlashAttention (Dao and colleagues, 2022) | computes exactly the same result in tiles that fit in fast GPU memory, without ever storing the full T × T matrix |
| KV cache | during generation, stores past keys and values instead of recomputing them (Lesson B3.4) |
| GQA / MQA | fewer key and value heads, so the cache is smaller |
| Sliding-window and sparse attention | each token attends only to some earlier tokens |

### 6. Where attention came from

| Year | Work | Step |
|---|---|---|
| 2014 | Bahdanau, Cho and Bengio | attention added to a recurrent translation model, so the decoder can look back at any input word |
| 2017 | Vaswani et al., "Attention is all you need" | the Transformer: attention without recurrence, with multiple heads and positional encodings |
| 2018–2019 | BERT, GPT, GPT-2 | Transformers trained on large text corpora |
| 2021–2022 | Elhage, Olsson and colleagues | circuits, induction heads and in-context learning |

## Every term in one table

| Term | Meaning |
|---|---|
| Query, key, value | three projections of each token: what it looks for, what it offers for matching, what it passes on |
| Attention score | scaled dot product of a query and a key |
| Attention weights | softmax of the scores; each row sums to 1 |
| Causal mask | blocks attention to later positions |
| Head | one independent set of W_Q, W_K, W_V |
| Multi-head attention | several heads in parallel, joined and mixed by W_O |
| Self-attention | queries, keys and values all come from the same sequence |
| Cross-attention | queries from one sequence, keys and values from another (used in Whisper, Lesson S2) |
| Induction head | a head that finds an earlier copy of the current token and attends to what followed it |
| Attention sink | the first token, used as a place to park unused attention |
| GQA | grouped-query attention, where query heads share key and value heads |

## Hands-on

```bash
python code/b3_01_attention.py figures
```

Then:

1. Change W_Q in Part 1 so that "speech" attends mostly to "EEG".
2. Remove the causal mask and recompute. Which rows change?
3. Replace the 50 random tokens with a sentence of your own that repeats a name, and
   check what L5.H5 attends to.
4. Plot the attention of L4.H11 on a Persian or code input. Is it still a
   previous-token head?

## Common mistakes

- **Forgetting the mask** when you write your own attention. The model trains
  beautifully and then generates nonsense, because it learned to read ahead.
- **Applying softmax over the wrong axis.** Each *row* (one query) must sum to 1.
- **Treating attention maps as explanations.** They are one piece of evidence and
  need controlled tests.
- **Mixing up head size and model width.** In GPT-2 small each head works in 64
  dimensions, and 12 heads × 64 = 768.

## Exercises

1. Compute by hand the attention weights of a query q = [1, 0] over keys
   k₁ = [1, 0] and k₂ = [0, 1], with d_k = 2.
2. Why must every row of the attention-weight matrix sum to 1? Name one consequence of
   this (hint: the attention sink).
3. A model has a 128,000-token context. How many entries does one head's full score
   matrix have? Why can't it be stored naively in 16-bit floats on a 80 GB GPU for all
   heads and layers?
4. Explain why an induction head needs a previous-token head in an *earlier* layer.
5. Design a controlled input, like the repeated random sequence, to look for a head
   that tracks subject–verb agreement.

## Read more

1. Vaswani, A. et al. (2017). Attention is all you need.
   [arXiv:1706.03762](https://arxiv.org/abs/1706.03762).
2. Bahdanau, D., Cho, K. and Bengio, Y. (2014). Neural machine translation by jointly
   learning to align and translate. [arXiv:1409.0473](https://arxiv.org/abs/1409.0473).
3. Elhage, N. et al. (2021). A mathematical framework for transformer circuits.
   [transformer-circuits.pub](https://transformer-circuits.pub/2021/framework/index.html).
4. Olsson, C. et al. (2022). In-context learning and induction heads.
   [arXiv:2209.11895](https://arxiv.org/abs/2209.11895).
5. Dao, T. et al. (2022). FlashAttention. [arXiv:2205.14135](https://arxiv.org/abs/2205.14135).
6. Ainslie, J. et al. (2023). GQA: training generalized multi-query transformer models.
   [arXiv:2305.13245](https://arxiv.org/abs/2305.13245).
7. Alammar, J. *The Illustrated Transformer* (a visual walk-through):
   [jalammar.github.io/illustrated-transformer](https://jalammar.github.io/illustrated-transformer/).

Next: [B3.2 · The Transformer block, and GPT-2's 124 million parameters](02-transformer-block.md)
