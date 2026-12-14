# Course A5 · Agent workflows: connecting several agents to do one task

One agent answers a question. Several agents, connected well, run a whole piece of work: they
search, read, extract, check each other, analyse, write, and stop for your approval before
anything leaves the lab. This course is about the connecting: the patterns, the platforms
that draw them without code, the frameworks that build them in code, the protocols that join
agents across programs and companies, and one complete workflow you can run on your own
computer and inspect step by step.

![Seven ways to connect agents](figures/patterns.png)

| Lesson | What you learn |
|---|---|
| [A5.1 What an agent workflow is](lessons/01-what-an-agent-workflow-is.md) | the brief, the payload and the return format; workflow versus agent; state; why checks between steps matter |
| [A5.2 The seven patterns](lessons/02-the-seven-patterns.md) | chain, routing, parallel, orchestrator-workers, evaluator-optimizer, handoff, human in the loop: each with a diagram, code, costs and failure modes |
| [A5.3 No-code workflows](lessons/03-no-code-workflows.md) | Zapier, Make, n8n and Microsoft Copilot Studio: their agent steps, how agents call agents, billing, and which to use with research data |
| [A5.4 Workflows in code](lessons/04-workflows-in-code-frameworks.md) | where each pattern lives in LangGraph, CrewAI, OpenAI Agents SDK, Google ADK, Microsoft Agent Framework, Claude Agent SDK, Strands and others; a graph that pauses for a person; handoff versus agent as tool |
| [A5.5 Connecting agents across programs](lessons/05-connecting-agents-across-programs.md) | files, command lines, webhooks, queues, MCP and A2A; retries, idempotency, budgets, tracing and trust |
| [A5.6 The worked example](lessons/06-worked-example-literature-pipeline.md) | a literature workflow with five model agents, four code steps and you: from a research question to a checked paragraph, with every hand-over saved, run twice to show how a failing step is found and fixed |
| [Test](test.md) | twelve questions with an answer key |

## Run the worked example

```bash
cd code
python ../../D0-framework-setup/code/llm_server.py &      # a local model, no API key (Course D0)
python paper_pipeline.py --yes                             # or leave out --yes to approve the paper list yourself
```

The outputs land in `code/out/`: one JSON file per step, `report.md`, `table.csv`,
`sample_sizes.png` and `trace.jsonl` (every model call, with its input, output and time).

| File | What it is |
|---|---|
| `code/workflow.py` | the seven patterns in about 150 lines of plain Python |
| `code/paper_pipeline.py` | the worked example |
| `code/a5_langgraph_review_loop.py` | the writer and reviewer as a LangGraph graph that pauses for approval |
| `code/a5_handoffs_openai_agents.py` | handoffs and agents as tools with the OpenAI Agents SDK |
| `code/n8n/a5_paper_digest.json` | the same idea as an importable n8n workflow with two AI Agent nodes and a code checker; `run_output.txt` is a real run |
| `code/out_run1/`, `code/out/` | the outputs of the first run and of the corrected run |

**Before:** [Course A4 · Browser and computer agents](../A4-browser-and-computer-agents/README.md).
**Next:** [Course A6 · Which tool for which job](../A6-which-tool-for-which-job/README.md)
**Inside the machine:** Course C6 builds multi-agent systems on the C2 harness; Course C5 and
Course E4 build MCP and A2A servers; Track D teaches each framework on one shared task.
