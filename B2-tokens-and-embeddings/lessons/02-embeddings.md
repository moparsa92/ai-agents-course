# Lesson B2.2 · Embeddings: meaning as geometry

*Code for this lesson: [`code/b2_02_embeddings.py`](../code/b2_02_embeddings.py). It
needs `pip install torch transformers matplotlib scikit-learn adjustText`. The first run
downloads GPT-2 small (about 550 MB).*

## In plain words

The tokenizer gives each token an integer id (Lesson B2.1). An id is just a label. Id
4046 (" speech") is not "closer" to id 4047 than to id 30000. The model needs something
richer: a list of numbers for each token, in which tokens with related meanings end up
close together. That list is the token's **embedding**, a vector with hundreds or
thousands of dimensions.

Nobody designs these vectors. They start random and are learned by backpropagation
(Lesson B1.4), along with every other weight, simply because related tokens being close
helps the model predict the next token. After training, distance in this space
reflects meaning. You can find a token's nearest neighbours, measure similarity, and
even do arithmetic with meanings.

This idea will come back several times. Retrieval in RAG (Lesson C3) searches embeddings.
Agent memory stores embeddings. And in the speech specialisation, the same kind of vectors
from speech models are compared with brain responses (Lesson S4).

## The diagram

![GPT-2 embeddings](../figures/gpt2-embeddings.png)

**Left:** the input embeddings of 30 tokens from GPT-2 small. Each is a 768-dimensional
vector, projected here to 2 dimensions with PCA. Weekdays, numbers, cities, sound words
and brain words form separate clusters. No one told the model these categories.

**Right:** the token " field" in four sentences, followed through GPT-2's 12 layers.
At the input (layer 0) the vectors are almost identical. They are the same token, and
only the position signal differs. Going up the layers, "electric field" and "magnetic
field" stay similar (blue, about 0.93). "Field of study" and "the farmer's field" drift
away, to 0.11 and 0.06 by the last layer. The model works out from the context which
meaning of the word is meant.

## How it works inside

### 1. An embedding is a lookup table

GPT-2 has an embedding matrix **E** with one row per token. It has 50,257 rows and 768
columns, which is **38.6 million** parameters, or 31.6% of the whole 124-million-parameter
model. Looking up a token means taking its row.

Mathematically, taking a row is the same as multiplying a one-hot vector by the matrix.
A one-hot vector is all zeros with a single 1 at the token's id. The program checks that
`one_hot @ E` equals `E[4046]`. So an embedding layer is just a linear layer
(Lesson B1.2) whose input happens to be one-hot. Libraries skip the multiplication and
look up the row directly, which is much faster.

| Model | Vocabulary | Embedding size d | Embedding parameters |
|---|---|---|---|
| GPT-2 small | 50,257 | 768 | 38.6 M (31.6% of the model) |
| GPT-2 XL | 50,257 | 1,600 | 80 M (5% of 1.5 B) |
| Llama 3 8B | 128,256 | 4,096 | 525 M for input, and the same again for the separate output matrix |

In small models the embedding table is a large share of all parameters. In large
models it is a small share.

### 2. Measuring closeness: cosine similarity

The usual measure is the **cosine** of the angle between two vectors:

cos(a, b) = (a · b) / (‖a‖ ‖b‖)

It is 1 for the same direction, 0 for unrelated (perpendicular) directions, and −1 for
opposite directions. The length of the vectors doesn't matter, only their direction.

From GPT-2's input embeddings:

| Pair | Cosine |
|---|---|
| brain / neuron | 0.517 |
| brain / cortex | 0.517 |
| brain / banana | 0.240 |
| speech / language | 0.415 |
| speech / guitar | 0.279 |

The nearest neighbours of " brain" are `' Brain'`, `' brains'`, `'brain'`, `' neuro'`,
`' neurological'`, `' cerebral'` and `' neural'`. Of " Monday" they are the other
weekdays, at 0.80 to 0.89. Notice that the capitalised and space-less versions of the
same word are separate tokens with separate vectors (Lesson B2.1). The model has
learned that they mean nearly the same thing.

### 3. Arithmetic with meanings

Mikolov and colleagues (2013) showed that in word2vec embeddings, *king − man + woman*
lands near *queen*. GPT-2's input embeddings do the same:

| Vector arithmetic | Nearest tokens |
|---|---|
| king − man + woman | **queen**, princess, Queen, kings |
| Paris − France + Japan | **Tokyo**, Japan, Japanese, Kyoto |
| walked − walk + run | **ran**, runs, run |

This works because consistent relations, such as "capital of" or "past tense", end up
as roughly consistent *directions* in the space. Don't over-interpret it. Many analogies
fail, and the input words themselves have to be excluded from the search or they win.
Still, it is direct evidence that the geometry carries structure.

### 4. From static to contextual embeddings

The input embedding of " field" is the same in every sentence. It is **static**. It has
to cover electric fields, fields of study and farm fields all at once. Every
Transformer layer then updates each token's vector using the other tokens around it
(attention, Lesson B3). The vector a token has at a given layer is its **contextual
embedding**, also called its **hidden state**.

The right panel of the diagram measures this. The three curves start together at
layer 0 and separate according to meaning, mostly in layers 2 to 5. "Electric" and
"magnetic" field stay close all the way up, because they refer to the same physical
concept.

Two technical details matter if you do this analysis yourself. The program handles
both, and they catch many people out:

| Quirk | What happens | What the program does |
|---|---|---|
| **Attention sink** | the first token of any input gets a huge, nearly constant vector that the model uses as a place to park attention (Xiao et al., 2023) | never uses position 0 |
| **Outlier ("rogue") dimensions** | a few of the 768 dimensions are very large in every token, so raw cosines between any two tokens come out near 1 (Timkey and van Schijndel, 2021) | z-scores each dimension of each layer with statistics from a set of ordinary sentences |

