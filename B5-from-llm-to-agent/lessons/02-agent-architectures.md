# Lesson B5.2 · Agent architectures: from workflows to multi-agent systems

## In plain words

Lesson B5.1 built the smallest agent: one model, a few tools, one loop. Real systems
range from fully scripted to fully autonomous. At one end, a **workflow** calls the
model at fixed steps that you designed. At the other, an **agent** decides for itself
which steps to take, and **multi-agent** systems run several agents that divide the
work.

More autonomy is not automatically better. It brings more power and more flexibility,
but also more cost, more variance between runs, and more ways to fail. The most useful
advice in this field, from Anthropic's engineering guide *Building effective agents*
(2024), is to start with the simplest design that works and add autonomy only when a
simpler one fails. This lesson gives you the vocabulary and a way to choose.

## The diagram

![Agent patterns](../figures/agent-patterns.png)

Patterns 1 to 5 are **workflows**: your code decides the control flow and the model
fills in the steps. Patterns 6 and 7 are **agents**: the model decides the control
flow. Every product in Track A is one of these patterns, or a mix of them.

## How it works inside

### 1. The workflow patterns

| Pattern | How it works | Good for | Research example |
|---|---|---|---|
| **Prompt chaining** | fixed sequence of calls, each using the last output, with checks between steps | tasks that split cleanly into stages | extract methods from a PDF → validate the JSON → write a summary row |
| **Routing** | one call classifies the input, and code sends it to a specialised prompt or model | inputs of very different kinds or difficulty | send statistics questions to a strong model, simple lookups to a cheap one |
| **Parallelisation** | independent parts run at the same time (*sectioning*), or the same task several times with a vote (*voting*) | speed, or more reliable judgements | screen 200 abstracts in parallel; three independent votes on "include or exclude" |
| **Orchestrator–workers** | an LLM breaks the task into subtasks *at run time* and hands them to worker calls | tasks whose parts you can't predict | "find everything published on EEG speech tracking in children" |
| **Evaluator–optimiser** | one call writes, another critiques against criteria, and the loop repeats | when clear criteria exist and revision helps | revise a methods section until it covers every COBIDAS-MEEG item |

Workflows are predictable, cheap and easy to test. Most production "AI features" are
workflows, not agents.

### 2. The agent pattern and its variations

An agent is the loop from Lesson B5.1: think, act with a tool, observe the result,
repeat until done. Research has produced several variations:

| Variation | Idea | Reference |
|---|---|---|
| **ReAct** | alternate *Thought → Action → Observation* in the text; the basis of almost all agents | Yao et al., 2022 |
| **Plan-and-execute** | first write a full plan, then execute the steps, re-planning when something fails | Wang et al., 2023 (Plan-and-Solve) |
| **Reflexion** | after a failed attempt, the agent writes a short lesson ("I forgot to re-reference") into memory and tries again | Shinn et al., 2023 |
| **Tree search** | explore several possible action sequences and back up from dead ends | Zhou et al., 2023 (LATS) |
| **Code as action** | the agent writes and runs Python instead of calling one tool at a time | Wang et al., 2024 (CodeAct); Hugging Face smolagents (Lesson D10) |

Current reasoning models (Lesson B4.3) have absorbed much of this into the model itself.
They plan, reflect and backtrack inside their thinking, often between tool calls. Plain
ReAct with a strong reasoning model is now the default design. The variations are still
worth knowing, because they explain behaviour you'll see, and they help when you use
smaller models.

### 3. What an agent is made of

Whatever the pattern, an agent has the same parts. Track C builds each one:

| Part | Question it answers | Lesson |
|---|---|---|
| Model | how capable, fast and expensive is the "brain"? | C1 |
| Instructions (system prompt) | what is the job, what are the rules? | C1 |
| Tools | what can it do in the world? | C2, C5 |
| Loop and stopping rules | when does it act, and when does it stop? | C2 |
| Context and memory | what does it know right now, and what does it remember across sessions? | C3 |
| Planning | how does it break down long tasks? | C4 |
| Guardrails and permissions | what is it *not* allowed to do? | C9 |
| Evaluation and tracing | how do we know it works, and what did it do? | C8, C10 |

### 4. Multi-agent systems

In a multi-agent system, several agents each run their own loop with their own tools
and their own context window. They are coordinated either by a lead agent that sends
out tasks (as in panel 7) or by passing messages to each other. The Agent2Agent
protocol (A2A) standardises that messaging across frameworks (Lesson C5).

The strongest published evidence comes from Anthropic's research feature (2025). A
lead agent plans the research, starts several subagents that search in parallel, each in
a fresh context, and then combines their findings. On Anthropic's internal research
evaluation, this system scored **90% higher** than a single agent using the stronger
model alone. It also used about **15 times** as many tokens as a normal chat. A single
agent uses about 4 times as many. The authors found that token use by itself explained
most of the difference in performance.

When multi-agent helps, and when it doesn't:

| Helps | Hurts |
|---|---|
| the work splits into independent parts (many papers, many datasets) | the parts depend on each other closely, as in most coding |
| each part needs more reading than fits in one context window | agents need to share many small decisions and might contradict each other |
| speed matters, so parallel work is worth paying for | the budget is tight |
| | you need to debug it: more agents means more places to fail |

