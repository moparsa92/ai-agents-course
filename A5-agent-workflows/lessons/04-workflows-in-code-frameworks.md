# A5.4 Agent workflows in code: the frameworks side by side

## In plain words

When a workflow outgrows a no-code canvas (you need loops, real tests, version control, your
own data, or a model running on your own machine), you write it in code. You can do that in
plain Python, as A5.6 does with about 150 lines in `workflow.py`. Or you can use a
framework, which gives you the same seven patterns ready-made, plus saving state, tracing,
streaming and deployment.

This lesson is a map: for each pattern, what each major framework calls it. Then two
runnable programs show the two ideas that are hardest to understand from documentation
alone: a **graph that pauses for a person and resumes** (LangGraph) and **handoff versus
agent-as-tool** (OpenAI Agents SDK). Track D teaches every framework in depth on one shared
task; come back to this table when you want to know where a pattern lives.

## How it works inside

### The map

| Pattern (A5.2) | LangGraph | CrewAI | OpenAI Agents SDK | Google ADK | Microsoft Agent Framework | Claude Agent SDK | AWS Strands |
|---|---|---|---|---|---|---|---|
| Chain | nodes joined by `add_edge` | `Process.sequential`; Flows with `@start` and `@listen` | call `Runner.run` for each agent in turn | `SequentialAgent` | sequential orchestration; `WorkflowBuilder` edges | one `query()` per step, in your code | Graph; Workflow |
| Routing | `add_conditional_edges` | Flows `@router` | a triage agent with handoffs | an LLM agent with `sub_agents` (it transfers) | edges with conditions; switch-case | your code, or a prompt-based subagent choice | Graph with conditional edges |
| Parallel | `Send` (map-reduce) | `async_execution` tasks | `asyncio.gather` over runs | `ParallelAgent` | concurrent orchestration; fan-out and fan-in edges | several subagents at once | Graph branches; Swarm |
| Orchestrator-workers | supervisor graph (`langgraph-supervisor`) | `Process.hierarchical` with a manager | agents as tools (`agent.as_tool`) | `AgentTool`; an LLM agent with sub-agents | Magentic orchestration | subagents (the `agents` option) | agents as tools |
| Evaluator-optimizer | a cycle in the graph | a task with a guardrail, or a Flow loop | output guardrails; your loop | `LoopAgent` | a loop edge in a workflow | your loop | a Graph cycle |
| Handoff | `langgraph-swarm`; `Command(goto=...)` | delegation (`allow_delegation=True`) | `handoffs=[...]` | `transfer_to_agent` | handoff orchestration | (not a built-in; a subagent returns to the caller) | Swarm; `handoff_to_user` |
| Human in the loop | `interrupt()` plus a checkpointer | `human_input=True` on a task | tool approval; your code between runs | tool confirmation | tool approval and request-info | permission modes and hooks (`canUseTool`) | `handoff_to_user`; interrupts |
| Saved state | checkpointers (memory, SQLite, Postgres) | Flow state, memory | sessions | session services | checkpoints | sessions (resume by ID) | `SessionManager` (files, S3) |

Three more frameworks you will see in job adverts:

- **LlamaIndex** has event-driven **Workflows** (steps that emit and receive events) and an
  `AgentWorkflow` in which agents hand off to the ones listed in `can_handoff_to`.
- **Pydantic AI** does delegation by calling one agent inside another agent's tool, and
  offers `pydantic-graph` for explicit graphs.
- **smolagents** (Hugging Face) lets a `CodeAgent` manage other agents passed as
  `managed_agents`.

And a little history, because interviewers ask: **AutoGen** (Microsoft Research) made
multi-agent conversation popular, and **Semantic Kernel** was Microsoft's enterprise SDK;
both lines continue in **Microsoft Agent Framework**. OpenAI's experimental **Swarm** became
the **Agents SDK**. LangChain's agent executor gave way to **LangGraph** graphs.

### Example 1: a graph that pauses for a person (LangGraph)

[`code/a5_langgraph_review_loop.py`](../code/a5_langgraph_review_loop.py) rebuilds the
writer and reviewer of A5.6 as a graph, using the same briefs and the same code checks:

```
START -> write -> review --(problems and round < 3)--> write
                     \----(ok, or round 3)----------> approve (pauses) -> END
```

The parts that matter:

```python
class State(TypedDict):          # what every node can read and update
    question: str
    draft: str
    problems: list[str]
    rounds: int
    approved: bool

g.add_conditional_edges("review", after_review, {"write": "write", "approve": "approve"})

def approve(state):
    answer = interrupt({"draft": state["draft"], "open_problems": state["problems"]})
    return {"approved": answer == "yes"}

graph = g.compile(checkpointer=InMemorySaver())
result = graph.invoke({...}, {"configurable": {"thread_id": "review-1"}})   # runs until interrupt()
final = graph.invoke(Command(resume="yes"), cfg)                           # continues from the saved state
```

How the pause works: `interrupt()` stops the run and the checkpointer saves the state under
the `thread_id`. Nothing is waiting in memory. With a database checkpointer instead of
`InMemorySaver`, you could resume tomorrow from another program, which is exactly what you
want when the person approving is a PI who answers email once a day.

What happened when we ran it on the local model:

