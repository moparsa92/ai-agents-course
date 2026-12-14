"""Lesson B1.3: loss functions and gradient descent.

We train ONE neuron (logistic regression) to tell 'speech' from 'silence' epochs,
using simulated EEG features. Everything is done by hand with NumPy.

Run:  python b1_03_gradient_descent.py
"""
import numpy as np

rng = np.random.default_rng(42)

# ------------------------------------------------------------------ 1. simulated data
# 200 epochs, 2 features: x1 = envelope tracking, x2 = alpha power (both z-scored)
n = 200
y = rng.integers(0, 2, size=n)                     # 1 = speech, 0 = silence
x1 = rng.normal(loc=np.where(y == 1, 1.0, -1.0), scale=1.0)   # tracking is higher during speech
x2 = rng.normal(loc=np.where(y == 1, -0.5, 0.5), scale=1.0)   # alpha is lower during speech
X = np.column_stack([x1, x2])

# keep 50 epochs aside to test on data the model never saw
X_train, y_train = X[:150], y[:150]
X_test, y_test = X[150:], y[150:]

def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

def bce_loss(p, y, eps=1e-12):
    """Binary cross-entropy: the average surprise of the true labels."""
    p = np.clip(p, eps, 1 - eps)
    return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))

# ------------------------------------------------------------------ 2. the loss of one guess
print("1. What the loss means for one epoch whose true label is 1 (speech):")
for p in [0.99, 0.9, 0.6, 0.5, 0.1, 0.01]:
    print(f"   model says p = {p:<4}  ->  loss = {-np.log(p):.3f}")

# ------------------------------------------------------------------ 3. gradient descent
def train(lr, steps=300, verbose=False):
    w = np.zeros(2); b = 0.0                         # start knowing nothing
    history = []
    for step in range(steps + 1):
        p = sigmoid(X_train @ w + b)                 # forward pass
        loss = bce_loss(p, y_train)
        history.append(loss)
        if verbose and step in (0, 1, 2, 5, 10, 50, 100, 200, 300):
            print(f"   step {step:>3}: loss = {loss:.4f}   w = {np.round(w, 3)}   b = {b:+.3f}")
        # gradients of the loss with respect to w and b (derived in the lesson)
        err = p - y_train                            # shape (150,)
        grad_w = X_train.T @ err / len(y_train)      # shape (2,)
        grad_b = err.mean()
        # the update: a small step DOWNHILL, against the gradient
        w -= lr * grad_w
        b -= lr * grad_b
    return w, b, history

print("\n2. Gradient descent with learning rate 0.5")
w, b, hist = train(lr=0.5, verbose=True)

acc_train = np.mean((sigmoid(X_train @ w + b) > 0.5) == y_train)
acc_test = np.mean((sigmoid(X_test @ w + b) > 0.5) == y_test)
print(f"\n   accuracy on training epochs: {acc_train:.2%}")
print(f"   accuracy on held-out epochs: {acc_test:.2%}")

# ------------------------------------------------------------------ 4. learning rates
print("\n3. The same training with different learning rates (loss after 300 steps):")
for lr in [0.001, 0.05, 0.5, 5.0, 50.0]:
    _, _, h = train(lr)
    went_up = any(b2 > a2 + 1e-12 for a2, b2 in zip(h, h[1:]))
    print(f"   lr = {lr:<6}  loss: start {h[0]:.4f} -> end {h[-1]:.4f}   loss ever went up: {went_up}")

# ------------------------------------------------------------------ 5. check the gradient numerically
print("\n4. Checking the gradient formula with a finite difference")
w0 = np.array([0.3, -0.2]); b0 = 0.1; h = 1e-6
p0 = sigmoid(X_train @ w0 + b0)
analytic = X_train.T @ (p0 - y_train) / len(y_train)
numeric = np.array([
    (bce_loss(sigmoid(X_train @ (w0 + h * e) + b0), y_train) -
     bce_loss(sigmoid(X_train @ (w0 - h * e) + b0), y_train)) / (2 * h)
    for e in np.eye(2)])
print("   formula :", np.round(analytic, 6))
print("   numeric :", np.round(numeric, 6))
