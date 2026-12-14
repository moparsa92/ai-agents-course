"""A7.4 part 1: recompute every APA-style test in a manuscript (the idea of statcheck, in ~80 lines).

For each t, F, r and chi-square result with a reported p, compute p from the statistic and the
degrees of freedom. Because the reported statistic is rounded (t = 2.07 could be 2.065 to 2.075),
the reported p is consistent if it falls anywhere in the range those values give. A result is
a 'decision error' if the recomputed p and the reported p fall on different sides of .05.

    python check_stats.py manuscript.md
"""
import re
import sys
from scipy import stats

NUM = r"(-?\d*\.?\d+)"
PATTERNS = {
    "t": rf"\bt\s*\(\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*{NUM}",
    "F": rf"\bF\s*\(\s*(\d+)\s*,\s*(\d+(?:\.\d+)?)\s*\)\s*=\s*{NUM}",
    "r": rf"\br\s*\(\s*(\d+)\s*\)\s*=\s*{NUM}",
    "chi2": rf"(?:χ2|χ²|chi2|chi-square)\s*\(\s*(\d+)\s*\)\s*=\s*{NUM}",
}
P = r",\s*p\s*([<=>])\s*(\d*\.\d+)"


def p_value(kind, dfs, x):
    if kind == "t":
        return 2 * stats.t.sf(abs(x), dfs[0])
    if kind == "F":
        return stats.f.sf(x, dfs[0], dfs[1])
    if kind == "r":
        df = dfs[0]
        t = abs(x) * (df / (1 - x * x)) ** 0.5
        return 2 * stats.t.sf(t, df)
    return stats.chi2.sf(x, dfs[0])


def check(text):
    text = re.sub(r"\s+", " ", text)
    rows = []
    for kind, pat in PATTERNS.items():
        for m in re.finditer(pat + P, text):
            *dfs, x, sign, rep = m.groups()
            dfs, rep = [float(d) for d in dfs], float(rep)
            xs = float(x)
            decimals = len(x.split(".")[1]) if "." in x else 0
            half = 0.5 * 10 ** -decimals
            lo_x, hi_x = abs(xs) - half, abs(xs) + half          # the true statistic lies in here
            p_mid = p_value(kind, dfs, xs)
            p_hi, p_lo = p_value(kind, dfs, lo_x), p_value(kind, dfs, hi_x)
            rep_dec = len(str(rep).split(".")[1])
            if sign == "=":
                ok = round(p_lo, rep_dec) <= rep <= round(p_hi, rep_dec) or abs(round(p_mid, rep_dec) - rep) < 1e-9
            elif sign == "<":
                ok = p_lo < rep
            else:
                ok = p_hi > rep
            reported_sig = (rep <= .05) if sign == "<" else (rep < .05 if sign == "=" else False)
            decision = (p_mid < .05) != reported_sig and not ok
            verdict = "consistent" if ok else ("DECISION ERROR" if decision else "inconsistent")
            rows.append((m.start(), m.group(0), p_mid, p_lo, p_hi, verdict))
    return sorted(rows)


if __name__ == "__main__":
    text = open(sys.argv[1] if len(sys.argv) > 1 else "manuscript.md", encoding="utf-8").read()
    for _, s, p, lo, hi, v in check(text):
        print(f"{s:<34} recomputed p = {p:.4f} (range {lo:.4f} to {hi:.4f})  {v}")
