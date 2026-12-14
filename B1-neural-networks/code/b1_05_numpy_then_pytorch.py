"""Lesson B1.5: the same network trained twice, first in NumPy by hand, then in PyTorch.

Task: decide from four EEG-style features whether an epoch was recorded while the
participant listened to speech (1) or to silence (0). The data are simulated so that
the answer depends on an INTERACTION between features, which one neuron cannot learn.

Run:  python b1_05_numpy_then_pytorch.py
Needs NumPy, Matplotlib and PyTorch (pip install torch).
"""
import numpy as np

rng = np.random.default_rng(0)

# ------------------------------------------------------------------ 1. simulated data
# 24 participants x 80 epochs. Features:
#   x1 envelope correlation, x2 alpha power, x3 theta power, x4 a noise feature
# Rule: speech gives a LARGE envelope correlation, positive or negative. A single neuron
# can only learn 'bigger x1 means speech', so it cannot use this.
n_sub, n_ep = 24, 80
rows = []
for s in range(n_sub):
    offset = rng.normal(0, 0.8, size=4)          # every brain and every cap is different
    x1 = rng.normal(0, 1, n_ep)                  # envelope correlation at a fixed lag
    x2 = rng.normal(0, 1, n_ep)                  # alpha power
    # The size of the correlation carries the information, not its sign: depending on the
    # lag and on the polarity of the channel, strong tracking can come out positive or negative.
    p_true = 1 / (1 + np.exp(-3 * (np.abs(x1) - 0.7)))
    y = (rng.random(n_ep) < p_true).astype(float)
    x3 = rng.normal(0.4 * y, 1)                  # theta: weakly higher during speech
    x4 = rng.normal(0, 1, n_ep)                  # pure noise
    X = np.column_stack([x1, x2, x3, x4]) + offset
    rows.append((np.full(n_ep, s), X, y, p_true))
sub = np.concatenate([r[0] for r in rows]); X = np.vstack([r[1] for r in rows]); y = np.concatenate([r[2] for r in rows])
p_bayes = np.concatenate([r[3] for r in rows])    # the true probabilities, known only because we simulated

# z-score features within each participant (removes the per-person offsets)
Xz = X.copy()
for s in range(n_sub):
    m = sub == s
    Xz[m] = (X[m] - X[m].mean(0)) / X[m].std(0)

# split by PARTICIPANT: 16 train, 4 validation, 4 test
order = rng.permutation(n_sub)
tr, va, te = [np.isin(sub, order[a:b]) for a, b in [(0, 16), (16, 20), (20, 24)]]
print(f"epochs: train {tr.sum()}, validation {va.sum()}, test {te.sum()}; "
      f"speech share {y.mean():.2f}")

def sigmoid(z): return 1 / (1 + np.exp(-z))
def bce(p, t): p = np.clip(p, 1e-7, 1 - 1e-7); return -np.mean(t * np.log(p) + (1 - t) * np.log(1 - p))
def acc(p, t): return np.mean((p > 0.5) == t)

# ------------------------------------------------------------------ 2. NumPy, by hand
def init(n_in, n_hid, seed=1):
    r = np.random.default_rng(seed)
    return {"W1": r.normal(0, np.sqrt(2 / n_in), (n_hid, n_in)), "b1": np.zeros(n_hid),   # He initialisation
            "W2": r.normal(0, np.sqrt(1 / n_hid), (1, n_hid)), "b2": np.zeros(1)}

def forward(P, X):
    z1 = X @ P["W1"].T + P["b1"]
    h = np.maximum(z1, 0)                         # ReLU
    z2 = h @ P["W2"].T + P["b2"]
    return z1, h, sigmoid(z2[:, 0])

def backward(P, X, t):
    z1, h, p = forward(P, X)
    n = len(t)
    dz2 = (p - t)[:, None] / n                    # (n, 1)  error at the output
    g = {"W2": dz2.T @ h, "b2": dz2.sum(0)}
    dh = dz2 @ P["W2"]                            # (n, hid) error sent back
    dz1 = dh * (z1 > 0)                           # ReLU slope is 1 or 0
    g["W1"] = dz1.T @ X; g["b1"] = dz1.sum(0)
    return g

def train_numpy(n_hid, epochs=200, lr=0.05, batch=32, seed=1):
    P = init(4, n_hid, seed); r = np.random.default_rng(seed)
    Xt, yt = Xz[tr], y[tr]
    best = (np.inf, None, 0); hist = []
    for ep in range(epochs):
        idx = r.permutation(len(yt))
        for i in range(0, len(yt), batch):        # mini-batch gradient descent
            b = idx[i:i + batch]
            g = backward(P, Xt[b], yt[b])
            for k in P: P[k] -= lr * g[k]
        lt = bce(forward(P, Xt)[2], yt); lv = bce(forward(P, Xz[va])[2], y[va])
        hist.append((lt, lv))
        if lv < best[0]: best = (lv, {k: v.copy() for k, v in P.items()}, ep)   # early stopping
    return best, np.array(hist)

