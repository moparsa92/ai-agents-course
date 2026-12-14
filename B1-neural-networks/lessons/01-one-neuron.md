# Lesson B1.1 · One artificial neuron

*Code for this lesson: [`code/b1_01_neuron.py`](../code/b1_01_neuron.py). It needs only
Python and NumPy (`pip install numpy`).*

## In plain words

Every model behind every agent in this course, from a small classifier to GPT and
Claude, is built from one simple part used billions of times: the artificial neuron.
A neuron takes some numbers in, multiplies each one by a weight, adds them up, adds one
more number (the bias), and passes the result through a function that decides how
strongly to respond. Nothing more.

If you work in neuroscience, you already know the idea it came from. A real neuron adds
up excitatory and inhibitory input on its dendrites and fires if the sum crosses a
threshold. The artificial neuron keeps only that one idea and drops everything else
(spikes, timing, ion channels). Understanding this one part well makes everything in
Track B easier, because a Transformer layer (Lesson B3) is just many of these arranged
in a clever way.

## The diagram

![One neuron, biological and artificial](../figures/neuron.png)

Left: the biological picture you know. Right: the artificial neuron. Bottom: how the
parts match. Keep this picture in mind: inputs come in from the left, each one passes
through its own weight, everything is added in the yellow circle, and the activation
function `f` decides the output.

## How it works inside

### Step 1: the weighted sum

Say the neuron has three inputs, `x₁, x₂, x₃`. It has one weight for each input, `w₁, w₂,
w₃`, and one bias `b`. It first computes

```
z = w₁·x₁ + w₂·x₂ + w₃·x₃ + b
```

`z` is called the **pre-activation** or the **weighted sum**.

- A **large positive weight** means "this input pushes me to respond". It works like a
  strong excitatory synapse.
- A **negative weight** means "this input holds me back". It works like an inhibitory
  synapse.
- A **weight near zero** means "I ignore this input".
- The **bias** shifts the whole sum up or down. A high bias makes the neuron respond
  easily; a very negative bias means it needs strong input. It plays the role of the
  threshold.

### Step 2: the same thing as a dot product

Put the inputs in a vector `x = [x₁, x₂, x₃]` and the weights in a vector `w = [w₁, w₂,
w₃]`. Then the sum is the **dot product** plus the bias:

```
z = w · x + b
```

A dot product multiplies two vectors element by element and adds the results. It is
big when the two vectors point the same way. So a neuron is really asking: **how much
does this input look like my weight pattern?** We will come back to this question. In Lesson B3 you will
see that attention, the heart of the Transformer, is built from exactly this question.

### Step 3: the activation function

The neuron then applies a function `f` to `z`:

```
y = f(z)
```

![Activation functions](../figures/activations.png)

| Function | Formula | Output range | Where you meet it |
|---|---|---|---|
| Step | 1 if z > 0, else 0 | 0 or 1 | McCulloch and Pitts (1943), Rosenblatt's perceptron (1958). Not used today, because it has no slope to learn from (Lesson B1.3). |
| Sigmoid | 1 / (1 + e^(−z)) | 0 to 1 | The output of a yes/no classifier. Gates inside LSTMs. |
| Tanh | (e^z − e^(−z)) / (e^z + e^(−z)) | −1 to 1 | Older recurrent networks. |
| ReLU | max(0, z) | 0 to ∞ | Most image networks and simple networks since about 2011. Fast and easy to train. |
| GELU | z · Φ(z), where Φ is the normal CDF | about −0.17 to ∞ | BERT, GPT-2 and GPT-3. A smooth version of ReLU. |
| SiLU / SwiGLU | z · sigmoid(z), and a gated version | about −0.28 to ∞ | Llama and many recent open models use SwiGLU in their MLP blocks. |

Why do we need `f` at all? Without it, the neuron is just a straight-line function, and
stacking many straight-line functions still gives a straight line. Lesson B1.2 shows this
with numbers. The activation is what lets a network bend.

### A worked example with EEG

Say we cut an EEG recording into 2-second epochs, and for each epoch we compute three
features, scaled to 0–1: theta power (`x₁`), alpha power (`x₂`) and how strongly the EEG
follows the speech envelope (`x₃`). We want one neuron to say whether the person was
listening to speech or sitting in silence.

We choose the weights by hand for now (Lesson B1.3 learns them from data):

```
x = [0.8, 0.2, 0.6]      w = [1.5, −2.0, 3.0]      b = −1.0
z = 1.5·0.8 + (−2.0)·0.2 + 3.0·0.6 + (−1.0)
  = 1.2 − 0.4 + 1.8 − 1.0
  = 1.6
y = sigmoid(1.6) = 1 / (1 + e^(−1.6)) = 0.832
```

The neuron says 0.83, so "speech". Notice the negative weight on alpha. High alpha
power (a resting, eyes-closed kind of state) pushes the answer toward "silence". That is
an inhibitory input.

A careful note: 0.83 is a probability only if the neuron was trained with the right
loss (Lesson B1.3). With hand-picked weights it is just a number between 0 and 1.

### What one neuron can and can't do

The neuron says "speech" when `z > 0` and "silence" when `z < 0`. The border is where
`w · x + b = 0`. With two inputs that border is a straight line; with three it is a flat
plane; with more it is a "hyperplane". **One neuron can only ever split the data with one
flat cut.** This is called a **linear classifier**, and logistic regression, which you
may know from statistics, is exactly one neuron with a sigmoid.

