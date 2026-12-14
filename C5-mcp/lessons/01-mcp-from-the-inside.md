# C5.1 MCP from the inside: build a tool server for speech and EEG data

## In plain words

In Course C2 the tools lived inside the agent's own Python file. That works for one agent. It does not work when you want the same tools in Claude Desktop, in Cursor, in ChatGPT, in a colleague's agent and in your own harness, because each of them describes, calls and returns tools in its own way (lesson C2.1 showed three different formats).

The **Model Context Protocol (MCP)** fixes this the way USB fixed printer cables. A tool provider writes one **MCP server**. Any application that speaks MCP (a **host**) can connect to it, ask what it offers, and call it. Anthropic published MCP as an open specification in November 2024; OpenAI, Google, Microsoft and most agent tools have since adopted it, and thousands of servers exist for GitHub, Slack, databases, browsers, cloud services and more.

In this lesson you build an MCP server that gives any agent four exact tools for BIDS speech and EEG datasets, and you talk to it by hand, the way a host does.

![MCP architecture](../figures/mcp.png)

## How it works inside

### Three roles

| Role | What it is | In this course |
|---|---|---|
| **Host** | the application the person uses; owns the model and the agent loop | Claude Code, Claude Desktop, Cursor, VS Code, ChatGPT, or `mini_agent.py` |
| **Client** | the part of the host that holds one connection to one server | created by the host, one per server |
| **Server** | a program that offers tools, resources and prompts | `speech_eeg_server.py` |

The model never talks to the server. The model writes a tool call (C2.1); the **host** sees it, finds which server offers that tool, and sends the request through its client. This matters for security: the host decides which servers are connected, which tools the model may see, and when to ask the person first.

### The wire: JSON-RPC 2.0

MCP messages are JSON-RPC 2.0: a request has an `id`, a `method` and `params`; the reply has the same `id` and a `result` or an `error`. Two transports carry them:

- **stdio**: the host starts the server as a subprocess and they exchange one JSON message per line over stdin and stdout. Simple, local, nothing to deploy. This is what we use.
- **Streamable HTTP**: the server runs as a web service (local or remote); messages go over HTTPS, with optional streaming of progress. Remote servers use OAuth for sign-in. (An older HTTP+SSE transport is deprecated.)

You can speak to our server with nothing but `printf`. These are the real messages, sent by hand:

```text
→ {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},
   "clientInfo":{"name":"by-hand","version":"0.1"}}}
← {"jsonrpc":"2.0","id":1,"result":{"capabilities":{"prompts":{...},"resources":{...},"tools":{...}},
   "instructions":"Tools for BIDS speech and EEG datasets under one root folder. ...",
   "protocolVersion":"2025-11-25","serverInfo":{"name":"speech-eeg","version":""}}}
→ {"jsonrpc":"2.0","method":"notifications/initialized"}
→ {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"channels_summary",
   "arguments":{"path":"ds004408/sub-001/eeg/sub-001_task-listening_run-01_channels.tsv"}}}
← {"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"{\n  \"channels\": 128,
   \"by_type\": {\"EEG\": 128}, \"sampling_frequency\": [\"512.0\"],
   \"bad\": [\"B2\", \"C20\", \"C21\", \"C24\", \"C25\"]\n}"}],"isError":false}}
```

*(Line breaks added for reading.)*

Every session starts with this **lifecycle**: `initialize` (both sides state a protocol version and their capabilities), the `initialized` notification, then any number of requests (`tools/list`, `tools/call`, `resources/read`, `prompts/get`, ...), and finally shutdown when the connection closes. The `instructions` field is text the server hands to the host to put in front of the model. We use it to warn about pause labels in TextGrids, the trap from Course C2.

### What a server offers

| Primitive | Who decides to use it | Our server |
|---|---|---|
| **Tools** | the model, during the loop | `list_files`, `textgrid_summary`, `word_stats`, `channels_summary` |
| **Resources** | the application or person, by URI; data to read, not actions | `bids://{dataset}/README` |
| **Prompts** | the person, from a menu (often as a slash command) | `describe_stimulus(dataset, stimulus)` |

And what a client can offer the server: **sampling** (the server asks the host's model to generate text, with the person's approval), **roots** (which folders the server may work in) and **elicitation** (the server asks the person a question through the host). Our server doesn't need these; a server that, for example, summarises long EEG logs might use sampling so that it needn't hold its own API key.

### The server, line by line

`speech_eeg_server.py` uses the official Python SDK (`pip install mcp`). In version 2 of the SDK the high-level class is `MCPServer` (it was called `FastMCP` in version 1, and much older tutorials use that name):

```python
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

server = MCPServer(name="speech-eeg", instructions="... never count words by reading the raw TextGrid ...")

@server.tool()
def word_stats(path: str, tier: str = "words", first_seconds: float = 0) -> dict:
    """Statistics of the words in one tier of a TextGrid, pauses excluded: ...

    Args:
        path: .TextGrid file relative to the data root
        ...
    """
    iv = read_tier(inside(path), tier)
    ...
```

