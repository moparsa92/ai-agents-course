"""Course C8: the small amount of statistics every agent evaluation needs. Standard library only.

    wilson(k, n)            95% confidence interval for a success rate
    mcnemar(b, c)           exact paired test: do two agents differ on the same tasks?
    pass_at_k(n, c, k)      chance that at least one of k tries succeeds (Chen et al., 2021)
    pass_hat_k(n, c, k)     chance that all k tries succeed (tau-bench's pass^k)
"""
from math import comb, sqrt


def wilson(k, n, z=1.96):
    """Wilson score interval for k successes out of n. Better than p ± 1.96·SE when n is small."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / d
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, centre - half), min(1.0, centre + half))


def mcnemar(b, c):
    """Exact two-sided McNemar test. b = tasks only agent A solved, c = tasks only agent B solved.
    Tasks both solved or both failed carry no information about which agent is better."""
    n = b + c
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(0, min(b, c) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def pass_at_k(n, c, k):
    """Unbiased pass@k from n tries of which c succeeded: P(at least one of k random tries succeeds)."""
    if n - c < k:
        return 1.0
    return 1 - comb(n - c, k) / comb(n, k)


def pass_hat_k(n, c, k):
    """pass^k from n tries of which c succeeded: P(all k random tries succeed). Measures reliability."""
    return comb(c, k) / comb(n, k) if c >= k else 0.0


if __name__ == "__main__":
    for k, n in [(1, 12), (6, 12), (11, 12), (60, 100), (600, 1000)]:
        lo, hi = wilson(k, n)
        print(f"{k:>4}/{n:<5} = {k/n:5.1%}   95% CI {lo:5.1%} to {hi:5.1%}   width {hi-lo:5.1%}")
    print("McNemar, A alone solves 4, B alone solves 1:", round(mcnemar(4, 1), 3))
    print("McNemar, A alone solves 9, B alone solves 1:", round(mcnemar(9, 1), 3))
    print("a task solved in 6 of 10 tries:  pass@1 %.2f  pass@3 %.3f  pass^3 %.3f"
          % (pass_at_k(10, 6, 1), pass_at_k(10, 6, 3), pass_hat_k(10, 6, 3)))
