"""A7.2: an agent quality-checks and preprocesses one EEG recording, and leaves a trace.

The agent is the C2 harness (mini_agent.py) with three tools: list a folder, read a text
file, and run Python. It talks to any OpenAI-compatible server; by default the local model
from Course D0, so nothing leaves your computer:

    python ../../../D0-framework-setup/code/llm_server.py --port 8001 &
    python get_data.py                       # one recording of ds004408 (about 51 MB) and its audio
    python eeg_agent.py --yes                # --yes runs the agent's code without asking each time
    python truth.py                          # the same facts, computed by a script a person wrote
    python compare.py                        # the agent's report against the script, line by line

Everything the agent did is in out/trace.jsonl, and every piece of code it ran is saved in
out/agent_code/ so you can read it and run it again.
"""
import argparse, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, ModelReply, tool          # noqa: E402

DATA = HERE / "data" / "ds004408"
OUT = HERE / "out"
CODE_DIR = OUT / "agent_code"


# ------------------------------------------------------------------ the model backend
class OpenAICompatible:
    """Any server that speaks POST /v1/chat/completions with tools (D0 llm_server, Ollama, vLLM...)."""

    def __init__(self, base_url="http://127.0.0.1:8001/v1", model="local", max_tokens=2000):
        import httpx
        self.http, self.url, self.name, self.max_tokens = httpx.Client(timeout=1800), base_url, model, max_tokens

    def __call__(self, system, messages, tools):
        body = {"model": self.name, "max_tokens": self.max_tokens,
                "messages": [{"role": "system", "content": system}] + messages,
                "tools": [{"type": "function", "function": {"name": t.name, "description": t.description,
                                                            "parameters": t.schema}} for t in tools]}
        r = self.http.post(f"{self.url}/chat/completions", json=body).json()
        msg, usage = r["choices"][0]["message"], r.get("usage", {})
        calls = []
        for c in msg.get("tool_calls") or []:
            args = c["function"]["arguments"]
            try:
                args = json.loads(args) if isinstance(args, str) else args
                calls.append({"id": c["id"], "name": c["function"]["name"], "arguments": args})
            except json.JSONDecodeError:
                calls.append({"id": c["id"], "name": None, "arguments": args})
        finish = r["choices"][0].get("finish_reason", "stop")
        if not calls and "<tool_call>" in (msg.get("content") or ""):
            # the model started a tool call but was cut off (finish == "length"): without this check the
            # harness would take the half-written call for a final answer and stop (it did, in the first run)
            calls.append({"id": "cut_off", "name": None, "arguments": (msg.get("content") or "")[-200:]})
        stop = "tool_use" if calls else finish
        return ModelReply(msg.get("content") or "", calls,
                          {"input_tokens": usage.get("prompt_tokens", 0), "output_tokens": usage.get("completion_tokens", 0)},
                          stop, raw={"role": "assistant", "content": msg.get("content") or "",
                                     "tool_calls": msg.get("tool_calls") or None} if calls else
                          {"role": "assistant", "content": msg.get("content") or ""})

    def tool_result_messages(self, results):
        return [{"role": "tool", "tool_call_id": r["id"], "content": r["content"]} for r in results]


# ------------------------------------------------------------------ the tools
def inside(path: str) -> Path:
    p = (HERE / path).resolve() if not os.path.isabs(path) else Path(path).resolve()
    if not (str(p).startswith(str(DATA)) or str(p).startswith(str(OUT))):
        raise PermissionError("only the data folder and the out folder can be read")
    return p


@tool()
def list_files(folder: str) -> str:
    """List every file under a folder, with its size in bytes.

    Args:
        folder: a path relative to the working folder, for example data/ds004408
    """
    root = inside(folder)
    return "\n".join(f"{p.relative_to(HERE)}  {p.stat().st_size}" for p in sorted(root.rglob("*")) if p.is_file())


