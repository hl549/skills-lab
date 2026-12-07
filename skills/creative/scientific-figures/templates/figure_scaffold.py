"""Matplotlib science-figure scaffold.

Copy to ./figures/<name>.py, edit geometry/labels, run with:
    /home/haihanli/.venvs/plots/bin/python <this-file>

Conventions that prevent the common layout bugs (see SKILL.md Pitfalls):
  * Every device = a box drawn in data coordinates; labels sit INSIDE it or in a free corridor.
  * A pipe chain sharing an elbow corner is ONE multi-point polyline call, never two plots.
  * ALL patches imported up front (a local import inside a helper -> NameError at top level).
  * Save BOTH .png (dpi=200) and .svg for paper insertion.
"""
import os
os.makedirs("./figures", exist_ok=True)

import matplotlib
matplotlib.use("Agg")                      # headless host, no display server
import matplotlib.pyplot as plt
from matplotlib.patches import (FancyBboxPatch, FancyArrowPatch, Rectangle,
                                Circle, Polygon)

# ---- fonts: CJK first, DejaVu fallback so mathtext ($r_c$, $\delta$) renders ----
plt.rcParams["font.family"] = ["Noto Sans CJK SC", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

INK  = "#3b5266"   # neutral ink (frames, arrows)
H2C  = "#2e75b6"   # stream A color (e.g. H2 / cathode side)
O2C  = "#c96a24"   # stream B color (e.g. O2 / anode side)
LQC  = "#2e6f6a"   # liquid phase color
UTY  = "#8a93a3"   # utility lines (dashed grey)

fig, ax = plt.subplots(figsize=(14, 9), dpi=200)
ax.set_xlim(0, 28); ax.set_ylim(0, 15)     # explicit world coords; draw in them
ax.axis("off")                             # schematic: no axes/grid


def box(x, y, w, h, fc="#eef4f9", ec=INK, lw=1.8, rounded=True):
    style = "round,pad=0,rounding_size=0.25" if rounded else "pad=0"
    b = FancyBboxPatch((x, y), w, h, boxstyle=style, fc=fc, ec=ec, lw=lw)
    ax.add_patch(b)
    return b


def pipe(pts, color, lw=2.4):
    """ONE polyline for the whole chain — keeps elbow corners continuous."""
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.plot(xs, ys, color=color, lw=lw, solid_capstyle="round", zorder=3)


def flow_arrow(x1, y1, x2, y2, color="#6a7686", lw=2.4):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=15, lw=lw, color=color, zorder=4))


def label(x, y, s, fs=9, c="#4a5a70", ha="center", va="center"):
    ax.text(x, y, s, fontsize=fs, color=c, ha=ha, va=va)


# ================= TITLE =================
label(14, 14.6, "图标题（设备与流股）", fs=15, c=INK)

# ================= DEVICE: example electrolyzer cell =================
box(2.8, 4.6, 4.6, 7.0)                                    # device body
ax.add_patch(Rectangle((3.9, 5.2), 0.32, 5.7, fc="#7d8ea6", ec="none"))   # left electrode
ax.add_patch(Rectangle((6.1, 5.2), 0.32, 5.7, fc="#7d8ea6", ec="none"))   # right electrode
ax.plot([5.0, 5.0], [5.2, 10.9], color="#c0392b", ls=(0, (4, 3)), lw=1.6) # membrane
label(3.9, 11.3, "左电极", fs=7.5)
label(6.2, 11.3, "右电极", fs=7.5)
label(5.0, 8.1, "膜", fs=7.5, c="#c0392b")                 # rotated text: add rotation=90
# title sits ABOVE the box in a free corridor (y > box top), never overlapping pipes
label(5.1, 12.6, "① 设备名", fs=11.5, c=INK)
ax.texts[-1].set_fontweight("bold")

# ================= STREAM: one elbow chain = one pipe() call =================
pipe([(7.4, 9.8), (11.0, 9.8)], H2C)                       # horizontal out of device
flow_arrow(10.6, 9.8, 11.3, 9.8)
label(9.3, 10.35, "流股说明", fs=8.5)

# ================= LEGEND (optional, bottom-right free corner) =================
lg = Rectangle((24.3, 0.9), 3.4, 2.6, fc="white", ec=UTY, lw=1.0); ax.add_patch(lg)
for i, (c, t) in enumerate([(H2C, "流股 A"), (O2C, "流股 B"), (LQC, "液相")]):
    yy = 3.0 - i * 0.7
    ax.plot([24.7, 25.8], [yy, yy], color=c, lw=2.4)
    label(26.9, yy, t, fs=8.5)

# ================= SAVE: png + svg =================
out = "./figures/example_figure.png"
fig.savefig(out, bbox_inches="tight", facecolor="white")
svg = out.replace(".png", ".svg")
fig.savefig(svg, bbox_inches="tight", facecolor="white")
print("saved:", out, os.path.getsize(out), "bytes; svg:", os.path.getsize(svg))
