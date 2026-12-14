"""Track D8: the common task with LlamaIndex's FunctionAgent.

LlamaIndex started as a library for retrieval (C3: loading documents, chunking, embedding, indexes,
query engines) and grew an agent layer on top. Agents are "workflows": event-driven steps
(LLM call -> tool calls -> LLM call ...) that you can stream and inspect. A query engine over your
documents can itself be given to an agent as a tool, which is LlamaIndex's typical pattern.

    python d8_llamaindex.py
"""
import asyncio, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from llama_index.core.agent.workflow import AgentOutput, FunctionAgent, ToolCallResult
from llama_index.core.tools import FunctionTool
from llama_index.llms.openai_like import OpenAILike

llm = OpenAILike(model=common.MODEL, api_base=common.BASE_URL, api_key=common.API_KEY, temperature=0,
                 is_chat_model=True, is_function_calling_model=True, context_window=32000)
agent = FunctionAgent(tools=[FunctionTool.from_defaults(common.list_stimuli), FunctionTool.from_defaults(common.word_stats)],
                      llm=llm, system_prompt=common.SYSTEM)


async def main():
    t0 = time.time()
    handler = agent.run(user_msg=common.TASK, max_iterations=8)
    calls = 0
    async for ev in handler.stream_events():                 # every step of the workflow, as it happens
        if isinstance(ev, ToolCallResult):
            print(f"[tool] {ev.tool_name}({ev.tool_kwargs}) -> {str(ev.tool_output)[:150]}")
        elif isinstance(ev, AgentOutput):
            calls += 1
            print(f"[llm] tool calls: {[t.tool_name for t in ev.tool_calls]}  text: {str(ev.response.content)[:150]}")
    answer = str(await handler)
    print("\nFINAL:", answer)
    print(f"correct: {common.check(answer)}   llm calls: {calls}   seconds: {time.time() - t0:.0f}")


if __name__ == "__main__":
    asyncio.run(main())
