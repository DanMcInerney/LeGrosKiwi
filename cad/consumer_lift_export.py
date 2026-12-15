"""Exports for the 24M side-lift variant; coordinates are chassis millimetres."""
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import numpy as np
import trimesh
from build123d import CenterOf, Color, Compound, Pos, export_step, import_step
from scipy.spatial.transform import Rotation


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "out" / "consumer-lift"
BASE_BLOB = "60966c1a2e4ba93f58318d7ba2a20fef69fd1438"
BASE_PATH = "hardware/reBot_B601_DM/3D_Printed_Parts/01_BASE_Plate.step"
URDF = ROOT / "vendor/reBotArm_control_py/urdf/DM/urdf/ReBot_Arm_DM.urdf"
COLORS = dict(al="#b1c0c5", steel="#67777c", guide="#70868d", block="#263b40", motor="#363d40",
              dark="#3a4446", wood="#c39c63", battery="#346481", plastic="#c77635",
              wire="#423e40", red="#b94131", glass="#83a7ae", dock="#778681", board="#588079")


@dataclass
class Item:
    label: str
    group: str
    part: object
    color: str
    mass: float
    basis: str
    make: bool


def vendor_plate():
    """Accept a sparse checkout, a downloaded copy or the exact cached Git blob."""
    repo = ROOT / "vendor/reBot-DevArm"
    for path in (repo / BASE_PATH, ROOT / "vendor/Seeed-01_BASE_Plate.step"):
        if path.is_file():
            data = path.read_bytes()
            break
    else:
        data = subprocess.check_output(["git", "-C", str(repo), "cat-file", "blob", BASE_BLOB])
    ident = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if ident != BASE_BLOB:
        raise ValueError(f"Unexpected base STEP identity {ident}")
    with TemporaryDirectory() as directory:
        path = Path(directory) / "plate.step"
        path.write_bytes(data)
        solid = import_step(path)
    return Pos(205, 0, 300 - solid.bounding_box().min.Z) * solid


def transform(origin):
    t = np.eye(4)
    if origin is not None:
        t[:3, :3] = Rotation.from_euler("xyz", np.fromstring(origin.get("rpy", "0 0 0"), sep=" ")).as_matrix()
        t[:3, 3] = np.fromstring(origin.get("xyz", "0 0 0"), sep=" ")
    return t


HOME_Q_DEG = (0, 0, 0, 0, 0, 0)
COUNTER_Q_DEG = (0, -95.6, -63.8, 33.6, 0, 0)


def arm_frames(q_deg):
    urdf = ET.parse(URDF).getroot()
    world = {"base_link": np.eye(4)}
    angles = dict(zip((f"joint{i}" for i in range(1, 7)), np.radians(q_deg), strict=True))
    for j in urdf.findall("joint"):
        t = transform(j.find("origin"))
        if j.get("name") in angles:
            axis = np.fromstring(j.find("axis").get("xyz"), sep=" ")
            t[:3,:3] = t[:3,:3] @ Rotation.from_rotvec(axis*angles[j.get("name")]).as_matrix()
        world[j.find("child").get("link")] = world[j.find("parent").get("link")] @ t
    return urdf, world


def arm_visuals(high, q_deg=None):
    urdf, world = arm_frames(q_deg if q_deg is not None else (COUNTER_Q_DEG if high else HOME_Q_DEG))
    palette = dict(matte_black="#30383a", hardware_black="#222628", anodized_grey="#819099",
                   silver_trim="#b5c4c7", seeed_yellow="#b9d51e", gripper_seeed_yellow="#b9d51e",
                   gripper_finger_black="#292e2f", gripper_carriage_grey="#68767a",
                   gripper_rack_metal="#b1b9ba", gripper_hardware_black="#262a2a", gripper_base_metal="#b2c1bb")
    for link in urdf.findall("link"):
        for vis in link.findall("visual"):
            geo = vis.find("geometry/mesh")
            mesh = trimesh.load_mesh(URDF.parent / geo.get("filename"))
            mesh.apply_scale(np.fromstring(geo.get("scale", "1 1 1"), sep=" "))
            mesh.apply_transform(world[link.get("name")] @ transform(vis.find("origin")))
            mesh.apply_scale(1000)
            mesh.apply_translation((205, 0, 900 if high else 300))
            yield "arm_" + vis.get("name"), mesh, palette[vis.find("material").get("name")]
    # Released reference camera envelope, as in tools/check_consumer_lift.py. The 24 x 22
    # native export swaps it for the registered Gemini 305 and its mount (compact_native.py).
    camera = trimesh.creation.box((.022,.034,.034))
    camera.apply_translation((.056,0,.045))
    camera.apply_transform(world["link6"])
    camera.apply_scale(1000)
    camera.apply_translation((205,0,900 if high else 300))
    yield "arm_wrist_camera_envelope", camera, "#4e5d61"


def mm_mesh(part):
    verts, faces = part.tessellate(0.25, 0.15)
    return trimesh.Trimesh(vertices=np.array([tuple(v) for v in verts]), faces=faces, process=False)


