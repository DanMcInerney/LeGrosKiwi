"""Every rendered picture in the build manuals, defined from the CAD.

Run:  uv run python tools/manual_scenes.py              # all pictures
      uv run python tools/manual_scenes.py s2_exploded  # one or more by name
      uv run python tools/manual_scenes.py --list

Each scene is a function that returns (View, output path under instructions/).
Register it with @scene. Numbers in callouts follow the parts list of the
stage the picture is in; keep them the same in every picture of a stage.
How to add a scene: see instructions/MAKING.md.
"""
from __future__ import annotations

import csv
import math
import os
import sys

from build123d import Pos, Rot

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import manual_parts as M  # noqa: E402
from manual_parts import K, P  # noqa: E402
from manual_render import COLORS, Arc, Arrow, Callout, Item, Label, View, render, view_dir  # noqa: E402

ROOT = M.ROOT
OUT = os.path.join(ROOT, "instructions")
SCENES = {}


def scene(fn):
    SCENES[fn.__name__] = fn
    return fn


# --- helpers ------------------------------------------------------------------------
def module_items(explode=None, groups=None, loc=None, prefix=""):
    """The wheel module's parts as Items. explode: {group: x offset in mm}.
    groups: only these groups (see manual_parts.group). loc: placement (pod frame -> world)."""
    explode = explode or {}
    out = []
    for key, shape, colour in M.module_parts():
        g = M.group(key)
        if groups is not None and g not in groups:
            continue
        s = Pos(explode.get(g, 0), 0, 0) * shape
        if loc is not None:
            s = loc * s
        out.append(Item(prefix + key, s, COLORS[colour]))
    return out


def ax(x, y=0.0, z=0.0, dx=0.0):
    """A point on or near the axle in the pod frame, shifted by dx along it."""
    return (x + dx, y, z)


def table(x0, x1, y0, y1, z=0.0, t=4.0, colour="table"):
    return Item("table", K.box(x0, x1, y0, y1, z - t, z), COLORS[colour])


def base_items(prefix=""):
    items = [Item("deck", M.deck_with_wheel_holes(), COLORS["wood"])]
    for i in range(4):
        items += module_items(loc=M.pod_location(i), prefix=f"{prefix}w{i}_")
        for x, y in K.POD_BOLTS:
            for part, colour in zip(M.deck_bolt_stack(x, y), ("screw", "nut", "nut")):
                items.append(Item(f"{prefix}w{i}_bolt", M.pod_location(i) * part, COLORS[colour]))
    return items


def world(i, xyz):
    """A pod-frame point of wheel i in robot coordinates."""
    p = (M.pod_location(i) * Pos(*xyz)).position
    return (p.X, p.Y, p.Z)


EXPLODE = dict(motor=-80, pod=0, csk=50, bearing=95, hub=140, m3=200, wheel=255, m5=360)
RING_TOP = (0, 0, P.MOTOR_MOUNT_BC / 2)     # top screw of the motor ring, pod frame (y, z) -> (0, 25)


# --- stage 1 ------------------------------------------------------------------------
@scene
def s1_motor_bench():
    up = Pos(0, 0, -M.MOTOR_BACK) * Rot(0, -90, 0)          # output disc facing up, back of the motor on the table
    top = -M.MOTOR_BACK + M.DISC_FACE
    flag = K.box(6, 34, -4, 4, top, top + 0.8)
    items = [table(-90, 90, -90, 90), Item("motor", up * M.motor_body(), COLORS["motor"]),
             Item("disc", up * M.motor_disc(), COLORS["motor_face"]), Item("flag", flag, COLORS["tape"])]
    v = View(items, view_dir(-70, 38), size=(1200, 900), margin=(0.32, 0.18),
             callouts=[Callout("1", (0, -10, top), (-260, -150)), Callout("2", (28, 0, top + 0.8), (200, -150))],
             arcs=[Arc((0, 0, top + 6), (0, 0, 1), 40, -150, 60)],
             labels=[Label("watch which way\nthe flag turns", (40, 0, top + 6), (280, 150), True)])
    return v, "stage-01-one-motor/img/motor-on-bench.png"


# --- stage 2 ------------------------------------------------------------------------
@scene
def s2_module_done():
    v = View(module_items(), view_dir(-55, 22), size=(1200, 900), margin=(0.08, 0.08))
    return v, "stage-02-one-wheel/img/module-done.png"


