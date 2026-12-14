"""Track D3: the common task with Microsoft Agent Framework (the successor of Semantic Kernel and AutoGen).

Its pieces:
    chat client   one class per provider (OpenAI, Azure OpenAI, Microsoft Foundry, Anthropic, Ollama, ...);
                  here the OpenAI Chat Completions client pointed at our local server
    Agent         client + instructions + tools (plain typed functions)
    run()         the tool loop; FunctionInvocationConfiguration sets the step limits
    workflows     graph-based multi-agent orchestration (sequential, concurrent, handoff, group chat), Track D3.2

    python d3_agent_framework.py
"""
import asyncio, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from agent_framework import Agent
from agent_framework.openai import OpenAIChatCompletionClient

client = OpenAIChatCompletionClient(model=common.MODEL, base_url=common.BASE_URL, api_key=common.API_KEY,
                                    function_invocation_configuration={"max_iterations": 8})
agent = Agent(client=client, name="speech_stimuli_assistant", instructions=common.SYSTEM,
              tools=[common.list_stimuli, common.word_stats])


async def main():
    t0 = time.time()
    response = await agent.run(common.TASK)
    for m in response.messages:
        for c in m.contents:
            print(f"[{m.role}:{c.type}] {str(getattr(c, 'text', None) or getattr(c, 'name', '') or getattr(c, 'result', ''))[:200]}")
    print("\nFINAL:", response.text)
    print(f"correct: {common.check(response.text)}   usage: {response.usage_details}   seconds: {time.time() - t0:.0f}")


if __name__ == "__main__":
    asyncio.run(main())
