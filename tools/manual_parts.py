"""Shapes for the manual's pictures: the printed parts from cad/parts.py, and
simple stand-ins for bought parts that have no model.

Every size comes from cad/params.py or cad/parts.py. The stand-ins are drawn
only as far as the sources go: the motor is a plain cylinder with its output
disc (cad/build.py draws it the same way); the wheel has the drawing's
diameter, width, bore, bolt pattern and 28 mm hub, with a made-up hub
diameter and web; screws, inserts, nuts and washers are generic ISO shapes.

Wheel-module frame (the "pod frame", as in cad/parts.py): x points outward
along the axle, the origin is on the axle at the outer face of the pod's
wall, z is up. The motor is at negative x, the wheel at positive x.
"""
from __future__ import annotations

import math
import os
import sys

from build123d import Cone, Cylinder, Location, Pos, RegularPolygon, Rot, extrude

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
import params as P  # noqa: E402
import parts as K  # noqa: E402

# --- where things sit along the axle (pod frame, mm) -------------------------
MOTOR_BACK = -P.POD_WALL - P.MOTOR_L          # back of the motor housing
MOTOR_FACE = -P.POD_WALL                      # motor's mounting face, against the pod wall
DISC_FACE = K.HUB_DISC_X                      # face of the motor's output disc
WHEEL_IN = P.HUB_FLANGE_X                     # wheel's inner face = hub adapter's flange face
HUB_LEN = 28.0                                # wheel hub length, from the Nexus 14085 drawing (BUILD.md)
WHEEL_HUB_OD = 66.0                           # not published; picture only
CSK_TOP = -0.4                                # countersunk head sits 0.4 mm below the bearing face
M3_SEAT = K.HUB_SCREW_SEAT                    # where the M3 x 25 heads bear in the hub adapter
INSERT_L = 5.8                                # ruthex RX-M5Sx5.8
INSERT_OD = 7.0                               # picture only
M5_HEAD = (8.5, 5.0)                          # ISO 4762 M5 socket head: diameter, height
WASHER_M5 = (10.0, 5.3, 1.0)                  # ISO 7089: outer, inner, thickness
NUT_M5 = (8.0, 4.0)                           # across flats, thickness
BLOCK_2X4 = P.STUD                            # 2x4 stud, 38 x 89 mm, laid flat as a spacer

MOTOR_RING = K.ring(P.MOTOR_MOUNT_N, P.MOTOR_MOUNT_BC, P.MOTOR_HOLE_PHASE)   # (y, z) of the 6 motor-to-pod screws
OUTPUT_RING = K.ring(P.MOTOR_OUT_N, P.MOTOR_OUT_BC, P.MOTOR_HOLE_PHASE)     # (y, z) of the 6 hub-to-motor screws
WHEEL_RING = K.ring(P.HUB_N, P.HUB_BC, 30)                                   # (y, z) of the 6 wheel bolts


def _x_axis(shape):
    """Turn a shape built along +z so that its +z points along +x."""
    return Rot(0, 90, 0) * shape


def motor_body():
    return K.cyl_x(P.MOTOR_D, P.MOTOR_L, MOTOR_BACK)


def motor_disc():
    disc = K.cyl_x(P.MOTOR_OUT_D, DISC_FACE - MOTOR_FACE, MOTOR_FACE)
    for y, z in OUTPUT_RING:
        disc -= Pos(0, y, z) * K.cyl_x(2.6, 3, MOTOR_FACE - 1)
    return disc


def bearing():
    return K.cyl_x(P.BRG_OD, P.BRG_W) - K.cyl_x(P.BRG_ID, P.BRG_W + 2, -1)


def wheel_rim():
    """The roller ring of the omni wheel (152 mm, 38.4 mm wide)."""
    return K.cyl_x(P.WHEEL_D, P.WHEEL_W, WHEEL_IN) - K.cyl_x(P.WHEEL_D - 26, P.WHEEL_W + 2, WHEEL_IN - 1)


def wheel_hub():
    """Hub (25 mm bore, six 5.2 mm holes on 47.5 mm, 28 mm long) and a web out to the rim."""
    hub = K.cyl_x(WHEEL_HUB_OD, HUB_LEN, WHEEL_IN)
    hub += K.cyl_x(P.WHEEL_D - 24, 6, WHEEL_IN + P.WHEEL_W / 2 - 3)
    hub -= K.cyl_x(P.HUB_BORE, P.WHEEL_W + 2, WHEEL_IN - 1)
    for y, z in WHEEL_RING:
        hub -= Pos(0, y, z) * K.cyl_x(5.2, P.WHEEL_W + 2, WHEEL_IN - 1)
    return hub


def csk_m3(length=10.0):
    """M3 countersunk screw, head top at x = 0, pointing to -x."""
    head = _x_axis(Pos(0, 0, -P.M3_CSK_HEAD[1]) * Cone(1.5, P.M3_CSK_HEAD[0] / 2, P.M3_CSK_HEAD[1], align=None))
    shank = K.cyl_x(3.0, length - P.M3_CSK_HEAD[1], -length)
    hexs = _x_axis(Pos(0, 0, -1.2) * extrude(RegularPolygon(1.0, 6), 1.3))
    return head + shank - hexs


