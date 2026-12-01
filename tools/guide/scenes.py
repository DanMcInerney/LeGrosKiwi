"""3D pictures for the build manual, one function per picture.

Run from the repository root:
    uv run python tools/guide/scenes.py                 # all
    uv run python tools/guide/scenes.py s2_hub s2_wheel
    uv run python tools/guide/scenes.py --list

Convention, as in a brick-building manual: parts added in the step are in
full colour, everything built in earlier steps is pale grey, red arrows show
the movement. Pictures of the wheel module are drawn the way it lies on the
bench while you build it: upside down, resting on its flat top face.
"""
from __future__ import annotations

import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from build123d import Box, Pos, Rot  # noqa: E402

import models as M  # noqa: E402
from manual_render import Arc, Arrow, Callout, Item, Label, View, render, view_dir  # noqa: E402
from models import C, P, K  # noqa: E402

OUT = os.path.join(M.ROOT, "instructions")
TABLE = "#e9e4d8"
SCENES = {}


def scene(path, size=(1500, 1000)):
    def wrap(fn):
        SCENES[fn.__name__] = (path, size, fn)
        return fn
    return wrap


def items(*groups):
    out = []
    for g in groups:
        for i, (shape, colour) in enumerate(g):
            out.append(Item(f"p{len(out)}", shape, colour))
    return out


def flip(parts):
    """Bench position of the wheel module: upside down on its flat top face."""
    return [(Rot(180, 0, 0) * s, c) for s, c in parts]


def fpt(x, y, z):
    """A point given in the mount's frame, in the flipped bench position."""
    return (x, -y, -z)


def screws_at(ring, shape, x, colour=C["steel"], dx=0.0):
    return [(Pos(x + dx, y, z) * shape, colour) for y, z in ring]


BENCH_TOP = P.DECK_BOTTOM - P.AXLE_Z       # the mount's top face is this far from the axle


def bench(parts, sx=190, sy=170, edge=None):
    """A pale table top under a flipped module. With `edge`, the table stops
    at that x, so a fitted wheel hangs over the table's edge."""
    if edge is None:
        top = Pos(-25, 0, -BENCH_TOP - 4) * Box(sx, sy, 8)
    else:
        top = Pos(edge - sx / 2, 0, -BENCH_TOP - 15) * Box(sx, sy, 30)
    return parts + [(top, TABLE)]


EDGE = 14.0      # table edge for a module with its wheel on: just outboard of the bearing boss


# Looking at the wheel side (outboard), from a little above.
OUTSIDE = view_dir(38, 24)
# Looking at the motor side (inboard).
INSIDE = view_dir(142, 22)


# --- thumbnails for the parts trays ------------------------------------------------------------

def _thumb(parts, direction=OUTSIDE, size=(360, 300), margin=0.12):
    return View(items(parts), direction, size=size, margin=(margin, margin))


@scene("img/parts/pod.png", (360, 300))
def t_pod():
    return _thumb(flip(M.pod()))


@scene("img/parts/hub.png", (360, 300))
def t_hub():
    return _thumb(M.hub(), view_dir(40, 30))


@scene("img/parts/motor.png", (360, 300))
def t_motor():
    return _thumb(M.motor(), view_dir(50, 28))


@scene("img/parts/bearing.png", (360, 300))
def t_bearing():
    return _thumb(M.bearing(), view_dir(40, 28), margin=0.2)


@scene("img/parts/wheel.png", (360, 300))
def t_wheel():
    return _thumb(M.wheel(), view_dir(40, 22))


@scene("img/parts/csk.png", (360, 300))
def t_csk():
    return _thumb([(M.csk_m3(), C["steel"])], view_dir(60, 25), margin=0.9)


@scene("img/parts/m3x25.png", (360, 300))
def t_m3x25():
    return _thumb([(M.m3x25(), C["steel"])], view_dir(60, 25), margin=0.35)


@scene("img/parts/m5x35.png", (360, 300))
def t_m5x35():
    return _thumb([(M.m5x35(), C["steel"])], view_dir(60, 25), margin=0.2)


@scene("img/parts/insert.png", (360, 300))
def t_insert():
    return _thumb([(M.insert_m5(), C["insert"])], view_dir(50, 30), margin=1.2)


@scene("img/parts/washer.png", (360, 300))
def t_washer():
    return _thumb([(M.washer_m5(), C["steel"])], view_dir(50, 35), margin=1.0)