Many real problems can't be solved with one flat cut. The classic example is XOR, and it
is the reason hidden layers exist. That's the next lesson.

## Hands-on

Open a terminal in the `code` folder and run:

```bash
python b1_01_neuron.py
```

You should see:

```
z by hand:       1.6
z as w @ x + b:  1.6
y = sigmoid(z): 0.832  -> 'listening to speech' with p = 0.83
epoch 0: z = +1.60   y = 0.832   decision = speech
epoch 1: z = -1.65   y = 0.161   decision = silence
epoch 2: z = +0.15   y = 0.537   decision = speech
epoch 3: z = +2.85   y = 0.945   decision = speech
```

Read the code from top to bottom. The important line is the batch version:

```python
Z = X @ w + b
```

`X` has one row per epoch and one column per feature, shape `(4, 3)`. `w` has shape
`(3,)`. The `@` is matrix multiplication, so `X @ w` computes all four dot products at
once. The bias is added to every row ("broadcasting"). This is how real networks run:
never one example at a time, always a batch, so the GPU can do everything in parallel.

## Biological and artificial: where they differ

| | Biological neuron | Artificial neuron |
|---|---|---|
| Signal | spikes in time | one real number |
| Timing | matters a lot | none (unless the network is built for it) |
| Learning | local rules, e.g. spike-timing-dependent plasticity | a global error signal sent backwards (backpropagation, Lesson B1.4) |
| Number in a system | about 86 billion in a human brain | from a few to billions of units |
| Energy | the whole brain runs on roughly 20 W | a large model needs many GPUs at hundreds of watts each |

So "neural network" is a historical name and an inspiration, not a model of the brain.
When a recruiter or a reviewer asks, this is the correct thing to say.

## Every part, in one table

| Part | Symbol | Shape (3 inputs) | Learned? | What it controls |
|---|---|---|---|---|
| Inputs | x | (3,) | no, it is the data | what the neuron sees |
| Weights | w | (3,) | yes | how much each input matters, and its sign |
| Bias | b | scalar | yes | how easily the neuron responds |
| Weighted sum | z | scalar | no, computed | the raw evidence |
| Activation | f | function | no, you choose it | how the evidence becomes output |
| Output | y | scalar | no, computed | the answer, or the input to the next layer |

A neuron with `n` inputs has `n + 1` parameters (n weights and one bias). Remember this;
Lesson B1.2 counts the parameters of a whole network with it.

## A short history, in order

1. **1943, McCulloch and Pitts.** A neuron as a logic unit with a step function.
2. **1958, Rosenblatt.** The perceptron, with a rule to learn the weights from examples.
3. **1969, Minsky and Papert.** The book *Perceptrons* shows that one layer can't solve
   XOR. Interest drops for years.
4. **1986, Rumelhart, Hinton and Williams.** Backpropagation makes networks with hidden
   layers trainable (Lesson B1.4).
5. **2010–2012.** ReLU, GPUs and big data. Deep learning takes off.
6. **2017.** The Transformer (Lesson B3). Every LLM since is built on it.

## Common mistakes

- **Thinking the weights are set by a person.** Here we set them by hand only to see how
  the neuron works. In practice they are always learned.
- **Forgetting the bias.** Without a bias the border must pass through zero, which is
  rarely where the data needs it.
- **Unscaled inputs.** If one feature is in µV² (thousands) and another is a
  correlation (−1 to 1), the large one swamps the sum. Scale your features first.
- **Reading sigmoid output as a calibrated probability** before the model was trained
  for that, and before you checked it.

## Exercises

1. By hand, compute `z` and `y` for `x = [0.3, 0.7, 0.1]` with the weights above. Check
   your answer against the program (epoch 1).
2. Change the bias to `b = 0`. Which epochs change their decision? Why?
3. Find a weight vector that ignores theta completely. What does the decision now
   depend on?
4. Replace sigmoid with ReLU in the code. Can you still read the output as "speech
   probability"? Why not?
5. With two inputs, the border `w₁x₁ + w₂x₂ + b = 0` is a line. For `w = [1, 1]` and
   `b = −1`, draw it on paper. Which side is "1"?

## Read more

1. McCulloch, W. S. and Pitts, W. (1943). A logical calculus of the ideas immanent in
   nervous activity. *Bulletin of Mathematical Biophysics*, 5, 115–133.
2. Rosenblatt, F. (1958). The perceptron: a probabilistic model for information storage
   and organization in the brain. *Psychological Review*, 65(6), 386–408.
3. Nair, V. and Hinton, G. E. (2010). Rectified linear units improve restricted
   Boltzmann machines. *ICML*.
4. Hendrycks, D. and Gimpel, K. (2016). Gaussian Error Linear Units (GELUs).
   [arXiv:1606.08415](https://arxiv.org/abs/1606.08415).
5. Shazeer, N. (2020). GLU variants improve Transformer.
   [arXiv:2002.05202](https://arxiv.org/abs/2002.05202).
6. Goodfellow, I., Bengio, Y. and Courville, A. (2016). *Deep Learning*, chapter 6.
   MIT Press. Free at [deeplearningbook.org](https://www.deeplearningbook.org/).
