# Lesson B1.2 · Layers and hidden layers

*Code for this lesson: [`code/b1_02_layers.py`](../code/b1_02_layers.py). It needs only
Python and NumPy.*

## In plain words

One neuron can only make one flat cut through the data (Lesson B1.1). To do more, we put
many neurons side by side, which makes a **layer**, and then stack layers one after
another. The layers between the input and the output are called **hidden layers**.
Nobody tells a hidden layer what to compute. During training it finds its own useful
features, and each layer re-describes the data so that the next layer's job is easier.

This lesson shows why that works, how a layer is just one matrix multiplication, how to
read the shapes, and how to count parameters. At the end you will see that the "MLP"
inside GPT is exactly the kind of network you draw here.

## The diagrams

![A 3-4-4-2 network](../figures/layers.png)

A network with 3 inputs, two hidden layers of 4 neurons, and 2 outputs. Every line is one
weight. Every neuron after the input layer also has one bias. The input layer has no
weights of its own: it just holds the data.

![XOR needs a hidden layer](../figures/xor.png)

The reason hidden layers exist, in one picture. Left: XOR, where the output is 1 when
exactly one input is 1. No single straight line puts both green points on one side and
both red points on the other. Middle and right: two hidden neurons each draw one line,
and the output neuron combines them.

## How it works inside

### 1. XOR, solved by hand

Two hidden neurons, both with weights `[1, 1]` and a step activation:

- `h₁` has bias −0.5, so it fires when `x₁ + x₂ > 0.5`: this is **OR**.
- `h₂` has bias −1.5, so it fires when `x₁ + x₂ > 1.5`: this is **AND**.

The output neuron has weights `[+1, −1]` and bias −0.5, so it fires when `h₁ − h₂ > 0.5`:
"OR is on, and AND is off". That is XOR.

| x₁ | x₂ | h₁ (OR) | h₂ (AND) | y = h₁ AND NOT h₂ |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 1 | 1 | 0 | 1 |
| 1 | 0 | 1 | 0 | 1 |
| 1 | 1 | 1 | 1 | 0 |

Look at what happened. In the original inputs `(x₁, x₂)` the problem was impossible for
one neuron. In the hidden features `(h₁, h₂)` it is easy. **A hidden layer
transforms the data into a space where the next step is simple.** In
real networks the hidden features are learned, not designed, and they are rarely as
clean as OR and AND. But the principle is the same, from this toy all the way to an LLM.

### 2. A layer is one matrix multiplication

A layer with 4 neurons and 3 inputs has 4 weight vectors of length 3. Stack them as rows
and you get a weight matrix `W` of shape **(4, 3)**: (neurons out, inputs in). The four
biases make a vector `b` of shape (4,). Then the whole layer is one line:

```
h = f(W · x + b)
```

- `W · x` does four dot products at once, one per neuron. The result has shape (4,).
- `+ b` adds each neuron's bias.
- `f` is applied to each of the four numbers separately.

For a batch of many examples, `X` has shape (batch, 3) and the layer becomes
`H = f(X · Wᵀ + b)`, with output shape (batch, 4). PyTorch stores the matrix the same way,
(out, in), in `nn.Linear`.

### 3. Reading shapes through a network

For the 3–4–4–2 network:

| Step | Operation | Shape in | Weight shape | Shape out |
|---|---|---|---|---|
| Input | one EEG epoch, 3 features | | | (3,) |
| Hidden layer 1 | ReLU(W₁x + b₁) | (3,) | W₁ (4, 3), b₁ (4,) | (4,) |
| Hidden layer 2 | ReLU(W₂h + b₂) | (4,) | W₂ (4, 4), b₂ (4,) | (4,) |
| Output layer | W₃h + b₃ | (4,) | W₃ (2, 4), b₃ (2,) | (2,) |
| Probabilities | softmax | (2,) | | (2,) |

In short: **the second number of each weight shape must equal the
size of what comes in, and the first number is the size of what goes out.** Most
"shape mismatch" errors you will ever see in PyTorch break this rule.

### 4. Counting parameters

A layer with `n_in` inputs and `n_out` neurons has `n_out × n_in` weights and `n_out`
biases:

```
layer 1: 4×3 + 4 = 16
layer 2: 4×4 + 4 = 20
layer 3: 2×4 + 2 = 10
total             = 46 parameters
```

When you read "Llama 3 8B" or "a 70-billion-parameter model", it is this same count,
added up over every layer. Lesson 0.4 showed how the count sets the memory you need.

### 5. Why the activation function is essential

Remove the activation and stack two layers: `B(Ax) = (BA)x`. The product `BA` is just
one matrix. So **two linear layers are exactly as powerful as one**, and a hundred linear
layers are still one linear layer. The program prints this:

```
B @ (A @ v) = [-3.589008 -1.569667]
(B @ A) @ v = [-3.589008 -1.569667]  <- one 2x3 matrix does the same job
```

The non-linearity (ReLU, GELU …) between the layers is what lets depth add power.

### 6. How powerful is a network with hidden layers?

The **universal approximation theorem** (Cybenko 1989; Hornik, Stinchcombe and White
1989) says that a network with one hidden layer and enough neurons can approximate any
continuous function on a bounded region as closely as you like. Two caveats:

- "Enough neurons" can mean a huge number.
- The theorem says the right weights exist. It says nothing about whether training will
  find them, or whether the network will work on new data.

In practice, **deeper** networks (more layers) usually need far fewer neurons than one
very wide layer for the same job, because each layer can build on the features of the
one before. That is the "deep" in deep learning.

