# Lesson B3.3 · Build and train a tiny GPT

*Code for this lesson: [`code/b3_03_tiny_gpt.py`](../code/b3_03_tiny_gpt.py). It needs
`pip install torch matplotlib`. It took about 10 minutes on a 4-core CPU, and takes
under a minute on a GPU.*

## In plain words

In Lesson B3.2 you loaded GPT-2's trained weights. Here you start with random weights,
write the whole model yourself, and train it until it writes text. The model is a GPT
with 818,048 parameters, about 150 times smaller than GPT-2 small. It is trained on 1.1
million characters of Shakespeare, one character at a time.

Nothing in this program is a simplification of what the big labs do. The architecture
is the same block as GPT-2. The objective is the same: predict the next token. The
optimiser, warm-up, gradient clipping and weight tying are the same. Only the size and
the data are different. Watching a model go from random characters to something that
looks like a play is the clearest way to see what "training an LLM" means.

## The diagram

![Training curve](../figures/tiny-gpt-training.png)

The loss is measured in nats per character, on the training text and on the last 10%
of the text, which the model never trains on. It starts at 4.23, the same as guessing
uniformly among the 65 possible characters (ln 65 = 4.17). After 3,000 steps it reaches
**1.34 on the training text and 1.55 on held-out text**. The gap between the two lines
is the beginning of overfitting. By the end, the model has seen each training character about 12 times.

## How it works inside

### 1. Data and tokenizer

The text is the "tiny Shakespeare" file (1,115,394 characters), often used for
teaching. To keep things simple the tokenizer is one token per character, giving a
vocabulary of 65 symbols: letters, digits, punctuation, space and newline. A real model
would use BPE (Lesson B2.1).

The first 90% of the text is for training and the last 10% for validation. The split is
by position, not at random, because random chunks of the same play would overlap. This
is the same leakage problem as splitting EEG by epoch instead of by participant.

### 2. The training examples

A training example is any 128-character window of the text. The target is the same
window shifted one character to the right:

```
input :  "ROMEO:\nWhat light"
target:  "OMEO:\nWhat light "
```

One window therefore gives **128 predictions at once**. Position 1 predicts from 1
character, position 2 from 2, and so on up to 128. The causal mask (Lesson B3.1)
guarantees that no position can see its own target. A batch of 32 windows gives 4,096
predictions per step.

### 3. The model

| Setting | Tiny GPT | GPT-2 small |
|---|---|---|
| Vocabulary | 65 characters | 50,257 BPE tokens |
| Context length | 128 | 1,024 |
| Width d | 128 | 768 |
| Heads | 4 (of size 32) | 12 (of size 64) |
| Blocks | 4 | 12 |
| MLP width | 512 | 3,072 |
| Parameters | 818,048 | 124,439,808 |

The `Block` class is the same code as the GPT-2 forward pass in Lesson B3.2, written as
a PyTorch module, with dropout added. There is one detail to get right before training:
**initialisation**. The first version of this program used PyTorch's default embedding
initialisation (standard deviation 1) together with weight tying. Its first loss was
**83.7**, twenty times worse than guessing, because the starting logits were huge. Using
GPT-2's initialisation (standard deviation 0.02, zero biases) brings the first loss to
4.23, right where it should be. **Always check that the first loss is close to ln
(vocabulary size).** It is the quickest test of a new model.

### 4. The training loop

It is the same four-line loop as Lesson B1.5, with three additions that every LLM
training run uses:

```python
_, loss = model(x, y)                                     # cross-entropy over 4,096 predictions
opt.zero_grad(set_to_none=True)
loss.backward()
torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)   # 1. gradient clipping
opt.step()                                                # AdamW with weight decay
sched.step()                                              # 2. learning-rate schedule
```

1. **Gradient clipping** rescales the gradient whenever its overall length is above
   1.0. This stops a single unusual batch from throwing the weights far off.
2. **Warm-up and decay.** The learning rate rises from almost zero to 0.003 over the
   first 5% of steps, then falls gradually. Early in training the gradients are large
   and noisy, and a full learning rate would be unstable. Near the end, small steps fine-tune.
3. **Weight tying.** The output layer reuses the embedding matrix, as GPT-2 does
   (Lesson B3.2).

### 5. Before and after

