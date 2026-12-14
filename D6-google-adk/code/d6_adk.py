"""Track D6: the common task with Google's Agent Development Kit (ADK).

ADK's pieces:
    LlmAgent      model + instruction + tools (plain Python functions become tools)
    Runner        runs the agent inside a SESSION; every step is an EVENT stored in the session
    Session       the conversation and its state; InMemoryRunner keeps it in memory, production uses a database
    LiteLlm       lets ADK use non-Gemini models; with Gemini you would just write model="gemini-..."

ADK also has workflow agents (SequentialAgent, ParallelAgent, LoopAgent), a local web UI (`adk web`),
built-in evaluation (`adk eval`), and deploys to Google Cloud's agent platform (Track E3).

    python d6_adk.py
"""
import asyncio, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from google.adk.agents import LlmAgent
from google.adk.agents.run_config import RunConfig
from google.adk.models.lite_llm import LiteLlm
from google.adk.runners import InMemoryRunner
from google.genai import types

agent = LlmAgent(name="speech_stimuli_assistant", instruction=common.SYSTEM,
                 model=LiteLlm(model=f"openai/{common.MODEL}", api_base=common.BASE_URL, api_key=common.API_KEY, temperature=0),
                 tools=[common.list_stimuli, common.word_stats])


async def main():
    runner = InMemoryRunner(agent=agent, app_name="d6")
    session = await runner.session_service.create_session(app_name="d6", user_id="student")
    t0, answer, llm_events = time.time(), "", 0
    async for event in runner.run_async(user_id="student", session_id=session.id, run_config=RunConfig(max_llm_calls=8),
                                        new_message=types.Content(role="user", parts=[types.Part(text=common.TASK)])):
        for fc in event.get_function_calls():
            llm_events += 1
            print(f"[{event.author}] call {fc.name}({dict(fc.args or {})})")
        for fr in event.get_function_responses():
            print(f"[tool] {fr.name} -> {str(fr.response)[:150]}")
        if event.is_final_response() and event.content and event.content.parts:
            llm_events += 1
            answer = "".join(p.text or "" for p in event.content.parts)
    print("\nFINAL:", answer)
    print(f"correct: {common.check(answer)}   events in session: {len((await runner.session_service.get_session(app_name='d6', user_id='student', session_id=session.id)).events)}   seconds: {time.time() - t0:.0f}")


if __name__ == "__main__":
    asyncio.run(main())
