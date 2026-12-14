# Lesson B2.1 · Tokens: how a language model reads text

*Code for this lesson: [`code/b2_01_tokens.py`](../code/b2_01_tokens.py). It needs
`pip install tiktoken`.*

## In plain words

A neural network only works with numbers (Course B1). So before a language model can
read your prompt, the text has to become a list of integers. The program that does
this is the **tokenizer**, and the pieces it cuts the text into are **tokens**.

A token is usually a common word, part of a rarer word, a number chunk or a punctuation
mark. In English one token is about three quarters of a word on average. Everything an
agent does is measured in tokens. Price is per million tokens, the context window is a
number of tokens, and speed is tokens per second. Several well-known model mistakes
come straight from tokenization: miscounting letters, odd arithmetic, and higher cost
for some languages.

## The diagram

![From text to vectors](../figures/tokens-to-vectors.png)

These five steps happen before the first layer of every GPT-style model. The numbers are
the real output of OpenAI's `o200k_base` tokenizer, which the GPT-4o family of models
uses. Steps 4 and 5 are the subject of Lesson B2.2.

## How it works inside

### 1. Why not letters, and why not words?

| Option | Vocabulary | Problem |
|---|---|---|
| One token per character | about 100 to 150,000 symbols (Unicode) | sequences become very long, and attention cost grows with length squared (Lesson B3) |
| One token per word | millions of words, and new ones every day | any word not in the list ("unknown") is lost; "track", "tracked", "tracking" share nothing |
| **Subwords** (BPE and relatives) | 50,000 to 260,000 pieces | the best of both: common words are one token, rare words are built from parts, and nothing is ever unknown |

Every major LLM today uses subwords.

### 2. Byte-pair encoding (BPE), built by hand

BPE began as a data-compression method (Gage, 1994). Sennrich and colleagues adapted it
for machine translation in 2016. The algorithm is short:

1. Start with every word split into single characters.
2. Count every pair of neighbouring symbols across the whole training text.
3. Merge the most frequent pair into a new symbol and add it to the vocabulary.
4. Repeat until the vocabulary has the size you want.

The program trains BPE on a 41-word toy corpus about speech tracking. Here are the first
merges it learns (`</w>` marks the end of a word):

| Merge | Pair | New symbol | Times seen |
|---|---|---|---|
| 1 | `e` + `</w>` | `e</w>` | 9 |
| 3 | `t` + `h` | `th` | 7 |
| 4 | `th` + `e</w>` | `the</w>` | 7 |
| 6–10 | `s`+`p`, then `sp`+`ee`, `+c`, `+h`, `+</w>` | `speech</w>` | 6 |
| 13 | `t` + `r` | `tr` | 5 |

After 15 merges, "speech" is a single token, because it was frequent in this corpus.
"tracking" becomes `tr a c k i n g</w>`, and "spectrogram", which never appeared,
becomes `sp e c tr o g r a m </w>`. The tokenizer still handles it, just with more
pieces. That is the whole point of subwords.

To **encode** new text, the tokenizer applies the learned merges in the same order. To
**decode**, it simply joins the pieces.

### 3. Real tokenizers

Production tokenizers use the same idea, plus three engineering details:

- **Byte-level.** GPT-2 introduced BPE over the 256 possible bytes of UTF-8 instead of
  over characters, so any text in any language, emoji or binary junk can be encoded.
- **Pre-splitting.** A regular expression first cuts text at spaces, punctuation and
  digit groups, so merges never cross those boundaries. This is why a number like
  3.14159265358979 comes out in chunks of up to three digits.
- **Special tokens** such as `<|endoftext|>` mark document boundaries, and chat models
  add more of them to separate the system prompt, user turns, assistant turns and tool
  calls. Lesson B5 shows these markers in a real tool call.

| Tokenizer | Used by | Method | Vocabulary |
|---|---|---|---|
| `gpt2` | GPT-2, GPT-3 | byte-level BPE | 50,257 |
| `cl100k_base` | GPT-3.5, GPT-4 | byte-level BPE | 100,277 |
| `o200k_base` | GPT-4o family and later OpenAI models | byte-level BPE | 200,019 |
| Llama 3 tokenizer | Llama 3 family | byte-level BPE (tiktoken-based) | 128,256 |
| SentencePiece | Llama 2, T5, Gemma | BPE or unigram, treats space as a symbol | 32,000 (Llama 2) to 256,000 (Gemma) |
| WordPiece | BERT | similar to BPE, picks merges by likelihood | 30,522 |
| Claude, Gemini | Anthropic, Google | their own; not all are published | counted through the API's token-counting endpoints |

### 4. Real numbers

The program counts tokens for five texts with three generations of tokenizers:

| Text | GPT-2 | GPT-4 (`cl100k`) | GPT-4o family (`o200k`) |
|---|---|---|---|
| English sentence (8 words) | 9 | 9 | 9 |
| The same idea in Persian | 48 | 31 | 16 |
| The number 3.14159265358979 | 8 | 7 | 7 |
| A 19-electrode EEG channel list | 58 | 40 | 39 |
| One line of MNE-Python code | 22 | 16 | 16 |

What this table shows:

