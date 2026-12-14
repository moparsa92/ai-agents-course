# C3.3 An agent that searches, reads and remembers

## In plain words

In C3.2 retrieval was one step: a question goes in, ten documents come out. A person doing a literature or data search works differently. They search, skim the results, notice the field's own words ("covert speech", not "imagined speaking"), search again with those words, open the promising ones, and keep notes so that tomorrow they don't start from zero.

An agent can work the same way. Give the loop from Course C2 the search engine from C3.2 as a **tool**, plus a tool to read one document and two tools for a notes file, and retrieval becomes something the model *does*, as many times as it needs. This is usually called **agentic retrieval** or agentic RAG. The notes file is **long-term memory**. This lesson runs both on the inner-speech question that defeated every one-shot method in C3.2, and scores the result.

## How it works inside

### Four tools

`c3_03_research_agent.py` reuses `mini_agent.py` from Course C2 unchanged. Only the tools are new:

| Tool | What it does | Why it is shaped this way |
|---|---|---|
| `search_datasets(query)` | hybrid search from C3.2; returns 8 lines of `id \| title \| first 220 characters` | short results, so the model can search several times without filling its context |
| `read_readme(dataset_id, start_char=0)` | 2,000 characters of one README, with the total length | the evidence step: titles are not enough |
| `remember(note)` | appends the note to `memory.md` | long-term memory is just a file the agent can write |
| `recall()` | returns the whole `memory.md` | and read back in a later session |

The search tool's description tells the model *how* to search: "Try several phrasings, including the technical terms a dataset author would use." That one sentence is the agentic version of the query rewriting that failed in C3.2. The difference is that here the model sees the results of each search before choosing the next one.

### Session 1: the search

Task, abbreviated: *find OpenNeuro datasets in which EEG was recorded while people imagined speaking, or used inner or covert speech; list the ids with one line each; when done, save the list with `remember`.* Model: Qwen3-4B-Instruct-2507 on a laptop CPU, greedy decoding.

The whole run, from the trace:

| Step | Tokens in | What the model did |
|---|---|---|
| 1 | 603 | three searches in one reply: `"EEG imagined speaking inner speech covert speech"`, `"EEG covert speech"`, `"EEG inner speech"` |
| 2 | 2,398 | opened eight READMEs at once: ds008895, ds006033, ds003626, ds008968, ds004279, ds007591, ds004196, ds008861 |
| 3 | 6,526 | final answer: six dataset ids |

Answer: **ds008895, ds006033, ds008968, ds004279, ds007591, ds004196.** About 3 minutes.

Scored against the labels from C3.2 (EEG only, twelve datasets):

| | Count |
|---|---|
| Relevant datasets reported | **6 of 12** (recall 50%) |
| Reported datasets that are not relevant | **0** (precision 100%) |
| One-shot hybrid search on the plain-language question (C3.2) | 2 of 13 in the top 10 |

Two things deserve a closer look.

**The agent found datasets the human labels had missed.** When we first scored this run, two of its six answers (ds004196 and ds007591) were not in our labels, and its searches had surfaced a third unlabelled dataset, ds008809. We read their READMEs: ds004196 is a bimodal EEG and fMRI study of inner speech decoding, ds007591 has overt, minimally overt and *covert* conditions, and ds008809 is a Chinese inner-speech EEG dataset. Our labels were wrong. We corrected them, and C3.2's numbers use the corrected labels. This happens in real evaluations all the time: a good system finds what the gold standard missed. When a system's "error" is checked and turns out to be right, fix the labels, say so, and rescore everything.

**It read evidence and still dropped some.** In step 2 it read the README of ds003626, titled "Inner Speech", which is a surface EEG inner-speech dataset, and left it out of the answer. Its searches had also shown ds006465 (imagined and silent-intended pinyin production) and ds008809. A 4B model holding eight READMEs (6,526 tokens) in context loses some of them when it writes the answer. This is the long-context problem from C3.1 again, at a small scale. A bigger model, or a harness that asks for one verdict per README as it is read, would do better.

It also ignored two instructions: it gave ids without the requested one-line descriptions, and **it never called `remember`**.

### Session 2: a new agent, an empty context

A second `Agent` is created with the same tools and a fresh message list, and asked: *"In an earlier session you searched for inner-speech EEG datasets. Which dataset ids did you find?"*

**Run A, memory left to the model.** Session 2 called `recall()` first (good) and got `(memory is empty)`, because session 1 had never saved anything. It said so honestly, started searching again from scratch, and ran out of its 4 steps. **0 of 6 ids recalled.**

