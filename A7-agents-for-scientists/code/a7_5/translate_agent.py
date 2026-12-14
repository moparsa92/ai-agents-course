"""A7.5: an agent translates legacy_trf_prep.m into Python and keeps going until the test passes.

The agent can read files, write trf_prep.py, and run the test. It cannot change the test or the
MATLAB output: the test is the specification. Uses the local model by default (Course D0).

    octave --no-gui legacy_trf_prep.m        # once, makes matlab_out.mat (or run it in MATLAB)
    python translate_agent.py                # the agent's attempts are saved in out/attempts/
"""
import argparse, os, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "C2-agent-loop" / "code"))
sys.path.insert(0, str(HERE.parent / "a7_2"))
from mini_agent import Agent, tool            # noqa: E402
from eeg_agent import OpenAICompatible        # noqa: E402

OUT = HERE / "out"
ATTEMPTS = OUT / "attempts"
N = {"write": 0}


@tool()
def read_file(path: str) -> str:
    """Read legacy_trf_prep.m, test_equivalence.py or trf_prep.py.

    Args:
        path: the file name
    """
    if path not in ("legacy_trf_prep.m", "test_equivalence.py", "trf_prep.py"):
        return "Error: you may read only legacy_trf_prep.m, test_equivalence.py and trf_prep.py"
    return (HERE / path).read_text(encoding="utf-8")


@tool()
def write_translation(code: str) -> str:
    """Write the complete Python translation to trf_prep.py (it replaces the previous version).

    Args:
        code: the full content of trf_prep.py
    """
    N["write"] += 1
    (HERE / "trf_prep.py").write_text(code, encoding="utf-8")
    shutil.copy(HERE / "trf_prep.py", ATTEMPTS / f"trf_prep_{N['write']:02d}.py")
    return f"written ({len(code.splitlines())} lines), saved as attempt {N['write']}"


@tool()
def run_test() -> str:
    """Run test_equivalence.py, which runs trf_prep.py and compares its output with the MATLAB output."""
    p = subprocess.run([sys.executable, "test_equivalence.py"], cwd=HERE, capture_output=True, text=True, timeout=400)
    return (p.stdout + p.stderr)[-2500:]


SYSTEM = """You translate MATLAB analysis scripts into Python (numpy and scipy) for a neuroscience lab.
Read the MATLAB script and the test first. Translate line by line, keeping the same order of steps.
MATLAB and Python differ in ways that change numbers: 1-based versus 0-based indexing, std normalising
by N-1 versus N, filtfilt padding, and resample filter design. Check each of these.
After every change, run the test. Stop only when it prints PASS, and then explain what you had to fix."""

TASK = """Translate legacy_trf_prep.m into trf_prep.py. It must read eeg_segment.mat with scipy.io.loadmat and
save python_out.npz with np.savez containing xc, peak and peak_lat_ms, the same quantities as the MATLAB script.
The test test_equivalence.py decides whether you are done."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default=os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1"))
    ap.add_argument("--model", default=os.environ.get("LLM_MODEL", "local"))
    ap.add_argument("--max-steps", type=int, default=14)
    a = ap.parse_args()
    ATTEMPTS.mkdir(parents=True, exist_ok=True)
    (HERE / "trf_prep.py").unlink(missing_ok=True)
    trace = OUT / "trace.jsonl"
    trace.unlink(missing_ok=True)
    agent = Agent(OpenAICompatible(a.base_url, a.model), [read_file, write_translation, run_test], SYSTEM,
                  max_steps=a.max_steps, trace_file=str(trace), warn_repeats=True)
    t0 = time.time()
    answer = agent.run(TASK)
    (OUT / "agent_summary.md").write_text(answer, encoding="utf-8")
    print(f"\n===== done in {time.time() - t0:.0f} s, {N['write']} versions written =====\n{answer}")


if __name__ == "__main__":
    main()
