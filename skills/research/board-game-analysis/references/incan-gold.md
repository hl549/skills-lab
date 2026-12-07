# Incan Gold — verified facts (new edition, as of 2026-09)

## Edition anchors
- **New edition** (matches user's box): 100 gem tokens = 60 rubies (1pt) + 40 diamonds (5pt); 5 rubies ⇄ 1 diamond trade. Treasure cards numbered **1,2,3,4,5,5,7,7,9,11,11,13,14,15,17** (sum 124). Relic/artifact cards **5,7,8,10,12**. User confirmed max treasure card = 17.
- **2006 Sunriver / 2008 Crypton edition**: 110 treasures = 60 turquoise (1) + 30 obsidian (5) + 20 gold (10); artifacts worth 5 or 10 (first 3 = 5, rest = 10); rulebook does NOT list per-card face values.

## Deck & rules (both editions, official text)
- Round deck = 15 treasure cards + remaining hazard cards + 1 artifact shuffled in at round start (rounds 1–5 use artifact values in ascending order).
- **Hazard trigger (VERBATIM)**: "If this is the **second Hazard card of the same type**, the players have been scared away from the Temple and the round is over." → same-type second card, NOT any two hazards.
- On collapse: all in-temple treasures returned; the second hazard card **removed from game** (cross-round consumption — later rounds have a thinner hazard pool).
- Alternative termination: all players leave voluntarily.
- Treasure card: value divided equally among players still in temple, **rounded down**, remainder stays on the card. Leavers split remainders equally, then bank everything in their tent (safe).
- Artifacts: only a **solo leaver** collects all on-path artifacts; multiple leavers → nobody gets them; artifacts still on path at collapse are **lost forever**.
- 5 rounds total; winner = highest treasure value (tie → most artifacts → play again).

## Verified distributions
### Collapse position (pure deck, no leaving; hazard-only subsequence first-repeat)
- Analytical: 2nd: 1/7=14.3%, 3rd: (6/7)(4/13)=26.4%, 4th: 27/91=29.7%, 5th: 81/1001=8.1%, 6th: 8.1% → expected hazard position ≈ 3.83 → ≈ **7.65 full-deck positions** (31 cards: 15 treasure + 15 hazard + 1 artifact).
- MC (200k): mean 7.64–7.67, median 7, min 2, max 22. Match confirms trigger logic.
- Cumulative: by card 3: 9.4% | 5: 28.6% | 7: 51.5% | 9: 72.2% | 11: 86.8% | 15: 98.6%.
- Safe window = cards 4–6; risk >50% from card 7.
- Thin-pool effect (pure deck): 15 hazards mean 7.64 → 14: 7.92 → 13: 8.25 → 12: 8.66 → 11: 9.21 (≈ +0.3 cards per consumed hazard).

### Per-round EV (rational threshold strategy, full 5 rounds w/ cross-round consumption; ~20–30k games)
- Winner EV: 3p ≈ 31 | 4p ≈ 23 | 5p ≈ 18 | 6p ≈ 14.7.
- 4p per round (round, artifact, mean actions, collapse%, all-leave%, income/player): (1, 5pt, 5.82, 48.5, 51.5, 4.18) → (5, 12pt, 6.16, 45.5, 54.5, 5.14).
- 6p: (6.05/54.1/2.62) → (6.53/51.3/3.29).
- Trend: later rounds longer, safer, richer (+23–26% income R1→R5) due to hazard consumption + rising artifact value.
- Extreme: never leave → 100% collapse, income 0 (any N).

## Source URLs
- 2006 Sunriver rules (text layer): https://upload.snakesandlattes.com/rules/i/IncanGold.pdf
- 2008 player aid (Universal Head): https://www.orderofgamers.com/downloads/IncanGold_v1.pdf
- New edition official rules (8p, lists treasure card values): https://media-api.bandofcapes.com/file_upload/Diamant_Rulebook_EN_V1_Light_2b381d90.pdf (linked from boredgamecompany.com product page)
- Scanned 2008 rules (no text layer): https://board-game-rules.com/wp-content/uploads/2025/01/incan-gold_Official-Rules.pdf
- GitHub digital sim (house variant — do NOT trust its card values): github.com/marcohwlam/Incan_Gold
- Components (BGG 2018 publisher info via DDG): 5 temple, 8 meeples, 8 torch + 8 camp, 30 quest = 15 treasure + 15 hazard (3×5), 5 artifacts, 110 treasures (60/30/20) [2008 numbering]
