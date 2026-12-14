# Course B1 test · Neural networks from zero

Fourteen questions, from one neuron to a PyTorch training loop. Do them on paper first.
A calculator is fine. Write each answer down before you open the answer key at the
bottom. Aim for 11 out of 14. If you score lower, the "Lesson" column tells you which
lesson to reread.

| # | Lesson | Question |
|---|---|---|
| 1 | B1.1 | A neuron has weights w = [2, −1], bias b = −0.5 and a sigmoid activation. What is its output for x = [1, 0.5]? |
| 2 | B1.1 | Name two ways an artificial neuron differs from a cortical pyramidal neuron. |
| 3 | B1.2 | How many parameters does a 64-32-32-3 fully connected network have (weights and biases)? |
| 4 | B1.2 | What does softmax give for the logits [1, 1, 1]? What about [101, 101, 101]? |
| 5 | B1.2 | Why can no single neuron solve XOR, and what does a hidden layer change? |
| 6 | B1.2 | Why is a deep network with no activation functions no better than one layer? |
| 7 | B1.3 | A speech epoch (y = 1) gets p = 0.7. What is its binary cross-entropy, and what is ∂L/∂z at the output? |
| 8 | B1.3 | The loss goes up and down wildly and then becomes `nan`. What is the most likely cause, and the first fix? |
| 9 | B1.3 | An LLM has a test cross-entropy of 2.0 nats per token. What is its perplexity, in words? |
| 10 | B1.4 | Output: sigmoid with BCE, p = 0.8, y = 0. Hidden activations (sigmoid) h = [0.5, 0.2], output weights W₂ = [2, −1]. Compute ∂L/∂W₂, ∂L/∂h and ∂L/∂z for both hidden neurons. |
| 11 | B1.4 | With sigmoid activations, what is the largest possible activation factor after 8 layers? Name two changes that let modern networks train with 100+ layers. |
| 12 | B1.5 | Find three bugs in the code below. |
| 13 | B1.5 | A decoder reaches 60% accuracy on 200 test EEG epochs. Give an approximate 95% interval. Is it above chance (50%)? |
| 14 | B1.3, B1.5 | A paper splits 30 participants' EEG epochs randomly into 80% training and 20% test and reports 92% accuracy. What is wrong, and how would you redo it? |

Code for question 12:

```python
model = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Dropout(0.2),
                      nn.Linear(16, 1), nn.Sigmoid())
loss_fn = nn.BCEWithLogitsLoss()
opt = torch.optim.AdamW(model.parameters(), lr=1e-2)
for epoch in range(100):
    for xb, yb in batches:
        loss = loss_fn(model(xb).squeeze(-1), yb)
        loss.backward()
        opt.step()
    val_acc = accuracy(model(X_val), y_val)
```

---

## Answer key

**1.** z = 2·1 + (−1)·0.5 − 0.5 = 1.0. σ(1.0) = **0.731**.

**2.** Any two of these: a real neuron fires discrete spikes in time, while the
artificial one outputs a single number. Real dendrites do nonlinear processing of their
own. Real synapses are either excitatory or inhibitory (Dale's principle), while
artificial weights can change sign. Real neurons don't learn by backpropagation. Real
neurons have rich dynamics such as adaptation and refractoriness.

**3.** (64·32 + 32) + (32·32 + 32) + (32·3 + 3) = 2,080 + 1,056 + 99 = **3,235**.

**4.** [1/3, 1/3, 1/3] in both cases. Softmax depends only on the *differences* between
logits. In code you subtract the largest logit first, so that exp(101) does not
overflow.

**5.** One neuron draws one straight line (a hyperplane). XOR's two classes sit on
opposite corners, so no single line separates them. A hidden layer maps the inputs into
new features (for example OR and AND) in which the classes *can* be separated by a
line.

**6.** A linear layer after a linear layer is still a linear function:
W₂(W₁x + b₁) + b₂ = (W₂W₁)x + (W₂b₁ + b₂). Without nonlinear activations, any number of
layers collapses into one.

**7.** L = −log(0.7) = **0.357**. ∂L/∂z = p − y = **−0.3**, so z (and p) will be pushed
up.

**8.** The learning rate is too high, so each step overshoots the bottom of the loss
surface and the values blow up. Lower it by 3–10× first. Also check that the features
are scaled, because unscaled features make the same problem worse.

**9.** e² ≈ **7.4**. On average the model is as unsure as if it were choosing uniformly
between about 7 tokens.

**10.**
- ∂L/∂z_out = p − y = **0.8**.
- ∂L/∂W₂ = 0.8 · h = **[0.4, 0.16]**; ∂L/∂b₂ = 0.8.
- ∂L/∂h = 0.8 · W₂ = **[1.6, −0.8]**.
- h(1 − h) = [0.25, 0.16], so ∂L/∂z_hidden = **[0.4, −0.128]**.

**11.** 0.25⁸ ≈ **1.5 × 10⁻⁵**. Any two of these: ReLU-family activations, residual
connections, normalisation layers (LayerNorm or RMSNorm), careful initialisation (He or
Xavier), and gradient clipping (against exploding gradients).

**12.**
1. `nn.Sigmoid()` at the end, combined with `BCEWithLogitsLoss`, applies the sigmoid
   twice. Remove the `nn.Sigmoid()`.
2. There is no `opt.zero_grad()`, so gradients pile up across batches. Call it before
   `loss.backward()`.
3. Validation runs with dropout on and with gradients recorded. Call `model.eval()`
   and use `with torch.no_grad():` for validation, then `model.train()` before the next
   training epoch.

(Also accept: no early stopping or best-weight saving, and no `torch.sigmoid` before
thresholding once the final `nn.Sigmoid()` is removed.)

**13.** The standard error is √(0.6 · 0.4 / 200) = 0.035, so the 95% interval is about
0.6 ± 0.068 = **[0.53, 0.67]**. That excludes 0.50, so yes, but only just. A
permutation test across participants is the more appropriate check, because EEG epochs
from the same person are not independent.

**14.** Epochs from the same participant end up in both the training and the test set.
Each person's EEG has its own signature, so the model can partly recognise the person
instead of the condition, and the accuracy is inflated. Redo it with a
**participant-wise split**: leave-one-participant-out, or group k-fold with the
participant as the group. Normalise using only training statistics or within each
participant, choose all settings on validation participants, and report the mean and
spread across held-out participants.
