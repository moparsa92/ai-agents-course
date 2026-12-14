"""Score several AI tools on the same checked items, with honest uncertainty.

Input: a CSV with columns tool, item, correct (1 or 0), note.
You fill `correct` yourself, after checking each answer against the source
(the data files, the paper, the database), never against another AI answer.

Output, for each tool: items right, the proportion, and a 95% Wilson interval.
Then every pair of tools is compared with Fisher's exact test, because with a
handful of items the normal approximation is useless.

    python score_tools.py a1_results.csv
"""
import csv
import math
import sys
from collections import defaultdict
from itertools import combinations


def wilson(k, n, z=1.96):
    """95% Wilson score interval for k successes out of n."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def fisher_two_sided(a, b, c, d):
    """Fisher's exact test for the 2x2 table [[a, b], [c, d]], two-sided."""
    n1, n2, k = a + b, c + d, a + c
    n = n1 + n2

    def prob(x):
        return math.comb(n1, x) * math.comb(n2, k - x) / math.comb(n, k)

    observed = prob(a)
    lo, hi = max(0, k - n2), min(k, n1)
    return min(1.0, sum(prob(x) for x in range(lo, hi + 1) if prob(x) <= observed * (1 + 1e-9)))


def main(path):
    scores = defaultdict(lambda: [0, 0])      # tool -> [right, total]
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            scores[row["tool"]][0] += int(row["correct"])
            scores[row["tool"]][1] += 1

    print(f"{'tool':<10} {'right':>7} {'share':>7}   95% interval")
    for tool, (k, n) in scores.items():
        lo, hi = wilson(k, n)
        print(f"{tool:<10} {k:>3} of {n:<2} {k/n:>6.0%}   {lo:.0%} to {hi:.0%}")

    k_all = sum(k for k, _ in scores.values())
    n_all = sum(n for _, n in scores.values())
    lo, hi = wilson(k_all, n_all)
    print(f"{'all tools':<10} {k_all:>3} of {n_all:<2} {k_all/n_all:>6.0%}   {lo:.0%} to {hi:.0%}")

    print("\nPairs (Fisher's exact test, two-sided):")
    for (t1, (k1, n1)), (t2, (k2, n2)) in combinations(scores.items(), 2):
        p = fisher_two_sided(k1, n1 - k1, k2, n2 - k2)
        print(f"  {t1} vs {t2}: {k1}/{n1} vs {k2}/{n2}, p = {p:.2f}")

    # how many items would you need to see a real difference?
    print("\nItems per tool needed before 90% vs 60% correct is clearly different")
    for n in (3, 10, 20, 30, 50):
        p = fisher_two_sided(round(0.9 * n), n - round(0.9 * n), round(0.6 * n), n - round(0.6 * n))
        print(f"  {n:>3} items each: p = {p:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "a1_results.csv")
