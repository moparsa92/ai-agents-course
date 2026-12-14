# Lesson B1.3 · Learning: loss functions and gradient descent

*Code for this lesson: [`code/b1_03_gradient_descent.py`](../code/b1_03_gradient_descent.py).
It needs only Python and NumPy.*

## In plain words

In the last two lessons we chose the weights by hand. Real networks have millions or
billions of weights, so nobody can choose them. They have to be **learned from data**.
Learning needs two things:

1. **A loss function:** one number that says how wrong the network is on the data. Small
   is good.
2. **A way to make the loss smaller:** find out, for every weight, which direction
   lowers the loss, and move each weight a little in that direction. Repeat. This is
   **gradient descent**.

Logistic regression and GPT are both trained this way. GPT-scale training
uses the same loop with a bigger network, more data, and a smarter step rule. In this
lesson you train one neuron by hand and watch it learn.

## The diagrams

![Gradient descent and the learning rate](../figures/learning-rate.png)

Picture the loss as a valley and the weight as your position. The **slope** (the
gradient) tells you which way is uphill. You step the other way. The **learning rate**
sets how big the steps are. Too small (left) and you need forever. Good (middle) and you
reach the bottom in a few steps. Too large (right) and you jump over the bottom, land
higher on the other side, and it gets worse every step.

![The real training run](../figures/training-run.png)

The run from this lesson's code. Left: the loss falls from 0.693 (pure guessing) to
0.304 in about 50 steps, then stays flat. Right: what the neuron learned. Each dot is one
simulated EEG epoch, and the purple line is the border the neuron found.

## How it works inside

### 1. The data

We simulate 200 EEG epochs with two features, both z-scored:

- `x₁`: how strongly the EEG follows the speech envelope (higher during speech);
- `x₂`: alpha power (lower during speech).

Each epoch has a label, `y = 1` for speech and `y = 0` for silence. We train on 150 epochs
and keep 50 aside, never shown during training, to test the result honestly.

### 2. The loss: binary cross-entropy

The neuron outputs `p = sigmoid(w·x + b)`, a number between 0 and 1 that we want to read
as "probability of speech". For one epoch, the loss is

```
loss = −[ y·log(p) + (1 − y)·log(1 − p) ]
```

It looks complicated, but it is simple. If the true label is 1, only the first part
counts and the loss is `−log(p)`. If the true label is 0, it is `−log(1 − p)`. In words:
**the loss is how surprised the model is by the true answer.** The program prints it for
a speech epoch:

| The model says p = | Loss | In words |
|---|---|---|
| 0.99 | 0.010 | confident and right: almost no loss |
| 0.9 | 0.105 | |
| 0.6 | 0.511 | |
| 0.5 | 0.693 | a coin flip |
| 0.1 | 2.303 | |
| 0.01 | 4.605 | confident and wrong: punished hard |

The average over all epochs is the number training tries to make small. Remember
**0.693 = log 2**: a model that always says 0.5 gets exactly this. Any useful model must
beat it.

**This is the same loss that trains every LLM.** For a language model the "label" is the
real next token, and the loss is `−log(p of the real next token)`, averaged over trillions
of tokens. It is called **cross-entropy**, and `exp(loss)` is the **perplexity** you will
see in papers (Lesson B4).

### 3. The gradient: which way is downhill?

The **gradient** is a list with one number per parameter: how much the loss changes if
that parameter goes up by a tiny amount. A positive number means "increasing this weight
makes things worse", so we decrease it, and the other way round.

For a sigmoid neuron with cross-entropy loss the gradient has a beautiful form (the
derivation is in Lesson B1.4, using the chain rule):

```
error   = p − y                 (for each epoch: predicted minus true)
∂L/∂w   = average of (error · x)
∂L/∂b   = average of error
```

Look at what this means. An epoch only pushes the weights if the prediction was wrong
(`p − y` far from 0). And it pushes the weight of each feature in proportion to how large
that feature was. In NumPy, for all 150 epochs at once:

```python
err    = p - y_train                    # shape (150,)
grad_w = X_train.T @ err / len(y_train) # shape (2,)
grad_b = err.mean()
```

### 4. The update step

```python
w = w - lr * grad_w
b = b - lr * grad_b
```

That's gradient descent. `lr` is the **learning rate**. Run it 300 times:

```
step   0: loss = 0.6931   w = [0. 0.]          b = +0.000
step   1: loss = 0.5510   w = [ 0.265 -0.113]  b = +0.013
step  10: loss = 0.3401   w = [ 1.122 -0.468]  b = +0.095
step 100: loss = 0.3044   w = [ 1.895 -0.828]  b = +0.231
step 300: loss = 0.3043   w = [ 1.925 -0.848]  b = +0.236
```

Look at the weights the neuron found by itself: a **positive** weight for envelope
tracking and a **negative** weight for alpha. That is exactly how we built the data.
Nobody told it.

### 5. Did it work? Train and test

```
accuracy on training epochs: 83.33%
accuracy on held-out epochs: 88.00%
```

The test accuracy is the number to report, because the model never saw those epochs. (It is
slightly higher than the training accuracy here only by chance; 50 test epochs is a
small sample.) The two classes overlap in the scatter plot, so no straight line can get
100%. To do better you would need better features or a network with hidden layers.

### 6. Is the gradient formula right? Check it numerically

You can always check a gradient without any calculus. Nudge one weight up by a tiny
`h`, nudge it down by `h`, and compare the losses:

```
∂L/∂w₁ ≈ [ L(w₁ + h) − L(w₁ − h) ] / 2h
```

The program does this and gets the same numbers as the formula, to six decimals:

