"""Twelve questions about the ds004408 stimulus audio01 and EEG run 1, with answers checked by code.

Every expected value below was computed with tg.py and csv from the files themselves
(see c4_ground_truth() at the bottom, run this file to print them).
"""
import re

PAUSES = {"sp", "sil", ""}


def num(s):
    m = re.search(r"-?\d+(?:\.\d+)?", s.replace(",", ""))
    return float(m.group()) if m else None


def close(tol):
    return lambda ans, exp: (v := num(ans)) is not None and abs(v - exp) <= tol


TASKS = [
    ("How many words are spoken in audio01 (pause labels such as sp and sil are not words)?", 581, close(0)),
    ("Which word occurs most often in audio01? Give the word.", "THE", lambda a, e: re.search(rf"\b{e}\b", a, re.I) is not None),
    ("How many different words (word types, ignoring case) occur in audio01?", 257, close(0)),
    ("How long, in seconds, is the longest pause (sp or sil interval) in audio01?", 2.31, close(0.01)),
    ("What is the mean duration of a word in audio01, in milliseconds?", 236.0, close(1.0)),
    ("How many words start within the first 60 seconds of audio01?", 198, close(0)),
    ("How many words in audio01 last longer than 0.5 seconds?", 27, close(0)),
    ("On average, how many phones does a word of audio01 have? Count only non-pause phones and words; two decimals.", 3.11, close(0.01)),
    ("What is the total duration of all pauses (sp and sil intervals in the words tier) in audio01, in seconds?", 40.43, close(0.05)),
    ("Which EEG channels of sub-001 run 1 are marked bad? Give their names.", {"B2", "C20", "C21", "C24", "C25"},
     lambda a, e: set(re.findall(r"\b[A-D]\d{1,2}\b", a)) == e),
    ("Which word in audio01 has the longest duration? Give the word.", "UNDEFEATED", lambda a, e: e.lower() in a.lower()),
    ("What is the speech rate of audio01 in words per minute, using the total duration of the audio with pauses included?",
     196.35, close(0.5)),
]


def c4_ground_truth(data):
    import collections, csv
    from tg import read_tier
    W = read_tier(f"{data}/stimuli/audio01.TextGrid", "words")
    P = read_tier(f"{data}/stimuli/audio01.TextGrid", "phones")
    w = [x for x in W if x[2].lower() not in PAUSES]
    ps = [x for x in W if x[2].lower() in PAUSES]
    c = collections.Counter(x[2].lower() for x in w)
    rows = list(csv.DictReader(open(f"{data}/sub-001/eeg/sub-001_task-listening_run-01_channels.tsv"), delimiter="\t"))
    return [len(w), c.most_common(1)[0][0].upper(), len(c), round(max(b - a for a, b, _ in ps), 2),
            round(1000 * sum(b - a for a, b, _ in w) / len(w), 1), sum(a < 60 for a, _, _ in w),
            sum(b - a > 0.5 for a, b, _ in w), round(len([x for x in P if x[2].lower() not in PAUSES]) / len(w), 2),
            round(sum(b - a for a, b, _ in ps), 2), {r["name"] for r in rows if r["status"] == "bad"},
            max(w, key=lambda x: x[1] - x[0])[2], round(len(w) / W[-1][1] * 60, 2)]


if __name__ == "__main__":
    from pathlib import Path
    data = Path(__file__).resolve().parents[2] / "C2-agent-loop" / "code" / "data" / "ds004408"
    for (q, exp, check), truth in zip(TASKS, c4_ground_truth(data)):
        print(f"{str(truth):>40s}  {'ok' if check(str(truth), exp) else 'MISMATCH'}  {q[:70]}")