@scene
def s2_parts():
    up = Rot(0, -90, 0)                                     # pod-frame x (axle) -> up
    items = [
        Item("pod", Pos(-20, 70, 60) * up * K.wheel_pod(), COLORS["printed"]),
        Item("hub", Pos(120, 75, 5) * up * K.hub_adapter(), COLORS["printed_alt"]),
        Item("motor", Pos(240, 80, 51) * up * M.motor_body(), COLORS["motor"]),
        Item("disc", Pos(240, 80, 51) * up * M.motor_disc(), COLORS["motor_face"]),
        Item("bearing", Pos(120, -40, 0) * up * M.bearing(), COLORS["bearing"]),
        Item("wheel_hub", Pos(-210, 0, -M.WHEEL_IN) * up * M.wheel_hub(), COLORS["wheel_hub"]),
        Item("wheel_rim", Pos(-210, 0, -M.WHEEL_IN) * up * M.wheel_rim(), COLORS["wheel_rim"]),
    ]
    lying = Rot(0, 0, 90)                                   # screws lie flat, pointing to -y
    for k in range(6):
        items.append(Item("csk", Pos(-40 + 12 * k, -60, 1.5) * lying * Pos(10.4, 0, 0) * M.csk_m3(), COLORS["screw"]))
        items.append(Item("m3", Pos(-40 + 12 * k, -100, 2.75) * lying * Pos(3, 0, 0) * M.m3x25(), COLORS["screw"]))
        items.append(Item("m5", Pos(200 + 16 * k, -50, 4.25) * lying * Pos(5, 0, 0) * M.m5x35(), COLORS["screw"]))
        items.append(Item("ins", Pos(200 + 16 * k, -110, 0) * Rot(0, -90, 0) * Pos(M.INSERT_L, 0, 0) * M.insert_m5(),
                          COLORS["insert"]))
    v = View(items, view_dir(-90, 52), size=(1600, 1000), margin=(0.05, 0.10),
             callouts=[Callout("1", (-20, 70, 36), (-90, -120)), Callout("5", (120, 75, 30), (-40, -150)),
                       Callout("3", (240, 80, 52), (60, -130)), Callout("4", (120, -40 - 27, 10), (-90, 90)),
                       Callout("7", (-210, -76, 38), (-60, 120)),
                       Callout("2", (-40, -70, 3), (-150, 30), "x6"), Callout("6", (-40, -128, 3), (-150, 30), "x6"),
                       Callout("8", (280, -40, 5), (30, -150), "x6"), Callout("9", (280, -110, 6), (30, 110), "x6")])
    return v, "stage-02-one-wheel/img/parts.png"


@scene
def s2_print_plate():
    flange_down = Pos(-70, 0, P.DECK_BOTTOM - P.AXLE_Z) * Rot(180, 0, 0)   # deck face of the pod on the plate
    journal_down = Pos(75, 0, -M.DISC_FACE) * Rot(0, -90, 0)               # journal end of the hub on the plate
    items = [Item("plate", K.box(-128, 128, -128, 128, -2, 0), COLORS["plate"]),
             Item("pod", flange_down * K.wheel_pod(), COLORS["printed"]),
             Item("hub", journal_down * K.hub_adapter(), COLORS["printed_alt"])]
    v = View(items, view_dir(-60, 32), size=(1400, 1000), margin=(0.06, 0.08),
             labels=[Label("wheel_pod:\nflat top face down", (-70, -50, 40), (-120, 250), True),
                     Label("hub_adapter:\nnarrow end down", (75, -31, 20), (170, 190), True),
                     Label("build plate, 256 mm square", (128, 128, 0), (-200, -80))])
    return v, "stage-02-one-wheel/img/print-plate.png"


@scene
def s2_fit_bearing():
    items = module_items(groups={"pod"}) + module_items({"bearing": 60}, groups={"bearing"})
    v = View(items, view_dir(-45, 20), size=(1000, 800), margin=(0.12, 0.12),
             arrows=[Arrow((95, 0, -45), (20, 0, -45))],
             callouts=[Callout("1", (0, -45, 20), (-120, 80)), Callout("4", (65, -20, 25), (130, -150))])
    return v, "stage-02-one-wheel/img/fit-bearing.png"