```
formula : [-0.354435  0.132087]
numeric : [-0.354435  0.132087]
```

This "gradient check" is how people test new layers. It is far too slow to train with
(one pair of forward passes per parameter), which is why we need backpropagation
(Lesson B1.4).

## Every choice, in one table

### Loss functions

| Loss | Formula (one example) | Use it for |
|---|---|---|
| Mean squared error (MSE) | (prediction − y)² | predicting a number, e.g. reaction time |
| Binary cross-entropy | −[y log p + (1−y) log(1−p)] | yes/no; output layer is one sigmoid |
| Cross-entropy | −log(p of the true class) | one of K classes; output is softmax. **LLMs use this on the next token.** |

In PyTorch: `nn.MSELoss`, `nn.BCEWithLogitsLoss`, `nn.CrossEntropyLoss`. The last two
take the raw scores (logits), not probabilities, and apply the sigmoid or softmax
inside, because it is more accurate numerically.

### How much data per step

| Name | Each step uses | Notes |
|---|---|---|
| (Full-)batch gradient descent | all training examples | what this lesson does; fine for 150 epochs, impossible for a billion |
| Stochastic gradient descent (SGD) | one example | very noisy steps |
| Mini-batch SGD | a small random batch, e.g. 32 to a few thousand | what everyone uses; the noise even helps a little |

Words you will meet: a **step** (or iteration) is one update. An **epoch** (in the
machine-learning sense, not the EEG sense) is one pass through the whole training set.
The **batch size** is the number of examples per step.

### Optimizers: smarter step rules

| Optimizer | Idea | Where it is used |
|---|---|---|
| SGD | w ← w − lr · gradient | the basic rule from this lesson |
| SGD with momentum | keep a running average of past gradients, like a ball rolling downhill | many image models |
| Adam (Kingma and Ba, 2014) | momentum, plus a separate step size for every parameter based on how large its gradients usually are | the default for most deep learning |
| AdamW (Loshchilov and Hutter, 2017) | Adam with weight decay done correctly | the standard for training Transformers and LLMs |

### Learning rate

| Setting | Effect |
|---|---|
| too small | slow; may stop before it gets anywhere useful (`lr = 0.001` ends at loss 0.609) |
| about right | fast and stable (`lr = 0.5` reaches 0.304) |
| too large | the loss jumps up and down or explodes (`lr = 50` goes up at some steps and ends at 0.331) |
| warm-up then decay | start small, rise, then fall slowly (often a cosine curve). Standard for LLMs. |

Of all the settings, the learning rate usually matters most. If training goes
wrong, try a learning rate ten times smaller first.

## Hands-on

```bash
python b1_03_gradient_descent.py
```

Then change things and watch what happens:

1. In `train`, set `steps=10` and run. How far did it get?
2. Make the classes overlap more: change `loc=np.where(y == 1, 1.0, -1.0)` to
   `np.where(y == 1, 0.3, -0.3)`. What happens to the final loss and accuracy?
3. Start from `w = np.array([5.0, 5.0])` instead of zeros. Does it still find a good
   answer? (For this one-neuron problem the loss is a single smooth bowl, so yes. For
   deep networks the landscape is far more complicated, and the starting values matter.)

## Common mistakes

- **Reporting training accuracy as the result.** Always hold out data the model never
  sees. With EEG, hold out whole **participants**, not just epochs: epochs from the same
  person are very similar, so a random epoch split leaks information and inflates the
  score. This is one of the most common errors in EEG machine-learning papers.
- **Forgetting to scale the features.** With one feature in thousands and one near 1,
  the bowl becomes a long narrow valley and gradient descent zig-zags.
- **Applying softmax or sigmoid twice** (once in the model and once inside
  `CrossEntropyLoss` or `BCEWithLogitsLoss`).
- **Changing several settings at once** and not knowing which one helped.
- **Not plotting the loss curve.** It is the first thing to look at when training
  misbehaves.

## Exercises

1. By hand: a speech epoch (y = 1) gets p = 0.7. What is its loss? What is the gradient
   `∂L/∂b` for this one epoch? Which way will b move?
2. Run the program with `lr = 5.0`. The final loss is the same as with 0.5. Look at the
   loss after 2 steps for both. Which was faster?
3. Replace full-batch gradient descent with mini-batches of 16 randomly chosen epochs
   per step. Plot the loss. Why is the curve noisier?
4. Add a third feature that is pure noise (`rng.normal(size=n)`). After training, what
   weight does the neuron give it? Why?
5. An LLM reports a cross-entropy of 2.0 on test text. What is its perplexity? In words,
   it is as unsure as choosing between how many equally likely tokens?

## Read more

1. Goodfellow, I., Bengio, Y. and Courville, A. (2016). *Deep Learning*, chapters 4.3,
   5 and 8. MIT Press. Free at [deeplearningbook.org](https://www.deeplearningbook.org/).
2. Kingma, D. P. and Ba, J. (2014). Adam: a method for stochastic optimization.
   [arXiv:1412.6980](https://arxiv.org/abs/1412.6980).
3. Loshchilov, I. and Hutter, F. (2017). Decoupled weight decay regularization (AdamW).
   [arXiv:1711.05101](https://arxiv.org/abs/1711.05101).
4. Ruder, S. (2016). An overview of gradient descent optimization algorithms.
   [arXiv:1609.04747](https://arxiv.org/abs/1609.04747).
5. Roy, Y. et al. (2019). Deep learning-based electroencephalography analysis: a
   systematic review. *Journal of Neural Engineering*, 16(5), 051001. It reviews how
   EEG deep-learning studies are evaluated and reported, including within- versus
   across-subject testing.