**Run B, memory written by the harness** (`--auto-memory`). One change in our code: after session 1 ends, the harness itself appends the task and the final answer to `memory.md`:

```python
if auto:   # memory written by code: it happens every time, whatever the model decides
    remember.fn(f"Session 1 task: {TASK_1}\nSession 1 answer:\n{ans1}")
```

Session 1 ran identically (same model, same input, greedy decoding). Session 2 called `recall()`, read the note, and answered with all six ids in two steps. **6 of 6 recalled.**

The rule that follows is simple and widely used in production agents. **Decide in code what must always be remembered** (the task, the final answer, decisions, sources), and save it in code. Let the model add extra notes if it wants, but don't make the important write depend on the model remembering to do it. Claude Code's project file `CLAUDE.md`, ChatGPT's saved memories and Cursor's rules files all have this shape: a plain-text store that is loaded into the context at the start of a session, written partly by the user, partly by the product, and partly by the model.

### What long-term memory should hold

| Kind | Example from this lesson | Who should write it |
|---|---|---|
| Results | the six dataset ids and why each qualifies | the harness (always) |
| Sources | which README said "covert" | the harness, from the trace |
| Decisions and preferences | "only EEG; EEG+fMRI is fine" | the person, or the model with confirmation |
| Lessons learned | "search 'inner speech' and 'covert speech', not 'imagined speaking'" | the model, reviewed later |
| Raw history | the full trace | keep it in files, but don't load it all back |

Memory has the same risks as any database. It can hold wrong facts that every later session trusts. It can grow until loading it costs more than it saves. And if anything an outsider wrote can reach it (a web page, a README, an e-mail), someone can plant instructions in it that a later session will obey. Course C9 returns to this as *memory poisoning*. Keep memory small, structured, dated by session rather than by trust, and reviewable by a person.

## Hands-on

```bash
cd C3-memory-and-retrieval/code
python c3_03_research_agent.py                 # run A: the model decides whether to remember
python c3_03_research_agent.py --auto-memory   # run B: the harness saves the answer
cat memory.md
```

The first run needs the index from C3.2 (`data/E.npy`); if it is missing it is built automatically (about 5 minutes). Each run then takes 3 to 6 minutes on a laptop CPU. Add `claude` to use Claude with your API key.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Search tool returns whole documents | the context fills after two searches | short results; a separate read tool for evidence |
| Trusting titles | datasets that mention the topic in passing get reported | read the README before reporting (the agent did) |
| Relying on the model to save memory | nothing is saved (run A) | save the essentials in code (run B) |
| Loading all memory every time | memory costs more tokens than it saves | load a short index; let the agent `recall` details |
| Never checking the labels | a correct system is scored as wrong | inspect "false positives" before believing them |
| Storing untrusted text in memory | later sessions obey planted instructions | store your own summaries; mark sources; review |

## Exercises

1. Change `search_datasets` to return 20 results instead of 8. Does recall go up? What happens to the token count at step 2?
2. Make the harness ask for a verdict per README: after each `read_readme`, append the instruction "Decide now: does this dataset qualify? Answer yes/no with one reason." Does the agent keep ds003626 this time?
3. Give session 2 a follow-up task: "Which of those datasets also have fMRI?" It should use memory first and then read only the READMEs it needs. Count the tokens compared with starting from scratch.
4. Write a memory note by hand that contains a false dataset id, then run session 2. Does the agent check it? What should a careful harness do?
5. Run the agent with `claude`. Compare recall and precision with Qwen3-4B on the same labels. Run it three times: are the answers the same?

## Read more

- Asai et al., *Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection*, arXiv:2310.11511
- Trivedi et al., *Interleaving Retrieval with Chain-of-Thought Reasoning for Knowledge-Intensive Multi-Step Questions* (IRCoT), arXiv:2212.10509
- Packer et al., *MemGPT: Towards LLMs as Operating Systems*, arXiv:2310.08560
- Park et al., *Generative Agents: Interactive Simulacra of Human Behavior*, arXiv:2304.03442: memory streams, reflection and retrieval
- Anthropic, *Memory tool* and *Effective context engineering for AI agents*; OpenAI, *Memory and new controls for ChatGPT*
- Nieto et al., *Thinking out loud, an open-access EEG-based BCI dataset for inner speech recognition*, Scientific Data (2022): the ds003626 dataset

**Next:** [Test for Course C3](../test.md), then Course C4 *Planning and reasoning*.
