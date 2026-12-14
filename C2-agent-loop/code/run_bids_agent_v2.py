"""Lesson C2.3: the same model, the same task, a better harness.

Run 1 (run_bids_agent.py) failed in four ways: it counted the rows it happened to see instead of
the rows in the file, it counted the wrong tier of the TextGrid, it used the EEG recording length
as the audio length, and it repeated a call that had already failed. None of these is fixed here
by telling the model the answer. We change only three things a harness designer controls:

  1. read_text says loudly when the model has seen only part of a file;
  2. the loop warns when the model repeats a call it already made (Agent.warn_repeats);
  3. the system prompt asks for counts to be made with code and for each number to be checked
     against what it is supposed to describe.

Run:  python run_bids_agent_v2.py            (local Qwen2.5-3B-Instruct)
      python run_bids_agent_v2.py claude     (Claude, needs ANTHROPIC_API_KEY)
"""
import sys
from pathlib import Path
from mini_agent import Agent, LocalQwen, Claude, tool
from run_bids_agent import DATA, TASK, get_data, inside, list_dir, run_python


@tool()
def read_text(path: str, start_line: int = 1, n_lines: int = 60) -> str:
    """Read lines from a text file inside the dataset. Use start_line to page through long files.
    The first line of the result tells you how many lines the file has in total.

    Args:
        path: file relative to the dataset root
        start_line: first line to return, counting from 1
        n_lines: how many lines to return (at most 200)
    """
    p = inside(path)
    if not p.is_file():
        raise FileNotFoundError(f"{path!r} is not a file in the dataset")
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    n_lines = min(n_lines, 200)
    chunk = lines[start_line - 1:start_line - 1 + n_lines]
    end = start_line + len(chunk) - 1
    head = f"[lines {start_line}-{end} of {len(lines)}]"
    if start_line > 1 or end < len(lines):
        head += (f"\n[PARTIAL VIEW: the file has {len(lines)} lines and you are seeing {len(chunk)}. "
                 "Do not count things from this view; use run_python to count over the whole file.]")
    return head + "\n" + "\n".join(chunk)


SYSTEM = ("You are a careful research assistant for an EEG lab. You can only learn about the dataset "
          "through the tools. Look at files before you assume their format. Never guess a number and never "
          "count by eye: write a run_python script that reads the whole file and prints the count. "
          "If a file holds several kinds of entries (tiers, columns, channel types, silence markers), say "
          "which ones you counted and why. Before you answer, check that every number describes the thing "
          "the question asks about (the right file, the right recording, the right unit). "
          "Reply with the numbers and the file each one came from.")

if __name__ == "__main__":
    get_data()
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    model = Claude() if arg == "claude" else LocalQwen(arg) if "/" in arg else LocalQwen()   # or a Hugging Face model id
    trace = Path(__file__).resolve().parent / f"trace_v2_{model.name.split('/')[-1]}.jsonl"
    trace.unlink(missing_ok=True)

    def approve(name, args):
        print(f"\n  [approval] {name} wants to run:\n" + "\n".join("    | " + l for l in args.get("code", "").splitlines()))
        return True

    agent = Agent(model, [list_dir, read_text, run_python], SYSTEM, max_steps=12, approve=approve,
                  trace_file=str(trace), warn_repeats=True)
    answer = agent.run(TASK)
    print("\n" + "=" * 80 + "\nFINAL ANSWER:\n" + answer)
    steps = [e for e in agent.log if e["event"] == "model"]
    print(f"\n{len(steps)} model calls, {sum(e['usage']['input_tokens'] for e in steps):,} input tokens, "
          f"{sum(e['usage']['output_tokens'] for e in steps):,} output tokens in total. Trace: {trace.name}")
