# D0 One task, twelve frameworks: how to read any agent framework

## In plain words

An agent framework is a library that writes the C2 loop for you, plus things around it: tool schemas, memory, tracing, multi-agent wiring, deployment. There are dozens, they change every few months, and job postings name them by brand. The good news: after Track C you already know what every one of them does inside. Each framework is a different set of names for the same seven parts.

Track D teaches twelve of them the same way. **Every framework solves the same task, with the same two tools, against the same model**, so the only thing that changes between lessons is the framework. You will see where each one puts the loop, the tools, the state and the limits, and how much code each needs.

![The same seven parts in every framework](../figures/framework-map.png)

## How it works inside

### The seven parts, and their names in each framework

| C2 part | LangGraph | CrewAI | MS Agent Framework | OpenAI Agents SDK | Claude Agent SDK | Google ADK |
|---|---|---|---|---|---|---|
| Model backend | `ChatOpenAI` etc. | `LLM` (LiteLLM inside) | chat client per provider | `Model` / `OpenAIChatCompletionsModel` | Claude Code CLI | `model=` string or `LiteLlm` |
| System prompt | `SystemMessage` | role + goal + backstory | `instructions` | `instructions` | `system_prompt` | `instruction` |
| Tool from a function | `@tool` | `@tool` | plain function | `@function_tool` | `@tool` + in-process MCP server | plain function |
| The loop | graph: model node ⇄ tool node | agent executor per task | `agent.run()` | `Runner.run()` | Claude Code's loop | `Runner` + events |
| Step limit | `recursion_limit` | `max_iter` | `max_iterations` | `max_turns` | `max_turns` | `max_llm_calls` |
| State / memory | graph state + checkpointer | task outputs, memory options | sessions, threads | sessions | session files, compaction | sessions, state, memory service |
| Trace | LangSmith, callbacks | event listeners | OpenTelemetry | built-in tracing | message stream, hooks | events, OpenTelemetry |

| C2 part | n8n | LlamaIndex | PydanticAI | smolagents | DSPy | Strands |
|---|---|---|---|---|---|---|
| Model backend | "Chat Model" node | `OpenAILike` etc. | `OpenAIChatModel` + provider | `OpenAIServerModel` | `dspy.LM` (LiteLLM) | `OpenAIModel`, `BedrockModel` |
| System prompt | node field | `system_prompt` | `instructions` | `instructions` | signature docstring | `system_prompt` |
| Tool from a function | "Tool" nodes, Code node | `FunctionTool` | plain function | `@tool` | plain function | `@tool` |
| The loop | "AI Agent" node | `FunctionAgent` workflow | `agent.run()` | `ToolCallingAgent` / `CodeAgent` | `dspy.ReAct` | `agent(...)` event loop |
| Step limit | max iterations field | `max_iterations` | `UsageLimits` | `max_steps` | `max_iters` | event-loop limits |
| State / memory | memory nodes | `Context`, memory | message history | `agent.memory` | none by default | `agent.messages`, session managers |
| Trace | execution log in the editor | event stream | Logfire / OpenTelemetry | logs, OpenTelemetry | `inspect_history` | OpenTelemetry |

Learn to fill this table for any new framework in ten minutes, by reading its quick-start, and you will never be lost in a new one.

### The model: one local server that speaks "OpenAI"

Most frameworks can talk to any server that implements OpenAI's **Chat Completions** HTTP format: `POST /v1/chat/completions` with a list of messages and a list of tool schemas, returning a message that may contain `tool_calls`. Ollama, vLLM, LM Studio, llama.cpp, and most model providers offer such an endpoint. So the whole track runs on one small file, `llm_server.py`, that serves Qwen3-4B-Instruct on your own computer in that format:

```bash
python D0-framework-setup/code/llm_server.py          # http://127.0.0.1:8001/v1, model name "local"
```

Every lesson reads three environment variables, so you can switch to any provider without changing code:

```bash
export LLM_BASE_URL=http://127.0.0.1:8001/v1   LLM_API_KEY=local   LLM_MODEL=local      # default
export LLM_BASE_URL=https://api.openai.com/v1  LLM_API_KEY=$OPENAI_API_KEY  LLM_MODEL=<an OpenAI model>
```

The server shows you what crosses the wire. `GET /debug/last` returns the exact prompt text the model received for the last request: the tool schemas rendered into the chat template, the history, the role markers. That is the text B5 explained; every framework produces it, and none of them shows it to you by default.

The exception is the Claude Agent SDK (D5), which runs Claude models only, through Anthropic's API or Claude on AWS, Google Cloud or Microsoft Foundry.

### The common task

```
Which stimulus files are there, and for audio01: how many words does it have and
what is its speech rate in words per minute?
```

Two tools, from `common.py`: `list_stimuli()` and `word_stats(stimulus)`. The correct answer contains 581 words and 196.35 words per minute, checked by `common.check()`. The task is deliberately small: the goal is to see the framework, not to stress the model. Some frameworks still fail it with a 4-billion-parameter model, and the reasons are instructive.

### What a framework buys you, and what it costs

| You get | You pay |
|---|---|
| Less code for the common case | More code to read when something goes wrong |
| Integrations (models, vector stores, MCP, tracing) | Dependencies: version conflicts are common (installing CrewAI next to the others failed here; it now has its own environment) |
| Patterns other people know | The framework's defaults, which may not be yours: LangGraph's tool node did **not** send tool errors back to the model until `handle_tool_errors=True` was set |
| Hosted tooling (LangSmith, Logfire, Foundry, AgentCore) | Some send telemetry by default (CrewAI, the OpenAI Agents SDK's tracing): switch it off for participant data |

A good rule: build the first version of an agent with no framework (C2), so you know what it must do. Then choose a framework for what it adds that you need, such as durable state, a deployment target your organisation already uses, or a team that knows it.

### Installing without conflicts

Frameworks pin many dependencies, and some pin them against each other. Give each one, or each group that installs cleanly together, its own virtual environment:

```bash
pip install uv
uv venv .venv-langgraph && VIRTUAL_ENV=.venv-langgraph uv pip install langgraph langchain-openai
uv venv .venv-crewai    && VIRTUAL_ENV=.venv-crewai    uv pip install crewai
```

`uv` resolves dependencies much faster than `pip` and gives clearer conflict messages; it resolved CrewAI and Microsoft Agent Framework here after `pip` gave up with "resolution too deep".

## Exercises

1. Start `llm_server.py`, run any lesson's script, then open `http://127.0.0.1:8001/debug/last`. Find the tool schemas in the prompt. Which framework added extra instructions of its own?
2. Pick a framework not in this track (for example Haystack, Mastra, Agno, Semantic Kernel, or the Vercel AI SDK) and fill in one column of the table from its documentation.
3. Point `LLM_BASE_URL` at a provider you have a key for and run two lessons. Do the frameworks behave differently with a stronger model?

## Read more

- OpenAI API reference: Chat Completions, function calling
- Each framework's quick-start (linked in its lesson)
- Anthropic, *Building effective agents* (on when frameworks help and when they hide too much)

**Next:** [D1–D12 · The same agent in every framework, side by side](02-the-frameworks-side-by-side.md)
