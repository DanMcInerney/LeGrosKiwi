"""Historical square-deck, centre-mast reference illustrations: base, battery, lift, arm and every cable.

Run from the repository root:
    uv run python tools/guide/robot.py            # all four pictures
    uv run python tools/guide/robot.py front under

Writes the historical front, rear, wiring and underside views in
docs/img/reference-square/. For the selected side-lift robot, open
cad/out/24x22/robot-folded.FCStd. Its overview camera sits on the fixed
upper frame; the registered Gemini 305 wrist camera and its mount follow the arm.

What is exact and what is not:
  - The structure (deck, wheel modules, lift, shelf, struts, battery, dock
    connector, lidar, cameras) is placed by the same functions and numbers as
    cad/build.py.
  - The arm is Seeed's own mesh set for the B601-DM, posed with the joint
    layout in Seeed's URDF. It needs vendor/ (tools/fetch_vendor.sh).
  - The electronics are approximate boxes placed on the original single tier.
  - The cables show what connects to what. Their exact routes, and the cable
    hole through the deck, are not designed yet.
"""
from __future__ import annotations

import math
import os
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
from build123d import Box, Compound, Cylinder, Location, Plane, Pos, Rot, Sphere  # noqa: E402

import models as M  # noqa: E402
import scenes as S  # noqa: E402
from manual_render import Item, Label, View, render, view_dir  # noqa: E402
from models import C, K, P  # noqa: E402

OUT = os.path.join(M.ROOT, "docs", "img", "reference-square")
ARM_DIR = os.path.join(M.ROOT, "vendor", "reBotArm_control_py", "urdf", "DM")
ZT = P.DECK_TOP
LIFT = 240.0                                   # shelf height above its lowest position, mm
ARM_POSE = (0.0, -1.95, -1.75, 0.35, 0.0, 0.0)  # joints 1 to 6, radians: elbow up, gripper forward
TMP = tempfile.mkdtemp(prefix="legroskiwi_final_")

RED, BLACK = "#d62828", "#17191c"
USB, SIGNAL, MOTORCABLE, CHAINC = "#3b6fb6", "#8e44ad", "#30343a", "#22252a"
COL = dict(wood=C["wood"], wood2=C["wood2"], printed=C["printed"], bought="#9aa3ad", motor="#3f454d",
           alu="#c3c9d0", pcb="#1f7a3a", dark="#262a30", white="#f1efe6", yellow="#e6b422")


# --- the arm, from Seeed's meshes ----------------------------------------------------------------

