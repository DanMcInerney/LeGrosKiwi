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
h = P.DECK / 2
cut = P.WHEEL_FACE_R * math.sqrt(2) - h
outline = [(h, cut), (cut, h), (-cut, h), (-h, cut), (-h, -cut), (-cut, -h), (cut, -h), (h, -cut), (h, cut)]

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
ax.set_title(f"Deck: {P.DECK:.0f} mm square, {P.DECK_T:.0f} mm plywood, corners cut back {h - cut:.0f} mm")
ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5), fontsize=9, frameon=False)
ax.grid(alpha=0.25)
fig.tight_layout()
out = os.path.join(ROOT, "docs", "deck_drilling.png")
fig.savefig(out, dpi=130)
print("wrote", out)
