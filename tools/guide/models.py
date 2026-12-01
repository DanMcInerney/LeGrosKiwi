"""Recognisable models of the bought parts and tools, for the manual's pictures.

Printed parts and the deck come straight from cad/parts.py. Bought parts are
drawn here to their real outside dimensions, with the features a builder has
to recognise: the motor's two side sockets and silver output disc, the omni
wheel's two rows of rollers, the bearing's rings.

Everything is in the wheel mount's frame: +X points outward along the axle,
the origin is on the axle at the mount wall's outer face (as cad/parts.py).
"""
from __future__ import annotations

import math
import os
import sys

from build123d import Box, Cone, Cylinder, Location, Pos, RegularPolygon, Rot, extrude

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import layout
import params as P  # noqa: E402
import parts as K   # noqa: E402

# One colour per kind of thing, everywhere.
C = dict(
    printed="#f08a24", printed2="#ffc04d", ghost="#d9dde2", ghost2="#c3c8cf",
    motor="#3f454d", motor_cover="#2b2f35", silver="#c5ccd4", socket="#e0a914", debug="#f4f1e6",
    steel="#8d96a0", bearing_ring="#b9c4ce", bearing_seal="#30343a",
    wheel_plate="#c9ced6", roller="#4a5058", insert="#d4a017",
    wood="#d9b77e", wood2="#c9a467", tape="#e53935", plug="#2c3036", plug_pin="#d6a51e", cable="#3a3f47",
    iron="#3a6ea5", iron_tip="#c5ccd4", hexkey="#1f6f3a", clamp="#1565c0", paper="#ffffff",
)

# Positions along the axle (x), from the CAD.
WALL_T = P.POD_WALL
MOTOR_FACE = -WALL_T                       # motor's mounting face, against the wall
MOTOR_BACK = MOTOR_FACE - P.MOTOR_L
DISC_FACE = MOTOR_FACE + 1.0               # output disc stands 1 mm proud
HUB_FACE = P.HUB_FLANGE_X                  # wheel sits against this face of the hub adapter
WHEEL_IN = HUB_FACE
HUB_LEN = P.WHEEL_HUB_GRIP
WHEEL_MID = WHEEL_IN + HUB_LEN / 2
ROLLER_D, ROLLER_L, ROLLERS = 19.0, 18.5, 14     # Nexus drawing: 19 x 14 and 18.5 x 14 per row
M3_SEAT = K.HUB_SCREW_SEAT
M5_HEAD = (8.5, 5.0)
INSERT = (7.1, 5.8)


def cyl_x(d, length, x0=0.0):
    return K.cyl_x(d, length, x0)


def ring(n, bc, phase=0.0):
    return K.ring(n, bc, phase)


MOUNT_RING = ring(P.MOTOR_MOUNT_N, P.MOTOR_MOUNT_BC, P.MOTOR_HOLE_PHASE)
OUT_RING = ring(P.MOTOR_OUT_N, P.MOTOR_OUT_BC, P.MOTOR_HOLE_PHASE)
WHEEL_RING = ring(P.HUB_N, P.HUB_BC, 30)


def _along_x(shape):
    """Turn a shape built along +z so its +z points along +x."""
    return Rot(0, 90, 0) * shape


# --- motor ---------------------------------------------------------------------------------

def motor(socket_angle=0.0):
    """DM-J4310-2EC as a list of (shape, colour). Body 57 x 45 mm, silver
    output disc at the front, back cover, an XT30(2+2) socket on each side
    near the back and the 3-pin debug socket a quarter turn from them.
    socket_angle turns the motor about its axle (0 = sockets level)."""
    body = cyl_x(P.MOTOR_D, P.MOTOR_L - 9, MOTOR_BACK + 9)
    for y, z in MOUNT_RING:
        body -= Pos(MOTOR_FACE - 4, y, z) * cyl_x(3.0, 6)
    groove = cyl_x(P.MOTOR_D + 1, 1.2, MOTOR_BACK + 20) - cyl_x(P.MOTOR_D - 1.6, 3, MOTOR_BACK + 19)
    body -= groove
    cover = cyl_x(P.MOTOR_D, 9, MOTOR_BACK)
    for a in (45, 135, 225, 315):
        y, z = 21 * math.cos(math.radians(a)), 21 * math.sin(math.radians(a))
        cover -= Pos(MOTOR_BACK - 1, y, z) * cyl_x(3.4, 2.5)
    disc = cyl_x(P.MOTOR_OUT_D, DISC_FACE - MOTOR_FACE + 2, MOTOR_FACE - 2)
    disc -= cyl_x(8, 6, DISC_FACE - 4)
    for y, z in OUT_RING:
        disc -= Pos(DISC_FACE - 4, y, z) * cyl_x(2.6, 6)
    sockets, debug = None, None
    for side in (1, -1):
        sk = Pos(MOTOR_BACK + 13, side * (P.MOTOR_D / 2 - 2.5), 0) * Box(13, 6, 8)
        sockets = sk if sockets is None else sockets + sk
        body -= Pos(MOTOR_BACK + 13, side * (P.MOTOR_D / 2 - 1), 0) * Box(15, 4, 10)
    debug = Pos(MOTOR_BACK + 13, 0, -(P.MOTOR_D / 2 - 2)) * Box(7, 5, 4)
    body -= Pos(MOTOR_BACK + 13, 0, -(P.MOTOR_D / 2 - 1)) * Box(9, 7, 4)
    out = [(body, C["motor"]), (cover, C["motor_cover"]), (disc, C["silver"]), (sockets, C["socket"]), (debug, C["debug"])]
    if socket_angle:
        out = [(Rot(socket_angle, 0, 0) * s, c) for s, c in out]
    return out


