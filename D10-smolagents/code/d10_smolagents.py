"""Track D10: the common task with Hugging Face smolagents, in its two styles.

    ToolCallingAgent   the model writes JSON tool calls, like every agent so far
    CodeAgent          the model writes PYTHON CODE as its action; the tools are functions it can call,
                       loop over and combine in one step ("CodeAct", Wang et al., 2024). The code runs in
                       smolagents' restricted local interpreter (only allowed imports), or in a remote sandbox.

    python d10_smolagents.py tool      or      python d10_smolagents.py code
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from smolagents import CodeAgent, OpenAIServerModel, ToolCallingAgent, tool

model = OpenAIServerModel(model_id=common.MODEL, api_base=common.BASE_URL, api_key=common.API_KEY, temperature=0)
tools = [tool(common.list_stimuli), tool(common.word_stats)]    # smolagents needs type hints + an Args: docstring

if __name__ == "__main__":
    style = sys.argv[1] if len(sys.argv) > 1 else "tool"
    Kind = CodeAgent if style == "code" else ToolCallingAgent
    agent = Kind(tools=tools, model=model, max_steps=6, instructions=common.SYSTEM, verbosity_level=1)
    t0 = time.time()
    result = agent.run(common.TASK, return_full_result=True)
    print("\nOUTPUT:", result.output)
    print(f"state: {result.state}   correct: {common.check(str(result.output))}   "
          f"tokens in: {result.token_usage.input_tokens if result.token_usage else '?'}   seconds: {time.time() - t0:.0f}")
