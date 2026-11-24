"""Test both designs: can the arm reach the floor and the counter, and does
the robot stay upright while it does?

Run:  uv run python tools/check_designs.py [--pictures docs/img]
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_model as R            # sets the graphics backend before mujoco loads
import arm_reach
import mujoco
import numpy as np
from designs import DESIGNS


def mm(v):
    return "none" if v is None else f"{v[0]*1000:.0f} to {v[1]*1000:.0f} mm"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures", metavar="DIR")
    args = ap.parse_args()
    if args.pictures:
        os.makedirs(args.pictures, exist_ok=True)

    for key, d in DESIGNS.items():
        arm = d["arm"]
        rated = arm_reach.ARMS[arm]["payload"]
        lo, hi = d["arm_base_min"], d["arm_base_min"] + d["stroke"]
        print(f"\n===== Design {key}: {d['name']}")
        print(f"arm base travels {lo*1000:.0f} to {hi*1000:.0f} mm above the floor")

        # Reach, in mm ahead of the robot's front edge.
        s = arm_reach.sweep(arm)
        kw = dict(setback=d["arm_setback"], deck_top=d["deck_top"])
        print("reach ahead of the front edge (brief = 60% of peak torque, sustained = rated torque):")
        for label, H, task in (("floor, grip down, lift down", lo, "floor"),
                               ("counter, grip down, lift up", hi, "counter_top"),
                               ("counter, grip level, lift up", hi, "counter_side")):
            cells = []
            for pay in (0.5, rated):
                for name, level, frac in (("brief", "peak", 0.6), ("sustained", "rated", 1.0)):
                    r = arm_reach.analyse(s, arm, H, payload=pay, level=level, frac=frac, **kw)[task]
                    cells.append(f"{pay} kg {name}: {mm(r)}")
            print(f"  {label:30s} " + " | ".join(cells))
        # Lowest and highest arm-base heights that still do each job with 0.5 kg.
        hs = np.arange(0.10, 1.2001, 0.01)
        ok_floor = [h for h in hs if (r := arm_reach.analyse(s, arm, h, payload=0.5, level="peak", frac=0.6, **kw)["floor"]) and r[1] - r[0] > 0.15]
        ok_top = [h for h in hs if (r := arm_reach.analyse(s, arm, h, payload=0.5, level="peak", frac=0.6, **kw)["counter_top"]) and r[1] > 0.30]
        print(f"  floor pick works with the arm base at or below {max(ok_floor)*1000:.0f} mm; "
              f"top-down counter work 300 mm deep needs it at or above {min(ok_top)*1000:.0f} mm")

        # Balance.
        m = R.build(d)
        data = mujoco.MjData(m)
        print("balance (margin = centre of mass to the nearest wheel line):")
        cases = (("driving, lift down, arm stowed", 0.0, "stow", np.pi / 2, 0.0),
                 ("driving, lift up, arm stowed", d["stroke"], "stow", np.pi / 2, 0.0),
                 ("floor pick ahead, 0.5 kg", 0.0, "floor", 0.0, 0.5),
                 (f"full stretch ahead, lift up, {rated} kg", d["stroke"], "reach", 0.0, rated),
                 (f"full stretch sideways, lift up, {rated} kg", d["stroke"], "reach", np.pi / 2, rated))
        for label, lift, pose, yaw, pay in cases:
            R.set_pose(m, data, d, lift, pose, yaw)
            b = R.balance(m, data, d, pay)
            print(f"  {label:42s} mass {b['mass']:.1f} kg  centre of mass at x {b['com'][0]*1000:4.0f}, height {b['com'][2]*1000:.0f} mm"
                  f"  margin {b['margin']*1000:.0f} mm ({b['worst']})  tips at {b['tilt_deg']:.0f} deg tilt or {b['brake_g']:.2f} g")

        if args.pictures:
            shots = (("stowed", None, 0.0, "stow", np.pi / 2, dict()),
                     ("floor", None, 0.0, "floor", 0.0, dict()),
                     ("counter", "counter", d["stroke"], "counter", 0.0, dict(azimuth=-70, distance=3.1)),
                     ("docked", "dock", 0.0, "stow", np.pi / 2, dict(azimuth=-125, lookat=(-0.2, 0, 0.4))))
            for name, scene, lift, pose, yaw, cam in shots:
                ms = R.build(d, scene)
                ds = mujoco.MjData(ms)
                R.set_pose(ms, ds, d, lift, pose, yaw)
                path = os.path.join(args.pictures, f"design_{key}_{name}.png")
                R.render(ms, ds, path, **cam)
            print("pictures written to", args.pictures)


if __name__ == "__main__":
    main()
