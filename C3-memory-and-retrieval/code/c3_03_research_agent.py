"""Lesson C3.3: agentic retrieval and long-term memory with the C2 harness.

The agent gets the hybrid search engine from C3.2 as a tool, a tool to read one README, and a
small long-term memory: a Markdown file it can append to and read back in a later session.

Session 1 asks it to find EEG datasets recorded during imagined or inner speech; we score the
dataset ids it reports against the hand-made labels of C3.2. Session 2 is a NEW agent with an
empty context that is asked what was found last time; only the memory file connects the two.

Run:  python c3_03_research_agent.py                 (Qwen3-4B-Instruct-2507 on the CPU)
      python c3_03_research_agent.py --auto-memory   (the harness, not the model, saves the final answer)
      python c3_03_research_agent.py claude          (Claude, needs ANTHROPIC_API_KEY)
"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, Claude, LocalQwen, tool
from openneuro_search import Index, download_corpus, load_docs
from c3_02_search_eval import QRELS

download_corpus()
DOCS = load_docs()
BY_ID = {d["id"]: d for d in DOCS}
INDEX = Index(DOCS)
MEMORY = Path(__file__).resolve().parent / "memory.md"


@tool()
def search_datasets(query: str) -> str:
    """Search the READMEs of all OpenNeuro datasets (hybrid keyword + meaning search) and return the
    best 8 matches as: id, title, and the start of the README. Try several phrasings, including the
    technical terms a dataset author would use.

    Args:
        query: what to look for, in plain words or technical terms
    """
    lines = []
    for d in INDEX.search(query, "hybrid", k=8):
        start = re.sub(r"\s+", " ", d["text"])[:220]
        lines.append(f"{d['id']} | {d['name'][:100]} | {start}")
    return "\n".join(lines)


@tool()
def read_readme(dataset_id: str, start_char: int = 0) -> str:
    """Read 2,000 characters of one dataset's README, to check what was really recorded.

    Args:
        dataset_id: an OpenNeuro id such as "ds004408"
        start_char: where to start reading, for long READMEs
    """
    d = BY_ID.get(dataset_id)
    if d is None:
        raise KeyError(f"{dataset_id!r} is not in the index; ids look like 'ds004408'")
    t = d["text"]
    return f"[{d['id']}: {d['name']}; characters {start_char}-{min(len(t), start_char + 2000)} of {len(t)}]\n" \
           + t[start_char:start_char + 2000]


@tool()
def remember(note: str) -> str:
    """Save a note to long-term memory. Notes survive after this conversation ends and can be read
    in a later session with recall. Save findings, not plans.

    Args:
        note: the text to keep, for example a list of dataset ids with one line each
    """
    with open(MEMORY, "a", encoding="utf-8") as f:
        f.write(note.strip() + "\n\n")
    return f"Saved ({len(note)} characters)."


@tool()
def recall() -> str:
    """Read everything saved in long-term memory by earlier sessions."""
    return MEMORY.read_text(encoding="utf-8") if MEMORY.exists() else "(memory is empty)"


SYSTEM = ("You are a research assistant who finds open neuroscience datasets. Use search_datasets with several "
          "phrasings, open a README with read_readme when the title alone does not show what was recorded, and "
          "report only datasets you have evidence for. Give each dataset as its id (dsXXXXXX) and one line.")

TASK_1 = ("Find OpenNeuro datasets in which EEG was recorded while people imagined speaking, or used inner or "
          "covert speech (EEG combined with other methods is fine). List the dataset ids with one line each. "
          "When you are done, save the list with remember.")
TASK_2 = "In an earlier session you searched for inner-speech EEG datasets. Which dataset ids did you find?"


def ids_in(text):
    return set(re.findall(r"ds\d{6}", text))


if __name__ == "__main__":
    model = Claude() if "claude" in sys.argv else LocalQwen("Qwen/Qwen3-4B-Instruct-2507")
    auto = "--auto-memory" in sys.argv
    tag = model.name.split("/")[-1] + ("_auto" if auto else "")
    MEMORY.unlink(missing_ok=True)
    tools = [search_datasets, read_readme, remember, recall]
    approve = lambda name, args: True

    print("=" * 30, "SESSION 1")
    a1 = Agent(model, tools, SYSTEM, max_steps=14, approve=approve, trace_file=f"trace_c3_session1_{tag}.jsonl", warn_repeats=True)
    Path(a1.trace_file).unlink(missing_ok=True)
    ans1 = a1.run(TASK_1)
    print("\nANSWER 1:\n" + ans1)
    if auto:                      # memory written by code: it happens every time, whatever the model decides
        remember.fn(f"Session 1 task: {TASK_1}\nSession 1 answer:\n{ans1}")
    rel = QRELS["brain activity while people imagine speaking words without saying them out loud"] - {"ds001525"}  # EEG only
    found = ids_in(ans1)
    print(f"\nScore: {len(found & rel)} of {len(rel)} labelled datasets found; "
          f"{len(found - rel)} reported that are not in the labels: {sorted(found - rel)}")
    print("Memory file now holds:\n" + (MEMORY.read_text() if MEMORY.exists() else "(nothing)"))

    print("=" * 30, "SESSION 2 (new agent, empty context)")
    a2 = Agent(model, tools, SYSTEM, max_steps=4, approve=approve, trace_file=f"trace_c3_session2_{tag}.jsonl")
    Path(a2.trace_file).unlink(missing_ok=True)
    ans2 = a2.run(TASK_2)
    print("\nANSWER 2:\n" + ans2)
    print(f"\nSession 2 recalled {len(ids_in(ans2) & found)} of the {len(found)} ids from session 1.")