def gltf_mesh(mesh, color):
    obj = mesh.copy()
    obj.apply_transform(np.array(((.001, 0, 0, 0), (0, 0, .001, 0), (0, -.001, 0, 0), (0, 0, 0, 1))))
    obj.visual.face_colors = trimesh.visual.color.hex_to_rgba(color)
    return obj


def save(items, high_shapes, checks, private):
    OUT.mkdir(parents=True, exist_ok=True)
    custom = OUT / "parts"
    custom.mkdir(exist_ok=True)
    info = dict(units="mm", arm_origin_mm=[205, 0, 300], stroke_mm=600, parts=[])
    data, geom, masses, solids = {}, {}, [], []
    low_scene, high_scene = trimesh.Scene(), trimesh.Scene()
    for item in items:
        shape, name = item.part, item.label
        if not shape.is_valid or len(shape.solids()) < 1:
            raise ValueError(f"Invalid solid: {name}")
        shape.label, shape.color = name, Color(item.color)
        bb = shape.bounding_box()
        center = shape.center(CenterOf.MASS)
        group = item.group
        info["parts"].append(dict(label=name, group=group, min_mm=list(bb.min), max_mm=list(bb.max),
                                  mesh=name, color=item.color, custom=item.make))
        masses.append([name, group, round(item.mass, 6), *(round(t, 4) for t in center), item.basis])
        mesh = mm_mesh(shape)
        data[name + "__vertices"] = mesh.vertices.astype("float32")
        data[name + "__faces"] = mesh.faces.astype("int32")
        geom[name] = mesh
        solids.append(shape)
        if item.make:
            # Local, minimum-corner origin, with axes parallel to the installed part.
            local = Pos(*(-np.array(tuple(bb.min)))) * shape
            local.label = name
            export_step(local, custom / (name + ".step"))

    high_meshes = {name:mm_mesh(part) for name,part in high_shapes.items()}
    for name,mesh in high_meshes.items():
        data[name+"_high__vertices"] = mesh.vertices.astype("float32")
        data[name+"_high__faces"] = mesh.faces.astype("int32")
    np.savez_compressed(OUT / "geometry.npz", **data)
    (OUT / "geometry.json").write_text(json.dumps(info, indent=2), encoding="utf8")
    with (OUT / "mass.csv").open("w", newline="", encoding="utf8") as out:
        writer = csv.writer(out)
        writer.writerow(("label", "group", "mass_kg", "cx_mm", "cy_mm", "cz_mm", "basis"))
        writer.writerows(masses)
    export_step(Compound(label="24M consumer side lift - lowered", children=solids), OUT / "assembly-low.step")
    high = []
    for item in items:
        p = item.part
        if item.group in {"moving", "arm"}:
            p = Pos(0, 0, 600) * p
        elif item.label in high_shapes:
            p = high_shapes[item.label]
        p.label, p.color = item.label, Color(item.color)
        high.append(p)
    export_step(Compound(label="24M consumer side lift - raised", children=high), OUT / "assembly-high.step")
    if private:
        for item in items:
            if item.group == "arm":
                continue  # Seeed's visual base contains the same plate.
            m = geom[item.label]
            low_scene.add_geometry(gltf_mesh(m, item.color), node_name=item.label, geom_name=item.label)
            if item.label in high_meshes:
                m = high_meshes[item.label]
            elif item.group == "moving":
                m = m.copy()
                m.apply_translation((0, 0, 600))
            high_scene.add_geometry(gltf_mesh(m, item.color), node_name=item.label, geom_name=item.label)
        private_dir = OUT / "private"
        private_dir.mkdir(exist_ok=True)
        for pose, scene in (("low", low_scene), ("high", high_scene)):
            sidecar = {}
            for name, m, color in arm_visuals(pose == "high"):
                scene.add_geometry(gltf_mesh(m, color), node_name=name, geom_name=name)
                sidecar[name+"__vertices"] = m.vertices.astype("float32")
                sidecar[name+"__faces"] = m.faces.astype("int32")
                sidecar[name+"__color"] = trimesh.visual.color.hex_to_rgba(color)[:3]
            np.savez_compressed(private_dir / f"arm-{pose}.npz", **sidecar)
            scene.export(private_dir / f"assembly-{pose}.glb")
        checks["arm_visual_meshes_including_wrist_camera"] = len(sidecar)//3
    checks["base_step_git_blob"] = BASE_BLOB
    checks["step_solid_nodes"] = len(items)
    checks["fabrication_step_files"] = sum(item.make for item in items)
    for name in ("low", "high"):
        reread = import_step(OUT / f"assembly-{name}.step")
        if len(reread.children) != len(items):
            raise ValueError("STEP round-trip component count differs")
    (OUT / "cad-validation.json").write_text(json.dumps(checks, indent=2), encoding="utf8")
    paths = sorted([*custom.glob("*.step"), *(OUT / f for f in ("assembly-low.step","assembly-high.step","geometry.npz",
                                                                "geometry.json","mass.csv","cad-validation.json"))])
    (OUT / "sha256.txt").write_text("".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(OUT).as_posix()}\n" for f in paths), encoding="utf8")
