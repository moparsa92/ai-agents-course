# Lesson B1.5 · Build and train a network: NumPy first, then PyTorch

*Code for this lesson: [`code/b1_05_numpy_then_pytorch.py`](../code/b1_05_numpy_then_pytorch.py).
It needs NumPy, Matplotlib and PyTorch (`pip install torch`). It runs in about 15
seconds on a laptop CPU.*

## In plain words

You now know every piece: neurons and layers (B1.1, B1.2), loss and gradient descent
(B1.3), and backpropagation (B1.4). This lesson puts them together twice.

First you write a full training program in NumPy. You do the forward pass,
backpropagation, mini-batches, a validation set and early stopping yourself. Then you
write the same network in PyTorch, the library most research labs and AI companies use
for training. You'll see that PyTorch's `loss.backward()` gives the same gradients
as the code you wrote by hand, to eight decimal places. After that, PyTorch stops
being a black box. It is your NumPy program with automatic gradients, ready-made
optimisers and GPU support.

One warning about words before we start. In EEG, an **epoch** is a short segment of the
recording. In machine learning, an **epoch** is one full pass through the training data.
This lesson uses both, so I always write "EEG epoch" or "training epoch".

## The task

There are 24 simulated participants with 80 EEG epochs each, and four features per EEG
epoch:

| Feature | Meaning | Is it informative? |
|---|---|---|
| x₁ | correlation between the EEG and the speech envelope at one lag | yes, but only its **size**: strong tracking can come out positive or negative depending on the lag and the channel polarity |
| x₂ | alpha power | no |
| x₃ | theta power | a little: slightly higher during speech |
| x₄ | pure noise | no |

Each participant also gets their own random offset on every feature, as real
participants do (different skull thickness, cap fit, impedance). The label is 1 for
speech and 0 for silence.

I chose the rule for x₁ deliberately. One neuron computes a weighted sum, so it can only
learn "larger x₁ means speech" or "smaller x₁ means speech". It cannot learn "larger
|x₁| means speech". A hidden layer can, because two ReLU units can build |x₁| as
ReLU(x₁) + ReLU(−x₁). This is the XOR lesson from B1.2 in a more realistic form.

Because the data are simulated, we know the true probability for every EEG epoch. A
classifier that knew those probabilities exactly would reach **71.9%** on the test set.
That is the ceiling. No model can do reliably better, because the labels are noisy.

## The diagram

![Loss curves for NumPy and PyTorch](../figures/numpy-vs-pytorch.png)

Training loss (blue) keeps falling for as long as you train. Validation loss (red)
stops falling and starts to rise slowly. From that point the network is learning
details of the 16 training participants that don't carry over to new people. The
dashed line marks the training epoch with the lowest validation loss. **Early
stopping** keeps the weights from that epoch. AdamW (right) gets there in 9 training
epochs, while plain gradient descent (left) needs about 50.

## How it works inside

### 1. Preparing the data the way an EEG study should

Two steps come before any training, and both matter more than the choice of network:

1. **Normalise within each participant.** Each feature is z-scored using that
   participant's own mean and standard deviation. This removes the per-person offsets.
   It only uses that participant's unlabelled features, so it does not leak labels.
2. **Split by participant.** 16 participants for training, 4 for validation (to choose
   when to stop), and 4 for the final test. Nothing from the test participants is
   touched until the very end. In Lesson B1.3 you saw why splitting by EEG epoch instead
   inflates the score.

| Set | Participants | EEG epochs | Used for |
|---|---|---|---|
| Training | 16 | 1,280 | computing gradients and updating weights |
| Validation | 4 | 320 | choosing the training epoch to keep, and any other settings |
| Test | 4 | 320 | one final, honest number |

### 2. The NumPy network

The network is 4 inputs, 16 hidden ReLU units and 1 sigmoid output. That gives
4·16 + 16 + 16·1 + 1 = **97 parameters**.

**Initialisation.** The first-layer weights are drawn from a normal distribution with
standard deviation √(2/4). This is **He initialisation**, the right scale for ReLU,
so the signal neither dies out nor blows up as it passes through the layer (B1.4,
section 7). The biases start at zero.

**Forward pass** for a whole batch at once (X has shape `(batch, 4)`):

```python
z1 = X @ W1.T + b1          # (batch, 16)
h  = np.maximum(z1, 0)      # ReLU
z2 = h @ W2.T + b2          # (batch, 1)
p  = sigmoid(z2[:, 0])      # (batch,)
```

**Backward pass.** These are the same five steps as B1.4, with two changes. The loss is
averaged over the batch, so the error is divided by n. And the ReLU slope is 1 where
z₁ > 0 and 0 elsewhere:

