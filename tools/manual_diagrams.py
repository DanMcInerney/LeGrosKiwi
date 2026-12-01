"""Flat drawings for the build manuals: wiring diagrams, the deck's cutting and
drilling drawings, a 1:1 corner template, the wheel-direction chart and the
stage map. Drawn with matplotlib; every deck number comes from cad/params.py
through tools/manual_parts.py.

    uv run python tools/manual_diagrams.py            # all of them
    uv run python tools/manual_diagrams.py --list
    uv run python tools/manual_diagrams.py deck_drill wiring_one_motor

Pictures of parts (Blender renders) are in tools/manual_scenes.py.
"""
from __future__ import annotations

import io
import math
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import manual_parts as M  # noqa: E402
from manual_parts import P  # noqa: E402
from manual_render import ACCENT, CALLOUT, COLORS, INK, MAX_KB, MAX_WIDTH, ROOT  # noqa: E402

OUT = os.path.join(ROOT, "instructions")
IN = 25.4
plt.rcParams.update({"font.family": "DejaVu Sans", "font.weight": "bold", "font.size": 13,
                     "axes.linewidth": 0, "savefig.facecolor": "white"})

# wire colours, the same in every wiring diagram
WIRE = dict(power="#c62828", can="#1565c0", combo="#6a1b9a", usb="#455a64", mains="#212121")
WIRE_NAME = dict(power="24 V power (2 wires)", can="CAN (2 wires)", combo="XT30(2+2) cable: 24 V and CAN together",
                 usb="USB cable", mains="mains cable")
CHECK = "#b35900"     # text for things you must check yourself

DIAGRAMS = {}


def diagram(fn):
    DIAGRAMS[fn.__name__] = fn
    return fn


# --- helpers ----------------------------------------------------------------------------

def save(fig, rel: str, width_px: int = 1600) -> None:
    """Save a figure as a PNG at most MAX_WIDTH wide and MAX_KB in size."""
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    w_in = fig.get_size_inches()[0]
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=min(width_px, MAX_WIDTH) / w_in)
    plt.close(fig)
    img = Image.open(buf).convert("RGB")
    for colours in (256, 128, 64, 32):
        img.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(path, optimize=True)
        kb = os.path.getsize(path) / 1024
        if kb <= MAX_KB:
            break
    else:
        raise ValueError(f"{path} is {kb:.0f} KB, over {MAX_KB}")
    print(f"wrote {os.path.relpath(path, ROOT)} ({img.size[0]} x {img.size[1]}, {kb:.0f} KB)", file=sys.stderr)


def canvas(w: float, h: float, w_in: float = 16):
    """A figure whose data units are w x h, no axes, white."""
    fig = plt.figure(figsize=(w_in, w_in * h / w))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, title, note="", colour="#f4f6f8", edge=INK, note_colour="#333333", size=15):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=1.2", fc=colour, ec=edge, lw=2.5))
    if note:
        ax.text(x + w / 2, y + h * 0.66, title, ha="center", va="center", fontsize=size, color=INK)
        ax.text(x + w / 2, y + h * 0.30, note, ha="center", va="center", fontsize=size - 4, color=note_colour,
                fontweight="normal", linespacing=1.25)
    else:
        ax.text(x + w / 2, y + h / 2, title, ha="center", va="center", fontsize=size, color=INK)
    return (x, y, w, h)


def wire(ax, pts, kind, label="", label_at=0.5, label_side=(0, 1.4), lw=5):
    xs, ys = zip(*pts)
    ax.plot(xs, ys, color=WIRE[kind], lw=lw, solid_capstyle="round", ls="--" if kind == "mains" else "-", zorder=1)
    if label:
        # label at a fraction along the longest segment
        segs = list(zip(pts[:-1], pts[1:]))
        a, b = max(segs, key=lambda s: math.dist(*s))
        mx, my = a[0] + (b[0] - a[0]) * label_at, a[1] + (b[1] - a[1]) * label_at
        ax.text(mx + label_side[0], my + label_side[1], label, ha="center", va="bottom" if label_side[1] >= 0 else "top",
                fontsize=11, color=WIRE[kind], bbox=dict(fc="white", ec="none", pad=1.5))


