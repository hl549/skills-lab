# Azul (花砖物语) — verified rulebook facts

Status as of 2026-10-01: rules verified from the official English rulebook; probability analysis NOT yet run (pending user confirming which player-board side they play — see Next steps).

## Official rulebook (authoritative source)

- Game: Azul, Michael Kiesling, © 2018 Plan B Games Inc. (Next Move).
- Working official English PDF (6 pages, real text layer): `https://cdn.1j1ju.com/medias/03/14/fd-azul-rulebook.pdf`
- DEAD sources (return HTML, not PDF — verified via `file`):
  - `https://www.boardgamesbot.com/assets/games-library/azul/manual_eng.pdf`
  - `https://board-game-rules.com/wp-content/uploads/azul-rules.pdf`
  - Always `file` a downloaded "rules PDF" before pdftotext; try 2–3 candidates from a DuckDuckGo-lite search.

## Components (from rulebook text layer)

- 100 tiles: 20 of each of 5 colors.
- Factory displays: 2p → 5, 3p → 7, 4p → 9 displays; each filled with 4 random tiles.
- Player board: wall 5×5; 5 pattern lines of lengths 1,2,3,4,5; floor line = 5 spaces scored **−1, −2, −3, −4, −5** (these values are printed on the board ART — not in the text layer; read via `pdftoppm -r 130+ -png` + vision).

## Round structure (multiple rounds; NOT a fixed 4 rounds)

- Game ends right after the Wall-tiling phase in which ≥1 player completes a horizontal line of 5 consecutive tiles on their wall.
- Each round = 3 phases:
  - A. Factory offer (alternating turns): pick ALL tiles of one color from a factory (rest of that display → table center), OR pick all of one color from the center. First player to pick from the center takes the start-player marker → leftmost free floor space.
  - B. Wall-tiling (simultaneous): for each COMPLETE pattern line, move its rightmost tile to the same-color row of the wall; score immediately: no orthogonally adjacent tile → 1 pt; else count all horizontally linked tiles (incl. new) + all vertically linked tiles (incl. new) — both can apply. Then remove leftover tiles of lines now empty at rightmost space to the box lid; other pattern lines carry over.
  - C. Prepare next round: start-marker holder refills each factory with 4 from the bag; if bag empty, refill with lid tiles.
- Constraint from round 2 on: may not place a color in a pattern line whose corresponding wall row already holds that color.
- Floor line: any tile not placed on a pattern line falls to the floor (left→right), scored −1…−5 at wall-tiling time (floor may not go below 0).

## End-of-game bonus scoring

- +2 per complete horizontal line of 5.
- +7 per complete vertical column of 5.
- +10 per color with all 5 tiles placed on the wall.
- Tiebreak: more complete horizontal lines, else shared victory.

## Variant play (IMPORTANT — likely source of user's "不一样")

- Gray side of the player board: same rules EXCEPT when moving a tile from a complete pattern line you may place it on ANY empty space of the corresponding wall row; additionally no color may appear more than once in any wall row OR column. If the rightmost tile cannot be legally placed, the whole pattern line's tiles go to the floor line.

## Memory-error log (2026-10-01)

Memory-based pre-verification answer got 3 things wrong: (1) "4 rounds, pick 4/3/2/1" — rounds are unbounded until a 5-line completes; (2) "row of 4/5/6 → 4/6/8 pts" — real scoring is adjacency-run based; (3) "tiles placed directly on wall" — there is a pattern-line layer first. Lesson: for ANY new game, fetch the official PDF before answering, even when the game feels familiar.

## Next steps

- Confirm with user which player-board side their edition uses (colored = standard; gray = variant) — many "跟我玩的不太一样" reports reduce to this.
- Candidate analyses (not yet run): per-round draft EV per factory/center state; floor-penalty EV vs pattern-line capacity; P(complete 5-line by round k); end-bonus (+2/+7/+10) trigger frequencies by player count.