This is the same idea as the `@tool` decorator you wrote in C2: the SDK reads the type hints and docstring and produces the JSON Schema. Printed by our client, the schema of `word_stats` is:

```json
{"properties": {"path": {"title": "Path", "type": "string"},
                "tier": {"default": "words", "title": "Tier", "type": "string"},
                "first_seconds": {"default": 0, "title": "First Seconds", "type": "number"}},
 "required": ["path"], "type": "object", "title": "word_statsArguments"}
```

Notice that the SDK put the argument descriptions from the docstring's `Args:` section into the tool description, not into each property. Read what your SDK really produces; the model only sees that.

Three design decisions carry over directly from C2 and C3:

1. **Exact work in tools.** `word_stats` returns words, distinct words, most frequent words, mean and longest word duration, pause time and speech rate, all computed in code with pauses excluded. This is the change that moved the score most in C2.3.
2. **A hard boundary.** Every path goes through `inside()`, which resolves it and refuses anything outside `SPEECH_EEG_ROOT`. Our client tested `../../../../etc/passwd` and got `isError: true` with the message `'../../../../etc/passwd' is outside the data folder`.
3. **Errors the model can use.** The SDK treats an ordinary exception in a tool as a crash and sends only `Error executing tool channels_summary`. Raising `ToolError` instead passes your message through. We learned this from our first test run, where the model would have been told nothing useful.

### Talking to it as a host does

`mcp_client_demo.py` uses the SDK's client: `stdio_client` starts the server as a subprocess, `ClientSession` performs the handshake, then `list_tools`, `list_resource_templates`, `list_prompts` and `call_tool`. Its real output, shortened:

```text
connected to: speech-eeg | protocol 2025-11-25
4 tools:
  list_files(folder)
  textgrid_summary(path)
  word_stats(path, tier, first_seconds)
  channels_summary(path)
resource templates: ['bids://{dataset}/README']
prompts: ['describe_stimulus']
call word_stats -> {"words": 581, "distinct_words": 257, "most_frequent": [["the", 56], ["and", 28], ...],
                    "mean_word_ms": 236.0, "longest_word": {"word": "UNDEFEATED", "seconds": 0.76},
                    "pause_time_s": 40.43, "speech_rate_wpm": 196.35}
call channels_summary outside the root -> is_error: True | ... '../../../../etc/passwd' is outside the data folder
```

Every number matches the ground truth computed independently in Courses C2 and C4.

## Hands-on

```bash
cd C5-mcp/code
pip install mcp
python mcp_client_demo.py
```

Point the server at your own data: `SPEECH_EEG_ROOT=/path/to/bids python mcp_client_demo.py`.

The SDK also ships an inspector for trying a server interactively; see the SDK documentation for the current command (`mcp dev` in the SDK's CLI, or the separate MCP Inspector).

## Common mistakes

| Mistake | What happens | Better |
|---|---|---|
| Printing to stdout in a stdio server | your print lands in the JSON-RPC stream and breaks the connection | log to stderr, or use the SDK's logging |
| Plain exceptions for expected errors | the model sees only "Error executing tool" | raise `ToolError` with a useful message |
| Tools that take any path or command | the server can read or change anything its user can | a root folder, checked in code, and nothing else |
| Copying v1 tutorials into v2 | `ModuleNotFoundError: mcp.server.fastmcp` | `from mcp.server.mcpserver import MCPServer`, or pin `mcp<2` |
| Huge tool lists | every tool's schema is sent to the model on every call | a few well-described tools per server |
| Returning raw files | the model counts by eye (C2) | return the summary the task needs |

## Exercises

1. Add a tool `events_summary(path)` for BIDS `events.tsv` files: number of events per `trial_type`, first and last onset. Test it with `mcp_client_demo.py`.
2. Send `tools/list` by hand with `printf` as shown above. Find where your new tool's description appears.
3. Add a resource `bids://{dataset}/participants` that returns `participants.tsv`. When should something be a resource rather than a tool?
4. Run the server with `server.run("streamable-http")` and connect to it with the SDK's `Client("http://localhost:8000/mcp")`. What changes for security once it listens on a network port?

## Read more

- The MCP specification and documentation: modelcontextprotocol.io
- The Python SDK and its v2 migration guide: github.com/modelcontextprotocol/python-sdk and py.sdk.modelcontextprotocol.io
- Anthropic, *Introducing the Model Context Protocol* (announcement)
- JSON-RPC 2.0 specification: jsonrpc.org/specification
- BIDS specification, EEG and channels.tsv: bids-specification.readthedocs.io

**Next:** [C5.2 Plug it in: Claude, Cursor, VS Code, your own harness, and the risks](02-connecting-mcp.md)