@scene("img/parts/nut.png", (360, 300))
def t_nut():
    return _thumb([(M.nut_m5(), C["steel"])], view_dir(50, 35), margin=1.2)


# --- stage 2: one wheel module -------------------------------------------------------------------

def module(upto, new=(), explode=None):
    """The module in the mount's frame. `upto` and `new` are sets of part
    names: pod, motor, csk, bearing, hub, inserts, m3, wheel, m5. Parts in
    `upto` are pale (already built), parts in `new` are in colour. `explode`
    maps a name to an offset along the axle."""
    explode = explode or {}
    table = {
        "pod": M.pod(),
        "motor": M.motor(),
        "csk": screws_at(M.MOUNT_RING, M.csk_m3(), -(K.CSK_POCKET[1] - 0.6)),
        "bearing": M.bearing(),
        "hub": M.hub(),
        "inserts": screws_at(M.WHEEL_RING, M.insert_m5(), M.HUB_FACE, C["insert"]),
        "m3": screws_at(M.OUT_RING, M.m3x25(), M.M3_SEAT),
        "wheel": M.wheel(),
        "m5": screws_at(M.WHEEL_RING, M.m5x35(), M.WHEEL_IN + M.HUB_LEN),
    }
    out = []
    for name, parts in table.items():
        if name in new:
            out += M.moved(parts, dx=explode.get(name, 0.0))
        elif name in upto:
            out += M.ghost(parts)
    return out


@scene("stage-02-one-wheel/img/done.png", (1500, 1000))
def s2_done():
    parts = flip(module((), new=("pod", "motor", "csk", "bearing", "hub", "inserts", "m3", "wheel", "m5")))
    return View(items(bench(parts, 150, 200, edge=EDGE)), view_dir(52, 22), size=(1500, 1000), margin=(0.06, 0.06))


@scene("stage-02-one-wheel/img/exploded.png", (1600, 760))
def s2_exploded():
    ex = dict(motor=-70, pod=0, csk=42, bearing=70, hub=120, inserts=185, m3=205, wheel=235, m5=330)
    parts = flip(module((), new=tuple(ex), explode=ex))
    v = View(items(parts), view_dir(62, 20), size=(1600, 760), margin=(0.04, 0.12))
    return v


@scene("stage-02-one-wheel/img/measure.png", (1500, 900))
def s2_measure():
    w = M.wheel()
    v = View(items(w), view_dir(28, 20), size=(1500, 900), margin=(0.42, 0.14), shift=(-0.02, 0))
    x = M.WHEEL_IN + M.HUB_LEN
    v.labels = [
        Label("bore 25 mm", (x, 0, 0), (360, -250), leader=True),
        Label("6 holes of 5.2 mm,\non a 47.5 mm circle", (x, M.WHEEL_RING[0][0], M.WHEEL_RING[0][1]), (400, 20), leader=True),
        Label("hub 28 mm thick,\nface to face", (M.WHEEL_MID, 35 * 0.7, -35 * 0.7), (-560, 240), leader=True),
    ]
    return v


@scene("stage-02-one-wheel/img/print.png", (1500, 900))
def s2_print():
    plate = [(Pos(0, 0, -1) * Box(256, 256, 2), "#3b4048")]
    pod_p = [(Pos(-60, 20, BENCH_TOP) * Rot(0, 0, -90) * Rot(180, 0, 0) * s, c) for s, c in M.pod()]
    lowest = K.HUB_DISC_X
    hub_p = [(Pos(70, -20, -lowest) * Rot(0, -90, 0) * s, c) for s, c in M.hub()]
    v = View(items(plate, pod_p, hub_p), view_dir(-55, 32), size=(1500, 900), margin=(0.05, 0.08))
    v.labels = [Label("wheel mount:\nflat top face DOWN", (-60, 20, 75), (-380, -230), leader=True),
                Label("hub adapter:\nnarrow end DOWN", (70, -20, 30), (330, -250), leader=True)]
    return v


@scene("stage-02-one-wheel/img/fit1.png")
def s2_fit1():
    parts = flip(module((), new=("pod", "bearing"), explode=dict(bearing=55)))
    v = View(items(bench(parts)), OUTSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(62, 0, 46), fpt(22, 0, 46))]
    return v


