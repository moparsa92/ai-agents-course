"""Lesson C2.3, run 5: move the exact work out of the model and into tools.

After four runs the pattern is clear. The models find the right files, but they count by eye,
count the wrong thing, or miss that a TextGrid "words" tier also holds silence markers.
Prompts did not fix that. Here we add two small tools that do the exact part in code and
report it in a way that is hard to misread:

  table_summary(path)     rows, columns, and how often each value appears in short columns
  textgrid_summary(path)  every tier with its interval count, the labels that look like
                          silence or pauses, and the speaking time without them

The tools know nothing about this question. They would help with any BIDS table or any
Praat TextGrid, which is what makes them good tools rather than a hidden answer.

Run:  python run_bids_agent_v4.py Qwen/Qwen3-4B-Instruct-2507
      python run_bids_agent_v4.py Qwen/Qwen3-4B-Instruct-2507 --define   (run 6: the task defines speech rate)
      python run_bids_agent_v4.py claude
"""
import csv, re, sys
from collections import Counter
from pathlib import Path
from mini_agent import Agent, LocalQwen, Claude, tool
from run_bids_agent import DATA, TASK, get_data, inside, list_dir, run_python
from run_bids_agent_v2 import SYSTEM, read_text
from run_bids_agent_v3 import file_tree

# Run 6 adds one sentence to the task: the definition the person asking had in mind all along.
DEFINITION = (" Speech rate here means the number of words divided by the total duration of the audio, "
              "pauses included (not articulation rate). Do the arithmetic with run_python.")

PAUSE_LABELS = {"", "sp", "sil", "<sil>", "spn", "pau", "#", "<p:>"}   # common aligner silence/pause labels


@tool()
def table_summary(path: str) -> str:
    """Summarise a tab-separated table (for example a BIDS channels.tsv or events.tsv): the number of
    data rows, the column names, and for each column with few distinct values, how often each value occurs.

    Args:
        path: .tsv file relative to the dataset root
    """
    p = inside(path)
    if not p.is_file():
        raise FileNotFoundError(f"{path!r} is not a file in the dataset")
    rows = list(csv.DictReader(p.open(encoding="utf-8"), delimiter="\t"))
    out = [f"{len(rows)} data rows (the header line is not counted)", f"columns: {list(rows[0]) if rows else []}"]
    for col in (rows[0] if rows else []):
        counts = Counter(r[col] for r in rows)
        if len(counts) <= 10:
            out.append(f"{col}: " + ", ".join(f"{v!r} x{n}" for v, n in counts.most_common()))
    return "\n".join(out)


@tool()
def textgrid_summary(path: str) -> str:
    """Summarise a Praat TextGrid (long text format): total duration, and for each interval tier the number
    of intervals, how many of them are silence or pause labels (such as sp, sil or empty), the number of
    labelled non-pause intervals, and the time covered by those non-pause intervals.

    Args:
        path: .TextGrid file relative to the dataset root
    """
    p = inside(path)
    if not p.is_file():
        raise FileNotFoundError(f"{path!r} is not a file in the dataset")
    text = p.read_text(encoding="utf-8", errors="replace")
    total = float(re.search(r"^xmax = ([\d.]+)", text, re.M).group(1))
    out = [f"total duration: {total:.2f} s"]
    for tier in re.split(r"\n\s*item \[\d+\]:", text)[1:]:
        name = re.search(r'name = "(.*)"', tier).group(1)
        iv = re.findall(r'xmin = ([\d.]+)\s*\n\s*xmax = ([\d.]+)\s*\n\s*text = "(.*)"', tier)
        pauses = Counter(t.strip() for _, _, t in iv if t.strip().lower() in PAUSE_LABELS)
        speech = [(float(a), float(b)) for a, b, t in iv if t.strip().lower() not in PAUSE_LABELS]
        out.append(f"tier {name!r}: {len(iv)} intervals; pause/silence labels: "
                   f"{dict(pauses) or 'none'}; non-pause intervals: {len(speech)}; "
                   f"time in non-pause intervals: {sum(b - a for a, b in speech):.2f} s")
    return "\n".join(out)


if __name__ == "__main__":
    get_data()
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    model = Claude() if arg == "claude" else LocalQwen(arg) if "/" in arg else LocalQwen()
    define = "--define" in sys.argv
    trace = Path(__file__).resolve().parent / f"trace_v4{'_defined' if define else ''}_{model.name.split('/')[-1]}.jsonl"
    trace.unlink(missing_ok=True)

    def approve(name, args):
        print(f"\n  [approval] {name} wants to run:\n" + "\n".join("    | " + l for l in args.get("code", "").splitlines()))
        return True

    task = f"Files in the dataset folder:\n{file_tree()}\n\n{TASK}" + (DEFINITION if define else "")
    agent = Agent(model, [list_dir, read_text, table_summary, textgrid_summary, run_python], SYSTEM, max_steps=12,
                  approve=approve, trace_file=str(trace), warn_repeats=True)
    answer = agent.run(task)
    print("\n" + "=" * 80 + "\nFINAL ANSWER:\n" + answer)
    steps = [e for e in agent.log if e["event"] == "model"]
    print(f"\n{len(steps)} model calls, {sum(e['usage']['input_tokens'] for e in steps):,} input tokens, "
          f"{sum(e['usage']['output_tokens'] for e in steps):,} output tokens in total. Trace: {trace.name}")
