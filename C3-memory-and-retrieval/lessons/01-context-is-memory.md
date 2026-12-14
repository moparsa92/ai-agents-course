# C3.1 The context window is the only memory a model has

## In plain words

A language model remembers nothing between calls. What feels like memory in a chat, or in an agent that "knows" what it did three steps ago, is your program sending the whole history again with every call (Course C1). So an agent's memory is just a question of **what you put into the next prompt**. Everything in this course is an answer to that question:

- **Short-term memory** is the conversation and the tool results of this run, kept in the context window.
- **Long-term memory** is anything you store outside the model (a file, a database, a vector index) and bring back into the context when it is needed.
- **Retrieval** (RAG, retrieval-augmented generation) is the step that decides *which* stored text comes back.

![Memory in an agent](../figures/memory-map.png)

*Three places an agent's knowledge can live. Only the middle box is visible to the model; the other two matter only when your code copies something from them into it.*

## How it works inside

### Why the context is not free

Three costs grow with every token you send.

1. **Money.** Providers charge per input token, on every call. A run of 10 steps sends the early messages 10 times.
2. **Time.** The model has to read every input token before it writes the first output token. On the laptop CPU in Course C2, step 1 (576 tokens) took 90 seconds including writing; step 8 (4,245 tokens) took 98 seconds while writing *less*.
3. **Attention.** In Course B3 you saw that attention mixes information from every position. Long contexts dilute it. Liu and colleagues measured this in *Lost in the Middle* (arXiv:2307.03172): models answer better when the relevant passage is at the start or end of the context than when it is in the middle. Later models have improved, but "more context" still does not mean "better use of context".

The **context window** (the maximum number of tokens per call) is a hard ceiling: 32,768 tokens for Qwen2.5-3B-Instruct as configured by default, and around a million for the largest hosted models. Long before you hit the ceiling, cost, time and attention make it worth managing what goes in.

### Measuring it on a real run

`c3_01_context_budget.py` replays run 1 of Course C2 from its trace and counts, with the model's own tokenizer, the history the model received at each step under four policies:

| Policy | What it keeps |
|---|---|
| **full** | everything, every step (what run 1 did) |
| **window-4** | the task plus the last 4 messages |
| **clear-old** | every message, but tool results older than two steps become a one-line stub: `[old result removed: 3332 characters]` (here, the 200 lines of TextGrid read at step 7) |
| **cap-1000** | everything, but each tool result cut to its first 1,000 characters |

Output (history tokens per step, system prompt and tool schemas not included):

```text
step        full   window-4  clear-old   cap-1000
   1          87         87         87         87
   2         641        641        641        641
   3         792        322        792        792
   ...
   8       3,656      2,173      3,432      2,508
   9       4,254      2,582      3,970      3,106
  10       4,557        988      2,641      3,409
sum       19,672      9,037     16,764     16,228
vs full     100%        46%        85%        82%
```

The sliding window saves the most, 54% of the tokens over the run. But look at what it threw away. At step 10 the window held only the last two tool results. The model would no longer see the line `"SamplingFrequency": 512.0` it read at step 4, the one answer run 1 got right. **Every policy that saves tokens throws something away, and the question is always what.**

| Policy | Saves | Loses | Use it when |
|---|---|---|---|
| Sliding window | most | everything older than N, including facts the answer needs | chat, where old turns really are stale |
| Clear old tool results | a little here, a lot in long coding runs | raw data the model already read; its own notes about that data stay | agents that read many large files |
| Cap each result | the cost of one huge result | the rest of that result (announce the cut!) | always, as a safety net |
| Summarise (compaction) | a lot | details the summary left out; the summary can be wrong | very long runs that must keep their thread |
| Write notes to a file | a lot | nothing, if the notes are good | multi-session work (lesson C3.3) |

### What the providers offer

You can build all of these yourself in a few lines, as above. Hosted APIs also offer them as features, which is worth knowing because they are cheaper or more reliable than a home-made version:

- **Prompt caching.** If the start of your prompt is identical to a recent call, the provider reuses its computation and charges much less for those tokens. Anthropic marks cache breakpoints with `cache_control`; OpenAI and Gemini cache long identical prefixes automatically or on request. Caching changes cost and speed, not what the model sees. It rewards keeping the stable parts (system prompt, tool list) at the start and never editing old messages.
- **Server-side context management.** Anthropic's API can clear old tool results or compact (summarise) the conversation on the server when it grows past a threshold. OpenAI's Responses API can keep the conversation on the server so you only send new messages. Check each provider's current documentation; these features change often.
- **Agent products** do the same inside. Claude Code and Codex summarise long sessions ("compaction"); Cursor and Claude Code keep project notes in files (`CLAUDE.md`, rules files) that are loaded at the start of every session. That last one is long-term memory, and it is just a file.

A caution that connects these: **editing history breaks caching.** If you rewrite step 3 at step 10, every cached token after step 3 is invalid. Clearing or summarising works best at a few planned points, not at every step.

## Hands-on

```bash
cd C3-memory-and-retrieval/code
pip install transformers
python c3_01_context_budget.py
```

It reads the trace from `../../C2-agent-loop/code/`. Point `TRACE` at the trace of any other run, for example the run 5 trace, and compare. Why does every policy save almost nothing there?

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Sending everything forever | cost grows with the square of the steps; the model gets slower and vaguer | cap results always; clear or summarise in long runs |
| A sliding window over tool calls | a tool result whose call was cut off is left without context; Claude's API rejects a `tool_result` without its `tool_use` | cut whole steps (the call and its results together) |
| Silent truncation | the model reasons from half a file as if it were whole | say what was cut and how big the original was |
| Summaries nobody checks | a wrong number in the summary becomes "fact" for every later step | keep key numbers verbatim; let the model re-read the source |
| Editing old messages at every step | prompt caching never hits | change history rarely, at planned points |

## Exercises

1. Add a policy `summary` to `c3_01_context_budget.py` that replaces everything before the last two steps by a 150-token summary. How many tokens does it save? What would the summary need to contain for run 1 to still answer the sampling-rate question?
2. Add `window` and `clear-old` as real options to `Agent` in `mini_agent.py` and rerun `run_bids_agent_v4.py`. Does the answer change? (It is a short run; try it on run 1 too.)
3. Why is it safe for `clear-old` to remove a 200-line chunk of the TextGrid, but not the model's own text that came after it?
4. The run 1 numbers are 19,672 history tokens in total, plus about 500 tokens of system prompt and tool schemas per step. At $4 per million input tokens, what did the run cost? What would 1,000 such runs cost, with and without caching the system prompt and tools at a tenth of the price?

## Read more

- Liu et al., *Lost in the Middle: How Language Models Use Long Contexts*, arXiv:2307.03172
- Anthropic, *Effective context engineering for AI agents*, and the *Prompt caching* and *Context editing* documentation: docs.claude.com
- OpenAI, *Conversation state* and *Prompt caching* guides: platform.openai.com/docs
- Google, *Context caching* for the Gemini API: ai.google.dev
- Packer et al., *MemGPT: Towards LLMs as Operating Systems*, arXiv:2310.08560: memory tiers for agents

**Next:** [C3.2 Retrieval: finding the right text among thousands](02-retrieval.md)
