# Lesson B3.4 · How a model generates text

*Code for this lesson: [`code/b3_04_generation.py`](../code/b3_04_generation.py). It
needs `pip install torch transformers matplotlib`.*

## In plain words

A language model never outputs a sentence. It outputs one probability distribution: a
probability for each of the tens of thousands of possible next tokens. To produce text,
a program picks one token from that distribution, appends it to the input, and runs the
model again. It repeats this until it reaches a stop token or a length limit. This is
**autoregressive generation**, and every answer, every tool call and every line of code
an agent writes comes out this way, one token at a time.

How the token is picked is up to you. The settings are temperature, top-p and top-k, and
they appear in every model API (Lesson C1). This lesson shows exactly what they do. It
also covers the KV cache, which makes generation fast, and the **logit lens**, a simple
way to watch a prediction take shape layer by layer.

## The diagram

![Generation](../figures/generation.png)

**Left:** GPT-2's next-token probabilities after "In this EEG study, participants
listened to", ranked from most to least likely, at three temperatures. A low
temperature puts almost everything on the top choice (" a", 0.80). A high temperature
flattens the distribution.

**Right:** the logit lens on "The capital of France is". Each point is the probability
of " Paris" if you stop the model after that layer and read out a prediction. It is
zero until layer 9, jumps to 0.18 at layer 10, and falls to 0.03 at the output, where
GPT-2 small prefers " the".

## How it works inside

### 1. The generation loop

```python
for _ in range(n_new):
    logits = model(ids)[:, -1]                    # scores for the next token only
    probs = softmax(logits / temperature)
    next_id = sample(probs)                       # or argmax for greedy
    ids = append(ids, next_id)
    if next_id == end_of_text: break
```

The tiny GPT in Lesson B3.3 has exactly this loop in its `generate` method.

### 2. Temperature

The logits are divided by T before the softmax. T < 1 sharpens the distribution and
T > 1 flattens it. T → 0 is the same as always taking the top token (**greedy**
decoding).

| Temperature | P(" a") | P(" the") | P(" music") | Entropy |
|---|---|---|---|---|
| 0.5 | 0.797 | 0.080 | 0.045 | 0.90 nats |
| 1.0 | 0.234 | 0.074 | 0.056 | 4.93 nats |
| 1.5 | 0.039 | 0.018 | 0.015 | 8.24 nats |

### 3. Top-k and top-p

Even at T = 1, thousands of unlikely tokens together hold a lot of probability. If you
sample from all of them, sooner or later you pick a strange one and the text goes off
the rails. Two filters cut off the tail:

- **top-k:** keep only the k most likely tokens.
- **top-p (nucleus sampling):** keep the smallest set of tokens whose probabilities add
  up to p, then renormalise (Holtzman et al., 2019).

For our prompt, top-p 0.5 keeps 9 tokens, top-p 0.9 keeps 728 and top-p 0.95 keeps
1,915. Top-p adapts to how certain the model is. When the model is sure, it keeps few
tokens. When many continuations are plausible, it keeps many.

### 4. The same prompt, four ways

| Method | GPT-2's continuation of "In this EEG study, participants listened to" |
|---|---|
| Greedy | "a series of short, loud, and repetitive sounds. The sounds were presented in a series of three different ways. The first" |
| T 0.7, top-p 0.9 | "a series of 10-minute audio recordings of a human voice, each one about 30 seconds long. Participants also listened to a" |
| T 1.0, no filter | "an alpha channel background of 2.5 second intervals between auditory voice recognition and verbal verbal comprehension…" |
| T 1.8, no filter | "up To 32 background news clips UNDER 40 verbal score verbally auditory AUTReports inconsistent…" |

Greedy decoding is fluent but tends to repeat itself and to be bland. Moderate
temperature with top-p reads most naturally. High temperature falls apart. Notice too
that the second line says "10-minute recordings, each one about 30 seconds long". It is
fluent and plausible, and also self-contradictory. A model generates what is *likely*,
not what is *true*. That is the root of hallucination.

### 5. Which settings for agents?

| Task | Typical setting | Why |
|---|---|---|
| Tool calls, JSON, code, data extraction | temperature 0 to 0.2 | you want the most likely, well-formed output, and the same output each time |
| Analysis and summaries | 0.2 to 0.7 | some variety, few surprises |
| Brainstorming hypotheses, names, drafts | 0.7 to 1.0 with top-p 0.9–0.95 | more diverse ideas |
| Generating several candidates to vote on or rank | about 0.7–1.0, n samples | diversity is the point (self-consistency, Lesson C4) |

Two practical notes. Temperature 0 is *nearly* but not perfectly deterministic on most
APIs, because GPU arithmetic and batching vary slightly from run to run. And many
reasoning models (Lesson B4.3) fix their own sampling settings and ignore or reject
temperature.

### 6. The KV cache

Without a cache, generating token 201 means running the model on all 200 earlier
tokens again, even though their keys and values haven't changed. With a **KV cache**,
each layer stores the keys and values of all earlier tokens. At each new step the model
only computes the new token and attends to the stored ones.

The program generates 200 tokens with GPT-2 both ways. With the cache it takes about 4
seconds on a CPU. Without it, 13–14 seconds, **3.3× slower**, and the gap grows with
length.

The price is memory:

