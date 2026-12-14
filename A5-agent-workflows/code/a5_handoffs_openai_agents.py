"""A5.4: handoffs and agents-as-tools with the OpenAI Agents SDK (pip install openai-agents),
running on the local model from D0 (or any OpenAI-compatible endpoint).

A lab help desk:
    triage --handoff--> data_steward   (owns questions about where data is and how it is shared)
           --handoff--> stats_helper    (owns questions about analysis); it can call
                                          units_checker as a TOOL and gets the answer back

Handoff: control moves; the specialist answers the user.  Agent as tool: control stays;
the caller gets a result and carries on. The run's last_agent tells you who ended up answering.

    python ../../D0-framework-setup/code/llm_server.py &
    python a5_handoffs_openai_agents.py
"""
import asyncio, os

from openai import AsyncOpenAI
from agents import Agent, OpenAIChatCompletionsModel, Runner, set_tracing_disabled

set_tracing_disabled(True)        # tracing would send run data to OpenAI's dashboard; off for a local run
model = OpenAIChatCompletionsModel(
    model=os.environ.get("LLM_MODEL", "local"),
    openai_client=AsyncOpenAI(base_url=os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1"),
                              api_key=os.environ.get("LLM_API_KEY", "local")))

units_checker = Agent(name="units_checker", model=model, instructions=(
    "You check units in EEG analysis. Given a quantity, say in one sentence which unit it should be in "
    "and the typical range."))

data_steward = Agent(name="data_steward", model=model,
                     handoff_description="Questions about where data is stored, BIDS, sharing and consent.",
                     instructions="You are the lab's data steward. Answer in at most three sentences.")

stats_helper = Agent(name="stats_helper", model=model,
                     handoff_description="Questions about analysis methods, statistics and units.",
                     instructions=("You help with EEG analysis. If units matter, call the units_checker tool first. "
                                   "Answer in at most three sentences."),
                     tools=[units_checker.as_tool(tool_name="units_checker",
                                                  tool_description="Checks the unit and typical range of an EEG quantity.")])

triage = Agent(name="triage", model=model, handoffs=[data_steward, stats_helper], instructions=(
    "You route questions from lab members. Do not answer yourself. Hand off to data_steward for data storage, "
    "BIDS and sharing questions, and to stats_helper for analysis questions."))

QUESTIONS = ["Can I share the raw EEG of my speech study on OpenNeuro if consent said 'research use only'?",
             "My TRF weights are around 1e-6. Is that a sensible size if the EEG is in volts?"]


async def main():
    for q in QUESTIONS:
        result = await Runner.run(triage, q, max_turns=6)
        print(f"\nQ: {q}\nanswered by: {result.last_agent.name}\nA: {result.final_output}")
        for item in result.new_items:
            print("   ", type(item).__name__, getattr(getattr(item, "agent", None), "name", ""))


asyncio.run(main())
