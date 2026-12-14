# Course B3 test · The Transformer

There are 12 questions. Aim for 9 out of 12. The "Lesson" column tells you where to
look if you get one wrong.

| # | Lesson | Question |
|---|---|---|
| 1 | B3.1 | Write the attention formula. What are Q, K and V, in one phrase each? |
| 2 | B3.1 | Why divide the scores by √d_k? What would happen without it at d_k = 64? |
| 3 | B3.1 | What does the causal mask do, and what goes wrong in training without it? |
| 4 | B3.1 | Describe an induction head and the test used to find one. Which other kind of head does it depend on? |
| 5 | B3.2 | What is the residual stream, and give two reasons it matters? |
| 6 | B3.2 | In a GPT-2 block, which sub-layer has more parameters, attention or the MLP, and by how much? |
| 7 | B3.2 | Roughly how many operations does a dense 8-billion-parameter model need per generated token? |
| 8 | B3.2 | Name four ways current open models (Llama 3, Qwen) differ from GPT-2. |
| 9 | B3.3 | A new character-level model with 65 symbols starts at loss 84. What should it start at, and what is the likely bug? |
| 10 | B3.3 | Estimate the training compute of the tiny GPT with 6·N·D (N = 818,048; D = 3,000 steps × 4,096 characters). |
| 11 | B3.4 | Compute softmax([2, 1, 0]) at temperature 1 and 0.5. Which temperature would you use for an agent's tool calls, and why? |
| 12 | B3.4 | What is the KV cache, what does it cost, and how large is it for 80 layers × 8 KV heads × 128 at 16 bits and 32,000 tokens? |

---

## Answer key

**1.** Attention(Q, K, V) = softmax(Q·Kᵀ / √d_k + mask) · V. Q (query) is what a token
is looking for, K (key) is what each token offers for matching, and V (value) is what
each token passes on when selected.

**2.** Dot products of random d_k-dimensional vectors have variance about d_k. Dividing
by √d_k brings it back to about 1. Without it, scores of ±16 or more make the softmax
almost one-hot, its gradients almost zero, and learning slow or unstable.

**3.** It sets scores for later positions to −∞, so each token only attends to itself and
earlier tokens. Without it, during training each position can see its own target. The
loss drops very fast, but the model learns to copy instead of predict, and it fails when
generating, where the future isn't available.

**4.** An induction head finds an earlier occurrence of the current token and attends to
the token that *followed* it, so the model can copy the continuation. The test feeds a
random token sequence repeated twice and measures attention from each token in the
second copy to the token after its match in the first copy. It depends on a
previous-token head in an earlier layer (in GPT-2, L4.H11).

**5.** It is the per-token vector that runs through the whole model. Each block reads it
and adds its output back (x + f(x)). It matters because (a) gradients flow straight
back through the additions, so they don't vanish, and (b) information written by an
early layer stays available to all later layers.

**6.** The MLP: 4,722,432 against 2,362,368 for attention, so twice as many (67% against
33% of the block).

**7.** About 2 × 8 B = **16 billion** operations per token (a little less if you exclude
embeddings), plus attention, which grows with context.

**8.** Any four of these: RMSNorm instead of LayerNorm; RoPE instead of a learned position
table; SwiGLU instead of a GELU MLP; grouped-query attention; no biases; untied
input and output embeddings; much longer context; Mixture of Experts in some models.

**9.** About ln 65 = **4.17**. The likely bug is initialisation. Large default weights
(for example nn.Embedding's std 1 with weight tying) give huge initial logits. Use small
initial weights (std 0.02) and zero biases.

**10.** 6 × 818,048 × 12,288,000 ≈ **6.0 × 10¹³** operations. Compare that with about
3.8 × 10²⁵ for Llama 3 405B, nearly a trillion times more.

**11.** T = 1: [0.665, 0.245, 0.090]. T = 0.5 (logits [4, 2, 0]): [0.867, 0.117, 0.016].
For tool calls use a low temperature (0–0.2), so that the most likely, well-formed call
and arguments are chosen consistently.

**12.** During generation it stores the keys and values of all earlier tokens in every
layer, so each new token only needs its own computation. It costs memory: 2 × 80 × 8 ×
128 numbers × 2 bytes × 32,000 tokens ≈ **10.5 GB**.