| Model | Cache per token | Cache for 128,000 tokens (16-bit) |
|---|---|---|
| GPT-2 small (12 layers × 12 heads × 64, K and V) | 18,432 numbers | — (max 1,024 tokens) |
| Llama 3 8B (32 layers × 8 KV heads × 128, K and V) | 65,536 numbers | **16.8 GB** |

That is why grouped-query attention (Lesson B3.1) exists: Llama 3 8B would need 4× more
cache with 32 key/value heads. It is also why providers charge less for **cached input
tokens**. When an agent sends the same long system prompt and history at every step,
the provider can reuse the cache instead of recomputing it (prompt caching, Lesson C10).

### 7. The logit lens: watching a prediction form

Every layer writes into the same residual stream (Lesson B3.2), and the output layer
reads from it. So you can apply the final LayerNorm and the output layer to the stream
*after any layer* and see what the model would predict if it stopped there (nostalgebraist,
2020).

For "The capital of France is":

| After layer | Top three guesses | P(" Paris") |
|---|---|---|
| 0 (embeddings) | ' destro', ' mathemat', ' livest' | 0.000 |
| 4 | ' now', ' also', ' not' | 0.000 |
| 8 | ' now', ' also', ' still' | 0.000 |
| 9 | ' now', ' located', ' also' | 0.001 |
| **10** | **' France' 0.62, ' Paris' 0.18**, ' now' | **0.182** |
| 11 | ' France', ' Paris', ' now' | 0.139 |
| 12 (output) | ' the' 0.08, ' now' 0.05, ' a' 0.05 | 0.032 |

The early layers predict generic continuations of "is" (" now", " not", " also"). The
fact appears suddenly in layer 10. The final layers then lower it again, because GPT-2
small has learned that after "is" a phrase such as "the city of" is more common than
the bare name. Larger models keep the fact through to the output. This is a small
example of how researchers locate *where* knowledge is used inside a network, using the
same kind of layer-by-layer readout that neuroscientists apply to brain recordings
(Lesson S4).

## Every term in one table

| Term | Meaning |
|---|---|
| Autoregressive generation | producing text one token at a time, each conditioned on everything before it |
| Greedy decoding | always choosing the most likely token |
| Sampling | drawing the next token at random according to the probabilities |
| Temperature | divides the logits before softmax; lower is sharper |
| Top-k, top-p | keep only the k most likely tokens, or the smallest set with total probability p |
| Stop sequence | a string that ends generation (APIs let you set your own) |
| KV cache | stored keys and values of earlier tokens, reused at each step |
| Prefill / decode | processing the prompt (parallel, fast) / generating new tokens (one by one, slower) |
| Prompt caching | reusing the KV cache of a repeated prompt prefix across API calls |
| Logit lens | reading out a prediction from an intermediate layer |
| Hallucination | fluent output that is false, a consequence of generating what is likely |

## Hands-on

```bash
python code/b3_04_generation.py figures
```

Then:

1. Change the prompt to the first sentence of your own methods section. Compare greedy
   and T = 0.7, top-p 0.9.
2. Run the T = 1.0 setting with five different seeds. How many continuations contain a
   factual-sounding claim that is wrong?
3. Run the logit lens on "The speech envelope is tracked by the auditory". At which layer
   does " cortex" appear?

## Common mistakes

- **High temperature for tool calls or JSON.** It produces malformed output and random
  argument values. Use 0–0.2.
- **Expecting temperature 0 to give identical outputs forever.** It is *nearly*
  deterministic. Store outputs you need to reproduce.
- **Setting both temperature and top-p aggressively.** Change one at a time. Many
  providers recommend adjusting only one of them.
- **Forgetting that output tokens are slower and pricier than input tokens.** Decoding
  is sequential. Ask for concise output when you can.

## Exercises

1. Compute softmax([2, 1, 0]) at T = 1 and T = 0.5.
2. Why does top-p keep 9 tokens for p = 0.5 but 728 for p = 0.9 on the same prompt?
3. Why does the KV cache speed up generation but not the processing of the prompt
   itself?
4. Compute the KV-cache size in GB for a model with 80 layers, 8 KV heads of size 128,
   at 16 bits, for 32,000 tokens.
5. GPT-2 small "knows" Paris at layer 10 but outputs " the". What does this tell you
   about judging a model's knowledge only from its final answer?

## Read more

1. Holtzman, A. et al. (2019). The curious case of neural text degeneration (nucleus
   sampling). [arXiv:1904.09751](https://arxiv.org/abs/1904.09751).
2. nostalgebraist (2020). Interpreting GPT: the logit lens.
   [lesswrong.com](https://www.lesswrong.com/posts/AcKRB8wDpdaN6v6ru/interpreting-gpt-the-logit-lens).
3. Belrose, N. et al. (2023). Eliciting latent predictions from transformers with the
   tuned lens. [arXiv:2303.08112](https://arxiv.org/abs/2303.08112).
4. Pope, R. et al. (2022). Efficiently scaling transformer inference (KV cache and
   memory). [arXiv:2211.05102](https://arxiv.org/abs/2211.05102).
5. Kwon, W. et al. (2023). Efficient memory management for large language model serving
   with PagedAttention (vLLM). [arXiv:2309.06180](https://arxiv.org/abs/2309.06180).

Next: [B3 test](../test.md), then Course B4 · How an LLM is trained.