def legend(ax, x, y, kinds):
    for i, k in enumerate(kinds):
        yy = y - i * 3.2
        ax.plot([x, x + 6], [yy, yy], color=WIRE[k], lw=5, ls="--" if k == "mains" else "-")
        ax.text(x + 7.5, yy, WIRE_NAME[k], va="center", fontsize=11, fontweight="normal")


def mid_left(b):
    return (b[0], b[1] + b[3] / 2)


def mid_right(b):
    return (b[0] + b[2], b[1] + b[3] / 2)


def mid_top(b):
    return (b[0] + b[2] / 2, b[1] + b[3])


def mid_bottom(b):
    return (b[0] + b[2] / 2, b[1])


def frac(v: float, den: int = 16) -> str:
    """Inches as a mixed fraction to the nearest 1/den: 3.3125 -> 3 5/16"."""
    n = round(v * den)
    whole, rest = divmod(n, den)
    if rest == 0:
        return f'{whole}"'
    g = math.gcd(rest, den)
    return f'{whole} {rest // g}/{den // g}"' if whole else f'{rest // g}/{den // g}"'


# --- deck numbers -----------------------------------------------------------------------------

HALF = P.DECK_X / 2                      # deck is square
CUT_BACK = HALF * 2 - P.CORNER_CUT       # how far each corner cut starts from the corner, along both edges
CUT_LEN = CUT_BACK * math.sqrt(2)


def corner_holes():
    """The four holes of the front-left corner as (from the front edge, from the left edge), mm."""
    out = []
    for x, y in M.wheel_pod_holes():
        if x > 0 and y > 0:
            out.append((HALF - x, HALF - y))
    return sorted(out)


def holes_from_cut():
    """Same four holes measured from the corner cut: (along the cut from its middle, in from the cut)."""
    out = []
    for a, b in corner_holes():
        x, y = HALF - a, HALF - b
        out.append(((x - y) / math.sqrt(2), (P.CORNER_CUT - (x + y)) / math.sqrt(2)))
    return out


# --- wiring -----------------------------------------------------------------------------------

def _bench_power(ax, top_y):
    """Mains, the arm's 24 V supply, the stop module and the separation board, left to right."""
    sup = box(ax, 2, top_y, 17, 11, "24 V supply", "the arm's\n(arm unplugged)")
    stop = box(ax, 27, top_y, 18, 11, "Stop module", "Seeed 'power discharge'\nred button", colour="#fde8e8")
    sep = box(ax, 53, top_y, 19, 11, "Separation board", "the arm's: XT30(2+2)\nout, 2-pin CAN lead")
    wire(ax, [(10.5, top_y + 16), (10.5, top_y + 11)], "mains")
    ax.text(12, top_y + 15, "to the wall socket", fontsize=11, va="center")
    wire(ax, [mid_right(sup), mid_left(stop)], "power", "24 V lead", label_side=(0, 0.8))
    wire(ax, [mid_right(stop), mid_left(sep)], "power", "24 V lead", label_side=(0, 0.8))
    return sup, stop, sep


def _bench_can(ax, sep, y):
    usb = box(ax, 53, y, 19, 9, "USB-CAN adapter", "the arm's")
    lap = box(ax, 86, y, 16, 9, "Laptop", "Windows or Linux")
    wire(ax, [mid_bottom(sep), mid_top(usb)], "can", "2-pin CAN", label_side=(6, 0))
    wire(ax, [mid_right(usb), mid_left(lap)], "usb", "USB-C", label_side=(0, 0.8))
    return usb, lap


