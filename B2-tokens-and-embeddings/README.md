# Course B2 · Text as numbers: tokens and embeddings

A language model never sees letters or words. It sees integers, and then vectors. This
course follows your text through that conversion. The tokenizer cuts it into pieces,
each piece becomes a vector, and the model's layers turn those vectors into meaning that
depends on the context. The last lesson uses the same ideas to build a search engine,
which is the first half of every RAG system and of most agent memory.

Everything is measured on real models: OpenAI's tokenizers, GPT-2's weights, and an
open embedding model. Every number in the lessons comes from the code.

| Lesson | Topic | Status |
|---|---|---|
| [B2.1](lessons/01-tokens.md) | Tokens: BPE from scratch, real tokenizers, cost and quirks | ready for review |
| [B2.2](lessons/02-embeddings.md) | Embeddings: meaning as geometry, inside GPT-2, layer by layer | ready for review |
| [B2.3](lessons/03-sentence-embeddings-and-search.md) | Sentence embeddings and semantic search, against keyword search | ready for review |
| [Test](test.md) | 12 questions with an answer key | ready for review |

## Setup

```bash
pip install tiktoken torch transformers matplotlib scikit-learn adjustText fastembed rank_bm25
```

B2.2 downloads GPT-2 small (about 550 MB) and B2.3 downloads bge-small-en-v1.5 (about
130 MB) from Hugging Face the first time they run.
