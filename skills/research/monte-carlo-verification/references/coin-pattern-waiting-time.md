# Coin pattern waiting times (worked example)

Question class: "how many fair-coin tosses to first see pattern P?"

## State-equation method (HTH example)

Let E_i = expected additional tosses from progress i (progress = longest
matched prefix of P that is a suffix of the tosses so far).

- E0: no progress.  E0 = 1 + .5·E1 + .5·E0   (H → progress 1; T → still 0)
- E1: saw H.        E1 = 1 + .5·E1 + .5·E2   (H stays progress 1; T → progress 2)
- E2: saw HT.       E2 = 1 + .5·0 + .5·E0    (H completes; T resets to 0)

E1 = 2 + E2 = 3 + .5·E0, then E0 = 2 + E1 = 5 + .5·E0 → **E0 = 10**.

## General formula (self-overlap)

E[P] = 2^m + Σ 2^k over k < m where P[0..k-1] == P[m-k..m-1]
(i.e. P's prefix of length k equals its suffix of length k).

- HT:  4 + 0 = 4
- HHT: 8 + 0 = 8   (no self-overlap)
- HTH: 8 + 2 = 10  (overlap 1: last H = first H)
- HHH: 8 + 4 + 2 = 14 (overlaps 2 and 1)

Insight to state in the answer: patterns with more self-overlap are HARDER
to complete (HHH=14) even though they "look more likely to chain";
non-overlapping patterns of the same length are cheapest.

## Verification target

`scripts/mc_pattern_wait.py` with N=400k, seed 42 should print:

```
HT:  MC≈4.00±0.01  analytic=4
HHT: MC≈8.00±0.01  analytic=8
HTH: MC≈9.99–10.01 analytic=10
HHH: MC≈14.00±0.02 analytic=14
```

If estimates deviate by more than ~0.2%, suspect the automaton build, not
sampling noise.