@scene("stage-02-one-wheel/img/fit2.png")
def s2_fit2():
    parts = M.moved(M.bearing(), dx=0) + M.moved(M.hub(), dx=45)
    v = View(items(parts), view_dir(118, 24), margin=(0.35, 0.3))
    v.arrows = [Arrow((52, 0, 40), (18, 0, 40))]
    return v


@scene("stage-02-one-wheel/img/fit3.png")
def s2_fit3():
    parts = M.hub() + M.moved(M.wheel(), dx=50)
    v = View(items(parts), view_dir(128, 20), margin=(0.12, 0.12))
    v.arrows = [Arrow((M.WHEEL_IN + 60, 0, 92), (M.WHEEL_IN + 12, 0, 92))]
    return v


def upright(parts, drop=0.0):
    """Hub adapter standing on its narrow end: the axle points up."""
    return [(Pos(0, 0, drop) * Rot(0, -90, 0) * s, c) for s, c in parts]


@scene("stage-02-one-wheel/img/inserts.png")
def s2_inserts():
    hub = upright(M.hub())
    ins = []
    for i, (y, z) in enumerate(M.WHEEL_RING):
        lift = 0.0 if i < 4 else (2.5 if i == 4 else 30.0)
        ins += upright([(Pos(M.HUB_FACE + lift, y, z) * M.insert_m5(), C["insert"])])
    y, z = M.WHEEL_RING[4]
    iron = upright(M.moved(M.soldering_iron(110), dx=M.HUB_FACE + 2.5, dy=y, dz=z))
    table = [(Pos(0, 0, K.HUB_DISC_X - 4) * Box(110, 110, 8), TABLE)]
    v = View(items(table, hub, ins, iron), view_dir(-60, 28), margin=(0.25, 0.04))
    y5, z5 = M.WHEEL_RING[5]
    v.labels = [Label("flush with this face", (z5 * 0, 22, M.HUB_FACE), (330, 60), leader=True)]
    v.arrows = [Arrow((-z + 26, y, M.HUB_FACE + 95), (-z + 26, y, M.HUB_FACE + 55))]
    return v


@scene("stage-02-one-wheel/img/motor-in.png")
def s2_motor_in():
    parts = flip(module((), new=("pod", "motor"), explode=dict(motor=-75)))
    v = View(items(bench(parts, 260, 170)), INSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(-150, 0, 44), fpt(-95, 0, 44))]
    return v


@scene("stage-02-one-wheel/img/motor-plugs.png")
def s2_motor_plugs():
    parts = flip(module(("pod",), new=("motor",)) + M.plug_22(1) + M.plug_22(-1))
    v = View(items(bench(parts, 200, 230)), view_dir(168, 38), margin=(0.02, 0.04))
    return v


@scene("stage-02-one-wheel/img/csk.png")
def s2_csk():
    parts = flip(module(("pod", "motor"), new=("csk",), explode=dict(csk=38)))
    v = View(items(bench(parts)), OUTSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(58, 0, 40), fpt(20, 0, 40))]
    return v


@scene("stage-02-one-wheel/img/bearing.png")
def s2_bearing():
    parts = flip(module(("pod", "motor", "csk"), new=("bearing",), explode=dict(bearing=50)))
    v = View(items(bench(parts)), OUTSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(66, 0, 46), fpt(24, 0, 46))]
    return v


@scene("stage-02-one-wheel/img/hub.png")
def s2_hub():
    parts = flip(module(("pod", "motor", "csk", "bearing"), new=("hub", "inserts"), explode=dict(hub=60, inserts=60)))
    v = View(items(bench(parts)), OUTSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(98, 0, 48), fpt(50, 0, 48))]
    return v


@scene("stage-02-one-wheel/img/m3.png")
def s2_m3():
    parts = flip(module(("pod", "motor", "csk", "bearing", "hub", "inserts"), new=("m3",), explode=dict(m3=45)))
    v = View(items(bench(parts)), OUTSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(92, 0, 30), fpt(48, 0, 30))]
    return v


@scene("stage-02-one-wheel/img/wheel.png")
def s2_wheel():
    parts = flip(module(("pod", "motor", "csk", "bearing", "hub", "inserts", "m3"), new=("wheel",), explode=dict(wheel=70)))
    v = View(items(bench(parts, 150, 200, edge=EDGE)), OUTSIDE, margin=(0.03, 0.05))
    v.arrows = [Arrow(fpt(M.WHEEL_IN + 78, 0, 92), fpt(M.WHEEL_IN + 22, 0, 92))]
    return v


