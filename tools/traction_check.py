"""Traction, wheel unloading and tip of the LeGrosKiwi 45-degree X-drive.

Run python tools/traction_check.py --help. Axes are x forward, y left and
z normal to the floor. Each case holds a single whole-robot CG fixed.
"""
import argparse
import json
from pathlib import Path

import numpy as np
from robot_model import G


WHEEL_NAMES = ("FL", "FR", "RL", "RR")
PAIR_I, PAIR_J = np.triu_indices(4, 1)


def design_cases(design, prefix):
    """Use the same MuJoCo arm/payload mass and pose routines as check_designs."""
    import mujoco
    import robot_model as R

    model = R.build(design)
    data = mujoco.MjData(model)
    poses = [("travel", 0., "stow", 0., 0.)]
    for payload in (.5, 1.5):
        for yaw in (0., -45., -90.):
            poses.append((f"reach {payload:g}kg yaw{yaw:g}", design["stroke"], "reach", yaw, payload))
    result = []
    for name, lift, pose, yaw, payload in poses:
        R.set_pose(model, data, design, lift, pose, np.radians(yaw))
        balance = R.balance(model, data, design, payload)
        result.append(dict(name=f"{prefix} {name}", mass_kg=balance["mass"], com_m=balance["com"].tolist()))
    return result


class Drive:
    def __init__(self, wheels, radius, missing=None, diagonal_bias=0.):
        self.wheels = np.asarray(wheels, dtype=float)
        self.radius = radius
        signs = np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]])
        if (self.wheels.shape != (4, 2) or np.any(self.wheels[0] <= 0) or
                not np.allclose(self.wheels, signs * self.wheels[0]) or not np.isfinite(radius) or radius <= 0):
            raise ValueError("Expected a centred rectangular footprint ordered FL, FR, RL, RR and a positive wheel radius")
        self.missing = WHEEL_NAMES.index(missing) if missing is not None else None
        # A measured saddle preload adds to one diagonal and subtracts from
        # the other without changing weight or overturning moments.
        self.bias = diagonal_bias * np.prod(signs, axis=1)
        # Each axle is at 45 degrees. Thrust is tangential to the tyre in its
        # wheel plane. Free rollers get zero credit along the axle.
        thrust = np.column_stack((-signs[:, 1], signs[:, 0])) / np.sqrt(2)
        yaw = self.wheels[:, 0] * thrust[:, 1] - self.wheels[:, 1] * thrust[:, 0]
        wrench = np.vstack((thrust.T, yaw))
        self.force_map = np.linalg.pinv(wrench)
        self.null = np.linalg.svd(wrench)[2][-1]
        support = np.vstack((np.ones(4), self.wheels.T))
        self.four = np.linalg.pinv(support)
        self.three = []
        for i in range(4):
            keep = np.arange(4) != i
            mapping = np.zeros((4, 3))
            mapping[keep] = np.linalg.inv(support[:, keep])
            self.three.append(mapping)
        boundary = [i for i in (0, 2, 3, 1) if i != self.missing]
        self.corners = self.wheels[boundary]
        sides = np.roll(self.corners, -1, axis=0) - self.corners
        self.inward = np.column_stack((-sides[:, 1], sides[:, 0])) / np.linalg.norm(sides, axis=1)[:, None]

    def wheel_shares(self, cop):
        """Normal loads divided by total normal load. Negatives mean beyond support."""
        rhs = np.column_stack((np.ones(len(cop)), cop))
        if self.missing is not None:
            return rhs @ self.three[self.missing].T
        shares = rhs @ self.four.T + self.bias
        # For an in-footprint rectangle any negative shares with this diagonal
        # preload lie on one diagonal. Its least loaded wheel separates first.
        lowest = shares.argmin(axis=1)
        unload = shares.min(axis=1) < 0
        for i in range(4):
            rows = unload & (lowest == i)
            if np.any(rows):
                shares[rows] = rhs[rows] @ self.three[i].T
        return shares


