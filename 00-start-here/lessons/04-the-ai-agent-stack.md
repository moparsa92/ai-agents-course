# Lesson 0.4 · The AI agent stack: every name, in its place

## In plain words

The AI agent field has hundreds of names: products, models, frameworks, protocols,
databases and benchmarks. New ones appear every week, and that is what makes the
field feel confusing. But every one of those names does a job at **one layer** of the
same stack. Once you know the layers, you can place any new name in a few seconds by
asking three questions:

1. **Which layer is it on?** For example: is it a model, a framework, or a database?
2. **What does it replace or compete with on that layer?**
3. **Is it open (you can download and run it) or closed (you can only pay to use it)?**

This lesson goes through the stack from the bottom (the chips) to the top (the apps
you click). For each layer it explains what the layer does and why you need it, and
then gives every important name on that layer, with the course that teaches it.

![The AI agent stack](../figures/ai-agent-stack.png)

## How one request travels through the stack

Before going layer by layer, follow one real request from top to bottom and back:

![One request through the stack](../figures/one-request-through-the-stack.png)

Every agent, from ChatGPT to a company's internal support bot, follows this path.
The differences are only *which* name is used at each layer.

---

## Layer 0 · Hardware: the chips that run the model

A language model is billions of numbers (weights). Answering one message means
multiplying those numbers together trillions of times. Normal processors (CPUs) are
too slow for this, so models run on **accelerators**: chips built to do many
multiplications in parallel.

The most useful rule of thumb is about **memory**. A model must fit in the chip's
memory:

> memory needed ≈ number of parameters × bytes per parameter

At 16-bit precision each parameter takes 2 bytes, so an 8-billion-parameter model
needs about 16 GB just for the weights. **Quantization** stores each weight in fewer
bits (for example 4 bits, which is 0.5 bytes), so the same model fits in about 4–5 GB
and runs on a laptop, with a small loss in quality. On top of the weights, every
conversation needs extra memory for its context (the *KV cache*, explained in B3).
This is why long contexts cost more.

| Name | What it is | Who makes it | Course |
|---|---|---|---|
| NVIDIA GPUs (H100, H200, B200) | The standard chips for training and running large models. H100 and H200 are the "Hopper" generation; B200 is the newer "Blackwell" generation. | NVIDIA | B4, B6 |
| Google TPUs | Google's own AI chips ("Tensor Processing Units"). Gemini is trained and served on them, and you can rent them on Google Cloud. | Google | B4 |
| AWS Trainium and Inferentia | Amazon's own chips: Trainium for training, Inferentia for running models (inference). | Amazon | E1 |
| AMD Instinct | AMD's data-centre GPUs, the main competitor to NVIDIA's. | AMD | B4 |
| Your laptop | Small open models (about 1–14 billion parameters, quantized) run on a normal laptop with Ollama or llama.cpp. This is good for learning and for private data. | — | C1, B6 |

**What you need to know as an agent builder:** you almost never buy hardware. You pay
for it per token through an API (Layer 2). But hardware explains *why* bigger models
and longer contexts are slower and more expensive.

## Layer 1 · Models: the agent's "brain"

The model reads the context and writes the next step. Everything about an agent's
quality starts here. Models differ in:

- **size** (number of parameters), which roughly tracks ability and cost
- **context window**, meaning how many tokens it can see at once
- **modalities**: text only, or also images, audio and video
- **tool use**, meaning how reliably it writes correct tool calls
- **reasoning**, meaning whether it can "think" before answering (B4)
- **licence**: closed (API only) or **open-weight**, where you can download the
  weights and run them yourself