@scene("stage-02-one-wheel/img/m5.png")
def s2_m5():
    parts = flip(module(("pod", "motor", "csk", "bearing", "hub", "inserts", "m3", "wheel"), new=("m5",), explode=dict(m5=55)))
    v = View(items(bench(parts, 150, 200, edge=EDGE)), OUTSIDE, margin=(0.03, 0.05))
    x = M.WHEEL_IN + M.HUB_LEN
    v.arrows = [Arrow(fpt(x + 100, 0, 34), fpt(x + 52, 0, 34))]
    return v


@scene("stage-02-one-wheel/img/spin.png")
def s2_spin():
    parts = flip(module((), new=("pod", "motor", "csk", "bearing", "hub", "inserts", "m3", "wheel", "m5")))
    v = View(items(bench(parts, 150, 200, edge=EDGE)), OUTSIDE, margin=(0.03, 0.05))
    v.arcs = [Arc((M.WHEEL_MID + 30, 0, 0), (1, 0, 0), 92, 200, 330)]
    return v



# --- more thumbnails ----------------------------------------------------------------------------

def lock_washer():
    ring = M.cyl_x(9.0, 1.4, 0) - M.cyl_x(5.3, 4, -1)
    return ring - Pos(0, 3.6, 0) * Box(4, 3, 1.0)


def tube(p0, p1, r=3.2):
    """A straight cable segment between two points."""
    from build123d import Cylinder, Location, Plane
    d = [b - a for a, b in zip(p0, p1)]
    length = math.sqrt(sum(v * v for v in d))
    return Location(Plane(origin=p0, z_dir=tuple(v / length for v in d))) * Cylinder(r, length, align=None)


def rope(points, r=3.2, colour=None):
    out = []
    for a, b in zip(points, points[1:]):
        out.append((tube(a, b, r), colour or C["cable"]))
    for p in points[1:-1]:
        from build123d import Sphere
        out.append((Pos(*p) * Sphere(r), colour or C["cable"]))
    return out


def plug_block(at, towards, colour=None):
    """A plug body at `at`, lying along the direction to `towards`."""
    from build123d import Location, Plane
    d = [b - a for a, b in zip(at, towards)]
    n = math.sqrt(sum(v * v for v in d))
    return (Location(Plane(origin=at, z_dir=tuple(v / n for v in d))) * Pos(0, 0, 7) * Box(15, 9, 14), colour or C["plug"])


@scene("img/parts/lockwasher.png", (360, 300))
def t_lockwasher():
    return _thumb([(lock_washer(), C["steel"])], view_dir(50, 35), margin=1.0)


@scene("img/parts/cable22.png", (360, 300))
def t_cable22():
    pts = [(-80, 0, 0), (-50, 0, 25), (0, 0, 32), (50, 0, 25), (80, 0, 0)]
    parts = rope(pts, 4) + [plug_block(pts[0], (-110, 0, -30)), plug_block(pts[-1], (110, 0, -30))]
    return _thumb(parts, view_dir(-80, 20), margin=0.1)


@scene("img/parts/module.png", (360, 300))
def t_module():
    return _thumb(module((), new=("pod", "motor", "csk", "bearing", "hub", "inserts", "m3", "wheel", "m5")), view_dir(50, 22), margin=0.05)


@scene("img/parts/deck.png", (360, 300))
def t_deck():
    return _thumb([(Box(P.LENGTH, P.WIDTH, P.DECK_T), C["wood"])], view_dir(-60, 35), margin=0.08)


@scene("img/parts/block.png", (360, 300))
def t_block():
    return _thumb([(Box(800, 89, 38), C["wood2"])], view_dir(-60, 30), margin=0.08)


# --- stage 1: one motor ---------------------------------------------------------------------------

def motor_on_back(extra=()):
    """The motor lying on its back cover, silver disc up, with a tape flag."""
    parts = upright(M.motor() + list(extra), drop=-M.MOTOR_BACK)
    top = M.DISC_FACE - M.MOTOR_BACK
    flag = [(Pos(0, 20, top + 0.6) * Box(9, 46, 1.2), C["tape"])]
    table = [(Pos(0, 10, -4) * Box(120, 140, 8), TABLE)]
    return table + parts + flag, top