def shcs(d, length, head_d, head_h):
    """Socket head cap screw: head from x = 0 to head_h, shank to x = -length."""
    head = K.cyl_x(head_d, head_h, 0)
    socket = _x_axis(Pos(0, 0, head_h * 0.45) * extrude(RegularPolygon(d * 0.45, 6), head_h))
    return head - socket + K.cyl_x(d, length, -length)


def m3x25():
    return shcs(3.0, 25.0, *P.M3_SHCS_HEAD)


def m5x35():
    return shcs(5.0, 35.0, *M5_HEAD)


def insert_m5():
    """Short M5 heat-set insert, from x = 0 to -5.8."""
    return K.cyl_x(INSERT_OD, INSERT_L, -INSERT_L) - K.cyl_x(5.0, INSERT_L + 2, -INSERT_L - 1)


def washer_m5():
    od, idia, t = WASHER_M5
    return K.cyl_x(od, t, 0) - K.cyl_x(idia, t + 2, -1)


def nut_m5():
    af, t = NUT_M5
    nut = _x_axis(extrude(RegularPolygon(af / 2, 6, major_radius=False), t))
    return nut - K.cyl_x(5.0, t + 2, -1)


# --- the wheel module, part by part ---------------------------------------------------
# Each entry: (key, shape in the pod frame, colour key, explode step).
# The explode step orders the parts along +x for exploded views; the motor goes to -x.

def module_parts():
    """The assembled wheel module in assembly order, in the pod frame."""
    out = [("pod", K.wheel_pod(), "printed")]
    out += [(f"csk{i}", Pos(CSK_TOP, y, z) * csk_m3(), "screw") for i, (y, z) in enumerate(MOTOR_RING)]
    out += [("motor", motor_body(), "motor"), ("motor_disc", motor_disc(), "motor_face")]
    out += [("bearing", bearing(), "bearing"), ("hub", K.hub_adapter(), "printed_alt")]
    out += [(f"insert{i}", Pos(WHEEL_IN, y, z) * insert_m5(), "insert") for i, (y, z) in enumerate(WHEEL_RING)]
    out += [(f"m3_{i}", Pos(M3_SEAT, y, z) * m3x25(), "screw") for i, (y, z) in enumerate(OUTPUT_RING)]
    out += [("wheel_hub", wheel_hub(), "wheel_hub"), ("wheel_rim", wheel_rim(), "wheel_rim")]
    out += [(f"m5_{i}", Pos(WHEEL_IN + HUB_LEN, y, z) * m5x35(), "screw") for i, (y, z) in enumerate(WHEEL_RING)]
    return out


def group(key: str) -> str:
    """Name of the assembly step a part belongs to."""
    for prefix, g in (("csk", "csk"), ("motor", "motor"), ("insert", "hub"), ("m3_", "m3"),
                      ("wheel", "wheel"), ("m5_", "m5")):
        if key.startswith(prefix):
            return g
    return key


# --- the base ---------------------------------------------------------------------------
WHEEL_ANGLES = (45, 135, 225, 315)            # same order as cad/build.py: front-left, rear-left, rear-right, front-right
WHEEL_NAMES = ("front-left", "rear-left", "rear-right", "front-right")


def pod_location(i: int) -> Location:
    """Pod frame -> robot frame for wheel i, as cad/build.py places it."""
    ang = WHEEL_ANGLES[i]
    a = math.radians(ang)
    fx = math.copysign(P.POD_FACE_X, math.cos(a))
    fy = math.copysign(P.POD_FACE_Y, math.sin(a))
    return Pos(fx, fy, P.AXLE_Z) * Rot(0, 0, ang)


def wheel_pod_holes() -> list[tuple[float, float]]:
    """The 16 wheel-mount holes in the deck, (x forward, y left) from the deck centre, mm."""
    out = []
    for i in range(4):
        loc = pod_location(i)
        for x, y in K.POD_BOLTS:
            p = (loc * Pos(x, y, 0)).position
            out.append((p.X, p.Y))
    return out


def deck_with_wheel_holes():
    """The deck, top face at z = DECK_TOP, with only the 16 wheel-mount holes."""
    return Pos(0, 0, P.DECK_TOP) * K.deck([(x, y, P.M5) for x, y in wheel_pod_holes()])


def deck_bolt_stack(x_pod, y_pod):
    """Bolt, washer and nut for one pod-to-deck hole, in the pod frame (z up).
    Bolt head on the deck's top face; washer and nut under the pod's flange."""
    top = P.DECK_BOTTOM - P.AXLE_Z                 # deck underside, pod frame
    flange_bottom = top - 6
    bolt = Pos(x_pod, y_pod, top + P.DECK_T) * Rot(0, -90, 0) * m5x35()
    washer = Pos(x_pod, y_pod, flange_bottom) * Rot(0, 90, 0) * washer_m5()
    nut = Pos(x_pod, y_pod, flange_bottom - WASHER_M5[2]) * Rot(0, 90, 0) * nut_m5()
    return bolt, washer, nut
