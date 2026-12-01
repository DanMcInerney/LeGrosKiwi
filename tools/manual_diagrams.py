"""Flat drawings for the build manuals: wiring diagrams, the deck's cutting and
drilling drawings, a 1:1 corner template, the wheel-direction chart and the
stage map. Deck drawings use the selected outline and drilled CAD schedule.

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
from guide import layout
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

HX, HY = layout.LENGTH / 2, layout.WIDTH / 2
CUT_BACK = layout.CHAMFER
CUT_LEN = CUT_BACK * math.sqrt(2)


def corner_holes():
    """Distances from front and left stock edges to bore centres, front-left corner."""
    return sorted((HX-x, HY-y) for x, y, _ in layout.wheel_bores() if x > 0 and y > 0)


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

    ax.add_patch(Polygon([at(x, y) for x,y in layout.outline()], closed=True, fc=COLORS["wood"], ec=INK, lw=2))
    ax.text(*at(HX + 25, 0), "FRONT", ha="center", va="bottom", fontsize=15)
    from guide.scenes import socket_xyz
    for i in range(4):
        loc = M.pod_location(i)
        back = (loc * M.Pos(M.MOTOR_BACK, 0, 0)).position
        face = (loc * M.Pos(0, 0, 0)).position
        p0, p1 = at(back.X, back.Y), at(face.X, face.Y)
        ax.plot([p0[0], p1[0]], [p0[1], p1[1]], color=COLORS["motor"], lw=26, solid_capstyle="butt")
        tx, ty = at(120 * math.copysign(1, back.X), 115 * math.copysign(1, back.Y))
        ax.text(tx, ty, f"ID {i + 1}\n{M.WHEEL_NAMES[i]}", ha="center", va="center", fontsize=13)
    for i in range(3):
        a, _ = socket_xyz(i, 1)
        b, _ = socket_xyz(i+1, -1)
        wire(ax, [at(*a[:2]), at(*b[:2])], "combo", f"{math.dist(a,b):.0f} mm", label_side=(0,1))
    tether, _ = socket_xyz(0, -1)
    lead = at(*tether[:2])
    box(ax, 88, 64, 28, 10, "Bench connections", "supply and USB-CAN")
    wire(ax, [lead, (lead[0], 69), (88, 69)], "combo", "factory motor lead", label_side=(0, .8), label_at=.6)
    ax.text(88, 56, "Use the three 500 mm leads.\nMeasure each routed path with\nthe connectors and bends fitted.",
            fontsize=11, color=CHECK, va="top")
    ax.text(2, 88, "Stage 4: the chain on the deck (seen from above, front up)", fontsize=17, va="top")
    legend(ax, 88, 30, ["combo"])
    ax.text(88, 24, "Motors are under the deck;\nthe chain runs under it too.", fontsize=11, fontweight="normal",
            va="top")
    save(fig, "stage-04-deck-and-first-drive/img/wiring.png")


# --- deck drawings ----------------------------------------------------------------------------

def deck_sheet(title, subtitle):
    fig, ax = plt.subplots(figsize=(12, 7.1))
    fig.subplots_adjust(left=.055, right=.60, bottom=.08, top=.82)
    fig.text(.055, .935, title, fontsize=23, color=INK)
    fig.text(.055, .885, subtitle, fontsize=12, weight="normal")
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-HY-49, HY+49)
    ax.set_ylim(-HX-35, HX+45)
    ax.add_patch(Rectangle((-HY, -HX), 2*HY, 2*HX, fc="#f8edeb", ec="#a5665c", ls="--", lw=1.2))
    ax.add_patch(Polygon([(-y,x) for x,y in layout.outline()], closed=True,
                         fc="#ecd4a8", ec="#584735", lw=1.8))
    ax.text(0,HX+12,"FRONT",ha="center",color="#365666",fontsize=13)
    ax.text(0,-HX-25,"REAR",ha="center",color="#365666",fontsize=12)
    return fig, ax


@diagram
def deck_cut():
    fig, ax = deck_sheet("Cut the 24 × 22 in deck", "Top face up   /   dimensions in millimetres   /   drawing reduced to fit")
    tl = (-HY, HX)
    for x, y in ((tl[0]+CUT_BACK,tl[1]), (tl[0],tl[1]-CUT_BACK)):
        ax.plot(x,y,"o", color="#b14029", markersize=5)
    ax.text(0,25,"609.6 × 558.8",ha="center",color="#493725",fontsize=17)
    ax.text(0,-9,"18 mm plywood",ha="center",color="#493725",fontsize=12,weight="normal")
    fig.text(.615,.74,"Fresh rectangular blank",fontsize=17)
    fig.text(.615,.56,"24 in  /  609.6 mm front to rear\n22 in  /  558.8 mm left to right\nMark FRONT on a 22 in edge.",fontsize=12,weight="normal",linespacing=1.65)
    fig.text(.615,.45,"Four equal cuts",fontsize=17)
    fig.text(.615,.235,"Measure 188.66 mm along both edges\nfrom each original corner. Join the marks.\nEach diagonal measures 266.80 mm.\nThe pale triangles are waste.",fontsize=12,weight="normal",linespacing=1.6)
    fig.text(.615,.105,"Mark the wheel bores before cutting.",fontsize=11,color="#305967")
    save(fig, "stage-04-deck-and-first-drive/img/deck-cut.png")


@diagram
def deck_drill():
    fig, ax = deck_sheet("Drill the 16 wheel-pod holes", "Top view   /   +x forward, +y left   /   measure table offsets from the two original blank edges")
    for x,y,d in layout.wheel_bores():
        ax.add_patch(Circle((-y,x),d/2,fc="white",ec=INK,lw=1))
        ax.plot([-y-8,-y+8],[x,x],color="#3d6375",lw=.8)
        ax.plot([-y,-y],[x-8,x+8],color="#3d6375",lw=.8)
    for i,(f,l) in enumerate(corner_holes()):
        ax.text(-HY+l-8,HX-f+9,"ABCD"[i],color="#24526a",fontsize=10,ha="right")
    ax.annotate("", xy=(0,95),xytext=(0,0),arrowprops=dict(arrowstyle="->",lw=1.3))
    ax.text(8,80,"+x",fontsize=11)
    ax.annotate("", xy=(-95,0),xytext=(0,0),arrowprops=dict(arrowstyle="->",lw=1.3))
    ax.text(-95,10,"+y",fontsize=11)
    ax.plot(0,0,"+",color=INK,markersize=11)
    fig.text(.615,.75,"Front-left wheel pod",fontsize=17)
    fig.text(.615,.69,"Hole     From FRONT      From LEFT",fontsize=11,color="#315a6b")
    for i,(f,l) in enumerate(corner_holes()):
        fig.text(.615,.632-i*.054,f"{'ABCD'[i]}       {f:5.1f} mm       {l:5.1f} mm",family="DejaVu Sans Mono",fontsize=11)
    fig.text(.615,.385,"Mirror at every corner",fontsize=17)
    fig.text(.615,.163,"Measure from the nearest original end\nand side edges. Bore Ø5.5 mm through.\nThe two rows sit 18 and 46 mm inboard\nof the cut, with 64 mm between holes.",fontsize=12,weight="normal",linespacing=1.65)
    fig.text(.615,.088,"Only wheel-pod holes are shown.",fontsize=11,color="#305967")
    save(fig, "stage-04-deck-and-first-drive/img/deck-drill.png")


@diagram
def power_layout():
    """Compact tier reservation, pack restraints and adjacent hardware at Stage 5."""
    import csv
    fig, ax = deck_sheet("Place the battery and reserve the electronics bay",
                         "24 × 22 in deck   /   top face up   /   x forward, y left   /   z heights above floor")
    def plan_box(cx, cy, dx, dy, fill, edge):
        ax.add_patch(Rectangle((-cy-dy/2,cx-dx/2),dy,dx,fc=fill,ec=edge,lw=1.4))
    plan_box(-130,60,168,260,"#c2dce7","#315d73")
    for x,y,dx,dy in ((-31,0,30,89),(-119,-85,89,30),(-119,205,89,30),(-229,60,30,89)):
        plan_box(x,y,dx,dy,"#c19154","#855f3a")
    for r in layout.SELECTED["pack_supports"]:
        x,y=r["center_xy_mm"]
        ax.add_patch(Rectangle((-y-10,x-65),20,130,fc="none",ec="#316981",lw=1.2,ls="--"))
    shift=layout.SHIFTS["electronics_zone_left"]
    ex,ey=5+shift["dx"],181+shift["dy"]
    plan_box(ex,ey,120,230,"#bee1d3","#2e7364")
    ax.text(-ey,ex,"Tray stack",ha="center",va="center",fontsize=11,color="#205e50")
    ax.text(-60,-130,"Case",ha="center",va="center",fontsize=11,color="#244e61")
    lx,ly=180,44
    ax.add_patch(Circle((-ly,lx),27.8,fc="#cfcbe6",ec="#675e91",lw=1.4))
    ax.text(-ly+33,lx,"Lidar",va="center",fontsize=10,color="#524770")
    with (layout.ROOT / "cad/out/24x22/deck_holes.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            x,y=float(r["x_mm_from_centre_forward"]),float(r["y_mm_from_centre_left"])
            if r["for"] == "lift anchor":
                ax.plot(-y,x,"o",ms=4,mfc="white",mec="#765080")
            elif r["for"] in ("connector stand","dock keel"):
                ax.plot(-y,x,"s",ms=3,mfc="white",mec="#94613c")
    ax.text(162,37,"Lift anchors",fontsize=9,ha="center",color="#633d6e")
    ax.text(70,-272,"Dock",fontsize=9,ha="center",color="#7b4a2a")
    fig.text(.615,.775,"Battery and restraint",fontsize=16)
    fig.text(.615,.617,"Case centre (−130, +60)\nRunner top z140 · case top z351\nDashed strips sit beneath the case.",fontsize=11,weight="normal",linespacing=1.6)
    fig.text(.615,.520,"Removable tray stack",fontsize=16)
    fig.text(.615,.301,"Centre (+69, +109) · 120 × 230 mm\nLower equipment z140–200\nFeet + 6 mm tray z200–215\nUpper equipment z215–275",fontsize=11,weight="normal",linespacing=1.6)
    fig.text(.615,.207,"Mock up the delivered devices",fontsize=14)
    fig.text(.615,.078,"Check terminal access, cooling and cable bends.\nLocate equipment fixings after this check.",fontsize=11,weight="normal",linespacing=1.6)
    save(fig,"stage-05-battery-power/img/layout.png")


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
    ax.text(x0, y, "24 × 22 in deck\nCorner template, 1:1", fontsize=13, va="top")
    ax.text(x0, y - 13, "Print at 100 % ('actual size',\nnot 'fit to page'). Measure\nboth bars before use.",
            fontsize=8, va="top", fontweight="normal")
    # Check both print axes. The horizontal bar lies inside the waste triangle.
    bx, by = cx+18, cy-20
    ax.plot([bx,bx+100], [by,by], color=INK, lw=1.5)
    for x in (bx,bx+100):
        ax.plot([x,x],[by-2,by+2],color=INK,lw=1.4)
    ax.text(bx+50,by+2,"100 mm",ha="center",va="bottom",fontsize=9)
    bx, by = x0+15, y-35
    ax.plot([bx,bx], [by,by-4*IN], color=INK, lw=1.5)
    for h in (by,by-4*IN):
        ax.plot([bx-3,bx+3],[h,h],color=INK,lw=1.4)
    ax.text(bx+4,by-2*IN,"4 in",va="center",fontsize=9)
    ax.text(x0, 12, "Trim along the two thick\nlines. Tape it to the corner\nwith both edges flush. Punch\neach hole's centre. The\n"
                    f"holes are {P.M5:.1f} mm (7/32\").\nThe pattern is the same\nboth ways round, so it\n"
                    "fits all four corners.", fontsize=8, va="bottom", fontweight="normal")
    path = os.path.join(OUT, "stage-04-deck-and-first-drive", "corner-template.pdf")
    fig.savefig(path, format="pdf")
    from shutil import copyfile
    copyfile(path, os.path.join(OUT, "pdf", "04-corner-template-print-at-100-percent.pdf"))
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
        ax.add_patch(Polygon([(cx-y*s,cy+x*s) for x,y in layout.outline()], closed=True,
                             fc=COLORS["wood"],ec=INK,lw=1.5))
        spins = kin.wheel_spins(*cmd)
        for i in range(4):
            th = math.radians(M.WHEEL_ANGLES[i])
            wx, wy = kin.HALF_LENGTH_M*1000*math.copysign(1, math.cos(th)), kin.HALF_WIDTH_M*1000*math.copysign(1, math.sin(th))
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
