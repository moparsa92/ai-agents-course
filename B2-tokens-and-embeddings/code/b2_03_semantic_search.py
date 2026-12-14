"""Lesson B2.3: sentence embeddings and semantic search, compared with keyword search.

Run:  python b2_03_semantic_search.py [figure_folder]
Needs: pip install fastembed rank_bm25 numpy matplotlib
The first run downloads BAAI/bge-small-en-v1.5 (about 130 MB) from Hugging Face.
"""
import sys
import numpy as np
from fastembed import TextEmbedding
from rank_bm25 import BM25Okapi

# Twelve short study descriptions, written for this lesson (not real abstracts).
docs = [
    "EEG recorded while participants listened to an audiobook; low-frequency activity followed the speech envelope.",
    "Cortical entrainment to continuous speech measured with MEG during story listening.",
    "Temporal response functions show that neural tracking of phonetic features predicts comprehension.",
    "Alpha oscillations increase over parietal cortex when attention is withdrawn from an auditory stream.",
    "Selective attention in a two-talker cocktail-party scene can be decoded from single-trial EEG.",
    "Intracranial recordings from superior temporal gyrus encode spectrotemporal features of speech.",
    "A speech neuroprosthesis decoded attempted speech from motor cortex in a person with paralysis.",
    "Resting-state fMRI connectivity differs between musicians and non-musicians.",
    "Mismatch negativity to deviant tones is reduced in patients with schizophrenia.",
    "Self-supervised speech models predict brain responses along the auditory hierarchy.",
    "Sleep spindles during non-REM sleep support memory consolidation.",
    "Visual evoked potentials to checkerboard reversal in children with amblyopia.",
]
queries = {
    "Q1 brain following the rhythm of speech": [0, 1, 2],
    "Q2 which speaker someone is listening to, from EEG": [4],
    "Q3 deep learning models of speech compared with cortex": [9, 5],
    "Q4 restoring communication for people who cannot talk": [6],
    "Q5 envelope": [0],
}

model = TextEmbedding("BAAI/bge-small-en-v1.5")
D = np.array(list(model.embed(docs)))                       # (12, 384), already unit length
print(f"document embeddings: {D.shape}, vector length {np.linalg.norm(D[0]):.3f}")

# BGE models expect this instruction in front of short search queries
def embed_query(q):
    return np.array(list(model.embed(["Represent this sentence for searching relevant passages: " + q])))[0]

tokenize = lambda t: [w.strip(".,;:()").lower() for w in t.split()]
bm25 = BM25Okapi([tokenize(d) for d in docs])

def top(scores, k=3):
    order = np.argsort(-scores)[:k]
    return [(int(i), round(float(scores[i]), 3)) for i in order]

def rrf(*score_lists, k=60):
    """Reciprocal rank fusion: add 1/(k + rank) from every ranking.
    Documents with a score of 0 (no shared keyword) are left out of that ranking."""
    fused = np.zeros(len(docs))
    for sc in score_lists:
        ranked = [i for i in np.argsort(-sc) if sc[i] > 0]
        for rank, i in enumerate(ranked):
            fused[i] += 1 / (k + rank + 1)
    return fused

print()
hits = {"keyword (BM25)": 0, "embedding": 0, "hybrid (RRF)": 0}
for q, relevant in queries.items():
    text = q.split(" ", 1)[1]
    kw_s = np.array(bm25.get_scores(tokenize(text))); em_s = D @ embed_query(text)
    kw, em, hy = top(kw_s), top(em_s), top(rrf(kw_s, em_s), k=3)
    print(q)
    print(f"   keyword  : {kw}")
    print(f"   embedding: {em}")
    print(f"   hybrid   : {[i for i, _ in hy]}   relevant: {relevant}")
    hits["keyword (BM25)"] += kw[0][0] in relevant and kw[0][1] > 0
    hits["embedding"] += em[0][0] in relevant
    hits["hybrid (RRF)"] += hy[0][0] in relevant
print(f"\nqueries whose first result is relevant: {hits}")

# two known weaknesses
pairs = [("Alpha power increased during attention.", "Alpha power decreased during attention."),
         ("The effect was significant at 40 Hz.", "The effect was significant at 4 Hz."),
         ("The patient could not speak after the stroke.", "The patient spoke after the stroke.")]
print("\nsentences that differ in one critical detail:")
for a, b in pairs:
    va, vb = np.array(list(model.embed([a, b])))
    print(f"   {va @ vb:.3f}   {a!r} vs {b!r}")

if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    S = D @ D.T
    labels = ["EEG audiobook envelope", "MEG story entrainment", "TRF phonetic features", "alpha & attention",
              "cocktail-party decoding", "STG intracranial", "speech neuroprosthesis", "fMRI musicians",
              "MMN schizophrenia", "speech models & brain", "sleep spindles", "VEP amblyopia"]
    fig, ax = plt.subplots(figsize=(8.6, 7.2))
    im = ax.imshow(S, cmap="viridis", vmin=0.6, vmax=1)
    ax.set_xticks(range(12)); ax.set_xticklabels(labels, rotation=55, ha="right", fontsize=9)
    ax.set_yticks(range(12)); ax.set_yticklabels(labels, fontsize=9)
    for i in range(12):
        for j in range(12):
            ax.text(j, i, f"{S[i, j]:.2f}", ha="center", va="center", fontsize=6.5, color="w" if S[i, j] < 0.8 else "k")
    fig.colorbar(im, fraction=0.04, label="cosine similarity")
    ax.set_title("Cosine similarity between 12 study descriptions (bge-small-en-v1.5, 384 dimensions)", fontsize=10)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/similarity-matrix.png", dpi=150)
