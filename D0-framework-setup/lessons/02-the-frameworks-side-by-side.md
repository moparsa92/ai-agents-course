# D1–D12 · The same agent in every framework, side by side

## In plain words

Every agent framework sells itself with its own vocabulary: graphs, crews, runners, workflows,
signatures. Under the vocabulary, each one runs the loop you built yourself in C2: send the
messages and tool schemas to the model, run the tool calls it asks for, append the results, and
repeat until it answers. This lesson proves that by running **one task, with the same two tools
and the same local model, in eleven frameworks**, and then shows what each framework adds, what
it costs, and when a company would choose it.

The task (from D0): *Which stimulus files are there, and for audio01: how many words does it
have and what is its speech rate in words per minute?* The right answer is 581 words and 196.35
words per minute. The model is Qwen3-4B-Instruct served by `llm_server.py`, greedy decoding.

## The result

| Framework (lesson folder) | Correct | Model calls | Input tokens | Notes |
|---|---|---|---|---|
| LangChain + LangGraph (D1) | yes | 3 | 1,128 | explicit graph; prints itself as a Mermaid diagram |
| CrewAI (D2) | yes, both agents | 3 (2 analyst, 1 writer) | 1,083 | the analyst called both tools in one step |
| Microsoft Agent Framework (D3) | yes | 3 | 1,212 | plain functions as tools; usage reported by the framework |
| OpenAI Agents SDK (D4) | yes | 3 | 1,269 | tracing switched off, otherwise it uploads to OpenAI |
| Claude Agent SDK (D5) | not run | – | – | needs Claude Code and an Anthropic account; see below |
| Google ADK (D6) | yes | 3 | 1,242 | through LiteLLM; 6 events stored in the session |
| LlamaIndex (D8) | yes | 3 | 1,269 | `FunctionAgent` workflow, events streamed |
| PydanticAI (D9) | yes | 4 | 2,389 | typed output; one retry after invalid JSON |
| smolagents, ToolCallingAgent (D10) | yes | 3 | 4,278 | long built-in system prompt; final answer is itself a tool |
| DSPy ReAct (D11) | yes, after one fix | 3 | 3,731 | needed `model_type="chat"`; DSPy writes its own prompt |
| AWS Strands (D12) | yes | 3 | 1,131 | Bedrock by default; here an OpenAI-compatible server |

Token counts come from the server's log, so they count exactly what each framework sent. Times are
not in the table on purpose: the first three runs shared the CPU with another job, so their wall
times (170–250 s) are not comparable with the later ones (25–40 s). On an API model, all of them
finish in a few seconds.

![Tokens per framework](../figures/framework-tokens.png)

Three things to take from this table.

1. **On a simple task, the framework does not change the answer.** Ten out of ten frameworks that ran
   got it right, with the same three-call pattern (list, measure, answer). The C2 loop is the
   whole story at this level.
2. **The framework changes what the model reads.** smolagents sent almost four times the tokens of
   LangGraph for the same work, because of its long built-in instructions and examples. DSPy and
   PydanticAI add structure instructions. On an API this is cost; on a small local model it is also
   time and the risk of pushing the task out of the model's attention.
3. **Defaults break things.** DSPy's current default for `openai/...` models is OpenAI's newer
   Responses API, which a local server (and many other OpenAI-compatible servers) does not have: the
   first run failed with HTTP 404 before any model call. One argument fixed it. In D0 you saw the
   same with LangGraph, whose tool node did not return tool errors to the model until
   `handle_tool_errors=True` was set. Read the defaults.

## Each framework in one screen

Every script is 30 to 65 lines and lives in its own folder (`D*/code/`). Below is what is different
in each; everything else is the same loop.

### D1 · LangChain and LangGraph

```python
graph = StateGraph(MessagesState)
graph.add_node("model", call_model)
graph.add_node("tools", ToolNode(tools, handle_tool_errors=True))
graph.add_edge(START, "model")
graph.add_conditional_edges("model", tools_condition)   # tools if there are tool calls, else END
graph.add_edge("tools", "model")
```

