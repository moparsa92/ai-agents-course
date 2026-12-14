"""Track D4: the common task with the OpenAI Agents SDK (package "openai-agents", import name "agents").

The SDK's pieces map one to one onto the C2 harness:
    Agent(...)            name + instructions (system prompt) + tools + model
    @function_tool        schema from the signature and docstring
    Runner.run_sync(...)  the loop, with max_turns as the step limit
    result.new_items      the trace: every model message, tool call and tool output

It is written for OpenAI's own models but works with any OpenAI-compatible server through
OpenAIChatCompletionsModel, which is what we use here.

    python d4_openai_agents.py
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, set_tracing_disabled

set_tracing_disabled(True)      # tracing uploads runs to OpenAI's dashboard by default; off for a local model

model = OpenAIChatCompletionsModel(model=common.MODEL,
                                   openai_client=AsyncOpenAI(base_url=common.BASE_URL, api_key=common.API_KEY))
agent = Agent(name="speech stimuli assistant", instructions=common.SYSTEM, model=model,
              tools=[function_tool(common.list_stimuli), function_tool(common.word_stats)])

if __name__ == "__main__":
    t0 = time.time()
    result = Runner.run_sync(agent, common.TASK, max_turns=8)
    for item in result.new_items:
        print(f"[{item.type}] {str(getattr(item, 'raw_item', item))[:250]}")
    print("\nFINAL:", result.final_output)
    print(f"correct: {common.check(result.final_output)}   model calls: {len(result.raw_responses)}   seconds: {time.time() - t0:.0f}")
