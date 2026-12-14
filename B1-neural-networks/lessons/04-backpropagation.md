# Lesson B1.4 · Backpropagation, step by step with numbers

*Code for this lesson: [`code/b1_04_backprop.py`](../code/b1_04_backprop.py). It needs
only NumPy.*

## In plain words

In Lesson B1.3 a single neuron learned by gradient descent. Each weight moved a little
in the direction that lowers the loss. For one neuron the gradient was easy to write
down. A network with hidden layers is harder, because a hidden weight affects the loss
only *through* the neurons after it. So how much should a weight deep inside the
network change?

**Backpropagation** answers that. First you run the network forward and keep every
intermediate value. Then you go backwards from the loss. At each step you multiply by
the local slope of that step. This is the **chain rule** from calculus, applied in a
careful order. Every weight gets its gradient, and the whole backward pass costs about
twice as much as one forward pass, however many weights there are.

Every neural network you will meet in this series trains this way, including the
Transformer inside an LLM (Lessons B3 and B4). When PyTorch calls `loss.backward()`, it
runs exactly the steps below, just for billions of numbers.

## The diagram

![Backpropagation on one EEG epoch](../figures/backprop.png)

The smallest network that still has a hidden layer: 2 inputs, 2 hidden sigmoid neurons,
1 sigmoid output. The input is one EEG epoch with two features (relative alpha power
and how well the EEG follows the speech envelope). The label is y = 1, "listening to
speech". Blue numbers are the forward pass. Red numbers are the gradients that come
back.

## How it works inside

### 1. The forward pass, and why we keep everything

The parameters are:

| Parameter | Value | Meaning |
|---|---|---|
| W₁ row 1 | [0.5, −0.4] | weights into hidden neuron 1 |
| W₁ row 2 | [0.3, 0.9] | weights into hidden neuron 2 |
| b₁ | [0.1, −0.2] | hidden biases |
| W₂ | [1.2, −0.7] | weights from the hidden neurons to the output |
| b₂ | 0.05 | output bias |

With x = [0.8, 0.2]:

1. z₁ = 0.5·0.8 − 0.4·0.2 + 0.1 = **0.42** and z₂ = 0.3·0.8 + 0.9·0.2 − 0.2 = **0.22**
2. h₁ = σ(0.42) = **0.6035** and h₂ = σ(0.22) = **0.5548**
3. z = 1.2·0.6035 − 0.7·0.5548 + 0.05 = **0.3858**
4. p = σ(0.3858) = **0.5953**. The network says "speech" with probability 0.60.
5. L = −log(0.5953) = **0.5187** (binary cross-entropy for y = 1, Lesson B1.3)

We store z₁, z₂, h₁, h₂, z and p, because the backward pass needs them. This is why
training a large model takes much more GPU memory than running it. During training
every layer's activations have to wait in memory until the backward pass has used them.

### 2. The chain rule in one sentence

If L depends on p, p on z, and z on w, then

∂L/∂w = ∂L/∂p · ∂p/∂z · ∂z/∂w

Each factor is a *local* slope. It only needs to know about one small step of the
computation. Backpropagation computes these factors from the end towards the start, and
reuses each partial product instead of recomputing it for every weight. That reuse
is what makes it fast.

### 3. The backward pass, one step at a time

**Step 1: the output.** For a sigmoid output with binary cross-entropy, two slopes
combine into something very simple:

- ∂L/∂p = −1/p = −1/0.5953 = −1.680
- ∂p/∂z = p(1 − p) = 0.5953 · 0.4047 = 0.2409
- ∂L/∂z = −1.680 · 0.2409 = **−0.4047**, which is exactly **p − y** = 0.5953 − 1

The error at the output is "prediction minus truth". It is negative here, so the
network should push z up.

**Step 2: the output weights.** z = W₂·h + b₂, so ∂z/∂W₂ = h and ∂z/∂b₂ = 1.

- ∂L/∂W₂[1] = −0.4047 · 0.6035 = **−0.2442**
- ∂L/∂W₂[2] = −0.4047 · 0.5548 = **−0.2245**
- ∂L/∂b₂ = **−0.4047**

The rule you will see again and again: **the gradient of a weight is the error at the
neuron it feeds into, times the value that flowed in through that weight.**

**Step 3: send the error back to the hidden neurons.** ∂z/∂h₁ = W₂[1] = 1.2 and
∂z/∂h₂ = W₂[2] = −0.7.

- ∂L/∂h₁ = −0.4047 · 1.2 = **−0.4857**: hidden neuron 1 should be more active
- ∂L/∂h₂ = −0.4047 · (−0.7) = **+0.2833**: hidden neuron 2 should be *less* active,
  because it feeds the output through a negative weight

