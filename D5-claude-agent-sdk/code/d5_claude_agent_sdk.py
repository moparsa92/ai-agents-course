"""Track D5: the common task with the Claude Agent SDK (the agent harness of Claude Code, as a library).

What is different from the other frameworks:
    * the harness is Claude Code itself: its loop, context management (automatic compaction), permission
      system, hooks, subagents and session files. The SDK starts it and talks to it.
    * it comes with built-in tools (Read, Write, Edit, Bash, Grep, Glob, WebSearch, WebFetch, ...).
      Here we turn them ALL off (tools=[]) so the agent can only use our two tools, like in every other lesson.
    * your own tools are served by an in-process MCP server (C5): @tool + create_sdk_mcp_server. Their names
      become mcp__<server>__<tool>.
    * it runs Claude models only (Anthropic API, or Claude on Bedrock, Vertex AI or Foundry). It does not use
      our local model server, so it needs credentials: `ant auth login` once, or ANTHROPIC_API_KEY.

    pip install claude-agent-sdk
    python d5_claude_agent_sdk.py
"""
import asyncio, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from claude_agent_sdk import (AssistantMessage, ClaudeAgentOptions, ResultMessage, TextBlock, ToolUseBlock,
                              create_sdk_mcp_server, query, tool)


@tool("list_stimuli", common.list_stimuli.__doc__, {})
async def list_stimuli(args):
    return {"content": [{"type": "text", "text": common.list_stimuli()}]}


@tool("word_stats", common.word_stats.__doc__, {"stimulus": str})
async def word_stats(args):
    try:
        return {"content": [{"type": "text", "text": common.word_stats(args["stimulus"])}]}
    except Exception as e:                                   # errors go back to the model, marked as errors
        return {"content": [{"type": "text", "text": f"Error: {e}"}], "is_error": True}


server = create_sdk_mcp_server("speech", tools=[list_stimuli, word_stats])
options = ClaudeAgentOptions(
    model="claude-opus-5-5",
    system_prompt=common.SYSTEM,
    tools=[],                                                # no built-in tools: no shell, no file editing
    mcp_servers={"speech": server},
    allowed_tools=["mcp__speech__list_stimuli", "mcp__speech__word_stats"],   # run these without asking
    max_turns=8)


async def main():
    t0, answer = time.time(), ""
    async for msg in query(prompt=common.TASK, options=options):
        if isinstance(msg, AssistantMessage):
            for b in msg.content:
                if isinstance(b, ToolUseBlock):
                    print(f"[tool call] {b.name}({b.input})")
                elif isinstance(b, TextBlock):
                    print(f"[text] {b.text[:200]}")
        elif isinstance(msg, ResultMessage):
            answer = msg.result or ""
            print(f"\nturns: {msg.num_turns}   cost: ${msg.total_cost_usd}   stop: {msg.stop_reason}")
    print("FINAL:", answer)
    print(f"correct: {common.check(answer)}   seconds: {time.time() - t0:.0f}")


if __name__ == "__main__":
    asyncio.run(main())
