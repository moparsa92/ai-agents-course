"""Lesson B3.2: GPT-2 small rebuilt by hand from its weights, checked against Hugging Face,
with every parameter counted.

Run:  python b3_02_gpt2_by_hand.py
Needs: pip install torch transformers
"""
import math
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

tok = AutoTokenizer.from_pretrained("gpt2")
hf = AutoModelForCausalLM.from_pretrained("gpt2").eval()
W = {k: v.detach() for k, v in hf.state_dict().items()}
d, n_head, n_layer = 768, 12, 12
hd = d // n_head

# ---------------------------------------------------------------- 1. count every parameter
def n(name): return W[name].numel()
emb = n("transformer.wte.weight") + n("transformer.wpe.weight")
per_block = {
    "LayerNorm 1 (scale + shift)": n("transformer.h.0.ln_1.weight") + n("transformer.h.0.ln_1.bias"),
    "attention: W_Q, W_K, W_V together": n("transformer.h.0.attn.c_attn.weight") + n("transformer.h.0.attn.c_attn.bias"),
    "attention: output W_O": n("transformer.h.0.attn.c_proj.weight") + n("transformer.h.0.attn.c_proj.bias"),
    "LayerNorm 2": n("transformer.h.0.ln_2.weight") + n("transformer.h.0.ln_2.bias"),
    "MLP up: 768 -> 3072": n("transformer.h.0.mlp.c_fc.weight") + n("transformer.h.0.mlp.c_fc.bias"),
    "MLP down: 3072 -> 768": n("transformer.h.0.mlp.c_proj.weight") + n("transformer.h.0.mlp.c_proj.bias"),
}
block = sum(per_block.values())
final_ln = n("transformer.ln_f.weight") + n("transformer.ln_f.bias")
print("PARAMETERS")
print(f"  token embeddings 50257 x 768:      {n('transformer.wte.weight'):>12,}")
print(f"  position embeddings 1024 x 768:    {n('transformer.wpe.weight'):>12,}")
for k, v in per_block.items():
    print(f"  per block, {k:<34}{v:>12,}")
print(f"  one block in total:                {block:>12,}")
print(f"  12 blocks:                         {12 * block:>12,}")
print(f"  final LayerNorm:                   {final_ln:>12,}")
print(f"  output layer: shares the token embedding matrix (weight tying), 0 extra")
total = emb + 12 * block + final_ln
print(f"  TOTAL:                             {total:>12,}   (Hugging Face count: {sum(p.numel() for p in hf.parameters()):,})")
attn = per_block['attention: W_Q, W_K, W_V together'] + per_block['attention: output W_O']
mlp = per_block['MLP up: 768 -> 3072'] + per_block['MLP down: 3072 -> 768']
print(f"  inside a block: attention {attn / block:.0%}, MLP {mlp / block:.0%}, LayerNorms {1 - (attn + mlp) / block:.2%}")

# ---------------------------------------------------------------- 2. the forward pass, written out
def layer_norm(x, g, b, eps=1e-5):
    mu = x.mean(-1, keepdim=True); var = x.var(-1, keepdim=True, unbiased=False)
    return (x - mu) / torch.sqrt(var + eps) * g + b

def gelu(x):   # the tanh approximation used by GPT-2
    return 0.5 * x * (1 + torch.tanh(math.sqrt(2 / math.pi) * (x + 0.044715 * x ** 3)))

def gpt2_forward(ids, keep=None):
    T = ids.shape[0]
    x = W["transformer.wte.weight"][ids] + W["transformer.wpe.weight"][:T]      # (T, 768)
    mask = torch.triu(torch.ones(T, T, dtype=torch.bool), 1)
    for L in range(n_layer):
        p = f"transformer.h.{L}."
        # --- attention sub-layer (pre-norm, then add back to the residual stream)
        h = layer_norm(x, W[p + "ln_1.weight"], W[p + "ln_1.bias"])
        qkv = h @ W[p + "attn.c_attn.weight"] + W[p + "attn.c_attn.bias"]     # (T, 3*768)
        q, k, v = qkv.split(d, dim=1)
        q, k, v = (t.view(T, n_head, hd).transpose(0, 1) for t in (q, k, v))  # (12, T, 64)
        s = q @ k.transpose(1, 2) / math.sqrt(hd)
        a = torch.softmax(s.masked_fill(mask, float("-inf")), -1)
        o = (a @ v).transpose(0, 1).reshape(T, d)                              # heads side by side
        x = x + o @ W[p + "attn.c_proj.weight"] + W[p + "attn.c_proj.bias"]
        # --- MLP sub-layer
        h = layer_norm(x, W[p + "ln_2.weight"], W[p + "ln_2.bias"])
        h = gelu(h @ W[p + "mlp.c_fc.weight"] + W[p + "mlp.c_fc.bias"])        # (T, 3072)
        x = x + h @ W[p + "mlp.c_proj.weight"] + W[p + "mlp.c_proj.bias"]
        if keep is not None: keep.append(x.clone())
    x = layer_norm(x, W["transformer.ln_f.weight"], W["transformer.ln_f.bias"])
    return x @ W["transformer.wte.weight"].T                                     # logits (T, 50257)

text = "The participants listened to the story while the EEG tracked the speech"
ids = tok(text, return_tensors="pt").input_ids[0]
with torch.no_grad():
    mine = gpt2_forward(ids)
    ref = hf(ids[None]).logits[0]
print(f"\nFORWARD PASS on {len(ids)} tokens")
print(f"  largest difference between our logits and Hugging Face's: {(mine - ref).abs().max():.2e}")
p = torch.softmax(mine[-1], -1)
top = p.topk(5)
print("  next-token prediction after '... tracked the speech':")
for prob, i in zip(top.values, top.indices):
    print(f"     {tok.decode([int(i)])!r:<14} {prob:.3f}")

# ---------------------------------------------------------------- 3. the residual stream grows
keep = []
with torch.no_grad(): gpt2_forward(ids, keep)
print("\nRESIDUAL STREAM: average vector length per layer (tokens 1 onward)")
for L, x in enumerate(keep):
    print(f"  after block {L:>2}: {x[1:].norm(dim=-1).mean():8.1f}")

# ---------------------------------------------------------------- 4. compute per token
flops = 2 * (total - emb)            # one multiply and one add per weight, per token
out_layer = 2 * n("transformer.wte.weight")
print(f"\nCOMPUTE PER TOKEN: about {flops / 1e6:.0f} million operations in the 12 blocks (2 per weight),")
print(f"  plus {out_layer / 1e6:.0f} million for the output layer, plus attention, which grows with context length.")
