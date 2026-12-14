"""Course C6: one agent vs an orchestrator with sub-agents, on a real repository survey.

Task: for five OpenNeuro EEG datasets, report the number of participants and, for the first
subject's EEG recording, the sampling rate and the number of EEG channels. The agents read the
datasets live from OpenNeuro's public storage with two tools. Ground truth comes from the same
files, read by code (see TRUTH and c6_truth.py).

    python c6_survey.py single     one agent, all five datasets in one context
    python c6_survey.py multi      an orchestrator that delegates one dataset per sub-agent
    add "claude" to use Claude instead of Qwen3-4B-Instruct-2507
"""
import json, re, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code"))
from mini_agent import Agent, Claude, LocalQwen, tool

S3 = "https://s3.amazonaws.com/openneuro.org"
HERE = Path(__file__).resolve().parent
DATASETS = ["ds004408", "ds004279", "ds006033", "ds008809", "ds008895"]
TRUTH = {  # participants.tsv rows; first subject's *_eeg.json: SamplingFrequency, EEGChannelCount
    "ds004408": (19, 512, 128), "ds004279": (56, 1000, 64), "ds006033": (3, 5000, 64),
    "ds008809": (13, 1000, 63), "ds008895": (16, 1000, 40)}


def _check_id(dataset):
    if not re.fullmatch(r"ds\d{6}", dataset):
        raise ValueError(f"{dataset!r} is not an OpenNeuro id like 'ds004408'")


@tool()
def list_files(dataset: str, prefix: str = "") -> str:
    """List up to 60 file paths of an OpenNeuro dataset, optionally only those that start with a prefix.
    Use a prefix such as "sub-01/" to look inside one subject.

    Args:
        dataset: OpenNeuro id, for example "ds004408"
        prefix: only paths starting with this, for example "sub-001/eeg/"
    """
    _check_id(dataset)
    xml = urllib.request.urlopen(f"{S3}?list-type=2&max-keys=60&prefix={dataset}/{prefix}", timeout=30).read().decode()
    keys = [k.split("/", 1)[1] for k in re.findall(r"<Key>([^<]*)</Key>", xml)]
    more = "\n[more files exist; use a longer prefix]" if "<IsTruncated>true" in xml else ""
    return ("\n".join(keys) or "(no files with that prefix)") + more


@tool()
def read_file(dataset: str, path: str) -> str:
    """Read the first 3,000 characters of a text file (README, .json, .tsv) of an OpenNeuro dataset.

    Args:
        dataset: OpenNeuro id, for example "ds004408"
        path: file path inside the dataset, for example "participants.tsv"
    """
    _check_id(dataset)
    if path.endswith((".eeg", ".bdf", ".edf", ".set", ".fdt", ".nii", ".nii.gz", ".wav", ".fif")):
        raise ValueError("binary data file; read the .json or .tsv sidecar instead")
    try:
        text = urllib.request.urlopen(f"{S3}/{dataset}/{path}", timeout=30).read(3000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        raise FileNotFoundError(f"{path!r} not found in {dataset} (HTTP {e.code}); use list_files") from None
    lines = text.count("\n")
    return text + ("\n[first 3,000 characters only]" if len(text) >= 3000 else "") + f"\n[{lines} lines shown]"


FACTS = ("the number of participants (rows of participants.tsv), and, for the first subject's first EEG recording, "
         "the sampling rate in Hz and the number of EEG channels (from its *_eeg.json sidecar)")
WORKER_SYSTEM = ("You inspect one OpenNeuro dataset with list_files and read_file. Read the files; never guess. "
                 "Finish with exactly one line: RESULT <dataset> participants=<n> sampling_rate=<Hz> eeg_channels=<n>")


def worker_task(ds):
    return f"For OpenNeuro dataset {ds}, find {FACTS}."


def parse(text):
    out = {}
    for ds, p, s, c in re.findall(r"(ds\d{6})\D+?participants\s*=\s*(\d+)\D+?sampling_rate\s*=\s*([\d.]+)\D+?eeg_channels\s*=\s*(\d+)", text):
        out[ds] = (int(p), float(s), int(c))
    return out


def score(found):
    right = sum(f == t for ds, truth in TRUTH.items() for f, t in zip(found.get(ds, (None,) * 3), truth))
    return right, 3 * len(TRUTH)


def run_single(model, tag):
    task = (f"For each of these OpenNeuro datasets: {', '.join(DATASETS)}, find {FACTS}. Finish with one line per "
            "dataset: RESULT <dataset> participants=<n> sampling_rate=<Hz> eeg_channels=<n>")
    agent = Agent(model, [list_files, read_file], WORKER_SYSTEM.replace("one OpenNeuro dataset", "OpenNeuro datasets"),
                  max_steps=30, approve=lambda n, a: True, trace_file=str(HERE / f"trace_single_{tag}.jsonl"), warn_repeats=True)
    Path(agent.trace_file).unlink(missing_ok=True)
    answer = agent.run(task)
    return answer, [agent]


def run_multi(model, tag):
    workers = []

    @tool()
    def delegate(dataset: str) -> str:
        """Give one dataset to a sub-agent with a fresh context. It inspects the dataset and returns one RESULT line.

        Args:
            dataset: OpenNeuro id, for example "ds004408"
        """
        w = Agent(model, [list_files, read_file], WORKER_SYSTEM, max_steps=10, approve=lambda n, a: True,
                  trace_file=str(HERE / f"trace_multi_{tag}_worker_{dataset}.jsonl"), warn_repeats=True)
        Path(w.trace_file).unlink(missing_ok=True)
        workers.append(w)
        result = w.run(worker_task(dataset), verbose=False)
        lines = [l for l in result.splitlines() if l.strip().startswith("RESULT")]
        return lines[-1] if lines else "No RESULT line. The sub-agent ended with: " + result[-300:]

    boss = Agent(model, [delegate], "You coordinate sub-agents. Delegate each dataset with the delegate tool, then "
                 "copy the RESULT lines you received, one per dataset, without changing them.", max_steps=8,
                 approve=lambda n, a: True, trace_file=str(HERE / f"trace_multi_{tag}_orchestrator.jsonl"))
    Path(boss.trace_file).unlink(missing_ok=True)
    answer = boss.run(f"Survey these OpenNeuro datasets: {', '.join(DATASETS)}. For each one: {FACTS}.")
    return answer, [boss] + workers


if __name__ == "__main__":
    mode = sys.argv[1]
    model = Claude() if "claude" in sys.argv else LocalQwen("Qwen/Qwen3-4B-Instruct-2507")
    tag = model.name.split("/")[-1]
    t0 = time.time()
    answer, agents = (run_single if mode == "single" else run_multi)(model, tag)
    found = parse(answer)
    right, total = score(found)
    calls = [e for a in agents for e in a.log if e["event"] == "model"]
    biggest = max(e["usage"]["input_tokens"] for e in calls)
    summary = {"mode": mode, "model": tag, "facts_right": right, "facts_total": total, "agents": len(agents),
               "model_calls": len(calls), "input_tokens": sum(e["usage"]["input_tokens"] for e in calls),
               "largest_prompt": biggest, "minutes": round((time.time() - t0) / 60, 1), "found": found}
    print("\nFINAL ANSWER:\n" + answer + "\n\n" + json.dumps(summary))
    with open(HERE / "results.jsonl", "a") as f:
        f.write(json.dumps(summary) + "\n")