This is the step the method is named after. The output error travels back along the
same weights it came forward on.

**Step 4: through the hidden sigmoids.** σ′(z) = h(1 − h).

| Hidden neuron | h | h(1 − h) | ∂L/∂h | ∂L/∂z = ∂L/∂h · h(1−h) |
|---|---|---|---|---|
| 1 | 0.6035 | 0.2393 | −0.4857 | **−0.1162** |
| 2 | 0.5548 | 0.2470 | +0.2833 | **+0.0700** |

**Step 5: the hidden weights.** The same rule as step 2: error at the neuron times its
input.

| Weight | Error at neuron | Input | Gradient |
|---|---|---|---|
| x₁ → h₁ | −0.1162 | 0.8 | **−0.0930** |
| x₂ → h₁ | −0.1162 | 0.2 | **−0.0232** |
| x₁ → h₂ | +0.0700 | 0.8 | **+0.0560** |
| x₂ → h₂ | +0.0700 | 0.2 | **+0.0140** |
| b₁ (h₁) | −0.1162 | 1 | **−0.1162** |
| b₁ (h₂) | +0.0700 | 1 | **+0.0700** |

That is all nine gradients. Notice that the weights from x₂ get gradients four times
smaller than those from x₁, because x₂ is four times smaller. This is one more reason to
scale your features (Lesson B1.3).

### 4. Check it: the gradient check

Never trust a hand-derived gradient until you've checked it. Nudge one weight up by a
tiny ε, then down by ε, and see how the loss changes:

∂L/∂w ≈ (L(w + ε) − L(w − ε)) / 2ε

The program does this for all nine parameters with ε = 10⁻⁶. The largest difference
between backpropagation and the numerical estimate is **8.5 × 10⁻¹¹**. If you write a
custom layer in PyTorch, `torch.autograd.gradcheck` runs the same test for you.

### 5. One learning step

With learning rate 0.5, each parameter moves by −0.5 × its gradient. After this single
step the same epoch gives **p = 0.6821** (was 0.5953) and **L = 0.3826** (was 0.5187).
Training is just this, repeated over many examples and many passes through the data.

### 6. The same thing in matrix form

For a whole layer, the five steps become four lines. With a batch, x and every δ gain a
batch dimension, but the formulas stay the same:

```python
dz2 = p - y                    # error at the output
dW2 = dz2 * h                  # error × input
dh  = dz2 * W2                 # send the error back along the weights
dz1 = dh * h * (1 - h)         # through the activation
dW1 = np.outer(dz1, x)         # error × input, for every weight at once
```

In a deep network you repeat the last three lines once per layer, from the top down.

### 7. Vanishing and exploding gradients

Look at step 4 again. Each sigmoid layer multiplies the error by h(1 − h), which is
never more than **0.25**. Stack many sigmoid layers and the factors multiply. Unless
the weights are large enough to make up for it, the error reaching the first layer
shrinks fast:

| Sigmoid layers | Largest possible activation factor (0.25ⁿ) |
|---|---|
| 1 | 0.25 |
| 5 | 0.00098 |
| 10 | 0.00000095 |
| 20 | 0.0000000000009 |

The early layers then barely learn. This is the **vanishing gradient** problem.
Hochreiter described it in 1991, and it held deep learning back for years. If the
factors are larger than 1, gradients **explode** instead, and the loss jumps to
infinity.

The fixes are now standard parts of every LLM, and you'll meet each one again in
Lesson B3:

| Fix | What it does | Where you meet it |
|---|---|---|
| ReLU-family activations (ReLU, GELU, SwiGLU) | slope of 1 for positive inputs, so the error is not shrunk | every Transformer MLP |
| Residual connections, `x + f(x)` | the error has a direct path back that skips the layer, so it reaches early layers intact | every Transformer block |
| Normalisation (LayerNorm, RMSNorm) | keeps activations in a stable range | every Transformer block |
| Careful initialisation (Xavier, He) | starts the weights at a scale where factors are near 1 | `torch.nn` defaults |
| Gradient clipping | caps the size of the gradient vector | almost every LLM training run |

### 8. Does the brain do backpropagation?

For a neuroscientist this is the obvious next question. The short answer is probably
not in this exact form. Backpropagation needs the backward pass to use the *same*
weights as the forward pass (step 3). This is the "weight transport problem": a real
synapse does not send precise information backwards. Backpropagation also needs
separate forward and backward phases, and exact derivatives.

