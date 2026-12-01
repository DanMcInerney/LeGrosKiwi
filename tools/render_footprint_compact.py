"""Render the folded 24 × 22 concept STEP, guide wheel hardware and Seeed arm."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from build123d import import_step

from render_consumer_lift import DATA, ROOT, arm_meshes, detailed_base, models


def main():
    out = ROOT / "docs/footprint"
    design = next(r for r in json.loads((out / "fit.json").read_text())["candidates"] if r["id"]=="24x22")
    baseline = json.loads((DATA / "geometry.json").read_text())
    original = {r["label"]:r for r in baseline["parts"]}
    mount = design["transforms_by_label"]["seeed_base_plate"]
    origin = np.array(baseline["arm_origin_mm"]) + [mount[k] for k in ("dx","dy","dz")]
    assembly = import_step(out / "concept-24x22.step")
    executable = os.environ.get("BLENDER") or shutil.which("blender")
    if not executable:
        raise SystemExit("Set BLENDER to the Blender executable.")
    with tempfile.TemporaryDirectory(dir=out) as temp:
        work = Path(temp)
        rows, data = [], {}
        for part in assembly.children:
            name = "deck" if part.label == "concept_deck" else part.label
            bb = part.bounding_box()
            source = original.get(name, {})
            rows.append(dict(label=name, group=source.get("group","retained"),
                             color=source.get("color","#9caaac" if name.startswith("upper_tray") else "#b59164"),
                             min_mm=list(bb.min), max_mm=list(bb.max)))
            vertices, triangles = part.tessellate(.25,.15)
            data[name+"__vertices"] = np.array([list(v) for v in vertices],np.float32)
            data[name+"__faces"] = np.array(triangles,np.int32)
        (work/"geometry.json").write_text(json.dumps(dict(arm_origin_mm=origin.tolist(),stroke_mm=600,parts=rows)))
        np.savez_compressed(work/"geometry.npz", **data)
        detailed_base(work/"details.npz")
        with np.load(work/"details.npz") as original_meshes:
            ref = {k:original_meshes[k] for k in original_meshes}
        # The detailed bolt/wheel meshes are batched by material across modules.
        # Each module lies in its own quadrant, including its pod nuts and washers.
        for key, verts in ref.items():
            if key.startswith("wheel") and key.endswith("_v"):
                for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
                    mask=(sx*verts[:,0]>0) & (sy*verts[:,1]>0)
                    shift=design["transforms_by_label"][f"wheel_{i}"]
                    verts[mask]+=np.array([shift[k] for k in ("dx","dy","dz")])
        np.savez_compressed(work/"details.npz",**ref)
        config=dict(cad=str(work),out=str(work),arm=arm_meshes(), guide_battery_origin=[
            models.P.BATT_CX,0,models.P.DECK_TOP],views=["folded-at-dock"],preview=False)
        (work/"config.json").write_text(json.dumps(config))
        subprocess.run([executable,"-b","--python-exit-code","1","-P",
                        str(ROOT/"tools/consumer_lift_blender.py"),"--",str(work)],check=True)
        (work/"folded-at-dock.png").replace(out/"compact-folded.png")


if __name__ == "__main__":
    main()
