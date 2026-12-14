"""Lesson B2.2: embeddings, looked at inside a real model (GPT-2 small, 124M parameters).

Run:  python b2_02_embeddings.py [figure_folder]
Needs: pip install torch transformers matplotlib scikit-learn adjustText
The first run downloads GPT-2 (about 550 MB) from Hugging Face.
"""
import sys
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel

torch.manual_seed(0)
tok = AutoTokenizer.from_pretrained("gpt2")
model = AutoModel.from_pretrained("gpt2", output_hidden_states=True).eval()

E = model.wte.weight.detach().numpy()          # token embedding matrix
P = model.wpe.weight.detach().numpy()          # position embedding matrix
print(f"token embedding matrix:    {E.shape}  -> {E.size:,} parameters")
print(f"position embedding matrix: {P.shape}  -> {P.size:,} parameters")
print(f"share of all GPT-2 parameters: {(E.size + P.size) / sum(p.numel() for p in model.parameters()):.1%}")

# ---------------------------------------------------------------- 1. one-hot times matrix = lookup
tid = tok.encode(" speech")[0]
one_hot = np.zeros(E.shape[0]); one_hot[tid] = 1
print(f"\n' speech' has id {tid}. one_hot @ E equals row {tid}: {np.allclose(one_hot @ E, E[tid])}")

# ---------------------------------------------------------------- 2. nearest neighbours by cosine similarity
En = E / np.linalg.norm(E, axis=1, keepdims=True)
def neighbours(word, k=8):
    ids = tok.encode(word)
    assert len(ids) == 1, f"{word!r} is {len(ids)} tokens"
    sims = En @ En[ids[0]]
    best = np.argsort(-sims)[1:k + 1]
    return [(tok.decode([i]), round(float(sims[i]), 2)) for i in best]

print("\nnearest tokens in GPT-2's input embedding space (cosine similarity):")
for w in [" brain", " speech", " Monday", " seven", " Paris"]:
    print(f"  {w!r:>10}: {neighbours(w)}")

def cos(a, b): return float(a @ b / np.linalg.norm(a) / np.linalg.norm(b))
pairs = [(" brain", " neuron"), (" brain", " cortex"), (" brain", " banana"), (" speech", " language"), (" speech", " guitar")]
print("\ncosine similarity of single-token words:")
for a, b in pairs:
    print(f"  {a!r:>9} vs {b!r:<10} {cos(E[tok.encode(a)[0]], E[tok.encode(b)[0]]):.3f}")

# ---------------------------------------------------------------- 3. analogy by vector arithmetic
def analogy(a, b, c, k=5):
    v = E[tok.encode(b)[0]] - E[tok.encode(a)[0]] + E[tok.encode(c)[0]]
    sims = En @ (v / np.linalg.norm(v))
    skip = {tok.encode(x)[0] for x in (a, b, c)}
    return [tok.decode([i]) for i in np.argsort(-sims) if i not in skip][:k]
print("\nanalogies (b - a + c):")
for a, b, c in [(" man", " king", " woman"), (" France", " Paris", " Japan"), (" walk", " walked", " run")]:
    print(f"  {b.strip()} - {a.strip()} + {c.strip()} -> {analogy(a, b, c)}")

# ---------------------------------------------------------------- 4. the same word in different contexts, layer by layer
sents = {
    "electric": "The electrode measured the electric field near the cortex.",
    "magnetic": "The sensor measured the magnetic field near the scalp.",
    "study":    "She changed her field of study to linguistics.",
    "farm":     "The farmer walked across the field to the barn.",
}
def run(sentence):
    enc = tok(sentence, return_tensors="pt")
    with torch.no_grad():
        hs = model(**enc).hidden_states           # 13 tensors: input embeddings + 12 layers
    return enc.input_ids[0], np.stack([h[0].numpy() for h in hs])   # (13, n_tokens, 768)

