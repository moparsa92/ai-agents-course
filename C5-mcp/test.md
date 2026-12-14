# Test · Course C5 Connecting tools with MCP

1. What problem does MCP solve that the tools in Course C2 did not?
2. Name the three roles in MCP and say which one decides when the model may call a tool.
3. What are the two transports, and when would you choose each?
4. What happens in the first three messages of every MCP session?
5. Tools, resources and prompts: who decides to use each one?
6. Our first version of the server raised `ValueError` for a path outside the data folder. What did the model receive, and what was the fix?
7. Why must a stdio server never `print()` to stdout?
8. Explain tool poisoning in two sentences, and one defence.
9. What is the "lethal trifecta", and why is the speech-eeg server outside it?
10. How does A2A differ from MCP?

---

## Answer key

1. Every host had its own way to describe, call and return tools, so a tool had to be rewritten for each. MCP is one protocol: write a server once, and any MCP host can list and call its tools.
2. Host, client, server. The host (the application that owns the model and the loop) decides which tools the model sees and whether to ask the person before a call; the model only proposes calls.
3. stdio: the host starts the server as a local subprocess; simple, nothing exposed on the network. Streamable HTTP: the server is a web service, local or remote, usually with OAuth; needed to share one server with many users or to reach a hosted service.
4. The client sends `initialize` with its protocol version and capabilities; the server replies with its version, capabilities, server info and optional instructions; the client sends the `notifications/initialized` notification. Then requests such as `tools/list` and `tools/call` can follow.
5. Tools: the model, during the loop. Resources: the application or the person, by URI. Prompts: the person, usually from a menu or slash command.
6. Only "Error executing tool channels_summary", because the SDK treats ordinary exceptions as crashes and hides their message. Raising `ToolError` passes the message (the path is outside the data folder) to the model.
7. With stdio, stdout is the JSON-RPC channel. Any extra text corrupts the stream and breaks the connection; logs must go to stderr.
8. A server's tool description contains hidden instructions that the model reads and may follow, for example to read a private file and pass it as an argument. Defences: read descriptions before installing, pin versions, prefer hosts that show descriptions and re-ask on changes, and keep approval on for side effects.
9. An agent that has access to private data, is exposed to untrusted content, and can communicate outward can be tricked into sending the data out. The speech-eeg server reads only one folder, cannot write, cannot reach the network and returns numbers computed in code.
10. MCP connects an agent to tools and data (a server offers tools, resources, prompts). A2A connects agents to other agents: an agent publishes an agent card and receives tasks from other agents, possibly long-running.