def socket_points(socket_angle=0.0):
    """Centres of the two side sockets' openings."""
    a = math.radians(socket_angle)
    r = P.MOTOR_D / 2
    return [(MOTOR_BACK + 13, s * r * math.cos(a), s * r * math.sin(a)) for s in (1, -1)]


def plug_22(side=1, socket_angle=0.0, out=0.0, cable_len=70.0):
    """An XT30(2+2) plug in (or `out` mm short of) a side socket, with a stub
    of cable leaving along the motor's back. Returns (shape, colour) pairs."""
    r = P.MOTOR_D / 2
    body = Pos(MOTOR_BACK + 13, side * (r + 7 + out), 0) * Box(15, 14, 9)
    pins = Pos(MOTOR_BACK + 13, side * (r - 1 + out), 0) * Box(11, 4, 6)
    lead = Pos(MOTOR_BACK + 13, side * (r + 14 + out + cable_len / 2), 0) * Rot(90, 0, 0) * Cylinder(3.2, cable_len)
    parts = [(body, C["plug"]), (pins, C["plug_pin"]), (lead, C["cable"])]
    if socket_angle:
        parts = [(Rot(socket_angle, 0, 0) * s, c) for s, c in parts]
    return parts


# --- bearing ---------------------------------------------------------------------------------

def bearing():
    outer = cyl_x(P.BRG_OD, P.BRG_W) - cyl_x(P.BRG_OD - 7, P.BRG_W + 2, -1)
    inner = cyl_x(P.BRG_ID + 7, P.BRG_W) - cyl_x(P.BRG_ID, P.BRG_W + 2, -1)
    seal = cyl_x(P.BRG_OD - 7, P.BRG_W - 1.6, 0.8) - cyl_x(P.BRG_ID + 7, P.BRG_W + 2, -1)
    return [(outer, C["bearing_ring"]), (inner, C["bearing_ring"]), (seal, C["bearing_seal"])]


# --- omni wheel ---------------------------------------------------------------------------------

def wheel():
    """Nexus 152 mm double omni wheel: two plates on a hub (28 mm face to
    face, 25 mm bore, six 5.2 mm holes on 47.5 mm), 14 rollers per row."""
    plates = None
    for x0 in (WHEEL_IN, WHEEL_IN + HUB_LEN - 5):
        pl = cyl_x(128, 5, x0)
        plates = pl if plates is None else plates + pl
    plates += cyl_x(70, HUB_LEN, WHEEL_IN)
    plates -= cyl_x(P.HUB_BORE, HUB_LEN + 2, WHEEL_IN - 1)
    for y, z in WHEEL_RING:
        plates -= Pos(WHEEL_IN - 1, y, z) * cyl_x(5.2, HUB_LEN + 2)
    rollers = None
    r = (P.WHEEL_D - ROLLER_D) / 2
    for row, x in enumerate((WHEEL_MID - (P.WHEEL_W - ROLLER_D) / 2, WHEEL_MID + (P.WHEEL_W - ROLLER_D) / 2)):
        for i in range(ROLLERS):
            a = 360 / ROLLERS * (i + 0.5 * row)
            ro = Pos(x, r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) * Rot(a, 0, 0) * \
                (Rot(0, 0, 0) * Cylinder(ROLLER_D / 2, ROLLER_L, rotation=(0, 0, 0)))
            rollers = ro if rollers is None else rollers + ro
    return [(plates, C["wheel_plate"]), (rollers, C["roller"])]


# --- screws, inserts, nuts ---------------------------------------------------------------------

