import sys, runpy, io, contextlib, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
out = sys.argv[1]
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
C = {"blue": "#2563eb", "teal": "#0d9488", "amb": "#d97706", "vio": "#7c3aed", "red": "#dc2626", "slt": "#475569", "grn": "#059669"}

# ---------- 1. learning rate on a simple bowl ----------
L = lambda w: (w - 2) ** 2; dL = lambda w: 2 * (w - 2)
ws = np.linspace(-2.5, 6.5, 300)
fig, ax = plt.subplots(1, 3, figsize=(16, 4.6), sharey=True)
for a, (lr, name, col, note) in zip(ax, [(0.05, "Too small: lr = 0.05", C["slt"], "safe but slow:\nstill far away after 6 steps"),
                                         (0.4, "Good: lr = 0.4", C["grn"], "reaches the bottom\nin a few steps"),
                                         (1.05, "Too large: lr = 1.05", C["red"], "overshoots, and every\nstep gets worse")]):
    a.plot(ws, L(ws), color="#94a3b8", lw=2.5)
    w = 0.0; pts = [w]
    for _ in range(6): w = w - lr * dL(w); pts.append(w)
    pts = np.array(pts)
    a.plot(pts, L(pts), "-o", color=col, lw=2, ms=7)
    a.annotate("start", (pts[0], L(pts[0])), xytext=(pts[0] - 1.6, L(pts[0]) + 1.2), fontsize=10, color="#0f172a")
    a.set_title(name, fontsize=14, fontweight="bold", color="#0f172a")
    a.text(0.5, 0.97, note, transform=a.transAxes, ha="center", va="top", fontsize=10.5, color="#334155")
    a.set_xlabel("the weight w"); a.set_xlim(-2.5, 6.5); a.set_ylim(-0.3, 14)
    for s in ("top", "right"): a.spines[s].set_visible(False)
ax[0].set_ylabel("loss L(w)")
fig.suptitle("Gradient descent: each step moves the weight downhill by  learning rate × slope", fontsize=16, fontweight="bold", x=0.01, ha="left", color="#0f172a")
fig.tight_layout(); fig.savefig(out + "/learning-rate.png", dpi=160); plt.close(fig)

# ---------- 2. the real training run from the lesson code ----------
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(sys.argv[2])
Xtr, ytr, w, b, hist = g["X_train"], g["y_train"], g["w"], g["b"], g["hist"]
fig, ax = plt.subplots(1, 2, figsize=(14, 5.2))
ax[0].plot(hist, color=C["blue"], lw=2.5)
ax[0].axhline(np.log(2), color="#94a3b8", ls="--", lw=1.2); ax[0].text(300, np.log(2) + 0.01, "0.693 = guessing 50/50", ha="right", fontsize=10, color=C["slt"])
ax[0].set_title("Loss during training (lr = 0.5)", fontsize=14, fontweight="bold", color="#0f172a")
ax[0].set_xlabel("step"); ax[0].set_ylabel("binary cross-entropy (training epochs)")
for s in ("top", "right"): ax[0].spines[s].set_visible(False)
a = ax[1]
a.scatter(Xtr[ytr == 1, 0], Xtr[ytr == 1, 1], s=28, color=C["teal"], label="speech (1)", alpha=.85)
a.scatter(Xtr[ytr == 0, 0], Xtr[ytr == 0, 1], s=28, color=C["amb"], label="silence (0)", alpha=.85, marker="s")
xx = np.linspace(-4, 4, 50); a.plot(xx, -(w[0] * xx + b) / w[1], color=C["vio"], lw=2.5, label="learned border: w·x + b = 0")
a.set_xlim(-4, 4); a.set_ylim(-4, 4)
a.set_xlabel("x₁: envelope tracking (z-score)"); a.set_ylabel("x₂: alpha power (z-score)")
a.set_title(f"What the neuron learned: w = [{w[0]:.2f}, {w[1]:.2f}], b = {b:.2f}", fontsize=14, fontweight="bold", color="#0f172a")
a.legend(loc="lower left", fontsize=10, frameon=False)
for s in ("top", "right"): a.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(out + "/training-run.png", dpi=160); print("ok")
