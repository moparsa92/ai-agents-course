# C3.2 Retrieval: finding the right text among thousands

## In plain words

When the knowledge an agent needs is too big for the context window, you store it outside and fetch the useful part when it is needed. The fetching is a search engine. **RAG** (retrieval-augmented generation) is the name for "search first, then let the model answer from what was found". It is how chat assistants cite your files, how coding agents find the right function in a large repository, and how a research agent can work with a whole literature or data repository.

This lesson builds a search engine over a real scientific collection, **the README of every public dataset on OpenNeuro** (1,548 datasets with a usable README), in three ways, and measures them. You'll see that the fashionable method is not always the best one, and that the most common "improvement" can make things worse.

![Retrieval pipeline and results](../figures/retrieval.png)

## How it works inside

### Step 0: the collection

`openneuro_search.py` lists every dataset folder in OpenNeuro's public storage bucket (2,577 at the time we built the index), downloads each `dataset_description.json` and `README`, and keeps the 1,548 datasets that have both a title and a README of at least 200 characters. The READMEs are written by the scientists who shared the data. They are uneven: some are a paragraph, some are 60,000 characters with full methods; some begin with the abstract, some with access instructions. That unevenness is normal, and it is what makes retrieval hard.

### Step 1: chunking

A whole README is too coarse to compare with a short question, and too long to put many of them into a prompt. We cut each one into **chunks of 200 words that overlap by 50 words** (`chunk()`), giving 4,174 chunks. The overlap means a sentence cut at a boundary still appears whole in one of the two chunks. A dataset's score for a query is the score of its best chunk.

There is no universally right chunk size. Small chunks give precise matches but lose surrounding context; large chunks keep context but blur the match. Common practice is a few hundred tokens with some overlap, chunks that follow the document's own sections when it has them, and the document's title added to every chunk (we put the title in front of the README before chunking).

### Step 2a: keyword search with BM25

BM25 is the ranking function search engines have used since the 1990s (Robertson and Zaragoza give the full story). For a query and a chunk it adds up, for each query word that appears in the chunk:

- how often the word appears in this chunk, with diminishing returns (the 10th "EEG" counts much less than the first);
- how **rare** the word is across all chunks (inverse document frequency): "Parkinson" counts far more than "data";
- a correction for chunk length, so long chunks don't win just by containing more words.

It needs no model and no training. It is exact: it will find `ds004408` or "Prosodylab" if they are written. It is also blind: "imagine speaking" and "covert speech" share no words, so BM25 cannot connect them.

### Step 2b: dense search with embeddings

In Course B2 you met embeddings, vectors that place texts with similar meaning close together. Here every chunk becomes a vector of 384 numbers from `BAAI/bge-small-en-v1.5`, a small open embedding model (about 130 MB) that runs on a CPU. A query is embedded the same way (with the short instruction prefix this model was trained to expect on queries), and the score is the cosine similarity, which for unit-length vectors is just a dot product: `E @ q`.

Embedding the 4,174 chunks took about 5 minutes on a 4-core CPU and is done once (`data/E.npy`). A query then takes milliseconds. At larger scale (millions of chunks) you would store the vectors in a vector database or an approximate nearest-neighbour index such as FAISS, HNSW-based databases, pgvector in PostgreSQL, or a managed service; the scoring idea is the same.

### Step 2c: hybrid search with reciprocal rank fusion

BM25 scores and cosine similarities are on different scales, so you can't simply add them. **Reciprocal rank fusion** (Cormack and colleagues) ignores the scores and uses only the ranks: each method gives a document `1 / (60 + rank)`, and the contributions are added. A document ranked 1st by one method and 50th by the other beats one ranked 30th by both. The constant 60 comes from the original paper and rarely needs tuning.

```python
def rrf(*score_arrays, k=60):
    total = np.zeros(len(score_arrays[0]))
    for s in score_arrays:
        ranks = np.empty(len(s)); ranks[np.argsort(-s)] = np.arange(1, len(s) + 1)
        total += 1.0 / (k + ranks)
    return total
```

## Measuring it

A search engine without an evaluation is a guess. `c3_02_search_eval.py` runs two tests.

### Test A: title lookup, scored automatically

For each of the 1,548 datasets, the query is the dataset's title and the target is its README **with the title removed**. This needs no hand labelling, so it can be large.

| Method | Found at rank 1 | In top 5 | In top 20 | MRR |
|---|---|---|---|---|
| Keyword (BM25) | **54.8%** | **70.3%** | **76.9%** | **0.619** |
| Dense (bge-small) | 45.4% | 59.8% | 68.3% | 0.522 |
| Hybrid (RRF) | 49.3% | 63.1% | 72.2% | 0.560 |

*MRR, mean reciprocal rank: 1 if the target is first, 1/2 if second, and so on, averaged.*

Keyword search wins clearly. Titles are full of rare, specific words ("Prosodylab", "Neuroepo", "cEEGrid", "MEG-SCANS") that also appear in the README, which is exactly what BM25 is good at. A small embedding model squeezes each chunk into 384 numbers and loses some of that detail. **When users search for names, codes, IDs or exact phrases, keyword search is hard to beat.**

### Test B: questions the way a researcher asks them

Five questions written in plain language, and for each a hand-made list of the datasets that really answer it (37 in total). We built the lists by pooling the top 10 of keyword and dense search, adding datasets found by targeted text searches (for example `inner speech|covert speech|imagined speech`), and reading each candidate's title and README to decide. The lists are in `QRELS` in the script. They were not perfect. Our first version missed three inner-speech datasets, and the agent in lesson C3.3 found them; we checked their READMEs, added them, and every number on this page uses the corrected lists. A relevant dataset that nobody found would still be missing. Score: relevant datasets in the top 10.

