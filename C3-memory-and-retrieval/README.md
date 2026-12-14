# Course C3 · Memory and retrieval

A model remembers nothing between calls. An agent's memory is whatever your code puts into the
next prompt: the history of this run (short-term memory), and anything fetched from outside
(long-term memory and retrieval). This course measures each of these on real material: the C2
agent's own trace, and a search engine over the READMEs of all 1,548 OpenNeuro datasets that
have one. It ends with a research agent that searches, reads, reports evidence and remembers
across sessions.

| Lesson | Topic | Status |
|---|---|---|
| [C3.1](lessons/01-context-is-memory.md) | The context window as memory: cost, time, attention; four policies measured on a real trace; provider features | ready for review |
| [C3.2](lessons/02-retrieval.md) | Retrieval: chunking, BM25, embeddings, hybrid fusion; evaluated on 1,548 title lookups and 5 hand-labelled researcher questions; why LLM query rewriting made it worse | ready for review |
| [C3.3](lessons/03-agentic-retrieval-and-memory.md) | Agentic retrieval and long-term memory: an inner-speech dataset search scored, and why memory writes belong in code | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

![Where an agent's memory lives](figures/memory-map.png)

## Setup

```bash
pip install torch transformers rank_bm25 sentence-transformers
```

The first run of `c3_02_search_eval.py` downloads the READMEs from OpenNeuro's public storage
(a few minutes) into `code/data/` and embeds about 4,000 chunks (about 5 minutes on a laptop
CPU). Everything is cached after that. C3.3 also downloads Qwen3-4B-Instruct-2507 (about 8 GB).

| File | What it does |
|---|---|
| `code/c3_01_context_budget.py` | replays the C2 run 1 trace under four context policies and counts tokens |
| `code/openneuro_search.py` | downloads the corpus; keyword, dense and hybrid search |
| `code/c3_02_search_eval.py` | tests A (title lookup), B (researcher questions) and C (query rewriting); the labels are in `QRELS` |
| `code/c3_03_research_agent.py` | the research agent with search, read, remember and recall tools; `--auto-memory` for run B |
| `code/trace_c3_*.jsonl` | traces of the runs in lesson C3.3 |
| `../_tools/make_c3.py` | draws the two figures |