@tool()
def read_text(path: str) -> str:
    """Read a text file (README, .json, .tsv, .vhdr, .vmrk). Long files are cut at 4000 characters.

    Args:
        path: a path relative to the working folder
    """
    return inside(path).read_text(encoding="utf-8", errors="replace")[:4000]


RUNS = {"n": 0}


@tool(needs_approval=True)
def run_python(code: str) -> str:
    """Run a Python script in the working folder and return what it printed (stdout and stderr).

    MNE-Python, numpy, scipy, matplotlib and soundfile are installed. Variables do not survive
    between calls, so load the data again in every script. Save figures and files into out/.
    The script is stopped after 300 seconds.

    Args:
        code: the complete Python script to run
    """
    RUNS["n"] += 1
    f = CODE_DIR / f"step_{RUNS['n']:02d}.py"
    f.write_text(code, encoding="utf-8")
    env = dict(os.environ, MPLBACKEND="Agg")
    p = subprocess.run([sys.executable, str(f)], cwd=HERE, capture_output=True, text=True, timeout=300, env=env)
    out = (p.stdout + ("\n[stderr]\n" + p.stderr[-1500:] if p.stderr.strip() else "")).strip()
    return f"[exit code {p.returncode}, saved as {f.relative_to(HERE)}]\n" + (out or "(nothing printed)")


SYSTEM = """You are a careful EEG data analyst working for a neuroscientist.
You have tools to list files, read text files and run Python (MNE-Python is installed).
Work step by step: look at the files first, then write short scripts, read their output, and fix errors.
Never invent a number: every number in your report must come from a file you read or a script you ran.
If something is unclear or the files contradict each other, say so in the report."""

TASK = """The folder data/ds004408 holds one recording from an open EEG dataset (BIDS format):
sub-001, run 01, a person listening to an audiobook segment; the audio is in data/ds004408/stimuli.

Do a quality check of this recording and prepare it for a speech-tracking analysis:
1. Report the sampling rate, the number of channels, the recording length in seconds, and the
   length of the matching audio file.
2. Report how many events or markers the recording has.
3. Check the amplitude scale: after a 1-40 Hz band-pass filter and an average reference, what is the
   median standard deviation across channels, in microvolts? Is that plausible for scalp EEG?
4. Is there power-line noise? At which frequency?
5. At what frequency is the alpha peak (8-12 Hz), averaged over channels?
6. Which channels, if any, look abnormal, and why?
7. Save the preprocessed data (cropped to the audio, 1-40 Hz, average reference) to out/clean_raw.fif
   and a power spectrum figure to out/psd.png.

End with a short report, and then a JSON block with exactly these keys:
sfreq_hz, n_channels, eeg_duration_s, audio_duration_s, n_events, median_std_uv, line_noise_hz,
alpha_peak_hz, abnormal_channels (list), problems_found (list of short strings)."""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--yes", action="store_true", help="run the agent's code without asking each time")
    ap.add_argument("--base-url", default=os.environ.get("LLM_BASE_URL", "http://127.0.0.1:8001/v1"))
    ap.add_argument("--model", default=os.environ.get("LLM_MODEL", "local"))
    ap.add_argument("--max-steps", type=int, default=16)
    a = ap.parse_args()
    CODE_DIR.mkdir(parents=True, exist_ok=True)
    trace = OUT / "trace.jsonl"
    trace.unlink(missing_ok=True)
    approve = (lambda n, args: True) if a.yes else \
        (lambda n, args: input(f"\n----- the agent wants to run -----\n{args.get('code', args)}\nRun it? [y/N] ").lower() == "y")
    agent = Agent(OpenAICompatible(a.base_url, a.model), [list_files, read_text, run_python], SYSTEM,
                  max_steps=a.max_steps, approve=approve, trace_file=str(trace), warn_repeats=True)
    t0 = time.time()
    answer = agent.run(TASK)
    (OUT / "agent_report.md").write_text(answer, encoding="utf-8")
    print(f"\n===== final report ({time.time() - t0:.0f} s, {RUNS['n']} scripts run) =====\n{answer}")


if __name__ == "__main__":
    main()
