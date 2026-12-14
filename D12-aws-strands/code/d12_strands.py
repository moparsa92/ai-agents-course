"""Track D12: the common task with Strands Agents, AWS's open-source agent SDK.

Strands is "model-driven": you give the model a prompt and tools, and the SDK's event loop runs until
the model stops calling tools (the C2 loop, again). Its default model provider is Amazon Bedrock; it also
supports Anthropic, OpenAI-compatible servers, Ollama, LiteLLM and others. Agents built with it can be
deployed to Amazon Bedrock AgentCore (Track E1).

    python d12_strands.py
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from strands import Agent, tool
from strands.models.openai import OpenAIModel

model = OpenAIModel(client_args={"base_url": common.BASE_URL, "api_key": common.API_KEY},
                    model_id=common.MODEL, params={"temperature": 0, "max_tokens": 600})
agent = Agent(model=model, system_prompt=common.SYSTEM, tools=[tool(common.list_stimuli), tool(common.word_stats)],
              callback_handler=None)          # None: don't stream text to the terminal; we print the trace ourselves

if __name__ == "__main__":
    t0 = time.time()
    result = agent(common.TASK)
    for m in agent.messages:
        for block in m["content"]:
            kind = next(iter(block))
            print(f"[{m['role']}:{kind}] {str(block[kind])[:200]}")
    answer = str(result)
    print("\nFINAL:", answer)
    u = result.metrics.accumulated_usage
    print(f"correct: {common.check(answer)}   cycles: {result.metrics.cycle_count}   "
          f"tokens in: {u['inputTokens']}   seconds: {time.time() - t0:.0f}")