The engineering team behind the coding agent Devin made the opposite case in a post
titled "Don't build multi-agents" (Cognition, 2025). Their argument was that for tightly
coupled work, subagents miss each other's context and make conflicting choices. Both
positions are right for their own type of task.

### 5. How long can agents work on their own?

METR, a research group that evaluates AI models, measured the length of software tasks
(timed by how long they take skilled humans) that models can finish with 50% reliability
(Kwa et al., 2025). Across models from 2019 to 2025 this length **doubled about every
seven months**. The best models in early 2025 managed tasks that take people about an
hour. The trend may not continue, and software tasks are not research tasks. But it is
the best available measure of how fast autonomy is growing. It is also why the
architecture you choose today should allow for more autonomy tomorrow.

### 6. Choosing an architecture: a decision guide

1. **Can a single, well-written prompt do it?** Then do that. Add retrieval (C3) or a
   tool or two if it needs facts.
2. **Are the steps known in advance?** Use a workflow: chaining, routing or
   parallelisation.
3. **Are the steps unknown, but the task is bounded and checkable?** Use one agent with
   good tools, clear stopping rules and an evaluation set.
4. **Does the work split into large, independent parts?** Consider a lead agent with
   subagents.
5. **At every step, ask what can go wrong and who checks.** For research, a person
   reviews anything that goes into a paper (A7.8).

## Every term in one table

| Term | Meaning |
|---|---|
| Workflow | LLM calls arranged in a fixed control flow written by a developer |
| Agent | a system in which the LLM decides the control flow, usually a tool-using loop |
| Prompt chaining, routing, parallelisation | basic workflow patterns |
| Orchestrator–workers | a planner LLM delegating subtasks it chooses at run time |
| Evaluator–optimiser | a write–critique–revise loop |
| ReAct | Thought / Action / Observation loop |
| Plan-and-execute | plan first, then act, re-planning when needed |
| Reflexion | learning from failed attempts through written self-feedback |
| Subagent | an agent started by another agent for a subtask, with its own context |
| Multi-agent system | several cooperating agents |
| Autonomy | how many decisions the system makes without a human |

## Hands-on

Take one task from your own research, such as "update my literature table every month"
or "check every figure in a draft against the statistics in the text".

1. Draw it as a workflow, using patterns 1–5.
2. Draw it as a single agent: which tools, which stopping rule?
3. Decide which design you would build first, and write two sentences on why.

Keep the drawings. You will build one of them in Track C.

## Common mistakes

- **Building an agent when a workflow would do.** It is slower, more expensive and
  harder to test.
- **Building a multi-agent system to look sophisticated.** Each extra agent is
  another thing that can fail.
- **No stopping rule.** Agents without a maximum number of steps, a budget or clear
  success criteria can loop forever.
- **No human check where it matters.** Autonomy is for drafts and exploration, not for
  sending emails or submitting results unseen.

## Exercises

1. Classify each product from Track A (ChatGPT deep research, Claude Code, Gemini's
   Task mode, Zapier Agents) as one of the seven patterns.
2. A systematic review screens 3,000 abstracts against fixed criteria. Which pattern
   would you use, and why not an agent?
3. Why does giving each subagent its own context window help on research tasks?
4. Name one reason Cognition argues against multi-agent coding, and one reason
   Anthropic's research system benefits from it.
5. If METR's doubling continued, how long a task could agents do in three years,
   starting from one hour? What would make you doubt the extrapolation?

## Read more

1. Schluntz, E. and Zhang, B. (2024). *Building effective agents*. Anthropic.
   [anthropic.com/engineering/building-effective-agents](https://www.anthropic.com/engineering/building-effective-agents).
2. Anthropic (2025). *How we built our multi-agent research system*.
   [anthropic.com/engineering/multi-agent-research-system](https://www.anthropic.com/engineering/multi-agent-research-system).
3. Cognition (2025). *Don't build multi-agents*.
   [cognition.ai/blog/dont-build-multi-agents](https://cognition.ai/blog/dont-build-multi-agents).
4. Yao, S. et al. (2022). ReAct. [arXiv:2210.03629](https://arxiv.org/abs/2210.03629).
5. Shinn, N. et al. (2023). Reflexion: language agents with verbal reinforcement
   learning. [arXiv:2303.11366](https://arxiv.org/abs/2303.11366).
6. Wang, L. et al. (2023). Plan-and-solve prompting. [arXiv:2305.04091](https://arxiv.org/abs/2305.04091).
7. Zhou, A. et al. (2023). Language agent tree search. [arXiv:2310.04406](https://arxiv.org/abs/2310.04406).
8. Wang, X. et al. (2024). Executable code actions elicit better LLM agents (CodeAct).
   [arXiv:2402.01030](https://arxiv.org/abs/2402.01030).
9. Kwa, T. et al. (2025). Measuring AI ability to complete long tasks (METR).
   [arXiv:2503.14499](https://arxiv.org/abs/2503.14499).
10. Wang, L. et al. (2023). A survey on large language model based autonomous agents.
    [arXiv:2308.11432](https://arxiv.org/abs/2308.11432).

Next: [B5 test](../test.md), then Course B6 · Fine-tuning and RL for agents.