Without the second step, the last layer gives cosines of 0.99 for *every* pair, and you
would wrongly conclude that the model doesn't tell the meanings apart. The same care
applies when you compare model layers with brain data. You will see this again in
Lesson S4.

### 5. Position: the second embedding

Attention, the core operation of a Transformer, has no built-in sense of order. "Dog
bites man" and "man bites dog" would look the same. So models add position
information:

| Method | Used in | How |
|---|---|---|
| Learned absolute positions | GPT-2, BERT | a second table, P, with one row per position (GPT-2: 1,024 × 768), added to the token embedding |
| Sinusoidal | the original Transformer (2017) | fixed sine and cosine waves of different frequencies, added to the token embedding |
| **RoPE** (rotary) | Llama, Qwen, Mistral, Gemma and most current open models | rotates the query and key vectors inside attention by an angle that depends on position (Lesson B3) |

GPT-2's table of 1,024 positions is why it can't read more than 1,024 tokens. RoPE
and related methods are part of what lets current models handle context windows of a
million tokens.

### 6. Where embeddings come from, historically

| Year | Model | Idea |
|---|---|---|
| 1954, 1957 | Harris, Firth | the distributional hypothesis: "you shall know a word by the company it keeps" |
| 1990s | LSA | a word-by-document count matrix compressed with SVD |
| 2013 | word2vec (Mikolov et al.) | a shallow network predicts neighbouring words; the weights become the vectors |
| 2014 | GloVe (Pennington et al.) | factorises global co-occurrence counts |
| 2018 | ELMo, BERT, GPT | contextual embeddings from deep networks |
| 2019 onward | sentence embeddings (Sentence-BERT, then E5, BGE, OpenAI and Gemini embedding models) | one vector per sentence or document, trained for search (Lesson B2.3) |

## Every term in one table

| Term | Meaning |
|---|---|
| Embedding | a learned vector that represents a token, a sentence, an image or a sound |
| Embedding matrix | the table of all token vectors, size vocabulary × d |
| Dimension d | the length of each vector; also called model width or hidden size |
| Cosine similarity | the cosine of the angle between two vectors, from −1 to 1 |
| Static embedding | one vector per token, whatever the context |
| Contextual embedding / hidden state | the vector of a token at a given layer, after it has mixed in information from the context |
| Positional encoding | information about where a token is in the sequence |
| RoPE | rotary position embedding, applied inside attention |
| Anisotropy | when all vectors point in similar directions, so raw cosines are uninformative |
| Weight tying | using the same matrix for input embeddings and for the output layer (GPT-2 does this) |

## Hands-on

```bash
pip install torch transformers matplotlib scikit-learn adjustText
python code/b2_02_embeddings.py figures
```

Then:

1. Add words from your own field to `neighbours`. Check first that each is a single
   token, since the function refuses words of more than one token.
2. Try the analogy `" Monday" → " Tuesday"` as `" one" → ?`. Does it work?
3. Write two sentences in which " bank" means a river bank and a money bank, and run the
   layer analysis on them.
4. Remove the z-scoring from `field_vectors` and compare the last-layer cosines.

## Common mistakes

- **Comparing raw hidden states with cosine similarity** without handling outlier
  dimensions and the first token. Everything looks similar.
- **Using an LLM's token embeddings for document search.** Token embeddings are not
  trained for that. Use a sentence-embedding model (Lesson B2.3).
- **Reading meaning into single dimensions.** Dimension 137 is rarely "the animal
  dimension". Meaning is spread across many dimensions, in directions that don't line up
  with the axes.
- **Trusting a 2-D picture too much.** PCA keeps only the two directions of largest
  variance. Clusters can overlap in 2-D and be well separated in 768-D, or the other way
  round.

## Exercises

1. Show that multiplying a one-hot vector by a matrix selects one row.
2. Why does cosine similarity ignore vector length? Give a case where that is what you
   want.
3. GPT-2 XL has a 50,257 × 1,600 embedding matrix and 1.5 B parameters in total. What
   share is the embedding? Why is the share much smaller than in GPT-2 small?
4. In the right panel, "field of study" separates from "electric field" mainly in layers
   2 to 5. Suggest a hypothesis for what those layers do, and an experiment to test it.
5. A colleague reports that the last-layer representations of two sentences have
   cosine 0.98 and concludes that the model "sees them as the same". What would you
   check first?

## Read more

1. Mikolov, T. et al. (2013). Efficient estimation of word representations in vector
   space. [arXiv:1301.3781](https://arxiv.org/abs/1301.3781).
2. Pennington, J., Socher, R. and Manning, C. (2014). GloVe: global vectors for word
   representation. EMNLP.
3. Ethayarajh, K. (2019). How contextual are contextualized word representations?
   EMNLP. [arXiv:1909.00512](https://arxiv.org/abs/1909.00512).
4. Timkey, W. and van Schijndel, M. (2021). All bark and no bite: rogue dimensions in
   transformer language models obscure representational quality. EMNLP.
   [arXiv:2109.04404](https://arxiv.org/abs/2109.04404).
5. Xiao, G. et al. (2023). Efficient streaming language models with attention sinks.
   [arXiv:2309.17453](https://arxiv.org/abs/2309.17453).
6. Su, J. et al. (2021). RoFormer: enhanced transformer with rotary position embedding.
   [arXiv:2104.09864](https://arxiv.org/abs/2104.09864).

Next: [B2.3 · Sentence embeddings and semantic search](03-sentence-embeddings-and-search.md)
