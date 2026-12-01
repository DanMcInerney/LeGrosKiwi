"""Build the selected side-lift rendering scene from the actual posed STEP."""
import json
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from build123d import Plane, Polygon, Pos, extrude, import_step

from render_consumer_lift import DATA, ROOT, arm_meshes, detailed_base, models

OUT = ROOT / "docs/footprint"
SELECTED = ROOT / "cad/out/24x22"


def strap_at_eyes(bounds):
    """Route 25 mm webbing from the two selected strap eyes over the pack case."""
    bottom, top = bounds["battery"]
    pack_origin = (bottom + top) / 2
    pack_origin[2] = bottom[2]
    # The studio detail batch uses the guide frame, whose z=0 is the wheel axle.
    origin = np.array([models.P.BATT_CX, 0, models.P.DECK_TOP - models.P.AXLE_Z])
    eyes = sorted(((lo+hi)/2 - pack_origin + origin for lo,hi in
                   [bounds["strap_loop_0"], bounds["strap_loop_1"]]), key=lambda point: point[1])
    left, right = eyes
    if abs(left[0]-right[0]) > .01:
        raise ValueError("The strap eyes are misaligned along the deck")
    half_width = (top[1]-bottom[1])/2
    height = origin[2] + top[2] - bottom[2]
    profile = [(left[1],left[2]), (-half_width-1,height), (half_width+1,height),
               (right[1],right[2]), (right[1]+2,right[2]), (half_width+3,height+2),
               (-half_width-3,height+2), (left[1]-2,left[2])]
    web = extrude(Plane.YZ * Polygon(*profile, align=None), amount=25, dir=(1,0,0))
    return [(Pos(left[0]-12.5, 0, 0)*web, "#222222")]


def scene(work, raised=False):
    source = SELECTED / ("assembly-raised.step" if raised else "assembly-lowered.step")
    baseline = json.loads((DATA / "geometry.json").read_text())
    original = {row["label"]:row for row in baseline["parts"]}
    design = next(row for row in json.loads((OUT/"fit.json").read_text())["candidates"] if row["id"]=="24x22")
    mount = design["transforms_by_label"]["seeed_base_plate"]
    shift = np.array([mount[k] for k in ("dx","dy","dz")])
    origin = np.array(baseline["arm_origin_mm"]) + shift
    if raised:
        origin[2] += baseline["stroke_mm"]
    rows, data, bounds = [], {}, {}
    for part in import_step(source).children:
        name = "deck" if part.label == "concept_deck" else part.label
        bb = part.bounding_box()
        bounds[name] = (np.array(list(bb.min)),np.array(list(bb.max)))
        ref = original.get(name, {})
        finish = ("#334146" if name=="overview_camera" else "#96aeb4" if name.startswith("overview_")
                  else "#9caaac" if name.startswith("upper_tray") else "#b59164")
        rows.append(dict(label=name, group=ref.get("group","retained"),
                         color=ref.get("color",finish),
                         min_mm=list(bb.min), max_mm=list(bb.max)))
        vertices, triangles = part.tessellate(.25,.15)
        data[name+"__vertices"] = np.array([list(v) for v in vertices],np.float32)
        data[name+"__faces"] = np.array(triangles,np.int32)
    # Each STEP is already in its final pose, including the chain loop and switch rollers.
    (work/"geometry.json").write_text(json.dumps(dict(arm_origin_mm=origin.tolist(),stroke_mm=0,parts=rows)))
    np.savez_compressed(work/"geometry.npz", **data)
    detailed_base(work/"details.npz", pod_at=models.pod_location, strap=strap_at_eyes(bounds))
    return dict(cad=str(work), out=str(work), guide_battery_origin=[
        models.P.BATT_CX,0,models.P.DECK_TOP], preview=False), origin/1000


def render(work, config):
    executable = os.environ.get("BLENDER") or shutil.which("blender")
    if not executable:
        raise SystemExit("Set BLENDER to the Blender executable.")
    (work/"config.json").write_text(json.dumps(config))
    subprocess.run([executable,"-b","--python-exit-code","1","-P",
                    str(ROOT/"tools/consumer_lift_blender.py"),"--",str(work)],check=True)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("--pose", choices=["home","transport","both"], default="both")
    pose = args.parse_args().pose
    with tempfile.TemporaryDirectory(prefix="kiwi_compact_", dir=OUT) as temp:
        work = Path(temp)
        config, _ = scene(work)
        config["views"] = ["folded-at-dock"]
        if pose in ("home", "both"):
            config["arm"] = arm_meshes(include_wrist=True)
            render(work, config)
            (work/"folded-at-dock.png").replace(OUT/"compact-folded.png")
        if pose in ("transport", "both"):
            park = json.loads((OUT/"motion.json").read_text())["poses"]["transport"]
            if park["h_mm"] != 300:
                raise ValueError("The transport render expects the fully lowered assembly")
            config["arm"] = arm_meshes(include_wrist=True, low_pose=np.deg2rad(park["q_deg"]))
            render(work, config)
            (work/"folded-at-dock.png").replace(OUT/"transport.png")


if __name__ == "__main__":
    main()
