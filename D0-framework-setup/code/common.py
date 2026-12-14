"""The one task every Track D framework solves, with the same two tools, so the frameworks can be compared.

Each tool is a plain, typed Python function with a docstring. Every framework in Track D can turn such a
function into a tool schema (C2.1 showed how): that is why we keep them framework-free here and only wrap
them in each lesson.
"""
import json, os, re, statistics, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "C4-planning-and-reasoning" / "code"))
from tg import read_tier

DATA = Path(os.environ.get("SPEECH_DATA", ROOT / "C2-agent-loop" / "code" / "data" / "ds004408")).resolve()
BASE_URL = os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1")      # llm_server.py, or any OpenAI-compatible server
API_KEY = os.environ.get("LLM_API_KEY", "local")
MODEL = os.environ.get("LLM_MODEL", "local")

SYSTEM = ("You answer questions about the speech stimuli of an EEG dataset. Use the tools; never guess numbers. "
          "Give a short final answer with the numbers.")
TASK = "Which stimulus files are there, and for audio01: how many words does it have and what is its speech rate in words per minute?"
PAUSES = {"sp", "sil", ""}


def list_stimuli() -> str:
    """List the stimulus TextGrid files (word and phone alignments of the audiobook chapters)."""
    return "\n".join(sorted(p.name for p in (DATA / "stimuli").glob("*.TextGrid")))


def word_stats(stimulus: str) -> str:
    """Word statistics for one stimulus: word count, distinct words, mean word duration, pause time,
    total duration and speech rate in words per minute. Pause labels are not counted as words.

    Args:
        stimulus: TextGrid file name from list_stimuli, for example "audio01.TextGrid"
    """
    path = (DATA / "stimuli" / stimulus).resolve()
    if path.parent != (DATA / "stimuli") or not path.is_file():
        raise FileNotFoundError(f"{stimulus!r} is not a stimulus; use list_stimuli")
    tier = read_tier(path, "words")
    words = [(a, b, t) for a, b, t in tier if t.strip().lower() not in PAUSES]
    total = tier[-1][1] - tier[0][0]
    return json.dumps({"words": len(words), "distinct_words": len({t.lower() for *_, t in words}),
                       "mean_word_ms": round(1000 * statistics.mean(b - a for a, b, _ in words), 1),
                       "pause_seconds": round(sum(b - a for a, b, t in tier if t.strip().lower() in PAUSES), 2),
                       "total_seconds": round(total, 2), "words_per_minute": round(len(words) / total * 60, 2)})


def check(answer: str) -> bool:
    """Correct if the answer contains 581 and 196.35 (or 196.3/196.4)."""
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", (answer or "").replace(",", ""))]
    return 581 in nums and any(abs(n - 196.35) < 0.06 for n in nums)