@diagram
def wiring_one_motor():
    fig, ax = canvas(110, 62)
    sup, stop, sep = _bench_power(ax, 36)
    usb, lap = _bench_can(ax, sep, 12)
    mot = box(ax, 86, 36, 16, 11, "Motor", "DM-J4310-2EC\nany XT30(2+2) port", colour="#e3e6ea")
    wire(ax, [mid_right(sep), mid_left(mot)], "combo", "XT30(2+2)", label_side=(0, 0.8))
    ax.text(2, 60, "Stage 1: one motor on the bench", fontsize=18, va="top")
    ax.text(2, 55.5, "Unplug the arm's cable from the separation board first. Mains plug out while you connect anything.",
            fontsize=12, va="top", fontweight="normal")
    ax.text(36, 33, "check: does the button\ncut the 24 V? (meter)", ha="center", va="top", fontsize=11, color=CHECK)
    legend(ax, 2, 22, ["mains", "power", "combo", "can", "usb"])
    save(fig, "stage-01-one-motor/img/wiring.png")


@diagram
def wiring_four_bench():
    fig, ax = canvas(124, 62)
    sup, stop, sep = _bench_power(ax, 36)
    usb, lap = _bench_can(ax, sep, 12)
    x = 80
    prev = mid_right(sep)
    for i in range(4):
        m = box(ax, x + i * 11, 37, 9, 9, f"ID {i + 1}", colour="#e3e6ea", size=14)
        wire(ax, [prev, mid_left(m)], "combo")
        prev = mid_right(m)
    ax.text(x + 21, 49, "motors chained port to port", ha="center", fontsize=12, color=WIRE["combo"])
    ax.text(x + 21, 34.5, "check: CAN-H to CAN-L reads\nabout 60 Ω, power off", ha="center", va="top",
            fontsize=11, color=CHECK)
    ax.text(2, 60, "Stage 3: four motors on the bench", fontsize=18, va="top")
    ax.text(2, 55.5, "Same supply, stop module, separation board and adapter as stage 1. Arm still unplugged.",
            fontsize=12, va="top", fontweight="normal")
    ax.text(36, 33, "check: button cuts 24 V", ha="center", va="top", fontsize=11, color=CHECK)
    legend(ax, 2, 22, ["mains", "power", "combo", "can", "usb"])
    save(fig, "stage-03-four-wheels/img/wiring.png")


@diagram
def wiring_deck():
    """Top view of the deck, front up: the chain FL 1 -> RL 2 -> RR 3 -> FR 4, and the tether."""
    s = 0.1                                   # drawing units per mm
    fig, ax = canvas(120, 90)
    cx, cy = 42, 44                           # deck centre in the drawing

    def at(xr, yr):                           # robot (x forward, y left) -> drawing (right, up), front up
        return (cx - yr * s, cy + xr * s)

    c = P.CORNER_CUT
    outline = [(HALF, c - HALF), (HALF, HALF - c), (c - HALF, -HALF), (HALF - c, -HALF),
               (-HALF, HALF - c), (-HALF, c - HALF), (HALF - c, HALF), (c - HALF, HALF)]
    ax.add_patch(Polygon([at(x, y) for x, y in outline], closed=True, fc=COLORS["wood"], ec=INK, lw=2))
    ax.text(*at(HALF + 25, 0), "FRONT", ha="center", va="bottom", fontsize=15)
    motors = []
    for i in range(4):
        loc = M.pod_location(i)
        back = (loc * M.Pos(M.MOTOR_BACK, 0, 0)).position
        face = (loc * M.Pos(0, 0, 0)).position
        p0, p1 = at(back.X, back.Y), at(face.X, face.Y)
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=COLORS["motor"], lw=26, solid_capstyle="butt")
        motors.append(p0)
        name = M.WHEEL_NAMES[i]
        tx, ty = at(120 * math.copysign(1, back.X), 115 * math.copysign(1, back.Y))
        ax.text(tx, ty, f"ID {i + 1}\n{name}", ha="center", va="center", fontsize=13)
    # chain along the inside of the deck, motor back to motor back
    for a, b in zip(motors[:-1], motors[1:]):
        wire(ax, [a, b], "combo")
    gap = math.dist(*[(lambda v: (v.X, v.Y))((M.pod_location(i) * M.Pos(M.MOTOR_BACK, 0, 0)).position) for i in (0, 1)])
    ax.text(*at(0, HALF - 195), f"about {gap:.0f} mm\nback to back", ha="center", va="center", fontsize=11,
            color=WIRE["combo"])
    ax.text(*at(-HALF + 95, 0), f"about {gap:.0f} mm", ha="center", va="center", fontsize=11, color=WIRE["combo"])
    # tether from the first motor to the bench gear
    sep = box(ax, 88, 64, 28, 10, "Separation board", "stop module, supply,\nadapter, laptop: on the bench")
    wire(ax, [motors[0], (motors[0][0], 69), (88, 69)], "combo", "tether: XT30(2+2)", label_side=(0, 0.8), label_at=0.6)
    ax.text(88, 56, "check: is each cable long enough?\nMeasure the motors' cables first.\n"
                    "Damiao's manual does not give a length.", fontsize=11, color=CHECK, va="top")
    ax.text(2, 88, "Stage 4: the chain on the deck (seen from above, front up)", fontsize=17, va="top")
    legend(ax, 88, 30, ["combo"])
    ax.text(88, 24, "Motors are under the deck;\nthe chain runs under it too.", fontsize=11, fontweight="normal",
            va="top")
    save(fig, "stage-04-deck-and-first-drive/img/wiring.png")