The writer's first paragraph passed both the code checks and the reviewer (`round 1: 0
problem(s)`), so the graph went straight to `approve` and paused. The printed state showed
the draft and "Open problems: none"; resuming with `Command(resume="yes")` finished the run
with `approved: True | rounds: 1`. The whole run took about two minutes on four CPU
cores. The full output is in `code/out/langgraph_output.txt`, and `code/out/a5_graph.mmd` is
the graph as LangGraph itself draws it (paste it into any Mermaid viewer): solid arrows are
fixed edges, dotted arrows are the two possible exits of the conditional edge.

Read the accepted paragraph critically, though. Its last sentence says the majority of
studies focused on "speech envelope reconstruction or neural tracking in natural or noisy
speech conditions". That is a fair summary of the `stimulus` fields, but it is an
interpretation, not a number, so neither the code check nor a reviewer briefed to look for
unsupported numbers stopped it. A checker only checks what its brief names.

### Example 2: handoff versus agent as tool (OpenAI Agents SDK)

[`code/a5_handoffs_openai_agents.py`](../code/a5_handoffs_openai_agents.py) builds a lab
help desk:

```python
units_checker = Agent(name="units_checker", ...)
data_steward  = Agent(name="data_steward", handoff_description="Questions about where data is stored, BIDS, sharing and consent.", ...)
stats_helper  = Agent(name="stats_helper", ..., tools=[units_checker.as_tool(tool_name="units_checker", tool_description="...")])
triage        = Agent(name="triage", handoffs=[data_steward, stats_helper], instructions="... Do not answer yourself ...")
result = await Runner.run(triage, question, max_turns=6)
print(result.last_agent.name, result.final_output)
```

- A **handoff** appears to the triage model as a tool called `transfer_to_data_steward`
  (the SDK makes one per handoff, described by `handoff_description`). Calling it moves the
  conversation to that agent, which then answers. `result.last_agent` tells you who
  finished.
- **`as_tool`** turns `units_checker` into an ordinary tool. `stats_helper` calls it, gets
  one sentence back, and carries on; control never leaves `stats_helper`.

What happened when we ran it:

Both questions reached the right specialist. The output (in
`code/out/handoffs_output.txt`) lists the items of each run, which show the mechanism:

```
answered by: data_steward
    HandoffCallItem triage
    HandoffOutputItem triage
    MessageOutputItem data_steward
```

Triage called the handoff tool; the SDK switched agents; `data_steward` wrote the answer.
The second question went to `stats_helper` in the same way. Routing worked. The content of
the second answer did not: the local model expanded TRF as "time-resolved filtering" (it is
the temporal response function) and talked about the frequency domain, and it never called
the `units_checker` tool its instructions told it to call first. Two lessons. A correct
handoff says nothing about a correct answer, so test the specialists' answers as well as
the routing. And "call this tool first" in a prompt is a request, not a guarantee; if a step
must happen, make it a step in code (a chain), not a sentence in a brief.

### Which framework?

| If you... | Start with |
|---|---|
| want to see and test every step, with pauses and resumes | LangGraph |
| think in roles ("a researcher, a reviewer, a writer") and want little code | CrewAI |
| build a chat-facing assistant with specialists | OpenAI Agents SDK, or Google ADK |
| work in a Microsoft (Azure, Teams, .NET) environment | Microsoft Agent Framework |
| need agents that read and edit files and run commands | Claude Agent SDK |
| deploy on AWS | Strands (with Bedrock AgentCore, Course E1) |
| mostly retrieve from documents | LlamaIndex |
| want typed, validated outputs everywhere | Pydantic AI |

Whatever you choose, the design work is the same as in A5.1: the brief, the payload, the
return format, the checks and the gates. A framework cannot write those for you.

## Hands-on

```bash
cd A5-agent-workflows/code
python ../../D0-framework-setup/code/llm_server.py &
pip install langgraph langchain-openai openai-agents      # or one virtual environment each, as in D0
python paper_pipeline.py --yes                              # makes out/7_facts.json, which example 1 reads
python a5_langgraph_review_loop.py
python a5_handoffs_openai_agents.py
```

Then: in example 1, replace `InMemorySaver` with `SqliteSaver` (package
`langgraph-checkpoint-sqlite`), stop the program at the pause, and resume it from a second
script with the same `thread_id`.

## Common mistakes

| Mistake | Better |
|---|---|
| Choosing a framework before the design | design on paper (A5.1), then pick the framework that has your patterns |
| Handoff where you needed a result back | `as_tool` (or a subagent) when the caller must continue |
| `interrupt()` without a checkpointer | it has nowhere to save the state; compile with one |
| Leaving vendor tracing on with private data | the OpenAI Agents SDK sends traces to OpenAI by default; turn it off or point it at your own tracer |
| Trusting that a small model will hand off correctly | check `last_agent` in tests; give triage a clear rule per specialist |

## Exercises

1. Fill in one empty-looking cell of the map from the framework's documentation, and note
   the exact class or function name.
2. Change example 2 so that `data_steward` can hand back to `triage` when a question is
   not about data. What stops the two from handing the question back and forth forever?
3. Rewrite the evaluator loop of example 1 in Google ADK with a `LoopAgent`. Which part of
   your code decides when the loop stops?

## Read more

- LangGraph docs: *Graph API*, *Human-in-the-loop*, *Persistence*.
- OpenAI Agents SDK docs: *Handoffs*, *Tools* (agents as tools), *Tracing*.
- Google ADK docs: *Multi-agent systems*, *Workflow agents*.
- Microsoft Agent Framework docs: *Workflows*, *Orchestrations*.
- Track D (D1 to D12) for each framework on the shared task.

**Next:** [A5.5 Connecting agents across programs, teams and clouds](05-connecting-agents-across-programs.md)
