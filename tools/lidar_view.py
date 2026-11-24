"""How much of the room can a 2D lidar see from different spots on the robot?

Slices the CAD assembly (cad/out/assembly_stl, written by cad/build.py) at the
lidar's scan height and casts 720 rays from the lidar's position. A ray is
blocked if it crosses any part of the robot.

Run:  uv run python tools/lidar_view.py [--plot docs/lidar_view.png]

Not in the CAD, so not in this test: the arm itself above its base, wiring,
and whatever is bolted to the electronics trays (modelled here as a box
60 mm tall on each tray).
"""
import argparse
import csv
import glob
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import numpy as np
import trimesh
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

import params as P

STL = os.path.join(ROOT, "cad", "out", "assembly_stl")
DOCK = {"dock_holder", "dock_connector_plate", "funnel_wall_left", "funnel_wall_right", "dock_baseboard",
        "post_foot", "tag_post_2020", "tag_plate"}
OWN = {"lidar", "lidar_riser"}


def load(lift):
    """Robot parts as meshes in metres -> millimetres, with the lift down or up."""
    skip = "_up" if lift == "down" else "_down"
    meshes = {}
    for path in glob.glob(os.path.join(STL, "*.stl")):
        name = os.path.basename(path)[:-4]
        if name in DOCK or name in OWN or name.endswith(skip):
            continue
        meshes[name] = trimesh.load(path, force="mesh")
    return meshes


def outline(meshes, z):
    """Union of every part's cross-section at height z (mm)."""
    polys = []
    for name, m in meshes.items():
        if not (m.bounds[0][2] < z < m.bounds[1][2]):
            continue
        sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if sec is None:
            continue
        for loop in sec.discrete:
            pts = np.asarray(loop)[:, :2]
            if len(pts) >= 4:
                poly = Polygon(pts)
                if poly.is_valid and poly.area > 1:
                    polys.append(poly)
    # things on the electronics trays: a 60 mm tall box on each
    top = P.DECK_TOP + 10
    if top < z < top + 60:
        from parts import TRAY
        for sy in (1, -1):
            polys.append(box(P.TRAY_X - TRAY[0] / 2, sy * P.TRAY_Y - TRAY[1] / 2, P.TRAY_X + TRAY[0] / 2, sy * P.TRAY_Y + TRAY[1] / 2))
    return unary_union(polys) if polys else None


def view(shape, x, y, n=720, reach=3000.0, own_radius=45.0):
    """Angles (degrees, 0 = straight ahead, positive = left) the lidar can see."""
    origin = Point(x, y)
    clear = shape.difference(origin.buffer(own_radius)) if shape is not None else None
    seen = []
    for i in range(n):
        a = -math.pi + 2 * math.pi * i / n
        if clear is None or not LineString([(x, y), (x + reach * math.cos(a), y + reach * math.sin(a))]).intersects(clear):
            seen.append(math.degrees(a))
    return seen


def sectors(seen, step=0.5):
    if not seen:
        return []
    runs, start, prev = [], seen[0], seen[0]
    for a in seen[1:]:
        if a - prev > step * 1.5:
            runs.append((start, prev))
            start = a
        prev = a
    runs.append((start, prev))
    if len(runs) > 1 and runs[0][0] <= -180 + step and runs[-1][1] >= 180 - 2 * step:
        runs[0] = (runs[-1][0] - 360, runs[0][1])        # join across the back
        runs.pop()
    return runs


UNDER = P.DECK_BOTTOM - 13 - P.LIDAR_SCAN           # scan height when hung upside down under the deck
CORNER = (165.0, 185.0)                             # front-left of the deck, beside the arm's shelf
CANDIDATES = [
    # label, x, y, scan height above the floor
    ("A  under the front edge, upside down (first drawing)", 268.0, 0.0, UNDER),
    ("B  under the deck, dead centre, upside down", 0.0, 0.0, UNDER),
    ("C  under the front edge, 70 mm proud of it", P.DECK_X / 2 + 42, 0.0, UNDER),
    ("D  on the deck, front-left corner", CORNER[0], CORNER[1], P.DECK_TOP + 5 + P.LIDAR_SCAN),
    ("E  front-left corner on a 60 mm riser", CORNER[0], CORNER[1], P.DECK_TOP + 60 + P.LIDAR_SCAN),
    ("F  on top of the lift", P.MAST_REAR_X + P.MAST_PROFILE / 2, 0.0,
     P.DECK_TOP + P.MAST_BODY + P.MAST_COUPLER + P.LIFT_MOTOR_L + 12 + P.LIDAR_SCAN),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot")
    args = ap.parse_args()
    results = []
    print(f"{'position':54s} {'scan':>7s}  {'lift down':>10s} {'lift up':>9s}   clear views with the lift down (0 = ahead, + = left)")
    for label, x, y, z in CANDIDATES:
        row = {}
        for lift in ("down", "up"):
            seen = view(outline(load(lift), z), x, y)
            row[lift] = seen
        runs = [r for r in sectors(row["down"]) if r[1] - r[0] >= 5]
        runs = [(a + 360, b + 360) if a < -180 else (a, b) for a, b in runs]
        widest = max((b - a for a, b in runs), default=0)
        text = f"widest unbroken view {widest:.0f} deg; " + ", ".join(f"{a:+.0f} to {b:+.0f}" for a, b in runs)
        print(f"{label:54s} {z:4.0f} mm  {len(row['down'])/2:6.0f} deg {len(row['up'])/2:6.0f} deg   {text}")
        results.append((label, x, y, z, row))
    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(2, 3, figsize=(13, 8.6), subplot_kw=dict(projection="polar"))
        for ax, (label, x, y, z, row) in zip(axes.flat, results):
            ang = np.radians(np.arange(-180, 180, 0.5))
            mask = np.isin(np.round(np.degrees(ang) * 2), np.round(np.array(row["down"]) * 2))
            ax.bar(ang[mask], 1.0, width=np.radians(0.5), color="#2a9d8f", alpha=0.9)
            ax.bar(ang[~mask], 1.0, width=np.radians(0.5), color="#c9c9c9", alpha=0.9)
            ax.set_theta_zero_location("N")
            ax.set_yticks([])
            ax.set_xticks(np.radians([0, 90, 180, 270]))
            ax.set_xticklabels(["ahead", "left", "behind", "right"], fontsize=8)
            ax.set_title(f"{label}\n{len(row['down'])/2:.0f} deg clear, scan {z:.0f} mm above floor", fontsize=8.5)
        fig.suptitle("What the lidar sees from each position (green = clear, grey = blocked by the robot), lift down", fontsize=11)
        fig.tight_layout()
        fig.savefig(args.plot, dpi=120)
        print("plot:", args.plot)


if __name__ == "__main__":
    main()
