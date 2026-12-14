"""An MCP server that gives any MCP-capable agent four tools, one resource and one prompt
for BIDS speech/EEG datasets (Course C5).

Run it directly to test:   python speech_eeg_server.py            (talks MCP over stdin/stdout)
Connect it to Claude Code: claude mcp add speech-eeg -- python /full/path/speech_eeg_server.py
Or list it in a host's config file (Claude Desktop, Cursor, VS Code): see lesson C5.2.

Set SPEECH_EEG_ROOT to the folder that holds your BIDS datasets. Nothing outside it can be read.
"""
import csv, os, statistics
from collections import Counter
from pathlib import Path
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError   # the message of a ToolError is shown to the model
from tg import read_tier, tiers

ROOT = Path(os.environ.get("SPEECH_EEG_ROOT", Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code" / "data")).resolve()
PAUSES = {"sp", "sil", ""}

server = MCPServer(
    name="speech-eeg",
    instructions="Tools for BIDS speech and EEG datasets under one root folder. Paths are relative to that root. "
                 "Use textgrid_summary and word_stats for word counts and timing; never count words by reading "
                 "the raw TextGrid, because pause intervals (sp, sil) are mixed in with words.",
)


def inside(path: str) -> Path:
    p = (ROOT / path).resolve()
    if ROOT not in [p, *p.parents]:
        raise ToolError(f"{path!r} is outside the data folder")
    if not p.exists():
        raise ToolError(f"{path!r} does not exist; call list_files to see what is there")
    return p


@server.tool()
def list_files(folder: str = ".") -> str:
    """List every file under a folder of the data root, with sizes in bytes. Start here.

    Args:
        folder: folder relative to the data root, for example "ds004408"
    """
    p = inside(folder)
    return "\n".join(f"{f.relative_to(ROOT)}  ({f.stat().st_size} bytes)" for f in sorted(p.rglob("*")) if f.is_file())


@server.tool()
def textgrid_summary(path: str) -> dict:
    """Summarise a Praat TextGrid: total duration and, per tier, the number of intervals, pause intervals
    (sp, sil, empty) and non-pause intervals.

    Args:
        path: .TextGrid file relative to the data root
    """
    p = inside(path)
    out = {"tiers": {}}
    for name in tiers(p):
        iv = read_tier(p, name)
        n_pause = sum(t.lower() in PAUSES for _, _, t in iv)
        out["tiers"][name] = {"intervals": len(iv), "pause_intervals": n_pause, "non_pause_intervals": len(iv) - n_pause}
        out["duration_s"] = round(iv[-1][1], 3)
    return out


@server.tool()
def word_stats(path: str, tier: str = "words", first_seconds: float = 0) -> dict:
    """Statistics of the words in one tier of a TextGrid, pauses excluded: count, distinct words,
    most frequent words, mean and longest word duration, total pause time, and speech rate in
    words per minute over the whole file (pauses included). With first_seconds > 0, only words
    that start before that time are used.

    Args:
        path: .TextGrid file relative to the data root
        tier: tier name, usually "words"
        first_seconds: restrict to words starting before this time; 0 means the whole file
    """
    iv = read_tier(inside(path), tier)
    words = [x for x in iv if x[2].lower() not in PAUSES and (first_seconds <= 0 or x[0] < first_seconds)]
    pauses = [x for x in iv if x[2].lower() in PAUSES]
    dur = [b - a for a, b, _ in words]
    longest = max(words, key=lambda x: x[1] - x[0])
    return {"words": len(words), "distinct_words": len({w[2].lower() for w in words}),
            "most_frequent": Counter(w[2].lower() for w in words).most_common(5),
            "mean_word_ms": round(1000 * statistics.mean(dur), 1),
            "longest_word": {"word": longest[2], "seconds": round(longest[1] - longest[0], 3)},
            "pause_time_s": round(sum(b - a for a, b, _ in pauses), 2),
            "speech_rate_wpm": round(len(words) / iv[-1][1] * 60, 2) if first_seconds <= 0 else None}


@server.tool()
def channels_summary(path: str) -> dict:
    """Summarise a BIDS channels.tsv file: number of channels per type, sampling rates, and bad channels.

    Args:
        path: channels.tsv file relative to the data root
    """
    rows = list(csv.DictReader(open(inside(path), encoding="utf-8"), delimiter="\t"))
    return {"channels": len(rows), "by_type": dict(Counter(r.get("type", "?") for r in rows)),
            "sampling_frequency": sorted({r.get("sampling_frequency", "?") for r in rows}),
            "bad": [r["name"] for r in rows if r.get("status") == "bad"]}


@server.resource("bids://{dataset}/README")
def readme(dataset: str) -> str:
    """The README of a dataset under the data root."""
    return inside(f"{dataset}/README").read_text(encoding="utf-8", errors="replace")


@server.prompt()
def describe_stimulus(dataset: str, stimulus: str) -> str:
    """A ready-made request: describe one speech stimulus of a dataset for a methods section."""
    return (f"Using the speech-eeg tools, describe the stimulus {stimulus} of dataset {dataset} for the methods "
            "section of a paper: duration, number of words (pauses excluded), speech rate in words per minute "
            "with pauses included, mean word duration, and total pause time. Cite the file each number comes from.")


if __name__ == "__main__":
    server.run("stdio")
