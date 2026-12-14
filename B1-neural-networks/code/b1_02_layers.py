"""Lesson B1.2: layers, hidden layers, shapes, and why we need non-linearity.

Run:  python b1_02_layers.py
"""
import numpy as np

def step(z):
    return (z > 0).astype(float)

def relu(z):
    return np.maximum(0.0, z)

def softmax(s):
    e = np.exp(s - s.max(axis=-1, keepdims=True))   # minus the max: avoids overflow
    return e / e.sum(axis=-1, keepdims=True)

# ---------------------------------------------------------------- 1. XOR by hand
print("1. XOR with one hidden layer")
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float)
W1 = np.array([[1, 1],     # hidden neuron 1 = OR
               [1, 1]],    # hidden neuron 2 = AND
              dtype=float)
b1 = np.array([-0.5, -1.5])
W2 = np.array([1.0, -1.0]) # output = h1 AND NOT h2
b2 = -0.5

H = step(X @ W1.T + b1)
Y = step(H @ W2 + b2)
for x, h, y in zip(X, H, Y):
    print(f"   x = {x}   hidden = {h}   y = {y:.0f}")

# ---------------------------------------------------------------- 2. a 3-4-4-2 network
print("\n2. Forward pass through a 3-4-4-2 network")
rng = np.random.default_rng(0)
sizes = [3, 4, 4, 2]
params = []
for n_in, n_out in zip(sizes[:-1], sizes[1:]):
    W = rng.normal(0, 1 / np.sqrt(n_in), size=(n_out, n_in))  # shape (out, in)
    b = np.zeros(n_out)
    params.append((W, b))
    print(f"   W {W.shape}  b {b.shape}  -> {W.size + b.size} parameters")
print("   total parameters:", sum(W.size + b.size for W, b in params))

x = np.array([0.8, 0.2, 0.6])            # one EEG epoch, 3 features
h = x
for i, (W, b) in enumerate(params):
    z = W @ h + b
    h = relu(z) if i < len(params) - 1 else z   # no ReLU on the last layer
    print(f"   after layer {i+1}: shape {h.shape}  values {np.round(h, 3)}")
p = softmax(h)
print("   softmax ->", np.round(p, 3), " sums to", p.sum())

# A batch of 5 epochs goes through with the same code: only the first shape changes
Xb = rng.random((5, 3))
h = Xb
for i, (W, b) in enumerate(params):
    h = h @ W.T + b
    if i < len(params) - 1:
        h = relu(h)
print("   batch of 5 -> output shape", h.shape)

# ---------------------------------------------------------------- 3. without non-linearity
print("\n3. Two linear layers collapse into one")
A = rng.normal(size=(4, 3)); B = rng.normal(size=(2, 4)); v = rng.normal(size=3)
print("   B @ (A @ v) =", np.round(B @ (A @ v), 6))
print("   (B @ A) @ v =", np.round((B @ A) @ v, 6), " <- one 2x3 matrix does the same job")

# ---------------------------------------------------------------- 4. the MLP inside GPT-2 small
print("\n4. Parameter count of one GPT-2 small MLP block (768 -> 3072 -> 768)")
d, d_ff = 768, 3072
print("  ", d * d_ff + d_ff + d_ff * d + d, "parameters, and GPT-2 small has 12 of these blocks")