The loop is drawn as a **graph** with **state** (here the message list). That is LangGraph's point:
once the loop is a graph you can add branches, human approval nodes, parallel nodes and a
**checkpointer** that saves the state after every step, so a run can pause for days and resume.
LangChain supplies the model and tool wrappers; LangSmith (hosted) traces and evaluates runs.
Choose it for long-running, stateful agents with explicit control flow. It is the most common
framework in job descriptions.

### D2 · CrewAI

An agent is a **role, goal and backstory**; a **task** has an expected output and an owner; a
**crew** runs tasks in order (sequential) or under a manager (hierarchical). Here an analyst measured
and a writer turned the numbers into one methods sentence, and both were checked. Under the names,
the role, goal and backstory become the system prompt, and the crew passes each task's output as text
to the next (C6). Choose it for quick multi-agent prototypes that read like a team chart. Telemetry is
on by default; the script turns it off.

### D3 · Microsoft Agent Framework

The successor of Semantic Kernel and AutoGen. A **chat client** per provider (OpenAI, Azure OpenAI,
Microsoft Foundry, Anthropic, Ollama), an `Agent` with instructions and plain typed functions as tools,
and `agent.run()`. Graph **workflows** handle multi-agent patterns (sequential, concurrent, handoff,
group chat). Python and .NET. Choose it in Microsoft and Azure shops; it deploys naturally to Foundry
(E2).

### D4 · OpenAI Agents SDK

`Agent(instructions, tools, model)`, `Runner.run()`, and three extra ideas: **handoffs** (one agent
transfers the conversation to another), **guardrails** (checks that run on input and output in
parallel with the agent) and **sessions**. Tracing is on by default and uploads to OpenAI; the script
disables it, which matters for research data. Works with any model through
`OpenAIChatCompletionsModel` or LiteLLM.

### D5 · Claude Agent SDK

This is Claude Code as a library: the same loop, context compaction, permissions, hooks and
subagents. Custom tools are served by an **in-process MCP server**:

```python
server = create_sdk_mcp_server("speech", tools=[list_stimuli, word_stats])
options = ClaudeAgentOptions(tools=[], mcp_servers={"speech": server},
                             allowed_tools=["mcp__speech__list_stimuli", "mcp__speech__word_stats"], max_turns=8)
```

`tools=[]` removes the built-in shell and file tools, so the agent can only call your two tools. It
needs the Claude Code CLI and an Anthropic sign-in or API key, and it only runs Claude models, so it
was not run against the local model. Choose it when you want a coding or file-working agent with
Claude Code's harness inside your own program.

### D6 · Google Agent Development Kit (ADK)

`LlmAgent(instruction, tools, model)`, run by a `Runner` that yields **events**; sessions, state and a
memory service are first-class. Gemini by default; other models through `LiteLlm`. ADK has
multi-agent building blocks (`SequentialAgent`, `ParallelAgent`, `LoopAgent`), a local web UI
(`adk web`) and deploys to Google's agent platform (E3). It also implements A2A (E4).

### D7 · n8n

The visual version, covered in A5: an AI Agent node with a chat model node and tool nodes. Choose it
when the agent is one step in a business workflow with many app integrations.

### D8 · LlamaIndex

Started as the retrieval framework (C3) and is still the strongest there: loaders, indexes, query
engines. Agents are **workflows** (`FunctionAgent`, `ReActAgent`, `AgentWorkflow`) that stream typed
events. Choose it when the agent's main job is answering from your documents.

### D9 · PydanticAI

From the Pydantic team. The distinctive part is **typed output**: you declare a Pydantic model and the
run returns a validated object, not text.

```python
class StimulusAnswer(BaseModel):
    stimuli: list[str]
    words: int
    words_per_minute: float
```

The trace shows it working: the model first wrote `["audio01.TextGrid"], 581, 196.35`, validation
failed ("trailing characters"), PydanticAI sent the error back, and the second try called the output
tool with a proper object. That is one extra call, and in exchange code downstream never parses
free text. Choose it when agent output feeds other code.

### D10 · smolagents