| Question | Keyword | Dense | Hybrid |
|---|---|---|---|
| EEG while listening to continuous natural speech (audiobooks, podcasts) | 4/8 | 3/8 | **6/8** |
| MEG responses to spoken stories | 3/4 | **4/4** | 3/4 |
| Brain activity while people imagine speaking words without saying them | 1/10 | 1/10 | **2/10** |
| EEG from patients with Parkinson's disease | 7/10 | 7/10 | 7/10 |
| Attending to one of two competing talkers | **5/5** | 4/5 | **5/5** |
| **Total** | 20/37 (54%) | 19/37 (51%) | **23/37 (62%)** |

Now hybrid wins. Plain-language questions need both: exact words where they match ("Parkinson's", "MEG") and meaning where they don't ("spoken stories" ≈ "audiobook").

Look at the third row. Thirteen datasets in the collection record brain activity during imagined, inner or covert speech (twelve of them with EEG), and the best method put two of them in its top 10. The question says "imagine speaking words without saying them out loud"; the READMEs say "inner speech", "covert speech", "imagined speech", "silent-intended". This is the **vocabulary mismatch** problem, and it is the most common reason retrieval fails for scientists: the person asking doesn't know the field's term, or a different field uses a different one.

### Test C: letting an LLM rewrite the question

A popular fix is to ask a language model to rewrite the question into the vocabulary of the documents (query expansion; HyDE, by Gao and colleagues, is a well-known variant). We asked Qwen3-4B-Instruct for four rewrites per question, searched each with hybrid, and fused all the results with RRF.

**It made things worse: 18/37 (49%), below every single method.** Reading the rewrites shows why:

- For imagined speech it wrote *"imagined speech paradigm fMRI resting-state activation"* and *"auditory-visual feedback-free verbal imagination fMRI protocol"*. It added fMRI and resting state, which nobody asked for, and still never wrote "inner speech" or "covert speech".
- For two competing talkers it wrote *"auditory oddball task with dual talker competition"* and *"…HRTF stimuli and MEG"*. Oddball tasks and MEG pulled in the wrong datasets, and that question fell from 5/5 to 2/5.

Four confident rewrites outvote the one original question in the fusion. **Every step you add to a retrieval pipeline needs to be measured, and a step that sounds sensible can hurt.** A larger model would rewrite better; the lesson is to test it rather than assume it. Course C3.3 shows a different way to use a model in retrieval: let the agent search, read and search again.

## Hands-on

```bash
cd C3-memory-and-retrieval/code
pip install rank_bm25 sentence-transformers transformers torch
python c3_02_search_eval.py            # first run: downloads READMEs (few minutes) and embeds chunks (about 5 minutes)
python c3_02_search_eval.py --skip-a   # only tests B and C
```

Try your own question:

```python
from openneuro_search import Index, load_docs
ix = Index(load_docs())
for d in ix.search("ECoG during natural story listening", "hybrid", k=5):
    print(d["id"], d["name"])
```

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Choosing dense search because it is modern | you lose on names, IDs and rare terms | start with BM25, add dense, fuse; measure each |
| No evaluation set | you can't tell if a change helps | 20 to 50 real questions with known answers is enough to start |
| Evaluating on easy queries only | titles and IDs look great; real questions fail | include the questions your users actually ask |
| Chunks without their title | a chunk from the middle of a README doesn't say which dataset it is | prepend the title or section heading to each chunk |
| Adding query rewriting untested | it can add terms nobody asked for (Test C) | measure; keep the original query's weight high |
| Embedding with one model, querying with another | vectors live in different spaces; results are noise | same model, same version, same prefix rules |
| Trusting the retrieved text blindly | a retrieved README can contain instructions or errors | treat retrieved text as data (Course C9 covers prompt injection) |

## Exercises

1. Change the chunk size to 100 and to 400 words (`chunk(size=..., step=...)`), delete `data/E.npy`, and rerun Test B. Which size works best here?
2. Add a fifth method: hybrid, but give keyword and dense different weights in RRF. Does any weighting beat equal weights on both tests? Why would tuning on these five questions be risky?
3. Rewrite the imagined-speech question yourself using the field's terms. How many of the thirteen datasets do keyword, dense and hybrid find now? What does this tell you about who should write the query?
4. Add a **reranker**: take the hybrid top 30 and rescore each (question, chunk) pair with a cross-encoder such as `BAAI/bge-reranker-base` from `sentence-transformers`. Does Test B improve? What does it cost in time per query?
5. Write five questions from your own research area, label the relevant datasets as we did, and run Test B on them.

## Read more

- Robertson and Zaragoza, *The Probabilistic Relevance Framework: BM25 and Beyond*, Foundations and Trends in Information Retrieval (2009)
- Karpukhin et al., *Dense Passage Retrieval for Open-Domain Question Answering*, arXiv:2004.04906
- Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, arXiv:2005.11401: the paper that named RAG
- Cormack, Clarke and Büttcher, *Reciprocal Rank Fusion outperforms Condorcet and individual rank learning methods*, SIGIR (2009)
- Gao et al., *Precise Zero-Shot Dense Retrieval without Relevance Labels* (HyDE), arXiv:2212.10496
- Xiao et al., *C-Pack: Packaged Resources To Advance General Chinese Embedding* (the BGE models), arXiv:2309.07597
- Thakur et al., *BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models*, arXiv:2104.08663, where BM25 is a strong baseline across many collections
- OpenNeuro: openneuro.org; Markiewicz et al., *The OpenNeuro resource for sharing of neuroscience data*, eLife (2021)

**Next:** [C3.3 An agent that searches, reads and remembers](03-agentic-retrieval-and-memory.md)