@scene("stage-01-one-motor/img/motor-flag.png")
def s1_motor_flag():
    parts, top = motor_on_back()
    v = View(items(parts), view_dir(-35, 30), margin=(0.42, 0.08))
    v.labels = [Label("silver disc: this turns", (0, -8, top), (-420, -150), leader=True),
                Label("tape flag", (0, 40, top), (330, -120), leader=True),
                Label("side socket\n(one each side)", (-(M.MOTOR_BACK + 13 - M.MOTOR_BACK) * 0, -P.MOTOR_D / 2, 13), (-430, 120), leader=True)]
    return v


@scene("stage-01-one-motor/img/motor-spin.png")
def s1_motor_spin():
    parts, top = motor_on_back()
    v = View(items(parts), view_dir(-35, 30), margin=(0.42, 0.08))
    v.arcs = [Arc((0, 0, top + 2), (0, 0, 1), 38, 110, 400)]
    return v


@scene("stage-01-one-motor/img/plug-in.png")
def s1_plug_in():
    parts, top = motor_on_back(extra=M.plug_22(-1, out=26, cable_len=60))
    v = View(items(parts), view_dir(-62, 22), margin=(0.2, 0.2))
    v.arrows = [Arrow((-13 * 0, -P.MOTOR_D / 2 - 70, 30), (0, -P.MOTOR_D / 2 - 30, 30))]
    v.labels = [Label("the plug only fits\none way round", (0, -P.MOTOR_D / 2 - 34, 13), (-330, -240), leader=True)]
    return v


# --- stage 3 and 4: four modules and the deck ---------------------------------------------------

FULL = ("pod", "motor", "csk", "bearing", "hub", "inserts", "m3", "wheel", "m5")
DECK_Z = P.DECK_BOTTOM - P.AXLE_Z          # deck underside, above the axle (robot frame, z = 0 at the axle)
NUMBER = {0: "1", 1: "2", 2: "3", 3: "4"}  # mount index -> motor number: front-left, rear-left, rear-right, front-right


def placed(parts, i):
    loc = M.pod_location(i)
    return [(loc * s, c) for s, c in parts]


def pod_holes():
    """The 16 deck holes, robot frame (x forward, y left)."""
    out = []
    for i in range(4):
        loc = M.pod_location(i)
        for x, y in K.POD_BOLTS:
            p = (loc * Pos(x, y, 0)).position
            out.append((p.X, p.Y))
    return out


def deck_part():
    d = K.deck([(x, y, P.M5) for x, y in pod_holes()])
    return [(Pos(0, 0, DECK_Z + P.DECK_T) * d, C["wood"])]


def bolts(up=True, washers=True):
    """16 deck bolts. Heads on the deck's top face."""
    out = []
    top = DECK_Z + P.DECK_T
    for x, y in pod_holes():
        b = Pos(x, y, top + (1.0 if washers else 0)) * Rot(0, -90, 0) * M.m5x35()
        out.append((b, C["steel"]))
        if washers:
            out.append((Pos(x, y, top) * Rot(0, -90, 0) * M.washer_m5(), C["steel"]))
    return out


def tapes():
    out = []
    top = DECK_Z + P.DECK_T + 6.2
    for i in range(4):
        loc = M.pod_location(i)
        for x in (-18, -46):
            out.append((loc * Pos(x, 0, top) * Box(22, 110, 0.8), "#6fa8dc"))
    return out


def over(parts):
    """Turn the whole base upside down (about the front-to-back axis) and
    stand it so the deck's top face is at z = 0."""
    top = DECK_Z + P.DECK_T
    return [(Pos(0, 0, top) * Rot(180, 0, 0) * s, c) for s, c in parts]


def opt(x, y, z):
    """A robot-frame point after over()."""
    return (x, -y, DECK_Z + P.DECK_T - z)


def blocks():
    return [(Pos(0, sy * 80, -19) * Box(800, 89, 38), C["wood2"]) for sy in (1, -1)]


