#!/usr/bin/env python3
"""Vectorized waiting-time Monte Carlo for independent fair-coin tosses.

Usage: python3 mc_pattern_wait.py [N] [seed]
Defaults: N=400000 samples, seed=42. Prints mean +/- 2 sample standard errors.

For HT, E0 = 1 + (E0 + EH)/2 and EH = 1 + EH/2, so EH=2 and E0=4.
HH instead has expectation 6. Other references: HHT=8, HTH=10, HHH=14.
"""
import sys
import numpy as np


def transition_table(pattern: str) -> np.ndarray:
    """State is the longest suffix equal to a prefix of the target pattern."""
    if not pattern or any(c not in 'HT' for c in pattern):
        raise ValueError('pattern must be a nonempty string of H and T')
    m = len(pattern)
    auto = np.empty((m + 1, 2), dtype=np.int64)
    for k in range(m):
        for j, c in enumerate('HT'):
            suffix = pattern[:k] + c
            auto[k, j] = next(n for n in range(min(m, len(suffix)), -1, -1)
                              if suffix.endswith(pattern[:n]))
    auto[m, :] = m  # absorbing completed state
    return auto


def waiting_times(N: int, seed: int, pattern: str) -> np.ndarray:
    """Return one completed first-hit waiting time per independent trial."""
    if N < 1:
        raise ValueError('N must be positive')
    auto = transition_table(pattern)
    m = len(pattern)
    rng = np.random.default_rng(seed)
    state = np.zeros(N, dtype=np.int64)
    counts = np.zeros(N, dtype=np.int64)
    active = np.arange(N)
    while active.size:
        toss = rng.integers(0, 2, active.size)
        counts[active] += 1
        state[active] = auto[state[active], toss]
        active = active[state[active] < m]
    return counts


def mc_mean(N: int, seed: int, pattern: str) -> float:
    """Retain the original mean-only interface for callers."""
    return float(waiting_times(N, seed, pattern).mean())


def main() -> None:
    if len(sys.argv) > 1 and sys.argv[1] in ("--help", "-h"):
        print(__doc__)
        return
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 400000
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 42
    if N < 2:
        raise SystemExit('N must be at least 2 to estimate a standard error')
    exact = {'HT': 4.0, 'HHT': 8.0, 'HTH': 10.0, 'HHH': 14.0}
    print(f'N={N} seed={seed}')
    for pat, ref in exact.items():
        counts = waiting_times(N, seed, pat)
        se = counts.std(ddof=1) / np.sqrt(N)
        print(f'{pat}: MC={counts.mean():.6f} +/- {2*se:.6f} (2*SE)  analytic={ref}')


if __name__ == '__main__':
    main()
