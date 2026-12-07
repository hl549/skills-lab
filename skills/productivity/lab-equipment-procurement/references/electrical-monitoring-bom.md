# Electrical V/I Monitoring BOM (wire-count level)

Use when the task is "monitor N electrodes/branches simultaneously, log to PC" — the deliverable is a
**shopping-level BOM + labeled wiring schematic**, not just a parts list. This user's phrasing:
"buy everything in between ... to the level of detail of even including number of connecting wires".

## INA226 sizing (TI datasheet-verified 2026-08)

- Shunt input full scale is **fixed ±81.9 mV** on the chip itself; bus voltage 0–36 V; shunt-register
  LSB = 25 µV; I_LSB programmable via Cal register (typical 1 mA/bit).
- `R_shunt ≈ 82 mΩ per A of max channel current` (≈24 % headroom): at I_max the shunt reads ≤ ~66 mV.
  For 0.8 A max → **82 mΩ ±1 % metal foil, 4-terminal preferred**.
- **Pitfall that bit us:** quoting R = 0.33 Ω / 1 A from a remembered "±327 mV range" (a different chip
  class) saturates an INA226 at ~81 mA. ALWAYS curl the datasheet PDF and extract with pypdf before
  quoting any full-scale number: `curl -sL <ti.com/lit/ds/symlink/ina226.pdf>` then pypdf text search
  for "Shunt voltage input range".
- Per-branch fast fuse ≈1.25× max operating current on the **positive** side only (shared return cannot
  be fused per branch). The shunt is NOT a fuse — say so in the doc.

## Topology (N electrodes sharing electrolyte/common return)

Per channel CH-i: `PSU+ → TB IN+ → F_i → R_i(82 mΩ) → OUT+ TB → electrode E_i`, with Kelvin taps
(VS+/VS− at supply-side node, VIN+ at electrode-side node). All returns join one bus (size gauge one
step up for the summed current: AWG16 return vs AWG18 branches at ≤0.8 A/branch). **Single star ground:**
PSU− + board GND + PC USB ground (+ metal cell chassis) meet at exactly ONE point; no second path.
I²C addresses 0x40…(0x40+N-1), fixed polling order → channels time-aligned by construction, one loop
≈5–10 ms → 10–100 Hz timestamped CSV with per-channel ∫I dt / ∫P dt integration.

## Wire-count-level BOM pattern (what "including number of wires" means here)

Every purchased line gets an exact qty: red AWG18 silicone ×N @ ~1 m each (branch feeds), PSU feed
~0.5 m, black return ~0.9 m + star-ground ties, USB A→B shielded 0.5 m ×1, on-board jumpers ≈30×10 cm
(= N×5 sense/interconnect + I²C bus links + rails) cut from spools, terminal blocks by pin count
(IN+ 2P ×1, OUT 2P ×N, COM− 3P star point ×1), sealed IP68 gland feed-throughs ×(N+1) for the cell wall,
heat-shrink spool, dielectric grease. Tag each line **[B#]** and mirror those tags in the schematic labels.

## Deliverable format (WeChat / EN budget flow)

- **Schematic:** matplotlib wiring diagram → PNG @150 dpi, coordinate layout: PSU top-left, monitor
  board as dashed enclosure center with N rows (fuse/shunt/INA226/TB per row), cell right (electrodes
  staggered in liquid), PC bottom-left; color-code red/black/purple(USB); every purchased item labeled [B#].
  Verify layout via vision_analyze before sending (local model has no vision). Script pattern:
  `wire(pts)`, `box()`, zigzag `resistor()`, fuse = small box + center line.
- **Word doc:** python-docx — title, embedded PNG (Inches width), BOM table with exact qtys, sizing
  rationale section (show the arithmetic: shunt limit, fuse margin, wire gauge drop), topology code block,
  wet-environment safety bullets, budget summary row + recommended ask. venv `~/.venvs/xlsx` for openpyxl/
  pypdf/python-docx; `~/.venvs/plots` for matplotlib (Noto fonts).
- Save both to `/home/haihanli/docs/`, send via MEDIA:.