def nut_stack(i, lift=0.0):
    """Washer, lock washer and nut on each of mount i's four bolts (robot frame, under the mount's flange)."""
    out = []
    loc = M.pod_location(i)
    z0 = DECK_Z - 6
    for x, y in K.POD_BOLTS:
        base = loc * Pos(x, y, 0)
        out.append((base * Pos(0, 0, z0 - 1 - lift) * Rot(0, -90, 0) * M.washer_m5(), C["steel"]))
        out.append((base * Pos(0, 0, z0 - 2.6 - lift * 1.6) * Rot(0, -90, 0) * lock_washer(), C["steel"]))
        out.append((base * Pos(0, 0, z0 - 6.8 - lift * 2.2) * Rot(0, -90, 0) * M.nut_m5(), C["steel"]))
    return out


def socket_xyz(i, side):
    loc = M.pod_location(i)
    x, y, z = M.socket_points()[0 if side > 0 else 1]
    p = (loc * Pos(x, y + side * 2, z)).position
    q = (loc * Pos(x, y + side * 24, z)).position
    return (p.X, p.Y, p.Z), (q.X, q.Y, q.Z)


def chain_cables():
    """Cables 1->2, 2->3, 3->4 lying on the deck's underside, plus the lead off motor 1."""
    out = []
    zc = DECK_Z - 6
    for i in range(3):
        a0, a1 = socket_xyz(i, 1)
        b0, b1 = socket_xyz(i + 1, -1)
        mid_a = (a1[0], a1[1], zc)
        mid_b = (b1[0], b1[1], zc)
        out += rope([a1, mid_a, mid_b, b1], 3.4)
        out += [plug_block(a0, a1), plug_block(b0, b1)]
    a0, a1 = socket_xyz(0, -1)
    out += rope([a1, (a1[0], a1[1], zc), (P.LENGTH / 2 + 10, a1[1] - 30, zc), (P.LENGTH / 2 + 90, a1[1] - 60, zc + 30)], 3.4)
    out += [plug_block(a0, a1)]
    return out


def all_modules(which=range(4), ghost=False):
    out = []
    for i in which:
        parts = module((), new=FULL)
        if ghost:
            parts = M.ghost(parts)
        out += placed(parts, i)
    return out


def number_labels(points_fn):
    labels = []
    for i in range(4):
        loc = M.pod_location(i)
        p = (loc * Pos(M.MOTOR_BACK - 6, 0, 0)).position
        labels.append(Callout(NUMBER[i], points_fn(p.X, p.Y, p.Z), (0, -150)))
    return labels


@scene("stage-03-four-wheels/img/four.png", (1600, 760))
def s3_four():
    parts = []
    for n in range(4):
        parts += [(Pos(0, (1.5 - n) * 190, 0) * s, c) for s, c in flip(module((), new=FULL))]
    parts.append((Pos(EDGE - 75, 0, -BENCH_TOP - 15) * Box(150, 800, 30), TABLE))
    v = View(items(parts), view_dir(38, 26), size=(1600, 760), margin=(0.04, 0.16))
    v.callouts = [Callout(str(n + 1), (M.MOTOR_BACK + 10, (1.5 - n) * 190, 34), (0, -150)) for n in range(4)]
    return v


def bolts_for(i, lift=0.0):
    out = []
    top = DECK_Z + P.DECK_T
    loc = M.pod_location(i)
    for x, y in K.POD_BOLTS:
        base = loc * Pos(x, y, 0)
        out.append((base * Pos(0, 0, top + 1.0 + lift * 1.5) * Rot(0, -90, 0) * M.m5x35(), C["steel"]))
        out.append((base * Pos(0, 0, top + lift) * Rot(0, -90, 0) * M.washer_m5(), C["steel"]))
    return out


def blocks_under():
    """The two 2 x 4s under a deck that is the right way up."""
    return [(Pos(0, sy * 80, DECK_Z - 19) * Box(800, 89, 38), C["wood2"]) for sy in (1, -1)]


@scene("stage-04-deck-and-first-drive/img/bolts-in.png")
def s4_bolts_in():
    parts = deck_part() + blocks_under() + bolts_for(0, lift=34)
    for i in (1, 2, 3):
        parts += bolts_for(i)
    tape = [t for k, t in enumerate(tapes()) if k >= 2]
    v = View(items(parts, tape), view_dir(150, 40), margin=(0.03, 0.06))
    loc = M.pod_location(0)
    q = (loc * Pos(-32, 0, 0)).position
    v.arrows = [Arrow((q.X, q.Y, DECK_Z + P.DECK_T + 150), (q.X, q.Y, DECK_Z + P.DECK_T + 95))]
    v.labels = [Label("FRONT", (P.LENGTH / 2, 0, DECK_Z + P.DECK_T), (0, -60)),
                Label("tape over the heads", (-P.LENGTH / 2 + 110, 190, DECK_Z + P.DECK_T + 8), (-10, -170), leader=True)]
    return v