# Two quirks of GPT-2 must be removed before comparing hidden states:
#  - the FIRST token of every input gets a huge vector (an "attention sink"), so we never use it;
#  - a few dimensions are huge in every token ("outlier dimensions") and make all vectors look alike.
# So we z-score every dimension of every layer, using the tokens of a batch of ordinary sentences.
background = ["The participants listened to an audiobook while we recorded their EEG.",
              "Alpha power decreased when the listener paid attention to the story.",
              "We filtered the data between one and forty hertz before the analysis.",
              "The weather was cold, so the students stayed inside the library.",
              "He bought bread, cheese and apples at the market on Saturday."] + list(sents.values())
bg = np.concatenate([run(b)[1][:, 1:] for b in background], axis=1)   # skip token 0
layer_mean, layer_std = bg.mean(axis=1), bg.std(axis=1)                # (13, 768) each

def field_vectors(sentence):
    ids, H = run(sentence)
    pos = [i for i, t in enumerate(ids) if tok.decode([int(t)]) == " field"][0]
    return (H[:, pos] - layer_mean) / layer_std

V = {k: field_vectors(s) for k, s in sents.items()}
print("\ncosine similarity of ' field' between sentences, per layer (after z-scoring each dimension)")
print("  layer  electric~magnetic  electric~study  electric~farm")
rows = []
for L in range(13):
    r = (cos(V["electric"][L], V["magnetic"][L]), cos(V["electric"][L], V["study"][L]), cos(V["electric"][L], V["farm"][L]))
    rows.append(r)
    print(f"  {L:>5}  {r[0]:>17.3f}  {r[1]:>14.3f}  {r[2]:>13.3f}")

# ---------------------------------------------------------------- 5. figure
if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from sklearn.decomposition import PCA
    groups = {"brain and nerves": [" brain", " neuron", " cortex", " nerve", " neural", " spinal"],
              "sound and speech": [" speech", " sound", " voice", " audio", " noise", " music"],
              "weekdays": [" Monday", " Tuesday", " Friday", " Sunday", " Saturday", " Wednesday"],
              "numbers": [" one", " two", " three", " seven", " ten", " twenty"],
              "cities": [" Paris", " London", " Tokyo", " Berlin", " Chicago", " Phoenix"]}
    cols = ["#2563eb", "#db2777", "#059669", "#d97706", "#7c3aed"]
    words = [w for g in groups.values() for w in g]
    X = np.stack([E[tok.encode(w)[0]] for w in words])
    Z = PCA(2, random_state=0).fit_transform(X - E.mean(0))
    fig, ax = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw={"width_ratios": [1.1, 1]})
    from adjustText import adjust_text                # pip install adjustText (only for the figure)
    i = 0; texts = []
    for (g, ws), c in zip(groups.items(), cols):
        z = Z[i:i + len(ws)]; i += len(ws)
        ax[0].scatter(z[:, 0], z[:, 1], color=c, s=40, label=g)
        texts += [ax[0].text(x, y, w.strip(), fontsize=9, color=c) for (x, y), w in zip(z, ws)]
    adjust_text(texts, ax=ax[0], arrowprops=dict(arrowstyle="-", color="#94a3b8", lw=0.5))
    ax[0].set_title("GPT-2 input embeddings of 30 tokens, projected from 768 to 2 dimensions (PCA)", fontsize=11)
    ax[0].legend(frameon=False, fontsize=9); ax[0].set_xticks([]); ax[0].set_yticks([])
    R = np.array(rows)
    ax[1].plot(R[:, 0], "o-", color="#2563eb", label="electric field ~ magnetic field (same sense)")
    ax[1].plot(R[:, 1], "o-", color="#d97706", label="electric field ~ field of study")
    ax[1].plot(R[:, 2], "o-", color="#dc2626", label="electric field ~ farmer's field")
    ax[1].set_xlabel("layer (0 = input embedding)"); ax[1].set_ylabel("cosine similarity of ' field'")
    ax[1].set_title("The same token, in different sentences, as it moves up GPT-2's layers", fontsize=11)
    ax[1].legend(frameon=False, fontsize=9); ax[1].spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/gpt2-embeddings.png", dpi=150)
