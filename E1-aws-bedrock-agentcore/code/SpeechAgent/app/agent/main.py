import json, statistics
from functools import lru_cache
from pathlib import Path

from strands import Agent, tool
from strands.agent.conversation_manager.null_conversation_manager import NullConversationManager
from bedrock_agentcore.runtime import BedrockAgentCoreApp
from model.load import load_model
from parse import parse_payload
from tg import read_tier
from memory.session import get_memory_session_manager

DEFAULT_SYSTEM_PROMPT = ("You answer questions about the speech stimuli of an EEG dataset. Use the tools; never guess "
                         "numbers. Give a short final answer with the numbers.")

STIMULI = Path(__file__).resolve().parent / "stimuli"      # shipped inside the code bundle (CC0 data, 180 KB)
PAUSES = {"sp", "sil", ""}


@tool
def list_stimuli() -> str:
    """List the stimulus TextGrid files (word and phone alignments of the audiobook chapters)."""
    return "\n".join(sorted(p.name for p in STIMULI.glob("*.TextGrid")))


@tool
def word_stats(stimulus: str) -> str:
    """Word statistics for one stimulus: word count, distinct words, mean word duration, pause time,
    total duration and speech rate in words per minute. Pause labels are not counted as words.

    Args:
        stimulus: TextGrid file name from list_stimuli, for example "audio01.TextGrid"
    """
    path = (STIMULI / stimulus).resolve()
    if path.parent != STIMULI or not path.is_file():
        raise FileNotFoundError(f"{stimulus!r} is not a stimulus; use list_stimuli")
    tier = read_tier(path, "words")
    words = [(a, b, t) for a, b, t in tier if t.strip().lower() not in PAUSES]
    total = tier[-1][1] - tier[0][0]
    return json.dumps({"words": len(words), "distinct_words": len({t.lower() for *_, t in words}),
                       "mean_word_ms": round(1000 * statistics.mean(b - a for a, b, _ in words), 1),
                       "pause_seconds": round(sum(b - a for a, b, t in tier if t.strip().lower() in PAUSES), 2),
                       "total_seconds": round(total, 2), "words_per_minute": round(len(words) / total * 60, 2)})


tools = [list_stimuli, word_stats]

def _make_conversation_manager():
    return NullConversationManager()

@lru_cache(maxsize=128)
def _get_agent(session_id: str, actor_id: str) -> Agent:
    """Given a session_id and actor_id, return or construct the corresponding Strands agent.
    Note: caching helps avoid repeated identity fetches on non-bedrock model loads
    and supports in-memory session management for local dev."""
    return Agent(
        model=load_model(),
        session_manager=get_memory_session_manager(session_id, actor_id),
        conversation_manager=_make_conversation_manager(),
        system_prompt=DEFAULT_SYSTEM_PROMPT,
        tools=tools,
    )

def create_app():
    app = BedrockAgentCoreApp()
    log = app.logger

    @app.entrypoint
    async def invoke(payload, context):
        log.info("Invoking Agent.....")

        session_id = getattr(context, "session_id", None) or "default-session"
        prompt, actor_id = parse_payload(payload)

        log.info(f"Invoking with session_id={session_id} and actor_id={actor_id}")
        agent = _get_agent(session_id, actor_id)

        async for event in agent.stream_async(prompt):
            if not isinstance(event, dict) or "event" not in event:
                continue
            cbs = event["event"].get("contentBlockStart")
            if cbs is not None and not cbs.get("start"):
                continue
            yield event

    return app

app = create_app()
if __name__ == "__main__":
    app.run()
