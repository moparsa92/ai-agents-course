"""Lesson B1.1: one artificial neuron, written out by hand and then with NumPy.

Run:  python b1_01_neuron.py
"""
import numpy as np

# Three features from one 2-second EEG epoch (already scaled to 0..1):
#   x1 = theta power, x2 = alpha power, x3 = correlation with the speech envelope
x = np.array([0.8, 0.2, 0.6])

# The neuron's parameters. Here we choose them by hand; in Lesson B1.3 they are learned.
w = np.array([1.5, -2.0, 3.0])   # alpha gets a negative (inhibitory) weight
b = -1.0                         # bias: how easily the neuron responds

# 1) The weighted sum, written out
z = w[0]*x[0] + w[1]*x[1] + w[2]*x[2] + b
print("z by hand:      ", z)

# 2) The same thing as a dot product
z = np.dot(w, x) + b             # or: w @ x + b
print("z as w @ x + b: ", z)

# 3) The activation: sigmoid squeezes z into 0..1
def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))

y = sigmoid(z)
print(f"y = sigmoid(z): {y:.3f}  -> 'listening to speech' with p = {y:.2f}")

# 4) Many epochs at once (a batch). Each row is one epoch.
X = np.array([[0.8, 0.2, 0.6],
              [0.3, 0.7, 0.1],
              [0.5, 0.4, 0.4],
              [0.9, 0.1, 0.9]])
Z = X @ w + b                    # shape (4,): one sum per epoch
Y = sigmoid(Z)
for i, (zi, yi) in enumerate(zip(Z, Y)):
    print(f"epoch {i}: z = {zi:+.2f}   y = {yi:.3f}   decision = {'speech' if yi > 0.5 else 'silence'}")

# 5) The decision boundary: y = 0.5 exactly where z = 0, i.e. w @ x + b = 0.
#    In 3-D that is a flat plane. One neuron can only ever split the data with one plane.