# --- deck drawings ----------------------------------------------------------------------------

def _deck_outline(ax, o, s=1.0, **kw):
    """Draw the cut deck with its lower-left (rear-right... see caller) at o; returns the outline points."""
    c = P.CORNER_CUT
    pts = [(HALF, c - HALF), (HALF, HALF - c), (c - HALF, -HALF), (HALF - c, -HALF),
           (-HALF, HALF - c), (-HALF, c - HALF), (HALF - c, HALF), (c - HALF, HALF)]
    ax.add_patch(Polygon([(o[0] + x * s, o[1] + y * s) for x, y in pts], closed=True, **kw))


def dim(ax, a, b, text, off=(0, 0), colour=INK, size=12, ext=True):
    """A dimension line from a to b with arrows both ends, text at the middle shifted by off."""
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="<|-|>", mutation_scale=16, color=colour, lw=1.6))
    mx, my = (a[0] + b[0]) / 2 + off[0], (a[1] + b[1]) / 2 + off[1]
    ax.text(mx, my, text, ha="center", va="center", fontsize=size, color=colour,
            bbox=dict(fc="white", ec="none", pad=1.2))


@diagram
def deck_cut():
    """The square sheet, the four corner cuts, in mm and inches."""
    fig, ax = canvas(1080, 820)
    o = (410, 400)                                # sheet centre in drawing units (1 unit = 1 mm)
    sq = Rectangle((o[0] - HALF, o[1] - HALF), P.DECK_X, P.DECK_X, fc="none", ec="#999999", lw=1.5, ls="--")
    ax.add_patch(sq)
    _deck_outline(ax, o, fc=COLORS["wood"], ec=INK, lw=2.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            corner = (o[0] + sx * HALF, o[1] + sy * HALF)
            ax.add_patch(Polygon([corner, (corner[0] - sx * CUT_BACK, corner[1]), (corner[0], corner[1] - sy * CUT_BACK)],
                                 closed=True, fc="#f3d0d0", ec=ACCENT, lw=0, hatch="//"))
            ax.plot([corner[0] - sx * CUT_BACK, corner[0]], [corner[1], corner[1] - sy * CUT_BACK], color=ACCENT, lw=3)
    # dimensions on the top-left corner (front-left): front is up
    tl = (o[0] - HALF, o[1] + HALF)
    dim(ax, (tl[0], tl[1] + 28), (tl[0] + CUT_BACK, tl[1] + 28),
        f"{CUT_BACK:.1f} mm  ({frac(CUT_BACK / IN)})", off=(0, 16))
    dim(ax, (tl[0] - 28, tl[1]), (tl[0] - 28, tl[1] - CUT_BACK), f"{CUT_BACK:.1f} mm\n({frac(CUT_BACK / IN)})",
        off=(0, 0))
    dim(ax, (o[0] - HALF, o[1] - HALF - 30), (o[0] + HALF, o[1] - HALF - 30),
        f"{P.DECK_X:.1f} mm  (24\")", off=(0, -18))
    dim(ax, (o[0] + HALF + 30, o[1] - HALF), (o[0] + HALF + 30, o[1] + HALF), f"{P.DECK_X:.1f} mm\n(24\")",
        off=(0, 0))
    ax.text(o[0], o[1] + HALF + 70, "FRONT", ha="center", fontsize=16)
    ax.text(o[0], o[1], f"{P.DECK_T:.0f} mm plywood\nseen from above", ha="center", va="center", fontsize=14)
    x0 = 800
    ax.text(x0, 760, "Cutting the deck", fontsize=20, va="top")
    lines = [f"Sheet: {P.DECK_X:.1f} mm (24 in) square,",
             f"{P.DECK_T:.0f} mm (about 3/4 in) plywood.", "",
             "Cut off all four corners.", "",
             "Each cut starts",
             f"{CUT_BACK:.1f} mm ({frac(CUT_BACK / IN)}) from",
             "the corner on both edges,", "so every cut is at 45 degrees.", "",
             f"Each cut edge is {CUT_LEN:.1f} mm", f"({frac(CUT_LEN / IN)}) long. Check it.", "",
             "Red: wood you cut away.", "",
             "Mark the holes first", "(drilling drawing), while", "the sheet is still square."]
    ax.text(x0, 715, "\n".join(lines), fontsize=13, va="top", fontweight="normal", linespacing=1.35)
    save(fig, "stage-04-deck-and-first-drive/img/deck-cut.png")


@diagram
def deck_drill():
    """The 16 wheel-mount holes, each dimensioned from the deck's two nearest edges."""
    fig, ax = canvas(1080, 820)
    o = (410, 400)
    ax.add_patch(Rectangle((o[0] - HALF, o[1] - HALF), P.DECK_X, P.DECK_X, fc="none", ec="#999999", lw=1.5, ls="--"))
    _deck_outline(ax, o, fc=COLORS["wood"], ec=INK, lw=2.5)
    for x, y in M.wheel_pod_holes():
        p = (o[0] - y, o[1] + x)                # front up, left on the left
        ax.add_patch(Circle(p, 9, fc="white", ec=INK, lw=2))
        ax.plot([p[0] - 14, p[0] + 14], [p[1], p[1]], color=INK, lw=1)
        ax.plot([p[0], p[0]], [p[1] - 14, p[1] + 14], color=INK, lw=1)
    # dimension the front-left corner (top-left of the drawing)
    letters = "ABCD"
    tl = (o[0] - HALF, o[1] + HALF)
    for k, (f, l) in enumerate(corner_holes()):
        p = (tl[0] + l, tl[1] - f)
        ax.text(p[0] + 13, p[1] + 13, letters[k], fontsize=13, color=CALLOUT)
        if k == 0:   # show how A is measured
            ax.plot([p[0], p[0]], [tl[1], p[1]], color=CALLOUT, lw=1, ls=":")
            ax.plot([tl[0], p[0]], [p[1], p[1]], color=CALLOUT, lw=1, ls=":")
            dim(ax, (p[0] - 0, tl[1] + 0), (p[0], p[1] + 10), "", colour=CALLOUT)
            dim(ax, (tl[0], p[1] + 0), (p[0] - 10, p[1]), "", colour=CALLOUT)
            ax.text(p[0] + 6, tl[1] + 14, f"A: {f:.1f} from front", fontsize=11, color=CALLOUT, ha="center")
            ax.text(tl[0] - 6, p[1], f"A: {l:.1f}\nfrom left", fontsize=11, color=CALLOUT, ha="right", va="center")
    ax.text(o[0], o[1] + HALF + 70, "FRONT", ha="center", fontsize=16)
    ax.text(o[0], o[1] + 40, "16 holes, all the same:", ha="center", fontsize=14)
    ax.text(o[0], o[1] - 5, f"drill {P.M5:.1f} mm\n(or 7/32\" = 5.56 mm)", ha="center", va="center", fontsize=14,
            color=ACCENT)
    ax.text(o[0], o[1] - 60, "each corner is the same,\nmirrored", ha="center", va="center", fontsize=12,
            fontweight="normal")
    x0 = 800
    ax.text(x0, 760, "Drilling the deck", fontsize=20, va="top")
    ax.text(x0, 718, "Front-left corner, measured\nfrom the FRONT edge and\nthe LEFT edge:", fontsize=13, va="top",
            fontweight="normal")
    rows = ["hole  from front   from left"]
    for k, (f, l) in enumerate(corner_holes()):
        rows.append(f"{letters[k]}     {f:5.1f} mm     {l:5.1f} mm")
        rows.append(f"      {frac(f / IN):>8s}     {frac(l / IN):>8s}")
    ax.text(x0, 630, "\n".join(rows), fontsize=12, va="top", family="DejaVu Sans Mono", linespacing=1.4)
    ax.text(x0, 450, "Other corners: the same\nnumbers from that corner's\nend edge (front or rear)\n"
                     "and side edge (left or right).", fontsize=13, va="top", fontweight="normal")
    a = holes_from_cut()
    along = sorted({round(abs(u), 1) for u, v in a})
    inward = sorted({round(v, 1) for u, v in a})
    ax.text(x0, 330, "Check after cutting: each\ncorner's holes are\n"
                     f"{along[0]:.0f} mm either side of the\nmiddle of the cut edge, and\n"
                     f"{inward[0]:.0f} mm and {inward[1]:.0f} mm in from it.", fontsize=13, va="top",
            fontweight="normal", color=CALLOUT)
    ax.text(x0, 160, "Inch sizes are rounded to\n1/16 in; the mm sizes are\nthe real ones.", fontsize=12, va="top",
            fontweight="normal", color="#555555")
    save(fig, "stage-04-deck-and-first-drive/img/deck-drill.png")


@diagram
def corner_template():
    """A 1:1 template of one deck corner on US Letter (PDF to print, PNG to preview)."""
    page_w, page_h = 11 * IN, 8.5 * IN          # landscape Letter, mm
    margin = 10.0
    region = 196.0                              # mm of the corner shown, from each edge
    fig = plt.figure(figsize=(11, 8.5))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, page_w)
    ax.set_ylim(0, page_h)
    ax.axis("off")
    # corner of the deck at the top left of the page; front edge along the top, left edge down the left side
    cx, cy = margin, page_h - margin
    ax.plot([cx, cx + region], [cy, cy], color=INK, lw=2.5)
    ax.plot([cx, cx], [cy, cy - region], color=INK, lw=2.5)
    ax.text(cx + 100, cy - 6, "line up with the end edge (front or rear)", ha="center", va="top", fontsize=9)
    ax.text(cx + 5, cy - 120, "line up with the side edge (left or right)", rotation=90, ha="left", va="center", fontsize=9)
    # corner cut
    a, b = (cx + CUT_BACK, cy), (cx, cy - CUT_BACK)
    ax.plot([a[0], b[0]], [a[1], b[1]], color=ACCENT, lw=1.5, ls=(0, (6, 3)))
    mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    ax.plot([mid[0] - 5, mid[0] + 5], [mid[1] + 5, mid[1] - 5], color=ACCENT, lw=1.5)   # middle of the cut
    ax.text(mid[0] + 7, mid[1] - 7, "middle\nof the cut", fontsize=8, color=ACCENT, va="top")
    ax.text(cx + 30, cy - 30, "cut away", ha="center", va="center", fontsize=9, color=ACCENT, rotation=45)
    ax.text(mid[0] - 30, mid[1] + 30, f"cut line ({CUT_BACK:.1f} mm from the corner on each edge)", rotation=45,
            ha="center", va="center", fontsize=8, color=ACCENT)
    for f, l in corner_holes():
        p = (cx + l, cy - f)
        ax.add_patch(Circle(p, P.M5 / 2, fc="none", ec=INK, lw=0.8))
        ax.plot([p[0] - 6, p[0] + 6], [p[1], p[1]], color=INK, lw=0.5)
        ax.plot([p[0], p[0]], [p[1] - 6, p[1] + 6], color=INK, lw=0.5)
    # scale-check bars and instructions on the right
    x0 = cx + region + 12
    y = page_h - 22
    ax.text(x0, y, "Corner template, 1:1", fontsize=13, va="top")
    ax.text(x0, y - 9, "Print at 100 % ('actual size',\nnot 'fit to page'). Measure\nboth bars before use.",
            fontsize=8, va="top", fontweight="normal")
    for k, (length, label) in enumerate(((100.0, "100 mm"), (4 * IN, "4 in"))):
        bx = x0 + 6 + k * 24
        top = y - 38
        ax.plot([bx, bx], [top, top - length], color=INK, lw=2)
        for t in (top, top - length):
            ax.plot([bx - 4, bx + 4], [t, t], color=INK, lw=2)
        ax.text(bx, top + 3, label, fontsize=9, va="bottom", ha="center")
    ax.text(x0, 12, "Trim along the two thick\nlines. Tape it to the corner\nwith both edges flush. Punch\neach hole's centre. The\n"
                    f"holes are {P.M5:.1f} mm (7/32\").\nThe pattern is the same\nboth ways round, so it\n"
                    "fits all four corners.", fontsize=8, va="bottom", fontweight="normal")
    path = os.path.join(OUT, "stage-04-deck-and-first-drive", "corner-template.pdf")
    fig.savefig(path, format="pdf")
    print(f"wrote {os.path.relpath(path, ROOT)}", file=sys.stderr)
    save(fig, "stage-04-deck-and-first-drive/img/corner-template.png", width_px=1100)


