"""A7.3: check the two extractions with code, measure their agreement, score them against
the person's labels, and write the list of papers a person must look at."""
import json, re
from collections import Counter
from pathlib import Path

from gold import GOLD

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
papers = {p["key"]: p for p in json.loads((HERE / "papers.json").read_text())}
A = json.loads((OUT / "extract_A.json").read_text())
B = json.loads((OUT / "extract_B.json").read_text())
WORDS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen "
                                    "fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
WORDS.update({"thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90})
norm = lambda s: re.sub(r"\s+", " ", re.sub(r"[^\w\s]", " ", str(s).lower())).strip()


def numbers_in(text):
    t = norm(text)
    found = {int(x) for x in re.findall(r"\b\d+\b", t)}
    for w, v in WORDS.items():
        if re.search(rf"\b{w}\b", t):
            found.add(v)
    for tens in ("twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"):
        for unit in list(WORDS)[1:10]:
            if re.search(rf"\b{tens} {unit}\b", t):
                found.add(WORDS[tens] + WORDS[unit])
    return found


def as_int(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


def code_checks(r, abstract):
    """Problems a script can find without understanding the paper."""
    problems, ab = [], norm(abstract)
    if r.get("study_type") not in ("eeg_empirical", "other_modality", "method", "other"):
        problems.append("study_type not one of the allowed values")
    if r.get("direction") not in ("forward", "backward", "both", "other"):
        problems.append("direction not one of the allowed values")
    n, q = as_int(r.get("n")), r.get("n_quote")
    if n is not None:
        if not q:
            problems.append("n given without a quote")
        elif norm(q) not in ab:
            problems.append("n_quote is not in the abstract")
        elif n not in numbers_in(q):
            problems.append(f"n = {n} does not appear in its quote (a sum, or an invented number)")
    dq = r.get("direction_quote")
    if dq and norm(dq) not in ab:
        problems.append("direction_quote is not in the abstract")
    return problems


def kappa(x, y):
    """Cohen's kappa for two raters over the same items."""
    n = len(x)
    po = sum(a == b for a, b in zip(x, y)) / n
    cx, cy = Counter(x), Counter(y)
    pe = sum(cx[c] * cy[c] for c in set(cx) | set(cy)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


keys = sorted(GOLD)
lines = []
def say(s=""):
    print(s); lines.append(s)

say("1. Code checks (no model, no person)")
checks = {}
for name, R in (("A", A), ("B", B)):
    c = {k: code_checks(R[k], papers[k]["abstract"]) for k in keys}
    checks[name] = c
    flat = Counter(p.split(" (")[0] for v in c.values() for p in v)
    say(f"   extractor {name}: {sum(bool(v) for v in c.values())} of {len(keys)} papers with a problem: {dict(flat)}")

say("\n2. Agreement between the two extractors (before looking at the gold labels)")
for field in ("study_type", "direction"):
    x, y = [str(A[k].get(field)) for k in keys], [str(B[k].get(field)) for k in keys]
    say(f"   {field:<10}: {sum(a == b for a, b in zip(x, y))} of {len(keys)} the same, Cohen's kappa = {kappa(x, y):.2f}")
same_n = sum(as_int(A[k].get("n")) == as_int(B[k].get("n")) for k in keys)
say(f"   n         : {same_n} of {len(keys)} the same")

say("\n3. Accuracy against the person's labels")
for field in ("study_type", "n", "direction"):
    get = (lambda r: as_int(r.get("n"))) if field == "n" else (lambda r, f=field: r.get(f))
    ra = sum(get(A[k]) == GOLD[k][field] for k in keys)
    rb = sum(get(B[k]) == GOLD[k][field] for k in keys)
    agree = [k for k in keys if get(A[k]) == get(B[k])]
    ragree = sum(get(A[k]) == GOLD[k][field] for k in agree)
    say(f"   {field:<10}: A {ra}/{len(keys)}, B {rb}/{len(keys)}; where A and B agree: {ragree}/{len(agree)} right")

say("\n4. Where the n values went wrong")
for k in keys:
    a, b, g = as_int(A[k].get("n")), as_int(B[k].get("n")), GOLD[k]["n"]
    if a != g or b != g:
        say(f"   {k}: A={a} B={b} gold={g}   ({GOLD[k]['why']})")

say("\n5. The adjudication queue: papers a person must read")
queue = []
for k in keys:
    reasons = []
    for f in ("study_type", "direction"):
        if A[k].get(f) != B[k].get(f):
            reasons.append(f"{f} differs")
    if as_int(A[k].get("n")) != as_int(B[k].get("n")):
        reasons.append("n differs")
    if checks["A"][k] or checks["B"][k]:
        reasons.append("failed a code check")
    if reasons:
        queue.append((k, reasons))
say(f"   {len(queue)} of {len(keys)} papers go to a person")
missed = []
for k in keys:
    if k in dict(queue):
        continue
    wrong = [f for f in ("study_type", "direction") if A[k].get(f) != GOLD[k][f]] + \
            (["n"] if as_int(A[k].get("n")) != GOLD[k]["n"] else [])
    if wrong:
        missed.append((k, wrong))
say(f"   papers NOT in the queue that are still wrong: {len(missed)}")
for k, w in missed:
    say(f"     {k}: {', '.join(w)} (A and B agree and pass the checks, but both are wrong)")
(OUT / "score.txt").write_text("\n".join(lines) + "\n")
(OUT / "queue.json").write_text(json.dumps(dict(queue), indent=1))