```python
dz2 = (p - t)[:, None] / n  # error at the output
dW2 = dz2.T @ h             # error × input, summed over the batch
db2 = dz2.sum(0)
dh  = dz2 @ W2              # send the error back
dz1 = dh * (z1 > 0)         # ReLU slope
dW1 = dz1.T @ X
db1 = dz1.sum(0)
```

The program runs a gradient check on all 97 parameters before training. The largest
difference from the numerical estimate is 1.9 × 10⁻¹⁰.

**Mini-batches.** In each training epoch the 1,280 training EEG epochs are shuffled and
cut into batches of 32. That gives 40 weight updates per training epoch. Each batch
gives a noisy but cheap estimate of the full gradient, and the noise even helps a
little to avoid poor solutions.

**Early stopping.** After each training epoch the program computes the validation loss
and keeps a copy of the weights whenever it reaches a new minimum.

### 3. The NumPy results

| Model | Test accuracy | What it learned |
|---|---|---|
| One neuron (logistic regression) | **59.7%** | weights [0.01, −0.02, 0.46, 0.03]: it ignored x₁ completely and used only the weak theta effect |
| 16 hidden ReLU units, NumPy | **74.4%** | the |x₁| rule, plus theta |
| Ceiling (true probabilities) | 71.9% | |

Look at the one-neuron weights. The most informative feature, x₁, got a weight of
0.01. The neuron did not miss it by accident. A positive weight helps on half the speech
epochs and hurts on the other half, and they cancel out. A hidden layer is what makes
this feature usable.

The hidden-layer network scored *above* the ceiling. That cannot be a real advantage.
With 320 test epochs, any accuracy near 70% is uncertain by about **±5 percentage
points** (95% interval). The 74.4% is the true ability plus luck with these 4 test
participants. Always report this uncertainty. With 4 or 5 test participants, as in many
EEG studies, it is much larger than people expect.

### 4. The same thing in PyTorch

**Step 1: check that autograd agrees with you.** The program copies the NumPy weights
into a PyTorch model, runs one forward and backward pass, and compares the first-layer
gradients with the hand-written ones. The largest difference is **1.0 × 10⁻⁸**. The
remaining difference only comes from PyTorch using 32-bit numbers while NumPy uses 64-bit.

**Step 2: define the model.**

```python
class SpeechNet(nn.Module):
    def __init__(self, n_in=4, n_hid=16, p_drop=0.1):
        super().__init__()
        self.net = nn.Sequential(nn.Linear(n_in, n_hid), nn.ReLU(), nn.Dropout(p_drop),
                                 nn.Linear(n_hid, 1))
    def forward(self, x):
        return self.net(x).squeeze(-1)    # logits; no sigmoid here
```

Every line maps to something you wrote in NumPy:

| PyTorch | NumPy equivalent | Note |
|---|---|---|
| `nn.Linear(4, 16)` | `X @ W1.T + b1` | creates W1 (16×4) and b1, already initialised |
| `nn.ReLU()` | `np.maximum(z, 0)` | |
| `nn.Dropout(0.1)` | none | during training, randomly zeroes 10% of hidden units so the network can't rely on any one of them; switched off by `model.eval()` |
| `nn.BCEWithLogitsLoss()` | `sigmoid` + `bce` | combined into one numerically stable function, which is why the model outputs logits |
| `loss.backward()` | your whole backward pass | autograd |
| `torch.optim.AdamW` | `P[k] -= lr * g[k]` | a smarter update, see below |
| `model.state_dict()` | the dictionary P | all weights by name |

**Step 3: the training loop.** Nearly every PyTorch training loop you'll ever read,
including the ones used to fine-tune LLMs, has these four lines in the middle:

```python
for idx in torch.randperm(len(ytr)).split(32):
    opt.zero_grad()                            # 1. clear old gradients
    loss = loss_fn(model(Xtr[idx]), ytr[idx])  # 2. forward pass and loss
    loss.backward()                            # 3. backpropagation
    opt.step()                                 # 4. update the weights
```

Around it are `model.train()` before each training epoch, and `model.eval()` with
`torch.no_grad()` for validation. The first two switch dropout on and off.
`no_grad` stops PyTorch from recording a graph it won't need, which saves memory.

**The optimiser.** AdamW keeps a running average of each weight's gradient (momentum)
and of its square. It scales each step by those averages, so every weight effectively
gets its own learning rate. It also shrinks every weight slightly at each step
(weight decay, here 10⁻³), which works against overfitting. That is why it reached the
best validation loss in 9 training epochs instead of 50. AdamW is also the optimiser
used to train almost every current LLM.

**Result:** 75.0% test accuracy, with the same 97 parameters. This is the same as NumPy
within the ±5-point uncertainty, which is what you should expect: the same network on
the same data.

### 5. What PyTorch adds that NumPy doesn't