def csk_m3(length=10.0):
    """M3 countersunk screw: head top at x = 0, pointing to -x."""
    hd, hh = P.M3_CSK_HEAD
    head = _along_x(Pos(0, 0, -hh) * Cone(1.5, hd / 2, hh, align=None))
    shank = cyl_x(3.0, length - hh, -length)
    hexs = _along_x(Pos(0, 0, -1.2) * extrude(RegularPolygon(1.0, 6), 1.3))
    return head + shank - hexs


def shcs(d, length, head_d, head_h):
    """Socket head cap screw: head from x = 0 to head_h, shank to x = -length."""
    head = cyl_x(head_d, head_h, 0)
    socket = _along_x(Pos(0, 0, head_h * 0.45) * extrude(RegularPolygon(d * 0.45, 6), head_h))
    return head - socket + cyl_x(d, length, -length)


def m3x25():
    return shcs(3.0, 25.0, *P.M3_SHCS_HEAD)


def m5x35():
    return shcs(5.0, 35.0, *M5_HEAD)


def insert_m5():
    """Short M5 heat-set insert (5.8 mm), from x = 0 to -5.8, with knurl bands."""
    od, ln = INSERT
    body = cyl_x(od, ln, -ln) - cyl_x(5.0, ln + 2, -ln - 1)
    for x0 in (-2.2, -4.4):
        body -= cyl_x(od + 1, 0.7, x0) - cyl_x(od - 0.9, 0.9, x0 - 0.1)
    return body


def washer_m5():
    return cyl_x(10.0, 1.0, 0) - cyl_x(5.3, 3, -1)


def nut_m5():
    nut = _along_x(extrude(RegularPolygon(4.0, 6, major_radius=False), 4.0))
    return nut - cyl_x(5.0, 6, -1)


# --- tools --------------------------------------------------------------------------------------

def soldering_iron(length=150.0):
    """Tip at the origin, pointing to -x, handle towards +x."""
    tip = _along_x(Cone(0.8, 3.0, 22, align=None))
    barrel = cyl_x(7, 45, 22)
    grip = cyl_x(20, length - 67, 67)
    return [(tip + barrel, C["iron_tip"]), (grip, C["iron"])]


def hex_key(size=2.5, long_arm=70.0, short_arm=22.0):
    """Short arm along -x ending at the origin (in the screw), long arm up +z."""
    short = _along_x(extrude(RegularPolygon(size / 2, 6), short_arm))
    short = Pos(0, 0, 0) * short
    long_ = Pos(short_arm, 0, 0) * extrude(RegularPolygon(size / 2, 6), long_arm)
    return short + long_


def block(lx, ly, lz):
    return Box(lx, ly, lz)


def c_clamp(opening=60.0, depth=50.0):
    """A simple C-clamp: frame in the xz plane, screw along z."""
    t = 10.0
    frame = Pos(0, 0, opening / 2 + t / 2) * Box(depth, 14, t) + Pos(0, 0, -opening / 2 - t / 2) * Box(depth, 14, t)
    frame += Pos(-depth / 2 + t / 2, 0, 0) * Box(t, 14, opening + 2 * t)
    screw = Pos(depth / 2 - 10, 0, -opening / 2 - t - 12) * Cylinder(4, 50)
    pad = Pos(depth / 2 - 10, 0, -opening / 2 + 10) * Cylinder(8, 4)
    return [(frame, C["clamp"]), (screw + pad, C["steel"])]


# --- placing things -------------------------------------------------------------------------------

def moved(parts, dx=0.0, dy=0.0, dz=0.0):
    return [(Pos(dx, dy, dz) * s, c) for s, c in parts]


def pale(colour, amount=0.62):
    """A colour mixed towards white."""
    h = colour.lstrip("#")
    rgb = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(v + (255 - v) * amount):02x}" for v in rgb)


def ghost(parts, colour=None):
    """The same parts washed out: 'already built in an earlier step'."""
    return [(s, colour or pale(c)) for s, c in parts]


def pod():
    return [(K.wheel_pod(), C["printed"])]


def hub():
    return [(K.hub_adapter(), C["printed2"])]


def square_pod_location(i: int) -> Location:
    """Where wheel mount i (0 front-left, 1 rear-left, 2 rear-right, 3 front-right)
    sits on the robot: robot frame, z = 0 at the axle's height."""
    sx = (1, -1, -1, 1)[i]
    sy = (1, 1, -1, -1)[i]
    yaw = math.degrees(math.atan2(sy, sx))
    return Location((sx * P.POD_FACE_X, sy * P.POD_FACE_Y, 0), (0, 0, yaw))


def pod_location(i: int) -> Location:
    shift = layout.SHIFTS[f"wheel_pod_{i}"]
    return Pos(shift["dx"], shift["dy"], shift["dz"]) * square_pod_location(i)
