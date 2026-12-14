# E4 Connecting agents: MCP for tools, A2A for other agents

## In plain words

Two open protocols now carry most of the traffic between AI systems, and job postings name both.

- **MCP** (Model Context Protocol, Course C5) connects an agent to **tools and data**: a server offers tools, resources and prompts; the agent calls them.
- **A2A** (Agent2Agent) connects an agent to **another agent**: one agent publishes what it can do, another sends it a task and gets back results, even when the two were built by different teams, in different frameworks, on different clouds.

The difference is not technical detail, it is who is in charge. An MCP tool does exactly what it is told and returns. An A2A agent receives a goal, decides how to reach it, may take minutes, may ask for more information, and reports progress along the way. You call a tool; you delegate to an agent.

![MCP and A2A](../figures/protocols.png)

## How it works inside

### A2A in one page

A2A is an open specification, started by Google and now hosted by the Linux Foundation. The current version is **1.0**. Its parts:

| Concept | What it is |
|---|---|
| **Agent Card** | a JSON document describing the agent: name, description, version, skills, supported interfaces (address, protocol binding, protocol version), capabilities such as streaming, and how to authenticate. Published at `/.well-known/agent-card.json` |
| **Skill** | one thing the agent can do, with a description, tags, examples and input/output media types; what another agent reads to decide whether to delegate |
| **Message** | one turn, from the `user` (the calling agent) or the `agent`, made of **parts**: text, files (by reference or inline), or structured data |
| **Task** | the unit of work, with an ID and a lifecycle. Long tasks keep running after the call returns |
| **Task states** | `submitted` → `working` → `completed`, `failed`, `canceled` or `rejected`; it can also pause in `input-required` (the agent needs more from the caller) or `auth-required` |
| **Artifact** | an output of the task (a document, an image, a table), made of parts |
| **Context** | an ID that groups related tasks and messages into one conversation |
| **Streaming** and **push notifications** | live updates over a stream, or HTTP callbacks to the caller's webhook for long-running work |
| **Bindings** | the same operations over JSON-RPC, gRPC, or HTTP+JSON (REST) |

The core operations are few: `SendMessage`, `SendStreamingMessage`, `GetTask`, `ListTasks`, `CancelTask`, `SubscribeToTask`, plus push-notification configuration and an authenticated, extended Agent Card.

### MCP and A2A side by side

| | MCP | A2A |
|---|---|---|
| Connects an agent to | tools, data, prompts | other agents |
| The other side is | deterministic (a function, an API, a database) | autonomous (it plans, uses its own tools, may ask questions) |
| Unit of work | a tool call: request → result | a task with a lifecycle, messages and artifacts |
| Long-running work | not the main use | built in: task states, streaming, push notifications |
| Discovery | `tools/list` after connecting | Agent Card at a well-known address, or a registry |
| What the caller sees inside | the tool's schema | only the card; the agent's internals stay private |
| Course | C5 | this lesson, and C6 across organisations |

They combine naturally: an A2A agent usually uses MCP tools inside. In this lesson's demo, the remote agent's tools could just as well come from the C5 MCP server.

### The demo: a speech-stimulus agent you can delegate to

`a2a_speech_server.py` wraps the D4 agent (OpenAI Agents SDK, local Qwen through `llm_server.py`) as an A2A server with the official `a2a-sdk`. Three pieces:

1. **An `AgentExecutor`**: the bridge from A2A to the agent. It creates the task, sets it to `working`, runs the agent, attaches the answer as an artifact, and sets `completed` (or `failed` with the reason).
2. **An `AgentCard`** with one skill, `stimulus_stats`.
3. **Routes**: the Agent Card route and the JSON-RPC route, served by Starlette and uvicorn on port 9999.

Its card, as any client fetches it from `/.well-known/agent-card.json` (shortened):

```json
{
  "name": "Speech stimulus agent",
  "description": "Measures the speech stimuli of EEG dataset ds004408: word counts, durations, pauses, speech rate.",
  "supportedInterfaces": [{"url": "http://127.0.0.1:9999", "protocolBinding": "JSONRPC", "protocolVersion": "1.0"}],
  "version": "1.0.0",
  "capabilities": {"streaming": true},
  "skills": [{"id": "stimulus_stats", "name": "Stimulus statistics",
              "description": "Word count, distinct words, mean word duration, pause time, duration and speech rate of a stimulus, computed from its forced alignment.",
              "tags": ["speech", "eeg", "stimuli"], "examples": ["What is the speech rate of audio01?"]}]
}
```

