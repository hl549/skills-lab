# Exact first-repeat distribution for multiset decks (combinatorics recipe)

Use when a user asks "on which card does the first duplicate type appear" (or demands exact math instead of MC). Worked on Incan Gold 2026-09-30: 15 hazard cards, 5 types × 3 copies, in a 31-card deck (15 treasures + 15 hazards + 1 artifact). Exact E[collapse position] = 7.656, median 7 — MC (200k runs) gave 7.64–7.67.

## Step 1: first-repeat position in the specials-only subsequence

For a multiset deck with k types and c_i copies each, P(first j specials are all new types) is a sequential product of "draw a new type" probabilities. For small decks do a DP over remaining-count states:

```python
from fractions import Fraction as F
from functools import lru_cache

def distinct_prefix(rem, seen_mask, k, max_step=16):
    """P(drawing k more specials, all of them new types, from state rem/seen_mask)"""
    if k == 0: return F(1)
    total = sum(rem)
    if total == 0 or k > max_step: return F(0)
    new_types = [i for i in range(len(rem)) if rem[i] > 0 and not (seen_mask >> i) & 1]
    if not new_types: return F(0)
    s = F(0)
    for i in new_types:
        rem2 = list(rem); rem2[i] -= 1
        s += F(rem[i], total) * distinct_prefix(tuple(rem2), seen_mask | (1 << i), k - 1, max_step)
    return s
```

Key points:
- **`fractions.Fraction` everywhere** — zero arithmetic error, and the exact fractions (1/7, 24/91, 27/91, 216/1001, 81/1001) make the table self-verifying.
- P(first repeat AT position k) = P(first k−1 all new) − P(first k all new).
- Sanity: probabilities must sum to exactly 1; if the max possible distinct draws is k (5 types → repeat by special #6 at the latest), the tail entry is P(first 5 all new).
- Incan Gold values: k=2: 1/7; k=3: 24/91; k=4: 27/91; k=5: 216/1001; k=6: 81/1001. E[subsequence] = 3832/1001 ≈ 3.828.

## Step 2: map to full-deck positions (order statistics)

Specials land in random positions among N total cards. The k-th special is at position m with probability:

P = C(m−1, k−1) · C(N−m, n−k) / C(N, n)

(n = number of specials, N = deck size). Fold with Step 1:

```python
full[m] = sum over k of  P_repeat_at_k * C(m-1,k-1)*C(N-m,n-k)/C(N,n)
```

Incan Gold (n=15, N=31): E[m] = 7.656, median 7, mode m=7 (11.52%), support 2..23.

## Step 3: depleted pools (cards consumed across rounds)

Re-run Step 1+2 per pool instead of re-simulating. Incan Gold hazard removal across rounds:
pool (3,3,3,3,3)→E 7.656; (2,3,3,3,3)→7.912; (2,2,3,3,3)→8.235; (2,2,2,3,3)→8.653; (2,2,2,2,3)→9.208. Cost: milliseconds each.

## Presentation + verification checklist

- Table shape: exact single-point distribution row, cumulative row, then per-pool E/median row.
- MC cross-check table (exact vs simulated) — 4–6 anchors (E, median, 2–3 cumulative cut-offs, one depleted pool) must agree within MC noise (~0.1–0.3%).
- **Re-verify any earlier MC-era table when upgrading to exact.** A 21.578% entry (k=5) was miswritten as 8.092% in an earlier draft; the exact fractions exposed it instantly.
- If the user challenges the trigger condition, show: (a) verbatim official rule quote, (b) exact distribution, (c) MC — all three agreeing. More trust than re-running the sim alone.

## When NOT to use

- If the "duplicate" rule depends on order-dependent state beyond the type multiset (e.g. positional hazards, per-card effects), the subsequence factorization breaks — fall back to MC with the analytical parts you can still isolate.
