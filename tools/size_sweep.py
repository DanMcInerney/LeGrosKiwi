"""How does the robot's footprint trade against balance?

Builds the 24 V mast robot at several footprints and reports how far it is
from tipping with the lift up and the arm at full stretch.

Run:  uv run python tools/size_sweep.py

Everything on the centreline is chained back from the arm: arm, lift stage,
stage foot, battery stop, battery, charging connector. That chain needs
about 605 mm of deck with the arm 100 mm behind the front edge (CHAIN below).
A shorter deck is modelled by letting the arm stand closer to the front edge
(or past it); the arm rides on the lift's shelf, not on the deck, so that is
buildable.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_model as R            # sets the graphics backend before mujoco loads
import mujoco
from designs import C, MM, deck_mass
import params as P
import parts as K

WHEEL_REACH = P.WHEEL_REACH * MM                            # contact point to the wheel's outer edge
POD_INSET = P.POD_INSET * MM                                # wheel contact point to the deck's corner cut
SETBACK = C["arm_setback"]
# Deck needed from the front edge to the rear edge: the arm's setback, the arm
# back to the battery's rear face, and room behind the battery for the
# connector's body.
CHAIN = SETBACK + (P.ARM_X - (P.BATT_CX - P.BATT_X / 2) + K.STAND_PANEL_X + 6 + P.RCPT_DEPTH) * MM
ARM0 = C["arm_xy"][0]


def design(length, width, deck_len=None, rear_extra=0.0):
    """Envelope length and width in metres. deck_len defaults to the envelope
    (wheels flush with the deck's ends)."""
    deck_len = deck_len or length
    setback = SETBACK - max(0.0, CHAIN - deck_len)
    arm_x = deck_len / 2 - setback
    shift = arm_x - ARM0                       # everything on the centreline moves with the arm
    cx, cy = length / 2 - WHEEL_REACH, width / 2 - WHEEL_REACH
    d = dict(C)
    d["deck"] = (deck_len, width, C["deck"][2])
    leg = deck_len / 2 + width / 2 - (cx - POD_INSET) - (cy - POD_INSET)    # each corner cut's two legs
    d["deck_mass"] = deck_mass(deck_len * width - 2 * leg * leg)
    d["wheels"] = [(cx, cy), (cx, -cy), (-cx, cy), (-cx, -cy)]
    d["arm_xy"] = (arm_x, 0.0)
    d["arm_setback"] = setback
    parts = []
    for p in C["parts"]:
        p = dict(p)
        x, y, z = p["pos"]
        if p["name"] in ("connector_stand", "dock_keel"):
            x = x + (C["deck"][0] - deck_len) / 2      # fixed to the rear edge
        elif p["name"].startswith("battery"):       # the battery and its stops
            x = x + shift - rear_extra         # extra deck behind lets the battery sit further back
        else:
            x = x + shift
        if p["name"].startswith("electronics"):
            y = math.copysign(min(abs(y), (width - P.ELEC_ZONE[1] * MM) / 2), y)
        p["pos"] = (x, y, z)
        parts.append(p)
    d["parts"] = parts
    return d, setback, cx, cy


def measure(d, payload):
    m = R.build(d)
    data = mujoco.MjData(m)
    out = {}
    for name, pose, yaw in (("ahead", "reach", 0.0), ("diagonal", "reach", math.pi / 4), ("sideways", "reach", math.pi / 2),
                            ("working", "counter", 0.0)):
        R.set_pose(m, data, d, d["stroke"], pose, yaw)
        out[name] = R.balance(m, data, d, payload)
    return out


CASES = [
    ("25.4 x 25.4 in (first drawing)", 0.645, 0.645, 0.610, 0.0),
    ("25.4 long x 22 wide", 0.645, 0.5588, 0.610, 0.0),
    ("this build", P.LENGTH * MM, P.WIDTH * MM, None, 0.0),
    ("23 x 23 in square", 0.5842, 0.5842, None, 0.0),
    ("22 x 22 in square", 0.5588, 0.5588, None, 0.0),
    ("27 long x 22 wide, battery 40 mm further back", 0.685, 0.5588, 0.650, 0.040),
]

print("Lift up, arm at full stretch, 1.5 kg in the gripper. Tilt = how far the floor could lean before it tips.")
print(f"{'footprint':47s} {'arm from':>9s} {'turning':>8s} | {'ahead':>11s} {'diagonal':>11s} {'sideways':>11s} | {'working pose':>12s}")
print(f"{'':47s} {'front edge':>9s} {'circle':>8s} | {'mm    tilt':>11s} {'mm    tilt':>11s} {'mm    tilt':>11s} | {'ahead, tilt':>12s}")
for label, L, W, deck, extra in CASES:
    d, setback, cx, cy = design(L, W, deck, extra)
    r = measure(d, 1.5)
    cell = lambda b: f"{b['margin']*1000:4.0f}  {b['tilt_deg']:4.0f} deg"
    print(f"{label:47s} {setback*1000:6.0f} mm {math.hypot(L, W)*1000/25.4:5.1f} in | {cell(r['ahead'])} {cell(r['diagonal'])} {cell(r['sideways'])} | "
          f"{r['working']['tilt_deg']:8.0f} deg")
print()
print("Same, with 0.5 kg in the gripper:")
for label, L, W, deck, extra in CASES:
    d, setback, cx, cy = design(L, W, deck, extra)
    r = measure(d, 0.5)
    print(f"{label:47s} ahead {r['ahead']['tilt_deg']:3.0f} deg   diagonal {r['diagonal']['tilt_deg']:3.0f} deg   sideways {r['sideways']['tilt_deg']:3.0f} deg")
