"""Measure undeformed roller contact against a plane from the Nexus 14085 STEP."""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from build123d import Axis, Box, Pos, import_step


def measure(archive):
    with ZipFile(archive) as z, TemporaryDirectory() as tmp:
        raw = z.read("14085.STEP")
        path = Path(tmp, "wheel.step")
        path.write_bytes(raw)
        wheel = import_step(path)
    # Pick out the rubber solids in the manufacturer's local frame (axle = Z).
    rollers = [s for s in wheel.solids() if 4080 < s.volume < 4082]
    if len(rollers) != 28:
        raise ValueError("Expected the 28 identical rubber rollers in the 14085 STEP")
    centers = np.array([list(s.center()) for s in rollers])
    # One period for both alternating rows. Positive wheel-local Y is down.
    ground = Pos(0, 95, 0) * Box(200, 10, 80)
    phases = np.linspace(0, 360 / 14, 361)
    points = []
    for phase in phases:
        plane = ground.rotate(Axis.Z, -phase)
        c, s = np.cos(np.radians(phase)), np.sin(np.radians(phase))
        # The leading rollers have centres only 12.86 degrees apart. Each
        # individual STEP solid gives one minimum distance (two rows can tie).
        nearby = np.flatnonzero(centers[:, 0]*s + centers[:, 1]*c > 60)
        hits = [rollers[i].distance_to_with_closest_points(plane) for i in nearby]
        nearest = min(hit[0] for hit in hits)
        for dist, p, _ in hits:
            if dist < nearest + 1e-7:
                points.append([c*p.X-s*p.Y, s*p.X+c*p.Y, p.Z])
    tangential, radius, axial = np.array(points).T
    # Chassis X or Y at a 45-degree axle: (axial +/- tangential)/sqrt(2).
    shift = (np.abs(axial) + np.abs(tangential)) / np.sqrt(2)
    return dict(source="https://www.nexusrobot.com/wp-content/uploads/2016/08/14085.zip",
                step_sha256=hashlib.sha256(raw).hexdigest(), rollers=len(rollers),
                phase_step_deg=phases[1], phase_extent_deg=phases[-1],
                radial_mm=[min(radius), max(radius)], axial_mm=[min(axial), max(axial)],
                tangential_mm=[min(tangential), max(tangential)],
                max_single_chassis_axis_shift_mm=max(shift))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("zip", type=Path)
    p.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1]/"docs/footprint/roller.json")
    args = p.parse_args()
    result = measure(args.zip)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(args.out)