| Name | What it is | Open or closed | Course |
|---|---|---|---|
| GPT (OpenAI) | The model family behind ChatGPT. | closed | A1, C1 |
| Claude (Anthropic) | The model family behind Claude and Claude Code. It comes in three sizes: Opus (largest), Sonnet (middle) and Haiku (smallest and fastest). | closed | A1, C1 |
| Gemini (Google) | Google's model family. It works natively with text, images, audio and video. | closed | A1, C1 |
| Llama (Meta) | The best-known open-weight family, under Meta's own licence. | open-weight | B6 |
| Qwen (Alibaba) | A strong open-weight family, most of it under the Apache 2.0 licence. | open-weight | B6 |
| DeepSeek | A Chinese lab's open-weight models. DeepSeek-R1 showed in 2025 that reasoning can be trained with reinforcement learning. | open-weight | B4 |
| Mistral | A French lab with both open and commercial models. | both | B6 |
| Gemma (Google) | Google's small open-weight models, made for laptops and fine-tuning. | open-weight | B6 |
| gpt-oss (OpenAI) | OpenAI's open-weight reasoning models (Apache 2.0). | open-weight | B6 |
| Embedding models | Models that turn text into a vector of numbers so that similar meanings are close together. They are not chat models; they power search and memory (Layer 5). Examples: OpenAI text-embedding-3, Gemini embeddings, Voyage, Cohere Embed, and the open BGE and E5 families. | both | B2, C3 |

**Model names change every few months; the families above don't.** The course always
says which exact version it used.

## Layer 2 · Model access and serving: how a model is called and run

A model is useless until something runs it and lets your code send it text. There are
three ways to do this:

1. **The maker's own API.** You send JSON over HTTPS and pay per token (C1 shows the
   exact request). This is the simplest option and always has the newest models.
2. **A cloud platform's model hub.** The same models, but billed and secured through
   your company's AWS, Microsoft or Google account. Companies often require this,
   because their data then stays inside their cloud contract.
3. **Self-hosting an open model** on your own hardware with an *inference engine*.

| Name | What it is | Course |
|---|---|---|
| OpenAI API, Anthropic API, Gemini API | Each lab's direct API. | C1 |
| Amazon Bedrock | AWS's hub: Claude, Llama, Mistral, Amazon's own Nova models and more, behind one AWS API. | C1, E1 |
| Microsoft Foundry | Microsoft's hub (formerly Azure AI Foundry): OpenAI models and many others on Azure. | E2 |
| Vertex AI | Google Cloud's hub: Gemini, plus Claude, Llama and others. | E3 |
| OpenRouter | A hosted service that gives you one API and one bill for models from many providers. | C1 |
| LiteLLM | An open-source Python library and proxy that gives every provider the same interface, so you can switch models by changing one string. | C1, C10 |
| vLLM | The most widely used open-source engine for serving models on GPUs. Its *PagedAttention* method manages memory so it can answer many users at once. | B6, C10 |
| SGLang | Another fast open-source serving engine, strong for agent workloads that reuse the same prompt prefix. | C10 |
| llama.cpp | A C/C++ engine that runs quantized models (GGUF files) on CPUs, Apple chips and GPUs. | B6 |
| Ollama | The easiest way to run open models on your laptop. One command downloads and serves a model. It is built on llama.cpp. | C1 |

**Key numbers at this layer:** *time to first token* (how long before the answer
starts), *tokens per second*, and *price per million tokens* (input and output are
priced separately, and output usually costs several times more).

## Layer 3 · Orchestration: the agent loop

This is where a model becomes an agent. The orchestration layer builds the context,
calls the model, runs the tools it asks for, puts the results back, and decides when
to stop. That is the loop from [Lesson 0.1](01-what-is-an-agent.md). You can write it
yourself in about 150 lines (C2), or use a **framework** that gives you ready-made
parts: state, memory, retries, multi-agent hand-offs, tracing and human approval
steps.

