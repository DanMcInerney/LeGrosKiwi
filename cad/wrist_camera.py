"""Seeed UVC32 wrist assembly registered to the DM end_link tooling datum.

Run in the project environment after tools/fetch_vendor.sh --pinned. The
registration checks compare the actual RS and DM gripper meshes. Transforms
returned by camera_visuals use metres, except for the source-mesh scale.
"""
import json
from pathlib import Path
import xml.etree.ElementTree as ET

import numpy as np
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
import trimesh

ROOT = Path(__file__).resolve().parents[1]
ARM = ROOT / "vendor/reBotArm_control_py/urdf"
SOURCE = ROOT / "vendor/reBot-DevArm/Rebot_Arm_description/Camera"
URDF = SOURCE / "urdf/uvc32.urdf"
COLORS = {"bracket":"#aab6b6", "board":"#29654d", "lens":"#22272a", "glass":"#2b4658"}


def origin(element):
    tf = np.eye(4)
    if element is not None:
        tf[:3, :3] = Rotation.from_euler("xyz", np.fromstring(element.get("rpy", "0 0 0"), sep=" ")).as_matrix()
        tf[:3, 3] = np.fromstring(element.get("xyz", "0 0 0"), sep=" ")
    return tf


def assembly():
    robot = ET.parse(URDF).getroot()
    # The identical rigid gripper interfaces are verified by registration().
    frames = {"gripper_end":np.eye(4)}
    for joint in robot.findall("joint"):
        if joint.get("type") != "fixed":
            raise ValueError("The UVC32 assembly must be rigid relative to the DM gripper")
        frames[joint.find("child").get("link")] = frames[joint.find("parent").get("link")] @ origin(joint.find("origin"))
    return robot, frames


def camera_visuals():
    """Return named mesh files and mesh-to-DM-end_link matrices (source STL to metres)."""
    robot, frames = assembly()
    result = []
    for link in robot.findall("link"):
        for visual in link.findall("visual"):
            geo = visual.find("geometry/mesh")
            file = (URDF.parent / geo.get("filename")).resolve(strict=True)
            name = "bracket" if link.get("name")=="camera_mount_link" else file.stem
            tf = frames[link.get("name")] @ origin(visual.find("origin"))
            tf[:3,:3] *= np.fromstring(geo.get("scale"), sep=" ")
            result.append(dict(name="wrist_camera_"+name, file=str(file), transform=tf,
                               finish="wrist_camera_"+name, colour=COLORS[name]))
    if len(result) != 4:
        raise ValueError("Expected the UVC32 bracket, board, lens and glass")
    return result


def camera_meshes_mm():
    """Four meshes indexed by name in the DM end_link frame, millimetres."""
    result = {}
    for row in camera_visuals():
        mesh = trimesh.load_mesh(row["file"], process=False)
        mesh.apply_transform(row["transform"])
        mesh.apply_scale(1000)
        result[row["name"]] = mesh
    return result


def camera_optical_frame_mm():
    """Unscaled nominal optical-to-DM-end_link transform with translation in mm."""
    _, frames = assembly()
    tf = frames["camera_color_optical_frame"].copy()
    tf[:3, 3] *= 1000
    return tf


def gripper_vertices(variant, link_name, visuals):
    source = ARM / variant / "urdf" / f"ReBot_Arm_{variant}.urdf"
    root = ET.parse(source).getroot()
    points = []
    for visual in root.findall(f"./link[@name='{link_name}']/visual"):
        shape = visual.find("geometry/mesh")
        path = source.parent / shape.get("filename")
        if path.stem not in visuals:
            continue
        mesh = trimesh.load_mesh(path, process=False)
        mesh.apply_scale(np.fromstring(shape.get("scale", "1 1 1"), sep=" "))
        mesh.apply_transform(origin(visual.find("origin")))
        points.append(mesh.vertices)
    if len(points) != len(visuals):
        raise ValueError(f"Cannot find all pinned {variant} registration surfaces")
    return 1000 * np.unique(np.vstack(points).round(8), axis=0)


def registration():
    rs = gripper_vertices("RS", "gripper_end", {"cnc7","pla7_green"})
    dm = gripper_vertices("DM", "end_link", {"colored_gripper_base_metal",
        "colored_gripper_base_hardware_black","colored_gripper_base_seeed_yellow"})
    distance, index = cKDTree(rs).query(dm)
    matches = distance <= .005
    if matches.sum() < 1500 or np.any(np.ptp(dm[matches], axis=0) < [29,180,65]):
        raise ValueError("RS and DM gripper tooling datums no longer agree in three axes")
    result = dict(source_revision="9b530bbfd3150d4383e1dadb7fce864c2f64c638",
                  arm_revision="131dcf2c252802be54903e3f14c3222e16ce4125",
                  rs_gripper_end_to_dm_end_link=np.eye(4).tolist(),
                  unique_dm_matches=int(matches.sum()), unique_matched_rs_vertices=int(np.unique(index[matches]).size),
                  maximum_accepted_distance_mm=.005, matched_span_mm=np.ptp(dm[matches], axis=0).round(5).tolist(),
                  optical_to_end_link_mm=camera_optical_frame_mm().round(7).tolist(), meshes={})
    for name, mesh in camera_meshes_mm().items():
        result["meshes"][name] = dict(bounds_mm=mesh.bounds.round(4).tolist(), facets=len(mesh.faces))
    return result


if __name__ == "__main__":
    result = registration()
    (ROOT/"docs/footprint/wrist.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(f"{result['unique_dm_matches']} matched DM gripper vertices. Four registered wrist camera meshes.")
