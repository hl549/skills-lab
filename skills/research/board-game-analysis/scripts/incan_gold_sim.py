#!/usr/bin/env python3
"""Incan Gold (new edition) — full 5-round Monte Carlo with cross-round hazard consumption.

Round deck = 15 treasure cards [1,2,3,4,5,5,7,7,9,11,11,13,14,15,17] + remaining
hazard cards (5 types x 3, the SECOND same-type copy ends the round and is removed
from the game) + 1 artifact (values 5,7,8,10,12 shuffled in per round, in order).

Strategies:
  never   — no one ever leaves (baseline: 100% collapse, 0 income)
  rational — threshold heuristic: leave when P(collapse|rest) * (haul + relic_pull)
             > expected remaining gain per player, with individual risk tolerance
             noise (tol = 0.8–1.2x).

Usage:
  python incan_gold_sim.py --players 4 --trials 30000 --strategy rational
  python incan_gold_sim.py --players 6 --strategy never
Prints per-round table (mean actions, collapse%, all-leave%, income/player) and
whole-game winner EV.
"""
import argparse, random, statistics
from collections import Counter

TREASURE = [1, 2, 3, 4, 5, 5, 7, 7, 9, 11, 11, 13, 14, 15, 17]
RELICS = [5, 7, 8, 10, 12]
NTYPES, COPIES = 5, 3


def want_leave(haul, deck, seen, in_cave, cave_relics, rng, tol, strategy):
    if strategy == "never":
        return False
    un = len(deck)
    if un == 0:
        return True
    danger = sum(sum(1 for c in deck if isinstance(c, tuple) and c[1] == t) for t in seen)
    trev = sum(c for c in deck if isinstance(c, int))
    gain = (trev / un) / len(in_cave)
    relic_pull = 0.12 * sum(cave_relics)
    return haul > 0 and (danger / un) * (haul + relic_pull) > gain * tol


def full_game(n, rng, strategy, tol):
    trap_pool = [i % NTYPES for i in range(NTYPES * COPIES)]
    per_round = []
    for relic in RELICS:
        deck = list(TREASURE) + [("T", t) for t in trap_pool] + [relic]
        rng.shuffle(deck)
        haul = [0.0] * n
        bank, cave, relics_in, seen = {}, 0, [], set()
        in_cave, turn, end = list(range(n)), 0, None
        while in_cave and deck:
            turn += 1
            card = deck.pop()
            if isinstance(card, int):
                m, share, rem = len(in_cave), card // len(in_cave), 0
                for p in in_cave:
                    haul[p] += card // m
                rem = card - share * m
                cave += rem
            elif card[0] == "T":
                if card[1] in seen:
                    end = "trap"
                    trap_pool.remove(card[1])  # cross-round consumption
                    break
                seen.add(card[1])
            else:
                relics_in.append(card)
            leavers = [p for p in in_cave
                       if want_leave(haul[p], deck, seen, in_cave, relics_in, rng, tol, strategy)]
            if leavers:
                if len(leavers) == 1:
                    p = leavers[0]
                    bank[p] = haul[p] + cave + sum(relics_in)
                    cave, relics_in = 0, []
                else:
                    share = cave // len(leavers)
                    for p in leavers:
                        bank[p] = haul[p] + share
                    cave -= share * len(leavers)
                    # multiple leavers: nobody takes artifacts
                in_cave = [p for p in in_cave if p not in leavers]
            if not in_cave:
                end = "all_left"
                break
        if end is None:
            end = "deck"
        for p in range(n):
            bank.setdefault(p, haul[p] if end != "trap" else 0.0)
        per_round.append((turn, end, bank))
    final = {p: sum(b[p] for _, _, b in per_round) for p in range(n)}
    return per_round, final


def collapse_position_dist(trials, seed):
    """Pure-deck collapse position (nobody leaves), 200k-class scale."""
    rng = random.Random(seed)
    lens = []
    for _ in range(trials):
        deck = list(TREASURE) + [("T", i % NTYPES) for i in range(NTYPES * COPIES)] + [8]
        rng.shuffle(deck)
        seen, pos = set(), None
        for i, c in enumerate(deck, 1):
            if isinstance(c, tuple):
                if c[1] in seen:
                    pos = i
                    break
                seen.add(c[1])
        lens.append(pos or len(deck))
    return lens


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--players", type=int, default=4)
    ap.add_argument("--trials", type=int, default=30000)
    ap.add_argument("--strategy", choices=["rational", "never"], default="rational")
    ap.add_argument("--tol", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--collapse-only", action="store_true")
    a = ap.parse_args()

    if a.collapse_only:
        lens = collapse_position_dist(200000, a.seed)
        c = Counter(lens)
        print(f"collapse position: mean={statistics.mean(lens):.2f} median={statistics.median(lens)}")
        for k in range(2, 23):
            print(f"  card {k:>2}: {c[k] / len(lens) * 100:5.2f}%")
        return

    per_round, finals = {}, []
    for g in range(a.trials):
        rng = random.Random(a.seed + g)
        pr, final = full_game(a.players, rng, a.strategy, a.tol)
        finals.append(max(final.values()))
        for k, (turn, end, bank) in enumerate(pr, 1):
            d = per_round.setdefault(k, dict(turns=[], ends=Counter(), inc=[]))
            d["turns"].append(turn)
            d["ends"][end] += 1
            d["inc"].append(sum(bank.values()) / a.players)
    print(f"N={a.players} strategy={a.strategy} tol={a.tol}  winner EV = {statistics.mean(finals):.1f} pts")
    for k in range(1, 6):
        d = per_round[k]
        T = a.trials
        print(f"  R{k}: actions={statistics.mean(d['turns']):.2f} "
              f"collapse={d['ends'].get('trap', 0) / T * 100:4.1f}% "
              f"all_leave={d['ends'].get('all_left', 0) / T * 100:4.1f}% "
              f"income/player={statistics.mean(d['inc']):.2f}")


if __name__ == "__main__":
    main()