| Name | What makes it different | Made by | Course |
|---|---|---|---|
| Your own loop | Full control and no hidden behaviour. Every engineer should be able to write one. | you | C2 |
| LangGraph | Models the agent as a **graph** of steps with shared **state**. It can save state (checkpoints), pause for a human, and resume. It is the framework most often named in job postings, together with LangChain. | LangChain | D1 |
| LangChain | The older, larger library of building blocks (model wrappers, tools, retrievers). LangGraph is built on its ideas. | LangChain | D1 |
| CrewAI | Agents defined by **role, goal and backstory**, working as a "crew" on tasks. | CrewAI | D2 |
| Microsoft Agent Framework | The successor that merges AutoGen and Semantic Kernel, in Python and .NET (version 1.0 in April 2026). | Microsoft | D3 |
| OpenAI Agents SDK | A small set of primitives: agents, tools, **handoffs** between agents, **guardrails** and built-in tracing. | OpenAI | D4 |
| Claude Agent SDK | The same loop that runs Claude Code, made available as a library. It includes file, shell and web tools, and is strong for long-running tasks. | Anthropic | D5 |
| Google ADK | The Agent Development Kit: agents, tools, and workflow agents (sequential, parallel, loop). It is tuned for Gemini but works with other models. | Google | D6 |
| LlamaIndex | Started as the RAG and data framework; it now also builds agents and workflows over documents. | LlamaIndex | D8 |
| PydanticAI | Agents with strict data types and validation, from the team behind Pydantic. | Pydantic | D9 |
| smolagents | A small library whose main agent writes **Python code as its actions** instead of JSON tool calls. | Hugging Face | D10 |
| DSPy | You write the program, and DSPy **optimises the prompts** automatically against a metric. | Stanford | D11 |
| Strands Agents | An open-source SDK where the model plans its own steps, with close links to AWS. | AWS | D12 |
| n8n | A visual, drag-and-drop workflow tool with AI agent blocks. You don't need to write code. | n8n | D7 |

## Layer 4 · Tools and protocols: how the agent acts on the world

A model can only write text. **Tools** are how that text turns into actions:
searching, reading files, running code, clicking in a browser, calling a company's
API. **Protocols** are agreed formats, so that a tool written once works with many
agents.

| Name | What it is | Course |
|---|---|---|
| Function calling (tool use) | The model writes a structured request (a tool name plus JSON inputs), and your code runs it. This is the basic mechanism under every item below. | C2 |
| **MCP** (Model Context Protocol) | An open standard for connecting agents to tools and data. You write one *MCP server* (for example "my lab's dataset catalogue"), and any MCP-capable agent can use it: Claude, ChatGPT, Cursor, or your own. Anthropic introduced it in November 2024, and it is now run by the Agentic AI Foundation under the Linux Foundation. | C5, E4 |
| **A2A** (Agent2Agent) | An open standard for agents to talk to **other agents**: discover what they can do (from an "agent card"), send them tasks and get results. Google introduced it in April 2025 and gave it to the Linux Foundation in June 2025. In August 2026 it moved to the Agentic AI Foundation, the same home as MCP. MCP connects an agent to tools; A2A connects an agent to agents. | C5, E4 |
| Code sandbox | An isolated place where agent-written code can run safely, for example a Docker container or a hosted sandbox service. | C7, C9 |
| Browser automation (Playwright) | A library that drives a real browser from code. Agents use it to read and act on web pages. | C7 |
| Computer use | The model looks at screenshots and sends mouse clicks and key presses, so it can use any app with a screen. | A4, C7 |
| Web search | A search API that returns results the model can read. | C2 |
| APIs | Any normal web API (a calendar, a database, a lab system) wrapped as a tool. | C2 |

## Layer 5 · Memory and knowledge

The context window is the model's only "working memory", and it is emptied after every
session. Anything the agent should **know** (your documents) or **remember** (past
conversations) has to be stored outside it and brought back when needed. The main
method is **RAG** (retrieval-augmented generation): turn documents into embeddings,
store them, find the pieces closest to the question, and put those pieces into the
context.

| Name | What it is | Course |
|---|---|---|
| Embeddings | Vectors that represent meaning (from the embedding models in Layer 1). | B2 |
| RAG | Retrieve relevant text first, then generate an answer from it. It was introduced by Lewis et al. (2020). | C3 |
| pgvector | An extension that adds vector search to PostgreSQL, the most common database. It is often the simplest choice. | C3 |
| Pinecone | A fully managed (hosted, paid) vector database. | C3 |
| Qdrant, Weaviate, Milvus | Open-source vector databases that you can run yourself or rent as a service. | C3 |
| Chroma | A simple open-source vector database, popular for prototypes and local work. | C3 |
| Mem0, Letta | **Memory layers** for agents: they decide what to save from a conversation and what to recall later. Letta grew out of the MemGPT research project. | C3 |