class Sweep:
    """Quasistatic translation at constant attitude in floor coordinates."""
    def __init__(self, drive, mass, com, headings):
        self.drive = drive
        self.mass = float(mass)
        self.com = np.asarray(com, dtype=float)
        if (not np.isfinite(self.mass) or self.mass <= 0 or self.com.shape != (3,) or
                not np.isfinite(self.com).all() or self.com[2] <= 0):
            raise ValueError("Expected positive mass, three finite CG coordinates and positive CG height")
        self.headings = np.asarray(headings)
        angles = np.radians(headings)
        self.direction = np.column_stack((np.cos(angles), np.sin(angles)))
        x, y, z = self.com
        # For zero yaw acceleration the net traction must act through the CG in plan.
        yaw = x * self.direction[:, 1] - y * self.direction[:, 0]
        demand = np.column_stack((self.direction, yaw)) @ drive.force_map.T
        # All force solutions are demand*q + t*null. With per-wheel limits,
        # feasibility is the overlap of four intervals in scalar t.
        centres = demand / drive.null
        self.pair_demand = np.abs(centres[:, PAIR_I] - centres[:, PAIR_J])
        self.rest = drive.wheel_shares(self.com[None, :2])[0]
        self.margins = np.sum((self.com[:2] - drive.corners) * drive.inward, axis=1)
        projection = z * self.direction @ drive.inward.T
        self.tip = np.divide(self.margins, projection, out=np.full_like(projection, np.inf),
                             where=projection > 1e-12).min(axis=1).clip(min=0)
        # Ratios q=|a-g_parallel|/g_normal where an equal-spring corner goes
        # through zero. Between these points each reaction is affine in q.
        at_rest = drive.four @ [1., x, y] + drive.bias
        rates = -z * self.direction @ drive.four[:, 1:].T
        # With a large preload the same diagonal can have two negative
        # unrestricted reactions. The lighter corner switches at a tie.
        piv_rest = np.r_[at_rest, at_rest[0] - at_rest[3], at_rest[1] - at_rest[2]]
        piv_rate = np.column_stack((rates, rates[:, 0] - rates[:, 3], rates[:, 1] - rates[:, 2]))
        pivots = np.divide(-piv_rest, piv_rate, out=np.zeros_like(piv_rate), where=np.abs(piv_rate) > 1e-12)
        self.pivots = np.sort(np.clip(pivots, 0., self.tip[:, None]), axis=1)
        self.unload = (np.divide(at_rest, -rates, out=np.full_like(rates, np.inf), where=rates < -1e-12)
                       .min(axis=1).clip(min=0))
        if drive.missing is not None or self.rest.min() <= 1e-10:
            self.unload[:] = 0.

    def shares(self, q):
        cop = self.com[:2] - self.com[2] * self.direction * np.asarray(q).reshape(-1, 1)
        return self.drive.wheel_shares(cop)

    def required_mu(self, q):
        n = self.shares(q)
        half_width = np.maximum(n, 0.) / np.abs(self.drive.null)
        pair_width = half_width[:, PAIR_I] + half_width[:, PAIR_J]
        force = self.pair_demand * q
        ratios = np.divide(force, pair_width, out=np.zeros_like(force), where=pair_width > 1e-12)
        ratios[(pair_width <= 1e-12) & (force > 1e-12)] = np.inf
        return np.where(n.min(axis=1) >= -1e-10, ratios.max(axis=1), np.inf)

    def capacity(self, mu, normal_g, wheel_torque):
        """First friction, wheel-torque or support boundary in each heading."""
        cap = wheel_torque / (self.drive.radius * self.mass * normal_g)

        def feasible(q):
            shares = self.shares(q)
            half = np.minimum(mu * np.maximum(shares, 0.), cap) / np.abs(self.drive.null)
            ok = (self.pair_demand * q[:, None] <= half[:, PAIR_I] + half[:, PAIR_J] + 1e-12)
            return ok.all(axis=1) & (shares.min(axis=1) >= -1e-10)

        lo = np.zeros(len(self.direction))
        hi = self.tip.copy()
        active = np.ones(len(lo), dtype=bool)
        # Each piece has a convex feasible interval. Check knots in order so
        # a possible later recovery on three wheels cannot hide the first loss.
        knots = [self.tip] if self.drive.missing is not None else [*self.pivots.T, self.tip]
        for stop in knots:
            ok = feasible(stop)
            hi = np.where(active & ~ok, stop, hi)
            lo = np.where(active & ok, stop, lo)
            active &= ok
        for _ in range(30):
            mid = (hi + lo) / 2
            ok = feasible(mid)
            lo = np.where(ok, mid, lo)
            hi = np.where(ok, hi, mid)
        return lo