- **English is cheap in every generation.** The tokenizers were trained mostly on
  English, so common English words are single tokens.
- **Other languages have improved a lot.** The Persian sentence needed 48 tokens with
  GPT-2 and 16 with `o200k`. Before that, users writing in Persian, Arabic, Hindi and many
  other languages paid more per sentence and got less into the context window. Petrov and
  colleagues (2023) measured gaps of up to 15× between languages.
- **Scientific notation is expensive.** A channel list such as
  `Fp1,Fp2,F7,F3,Fz…` costs about two tokens per electrode, because `Fp` and `1` are
  separate pieces. Large tables of numbers, montages and raw data fill a context window
  much faster than prose does. That is a good reason to have an agent *read the file
  with code* rather than paste it into the prompt (Lesson C2).

### 5. Consequences you will notice when using agents

| Effect | Why it happens |
|---|---|
| Models used to miscount letters, as in "how many r's in strawberry?" | `' strawberry'` is one token, id 101830. The model never sees the letters unless it spells the word out. Current reasoning models do spell it out first. |
| Capitalisation changes the tokens | `'Strawberry'` at the start of a sentence is three tokens: `Str`, `aw`, `berry` |
| Arithmetic on long numbers can slip | `3.14159265358979` becomes `3`, `.`, `141`, `592`, `653`, `589`, `79`, so digits are grouped in threes, not by place value |
| A space changes everything | `the` and ` the` (with a leading space) are different tokens with different ids |
| Costs and limits depend on the tokenizer | the same prompt has a different token count on different models; always count with the right tokenizer |

### 6. Counting tokens in practice

```python
import tiktoken
enc = tiktoken.get_encoding("o200k_base")
n = len(enc.encode(open("methods_section.txt").read()))
```

For Claude and Gemini, use the provider's token-counting API (Lesson C1), because their
tokenizers are not the same as OpenAI's. A rough rule for English prose is **4
characters or 0.75 words per token**. Don't use the rule for code, numbers or non-English
text.

## Every term in one table

| Term | Meaning |
|---|---|
| Token | one piece of text after tokenization; the unit a model reads and writes |
| Token id | the integer that stands for a token |
| Vocabulary | the fixed list of all tokens a tokenizer knows |
| Tokenizer | the program that turns text into ids (encode) and back (decode) |
| BPE | byte-pair encoding; builds the vocabulary by repeatedly merging the most frequent pair |
| Byte-level | works on UTF-8 bytes, so no input is ever unknown |
| Pre-tokenization | rule-based splitting (spaces, punctuation, digits) before BPE |
| Special token | a reserved token with a control meaning, such as end of text or start of a user turn |
| Context window | the maximum number of tokens a model can take in one call, input plus output |
| Fertility | average number of tokens per word; higher means more expensive |

## Hands-on

```bash
pip install tiktoken
python code/b2_01_tokens.py
```

Then:

1. Paste the abstract of one of your own papers into `samples` and count its tokens.
   Compare with your word count.
2. Add a sentence in your first language, if it isn't English. How many tokens per word?
3. Increase the number of BPE merges in Part 1 from 15 to 40. When does "envelope"
   become one token?

## Common mistakes

- **Estimating cost from word counts** for code, tables or non-English text. Count
  tokens.
- **Pasting large data files into a prompt.** A 64-channel EEG montage with coordinates
  can be thousands of tokens. Give the agent a tool that reads the file instead.
- **Assuming all models count the same.** A 100,000-token document for one model may be
  80,000 or 120,000 for another.
- **Asking a model to edit text character by character** (fixed-width formats, DNA
  sequences, channel labels) without asking it to use code. Code sees the characters.
  The model sees tokens.

## Exercises

1. Run the BPE algorithm by hand for 3 merges on the corpus "low low low lower lowest".
2. Why does byte-level BPE never produce an "unknown" token?
3. Your agent's prompt includes a 300-row table with 6 numeric columns. Estimate its
   size in tokens, then check with `tiktoken`.
4. A model is billed at $3 per million input tokens. A literature agent reads 200 papers
   of about 9,000 tokens each. What does the reading cost?
5. Explain, in terms of tokens, why a model might say "strawberry" has two r's.

## Read more

1. Sennrich, R., Haddow, B. and Birch, A. (2016). Neural machine translation of rare
   words with subword units. ACL. [arXiv:1508.07909](https://arxiv.org/abs/1508.07909).
2. Radford, A. et al. (2019). Language models are unsupervised multitask learners
   (GPT-2, section 2.2 on byte-level BPE).
3. Kudo, T. and Richardson, J. (2018). SentencePiece. [arXiv:1808.06226](https://arxiv.org/abs/1808.06226).
4. Petrov, A. et al. (2023). Language model tokenizers introduce unfairness between
   languages. NeurIPS. [arXiv:2305.15425](https://arxiv.org/abs/2305.15425).
5. OpenAI `tiktoken`: [github.com/openai/tiktoken](https://github.com/openai/tiktoken).
6. Karpathy, A. *minbpe*, a clean BPE implementation:
   [github.com/karpathy/minbpe](https://github.com/karpathy/minbpe).

Next: [B2.2 · Embeddings: meaning as geometry](02-embeddings.md)
