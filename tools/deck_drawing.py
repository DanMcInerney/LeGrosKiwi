"""Draw the deck's outline and drilling pattern from cad/out/deck_holes.csv.

Run:  uv run python tools/deck_drawing.py   (after cad/build.py)
Writes docs/deck_drilling.png. Front of the robot is at the top.
"""
import csv
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import params as P

holes = list(csv.DictReader(open(os.path.join(ROOT, "cad", "out", "deck_holes.csv"))))
hx, hy, c = P.DECK_X / 2, P.DECK_Y / 2, P.CORNER_CUT
a, b = c - hx, c - hy
outline = [(hx, a), (b, hy), (-b, hy), (-hx, a), (-hx, -a), (-b, -hy), (b, -hy), (hx, -a), (hx, a)]

fig, ax = plt.subplots(figsize=(9, 9))
# plotted with robot-left to the left and robot-forward up
ax.plot([-y for x, y in outline], [x for x, y in outline], color="#333", lw=1.5)
groups = sorted({r["for"] for r in holes})
colors = plt.get_cmap("tab10")
for i, g in enumerate(groups):
    pts = [r for r in holes if r["for"] == g]
    ax.scatter([-float(r["y_mm_from_centre_left"]) for r in pts], [float(r["x_mm_from_centre_forward"]) for r in pts],
               s=[float(r["drill_mm"]) * 9 for r in pts], color=colors(i), label=f"{g} ({len(pts)} x {pts[0]['drill_mm']} mm)",
               edgecolor="k", linewidth=0.4, zorder=3)
ax.axhline(0, color="#bbb", lw=0.6)
ax.axvline(0, color="#bbb", lw=0.6)
ax.set_aspect("equal")
ax.set_xlabel("mm from centre (robot's left is on the left)")
ax.set_ylabel("mm from centre (front of robot at the top)")
ax.set_title(f"Deck: {P.DECK_X:.0f} mm long x {P.DECK_Y:.0f} mm wide, {P.DECK_T:.0f} mm plywood")
for sx in (1, -1):
    for sy in (1, -1):
        ax.annotate(f"({sx*hx:.0f}, {sy*a:.0f})", (-sy * a, sx * hx), fontsize=7, color="#555", ha="center",
                    va="bottom" if sx > 0 else "top")
        ax.annotate(f"({sx*b:.0f}, {sy*hy:.0f})", (-sy * hy, sx * b), fontsize=7, color="#555",
                    ha="right" if sy > 0 else "left", va="center")
ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=9, frameon=False)
ax.grid(alpha=0.25)
fig.tight_layout()
out = os.path.join(ROOT, "docs", "deck_drilling.png")
fig.savefig(out, dpi=130)
print("wrote", out)
