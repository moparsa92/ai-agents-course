"""Lesson B4.1: compute budgets and the Chinchilla scaling law.

Run:  python b4_01_scaling.py [figure_folder]
Needs: pip install numpy matplotlib
"""
import sys
import numpy as np

# Hoffmann et al. (2022), approach 3 fit: loss of a model with N parameters trained on D tokens
E, A, B, alpha, beta = 1.69, 406.4, 410.7, 0.34, 0.28
def loss(N, D): return E + A / N**alpha + B / D**beta

# ---------------------------------------------------------------- 1. training compute, C = 6 N D
models = [  # name, parameters, training tokens (published figures)
    ("GPT-2 small (2019)", 124e6, None),
    ("GPT-3 (2020)", 175e9, 300e9),
    ("Chinchilla (2022)", 70e9, 1.4e12),
    ("Llama 2 70B (2023)", 70e9, 2.0e12),
    ("Llama 3 8B (2024)", 8e9, 15e12),
    ("Llama 3 405B (2024)", 405e9, 15.6e12),
]
print("1. training compute with C = 6 N D")
for name, N, D in models:
    if D is None: continue
    print(f"   {name:<22} N = {N:.3g}  D = {D:.3g}  tokens per parameter {D/N:>6.0f}   C = {6*N*D:.2e} operations")
print(f"   tiny GPT of Lesson B3.3: C = {6*818048*3000*4096:.1e}")

# ---------------------------------------------------------------- 2. the compute-optimal split
print("\n2. for a fixed budget C, which model size gives the lowest predicted loss?")
rows = []
for C in [1e20, 1e21, 1e22, 1e23, 1e24, 1e25]:
    Ns = np.logspace(7, 13, 4000)
    Ds = C / (6 * Ns)
    L = loss(Ns, Ds)
    i = L.argmin()
    rows.append((C, Ns, L, Ns[i], Ds[i], L[i]))
    print(f"   C = {C:.0e}: best N = {Ns[i]:.2e}, D = {Ds[i]:.2e}, tokens per parameter {Ds[i]/Ns[i]:.0f}, loss {L[i]:.3f}")

print("\n3. the same budget as Llama 3 8B (8e9 x 15e12 tokens), spent differently")
C = 6 * 8e9 * 15e12
for N in [8e9, 20e9, 70e9]:
    D = C / (6 * N)
    print(f"   N = {N:.0e}, D = {D:.2e}: predicted loss {loss(N, D):.3f}")

if len(sys.argv) > 1:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    cols = plt.cm.viridis(np.linspace(0, 0.9, len(rows)))
    for (C, Ns, L, Nb, Db, Lb), c in zip(rows, cols):
        ok = (Ns > 1e7) & (L < 4)
        ax[0].plot(Ns[ok], L[ok], color=c, label=f"C = {C:.0e}")
        ax[0].plot(Nb, Lb, "o", color=c)
    ax[0].set_xscale("log"); ax[0].set_xlabel("parameters N (the rest of the budget goes into tokens)")
    ax[0].set_ylabel("predicted loss (nats per token)"); ax[0].set_ylim(1.8, 3.2)
    ax[0].set_title("Fixed compute budgets: each curve has a best model size (dots)", fontsize=11)
    ax[0].legend(frameon=False, fontsize=9); ax[0].spines[["top", "right"]].set_visible(False)
    for name, N, D in models:
        if D is None: continue
        ax[1].scatter(N, D, s=60, color="#7c3aed"); ax[1].annotate(name, (N, D), xytext=(6, -4), textcoords="offset points", fontsize=9)
    n = np.logspace(9, 12, 10)
    ax[1].plot(n, 20 * n, "--", color="#64748b", label="20 tokens per parameter (Chinchilla rule of thumb)")
    ax[1].legend(frameon=False, fontsize=9, loc="lower right")
    ax[1].set_xscale("log"); ax[1].set_yscale("log"); ax[1].set_xlim(8e8, 2e12); ax[1].set_ylim(1e11, 1e14)
    ax[1].set_xlabel("parameters N"); ax[1].set_ylabel("training tokens D")
    ax[1].set_title("Real models: since Chinchilla, far more tokens per parameter", fontsize=11)
    ax[1].spines[["top", "right"]].set_visible(False)
    fig.tight_layout(); fig.savefig(f"{sys.argv[1]}/scaling.png", dpi=150)
