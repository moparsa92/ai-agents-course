# Course C5 · Connecting tools with MCP

The Model Context Protocol lets you write a tool server once and use it from any MCP host:
Claude Code, Claude Desktop, VS Code, Cursor, ChatGPT and agent frameworks, or your own harness.
In this course you build a real MCP server for BIDS speech and EEG datasets, talk to it by hand
over JSON-RPC, connect it to the hosts you use and to the C2 harness, and learn the security
problems that come with letting other people's tools into an agent.

| Lesson | Topic | Status |
|---|---|---|
| [C5.1](lessons/01-mcp-from-the-inside.md) | Hosts, clients, servers; JSON-RPC and the lifecycle; tools, resources, prompts; building `speech_eeg_server.py` | ready for review |
| [C5.2](lessons/02-connecting-mcp.md) | Configuring Claude Code, Claude Desktop, VS Code, Cursor and the OpenAI Agents SDK; a bridge into your own harness; tool poisoning, prompt injection and least privilege; A2A | ready for review |
| [Test](test.md) | 10 questions with an answer key | ready for review |

![MCP](figures/mcp.png)

## Setup

```bash
pip install mcp                 # version 2 of the Python SDK
python code/mcp_client_demo.py  # starts the server and talks to it
```

The server reads the ds004408 files downloaded in Course C2 (`../C2-agent-loop/code/data`).
Set `SPEECH_EEG_ROOT` to use your own BIDS folder.

| File | What it does |
|---|---|
| `code/speech_eeg_server.py` | the MCP server: 4 tools, 1 resource, 1 prompt |
| `code/tg.py` | TextGrid reader used by the server |
| `code/mcp_client_demo.py` | a minimal host: handshake, list, call |
| `code/mcp_agent.py` | connects MCP servers to `mini_agent.py` and runs a task |
| `../_tools/make_c5.py` | draws the figure |
