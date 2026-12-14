# Track D · Agent frameworks

The C2 loop, rebuilt in the frameworks companies use: LangChain/LangGraph, CrewAI, Microsoft
Agent Framework, OpenAI Agents SDK, Claude Agent SDK, Google ADK, n8n, LlamaIndex, PydanticAI,
smolagents, DSPy and AWS Strands. One task, the same two tools and the same local model in every
one, so the differences you see are the frameworks, not the setup.

| Lesson | |
|---|---|
| [D0 · One task, twelve frameworks: how to read any agent framework](lessons/01-one-task-twelve-frameworks.md) | the seven parts every framework has, the local model server, installing without conflicts |
| [D1–D12 · The same agent in every framework, side by side](lessons/02-the-frameworks-side-by-side.md) | real runs, tokens per framework, what each adds, how to choose |
| [Test](test.md) | eight questions with an answer key |

| Code | |
|---|---|
| `code/llm_server.py` | Qwen3-4B as an OpenAI-compatible server on your own computer |
| `code/common.py` | the common task, the two tools and the answer check |
| `../D1-…/code` to `../D12-…/code` | one script per framework, each with `run_output.txt` from a real run |

**Next:** [Track E · Deploy and connect agents](../E1-aws-bedrock-agentcore/lessons/01-agents-on-aws.md)
