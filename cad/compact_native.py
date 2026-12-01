"""Build the 24 × 22 parked, home and raised FreeCAD documents with the pinned Seeed wrist kit."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from trimesh.visual.color import hex_to_rgba

from compact import F
from consumer_lift_export import COUNTER_Q_DEG, HOME_Q_DEG, arm_frames, arm_visuals
import wrist_camera as wrist


def wrist_sidecar(path, q_deg, origin, meshes, revision):
    _, frames = arm_frames(q_deg)
    wrist_pose = frames["end_link"].copy()
    wrist_pose[:3, 3] = wrist_pose[:3, 3] * 1000 + origin
    source = json.loads((wrist.SOURCE / "source.json").read_text(encoding="utf-8"))
    bracket_record = next(asset for asset in source["assets"] if asset["file"].endswith("/UVC32_mount.step"))
    source_step = wrist.SOURCE / bracket_record["file"]
    # Seeed's diagram aligns the bracket STL to the clamp centre on the source STEP drawing.
    clamp = np.eye(4)
    clamp[:3, 3] = -np.asarray(source["uvc32"]["cad_clamp_center_mm"])
    _, camera_frames = wrist.assembly()
    mount = camera_frames["camera_mount_link"].copy()
    mount[:3, 3] *= 1000
    data = dict(bracket_step=str(source_step), bracket_sha256=bracket_record["sha256"],
                bracket_to_world_mm=(wrist_pose @ mount @ clamp).tolist(),
                bracket_color=(hex_to_rgba(wrist.COLORS["bracket"])[:3] / 255).tolist(),
                optical_to_world_mm=(wrist_pose @ wrist.camera_optical_frame_mm()).round(7).tolist(),
                source_url=f"https://github.com/Seeed-Projects/reBot-DevArm/tree/{revision}/Rebot_Arm_description/Camera")
    arrays = {}
    for name, local in meshes.items():
        mesh = local.copy().apply_transform(wrist_pose)
        if name == "wrist_camera_bracket":
            data["posed_bracket_mesh_bounds_mm"] = mesh.bounds.tolist()
        else:
            arrays[name + "__vertices"] = mesh.vertices.astype("float32")
            arrays[name + "__faces"] = mesh.faces.astype("int32")
            arrays[name + "__color"] = hex_to_rgba(wrist.COLORS[name.removeprefix("wrist_camera_")])[:3]
    np.savez_compressed(path, metadata=json.dumps(data), **arrays)


def parked_arm_reference(path, q_deg):
    arrays = {}
    for name, mesh, color in arm_visuals(False, q_deg):
        arrays[name + "__vertices"] = mesh.vertices.astype("float32")
        arrays[name + "__faces"] = mesh.faces.astype("int32")
        arrays[name + "__color"] = hex_to_rgba(color)[:3]
    np.savez_compressed(path, **arrays)


def build(freecad_python, transport):
    registration = wrist.registration()
    with (F.OUT / "wrist.json").open(encoding="utf-8") as src:
        if registration != json.load(src):
            raise ValueError("Wrist source differs from the pinned registration")
    meshes = wrist.camera_meshes_mm()
    layout = F.selected_layout()
    shift = layout["transforms_by_label"]["seeed_base_plate"]
    base = np.asarray(json.loads((F.CAD / "geometry.json").read_text())["arm_origin_mm"])
    offset = np.asarray([shift["dx"], shift["dy"], shift["dz"]])
    if transport["h_mm"] != base[2] + offset[2]:
        raise ValueError("The transport pose must use the lowered carriage")
    poses = {"parked": transport["q_deg"], "folded": HOME_Q_DEG, "raised": COUNTER_Q_DEG}
    validation = {}
    with TemporaryDirectory(dir=F.SELECTED) as temporary:
        work = Path(temporary)
        for pose, q_deg in poses.items():
            high = pose == "raised"
            sidecar = work / f"wrist-{pose}.npz"
            origin = base + offset + np.array([0, 0, 600 if high else 0])
            wrist_sidecar(sidecar, q_deg, origin, meshes, registration["source_revision"])
            step = F.SELECTED / ("assembly-raised.step" if high else "assembly-lowered.step")
            report = work / f"native-{pose}.json"
            if pose == "parked":
                arm = work / "arm-parked.npz"
                parked_arm_reference(arm, q_deg)
            else:
                arm = F.CAD / f"robot-{pose}.FCStd"
            subprocess.run([freecad_python, Path(__file__).with_name("freecad_export.py"), step,
                            "--manifest", F.CAD / "geometry.json", "--arm-reference", arm,
                            "--arm-offset-mm", *map(str, offset), "--wrist-camera", sidecar,
                            "--report", report, "--output", F.SELECTED / f"robot-{pose}.FCStd"], check=True)
            validation[pose] = json.loads(report.read_text(encoding="utf-8"))
            validation[pose]["arm_joint_degrees"] = list(q_deg)
            validation[pose]["mount_xyz_mm"] = origin.tolist()
            validation[pose]["mechanical_source_sha256"] = hashlib.sha256(step.read_bytes()).hexdigest()
            if pose == "parked":
                for field in ("length_mm", "width_mm", "centered_turn_diameter_mm"):
                    if abs(validation[pose]["envelope"][field] - transport["envelope"][field]) > .1:
                        raise ValueError(f"Native parked {field} differs from the independently checked motion model")
    (F.SELECTED / "native-validation.json").write_text(json.dumps(validation, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("freecad_python", type=Path, help="FreeCAD's bundled Python executable")
    args = parser.parse_args()
    motion = json.loads((F.OUT / "motion.json").read_text(encoding="utf-8"))
    build(args.freecad_python, motion["poses"]["transport"])
