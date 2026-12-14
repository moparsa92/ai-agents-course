# Lesson B2.3 · Sentence embeddings and semantic search

*Code for this lesson: [`code/b2_03_semantic_search.py`](../code/b2_03_semantic_search.py).
It needs `pip install fastembed rank_bm25 numpy matplotlib`. The first run downloads a
130 MB embedding model.*

## In plain words

Lesson B2.2 gave each *token* a vector. For search, you want one vector for a whole
sentence, paragraph or paper, positioned so that texts *about the same thing* end up
close together even when they use different words. Models trained for this are
**sentence embedding** (or text embedding) models.

With them you can search by meaning. "Brain following the rhythm of speech" can find a
study on "cortical entrainment to continuous speech", which shares no important word
with the query. This is the search step inside every RAG system and many agent memory
systems (Lesson C3). It is also how tools such as Elicit and Semantic Scholar find
related papers.

This lesson builds a small search engine over 12 study descriptions and compares it
with classic keyword search. You'll see where each one wins, and why companies often
combine them.

## The diagram

![Similarity matrix](../figures/similarity-matrix.png)

The cosine similarity between every pair of the 12 study descriptions, from the
`bge-small-en-v1.5` model (384 dimensions). The speech-tracking studies (EEG audiobook,
MEG entrainment, TRF, intracranial STG, speech models and the brain) are similar to one
another, at about 0.78 to 0.80. Sleep spindles and amblyopia are far from everything
else. Notice also that no value is below 0.62. Scores from embedding models usually
sit in a narrow band, so a cosine of 0.7 does not mean "70% similar". Only the
*ranking* is meaningful.

## How it works inside

### 1. From token vectors to one text vector

A sentence embedding model is usually a Transformer *encoder* like BERT (Lesson B3).
It produces one contextual vector per token, then **pools** them into one vector. It
does this either by averaging them (mean pooling) or by taking the vector of a special
first token (`[CLS]`). The result is normalised to length 1, so the dot product equals
the cosine.

What makes it good for search is the training, not the architecture.

### 2. Contrastive training

The model is trained on millions of pairs that *should* be close: a question and its
answer, a title and its abstract, two paraphrases, a query and a clicked result. For
each pair in a batch, the loss pulls the pair together and pushes away every other text
in the batch (the "in-batch negatives"):

L = −log [ exp(sim(q, d⁺)/τ) / Σⱼ exp(sim(q, dⱼ)/τ) ]

This is the softmax cross-entropy from Lesson B1.3. The "classes" are the texts in the
batch and the correct class is the true partner. τ is a temperature, typically about
0.01–0.05. This loss is called **InfoNCE**. It is the same idea behind CLIP for images
and text, and behind the brain-to-speech decoders in Lesson S5.

Many retrieval models are trained **asymmetrically**: short queries against long
passages. That's why BGE models want a short instruction in front of a query
("Represent this sentence for searching relevant passages: ") and none in front of the
documents. Forgetting the instruction quietly lowers quality.

### 3. Keyword search: BM25

The classic alternative scores documents by shared words. Rare words count more (a match
on "envelope" says more than a match on "the"), and long documents are penalised a
little. BM25 (Robertson and colleagues, 1990s) is still the default in Elasticsearch
and in most library search engines. It needs no model and no GPU, and it is excellent
for exact terms: gene names, drug names, dataset ids, author names.

### 4. Results on five queries

| Query | Keyword (BM25), top hit | Embedding, top hit | Truly relevant |
|---|---|---|---|
| Q1 brain following the rhythm of speech | speech models and brain ✗ | STG intracranial ~ | EEG envelope, MEG entrainment, TRF |
| Q2 which speaker someone is listening to, from EEG | MEG story entrainment ✗ | EEG audiobook ✗ (cocktail-party is 2nd) | cocktail-party decoding |
| Q3 deep learning models of speech compared with cortex | speech models and brain ✓ | speech models and brain ✓ | speech models and brain, STG |
| Q4 restoring communication for people who cannot talk | *no word matches at all* | speech neuroprosthesis ✓ | speech neuroprosthesis |
| Q5 envelope | EEG audiobook ✓ | EEG audiobook ✓ | EEG audiobook |
| **First hit relevant** | **2 of 5** | **3 of 5** | |

Q4 shows the strength of embeddings. No word in the query appears in the
neuroprosthesis description, so BM25 scores every document 0. The embedding model still
puts it first, because "restoring communication for people who cannot talk" and
"decoded attempted speech … with paralysis" *mean* related things.

Q2 shows the weakness. "Which speaker someone is listening to" is the cocktail-party
problem, but the model ranks a generally similar EEG-listening study above it.
Embeddings capture the topic well and specific relations less well.

### 5. Hybrid search

The program combines both rankings with **reciprocal rank fusion** (RRF). Each document
gets 1/(60 + rank) from each list, and the scores are added. Documents with no shared
keyword are left out of the keyword list. The hybrid result put a relevant document first
in 3 of 5 queries, and it fixed Q4 without losing Q3 and Q5. With 5 queries this proves
nothing statistically. On large benchmarks, however, hybrid search is consistently at
least as good as either method alone, which is why most production RAG systems use it
(Lesson C3). They often add a **reranker** as well: a slower model that reads the query
and each of the top 20–50 candidates together and rescores them.

### 6. What embeddings miss

The program compares sentences that differ in one critical detail:

| Sentence A | Sentence B | Cosine |
|---|---|---|
| Alpha power **increased** during attention. | Alpha power **decreased** during attention. | 0.911 |
| The effect was significant at **40 Hz**. | The effect was significant at **4 Hz**. | 0.859 |
| The patient **could not speak** after the stroke. | The patient **spoke** after the stroke. | 0.904 |

