# Course A2 · Research agents

A research agent reads for you. You give it a question, it plans, searches, opens dozens
of pages, and writes a report with citations. This course shows four of them doing the
same literature task, then checks every claim against the papers. The second lesson
turns the approach around: NotebookLM answers only from papers **you** chose.

![Inside a deep research agent](figures/deep-research-inside.png)

| Lesson | What you learn | Tools |
|---|---|---|
| [A2.1 Deep research agents](lessons/01-deep-research-agents.md) | how a planner and parallel workers search, read and cite; how to check a report line by line; a script that checks references against Crossref | ChatGPT deep research, Gemini Deep Research, Perplexity, Claude Research |
| [A2.2 NotebookLM](lessons/02-notebooklm.md) | grounding answers in sources you choose; catching sources that loaded the wrong text; mind maps and audio overviews for a reading list | NotebookLM (Gemini Notebook) |
| [Test](test.md) | ten questions with an answer key | |

**The task used in both lessons:** compare the reported latencies of speech-envelope
tracking in EEG across three well-known studies (O'Sullivan et al., Crosse et al.,
Vanthornhout et al.), and say which numbers come from forward models and which from
backward decoders. It is a small task with exact answers, so every error is visible.

**What you need:** free accounts are enough for Gemini, Perplexity and NotebookLM. ChatGPT
deep research and Claude Research need a paid plan. The reference checker needs Python 3
and the `requests` package.

```bash
pip install requests
python code/check_refs.py code/refs_from_reports.txt
```

**Before:** [Course A1 · Chat assistants](../A1-chat-assistants/README.md).
**Inside the machine:** Lesson C3.2 explains retrieval in code, and Course C6 builds a
small multi-agent research system like the one in the diagram.
**Next:** Course A3 · Coding agents.