@diagram
def wheel_directions():
    """Which way each wheel turns, seen from outside that wheel, for forward, left and turn-left."""
    from importlib import import_module
    sys.path.insert(0, os.path.join(OUT, "scripts"))
    kin = import_module("kinematics")
    fig, ax = canvas(150, 62)
    cases = [("forward  (w)", (0.1, 0, 0)), ("sideways left  (a)", (0, 0.1, 0)), ("turn left  (q)", (0, 0, 0.3))]
    s = 0.055
    for k, (title, cmd) in enumerate(cases):
        cx, cy = 25 + k * 50, 28
        c = P.CORNER_CUT
        pts = [(HALF, c - HALF), (HALF, HALF - c), (c - HALF, -HALF), (HALF - c, -HALF),
               (-HALF, HALF - c), (-HALF, c - HALF), (HALF - c, HALF), (c - HALF, HALF)]
        ax.add_patch(Polygon([(cx - y * s, cy + x * s) for x, y in pts], closed=True, fc=COLORS["wood"], ec=INK, lw=1.5))
        spins = kin.wheel_spins(*cmd)
        for i in range(4):
            th = math.radians(M.WHEEL_ANGLES[i])
            wx, wy = P.WHEEL_X * math.copysign(1, math.cos(th)), P.WHEEL_Y * math.copysign(1, math.sin(th))
            p = (cx - wy * s, cy + wx * s)
            ang = math.degrees(math.atan2(math.cos(th), -math.sin(th)))   # wheel plane direction in the drawing
            ax.add_patch(Rectangle((p[0] - 4.2, p[1] - 1.1), 8.4, 2.2, angle=ang + 90, rotation_point="center",
                                   fc=COLORS["wheel_rim"], ec=INK, lw=1))
            word = "CCW" if spins[i] > 0 else "CW"
            out = (p[0] - math.sin(th) * 0 + (-math.sin(th)) * 0, p[1])
            lx = p[0] + (-math.sin(th) * 0) + 7.5 * (-math.copysign(1, math.sin(th)))
            ly = p[1] + 5.0 * math.copysign(1, math.cos(th))
            ax.text(lx, ly, f"{i + 1}: {word}", ha="center", va="center", fontsize=12,
                    color=WIRE["can"] if word == "CCW" else ACCENT)
        # motion arrow
        if cmd[2]:
            ax.add_patch(FancyArrowPatch((cx + 6, cy - 3), (cx - 6, cy - 3), connectionstyle="arc3,rad=0.9",
                                         arrowstyle="-|>", mutation_scale=22, color=INK, lw=2.5))
        else:
            d = (-cmd[1], cmd[0])
            n = math.hypot(*d)
            ax.add_patch(FancyArrowPatch((cx - 7 * d[0] / n, cy - 7 * d[1] / n), (cx + 7 * d[0] / n, cy + 7 * d[1] / n),
                                         arrowstyle="-|>", mutation_scale=22, color=INK, lw=2.5))
        ax.text(cx, cy + 22, title, ha="center", fontsize=15)
        ax.text(cx, cy + 18.5, "front", ha="center", fontsize=10, fontweight="normal")
    ax.text(75, 6, "Base seen from above, front up. CW / CCW: clockwise / counter-clockwise, looking at that wheel "
                   "from OUTSIDE the robot.", ha="center", fontsize=11, fontweight="normal")
    ax.text(75, 2.5, "Turning the base upside down does not change CW / CCW seen from outside the wheel.",
            ha="center", fontsize=11)
    save(fig, "stage-04-deck-and-first-drive/img/wheel-directions.png")