@scene("stage-04-deck-and-first-drive/img/flipped.png")
def s4_flipped():
    parts = over(deck_part() + bolts()) + blocks()
    v = View(items(parts), view_dir(180 + 35, 38), margin=(0.04, 0.06))
    v.labels = [Label("FRONT", opt(P.LENGTH / 2, 0, DECK_Z), (0, -70))]
    return v


def corner_only(parts, i, size=360):
    """Cut parts down to the region round mount i (robot frame), to make a close-up."""
    loc = M.pod_location(i)
    c = (loc * Pos(-60, 0, 0)).position
    cut = Pos(c.X, c.Y, 0) * Box(size, size, 400)
    return [(s & cut, col) for s, col in parts]


@scene("stage-04-deck-and-first-drive/img/module-on.png")
def s4_module_on():
    lift = 75
    lifted = [(Pos(0, 0, -lift) * s, c) for s, c in placed(module((), new=FULL), 0)]
    stack = [(Pos(0, 0, -lift - 40) * s, c) for s, c in nut_stack(0, lift=14)]
    parts = over(corner_only(M.ghost(deck_part()), 0) + bolts_for(0) + lifted + stack)
    v = View(items(parts), view_dir(180 - 20, 26), margin=(0.04, 0.05))
    loc = M.pod_location(0)
    p = (loc * Pos(-75, 0, 0)).position
    v.arrows = [Arrow(opt(p.X, p.Y, DECK_Z - 200), opt(p.X, p.Y, DECK_Z - 140))]
    v.labels = [Label("washer, lock washer, nut\non each bolt", opt(p.X + 20, p.Y + 40, DECK_Z - 170), (-430, -40), leader=False),
                Label("cut edge", opt(*(lambda q: (q.X, q.Y))((loc * Pos(0, -120, 0)).position), DECK_Z), (120, 110), leader=True)]
    return v


@scene("stage-04-deck-and-first-drive/img/all-on.png")
def s4_all_on():
    parts = over(deck_part() + bolts() + all_modules() + sum((nut_stack(i) for i in range(4)), []))
    v = View(items(parts + blocks()), view_dir(180, 46), margin=(0.04, 0.12))
    v.callouts = number_labels(opt)
    v.labels = [Label("FRONT edge, away from you", opt(P.LENGTH / 2, 0, DECK_Z), (0, -90))]
    return v


@scene("stage-04-deck-and-first-drive/img/cables.png")
def s4_cables():
    base = M.ghost(deck_part()) + all_modules(ghost=True)
    parts = over(base + chain_cables())
    v = View(items(parts + blocks()), view_dir(180, 52), margin=(0.04, 0.12))
    v.callouts = number_labels(opt)
    v.labels = [Label("short cable: to the lever\nconnectors and USB-CAN board", opt(P.LENGTH / 2 + 90, -90, DECK_Z), (-170, -90))]
    return v


@scene("stage-04-deck-and-first-drive/img/base-done.png")
def s4_base_done():
    parts = deck_part() + bolts() + all_modules()
    floor = [(Pos(0, 0, -P.AXLE_Z - 3) * Box(820, 820, 6), "#eef0f2")]
    v = View(items(parts + floor), view_dir(-128, 30), margin=(0.02, 0.05))
    v.labels = [Label("FRONT", (P.LENGTH / 2, 0, DECK_Z + P.DECK_T), (0, 80))]
    return v


# --- stage 5: battery on the deck ----------------------------------------------------------------

DECK_TOP_Z = DECK_Z + P.DECK_T


def battery_box():
    b = Pos(P.BATT_CX, 0, DECK_TOP_Z + P.BATT_Z / 2) * Box(P.BATT_X, P.BATT_Y, P.BATT_Z)
    caps = [(Pos(P.BATT_CX, sy * 95, DECK_TOP_Z + P.BATT_Z + 4) * Box(26, 26, 8), col) for sy, col in ((1, "#c62828"), (-1, "#1c1c1c"))]
    return [(b, "#2f5fa8")] + caps