def _rpy(r, p, y):
    cr, sr, cp, sp, cy, sy = math.cos(r), math.sin(r), math.cos(p), math.sin(p), math.cos(y), math.sin(y)
    return np.array([[cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
                     [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
                     [-sp, cp * sr, cp * cr]])


def _axis_rot(axis, q):
    a = np.array(axis, float)
    a /= np.linalg.norm(a)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(q) * k + (1 - math.cos(q)) * (k @ k)


def _tf(rot=None, xyz=(0, 0, 0)):
    t = np.eye(4)
    if rot is not None:
        t[:3, :3] = rot
    t[:3, 3] = xyz
    return t


def _nums(s, default):
    return [float(v) for v in s.split()] if s else list(default)


def arm_links(pose=ARM_POSE, grip=0.02):
    """Each link's 4x4 pose in the arm's base frame (metres), by name."""
    root = ET.parse(os.path.join(ARM_DIR, "urdf", "ReBot_Arm_DM.urdf")).getroot()
    q = {f"joint{i + 1}": v for i, v in enumerate(pose)}
    q.update(finger_left=grip, finger_right=-grip)
    links = {"base_link": np.eye(4)}
    todo = list(root.findall("joint"))
    while todo:
        j = todo.pop(0)
        parent, child = j.find("parent").get("link"), j.find("child").get("link")
        if parent not in links:
            todo.append(j)
            continue
        o = j.find("origin")
        t = _tf(_rpy(*_nums(o.get("rpy"), (0, 0, 0))), _nums(o.get("xyz"), (0, 0, 0)))
        axis = _nums(j.find("axis").get("xyz"), (0, 0, 1)) if j.find("axis") is not None else (0, 0, 1)
        if j.get("type") == "revolute":
            t = t @ _tf(_axis_rot(axis, q.get(j.get("name"), 0.0)))
        elif j.get("type") == "prismatic":
            t = t @ _tf(None, np.array(axis) * q.get(j.get("name"), 0.0))
        links[child] = links[parent] @ t
    return root, links


ARM_COLOURS = dict(matte_black="#31363b", hardware_black="#1d2023", silver_trim="#b9c0c4", anodized_grey="#8f979c",
                   seeed_yellow="#b9d51e", gripper_seeed_yellow="#b9d51e", gripper_hardware_black="#1d2023",
                   gripper_finger_black="#24272b", gripper_carriage_grey="#59636a", gripper_rack_metal="#aeb5b1",
                   gripper_base_metal="#b8c2ba")
_STL = np.dtype([("n", "<f4", 3), ("v", "<f4", (3, 3)), ("a", "<u2")])


def _read_stl(path):
    data = open(path, "rb").read()
    n = struct.unpack("<I", data[80:84])[0]
    return np.frombuffer(data[84:84 + 50 * n], dtype=_STL)["v"].astype(float)


def _write_stl(path, tris):
    out = np.zeros(len(tris), dtype=_STL)
    out["v"] = tris
    with open(path, "wb") as f:
        f.write(b"\0" * 80 + struct.pack("<I", len(tris)) + out.tobytes())


def arm_items(base_xyz):
    """The arm as render items: one mesh per material, in robot coordinates, mm."""
    if not os.path.isdir(ARM_DIR):
        sys.exit("The arm's meshes are not here. Run tools/fetch_vendor.sh first.")
    root, links = arm_links()
    by_colour = {}
    for link in root.findall("link"):
        t_link = links[link.get("name")]
        for vis in link.findall("visual"):
            mesh = vis.find("geometry/mesh").get("filename").split("/")[-1]
            o = vis.find("origin")
            t = t_link
            if o is not None:
                t = t @ _tf(_rpy(*_nums(o.get("rpy"), (0, 0, 0))), _nums(o.get("xyz"), (0, 0, 0)))
            path = os.path.join(ARM_DIR, "meshes", "visual", mesh)
            if not os.path.exists(path):               # Seeed's URDF names a few small meshes its repository does not ship
                continue
            tris = _read_stl(path)
            world = (tris.reshape(-1, 3) @ t[:3, :3].T + t[:3, 3]) * 1000.0 + np.array(base_xyz)
            by_colour.setdefault(vis.find("material").get("name"), []).append(world.reshape(-1, 3, 3))
    items = []
    for name, groups in by_colour.items():
        path = os.path.join(TMP, f"arm_{name}.stl")
        _write_stl(path, np.concatenate(groups))
        items.append(Item(f"arm_{name}", path, ARM_COLOURS.get(name, "#31363b")))
    return items


def wrist_camera(at=(0.056, 0.0, 0.045)):
    """A camera box on the gripper's wrist, looking along the gripper (the historical stand-in for the wrist camera)."""
    _, links = arm_links()
    t = links["link6"]
    origin = arm_point("link6", at)
    frame = Plane(origin=origin, x_dir=tuple(t[:3, 0]), z_dir=tuple(t[:3, 2]))
    return (frame.location * Box(22, 34, 34), "#2b2f35")


def wrist_camera_point():
    return arm_point("link6", (0.056, 0.02, 0.026))


def arm_point(link, xyz=(0, 0, 0)):
    """A point fixed to one of the arm's links, in robot coordinates, mm."""
    _, links = arm_links()
    p = links[link] @ np.array([*xyz, 1.0])
    return (P.ARM_X + p[0] * 1000, p[1] * 1000, P.ARM_BASE_MIN + LIFT + p[2] * 1000)


# --- helpers -------------------------------------------------------------------------------------

def up(parts):
    """Parts from the manual's scenes (z = 0 at the axle) into floor coordinates."""
    return [(Pos(0, 0, P.AXLE_Z) * s, c) for s, c in parts]


def block(cx, cy, lx, ly, lz, colour, z0=ZT):
    return (Pos(cx, cy, z0 + lz / 2) * Box(lx, ly, lz), colour)


def cable(points, colour, r=3.0):
    """One cable through the given points, as a single shape."""
    shapes = []
    for a, b in zip(points, points[1:]):
        d = [q - p for p, q in zip(a, b)]
        n = math.sqrt(sum(v * v for v in d))
        if n < 0.5:
            continue
        shapes.append(Location(Plane(origin=a, z_dir=tuple(v / n for v in d))) * Cylinder(r, n, align=None))
    shapes += [Pos(*p) * Sphere(r) for p in points[1:-1]]
    return (Compound(children=shapes), colour)


def pair(points, r=2.6, gap=6.5):
    """A red and black power pair along the same route, side by side."""
    red, blk = [], []
    for i, p in enumerate(points):
        a, b = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dy)
        ox, oy = ((-dy / n, dx / n) if n > 1e-6 else (0.0, 1.0))
        red.append((p[0] + ox * gap / 2, p[1] + oy * gap / 2, p[2]))
        blk.append((p[0] - ox * gap / 2, p[1] - oy * gap / 2, p[2]))
    return [cable(red, RED, r), cable(blk, BLACK, r)]


def on_deck(*xy, z=ZT + 5):
    return [(x, y, z) for x, y in xy]


# --- structure, placed as in cad/build.py --------------------------------------------------------

def structure(deck_holes=(), shelf=True):
    zt = ZT
    rear = -P.DECK_X / 2
    out = []
    xr, w = P.MAST_REAR_X, P.MAST_W / 2
    zc = zt + P.MAST_BODY
    xm, m = xr + P.MAST_PROFILE / 2, P.LIFT_MOTOR / 2
    out += [(K.box(xr, xr + P.MAST_PROFILE, -w, w, zt, zc), COL["alu"]),
            (K.box(xm - 30, xm + 30, -30, 30, zc, zc + P.MAST_COUPLER), COL["bought"]),
            (K.box(xm - m, xm + m, -m, m, zc + P.MAST_COUPLER, zc + P.MAST_COUPLER + P.LIFT_MOTOR_L), COL["motor"]),
            (Pos(xr, 0, zt) * K.mast_foot(), COL["printed"])]
    estop_at = Pos(xr, 0, P.ESTOP_Z)
    out += [(estop_at * K.estop_bracket(), COL["printed"]), (estop_at * K.estop_button(), "#d62828")]
    out.append((Pos(xr, 0, zt + P.STRUT_TOP) * K.strut_crown(), COL["printed"]))
    for side in (1, -1):
        top, foot = K.strut_points(side)
        d, u, n = K.strut_frame(side)
        mid = [(a + b) / 2 for a, b in zip(top, foot)]
        out.append((Plane(origin=tuple(mid), x_dir=u, z_dir=d).location * Box(P.EXTRUSION, P.EXTRUSION, n - 4), COL["alu"]))
        out.append((Pos(foot[0], foot[1], zt) * K.strut_foot(side), COL["printed"]))
    kinds = dict(wood=COL["wood2"], printed=COL["printed"], bought=COL["bought"], arm=None)
    here = Pos(P.ARM_X, 0, P.ARM_BASE_MIN + LIFT)
    for label, kind, part, loc in K.shelf_layout() if shelf else ():
        if kind == "arm":
            continue                                   # the real arm's meshes replace the stand-in
        colour = "#2b2f35" if label == "head_camera" else COL["alu"] if "2020" in label else kinds[kind]
        out.append(((here * loc if loc is not None else here) * part, colour))
    out.append((K.drag_chain(LIFT), CHAINC))
    for x, y, rot in K.battery_block_places():
        out.append((Pos(x, y, zt) * Rot(0, 0, rot) * K.battery_block(), COL["wood2"]))
    for x, y in K.strap_loop_places():
        out.append((Pos(x, y, zt) * K.strap_loop(), COL["bought"]))
    batt_rear = P.BATT_CX - P.BATT_X / 2
    out.append((Pos(rear, 0, zt) * K.connector_stand(batt_rear - rear), COL["printed"]))
    cw, ch = P.RCPT_CUT
    fw, fh = P.RCPT_FLANGE
    out.append((K.box(rear + K.STAND_PANEL_X + 6, rear + K.STAND_PANEL_X + 6 + P.RCPT_DEPTH, -cw / 2 + 1, cw / 2 - 1,
                      P.CONN_Z - ch / 2 + 1, P.CONN_Z + ch / 2 - 1), "#3a3f47"))
    out.append((K.box(rear, rear + K.STAND_PANEL_X, -fw / 2, fw / 2, P.CONN_Z - fh / 2, P.CONN_Z + fh / 2), "#6b7480"))
    out.append((Pos(rear, 0, P.DECK_BOTTOM) * K.dock_keel(), COL["printed"]))
    lxy = P.LIDAR_XY
    lx, ly, lz = P.LIDAR_BODY
    base = zt + P.LIDAR_RISER
    out += [(Pos(lxy[0], lxy[1], zt) * K.lidar_riser(), COL["printed"]),
            (K.box(lxy[0] - lx / 2, lxy[0] + lx / 2, lxy[1] - ly / 2, lxy[1] + ly / 2, base, base + lz * 0.55), "#23262b"),
            (Pos(lxy[0], lxy[1], base + lz * 0.55) * Cylinder(lx / 2 - 3, lz * 0.45, align=None), "#15171a")]
    out.append((Pos(rear + K.REAR_CAM[0], 0, zt + K.REAR_CAM[1]) * K.rear_cam_turn(K.camera_body()), "#2b2f35"))
    holes = [(x, y, P.M5) for x, y in S.pod_holes(M.square_pod_location)] + [(x, y, d) for x, y, d in deck_holes]
    out.append((Pos(0, 0, zt) * K.deck(holes), COL["wood"]))
    return out


def battery():
    b = up(S.battery_box())
    x, top = P.BATT_CX, ZT + P.BATT_Z + 2
    band = [(Pos(x, 0, top) * Box(25, P.BATT_Y + 8, 3), "#222222")]
    band += [(Pos(x, sy * (P.BATT_Y / 2 + 3), ZT + P.BATT_Z / 2) * Box(25, 3, P.BATT_Z), "#222222") for sy in (1, -1)]
    return b + band


# --- electronics: plain boxes, about the right size ----------------------------------------------

HOLE = (118.0, -262.0)        # cable hole through the deck, for the wheels' power and signal
PLACES = dict(                # name: (x, y, size x, size y, size z)
    switch=(40, -110, 72, 72, 60), fuse_block=(20, -225, 84, 125, 40), shunt=(-35, -150, 46, 120, 36),
    main_fuse=(-22, 58, 30, 78, 28), contactor=(-36, -258, 40, 66, 52), driver=(190, -150, 76, 118, 34),
    stop_module=(118, -205, 56, 80, 30), wheel_can=(160, -262, 46, 30, 12),
    pi=(12, 122, 96, 68, 30), regulator=(36, 200, 60, 44, 24), pico=(-32, 200, 42, 60, 16), hub=(10, 266, 110, 40, 22),
)


def top_of(name, dx=0.0, dy=0.0):
    x, y, lx, ly, lz = PLACES[name]
    return (x + dx, y + dy, ZT + lz)


def side_of(name, fx=0.0, fy=0.0, h=0.5):
    """A point on a box: fx, fy from -1 to 1 across its footprint, h its height fraction."""
    x, y, lx, ly, lz = PLACES[name]
    return (x + fx * lx / 2, y + fy * ly / 2, ZT + lz * h)


def electronics(shelf=True):
    p = PLACES
    out = [block(*p["switch"], "#d7302a"), (Pos(p["switch"][0], p["switch"][1], ZT + 66) * Box(20, 52, 12), COL["white"]),
           block(*p["fuse_block"], "#20242a"), block(*p["shunt"], "#1f4e9c"),
           block(*p["main_fuse"], "#2b2f35"), block(*p["contactor"], "#2b2f35"),
           (Pos(p["contactor"][0], p["contactor"][1], ZT + 52 + 5) * Box(30, 20, 10), COL["yellow"]),
           block(*p["driver"], "#30353c"), (Pos(p["driver"][0], p["driver"][1] - 52, ZT + 34 + 4) * Box(60, 12, 8), "#2e9c4d"),
           block(*p["stop_module"], COL["white"]),
           (Pos(p["stop_module"][0], p["stop_module"][1] + 14, ZT + 30) * Cylinder(11, 10, align=None), "#d62828"),
           block(*p["wheel_can"], "#1b1d20"),
           block(*p["pi"], "#e8e6df"), (Pos(p["pi"][0], p["pi"][1], ZT + 30 + 1.5) * Box(60, 40, 3), "#c0392b"),
           block(*p["regulator"], COL["pcb"]), block(*p["pico"], COL["pcb"]), block(*p["hub"], "#3a3f47")]
    # the arm's two small boards, screwed to the underside of the shelf plate, outboard of the right bracket
    if shelf:
        out += [(Pos(*SHELF_SPLIT, UNDER_SHELF - 6) * Box(34, 40, 12), "#1b1d20"), (Pos(*SHELF_CAN, UNDER_SHELF - 6) * Box(30, 46, 12), "#1b1d20")]
    return out


SHELF_SPLIT = (P.ARM_X + 2, -96)       # the arm's splitter board
SHELF_CAN = (P.ARM_X + 46, -96)        # the arm's USB-CAN board
UNDER_SHELF = P.ARM_BASE_MIN + LIFT - P.SHELF_PLATE_T


# --- cables --------------------------------------------------------------------------------------

def chain_ends():
    """Where cables enter the drag chain (top of its fixed run, beside the lift) and leave it (under the shelf)."""
    return (P.CHAIN_FIXED_X, P.CHAIN_Y, K.CHAIN_FIXED_TOP), (K.CHAIN_MOVING_X, P.CHAIN_Y, K.CHAIN_MOVING_TOP + LIFT)


def deck_cables(shelf=True):
    """Everything on top of the deck and up the lift."""
    out = []
    riding = []           # cables that leave the drag chain at the shelf
    bt = ZT + P.BATT_Z + 9
    bx = P.BATT_CX
    front = P.BATT_CX + P.BATT_X / 2 + 8
    # battery plus -> main fuse -> main switch -> contactor -> fuse block
    out.append(cable([(bx, 95, bt), (front, 95, bt), (front, 95, ZT + 14), (-22, 97, ZT + 14)], RED, 4.2))
    out.append(cable([(-22, 19, ZT + 14), (-22, -110, ZT + 14), side_of("switch", -1, 0, 0.25)], RED, 4.2))
    out.append(cable([side_of("switch", 0, -1, 0.25), (40, -162, ZT + 14), (-2, -162, ZT + 6), (-2, -258, ZT + 6),
                      side_of("contactor", 1, 0, 0.3)], RED, 4.2))
    out.append(cable([side_of("contactor", 0, -1, 0.3), (-36, -297, ZT + 6), (20, -297, ZT + 6), side_of("fuse_block", 0, -1, 0.4)], RED, 4.2))
    # battery minus -> battery monitor -> fuse block's negative bar
    out.append(cable([(bx, -95, bt), (front, -95, bt), (front, -95, ZT + 14), (-35, -80, ZT + 14), side_of("shunt", 0, 1, 0.5)], BLACK, 4.2))
    out.append(cable([side_of("shunt", 0, -1, 0.5), (-35, -222, ZT + 14), side_of("fuse_block", -1, 0, 0.5)], BLACK, 4.2))
    fb = side_of("fuse_block", 1, 0, 0.9)
    # fused branches
    out += pair([fb, (72, -225, ZT + 34), (92, -225, ZT + 6), (92, -262, ZT + 6), (HOLE[0], HOLE[1], ZT + 6), (HOLE[0], HOLE[1], ZT - 30)])          # wheels
    out += pair([side_of("fuse_block", 1, 0.5, 0.9), (72, -190, ZT + 34), side_of("stop_module", -1, 0.3, 0.6)])                                       # arm, by the stop module
    enter, leave = chain_ends()
    zs = P.ARM_BASE_MIN + LIFT
    out += pair([side_of("stop_module", 0, 1, 0.6), (118, -150, ZT + 8), (100, -63, ZT + 8), (100, -63, enter[2] + 30), (enter[0], enter[1], enter[2] + 30), enter], 2.4)
    zu = UNDER_SHELF - 8
    riding += pair([leave, (leave[0] + 6, leave[1] - 8, zu), (SHELF_SPLIT[0] - 17, SHELF_SPLIT[1], zu)], 2.4)
    out += pair([side_of("fuse_block", 1, -0.5, 0.9), (72, -255, ZT + 34), (150, -235, ZT + 40), side_of("driver", -0.3, -1, 0.8)], 2.2)                # lift driver
    out += pair([side_of("fuse_block", 0.2, 1, 0.9), (26, -150, ZT + 44), (26, -60, ZT + 8), (20, 20, ZT + 8), (36, 160, ZT + 8), side_of("regulator", 0, -1, 0.6)], 2.0)  # logic
    out += pair([side_of("regulator", -0.4, -1, 0.6), (24, 165, ZT + 34), top_of("pi", 20, 20)], 1.6)
    # charging: dock connector at the rear -> past the battery -> fuse block
    rear = -P.DECK_X / 2
    out += pair([(rear + 50, -20, P.CONN_Z), (rear + 50, -150, P.CONN_Z), (rear + 50, -150, ZT + 8), (-60, -165, ZT + 8), (-66, -280, ZT + 8),
                 (-36, -305, ZT + 8), (10, -305, ZT + 8), side_of("fuse_block", -0.5, -1, 0.9)], 2.6)
    # lift motor and its encoder, up the left side of the lift
    mz = ZT + P.MAST_BODY + P.MAST_COUPLER + 30
    mx = P.MAST_REAR_X + P.MAST_PROFILE / 2
    out.append(cable([side_of("driver", 0, 1, 0.8), (190, -62, ZT + 8), (126, -62, ZT + 8), (126, 63, ZT + 8), (92, 63, ZT + 8), (92, 63, mz),
                      (mx + 24, 26, mz)], "#555b63", 3.4))
    # stop button -> contactor
    xr = P.MAST_REAR_X
    out.append(cable([(xr - 34, P.ESTOP_Y, P.ESTOP_Z - 24), (xr - 5, -50, P.ESTOP_Z - 70), (xr - 5, -50, ZT + 90), (xr - 30, -70, ZT + 70), (-30, -200, ZT + 64),
                      top_of("contactor")], SIGNAL, 2.2))
    # Pico -> lift driver (step, direction, enable)
    out.append(cable([side_of("pico", 0, -1, 0.7), (-32, 60, ZT + 6), (10, 30, ZT + 6), (30, -40, ZT + 6), (112, -52, ZT + 6), (150, -100, ZT + 6), side_of("driver", -1, 0.5, 0.7)], SIGNAL, 1.8))
    # USB
    hub, pi = PLACES["hub"], PLACES["pi"]
    out.append(cable([side_of("hub", 0, -1, 0.5), (10, 200, ZT + 30), side_of("pi", 0, 1, 0.5)], USB, 2.0))
    out.append(cable([side_of("hub", 1, 0, 0.5), (110, 266, ZT + 8), (P.LIDAR_XY[0], 240, ZT + 8), (P.LIDAR_XY[0], 214, ZT + P.LIDAR_RISER + 8)], USB, 2.0))      # lidar
    out.append(cable([side_of("hub", -1, 0.3, 0.5), (-60, 272, ZT + 8), (-60, 292, ZT + 8), (rear + 40, 292, ZT + 8), (rear + 40, 30, ZT + 8),
                      (rear + K.REAR_CAM[0] + 14, 0, ZT + 8), (rear + K.REAR_CAM[0] + 14, 0, ZT + K.REAR_CAM[1] - 10)], USB, 2.0))                               # rear camera
    out.append(cable([side_of("hub", 1, -0.5, 0.5), (84, 250, ZT + 6), (84, 70, ZT + 6), (125, 40, ZT + 6), (232, -40, ZT + 6), (232, -262, ZT + 6),
                      side_of("wheel_can", 1, 0, 0.5)], USB, 2.0))                                                                                              # wheels' USB-CAN
    out.append(cable([side_of("pico", 1, 0, 0.5), (0, 200, ZT + 6), (0, 160, ZT + 6), side_of("pi", -0.6, 1, 0.3)], USB, 1.6))
    # three USB cables up the lift, through the chain, to the shelf
    for k, y_off in enumerate((-6, 0, 6)):
        out.append(cable([side_of("pi", 1, -0.4 + 0.3 * k, 0.5), (72 + 4 * k, 96, ZT + 8), (72 + 4 * k, 66, ZT + 8), (118 + 4 * k, 62, ZT + 8),
                          (118 + 4 * k, -66, ZT + 8), (106 + 3 * k, -66, ZT + 8), (106 + 3 * k, -66, enter[2] + 44), (enter[0], enter[1] + y_off, enter[2] + 44),
                          (enter[0], enter[1] + y_off, enter[2])], USB, 1.6))
    hx, hy = P.ARM_X + K.SOCKET_XY[0], K.SOCKET_XY[1]
    under = UNDER_SHELF - 16
    edge = -K.SHELF_HALF_W - 8
    riding.append(cable([leave, (leave[0], -120, under), (SHELF_CAN[0], -120, under), (SHELF_CAN[0], SHELF_CAN[1] - 23, zu)], USB, 1.6))   # arm's USB-CAN
    head_z = zs + K.SOCKET_FLOOR + 4 + K.camera_post_length()
    riding.append(cable([leave, (leave[0], 60, under), (hx + 30, 60, under), (hx + 30, hy + 26, under), (hx + 14, hy + 26, zs + 20), (hx + 14, hy + 14, head_z - 20), (hx + 8, hy + 8, head_z)], USB, 1.6))   # overview camera
    # wrist camera: along the arm
    wrist = [leave, (leave[0], edge, under), (P.ARM_X - 50, edge, under), (P.ARM_X - 50, edge, zs + 24), (P.ARM_X - 46, -52, zs + 70),
             arm_point("link1", (-0.03, -0.045, 0.04)), arm_point("link2", (-0.04, 0.0, -0.073)), arm_point("link2", (-0.23, 0.0, -0.073)),
             arm_point("link3", (0.04, -0.03, -0.08)), arm_point("link3", (0.22, -0.03, -0.08)), arm_point("link4", (0.06, -0.035, -0.07)),
             arm_point("link6", (0.03, 0.04, -0.01)), arm_point("link6", (0.05, 0.035, 0.015)), wrist_camera_point()]
    riding += [cable(wrist, USB, 1.6), wrist_camera()]
    # the arm's own first cable: splitter board -> arm base; and splitter -> USB-CAN board
    riding.append(cable([(SHELF_SPLIT[0], SHELF_SPLIT[1] - 20, zu), (SHELF_SPLIT[0], edge, zu), (SHELF_SPLIT[0], edge, zs + 26), (P.ARM_X - 20, -70, zs + 34),
                      (P.ARM_X - 30, -34, zs + 44)], MOTORCABLE, 3.2))
    riding.append(cable([(SHELF_SPLIT[0] + 17, SHELF_SPLIT[1], zu), (SHELF_CAN[0] - 15, SHELF_CAN[1], zu)], SIGNAL, 1.4))
    return out + (riding if shelf else [])


def under_cables():
    """The wheel motors' chain under the deck, the lead from the cable hole to motor 1, and the signal pair."""
    out = up(S.chain_cables(M.square_pod_location)[:21])             # the three motor-to-motor cables with their plugs
    zc = P.DECK_BOTTOM - 8
    a0, a1 = S.socket_xyz(0, -1, M.square_pod_location)                 # motor 1's free socket: the short cable from its box plugs in here
    out += up([S.plug_block(a0, a1)])
    a1 = (a1[0], a1[1], a1[2] + P.AXLE_Z)
    join = (150.0, 60.0, zc)                     # lever connectors, cable-tied under the deck
    out.append(cable([a1, (a1[0], a1[1], zc), (170, 120, zc), join], MOTORCABLE, 3.4))
    out += [(Pos(join[0], join[1] + dy, zc) * Box(20, 8, 12), "#e8a020") for dy in (-6, 6)]
    out += pair([(join[0], join[1], zc), (150, -120, zc), (HOLE[0], -200, zc), (HOLE[0], HOLE[1], zc), (HOLE[0], HOLE[1], ZT - 30)], 2.6)
    # signal pair: from the short cable's thin wires, up through the hole to the wheels' USB-CAN board
    out.append(cable([(join[0] + 12, join[1], zc), (join[0] + 14, -120, zc), (HOLE[0] + 10, -200, zc), (HOLE[0] + 8, HOLE[1], zc),
                      (HOLE[0] + 8, HOLE[1], ZT + 6), side_of("wheel_can", -1, 0, 0.5)], SIGNAL, 1.6))
    return out


def robot(shelf=True):
    """Every part and cable. shelf=False leaves out the shelf, the arm and what rides with them, to show the deck."""
    parts = structure(deck_holes=[(HOLE[0], HOLE[1], 22.0)], shelf=shelf) + up(S.all_modules(pod_at=M.square_pod_location)) + up(S.bolts(pod_at=M.square_pod_location)) + battery()
    parts += electronics(shelf) + deck_cables(shelf) + under_cables()
    items = S.items(parts)
    if shelf:
        items += arm_items((P.ARM_X, 0.0, P.ARM_BASE_MIN + LIFT))
    return items


def base_only():
    """The deck, the wheel modules and the cables under the deck."""
    holes = [(x, y, P.M5) for x, y in S.pod_holes(M.square_pod_location)] + [(HOLE[0], HOLE[1], 22.0)]
    deck = [(Pos(0, 0, ZT) * K.deck(holes), COL["wood"])]
    return S.items(deck + up(S.all_modules(pod_at=M.square_pod_location)) + up(S.bolts(pod_at=M.square_pod_location)) + under_cables())


# --- the pictures --------------------------------------------------------------------------------

def floor():
    return [Item("floor", Pos(60, 0, -3) * Box(900, 760, 6), "#eef0f2")]


def front():
    return View(robot() + floor(), view_dir(-38, 20), size=(1400, 1500), margin=(0.03, 0.03))


def rear():
    return View(robot() + floor(), view_dir(148, 24), size=(1400, 1500), margin=(0.03, 0.03))


PLAN_SIZE, PLAN_MM = (1600, 1300), 1266.0      # picture size, and the width of floor it shows


def plan_label(text, xy, z, to):
    """A label pointing at the robot point (x, y, z) in the plan view. `to` is where its text sits, given for a
    picture with the front on the right; the renderer draws the plan with the front on the left, so it is turned."""
    k = PLAN_SIZE[0] / PLAN_MM
    px, py = PLAN_SIZE[0] / 2 - k * xy[0], PLAN_SIZE[1] / 2 + k * xy[1]
    return Label(text, (xy[0], xy[1], z), (PLAN_SIZE[0] - to[0] - px, PLAN_SIZE[1] - to[1] - py), leader=True)


def wiring():
    """The deck from straight above, with the shelf and arm left out."""
    v = View(robot(shelf=False), (0.0, 0.0, 1.0), size=PLAN_SIZE, margin=(0.45, 0.33))
    pl, z = PLACES, ZT + 60
    at = lambda name, dx=0.0, dy=0.0: (pl[name][0] + dx, pl[name][1] + dy)
    v.labels = [
        plan_label("USB hub", at("hub"), z, (800, 60)),
        plan_label("Pico (lift control)", at("pico"), z, (440, 110)),
        plan_label("5 V regulator", at("regulator"), z, (1120, 110)),
        plan_label("lidar", P.LIDAR_XY, z, (1380, 300)),
        plan_label("Raspberry Pi 5", at("pi", -30, 10), z, (200, 330)),
        plan_label("main fuse, 40 A", at("main_fuse"), z, (170, 470)),
        plan_label("battery,\n24 V 50 Ah", (P.BATT_CX - 40, 40), z, (150, 600)),
        plan_label("rear camera", (-P.DECK_X / 2 + K.REAR_CAM[0], 12), z, (140, 720)),
        plan_label("dock connector", (-P.DECK_X / 2 + 4, -30), z, (160, 830)),
        plan_label("stop button", (P.MAST_REAR_X - 48, P.ESTOP_Y - 3), z, (190, 950)),
        plan_label("battery monitor", at("shunt", -10, -30), z, (240, 1080)),
        plan_label("stop contactor", at("contactor"), z, (420, 1190)),
        plan_label("fuse block", at("fuse_block", 0, -40), z, (740, 1255)),
        plan_label("cable hole to\nthe wheel motors", HOLE, z, (1030, 1240)),
        plan_label("wheels' USB-CAN board", at("wheel_can"), z, (1360, 1160)),
        plan_label("arm stop module", at("stop_module", 10, 0), z, (1420, 1050)),
        plan_label("lift motor driver", at("driver", 20, 0), z, (1430, 930)),
        plan_label("drag chain to the shelf:\narm power, 3 USB cables", (K.CHAIN_MOVING_X, P.CHAIN_Y), z, (1400, 780)),
        plan_label("main switch", at("switch", 20, 20), z, (1440, 560)),
        plan_label("lift", (P.MAST_REAR_X + P.MAST_PROFILE / 2, 20), z, (1380, 440)),
        Label("FRONT", (P.DECK_X / 2, 0, ZT), (-110, 0)),
    ]
    return v


def under():
    """The base alone, seen from below: the wheel motors' cable chain."""
    v = View(base_only(), view_dir(-58, -42), size=(1600, 1100), margin=(0.16, 0.10))
    zc = P.DECK_BOTTOM
    w = P.WHEEL_X
    v.labels = [Label("motor 1", (w, w, P.AXLE_Z), (150, -40), leader=True), Label("motor 4", (w, -w, P.AXLE_Z), (-40, -130), leader=True),
                Label("motor 2", (-w, w, P.AXLE_Z), (60, 130), leader=True), Label("motor 3", (-w, -w, P.AXLE_Z), (-170, 60), leader=True),
                Label("cable hole: power and signal\ncome down from the deck", (HOLE[0], HOLE[1], zc), (-470, -200), leader=True),
                Label("lever connectors join the deck's\nwires to motor 1's short cable", (150, 60, zc - 8), (-330, 120), leader=True),
                Label("motor-to-motor cables,\n1 to 2, 2 to 3, 3 to 4", (-P.WHEEL_X + 40, 0, zc - 8), (-250, 330), leader=True),
                Label("FRONT", (P.DECK_X / 2, 0, zc), (110, -110))]
    return v


PICTURES = dict(front=front, rear=rear, wiring=wiring, under=under)

if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a in PICTURES] or list(PICTURES)
    os.makedirs(OUT, exist_ok=True)
    for name in names:
        path = os.path.join(OUT, f"final_{name}.png")
        render(PICTURES[name](), path)
        print(path)
