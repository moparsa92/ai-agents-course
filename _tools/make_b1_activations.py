import sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from math import erf
out = sys.argv[1]
z = np.linspace(-4, 4, 400)
gelu = 0.5*z*(1+np.vectorize(erf)(z/np.sqrt(2)))
fs = [("Step", (z > 0).astype(float), "McCulloch–Pitts 1943,\nRosenblatt's perceptron"),
      ("Sigmoid", 1/(1+np.exp(-z)), "output between 0 and 1;\nyes/no probability"),
      ("Tanh", np.tanh(z), "output between −1 and 1;\nolder RNNs"),
      ("ReLU", np.maximum(0, z), "max(0, z); most CNNs\nand MLPs since ~2011"),
      ("GELU", gelu, "smooth ReLU;\nBERT, GPT-2, GPT-3")]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
fig, ax = plt.subplots(1, 5, figsize=(16, 3.9))
cols = ["#475569", "#2563eb", "#0d9488", "#d97706", "#7c3aed"]
for a, (name, y, note), c in zip(ax, fs, cols):
    a.axhline(0, color="#cbd5e1", lw=1); a.axvline(0, color="#cbd5e1", lw=1)
    a.plot(z, y, color=c, lw=3)
    a.set_title(name, fontsize=15, fontweight="bold", color="#0f172a")
    a.text(0.03, 0.97, note, transform=a.transAxes, va="top", fontsize=10, color="#334155")
    a.set_xlabel("z (the weighted sum)"); a.set_xlim(-4, 4)
    a.set_ylim(-1.3, 4.2 if name in ("ReLU", "GELU") else 1.9)
    for s in ("top", "right"): a.spines[s].set_visible(False)
ax[0].set_ylabel("f(z) (the output)")
fig.suptitle("Activation functions: how a neuron turns its sum into an output", fontsize=17, fontweight="bold", x=0.01, ha="left", color="#0f172a")
fig.tight_layout(); fig.savefig(out + "/activations.png", dpi=160); print("ok")