print(f"best possible test accuracy (using the true probabilities): {acc(p_bayes[te], y[te]):.3f}")
se = np.sqrt(0.7 * 0.3 / te.sum())
print(f"95% interval on a test accuracy near 0.70 with {te.sum()} epochs: about +/-{1.96*se:.3f}")
print("\nNUMPY, BY HAND (accuracy on the 4 held-out test participants)")
results = {}
for name, n_hid in [("one neuron (no hidden layer)", 0), ("hidden layer of 16 ReLU", 16)]:
    if n_hid == 0:
        w = np.zeros(4); b0 = 0.0
        for _ in range(2000):
            p = sigmoid(Xz[tr] @ w + b0); e = p - y[tr]
            w -= 0.5 * Xz[tr].T @ e / tr.sum(); b0 -= 0.5 * e.mean()
        pt = sigmoid(Xz[te] @ w + b0)
        print(f"  {name:<30} test accuracy {acc(pt, y[te]):.3f}  weights {np.round(w, 2)}")
        results[name] = acc(pt, y[te])
    else:
        (lv, P, ep), hist = train_numpy(n_hid)
        pt = forward(P, Xz[te])[2]
        print(f"  {name:<30} test accuracy {acc(pt, y[te]):.3f}  (best validation epoch {ep})")
        results[name] = acc(pt, y[te]); np_hist = hist

# a gradient check on the NumPy network, as in Lesson B1.4
P = init(4, 16, 3); g = backward(P, Xz[:20], y[:20]); eps = 1e-6; worst = 0
for k in P:
    for i in np.ndindex(P[k].shape):
        P[k][i] += eps; up = bce(forward(P, Xz[:20])[2], y[:20])
        P[k][i] -= 2 * eps; dn = bce(forward(P, Xz[:20])[2], y[:20]); P[k][i] += eps
        worst = max(worst, abs((up - dn) / (2 * eps) - g[k][i]))
print(f"  gradient check, all {sum(v.size for v in P.values())} parameters: largest difference {worst:.1e}")

# ------------------------------------------------------------------ 3. PyTorch
import torch
from torch import nn

torch.manual_seed(1)
Xt = torch.tensor(Xz, dtype=torch.float32); yt = torch.tensor(y, dtype=torch.float32)
trm, vam, tem = (torch.tensor(m) for m in (tr, va, te))

# 3a. autograd gives the same gradients as our hand-written backward pass
P = init(4, 16, 3)
model = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Linear(16, 1))
with torch.no_grad():
    model[0].weight.copy_(torch.tensor(P["W1"])); model[0].bias.copy_(torch.tensor(P["b1"]))
    model[2].weight.copy_(torch.tensor(P["W2"])); model[2].bias.copy_(torch.tensor(P["b2"]))
loss = nn.BCEWithLogitsLoss()(model(Xt[:20]).squeeze(1), yt[:20])
loss.backward()
g = backward(P, Xz[:20], y[:20])
diff = np.abs(model[0].weight.grad.numpy() - g["W1"]).max()
print(f"\nPYTORCH\n  autograd vs. our backward pass, first-layer gradients: largest difference {diff:.1e}")

# 3b. the usual PyTorch training loop
class SpeechNet(nn.Module):
    def __init__(self, n_in=4, n_hid=16, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(n_in, n_hid), nn.ReLU(), nn.Dropout(p_drop),
                                 nn.Linear(n_hid, 1))
    def forward(self, x):
        return self.net(x).squeeze(-1)            # logits; the sigmoid lives inside the loss

model = SpeechNet()
opt = torch.optim.AdamW(model.parameters(), lr=1e-2, weight_decay=1e-3)
loss_fn = nn.BCEWithLogitsLoss()
Xtr, ytr = Xt[trm], yt[trm]
best = (float("inf"), None, 0); torch_hist = []
for epoch in range(200):
    model.train()
    for idx in torch.randperm(len(ytr)).split(32):
        opt.zero_grad()                           # 1. clear old gradients
        loss = loss_fn(model(Xtr[idx]), ytr[idx]) # 2. forward pass and loss
        loss.backward()                           # 3. backpropagation (autograd)
        opt.step()                                # 4. update the weights
    model.eval()
    with torch.no_grad():
        lt = loss_fn(model(Xtr), ytr).item(); lv = loss_fn(model(Xt[vam]), yt[vam]).item()
    torch_hist.append((lt, lv))
    if lv < best[0]:
        best = (lv, {k: v.clone() for k, v in model.state_dict().items()}, epoch)
model.load_state_dict(best[1]); model.eval()
with torch.no_grad():
    pt = torch.sigmoid(model(Xt[tem])).numpy()
print(f"  PyTorch, 16 ReLU + dropout, AdamW: test accuracy {acc(pt, y[te]):.3f} "
      f"(best validation epoch {best[2]})")
print(f"  parameters: {sum(p.numel() for p in model.parameters())}")

# ------------------------------------------------------------------ 4. figure
if __name__ == "__main__":
    import sys, matplotlib
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    th = np.array(torch_hist)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    for a, h, title in [(ax[0], np_hist, "NumPy, plain mini-batch gradient descent"),
                        (ax[1], th, "PyTorch, AdamW with dropout")]:
        a.plot(h[:, 0], label="training participants", color="#2563eb")
        a.plot(h[:, 1], label="validation participants", color="#dc2626")
        a.axvline(int(np.argmin(h[:, 1])), color="#64748b", ls="--", lw=1)
        a.set_title(title, fontsize=12); a.set_xlabel("epoch (one pass through the training data)")
        a.set_ylabel("binary cross-entropy"); a.legend(frameon=False); a.spines[["top", "right"]].set_visible(False)
    fig.suptitle("Training and validation loss. Dashed line: the epoch kept by early stopping", fontsize=13)
    fig.tight_layout(); fig.savefig(f"{out}/numpy-vs-pytorch.png", dpi=150)
