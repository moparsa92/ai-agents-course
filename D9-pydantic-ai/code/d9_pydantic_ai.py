"""Track D9: the common task with PydanticAI, returning a TYPED answer instead of free text.

PydanticAI's main idea: an agent's output can be a Pydantic model. The framework turns the model's
fields into a schema, makes the LLM return data that fits it (as a final "tool call"), validates it,
and asks the LLM to try again if validation fails. Your code then receives a Python object, not a
sentence to parse with regular expressions.

    python d9_pydantic_ai.py
"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "D0-framework-setup" / "code"))
import common

from pydantic import BaseModel, Field
from pydantic_ai import Agent, UsageLimits, capture_run_messages
from pydantic_ai.exceptions import UnexpectedModelBehavior
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider


class StimulusAnswer(BaseModel):
    stimuli: list[str] = Field(description="all stimulus file names")
    words: int = Field(description="number of words in audio01")
    words_per_minute: float = Field(description="speech rate of audio01 in words per minute")


model = OpenAIChatModel(common.MODEL, provider=OpenAIProvider(base_url=common.BASE_URL, api_key=common.API_KEY))
agent = Agent(model, instructions=common.SYSTEM, output_type=StimulusAnswer, retries=2,
              tools=[common.list_stimuli, common.word_stats])

if __name__ == "__main__":
    t0 = time.time()
    with capture_run_messages() as messages:          # keeps the trace even if the run fails
        try:
            result = agent.run_sync(common.TASK, usage_limits=UsageLimits(request_limit=8))
            out, requests = result.output, result.usage().requests
        except UnexpectedModelBehavior as e:
            out, requests = None, None
            print("RUN FAILED:", e)
    for m in messages:
        for p in m.parts:
            print(f"[{p.part_kind}] {str(getattr(p, 'content', None) or getattr(p, 'args', ''))[:200]}")
    print("\nOUTPUT:", repr(out))
    ok = out is not None and out.words == 581 and abs(out.words_per_minute - 196.35) < 0.06
    print(f"correct: {ok}   requests: {requests}   seconds: {time.time() - t0:.0f}")