@scene
def s2_fit_journal():
    items = module_items(groups={"bearing"}) + module_items({"hub": 50}, groups={"hub"})
    items = [i for i in items if not i.name.startswith("insert")]
    v = View(items, view_dir(-55, 20), size=(1000, 800), margin=(0.15, 0.15),
             arrows=[Arrow((60, 0, -38), (15, 0, -38))],
             callouts=[Callout("4", (5, -20, -20), (-120, 100)), Callout("5", (60, -30, 0), (150, 110))])
    return v, "stage-02-one-wheel/img/fit-journal.png"


@scene
def s2_fit_spigot():
    items = [i for i in module_items(groups={"hub"}) if not i.name.startswith("insert")]
    items += module_items({"wheel": 70}, groups={"wheel"})
    v = View(items, view_dir(-62, 18), size=(1100, 800), margin=(0.10, 0.10),
             arrows=[Arrow((165, 0, -92), (95, 0, -92))],
             callouts=[Callout("5", (22, -12, -20), (-130, 110)), Callout("7", (110, -60, 40), (170, -160))])
    return v, "stage-02-one-wheel/img/fit-spigot.png"


@scene
def s2_inserts():
    up = Rot(0, -90, 0)
    hub = Item("hub", up * K.hub_adapter(), COLORS["printed_alt"])
    items = [hub]
    arrows = []
    for k, (y, z) in enumerate(M.WHEEL_RING):
        lift = 30 if k == 0 else 0
        items.append(Item(f"ins{k}", up * Pos(M.WHEEL_IN + lift, y, z) * M.insert_m5(), COLORS["insert"]))
    y0, z0 = M.WHEEL_RING[0]
    tip = (-z0, y0, M.WHEEL_IN + 30)                        # up * (x, y, z) = (-z, y, x)
    iron = Pos(tip[0], tip[1], tip[2]) * (K.cyl_z(2.5, 6, 0) + K.cyl_z(7, 45, 6))
    items.append(Item("iron", iron, COLORS["motor"]))
    arrows.append(Arrow((tip[0], tip[1] + 20, tip[2] + 4), (tip[0], tip[1] + 20, M.WHEEL_IN + 2)))
    v = View(items, view_dir(-70, 40), size=(1100, 900), margin=(0.12, 0.08), arrows=arrows,
             labels=[Label("soldering iron\nwith insert tip", (tip[0], tip[1], tip[2] + 40), (-200, 0), True),
                     Label("insert ends flush\nwith this face", (-z0 + 5, -y0, M.WHEEL_IN), (200, 120), True)],
             callouts=[Callout("9", (tip[0], tip[1] - 4, tip[2] - 3), (-170, 40), "x6")])
    return v, "stage-02-one-wheel/img/inserts.png"


@scene
def s2_motor_to_pod():
    ex = {"motor": -90, "csk": 45}
    items = module_items(ex, groups={"pod", "motor", "csk"})
    y, z = M.MOTOR_RING[1]
    v = View(items, view_dir(-62, 24), size=(1400, 900), margin=(0.08, 0.10),
             arrows=[Arrow((-120, 0, -48), (-30, 0, -48)), Arrow((70, 0, -48), (15, 0, -48))],
             callouts=[Callout("1", (-30, -50, 36), (-40, -120)), Callout("3", (-130, -28, 0), (-110, 120)),
                       Callout("2", (45, y, z), (90, -130), "x6")])
    return v, "stage-02-one-wheel/img/motor-to-pod.png"


@scene
def s2_bearing_press():
    items = module_items({"bearing": 55}, groups={"pod", "motor", "csk", "bearing"})
    v = View(items, view_dir(-45, 22), size=(1200, 900), margin=(0.10, 0.10),
             arrows=[Arrow((100, 0, -48), (20, 0, -48))],
             callouts=[Callout("4", (65, -20, 25), (130, -160)), Callout("2", (0, M.MOTOR_RING[4][0], M.MOTOR_RING[4][1]), (-150, 150), "under the bearing")])
    return v, "stage-02-one-wheel/img/bearing-press.png"


