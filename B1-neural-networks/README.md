# Course B1 · Neural networks from zero

Track B opens the box. Before you can understand how an LLM thinks, plans and calls
tools, you need the part it is made of: the artificial neuron, and the way neurons learn.
This course builds that from nothing. You need school algebra and a little Python; every
other idea is explained when it first appears. Each lesson has a diagram, a worked
example with real numbers, and a short program you can run.

The running example is from EEG research: deciding from a few features of an EEG epoch
whether a person was listening to speech.

| Lesson | Topic | Status |
|---|---|---|
| [B1.1](lessons/01-one-neuron.md) | One artificial neuron: weights, bias, activation | ready for review |
| [B1.2](lessons/02-layers-and-hidden-layers.md) | Layers and hidden layers: XOR, shapes, parameters, softmax | ready for review |
| [B1.3](lessons/03-loss-and-gradient-descent.md) | Learning: loss functions and gradient descent | ready for review |
| [B1.4](lessons/04-backpropagation.md) | Backpropagation, step by step with numbers | ready for review |
| [B1.5](lessons/05-numpy-then-pytorch.md) | Build and train a network: NumPy first, then PyTorch | ready for review |
| [Test](test.md) | 14 questions with an answer key | ready for review |

## Setup

```bash
pip install numpy matplotlib
pip install torch      # from Lesson B1.5
```

PyTorch joins in Lesson B1.5. The code is in the [`code`](code) folder.
