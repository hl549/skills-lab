# Schematic layout heuristics

# Layout rules that prevent overlap (learned the hard way)
- **Component names live INSIDE their box** (white fill + z above wires). Don't float a caption next to a box and hope it lines up.
- **External callouts get an explicit pointer**: an arrow (`ax.annotate(..., arrowprops=...)`) or a leader line from the text to the exact element coordinate — never bare floating text that could drift onto a wire.
- **Numbered reference system** for dense schematics: tag each component `[B1] [B2]...` and put one spec table at the bottom mapping tag→full detail. Removes free-floating comments entirely.
- **zorder layering**: background region boxes z=1 (wires above), wires z=3, small component boxes + their labels z=4+ so they sit ON TOP of passing wires = standard series-element drawing. Getting this backwards makes a wire appear to "punch through" a chip.
- **One horizontal ROW per parallel channel** (not stacked diagonally) — keeps risers vertical and avoids them crossing comments.
- **Separate signal vs power rails visually**: different color AND linestyle (e.g. solid red = ≤800 mA feed, black = return/common-ground, gray dashed = I²C/USB). Overlapping same-color lines read as "broken."
- **Font size hierarchy** (4 tiers): title > section/zone name > component label > spec note. Even spacing between rows so the canvas isn't 70% dense in one band.
