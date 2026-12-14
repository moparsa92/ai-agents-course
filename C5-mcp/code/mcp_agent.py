"""Lesson C5.2: plug MCP servers into the C2 harness. This is what every MCP host does.

MCPToolbox connects to an MCP server, asks it for its tools, and wraps each one as a
mini_agent Tool: same name, same description, the server's JSON Schema as the input schema, and a
function that forwards the call over MCP. The agent loop does not know or care that the tools
live in another process.

Run:  python mcp_agent.py            (Qwen3-4B-Instruct-2507 on the CPU)
      python mcp_agent.py claude     (Claude, needs ANTHROPIC_API_KEY)
"""
import asyncio, sys, threading
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, Claude, LocalQwen, Tool
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters


class MCPToolbox:
    """Keep one MCP session open in a background event loop and expose its tools synchronously."""

    def __init__(self, params: StdioServerParameters):
        self.params = params
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()
        ready = asyncio.run_coroutine_threadsafe(self._open(), self.loop).result(120)
        self.session, self.info = ready

    def _run(self, coro, timeout=120):
        return asyncio.run_coroutine_threadsafe(coro, self.loop).result(timeout)

    async def _open(self):
        self._closing = asyncio.Event()
        got = self.loop.create_future()
        self._task = self.loop.create_task(self._serve(got))
        return await got

    async def _serve(self, got):
        """Open the connection, hand the session back, and keep it open until close().
        The connection must be opened and closed by the same task, so this one task does both."""
        async with stdio_client(self.params) as (read, write), ClientSession(read, write) as session:
            got.set_result((session, await session.initialize()))
            await self._closing.wait()

    def tools(self):
        listed = self._run(self.session.list_tools()).tools
        wrapped = []
        for t in listed:
            def call(_name=t.name, **arguments):
                r = self._run(self.session.call_tool(_name, arguments))
                text = "\n".join(c.text for c in r.content if getattr(c, "type", "") == "text")
                if r.is_error:
                    raise RuntimeError(text)          # the loop turns this into an error result for the model
                return text
            schema = {"type": "object", "properties": t.input_schema.get("properties", {}),
                      "required": t.input_schema.get("required", [])}
            wrapped.append(Tool(t.name, t.description or "", call, schema))
        return wrapped

    def close(self):
        self.loop.call_soon_threadsafe(self._closing.set)
        asyncio.run_coroutine_threadsafe(asyncio.wait_for(asyncio.shield(self._task), 30), self.loop).result(35)
        self.loop.call_soon_threadsafe(self.loop.stop)


if __name__ == "__main__":
    server = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).resolve().parent / "speech_eeg_server.py")])
    box = MCPToolbox(server)
    tools = box.tools()
    print("tools from the MCP server:", [t.name for t in tools])
    model = Claude() if "claude" in sys.argv else LocalQwen("Qwen/Qwen3-4B-Instruct-2507")
    system = "You are a research assistant for a speech and EEG lab.\n\nInstructions from the connected server:\n" \
             + (box.info.instructions or "")
    task = ("Describe the stimulus audio01 of dataset ds004408 for the methods section of a paper: duration, number "
            "of words (pauses excluded), speech rate in words per minute with pauses included, mean word duration, "
            "and total pause time. Also say how many EEG channels sub-001 run 1 has and which are marked bad. "
            "Cite the file each number comes from.")
    agent = Agent(model, tools, system, max_steps=8, approve=lambda n, a: True,
                  trace_file=str(Path(__file__).resolve().parent / f"trace_mcp_{model.name.split('/')[-1]}.jsonl"))
    Path(agent.trace_file).unlink(missing_ok=True)
    print("\nFINAL ANSWER:\n" + agent.run(task))
    box.close()