Hugging Face's small library, with two agent styles. `ToolCallingAgent` (run here) uses JSON tool
calls like everyone else. `CodeAgent` lets the model write **Python code as its action**, calling
tools as functions, looping and combining results in one step (CodeAct). That is powerful and needs
a sandbox: smolagents restricts imports locally, or runs code remotely. Its long default prompt is why
it used the most tokens here.

### D11 · DSPy

DSPy treats prompts as something to compile. You declare a **signature** (typed inputs and outputs)
and a **module** (`Predict`, `ChainOfThought`, `ReAct`), and DSPy writes the prompt; the script prints
it (`dspy.inspect_history`). An **optimizer** can then rewrite instructions and pick examples to raise
a metric on your training set, which requires an evaluation set first (C8). Choose it when you have a
metric and want the prompt tuned for you rather than by hand.

### D12 · AWS Strands Agents

AWS's open-source SDK: `Agent(model, system_prompt, tools)` and call it. Bedrock by default, and also
Anthropic, OpenAI-compatible servers, Ollama and LiteLLM. Agents deploy to Amazon Bedrock AgentCore
(E1). It sent the fewest tokens of all after LangGraph and CrewAI.

## How to choose

| If you need | Look first at |
|---|---|
| Long-running, stateful agents, human approval mid-run, explicit control | LangGraph |
| Answering from your own documents | LlamaIndex |
| Agent output that other code consumes | PydanticAI |
| A multi-agent team you can sketch as roles | CrewAI, or LangGraph for more control |
| Your company is on Azure, Google Cloud or AWS | Microsoft Agent Framework, Google ADK, Strands, deployed with E2, E3, E1 |
| A coding or file-working agent with Claude | Claude Agent SDK |
| Prompts tuned against a metric | DSPy |
| Smallest dependency, or code-as-action | smolagents |
| Non-programmers maintaining it | n8n |

And the rule from D0 still holds: write the first version without a framework, so you know what you
need, then pick the framework for what it adds.

## What job ads ask for

Agent-engineering postings tend to name the same tools: LangChain/LangGraph, the
cloud SDKs (Bedrock/AgentCore, Azure AI Foundry with Semantic Kernel or Agent Framework, Vertex AI
with ADK), the OpenAI Agents SDK, LlamaIndex for RAG, CrewAI, and MCP as the tool standard. The
skills behind them are the ones this course taught without a framework: tool design, evaluation,
tracing and safety. Being able to say "I built the same agent in LangGraph, ADK and Strands, and here
is what each added" is a strong answer in an interview.

## Hands-on

```bash
python D0-framework-setup/code/llm_server.py --port 8001 --max-new-tokens 2000   # one terminal
cd D1-langchain-langgraph/code && python d1_langgraph_agent.py                    # and so on for each
```

Each folder has a `run_output.txt` from my run. To use an API model instead, set `LLM_BASE_URL`,
`LLM_API_KEY` and `LLM_MODEL`; every script reads them from `common.py`.

## Exercises

1. Pick two frameworks and make `word_stats` raise an error for the first call. Which framework sends
   the error back to the model, and which stops?
2. Run `d10_smolagents.py code`. How many steps does the CodeAgent need, and what code did it write?
3. Open `http://127.0.0.1:8001/debug/last` after the smolagents and LangGraph runs and compare the
   system prompts. What does smolagents add?
4. Change the task to a harder one (all stimuli, average speech rate). Which frameworks still get it
   right with the 4B model?

## Read more

- Each framework's own quick-start: LangGraph, CrewAI, Microsoft Agent Framework, OpenAI Agents SDK,
  Claude Agent SDK, Google ADK, LlamaIndex, PydanticAI, smolagents, DSPy, Strands Agents.
- Wang and colleagues. Executable code actions elicit better LLM agents (CodeAct). ICML 2024.
- Khattab and colleagues. DSPy: compiling declarative language model calls into self-improving
  pipelines. ICLR 2024.

**Next:** [Track E · E1 Agents on AWS](../../E1-aws-bedrock-agentcore/lessons/01-agents-on-aws.md)
