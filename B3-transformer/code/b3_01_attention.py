"""Lesson B3.1: attention. Part 1 computes one attention head by hand with NumPy.
Part 2 measures what GPT-2's 144 attention heads do.

Run:  python b3_01_attention.py [figure_folder]
Needs: pip install numpy torch transformers matplotlib
"""
import sys
import numpy as np

np.set_printoptions(precision=3, suppress=True)

# ---------------------------------------------------------------- Part 1: one head, by hand
tokens = ["The", "EEG", "tracked", "speech"]
X = np.array([[1.0, 0.0, 1.0, 0.0],      # 4 tokens, each a 4-dimensional embedding
              [0.0, 2.0, 0.0, 1.0],
              [1.0, 1.0, 0.0, 1.0],
              [0.0, 1.0, 1.0, 1.0]])
# weights of one attention head with head size 2 (normally learned; chosen here by hand)
Wq = np.array([[1, 0], [0, 1], [1, 0], [0, 1]], dtype=float)
Wk = np.array([[0, 1], [1, 0], [0, 1], [1, 0]], dtype=float)
Wv = np.array([[1, 0], [0, 1], [0, 1], [1, 1]], dtype=float)

Q, K, V = X @ Wq, X @ Wk, X @ Wv
print("PART 1: one attention head on 4 tokens")
print("Q =\n", Q, "\nK =\n", K, "\nV =\n", V)
scores = Q @ K.T / np.sqrt(Q.shape[1])            # how well each query matches each key
print("\nscores = Q K^T / sqrt(2) =\n", scores)
mask = np.triu(np.ones((4, 4), dtype=bool), k=1)   # causal mask: no looking at future tokens
scores_masked = np.where(mask, -np.inf, scores)
print("\nafter the causal mask =\n", scores_masked)
A = np.exp(scores_masked - scores_masked.max(1, keepdims=True))
A = A / A.sum(1, keepdims=True)                   # softmax, row by row
print("\nattention weights (each row sums to 1) =\n", A)
out = A @ V
print("\noutput = weights @ V =\n", out)
for i, t in enumerate(tokens):
    parts = ", ".join(f"{A[i, j]:.2f}x{tokens[j]}" for j in range(i + 1))
    print(f"  {t:>8} takes {parts}")

# ---------------------------------------------------------------- Part 2: GPT-2's heads
import torch
from transformers import AutoTokenizer, AutoModel
tok = AutoTokenizer.from_pretrained("gpt2")
model = AutoModel.from_pretrained("gpt2", attn_implementation="eager").eval()

def attentions(ids):
    with torch.no_grad():
        return torch.stack(model(ids, output_attentions=True).attentions)[:, 0]   # (12 layers, 12 heads, T, T)

# A random token sequence repeated twice. Random tokens remove all meaning,
# so a head can only score well by following a positional or copying rule.
g = torch.Generator().manual_seed(0)
T = 50
rand = torch.randint(1000, 40000, (1, T), generator=g)
ids = torch.cat([torch.tensor([[tok.bos_token_id]]), rand, rand], dim=1)    # length 1 + 2T
att = attentions(ids)
i = torch.arange(T + 1, 2 * T + 1)              # positions in the second copy
prev_score = att[:, :, i, i - 1].mean(-1)       # attention to the previous token
induct_score = att[:, :, i, i - T + 1].mean(-1) # attention to the token AFTER the earlier copy
first_score = att[:, :, i, 0].mean(-1)          # attention to the first token (the "sink")

def best(score, n=4):
    flat = score.flatten(); top = flat.argsort(descending=True)[:n]
    return [(f"L{int(t) // 12}.H{int(t) % 12}", round(float(flat[t]), 2)) for t in top]
print("\nPART 2: GPT-2 small has 12 layers x 12 heads = 144 heads")
print("  strongest previous-token heads:", best(prev_score))
print("  strongest induction heads:     ", best(induct_score))
print(f"  average attention to the first token, over all heads: {first_score.mean():.2f}")
print(f"  heads that put more than half their attention on the first token: {(first_score > 0.5).sum().item()} of 144")

# in-context copying: loss on the second copy vs. the first
from transformers import AutoModelForCausalLM
lm = AutoModelForCausalLM.from_pretrained("gpt2").eval()
with torch.no_grad():
    lp = torch.log_softmax(lm(ids).logits[0, :-1], -1)
nll = -lp[torch.arange(2 * T), ids[0, 1:]]
print(f"  loss on the first copy:  {nll[:T].mean():.2f} nats per token (random tokens are unpredictable)")
print(f"  loss on the second copy: {nll[T:].mean():.2f} nats per token (the model copies from the first)")

if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    sent = "The participants listened to the story while the EEG tracked the speech envelope."
    sid = tok(sent, return_tensors="pt").input_ids
    a = attentions(sid)
    labels = [tok.decode([t]) for t in sid[0]]
    pl, ph = [(int(t) // 12, int(t) % 12) for t in [prev_score.flatten().argmax()]][0]
    il, ih = [(int(t) // 12, int(t) % 12) for t in [induct_score.flatten().argmax()]][0]
    fig = plt.figure(figsize=(15, 9.5))
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05])
    for k, (sc, title) in enumerate([(prev_score, "previous-token score"), (induct_score, "induction score"), (first_score, "attention to the first token")]):
        ax = fig.add_subplot(gs[0, k])
        im = ax.imshow(sc.numpy(), cmap="magma", vmin=0, vmax=1)
        ax.set_xlabel("head"); ax.set_ylabel("layer"); ax.set_title(f"{title}, all 144 heads", fontsize=11)
        ax.set_xticks(range(0, 12, 2)); ax.set_yticks(range(0, 12, 2))
        fig.colorbar(im, ax=ax, fraction=0.046)
    for k, (L, H, name) in enumerate([(pl, ph, "a previous-token head"), (il, ih, "an induction head"), (0, 1, "layer 0, head 1")]):
        ax = fig.add_subplot(gs[1, k])
        ax.imshow(a[L, H].numpy(), cmap="Blues", vmin=0, vmax=1)
        ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels, rotation=90, fontsize=8)
        ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels, fontsize=8)
        ax.set_title(f"L{L}.H{H}: {name}\n(row = token that looks, column = token looked at)", fontsize=10)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/gpt2-heads.png", dpi=140)