def report(case, drive, args):
    com = np.array(case["com_m"], dtype=float)
    moved_mass, shift = args.shift_mass_y
    if moved_mass > case["mass_kg"]:
        raise ValueError("translated mass exceeds total mass")
    if moved_mass:
        com[1] += moved_mass * shift / case["mass_kg"]
    s = Sweep(drive, case["mass_kg"], com, np.arange(0., 360., args.heading_step))
    print(f"\n{case['name']} | {s.mass:.2f} kg | CG xyz mm " + np.array2string(s.com * 1000, precision=1))
    margin = s.margins.min()
    print(f"static support-edge margin {margin*1000:.1f} mm")
    if margin <= 0:
        print("CG on or outside support boundary at rest")
        return
    print("level static loads FL FR RL RR (N): " + np.array2string(s.rest * s.mass * G, precision=1))
    print(f"level first corner unloaded {G*s.unload.min():.2f} m/s^2; "
          f"ideal tip {G*s.tip.min():.2f} m/s^2 ({np.degrees(np.arctan(margin/s.com[2])):.1f} deg)")
    for grade in args.grade:
        angle = np.radians(grade)
        gn, uphill = G * np.cos(angle), G * np.sin(angle)
        for a in args.accel:
            q = (a + uphill) / gn
            mu = s.required_mu(q)
            n = s.shares(q) * s.mass * gn
            i = mu.argmax()
            label = "outside support" if not np.isfinite(mu[i]) else f"mu >= {mu[i]:.3f} at {s.headings[i]:g} deg"
            load_range = "" if n.min() < -1e-7 else f"; corner load range {max(0., n.min()):.1f} to {n.max():.1f} N"
            print(f"  {grade:g} deg, a={a:g}: {label}{load_range}")
        for mu in args.mu:
            envelope = gn * s.capacity(mu, gn, args.wheel_torque) - uphill
            i = envelope.argmin()
            print(f"  {grade:g} deg, mu={mu:g}: {envelope[i]:.2f} m/s^2 at {s.headings[i]:g} deg")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, help='JSON list of {name, mass_kg, com_m} or object with cases, wheels_m and wheel_radius_m')
    p.add_argument("--grade", type=float, nargs="+", default=[0., 3.], help="degrees, uphill acceleration or braking downhill")
    p.add_argument("--accel", type=float, nargs="+", default=[0., .5, 1.], help="target m/s^2")
    p.add_argument("--mu", type=float, nargs="+", default=[.15, .30, .50], help="assumed along-wheel traction coefficients")
    p.add_argument("--wheel-torque", type=float, default=np.inf, help="available N m per wheel for acceleration or braking")
    p.add_argument("--heading-step", type=float, default=1., help="drive-force yaw sampling step in deg")
    p.add_argument("--missing", choices=WHEEL_NAMES, help="force one corner clear of the floor")
    p.add_argument("--diagonal-bias", type=float, default=0., help="fraction of total normal load added to EACH FL/RR corner and subtracted from EACH FR/RL, before unloading")
    p.add_argument("--shift-mass-y", nargs=2, type=float, metavar=("KG", "METRES"), default=(0., 0.),
                   help="translate an existing mass sideways, positive left, relative to the input assembly")
    p.add_argument("--case", help="only report case names containing this text (case-insensitive)")
    args = p.parse_args()
    if (any(not np.isfinite(v) or v < 0 for v in args.accel + args.mu + args.grade) or
            max(args.grade) >= 90 or not 0 < args.heading_step <= 45 or
            np.isnan(args.wheel_torque) or args.wheel_torque < 0 or not np.isfinite(args.diagonal_bias) or
            not np.isfinite(args.shift_mass_y).all() or args.shift_mass_y[0] < 0):
        p.error("use finite nonnegative acceleration, mu and grade, grade < 90, heading step in (0,45], nonnegative torque and finite preload")
    raw = json.loads(args.input.read_text(encoding="utf-8-sig")) if args.input else {}
    inputs = {"cases": raw} if isinstance(raw, list) else raw
    if "wheels_m" in inputs:
        wheels, radius = inputs["wheels_m"], inputs["wheel_radius_m"]
    else:
        from designs import C
        wheels, radius = C["wheels"], C["wheel_radius"]
    if args.input:
        cases = inputs["cases"]
    else:
        cases = design_cases(C, "design C")
    if args.case:
        cases = [case for case in cases if args.case.casefold() in case["name"].casefold()]
        if not cases:
            p.error("no matching case names")
    drive = Drive(wheels, radius, args.missing, args.diagonal_bias)
    print(f"centres FL FR RL RR (m) {wheels}; radius {radius:g} m; wheel torque {args.wheel_torque:g} Nm; "
          f"diagonal preload fraction {args.diagonal_bias:g}; translated {args.shift_mass_y[0]:g} kg by {args.shift_mass_y[1]:g} m in y")
    print("Headings are ground-force directions: 0 forward, 90 left. Required mu excludes motor limits.")
    for case in cases:
        report(case, drive, args)


if __name__ == "__main__":
    main()
