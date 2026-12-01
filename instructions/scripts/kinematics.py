"""Wheel maths for the LeGrosKiwi base: four omni wheels at 45 degrees.

On the 24 × 22 in deck the nominal wheel centres are ±233.806 mm fore/aft
and ±208.406 mm laterally. The Nexus 14085 centre plane lies 14 mm from
the flange seating face. Axles point outward at fixed diagonal headings, in
front-left, rear-left, rear-right, front-right order. Wheel radius is 76 mm.
Motor CAN IDs are i + 1.

Sign convention for a wheel's spin: positive means counter-clockwise when you
look at the wheel's outer face from outside the robot (right-hand rule about
the axle pointing outward).

The robot's speed is (forward m/s, leftward m/s, turn rad/s with
counter-clockwise from above positive). Project each contact's rigid-body velocity onto its rolling direction
(-sin(theta), cos(theta)). Divide by minus the wheel radius for spin."""
from __future__ import annotations

import math

WHEEL_RADIUS_M = 0.076
# Drawing-based starting calibration. The engaged roller changes with wheel phase.
HALF_LENGTH_M = 0.233806479
HALF_WIDTH_M = 0.208406479
YAW_LEVER_M = (HALF_LENGTH_M + HALF_WIDTH_M) / math.sqrt(2)
THETA_DEG = (45.0, 135.0, 225.0, 315.0)
NAMES = ("front-left", "rear-left", "rear-right", "front-right")
IDS = (1, 2, 3, 4)


def wheel_spins(forward: float, left: float, turn: float) -> list[float]:
    """Spin of each wheel in rad/s (positive = counter-clockwise seen from
    outside), for a base speed of forward and left (m/s) and turn (rad/s)."""
    out = []
    for th in THETA_DEG:
        t = math.radians(th)
        rim = -math.sin(t) * forward + math.cos(t) * left + YAW_LEVER_M * turn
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