## Layer 6 · Evaluation: does the agent really work?

An agent that works in a demo can fail on 30% of real tasks. Evaluation means
measuring this **with numbers** before users find out. Job postings ask for
evaluation more than for any framework (see
[what companies ask for](../what-companies-ask-for.md)).

**Benchmarks** are public task sets that compare models and agents:

| Benchmark | What it tests |
|---|---|
| SWE-bench Verified | 500 real GitHub issues checked by humans. Can the agent change the code so that the project's tests pass? |
| τ²-bench (tau-squared) | Conversations where an agent must follow a company's rules and use its tools while talking to a simulated customer (for example airline or telecom support). It reports **pass^k**: does the agent succeed on *every one* of k tries, not just once? |
| GAIA | Questions for general assistants that need search, files and reasoning. They are easy for people and hard for AI. |
| OSWorld | Real tasks on a real computer desktop (369 tasks), for computer-use agents. |
| BrowseComp | 1,266 questions whose answers are very hard to find on the web, for browsing agents. |

**Evaluation tools** let you build your *own* test sets:

| Tool | What it is |
|---|---|
| Inspect | An open-source framework for writing evaluations, from the UK AI Security Institute. |
| promptfoo | An open-source command-line tool for testing prompts and agents, including attacks (red-teaming). |
| DeepEval | Unit tests for LLM apps, in the style of pytest. |
| RAGAS | Metrics for RAG systems, such as "is the answer supported by the retrieved text?" |

## Layer 7 · Observability: what did the agent actually do?

When an agent fails, you need to see every step: the context it saw, the tool it
chose, the inputs, the result, the time and the cost. Observability tools record this
as a **trace**, one tree of steps per run.

| Name | What it is |
|---|---|
| OpenTelemetry | The open standard for recording traces. It has agreed field names for LLM calls ("GenAI semantic conventions"), and most tools below accept it. |
| LangSmith | LangChain's platform for tracing, evaluation and deployment. |
| Langfuse | An open-source tracing and evaluation platform that you can host yourself. |
| Arize Phoenix | Open-source tracing and evaluation from Arize. |
| W&B Weave | Tracing and evaluation from Weights & Biases. |
| Braintrust | An evaluation and logging platform used by many AI product teams. |

All of them are taught in C10.

## Layer 8 · Deployment platforms: where companies run agents

A notebook is not a product. To serve real users, an agent needs a server, an API,
login and permissions, scaling, logs and secure access to company data. You can build
this yourself with **FastAPI** (a Python web framework), **Docker** (containers) and
**Kubernetes** (running many containers), or use a cloud's managed agent platform:

| Name | What it is | Course |
|---|---|---|
| Amazon Bedrock AgentCore | AWS's managed services for running agents made with any framework. It covers runtime, memory, a tool gateway, identity, a code interpreter, a browser and observability. | E1 |
| Microsoft Foundry Agent Service | Microsoft's managed agent service on Azure, connected to Microsoft 365 and Copilot Studio. | E2 |
| Gemini Enterprise Agent Platform | Google Cloud's agent platform (formerly Vertex AI Agent Builder), with Agent Engine as its runtime. | E3 |
| FastAPI, Docker, Kubernetes | The do-it-yourself path. | C10 |

The three clouds have converged on the same design: a runtime, memory, a tool gateway
(often MCP), identity and tracing. If you learn one, the others are easy.

## Layer 9 · Safety and governance

Agents act, so their mistakes are actions: a deleted file, a wrong email, a leaked
record. This layer keeps them in bounds.

