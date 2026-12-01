"""The selected 24 × 22 layout, in millimetres, for manual illustrations."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FIT = json.loads((ROOT / "docs/footprint/fit.json").read_text(encoding="utf-8"))
SELECTED = next(row for row in FIT["candidates"] if row["id"] == "24x22")
LENGTH = SELECTED["length_mm"]
WIDTH = SELECTED["width_mm"]
CHAMFER = FIT["chamfer_leg_mm"]
SHIFTS = SELECTED["transforms_by_label"]


def outline():
    x, y, c = LENGTH / 2, WIDTH / 2, CHAMFER
    return [(x, y-c), (x-c, y), (-x+c, y), (-x, y-c),
            (-x, -y+c), (-x+c, -y), (x-c, -y), (x, -y+c)]


def wheel_bores():
    with (ROOT / "cad/out/24x22/deck_holes.csv").open(encoding="utf-8") as f:
        return [(float(r["x_mm_from_centre_forward"]), float(r["y_mm_from_centre_left"]), float(r["drill_mm"]))
                for r in csv.DictReader(f) if r["for"] == "wheel pod"]


def deck_solid():
    # Same drill operation and top-face datum as cad.parts.deck, on the selected blank.
    from build123d import Pos
    import parts as K
    import params as P
    deck = K.prism_xy(outline(), -P.DECK_T, 0)
    return deck.cut(*(Pos(x, y, 0) * K.cyl_z(d, P.DECK_T + 2, -P.DECK_T - 1)
                      for x, y, d in wheel_bores()))
