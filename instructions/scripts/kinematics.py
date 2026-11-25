"""Wheel maths for the LeGrosKiwi base: four omni wheels at 45 degrees.

Geometry from cad/params.py (checked by tests/test_scripts.py):
  wheel contact points 237.5 mm fore/aft and either side of the centre,
  so each wheel is 335.9 mm from the centre; wheel radius 76 mm.
Wheel i sits at angle THETA[i] from the robot's forward axis, counter-
clockwise seen from above, and its axle points straight out along that angle:
  i = 0 front-left 45, 1 rear-left 135, 2 rear-right 225, 3 front-right 315.
Motor CAN IDs are i + 1.

Sign convention for a wheel's spin: positive means counter-clockwise when you
look at the wheel's outer face from outside the robot (right-hand rule about
the axle pointing outward).

The robot's speed is (forward m/s, leftward m/s, turn rad/s with
counter-clockwise from above positive). BUILD.md gives the wheel's rim speed
along its rolling direction as -sin(theta)*forward + cos(theta)*left +
R*turn; the spin that produces it is minus that divided by the wheel radius.
"""
from __future__ import annotations

import math

WHEEL_RADIUS_M = 0.076
WHEEL_CONTACT_M = 0.2374834        # params.WHEEL_X = params.WHEEL_Y
WHEEL_DIST_M = WHEEL_CONTACT_M * math.sqrt(2)
THETA_DEG = (45.0, 135.0, 225.0, 315.0)
NAMES = ("front-left", "rear-left", "rear-right", "front-right")
IDS = (1, 2, 3, 4)


def wheel_spins(forward: float, left: float, turn: float) -> list[float]:
    """Spin of each wheel in rad/s (positive = counter-clockwise seen from
    outside), for a base speed of forward and left (m/s) and turn (rad/s)."""
    out = []
    for th in THETA_DEG:
        t = math.radians(th)
        rim = -math.sin(t) * forward + math.cos(t) * left + WHEEL_DIST_M * turn
        out.append(-rim / WHEEL_RADIUS_M)
    return out


def scale_to_cap(spins: list[float], cap: float) -> list[float]:
    """Scale all four spins down together, keeping the direction of travel,
    so that none is faster than cap (rad/s)."""
    worst = max(abs(s) for s in spins)
    if worst <= cap:
        return list(spins)
    return [s * cap / worst for s in spins]


def motor_commands(spins: list[float], positive_turns: str) -> list[float]:
    """Motor velocity commands from wheel spins. positive_turns is what you
    saw in stage 1: 'ccw' if a positive command turned the motor's output
    disc counter-clockwise as you looked at the disc, 'cw' if clockwise.
    In the wheel module the output disc faces out, towards the wheel, so
    looking at the disc is looking from outside the robot."""
    if positive_turns == "ccw":
        return list(spins)
    if positive_turns == "cw":
        return [-s for s in spins]
    raise ValueError(f"positive_turns must be 'ccw' or 'cw', not {positive_turns!r}")
