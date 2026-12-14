"""Lesson B3.4: how a model turns probabilities into text, why the KV cache matters,
and what each layer 'thinks' the next token is (the logit lens).

Run:  python b3_04_generation.py [figure_folder]
Needs: pip install torch transformers matplotlib
"""
import sys, time
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

torch.manual_seed(0)
tok = AutoTokenizer.from_pretrained("gpt2")
lm = AutoModelForCausalLM.from_pretrained("gpt2").eval()

prompt = "In this EEG study, participants listened to"
ids = tok(prompt, return_tensors="pt").input_ids
with torch.no_grad():
    logits = lm(ids).logits[0, -1]

# ---------------------------------------------------------------- 1. temperature reshapes the distribution
print(f"PROMPT: {prompt!r}\n\n1. next-token probabilities at three temperatures")
for T in (0.5, 1.0, 1.5):
    p = torch.softmax(logits / T, -1)
    top = p.topk(6)
    ent = -(p * p.clamp_min(1e-12).log()).sum()
    pieces = ", ".join(f"{tok.decode([int(i)])!r} {float(v):.3f}" for v, i in zip(top.values, top.indices))
    print(f"   T={T}: {pieces}   (entropy {ent:.2f} nats)")

# ---------------------------------------------------------------- 2. top-k and top-p (nucleus) filtering
p = torch.softmax(logits, -1)
sp, si = p.sort(descending=True)
cum = sp.cumsum(0)
for top_p in (0.5, 0.9, 0.95):
    k = int((cum < top_p).sum()) + 1
    print(f"2. top-p {top_p}: keeps the {k} most likely tokens (they hold {float(cum[k-1]):.3f} of the probability)")

# ---------------------------------------------------------------- 3. the same prompt, four decoding methods
def generate(method, n=25, seed=1):
    torch.manual_seed(seed)
    kw = dict(max_new_tokens=n, pad_token_id=tok.eos_token_id)
    if method == "greedy": kw.update(do_sample=False)
    elif method == "T=0.7, top-p 0.9": kw.update(do_sample=True, temperature=0.7, top_p=0.9)
    elif method == "T=1.0": kw.update(do_sample=True, temperature=1.0, top_k=0)
    elif method == "T=1.8": kw.update(do_sample=True, temperature=1.8, top_k=0)
    with torch.no_grad():
        out = lm.generate(ids, **kw)
    return tok.decode(out[0, ids.shape[1]:])
print("\n3. continuations")
for m in ("greedy", "T=0.7, top-p 0.9", "T=1.0", "T=1.8"):
    print(f"   {m:<17} ...{generate(m)!r}")

# ---------------------------------------------------------------- 4. the KV cache
def timed(use_cache, n=200):
    torch.manual_seed(0)
    t = time.time()
    with torch.no_grad():
        lm.generate(ids, max_new_tokens=n, do_sample=False, use_cache=use_cache, pad_token_id=tok.eos_token_id)
    return time.time() - t
timed(True, 5)   # warm-up
with_c, without_c = timed(True), timed(False)
print(f"\n4. generating 200 tokens: with KV cache {with_c:.1f} s, without {without_c:.1f} s ({without_c / with_c:.1f}x slower)")
L, H, hd = 12, 12, 64
print(f"   cache size for GPT-2 small: 2 (K and V) x {L} layers x {H} heads x {hd} = {2*L*H*hd:,} numbers per token")
print(f"   Llama 3 8B (32 layers, 8 KV heads of 128): {2*32*8*128:,} numbers per token;"
      f" at 16 bits and 128,000 tokens: {2*32*8*128*2*128000/1e9:.1f} GB")

# ---------------------------------------------------------------- 5. the logit lens
text = "The capital of France is"
lids = tok(text, return_tensors="pt").input_ids
with torch.no_grad():
    hs = lm(lids, output_hidden_states=True).hidden_states       # embeddings + 12 layers
print(f"\n5. logit lens on {text!r}: the top guess for the next token if we stopped after each layer")
lens = []
torch.set_grad_enabled(False)
for Lr, h in enumerate(hs):
    h_last = h[0, -1] if Lr == 12 else lm.transformer.ln_f(h[0, -1])   # the last entry already has ln_f
    probs = torch.softmax(lm.lm_head(h_last), -1)
    top = probs.topk(3)
    paris = float(probs[tok.encode(" Paris")[0]])
    lens.append(paris)
    print(f"   after layer {Lr:>2}: " + ", ".join(f"{tok.decode([int(i)])!r} {float(v):.2f}" for v, i in zip(top.values, top.indices))
          + f"   | P(' Paris') = {paris:.3f}")

if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.6))
    for T, c in [(0.5, "#2563eb"), (1.0, "#059669"), (1.5, "#dc2626")]:
        pT = torch.softmax(logits / T, -1).sort(descending=True).values[:30]
        ax[0].plot(range(1, 31), pT.numpy(), "o-", ms=3, color=c, label=f"temperature {T}")
    ax[0].set_xlabel("rank of the token"); ax[0].set_ylabel("probability")
    ax[0].set_title(f"Next token after {prompt!r}", fontsize=11); ax[0].legend(frameon=False)
    ax[0].spines[["top", "right"]].set_visible(False)
    ax[1].plot(range(13), lens, "o-", color="#7c3aed")
    ax[1].set_xlabel("layer (0 = embeddings)"); ax[1].set_ylabel("P(' Paris') read out at this layer")
    ax[1].set_title("Logit lens: 'The capital of France is' -> ' Paris'", fontsize=11)
    ax[1].spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/generation.png", dpi=150)
