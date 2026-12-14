# Track D · Agent frameworks · Test

1. Name the seven parts every agent framework has, and give LangGraph's name for two of them.
2. In the side-by-side runs, all frameworks got the right answer. Why is that not evidence that the framework does not matter?
3. smolagents sent about four times as many input tokens as LangGraph for the same task. Where do the extra tokens come from, and why does it matter for a small local model?
4. DSPy's first run failed before any model call with HTTP 404. What caused it, and what is the general lesson?
5. What does PydanticAI's typed output buy you, and what did it cost in the run?
6. What is the difference between smolagents' ToolCallingAgent and CodeAgent, and what does CodeAgent require for safety?
7. Two frameworks upload traces or telemetry by default. Which, and why does that matter for research data?
8. Your lab wants an agent that runs for days, pauses for a person's approval and resumes. Which framework would you start with, and which feature makes it fit?

---

## Answer key

1. Model backend, system prompt, tools from functions, the loop, a step limit, state or memory, and tracing. In LangGraph: the loop is a graph of a model node and a tool node; the step limit is `recursion_limit`; state is the graph state with a checkpointer.
2. The task was simple: three calls (list, measure, answer). Frameworks differ in what they send, their defaults, state, deployment and tooling, which matter on harder, longer tasks and in production.
3. From its long built-in system prompt with instructions and examples, and from the final answer being a tool call. A small model has less room and attention, every token costs time on CPU, and on an API it costs money.
4. DSPy's default for `openai/...` models is the Responses API, which the local server lacks; `model_type="chat"` fixed it. Read a framework's defaults; they encode assumptions about your provider.
5. A validated object (`words: int`, `words_per_minute: float`) instead of free text, so downstream code never parses prose. The cost was one extra model call after the first output failed validation.
6. ToolCallingAgent emits JSON tool calls. CodeAgent writes Python code as its action, calling tools as functions. It must run in a sandbox: the restricted local interpreter or a remote one.
7. The OpenAI Agents SDK (tracing to OpenAI) and CrewAI (anonymous telemetry). Participant data or unpublished results could leave your machine; switch them off.
8. LangGraph: the checkpointer saves state after every step, and an interrupt node can wait for human approval and resume later.
