"""Track E4: the speech-stimulus agent published as an A2A server (A2A protocol 1.0, a2a-sdk).

Inside, it is the D4 agent (OpenAI Agents SDK, local model through llm_server.py). Outside, any A2A client
can find it from its Agent Card and send it tasks, without knowing which framework or model it uses.

    python ../../D0-framework-setup/code/llm_server.py        (other terminal)
    python a2a_speech_server.py                                 http://127.0.0.1:9999
    curl http://127.0.0.1:9999/.well-known/agent-card.json
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

import uvicorn
from a2a.helpers import get_message_text, new_task_from_user_message, new_text_message, new_text_part
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore, TaskUpdater
from a2a.types import AgentCapabilities, AgentCard, AgentInterface, AgentSkill, TaskState
from agents import Agent, OpenAIChatCompletionsModel, Runner, function_tool, set_tracing_disabled
from openai import AsyncOpenAI
from starlette.applications import Starlette

URL = "http://127.0.0.1:9999"
set_tracing_disabled(True)
inner_agent = Agent(name="speech stimuli assistant", instructions=common.SYSTEM,
                    model=OpenAIChatCompletionsModel(model=common.MODEL,
                                                     openai_client=AsyncOpenAI(base_url=common.BASE_URL, api_key=common.API_KEY)),
                    tools=[function_tool(common.list_stimuli), function_tool(common.word_stats)])


class SpeechAgentExecutor(AgentExecutor):
    """The bridge between A2A (tasks, states, artifacts) and our agent (a prompt in, text out)."""

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        task = context.current_task or new_task_from_user_message(context.message)
        if not context.current_task:
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(event_queue=event_queue, task_id=task.id, context_id=task.context_id)
        await updater.update_status(state=TaskState.TASK_STATE_WORKING, message=new_text_message("Measuring the stimulus..."))
        try:
            result = await Runner.run(inner_agent, get_message_text(context.message), max_turns=8)
            await updater.add_artifact(parts=[new_text_part(text=str(result.final_output), media_type="text/plain")],
                                       name="answer")
            await updater.update_status(state=TaskState.TASK_STATE_COMPLETED)
        except Exception as e:                                      # the caller sees a failed task, with the reason
            await updater.update_status(state=TaskState.TASK_STATE_FAILED, message=new_text_message(f"{type(e).__name__}: {e}"))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise NotImplementedError("cancel is not supported")


card = AgentCard(
    name="Speech stimulus agent",
    description="Measures the speech stimuli of EEG dataset ds004408: word counts, durations, pauses, speech rate.",
    version="1.0.0",
    default_input_modes=["text/plain"], default_output_modes=["text/plain"],
    capabilities=AgentCapabilities(streaming=True),
    supported_interfaces=[AgentInterface(protocol_binding="JSONRPC", url=URL, protocol_version="1.0")],
    skills=[AgentSkill(id="stimulus_stats", name="Stimulus statistics",
                       description="Word count, distinct words, mean word duration, pause time, duration and speech rate "
                                   "of a stimulus, computed from its forced alignment.",
                       tags=["speech", "eeg", "stimuli"], examples=["What is the speech rate of audio01?"],
                       input_modes=["text/plain"], output_modes=["text/plain"])])

handler = DefaultRequestHandler(agent_executor=SpeechAgentExecutor(), task_store=InMemoryTaskStore(), agent_card=card)
app = Starlette(routes=[*create_agent_card_routes(card), *create_jsonrpc_routes(handler, "/")])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=9999, log_level="warning")
