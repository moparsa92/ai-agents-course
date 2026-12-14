"""Lesson C2.3, run 3: give the agent a map before it starts.

Run 2 spent most of its steps looking for a folder that does not exist (sub-001/sounds) and never
listed the dataset root. Coding agents such as Claude Code and Cursor do not start blind: the
harness puts a short picture of the workspace into the first message. We do the same here: the
file tree (names and sizes only, no contents) goes in front of the task. Everything else is run 2.

Run:  python run_bids_agent_v3.py            (local Qwen2.5-3B-Instruct)
      python run_bids_agent_v3.py claude     (Claude, needs ANTHROPIC_API_KEY)
      python run_bids_agent_v3.py Qwen/Qwen3-4B-Instruct-2507   (any Qwen-style local model)
"""
import sys
from pathlib import Path
from mini_agent import Agent, LocalQwen, Claude
from run_bids_agent import DATA, TASK, get_data, list_dir, run_python
from run_bids_agent_v2 import SYSTEM, read_text


def file_tree() -> str:
    """Every file in the dataset with its size: the 'map' the agent receives up front."""
    return "\n".join(f"{p.relative_to(DATA)}  ({p.stat().st_size} bytes)"
                     for p in sorted(DATA.rglob("*")) if p.is_file())


if __name__ == "__main__":
    get_data()
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    model = Claude() if arg == "claude" else LocalQwen(arg) if "/" in arg else LocalQwen()   # or a Hugging Face model id
    trace = Path(__file__).resolve().parent / f"trace_v3_{model.name.split('/')[-1]}.jsonl"
    trace.unlink(missing_ok=True)

    def approve(name, args):
        print(f"\n  [approval] {name} wants to run:\n" + "\n".join("    | " + l for l in args.get("code", "").splitlines()))
        return True

    task = f"Files in the dataset folder:\n{file_tree()}\n\n{TASK}"
    agent = Agent(model, [list_dir, read_text, run_python], SYSTEM, max_steps=12, approve=approve,
                  trace_file=str(trace), warn_repeats=True)
    answer = agent.run(task)
    print("\n" + "=" * 80 + "\nFINAL ANSWER:\n" + answer)
    steps = [e for e in agent.log if e["event"] == "model"]
    print(f"\n{len(steps)} model calls, {sum(e['usage']['input_tokens'] for e in steps):,} input tokens, "
          f"{sum(e['usage']['output_tokens'] for e in steps):,} output tokens in total. Trace: {trace.name}")