@scene
def s2_hub_screws():
    ex = {"hub": 60, "m3": 130}
    items = [i for i in module_items(ex, groups={"pod", "motor", "csk", "bearing", "hub", "m3"})]
    y, z = M.OUTPUT_RING[1]
    v = View(items, view_dir(-52, 22), size=(1400, 900), margin=(0.08, 0.10),
             arrows=[Arrow((95, 0, -48), (25, 0, -48)), Arrow((175, 0, -48), (105, 0, -48))],
             callouts=[Callout("5", (70, -30, -10), (-40, 150)), Callout("6", (150, y, z), (120, -110), "x6")])
    return v, "stage-02-one-wheel/img/hub-screws.png"


@scene
def s2_wheel_bolts():
    ex = {"wheel": 60, "m5": 140}
    items = module_items(ex)
    y, z = M.WHEEL_RING[1]
    v = View(items, view_dir(-55, 20), size=(1400, 900), margin=(0.08, 0.10),
             arrows=[Arrow((75, 0, -95), (25, 0, -95)), Arrow((225, 0, -95), (165, 0, -95))],
             callouts=[Callout("7", (100, -50, 60), (-40, -150)), Callout("8", (200, y, z), (110, -120), "x6"),
                       Callout("9", (19, M.WHEEL_RING[4][0], M.WHEEL_RING[4][1]), (-170, 120), "in the hub")])
    return v, "stage-02-one-wheel/img/wheel-bolts.png"


@scene
def s2_exploded():
    items = module_items(EXPLODE)
    e = EXPLODE
    cs = [Callout("1", (e["pod"], -50, 0), (-60, 170)),
          Callout("2", (e["csk"], M.MOTOR_RING[4][0], M.MOTOR_RING[4][1]), (-30, 150), "x6"),
          Callout("3", (e["motor"] - 25, 0, -28), (-60, 140)),
          Callout("4", (e["bearing"] + 5, 0, -27), (-20, 160)),
          Callout("5", (e["hub"] + 15, 0, -31), (10, 170)),
          Callout("6", (e["m3"] + 5, M.OUTPUT_RING[4][0], M.OUTPUT_RING[4][1]), (10, 200), "x6"),
          Callout("7", (e["wheel"] + 40, 0, -76), (60, 100)),
          Callout("8", (e["m5"] + 40, M.WHEEL_RING[0][0], M.WHEEL_RING[0][1]), (110, -90), "x6")]
    v = View(items, view_dir(-62, 22), size=(1600, 900), margin=(0.05, 0.14), callouts=cs)
    return v, "stage-02-one-wheel/img/exploded.png"


@scene
def s2_spin_hand():
    x = M.WHEEL_IN + P.WHEEL_W + 8
    v = View(module_items(), view_dir(-50, 18), size=(1100, 900), margin=(0.12, 0.10),
             arcs=[Arc((x, 0, 0), (1, 0, 0), 92, 200, 330)])
    return v, "stage-02-one-wheel/img/spin-by-hand.png"


# --- stage 3 ------------------------------------------------------------------------
@scene
def s3_four_modules():
    items, labels = [], []
    for i in range(4):
        y = -240 * i
        items += module_items(loc=Pos(0, y, 0), prefix=f"m{i}_")
        labels.append(Label(f"ID {i + 1}\n{M.WHEEL_NAMES[i]}", (30, y, 80), (0, -90)))
    v = View(items, view_dir(-20, 25), size=(1600, 800), margin=(0.05, 0.2), labels=labels)
    return v, "stage-03-four-wheels/img/four-modules.png"


# --- stage 4 ------------------------------------------------------------------------
@scene
def s4_base_done():
    labels = [Label("FRONT", (P.DECK_X / 2, 0, P.DECK_TOP), (0, 60))]
    v = View(base_items(), view_dir(-150, 30), size=(1400, 1000), margin=(0.06, 0.08), labels=labels)
    return v, "stage-04-deck-and-first-drive/img/base-done.png"


@scene
def s4_underside():
    labels = [Label(f"ID {i + 1}\n{M.WHEEL_NAMES[i]}", world(i, (-30, 0, -40)), (0, 0)) for i in range(4)]
    labels.append(Label("FRONT", (P.DECK_X / 2, 0, P.DECK_BOTTOM), (0, 0)))
    v = View(base_items(), view_dir(180, -60), size=(1150, 950), margin=(0.06, 0.06), labels=labels)
    return v, "stage-04-deck-and-first-drive/img/underside.png"


