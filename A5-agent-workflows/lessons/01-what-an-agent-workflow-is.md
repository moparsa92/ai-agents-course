# A5.1 What an agent workflow is

## In plain words

One agent is a model in a loop with tools (Course A1 showed the loop, Course C2 builds it).
An **agent workflow** is several of those, or several plain model calls, connected so that
together they finish one job: one agent searches, another reads, a third checks the second,
a fourth writes, and a person approves the result before it leaves the building.

You already know the idea from a lab. Nobody expects one person to recruit participants,
run the EEG, clean the data, fit the models, write the paper and review it. The work is
split, each person gets a clear brief, results are handed over in an agreed form, and
somebody checks before anything is submitted. Agent workflows are the same thing with
models in some of the seats. Most of what makes them work or fail is the same too: the
quality of the brief, the form of the hand-over, and who checks what.

![Seven ways to connect agents](../figures/patterns.png)

## How it works inside

### The three things that pass between agents

Whatever tool you use, Zapier or LangGraph or a Python script, every connection between
two agents carries three things. Learn to see them and every framework looks familiar.

| What | In a lab | In an agent workflow | What goes wrong if it is vague |
|---|---|---|---|
| **The brief** | "Clean subject 7, notch at 60 Hz, reject channels above 100 µV" | the receiving agent's system prompt plus the message it gets | the agent does something reasonable but different from what you needed |
| **The payload** | the cleaned `.fif` file | the data handed over: text, JSON, a file path, a table | the next agent reads too much (slow, expensive, distracted) or too little (it guesses) |
| **The return format** | "send me the bad-channel list" | a fixed shape: one word, one JSON object, one file | the next step cannot use it, or code cannot check it |

A model has no memory of the other agents. It knows **only** what is in its own context
window for that call: its brief, the message, and whatever tool results it gathers. So a
"team" of agents is really a set of separate conversations, and the workflow is the code
or the platform that copies information from one conversation into the next. That copying
is where you have the most control, and where most bugs live.

### Workflow or agent: who decides the next step?

Anthropic's engineering guide *Building effective agents* draws a line that the rest of
the field has adopted:

- In a **workflow**, your code (or your no-code canvas) decides the order of steps. Models
  fill in each step. Branches exist, but you drew them.
- In an **agent**, the model decides the next step at run time: which tool, which
  sub-agent, when to stop.

Most real systems mix the two: a fixed pipeline in which one step is an agent with
freedom inside a fence. The practical rule from the same guide: **start with the simplest
thing that works and add autonomy only when it pays for itself**. A fixed chain is cheap,
fast, testable, and fails in predictable places. An open-ended agent can handle the cases
you did not foresee, at the cost of more tokens, more time and harder testing.

| | Workflow (code decides) | Agent (model decides) |
|---|---|---|
| Good for | jobs you can describe as steps | jobs where the steps depend on what is found |
| Cost and time | known in advance | varies from run to run |
| Testing | each step on its own, like any function | whole-run evaluation (Course C8) |
| Failure | a step fails, you see which | the agent wanders, loops, or stops early |
| Example | every Monday: search new papers, summarise, email | "find out why this dataset's sampling rate differs" |

### Where the connecting happens

There are four places you can connect agents, from the least to the most technical. This
course covers all four, and they are not rivals: a lab might use all of them.

| Level | What you use | Who it is for | Lesson |
|---|---|---|---|
| Inside one product | Claude Projects and subagents, ChatGPT and Gemini with connected apps, Copilot cloud agent | anyone | A1 to A4 |
| No-code platforms | **Zapier**, **Make**, **n8n**, Microsoft **Power Automate** and **Copilot Studio** | anyone who can draw a flowchart | A5.3 |
| Code frameworks | LangGraph, CrewAI, OpenAI Agents SDK, Google ADK, Microsoft Agent Framework, Claude Agent SDK, Strands, LlamaIndex, Pydantic AI, smolagents | people who write Python | A5.4, Track D |
| Protocols between systems | **MCP** for tools, **A2A** for other agents, plus plain HTTP, queues and files | teams connecting agents across programs, companies and clouds | A5.5, C5, E4 |

### State: the notebook the workflow keeps

Every workflow carries some **state** from step to step: the question, the papers found,
the extractions, the draft, how many review rounds have run. Frameworks give it different
names (LangGraph calls it *state*, CrewAI *task outputs*, n8n *items*, Zapier *data from
previous steps*), but it is always the same idea, and three design choices matter:

1. **Keep it explicit.** Write each step's output to a named field or file. In the worked
   example (A5.6) every hand-over is a JSON file you can open: `2_papers.json`,
   `5_extractions.json`, `7_facts.json`.
2. **Give each agent only the part it needs.** The writer in A5.6 sees the checked facts
   and nothing else, not the abstracts and not the rejected extractions. Less context means
   fewer invented details (Course C3 explains why long, noisy context hurts).
3. **Save it as you go** (frameworks call this *checkpointing*). A run that dies at step 8
   should restart at step 8, not at step 1, and a person reviewing the result should be able
   to see what every step received and returned.

### Checks between steps

A chain of agents multiplies errors. If each of five steps is right 95% of the time and
the errors are independent, the whole chain is right about 0.95⁵ ≈ 77% of the time. Two
habits fix most of this:

- **Check with code wherever you can.** Is the quote really in the abstract? Is every
  number in the paragraph in the table? Does the JSON have the required keys? Code cannot
  be persuaded, and it costs nothing.
- **Check with a second model where code cannot judge**: tone, overclaiming, a missing
  caveat. Give the checker a different brief from the writer ("list every unsupported
  claim"), and never let it rewrite the work itself; it sends feedback, the writer fixes.

## Hands-on

No code yet. Take one task from your own work that takes you more than an hour each time,
for example "screen this week's new papers on speech tracking and tell me which matter".
On paper:

1. Split it into steps a new research assistant could do without asking you questions.
2. For each step write the brief in two sentences, what it receives, and exactly what it
   hands back.
3. Mark each step **code** (a fixed rule could do it), **model** (it needs reading or
   writing) or **person** (it needs your judgement or carries risk).
4. Mark where a check belongs, and whether code or a model does the checking.

Keep the sheet. In A5.3 you build it without code, and in A5.6 you see the same design
built in Python.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Starting with a multi-agent framework | weeks of plumbing for a job a single prompt or a fixed chain could do | one prompt, then a chain, then an agent, and stop at the first that works |
| "The agents will figure it out" | each agent fills gaps with guesses | write the brief, the payload and the return format for every connection |
| Passing everything to everyone | long contexts, cost, invented details | each agent gets only what its step needs |
| No checks between steps | errors multiply down the chain | code checks wherever possible, a model checker where not |
| No record of the hand-overs | you cannot tell which agent caused a wrong number | save each step's input and output (a trace) |

## Exercises

1. Explain the difference between a workflow and an agent to a colleague in two sentences,
   using an example from your own lab.
2. Five steps are each right 90% of the time. Roughly how often is the whole chain right?
   What does that tell you about where to put checks?
3. Name the three things that pass across every connection between agents, and give an
   example of each from a literature-review workflow.

## Read more

- Anthropic, *Building effective agents*: the workflow-versus-agent distinction and the
  patterns used in A5.2.
- Anthropic, *How we built our multi-agent research system*: briefs, return formats and
  token cost in a production system.
- Course C6 (multi-agent systems from the inside) and Course C8 (evaluating agents).

**Next:** [A5.2 The seven patterns](02-the-seven-patterns.md)
