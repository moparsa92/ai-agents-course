"""Lesson C5.1: talk to the MCP server by hand, the way a host application does.

It starts speech_eeg_server.py as a subprocess, performs the MCP handshake, lists what the server
offers, and calls two tools. Run:  python mcp_client_demo.py
"""
import asyncio, json, sys
from pathlib import Path
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

SERVER = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).resolve().parent / "speech_eeg_server.py")])


async def main():
    async with stdio_client(SERVER) as (read, write), ClientSession(read, write) as session:
        init = await session.initialize()
        print("connected to:", init.server_info.name, "| protocol", init.protocol_version)
        print("server instructions:", init.instructions[:90], "...")

        tools = await session.list_tools()
        print(f"\n{len(tools.tools)} tools:")
        for t in tools.tools:
            print(f"  {t.name}({', '.join(t.input_schema.get('properties', {}))})  {t.description.splitlines()[0][:70]}")
        print("\ninput schema of word_stats, as the model will see it:")
        print(json.dumps(next(t for t in tools.tools if t.name == "word_stats").input_schema, indent=1)[:700])

        print("\nresource templates:", [r.uri_template for r in (await session.list_resource_templates()).resource_templates])
        print("prompts:", [p.name for p in (await session.list_prompts()).prompts])

        r = await session.call_tool("word_stats", {"path": "ds004408/stimuli/audio01.TextGrid"})
        print("\ncall word_stats ->", r.content[0].text[:400])
        r = await session.call_tool("channels_summary", {"path": "../../../../etc/passwd"})
        print("\ncall channels_summary outside the root -> is_error:", r.is_error, "|", r.content[0].text[:120])

asyncio.run(main())
