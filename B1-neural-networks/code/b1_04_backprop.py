"""Lesson B1.4: backpropagation by hand, for a 2-2-1 network, checked numerically.

Run:  python b1_04_backprop.py
Needs only NumPy.
"""
import numpy as np

np.set_printoptions(precision=4, suppress=True)

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

# One EEG epoch with two features (alpha power, speech-envelope correlation), label 1 = speech
x = np.array([0.8, 0.2])
y = 1.0

# Parameters. Row i of W1 holds the weights of hidden neuron i.
W1 = np.array([[0.5, -0.4],
               [0.3,  0.9]])
b1 = np.array([0.1, -0.2])
W2 = np.array([1.2, -0.7])
b2 = 0.05

def forward(W1, b1, W2, b2, x):
    z1 = W1 @ x + b1          # hidden pre-activations, shape (2,)
    h = sigmoid(z1)           # hidden activations
    z2 = W2 @ h + b2          # output pre-activation, a number
    p = sigmoid(z2)           # predicted probability of "speech"
    return z1, h, z2, p

def bce(p, y):
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))

# ---------- forward pass ----------
z1, h, z2, p = forward(W1, b1, W2, b2, x)
L = bce(p, y)
print("FORWARD")
print("z1 =", z1)
print("h  =", h)
print(f"z2 = {z2:.4f}")
print(f"p  = {p:.4f}")
print(f"L  = {L:.4f}")

# ---------- backward pass (chain rule, from the loss back to the input) ----------
dz2 = p - y                       # dL/dz2 for sigmoid + binary cross-entropy
dW2 = dz2 * h                     # dL/dW2
db2 = dz2                         # dL/db2
dh = dz2 * W2                     # dL/dh: the error sent back to each hidden neuron
dz1 = dh * h * (1 - h)            # through the sigmoid: sigma'(z) = h(1-h)
dW1 = np.outer(dz1, x)            # dL/dW1
db1 = dz1                         # dL/db1
print("\nBACKWARD")
print(f"dL/dz2 = {dz2:.4f}")
print("dL/dW2 =", dW2)
print(f"dL/db2 = {db2:.4f}")
print("dL/dh  =", dh)
print("sigma'(z1) = h(1-h) =", h * (1 - h))
print("dL/dz1 =", dz1)
print("dL/dW1 =\n", dW1)
print("dL/db1 =", db1)

# ---------- gradient check: nudge every parameter and watch the loss ----------
eps = 1e-6
def numeric(param_name, idx):
    P = {"W1": W1.copy(), "b1": b1.copy(), "W2": W2.copy(), "b2": np.array(b2)}
    P[param_name][idx] += eps
    up = bce(forward(P["W1"], P["b1"], P["W2"], float(P["b2"]), x)[3], y)
    P[param_name][idx] -= 2 * eps
    dn = bce(forward(P["W1"], P["b1"], P["W2"], float(P["b2"]), x)[3], y)
    return (up - dn) / (2 * eps)

print("\nGRADIENT CHECK (backprop vs. finite difference)")
worst = 0.0
for name, grad in [("W1", dW1), ("b1", db1), ("W2", dW2), ("b2", np.array(db2))]:
    for idx in np.ndindex(grad.shape):
        n = numeric(name, idx)
        a = grad[idx]
        worst = max(worst, abs(a - n))
        print(f"{name}{list(idx)}: backprop {a: .6f}   numeric {n: .6f}")
print(f"largest difference: {worst:.2e}")

# ---------- one gradient-descent step ----------
lr = 0.5
W1n, b1n = W1 - lr * dW1, b1 - lr * db1
W2n, b2n = W2 - lr * dW2, b2 - lr * db2
p_new = forward(W1n, b1n, W2n, b2n, x)[3]
print(f"\nAFTER ONE STEP (lr = {lr}): p {p:.4f} -> {p_new:.4f}, "
      f"loss {L:.4f} -> {bce(p_new, y):.4f}")

# ---------- vanishing gradients: the same chain through many sigmoid layers ----------
print("\nVANISHING GRADIENT: largest possible factor per sigmoid layer is 0.25")
for depth in [1, 5, 10, 20]:
    print(f"{depth:>2} layers: at most 0.25^{depth} = {0.25**depth:.2e}")