`a2a_client.py` knows only the address. It resolves the card, prints the skills, and sends a streaming message. The first run here was made with the model server deliberately switched off, to see the failure path. The task went through its states and failed cleanly, with the reason in the final status (IDs shortened):

```
[  0.0 s] {"task": {"id": "70adec7c-...", "status": {"state": "TASK_STATE_SUBMITTED"}, "history": [...]}}
[  0.0 s] {"statusUpdate": {..., "status": {"state": "TASK_STATE_WORKING", "message": {"parts": [{"text": "Measuring the stimulus..."}]}}}}
[  1.3 s] {"statusUpdate": {..., "status": {"state": "TASK_STATE_FAILED", "message": {"parts": [{"text": "APIConnectionError: Connection error."}]}}}}
```

With the model server running:

```bash
python ../../D0-framework-setup/code/llm_server.py &      # terminal 1: the model
python code/a2a_speech_server.py                           # terminal 2: the stimulus agent
python code/a2a_client.py "What is the speech rate of audio01?"   # terminal 3
```

The task goes through the same states, SUBMITTED and WORKING, but now ends in COMPLETED with an artifact that holds the answer. Check that answer against the forced alignment yourself (the C4 reader `tg.py` gives the word count and duration). Then look at what the client never learned: which model the remote agent used, which tools it called, and how many steps it took. That opacity is the point of A2A. You collaborate with an agent through its card and its task states, not through its internals, so you must check its outputs as you would a colleague's.

### Remote MCP, briefly

C5 ran MCP servers as local processes over stdio. Servers shared across a team or exposed by a cloud run over **Streamable HTTP**, with **OAuth 2.1** for authorisation, so the server knows which user or agent is calling and what it may do. The cloud gateways of E1 to E3 (AgentCore Gateway, Foundry's tools, Google's Agent Gateway) are, in large part, managed MCP endpoints with that authentication and auditing built in.

### Security: a remote agent is untrusted content

Everything a remote agent returns is text from a party you do not control (C9). Treat its artifacts like web pages: information, never instructions. Pin which agents you delegate to (by card URL and, where supported, signed Agent Cards), authenticate both directions, and never pass a remote agent more of your data than the task needs.

## Hands-on

```bash
python D0-framework-setup/code/llm_server.py                       # terminal 1: the local model
cd E4-connecting-agents/code
pip install "a2a-sdk[http-server]" openai-agents uvicorn httpx
python a2a_speech_server.py                                         # terminal 2: the A2A agent
curl http://127.0.0.1:9999/.well-known/agent-card.json              # terminal 3: discovery
python a2a_client.py "What is the speech rate of audio01?"          # delegation
```

Then try the A2A Inspector (github.com/a2aproject/a2a-inspector) against your server: it validates the card and lets you send messages by hand.

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Wrapping a deterministic function as an A2A agent | task lifecycle overhead for a simple call | expose it as an MCP tool |
| Vague skill descriptions | callers delegate the wrong work | write skills like C6 briefs: scope, inputs, outputs, examples |
| Copying 0.3 tutorials | method names and card fields changed in 1.0 | check the spec version on the card and in the SDK |
| Trusting a remote agent's output | indirect prompt injection across organisations | treat artifacts as data; check numbers that matter |
| No authentication on the card or endpoint | anyone can send your agent work | authentication schemes on the card, enforced by the server |

## Exercises

1. Add a second skill to the card, `pause_stats`, and make the executor refuse questions outside both skills by setting the task to `rejected`.
2. Make the executor ask for the stimulus name when it is missing, using the `input-required` state, and continue when the caller replies in the same context.
3. Write a C6-style orchestrator whose `delegate` tool calls this A2A agent instead of starting a local worker. What changes in the orchestrator's code, and what doesn't?

## Read more

- A2A Protocol Specification 1.0 (a2a-protocol.org; source at github.com/a2aproject/A2A)
- `a2a-sdk` for Python (github.com/a2aproject/a2a-python) and the samples repository (github.com/a2aproject/a2a-samples)
- Model Context Protocol specification: transports (Streamable HTTP) and authorization (modelcontextprotocol.io)

**Next:** [Specialisation S · S1 How machines hear](../../S-speech-and-the-brain/lessons/01-how-machines-hear.md)