| Name | What it is | Course |
|---|---|---|
| Guardrails | Checks on input and output that block unsafe, off-topic or private content. | C9 |
| Llama Guard | Meta's open model that classifies text as safe or unsafe. | C9 |
| NeMo Guardrails | NVIDIA's open-source toolkit for adding rules to conversations. | C9 |
| OWASP Top 10 for LLM Applications, and Top 10 for Agentic Applications | The security community's lists of the most important risks. Prompt injection is number one for LLM apps. The agentic list (December 2025) adds risks such as tool misuse and excessive autonomy. | C9 |
| NIST AI RMF | The US AI Risk Management Framework, a voluntary guide for managing AI risk. | C9 |
| EU AI Act | The EU's law on AI, with duties that depend on how risky the use is. It entered into force in 2024, and its duties apply in stages up to 2027. | C9 |
| ISO/IEC 42001 | An international standard for managing AI in an organisation. Companies get certified against it. | C9 |
| Human approval | The simplest and strongest control: the agent must ask before it does anything that can't be undone. | C9 |

## Layer 10 · Products: finished agents you use

These products combine all the layers below them, which is why Track A starts here:
you see what good agents feel like before you build one.

| Product | Type | Course |
|---|---|---|
| ChatGPT, Claude, Gemini, Microsoft Copilot | chat assistants with tools and agent modes | A1 |
| Perplexity, NotebookLM, Deep Research modes | research agents | A2 |
| Claude Code, Codex, Cursor, GitHub Copilot | coding agents | A3 |
| ChatGPT agent, Claude in Chrome, Manus | browser and computer agents | A4 |
| Salesforce Agentforce, Microsoft 365 Copilot | business agents | A8 |

---

## Common mistakes

- **Comparing names from different layers**, for example "LangGraph or Pinecone?".
  They do different jobs, and a real agent usually needs both.
- **Thinking the framework is the agent.** The model (Layer 1) decides most of the
  quality. A framework can't fix a model that picks the wrong tools.
- **Skipping Layers 6, 7 and 9.** Demos skip evaluation, tracing and safety. Companies
  don't, and interviews ask about them.
- **Locking in too early.** Use something like LiteLLM or a framework's model
  interface, so you can change model or provider later.

## Exercises

1. Without looking, name the 11 layers in order, from 0 to 10.
2. Place each of these on a layer: *Qdrant, SGLang, A2A, Langfuse, Gemma, AgentCore,
   DSPy, OSWorld*.
3. You read about a new tool called "X". Its website says: "drop-in OpenTelemetry
   tracing for agents". Which layer is it on, and which three tools does it compete
   with?
4. Draw the path of one request for an agent you use (for example ChatGPT with Web
   search), and name the layer for every step.

## Read more

1. Anthropic, ["Introducing the Model Context Protocol"](https://www.anthropic.com/news/model-context-protocol), November 2024.
2. Linux Foundation, ["Linux Foundation announces the formation of the Agentic AI Foundation"](https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation), December 2025.
3. Linux Foundation, ["Linux Foundation launches the Agent2Agent protocol project"](https://linuxfoundation.org/press/linux-foundation-launches-the-agent2agent-protocol-project-to-enable-secure-intelligent-communication-between-ai-agents), June 2025; Axios, ["A2A gets a new home"](https://axios.com/2026/08/17/a2a-agentic-ai-foundation-open-ai-standards), August 2026.
4. P. Lewis et al., ["Retrieval-augmented generation for knowledge-intensive NLP tasks"](https://arxiv.org/abs/2005.11401), NeurIPS 2020.
5. W. Kwon et al., ["Efficient memory management for large language model serving with PagedAttention"](https://arxiv.org/abs/2309.06180) (vLLM), SOSP 2023.
6. OWASP GenAI Security Project, [Top 10 for Agentic Applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications/), December 2025.
7. The New Stack, ["Amazon, Microsoft and Google are converging on the same enterprise agent architecture"](https://thenewstack.io/amazon-microsoft-and-google-are-converging-on-the-same-enterprise-agent-architecture/).
8. Microsoft, [What is Microsoft Foundry?](https://learn.microsoft.com/en-us/azure/foundry/what-is-foundry)