# --- index ----------------------------------------------------------------------------------

STAGES = [
    ("01", "One motor", "a motor turns both ways and stops"),
    ("02", "One wheel", "printed parts fit; a wheel spins"),
    ("03", "Four wheels", "four IDs on one chain"),
    ("04", "Deck and first drive", "the base drives on a tether"),
    ("05", "Battery power", ""), ("06", "On-board Pi", ""), ("07", "Lidar", ""), ("08", "Charging dock", ""),
    ("09", "Lift", ""), ("10", "Arm and cameras", ""), ("11", "Whole-robot checks", ""),
]


@diagram
def stage_map():
    fig, ax = canvas(160, 44)
    for k, (num, title, proves) in enumerate(STAGES):
        row, col = divmod(k, 6)
        x, y = 2 + col * 26.3, 24 - row * 21
        ready = bool(proves)
        ax.add_patch(FancyBboxPatch((x, y), 23.5, 16, boxstyle="round,pad=0,rounding_size=1.5",
                                    fc="#fff3e0" if ready else "#f1f3f5", ec=COLORS["printed"] if ready else "#adb5bd",
                                    lw=3, ls="-" if ready else "--"))
        ax.text(x + 11.75, y + 12.3, num, ha="center", va="center", fontsize=20,
                color=INK if ready else "#868e96")
        ax.text(x + 11.75, y + 7.4, title, ha="center", va="center", fontsize=12.5,
                color=INK if ready else "#868e96")
        ax.text(x + 11.75, y + 3.2, proves or "coming", ha="center", va="center", fontsize=9.5,
                fontweight="normal", color="#333333" if ready else "#868e96")
        if k < len(STAGES) - 1 and col < 5:
            ax.add_patch(FancyArrowPatch((x + 23.7, y + 8), (x + 26.1, y + 8), arrowstyle="-|>", mutation_scale=14,
                                         color="#868e96", lw=1.5))
    save(fig, "img/stage-map.png")


def main(argv):
    if "--list" in argv:
        print("\n".join(DIAGRAMS))
        return
    for name in argv or DIAGRAMS:
        DIAGRAMS[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