All three pairs score *higher* than any two different studies in the matrix above. To
an embedding model, opposite findings look like near-duplicates, because they share the
same topic. For a scientist this is the most important limitation in this lesson. An
agent that uses embedding search to find "studies that support my hypothesis" will
happily return studies that found the opposite. Retrieval finds *candidates*. A model
or a human then has to read them.

### 7. Embedding models you will meet

| Model | Provider | Dimensions | Notes |
|---|---|---|---|
| bge-small / bge-base / bge-large (v1.5), BGE-M3 | BAAI, open | 384 / 768 / 1,024 | free, runs on a laptop; M3 is multilingual and supports hybrid search |
| E5, multilingual-E5 | Microsoft, open | 384–1,024 | needs "query: " and "passage: " prefixes |
| all-MiniLM-L6-v2 | Sentence-Transformers, open | 384 | tiny and fast, older |
| text-embedding-3-small / -large | OpenAI, API | 1,536 / 3,072 | can be shortened to fewer dimensions with little loss |
| Gemini embedding | Google, API | up to 3,072 | also shortenable |
| Voyage, Cohere Embed | API | various | domain-specific variants, including for code and law |

Compare them on the **MTEB** leaderboard (Muennighoff and colleagues, 2022), but always
test on your own queries. A model that tops a general benchmark can be mediocre on
neuroscience abstracts.

### 8. Searching millions of vectors

Comparing a query with every document, as the program does, is fine up to about
100,000 documents. Beyond that, **vector databases** and libraries use *approximate
nearest-neighbour* indexes such as HNSW, a graph that is navigated from coarse to fine.
These return almost the best matches in milliseconds. Common choices are FAISS (a
library), Chroma, Qdrant, Weaviate, Milvus, Pinecone, and pgvector inside PostgreSQL.
Lesson C3 builds a full pipeline with chunking, indexing, hybrid search, reranking and
evaluation.

## Every term in one table

| Term | Meaning |
|---|---|
| Sentence / text embedding | one vector for a whole piece of text, trained so similar meaning gives nearby vectors |
| Pooling | turning many token vectors into one (mean, or the first token) |
| Contrastive learning, InfoNCE | training that pulls matching pairs together and pushes others apart |
| Dense retrieval | search by embedding similarity |
| Sparse retrieval, BM25 | search by shared words, weighted by rarity |
| Hybrid search | combining dense and sparse results |
| RRF | reciprocal rank fusion, a simple way to merge rankings |
| Reranker / cross-encoder | a model that reads the query and a document together and scores the pair |
| ANN, HNSW | approximate nearest-neighbour search and a popular graph index for it |
| Vector database | a database that stores embeddings and runs ANN search |
| MTEB | Massive Text Embedding Benchmark |

## Hands-on

```bash
pip install fastembed rank_bm25 numpy matplotlib
python code/b2_03_semantic_search.py figures
```

Then:

1. Replace `docs` with 20 abstracts from your own reading. Write five queries in your
   own words and label the relevant documents *before* you run the search.
2. Remove the query instruction from `embed_query`. Does the ranking change?
3. Add a query that uses an exact term, such as a dataset id like `ds004408`. Which
   method finds it?
4. Write two abstracts that report opposite results and measure their cosine.

## Common mistakes

- **Reading cosine values as percentages.** Only the ranking within one model means
  anything. Thresholds don't transfer between models.
- **Mixing models.** Vectors from two different models live in different spaces and
  can't be compared, even if they have the same number of dimensions.
- **Forgetting query instructions or prefixes** that the model was trained with.
- **Embedding whole papers as one vector.** A 10-page paper squeezed into 384 numbers
  loses most of its details. Split it into chunks (Lesson C3).
- **Using embeddings to judge whether a finding agrees with yours.** They measure topic,
  not direction of effect.

## Exercises

1. Why does contrastive training need negatives? What would happen if the loss only
   pulled pairs together?
2. Compute the RRF score of a document ranked 1st by BM25 and 4th by embeddings (k = 60).
3. A literature agent must find every paper that used dataset ds004408. Would you use
   keyword, embedding or hybrid search? Why?
4. Design a small evaluation of five search methods for your field: what you would
   measure, and how many labelled queries you would need.
5. Explain why "alpha increased" and "alpha decreased" get a cosine of 0.91.

## Read more

1. Reimers, N. and Gurevych, I. (2019). Sentence-BERT. EMNLP.
   [arXiv:1908.10084](https://arxiv.org/abs/1908.10084).
2. Xiao, S. et al. (2023). C-Pack: packaged resources to advance general Chinese
   embedding (the BGE models). [arXiv:2309.07597](https://arxiv.org/abs/2309.07597).
3. Muennighoff, N. et al. (2022). MTEB: Massive Text Embedding Benchmark.
   [arXiv:2210.07316](https://arxiv.org/abs/2210.07316).
4. Robertson, S. and Zaragoza, H. (2009). The probabilistic relevance framework: BM25
   and beyond. *Foundations and Trends in Information Retrieval*.
5. Cormack, G. V., Clarke, C. L. A. and Büttcher, S. (2009). Reciprocal rank fusion
   outperforms Condorcet and individual rank learning methods. SIGIR.
6. Malkov, Y. and Yashunin, D. (2016). Efficient and robust approximate nearest
   neighbor search using HNSW graphs. [arXiv:1603.09320](https://arxiv.org/abs/1603.09320).

Next: [B2 test](../test.md), then Course B3 · The Transformer, layer by layer.
