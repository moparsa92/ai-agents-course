"""Lesson C2.2: run the mini_agent harness on a real BIDS EEG dataset (OpenNeuro ds004408).

The agent gets three general tools (list a folder, read part of a text file, run Python)
and one research question. Nothing about TextGrid files or BIDS is hard-coded in the tools.

Run:  python run_bids_agent.py              (local Qwen2.5-3B-Instruct, about 6 GB, CPU is fine)
      python run_bids_agent.py claude       (Claude, needs ANTHROPIC_API_KEY)
Needs: pip install torch transformers   (and anthropic for the Claude backend)
"""
import subprocess, sys, urllib.request
from pathlib import Path
from mini_agent import Agent, LocalQwen, Claude, tool

DATA = Path(__file__).resolve().parent / "data" / "ds004408"
FILES = ["README", "dataset_description.json", "stimuli/audio01.TextGrid",
         "sub-001/eeg/sub-001_task-listening_run-01_eeg.json",
         "sub-001/eeg/sub-001_task-listening_run-01_channels.tsv"]


def get_data():
    """Download the five small files the task needs from OpenNeuro's public storage (CC0)."""
    for f in FILES:
        p = DATA / f
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(f"https://s3.amazonaws.com/openneuro.org/ds004408/{f}", p)


def inside(path: str) -> Path:
    """Resolve a path and refuse anything outside the dataset folder."""
    p = (DATA / path).resolve()
    if DATA.resolve() not in [p, *p.parents]:
        raise PermissionError(f"{path!r} is outside the dataset folder")
    return p


@tool()
def list_dir(path: str = ".") -> str:
    """List the files and folders at a path inside the dataset, with file sizes in bytes.

    Args:
        path: folder relative to the dataset root, for example "sub-001/eeg"
    """
    p = inside(path)
    if not p.is_dir():
        raise FileNotFoundError(f"{path!r} is not a folder in the dataset")
    return "\n".join(f"{'[dir] ' if c.is_dir() else ''}{c.relative_to(DATA)}"
                     f"{'' if c.is_dir() else f'  ({c.stat().st_size} bytes)'}" for c in sorted(p.iterdir()))


@tool()
def read_text(path: str, start_line: int = 1, n_lines: int = 60) -> str:
    """Read lines from a text file inside the dataset. Use start_line to page through long files.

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
    return f"[lines {start_line}-{start_line + len(chunk) - 1} of {len(lines)}]\n" + "\n".join(chunk)


@tool(needs_approval=True)
def run_python(code: str) -> str:
    """Run a short Python script with the dataset root as the working folder and return what it prints.
    Use it for counting and arithmetic on file contents. Only the standard library is available.

    Args:
        code: the complete Python script; print() the results you need
    """
    r = subprocess.run([sys.executable, "-I", "-c", code], cwd=DATA, capture_output=True, text=True, timeout=30)
    return (r.stdout + (f"\n[stderr]\n{r.stderr}" if r.stderr else "")).strip() or "[no output: did you print()?]"


SYSTEM = ("You are a careful research assistant for an EEG lab. You can only learn about the dataset "
          "through the tools. Look at files before you assume their format. Never guess a number: "
          "count or compute it with a tool. When you have the answer, reply with the numbers and say "
          "which file each one came from.")

TASK = ("The folder is OpenNeuro dataset ds004408. Answer three questions: "
        "(1) What is the sampling rate and the number of EEG channels of sub-001, run 1? "
        "(2) How many words are spoken in the stimulus audio01, according to its TextGrid? "
        "(3) What is the speech rate of audio01 in words per minute?")

if __name__ == "__main__":
    get_data()
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    model = Claude() if arg == "claude" else LocalQwen(arg) if "/" in arg else LocalQwen()   # or a Hugging Face model id
    trace = Path(__file__).resolve().parent / f"trace_{model.name.split('/')[-1]}.jsonl"
    trace.unlink(missing_ok=True)

    def approve(name, args):                       # in a real session you would type y or n
        print(f"\n  [approval] {name} wants to run:\n" + "\n".join("    | " + l for l in args.get("code", "").splitlines()))
        return True                                # auto-approved here so the run can be repeated

    agent = Agent(model, [list_dir, read_text, run_python], SYSTEM, max_steps=12, approve=approve, trace_file=str(trace))
    answer = agent.run(TASK)
    print("\n" + "=" * 80 + "\nFINAL ANSWER:\n" + answer)
    steps = [e for e in agent.log if e["event"] == "model"]
    print(f"\n{len(steps)} model calls, {sum(e['usage']['input_tokens'] for e in steps):,} input tokens, "
          f"{sum(e['usage']['output_tokens'] for e in steps):,} output tokens in total. Trace: {trace.name}")
