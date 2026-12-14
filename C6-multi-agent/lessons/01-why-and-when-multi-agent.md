# C6.1 Multi-agent systems: why, when, and how they are wired

## In plain words

A multi-agent system is several agent loops that pass work to each other. Usually one agent (the **orchestrator**, lead or supervisor) splits a job into parts and hands each part to a **sub-agent** (a worker) that has its own instructions, its own tools and, most importantly, **its own fresh context window**. The workers return short results; the orchestrator combines them.

Nothing magical happens between the agents. In code, "delegating to a sub-agent" is a tool whose function starts another `Agent.run()`. The hands-on below runs exactly that, on top of the C2 harness, and measure whether it helps.

![Multi-agent patterns](../figures/patterns.png)

## How it works inside

### Why split at all: context, not intelligence

Every sub-agent runs the same kind of model as a single agent. Splitting does not make any one model smarter. What it changes is **what each model has to hold in its context**:

- A single agent surveying five datasets carries every file listing and every JSON sidecar it has read, for all five, until the end. By the last dataset the prompt is long and full of irrelevant detail (Course C3.1: cost, time, and attention all suffer).
- A sub-agent sees one dataset, reads what it needs, and returns one line. The orchestrator only ever sees the five lines.

So multi-agent designs are mainly a **context-management technique**, with two side benefits: sub-agents can run **in parallel** (wall-clock time drops), and each can have **narrow tools and permissions** (a worker that only reads cannot delete).

### The price

More agents means more model calls, and every sub-agent re-reads its own system prompt and tool list. Anthropic reported that its multi-agent research system used roughly 15 times the tokens of a chat interaction, and a single agent about 4 times; the multi-agent version did much better on broad research questions, and token usage explained most of the difference in quality. The lesson is not "multi-agent is better" but "multi-agent spends more to cover more ground, and is worth it only when the task is broad and parallel."

| Use several agents when | Stay with one agent when |
|---|---|
| the work splits into independent parts (one per dataset, paper, file, subject) | each step depends on the previous one |
| each part needs a lot of reading that the others don't need | the whole job fits comfortably in one context |
| parts can run in parallel and time matters | the budget is tight |
| parts need different tools or permissions | coordination would be most of the work |

### Common wirings

| Pattern | How it works | Example | Frameworks (Track D) |
|---|---|---|---|
| **Orchestrator–workers** | a lead agent plans and delegates; workers return results | deep research, a dataset survey, Claude Code's subagents | Claude Agent SDK subagents, OpenAI Agents SDK agents-as-tools, LangGraph supervisor |
| **Pipeline (sequential)** | fixed stages, each an agent: extract → analyse → write | a methods-section generator | CrewAI sequential process, Google ADK SequentialAgent |
| **Handoff (routing)** | one agent passes the whole conversation to a specialist | a help desk that routes to billing or technical support | OpenAI Agents SDK handoffs, Swarm-style designs |
| **Parallel + merge** | the same task to several agents, results voted or merged | several reviewers of one manuscript | ADK ParallelAgent, LangGraph map-reduce |
| **Debate / critic** | agents argue or one checks another | a verifier that recomputes an answer (C4) | AutoGen group chat, custom loops |

Two design rules hold for all of them, and both come from human teams:

1. **Write the brief.** A sub-agent knows only what you tell it. "Look into ds008895" is a bad brief; "for ds008895 report participants (rows of participants.tsv), and the sampling rate and EEG channel count from the first subject's `_eeg.json`; finish with one RESULT line in this format" is a good one. Vague briefs were the main failure in Anthropic's early multi-agent experiments: workers duplicated each other's work or researched the wrong thing.
2. **Define the return format.** The orchestrator must combine results. A fixed, short format (one line, a small JSON object) keeps its context small and makes the results checkable by code.

### Agents that talk across organisations

Inside one program, "delegating" is a function call. Across teams or vendors you need a protocol. **A2A (Agent2Agent)** defines how an agent publishes an *agent card* (what it can do, how to reach it, how to authenticate) and how other agents send it tasks and receive results, including long-running ones. MCP (Course C5) connects an agent to tools; A2A connects an agent to other agents. Both are open specifications, and many frameworks support both.

## Hands-on · One agent or six?

`code/c6_survey.py` gives the same survey to one agent and to an orchestrator with one sub-agent per dataset: for five OpenNeuro EEG datasets, the number of participants, the sampling rate and the EEG channel count of the first recording, read live from OpenNeuro's public storage. `code/c6_truth.py` computes the right answers from the same files with code only.

```bash
cd code
python c6_truth.py                 # the answers, by code
python c6_survey.py single         # one agent, one context
python c6_survey.py multi          # orchestrator + sub-agents
```

Compare the two runs on four things: correct values out of 15, total tokens, wall-clock time, and the largest context any single model call saw. The last one is where multi-agent designs earn their cost: each sub-agent's context stays small. Then read the orchestrator's final answer against the sub-agents' returns. If it changed a number a sub-agent reported, you have found the "orchestrator improves results" mistake from the table above.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Splitting a sequential task | workers wait for each other or work from stale information | one agent, or a fixed pipeline |
| Vague briefs | duplicated or off-target work | state the goal, scope, sources and return format |
| Free-text returns | the orchestrator's context fills with essays; results can't be checked | one line or a small JSON object per worker |
| The orchestrator "improves" results | it rewrites numbers it never saw evidence for | tell it to copy results unchanged, or merge them in code |
| No budget per worker | one stuck worker burns the run | `max_steps` and a token budget per worker |
| Shared mutable state | two workers write the same file | give each worker its own output; merge afterwards |

## Exercises

1. Pick a task from your own work (for example, checking 20 EEG recordings for bad channels). Which parts are independent? Which pattern from the table fits?
2. Write the brief you would give one worker for that task, including its return format.
3. A single agent needs 40,000 input tokens per step by the end of a long task; an orchestrator with four workers needs about 6,000 per step but makes 2.5 times as many calls. Which is cheaper? What else besides cost would you weigh?

## Read more

- Anthropic, *How we built our multi-agent research system* (engineering blog)
- Anthropic, *Building effective agents*: the orchestrator–workers and parallelisation patterns
- OpenAI Agents SDK documentation: agents as tools, handoffs
- Wu et al., *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation*, arXiv:2308.08155
- Du et al., *Improving Factuality and Reasoning in Language Models through Multiagent Debate*, arXiv:2305.14325
- Cemri et al., *Why Do Multi-Agent LLM Systems Fail?*, arXiv:2503.13657
- A2A protocol: a2a-protocol.org

**Next:** [Course C7 · Browser agents](../../C7-browser-agents/README.md)