### 7. The output layer depends on the question

| Task | Output layer | Example |
|---|---|---|
| Yes / no | 1 neuron + sigmoid | speech or silence |
| One of K classes | K neurons + softmax | which of 4 sentences was heard |
| A number | 1 neuron, no activation | predicted reaction time |
| Next token of a language model | one neuron per vocabulary item (about 50,000 to 200,000) + softmax | the next word piece |

**Softmax** turns a list of scores (called **logits**) into probabilities that add up
to 1: `softmax(sᵢ) = e^(sᵢ) / Σⱼ e^(sⱼ)`. For scores `[2.0, 1.0, 0.1]` it gives
`[0.659, 0.242, 0.099]`. The last row of the table is important: **an LLM's final layer
is exactly this**, a softmax over every token in its vocabulary. Lesson B3 opens it up.

### 8. The same idea inside GPT

Each block of a Transformer contains a small network called the **MLP** or
**feed-forward** layer. In GPT-2 small it takes a vector of 768 numbers, expands it to
3,072 hidden neurons with GELU, and brings it back to 768:

```
768 × 3072 + 3072 + 3072 × 768 + 768 = 4,722,432 parameters
```

GPT-2 small has 12 of these blocks, so about 57 million parameters sit in MLPs. That is
about two thirds of all the parameters inside its Transformer blocks. (Most of the rest of
its 124 million are in the token embeddings, Lesson B2.) So the network you drew in this
lesson, with bigger numbers, is most of GPT.

## Hands-on

```bash
python b1_02_layers.py
```

The program runs four parts:

1. **XOR** with the hand-picked weights above. Check that the output column is
   0, 1, 1, 0.
2. **A forward pass** through a 3–4–4–2 network with random weights. It prints every
   shape and the parameter count (46). The final softmax prints `[0.5 0.5]`. That is not
   a bug: an untrained network knows nothing, so it splits its bet evenly. Training
   (Lessons B1.3 and B1.4) is what moves these numbers.
3. **The linear collapse,** showing `B(Av) = (BA)v`.
4. **The GPT-2 MLP count:** 4,722,432.

Notice one detail in the code: the weights start as small random numbers, scaled by
`1/√n_in`. If every weight started at the same value, every neuron in a layer would
compute the same thing and learn the same thing forever. Random starting values break
that symmetry. The scaling keeps the signals from growing or shrinking as they pass
through the layers.

## Every term, in one table

| Term | Meaning |
|---|---|
| Layer | a group of neurons that read the same input; one matrix multiply plus a bias plus an activation |
| Input layer | the data itself; no parameters |
| Hidden layer | any layer between input and output; its values are learned features |
| Output layer | the last layer; its shape and activation depend on the task |
| Width | the number of neurons in a layer |
| Depth | the number of layers with parameters |
| Fully connected (dense, linear) layer | every input connects to every neuron; `nn.Linear` in PyTorch |
| MLP (multi-layer perceptron) | a stack of fully connected layers with activations |
| Logits | the raw output scores before softmax |
| Forward pass | running the input through all layers to get the output |
| Initialization | the random starting values of the weights |

## Common mistakes

- **Weight shapes the wrong way round.** In NumPy and PyTorch the matrix is (out, in).
- **No activation between layers.** The network silently becomes one linear model.
- **Softmax on the output and then a loss that applies softmax again.** PyTorch's
  `CrossEntropyLoss` expects logits, not probabilities (Lesson B1.3).
- **Thinking more layers is always better.** Without enough data, a big network learns
  the training set by heart and fails on new data (overfitting, Lesson B1.5).
- **Calling hidden units "concepts".** Sometimes one unit matches something we can name,
  but usually a feature is spread across many units. Interpreting hidden layers is a
  research field of its own (mechanistic interpretability).

## Exercises

1. Count the parameters of a 64–128–128–4 network by hand. Then change `sizes` in the
   code and check.
2. Find other weights and biases that also solve XOR. (Hint: try an output neuron that
   fires when `h₁ − 2·h₂ > 0.5`.)
3. Replace `step` with `relu` in the XOR part. Does it still work with the same weights?
   Why or why not?
4. Compute `softmax([2.0, 1.0, 0.1])` by hand. Then compute `softmax([20, 10, 1])`. What
   happens to the probabilities when the logits get larger? (This is the idea behind
   "temperature" in LLMs, Lesson B3.)
5. GPT-2 small has a vocabulary of 50,257 tokens and vectors of size 768. How many
   parameters does its final output layer have, if it has no bias? (In GPT-2 this matrix
   is shared with the input embedding; Lesson B2 explains why.)

## Read more

1. Minsky, M. and Papert, S. (1969). *Perceptrons*. MIT Press.
2. Cybenko, G. (1989). Approximation by superpositions of a sigmoidal function.
   *Mathematics of Control, Signals and Systems*, 2, 303–314.
3. Hornik, K., Stinchcombe, M. and White, H. (1989). Multilayer feedforward networks
   are universal approximators. *Neural Networks*, 2(5), 359–366.
4. Radford, A. et al. (2019). Language models are unsupervised multitask learners
   (the GPT-2 paper). OpenAI.
5. Goodfellow, I., Bengio, Y. and Courville, A. (2016). *Deep Learning*, chapter 6.
   MIT Press. Free at [deeplearningbook.org](https://www.deeplearningbook.org/).
6. 3Blue1Brown, *Neural networks* video series. A very clear visual introduction.