| Feature | Why it matters later in the series |
|---|---|
| Autograd | you never write a backward pass again, even for a Transformer |
| GPU (`model.to("cuda")`) | the same code runs 10–100× faster on large models |
| `nn.Module` library | ready-made layers: `nn.Embedding`, `nn.MultiheadAttention`, `nn.LayerNorm` (Lessons B2, B3) |
| Optimisers and learning-rate schedules | AdamW, warm-up and cosine decay, as used in LLM training (B4) |
| `DataLoader` | loads and shuffles data in parallel from disk |
| An ecosystem | Hugging Face Transformers, PEFT/LoRA (B6), MNE-compatible deep-learning toolboxes such as Braindecode |

## Every option in a table

| Setting | Value used | What happens if you change it |
|---|---|---|
| Hidden units | 16 | 2 is enough in principle for |x₁|; more units fit faster but overfit sooner |
| Activation | ReLU | sigmoid works too but trains more slowly (B1.4, vanishing gradients) |
| Initialisation | He | all-zero weights make every hidden unit identical forever; try it |
| Batch size | 32 | 1 is very noisy; the full set (1,280) is smooth but makes only one update per training epoch |
| Learning rate | 0.05 (GD), 0.01 (AdamW) | too high and the loss jumps around; too low and it barely moves |
| Weight decay | 10⁻³ | larger values keep weights small and the model simpler |
| Dropout | 0.1 | larger values regularise more and make training curves noisier |
| Training epochs | 200, with early stopping | without early stopping you keep the overfitted last epoch |
| Split | by participant | by EEG epoch leaks participant identity and inflates accuracy |

## Hands-on

```bash
pip install numpy matplotlib torch
python code/b1_05_numpy_then_pytorch.py figures
```

Then try these changes, one at a time, and write down the test accuracy each time:

1. Set the hidden layer to 2 units. Does it still learn the |x₁| rule?
2. Initialise all weights to zero in `init`. What happens, and why?
3. Remove the within-participant z-scoring (use `X` instead of `Xz`).
4. Change the random seed at the top and run five times. How much does the test
   accuracy move? Compare that spread with the ±5-point interval.

## Common mistakes

- **Applying a sigmoid in the model and also using `BCEWithLogitsLoss`.** The sigmoid
  gets applied twice and the model trains poorly without any error message.
- **Forgetting `opt.zero_grad()`.** Gradients add up across batches.
- **Forgetting `model.eval()`.** Dropout stays on during validation, so the scores are
  noisy and too low.
- **Choosing settings on the test set.** Each time you look at test accuracy and change
  something, the test set turns into a validation set. Use the validation participants
  for all choices.
- **Normalising with statistics from the whole dataset, including test participants.**
  Normalise per participant, or with training statistics only.
- **Reporting one accuracy number without its uncertainty**, especially with few test
  participants.

## Exercises

1. Write |x₁| using exactly two ReLU units and one output weight per unit. What are the
   weights and biases?
2. The one-neuron model gave x₁ a weight of 0.01. Explain in two sentences why
   gradient descent did not increase it.
3. Replace AdamW with `torch.optim.SGD(model.parameters(), lr=0.05)`. How many training
   epochs does it now need to reach its best validation loss?
4. Compute the 95% interval for an accuracy of 0.75 with 80 test epochs from a single
   participant. Could you claim the model is above chance (50%) for that participant?
5. Change the split to random EEG epochs instead of participants and remove the
   within-participant z-scoring. Does test accuracy go up? Is that improvement real?

## Read more

1. Paszke, A. et al. (2019). PyTorch: an imperative style, high-performance deep learning
   library. [arXiv:1912.01703](https://arxiv.org/abs/1912.01703).
2. He, K., Zhang, X., Ren, S. and Sun, J. (2015). Delving deep into rectifiers (He
   initialisation). [arXiv:1502.01852](https://arxiv.org/abs/1502.01852).
3. Srivastava, N. et al. (2014). Dropout: a simple way to prevent neural networks from
   overfitting. *Journal of Machine Learning Research*, 15, 1929–1958.
4. Loshchilov, I. and Hutter, F. (2017). Decoupled weight decay regularization (AdamW).
   [arXiv:1711.05101](https://arxiv.org/abs/1711.05101).
5. Schirrmeister, R. T. et al. (2017). Deep learning with convolutional neural networks
   for EEG decoding and visualization. *Human Brain Mapping*, 38, 5391–5420. This is the
   paper behind the Braindecode toolbox.
6. The official PyTorch tutorial "Learn the Basics":
   [pytorch.org/tutorials](https://pytorch.org/tutorials/beginner/basics/intro.html).

Next: [B1 test](../test.md), then Course B2 · Text as numbers: tokens and embeddings.