Before training, a sample is random characters: `$$aTGKBBY;X '-fk$ XiwftBlbJ…`. The
validation loss then falls to 2.29 after 250 steps, 1.75 after 1,000 and 1.55 after
3,000. Exercise 5 asks you to print a sample at each of these steps and describe what appears
first: spaces, real words, speaker names or line breaks.

After training, at temperature 0.5 (Lesson B3.4) it writes:

```
ROMEO:
What, my lord: lord, I will not see the father?

POLIXENES:
I have a holy temper this both the bed;
```

The model learned all of this from predicting one character at a time: that speakers'
names are in capitals and followed by a colon, that lines are short, that "my lord" is
common, and how English words are spelled. Nobody wrote a rule for any of it. It still
makes no sense, because 0.8 M parameters and 1 M characters are far too few to learn
meaning. Scaling up the same recipe is what produced GPT-2, and later GPT-3 and beyond
(Lesson B4.1).

### 6. Reading the numbers

A validation loss of 1.55 nats per character equals a **perplexity** of e^1.55 ≈ 4.7.
On average the model is as unsure as if it were choosing among about 5 equally likely
characters, down from 65 at the start. For comparison, Karpathy's nanoGPT reaches about
1.47 on the same data with a 10.7 M-parameter model trained on a GPU. That is about 13
times more parameters for a modest further gain, which is a first taste of scaling laws.

## Every option in a table

| Setting | Value | What happens if you change it |
|---|---|---|
| `ctx` | 128 | longer context lets it use more history, at T² attention cost |
| `d`, `n_layer`, `n_head` | 128, 4, 4 | bigger trains slower per step but reaches a lower loss, until it overfits |
| `dropout` | 0.1 | 0 overfits sooner on this small dataset |
| `batch` | 32 | larger is smoother and faster on a GPU |
| `lr` | 3e-3 | small models tolerate higher rates; GPT-3-sized models use about 1e-4 |
| `steps` | 3,000 | more steps lower the training loss, and the validation loss eventually starts to rise |
| init std | 0.02 | default init with weight tying gives a first loss of about 84 |
| clipping | 1.0 | without it, rare large gradients can cause loss spikes |

## Hands-on

```bash
python code/b3_03_tiny_gpt.py figures
```

Then try:

1. Remove `self.apply(self._init)`. Confirm that the first loss jumps to about 84.
2. Set `n_layer=1`. How low does the validation loss go?
3. Remove the causal mask (`masked_fill`). The training loss will drop very fast. Why
   is that a disaster, and what do samples look like?
4. Train on a different text: your thesis, or public-domain books from Project Gutenberg.

## Common mistakes

- **Not checking the first loss.** If it isn't close to ln(vocabulary), something is
  wrong before training even starts.
- **Splitting text randomly into training and validation sets.** Overlapping windows
  leak, and validation loss becomes meaningless.
- **Judging a model by its training loss.** Only held-out loss tells you about
  generalisation.
- **Expecting meaning from a tiny model.** Structure comes early and meaning comes with
  scale.

## Exercises

1. Why does each 128-character window provide 128 training examples, not 1?
2. Convert a loss of 2.0 nats per character to perplexity, and explain it in words.
3. Explain why default embedding initialisation with weight tying produced a first loss
   of 84.
4. Estimate the training compute with the 6·N·D rule (6 operations per parameter per
   training token: 2 forward, 4 backward): N = 818,048 and D = 3,000 × 4,096 characters.
5. Add a line that prints a 200-character sample every 250 steps. In what order do
   spacing, real words, capitalised speaker names and line structure appear?
6. The validation loss is still falling slowly at step 3,000. Would you train longer,
   make the model bigger, or get more data? Argue from the training curve.

## Read more

1. Karpathy, A. *nanoGPT* and the video "Let's build GPT: from scratch, in code,
   spelled out": [github.com/karpathy/nanoGPT](https://github.com/karpathy/nanoGPT).
2. Radford, A. et al. (2019). Language models are unsupervised multitask learners.
3. Loshchilov, I. and Hutter, F. (2017). Decoupled weight decay regularization (AdamW).
4. Goyal, P. et al. (2017). Accurate, large minibatch SGD (learning-rate warm-up).
   [arXiv:1706.02677](https://arxiv.org/abs/1706.02677).
5. Pascanu, R., Mikolov, T. and Bengio, Y. (2013). On the difficulty of training
   recurrent neural networks (gradient clipping). [arXiv:1211.5063](https://arxiv.org/abs/1211.5063).

Next: [B3.4 · How a model generates text](04-generation.md)