Researchers have proposed many brain-friendly approximations. *Feedback alignment* uses
random backward weights and still learns. Predictive coding networks, and learning
rules that use dendritic compartments, are other examples. Lillicrap and colleagues
(2020) review the field. Treat backpropagation as an engineering tool, not a model of
cortex, even though networks trained with it often predict brain responses well
(Specialisation S, Lesson S4).

### 9. A little history

| Year | Who | What |
|---|---|---|
| 1970 | Seppo Linnainmaa | reverse-mode automatic differentiation, the general algorithm behind backprop |
| 1974 | Paul Werbos | proposed using it to train neural networks |
| 1986 | Rumelhart, Hinton and Williams | showed in *Nature* that it learns useful hidden representations; this is the paper that made it popular |
| 1991 | Sepp Hochreiter | analysed vanishing gradients, which later led to the LSTM (1997) |
| 2015 | He et al. | residual networks trained with more than 100 layers |

Today nobody writes the backward pass by hand. PyTorch, JAX and TensorFlow record the
forward pass as a graph and run reverse-mode differentiation on it automatically.
That is **autograd**, and Lesson B1.5 uses it.

## Every term in one table

| Term | Meaning |
|---|---|
| Forward pass | computing the output and loss from the input, storing intermediate values |
| Backward pass | computing every gradient from the loss back to the input |
| Chain rule | the slope of a chain of functions is the product of their local slopes |
| Local gradient | slope of one small operation, such as σ′(z) = σ(z)(1−σ(z)) |
| Error signal, δ | ∂L/∂z at a neuron; how much the loss changes if that neuron's input sum changes |
| Gradient check | comparing backprop gradients with a finite-difference estimate |
| Autograd | software that builds the computation graph and runs backprop automatically |
| Vanishing / exploding gradient | gradients that shrink to zero or grow without bound through many layers |
| Gradient clipping | rescaling the gradient when its norm is too large |
| Activation memory | stored forward values; the main reason training needs more memory than inference |

## Hands-on

Run the program:

```bash
python code/b1_04_backprop.py
```

You will see the forward values, every gradient, the gradient check, the effect of one
learning step and the vanishing-gradient table. All the numbers in this lesson come from
this output.

## Common mistakes

- **Forgetting the activation's slope.** Passing ∂L/∂h straight back as ∂L/∂z skips
  step 4. The gradient check catches this at once.
- **Using the updated weights in the backward pass.** Compute all gradients first, then
  update all weights.
- **Mixing up shapes.** ∂L/∂W always has the same shape as W. If it doesn't, an outer
  product is the wrong way round.
- **Calling `loss.backward()` in PyTorch without `optimizer.zero_grad()`.** PyTorch adds
  new gradients to old ones, so they pile up from batch to batch.
- **Reading a vanishing loss curve as "converged".** If the loss stops falling early in a
  deep network, print the gradient norm per layer before you change anything else.

## Exercises

1. Change the label to y = 0 and redo steps 1 and 3 by hand. Which way does each hidden
   neuron now want to move?
2. Replace both hidden sigmoids with ReLU. What are ∂L/∂z₁ and ∂L/∂z₂ now? Check your
   answer by editing the program.
3. Why is ∂L/∂h₂ positive even though the network should output a higher p?
4. Set ε = 10⁻¹² in the gradient check. Why does the check get *worse*?
5. A Transformer layer computes `x + f(x)`. Show with the chain rule that the gradient
   flowing to x is the incoming gradient plus something. Why does that stop it from
   vanishing?

## Read more

1. Rumelhart, D. E., Hinton, G. E. and Williams, R. J. (1986). Learning representations
   by back-propagating errors. *Nature*, 323, 533–536.
2. Goodfellow, I., Bengio, Y. and Courville, A. (2016). *Deep Learning*, chapter 6.5.
   [deeplearningbook.org](https://www.deeplearningbook.org/).
3. Lillicrap, T. P., Santoro, A., Marris, L., Akerman, C. J. and Hinton, G. (2020).
   Backpropagation and the brain. *Nature Reviews Neuroscience*, 21, 335–346.
4. He, K., Zhang, X., Ren, S. and Sun, J. (2015). Deep residual learning for image
   recognition. [arXiv:1512.03385](https://arxiv.org/abs/1512.03385).
5. Karpathy, A. *micrograd*, a tiny autograd engine in about 100 lines:
   [github.com/karpathy/micrograd](https://github.com/karpathy/micrograd).

Next: [B1.5 · Build and train a network: NumPy first, then PyTorch](05-numpy-then-pytorch.md)