@scene
def s4_pod_bolts():
    """Front-left wheel mount, its four bolts pulled out of place. Wheel left off for clarity."""
    loc = M.pod_location(0)
    corner = K.box(110, 330, 110, 330, P.DECK_BOTTOM, P.DECK_TOP)
    items = [Item("deck", M.deck_with_wheel_holes() & corner, COLORS["wood"])]
    items += module_items(loc=loc, groups={"pod", "csk", "motor", "bearing", "hub", "m3"})
    for x, y in K.POD_BOLTS:
        bolt, washer, nut = M.deck_bolt_stack(x, y)
        items += [Item("bolt", loc * Pos(0, 0, 50) * bolt, COLORS["screw"]),
                  Item("washer", loc * Pos(0, 0, -28) * washer, COLORS["nut"]),
                  Item("nut", loc * Pos(0, 0, -42) * nut, COLORS["nut"])]
    x, y = K.POD_BOLTS[2]
    top = P.DECK_BOTTOM - P.AXLE_Z + P.DECK_T
    v = View(items, view_dir(-95, 14), size=(1300, 1000), margin=(0.22, 0.06),
             arrows=[Arrow(world(0, (x, y, top + 100)), world(0, (x, y, top + 60))),
                     Arrow(world(0, (x, y, top - 24 - 75)), world(0, (x, y, top - 24 - 52)))],
             labels=[Label("M5 x 35 bolt, from the top", world(0, (x, y, top + 75)), (-330, -40), True),
                     Label("washer, then nut,\nunder the mount", world(0, (x, y, top - 24 - 70)), (-330, 30), True),
                     Label("wheel mount", world(0, (-30, -50, -20)), (260, 120), True)])
    return v, "stage-04-deck-and-first-drive/img/pod-bolts.png"


@scene
def s4_upside_down():
    """Deck upside down on two 2x4 blocks: the wheels stand 22 mm proud of the deck's top face."""
    block = M.BLOCK_2X4[0]
    flip = Pos(0, 0, P.DECK_TOP + block) * Rot(180, 0, 0)  # deck top face down on the blocks, front still at +x
    items = [table(-420, 420, -420, 420, 0, 20)]
    items += [Item("block", K.box(-400, 400, y - M.BLOCK_2X4[1] / 2, y + M.BLOCK_2X4[1] / 2, 0, block), COLORS["wood"])
              for y in (-120, 120)]
    for it in base_items():
        items.append(Item(it.name, flip * it.shape, it.color))
    labels = []
    for i in range(4):
        p = world(i, (M.WHEEL_IN + P.WHEEL_W / 2, 0, 0))
        q = (flip * Pos(*p)).position
        labels.append(Label(f"{i + 1}  {M.WHEEL_NAMES[i]}", (q.X, q.Y, q.Z + 90), (0, -40)))
    labels.append(Label("FRONT edge", (P.DECK_X / 2, 0, block + P.DECK_T), (150, -150), True))
    labels.append(Label("2x4 blocks under the deck", (-380, 120 + M.BLOCK_2X4[1] / 2, block), (-60, 120), True))
    v = View(items, view_dir(-155, 35), size=(1400, 1000), margin=(0.04, 0.10), labels=labels)
    return v, "stage-04-deck-and-first-drive/img/upside-down.png"


# --- index ----------------------------------------------------------------------------
@scene
def index_robot():
    src = os.path.join(ROOT, "cad", "out", "assembly_stl")
    items = []
    with open(os.path.join(src, "colors.csv")) as f:
        for label, colour, grp in csv.reader(f):
            if grp != "robot" or label.endswith("_up"):
                continue
            items.append(Item(label, os.path.join(src, label + ".stl"), colour))
    v = View(items, view_dir(-35, 22), size=(1000, 1200), margin=(0.06, 0.05))
    return v, "img/robot.png"


def main(argv):
    if "--list" in argv:
        print("\n".join(SCENES))
        return
    names = argv or list(SCENES)
    unknown = [n for n in names if n not in SCENES]
    if unknown:
        raise SystemExit(f"unknown scene(s): {', '.join(unknown)}; try --list")
    for n in names:
        v, rel = SCENES[n]()
        render(v, os.path.join(OUT, rel))


if __name__ == "__main__":
    main(sys.argv[1:])