def batt_blocks(rear=True):
    out = []
    front = P.BATT_CX + P.BATT_X / 2
    rearx = P.BATT_CX - P.BATT_X / 2
    places = [(front + 15, 0, 90), (P.BATT_SIDE_STOP_X, P.BATT_Y / 2 + 15, 0), (P.BATT_SIDE_STOP_X, -P.BATT_Y / 2 - 15, 0)]
    if rear:
        places.append((rearx - 15, 0, 90))
    for x, y, turn in places:
        out.append((Pos(x, y, DECK_TOP_Z + 19) * Rot(0, 0, turn) * Box(89, 30, 38), C["wood2"]))
    return out


def strap():
    w = 25
    x = P.BATT_CX
    top = DECK_TOP_Z + P.BATT_Z + 2
    band = Pos(x, 0, top) * Box(w, P.BATT_Y + 8, 3)
    sides = [Pos(x, sy * (P.BATT_Y / 2 + 3), DECK_TOP_Z + P.BATT_Z / 2) * Box(w, 3, P.BATT_Z) for sy in (1, -1)]
    return [(band, "#222222"), (sides[0], "#222222"), (sides[1], "#222222")]


def power_parts():
    """Switch, fuse block and shunt on the deck, in front of the battery on the right."""
    z = DECK_TOP_Z
    return [(Pos(40, -110, z + 30) * Box(72, 72, 60), "#d7302a"),
            (Pos(40, -110, z + 66) * Box(20, 52, 12), "#f4f1e6"),
            (Pos(20, -225, z + 20) * Box(84, 125, 40), "#20242a"),
            (Pos(-35, -150, z + 18) * Box(46, 120, 36), "#1f4e9c")]


@scene("stage-05-battery-power/img/battery.png")
def s5_battery():
    base = M.ghost(deck_part()) + all_modules(ghost=True)
    v = View(items(base, batt_blocks(), battery_box(), strap()), view_dir(-150, 32), margin=(0.03, 0.05))
    top = DECK_TOP_Z
    v.labels = [Label("FRONT", (P.LENGTH / 2, 0, top), (0, 70)),
                Label("4 wood blocks", (P.BATT_CX + P.BATT_X / 2 + 15, 0, top + 38), (260, 150), leader=True),
                Label("strap", (P.BATT_CX, 0, top + P.BATT_Z), (-60, -110), leader=True),
                Label("65 mm from\nthe rear edge", (-P.LENGTH / 2 + 30, 60, top), (-330, 60), leader=True)]
    return v


@scene("stage-05-battery-power/img/layout.png")
def s5_layout():
    base = M.ghost(deck_part()) + all_modules(ghost=True)
    v = View(items(base, M.ghost(batt_blocks()), M.ghost(battery_box()), power_parts()), view_dir(-60, 50), margin=(0.03, 0.05))
    z = DECK_TOP_Z
    v.labels = [Label("FRONT", (P.LENGTH / 2, 0, z), (60, 60)),
                Label("main switch", (40, -110, z + 70), (300, -200), leader=True),
                Label("fuse block", (20, -225, z + 40), (330, -40), leader=True),
                Label("battery monitor\n(shunt)", (-35, -150, z + 36), (120, 250), leader=True)]
    return v


@scene("stage-05-battery-power/img/on-stands.png")
def s5_stands():
    base = deck_part() + all_modules()
    stands = [(Pos(0, sy * 60, -P.AXLE_Z + 63.5) * Box(500, 89, 127), C["wood2"]) for sy in (1, -1)]
    floor = [(Pos(0, 0, -P.AXLE_Z - 3) * Box(820, 820, 6), "#eef0f2")]
    v = View(items(base, batt_blocks(), battery_box(), strap(), power_parts(), stands, floor), view_dir(-122, 14), margin=(0.03, 0.06))
    v.labels = [Label("wheels just clear of the floor", (P.WHEEL_X, -P.WHEEL_Y, -P.AXLE_Z), (-120, 110), leader=True)]
    return v

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--list" in sys.argv:
        print("\n".join(SCENES))
        sys.exit(0)
    for name in args or list(SCENES):
        path, size, fn = SCENES[name]
        view = fn()
        view.size = size
        out = os.path.join(OUT, path)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        render(view, out)
        print(out)
