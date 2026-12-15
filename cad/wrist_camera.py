"""Orbbec Gemini 305 in Seeed's D405/305 mount, registered to the DM end_link tooling datum.

Run in the project environment after tools/fetch_vendor.sh --pinned. The mount's clamp
is seated on the gripper bracket measured in the pinned DM mesh, and the camera on the
mount's two rear M3 holes. Transforms returned by camera_visuals use metres, except for
the source-mesh scale.
"""
import hashlib
import json
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET

from build123d import GeomType, export_stl, import_step
import numpy as np
from scipy.spatial.transform import Rotation
import trimesh

import params as P

ROOT = Path(__file__).resolve().parents[1]
ARM = ROOT / "vendor/reBotArm_control_py/urdf"
MOUNT_STEP = ROOT / "vendor/reBot-DevArm/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step"
MOUNT_REVISION = "9b530bbfd3150d4383e1dadb7fce864c2f64c638"
MOUNT_SHA256 = "cdfdcf87bf34a18af6400e2c4ac2d70cc68023131609cacb0be045e46c4449c1"
CAMERA_REVISION = "95549d55840211dd1f3e5d8ccf6e2115b08dbb41"
CAMERA = ROOT / "vendor/OrbbecSDK_ROS2/orbbec_description"
URDF = CAMERA / "urdf/gemini_305.urdf.xacro"
# One rear cover carries both screw frames, so Orbbec repeats the same mesh under two links.
PARTS = {"camera_bottom_screw":"housing", "camera_rear_screw_L":"rear_cover",
         "camera_left_color_frame":"lens_left", "camera_right_color_frame":"lens_right"}
COLORS = {"bracket":"#aab6b6", "housing":"#59666c", "rear_cover":"#343d41", "lens_left":"#1d262b", "lens_right":"#1d262b"}

# Datums in the mount's STEP axes, millimetres. registration() measures them again in the source files.
CLAMP = np.array([0., -20.4695, 27.5835])      # between the clamp shelves, midway between its two hole axes
BACK = -16.4695                                # the clamp's back wall, 4 mm above those hole axes
POCKET = dict(floor=-34.2315, holes=54.9121)   # along the optical axis, and up the tilted camera back
AXIS = np.array([0., -.5, np.sqrt(.75)])       # optical axis
UP = np.array([0., np.sqrt(.75), .5])          # up the camera back, so the USB-C port faces the mount's slot
# The clamp grips the 3 mm plate and the 17.1 mm bracket tab behind it. Its back wall
# rests on the tab's top edge, 4.233 mm above the upper hole pair, so the mount's holes
# sit 0.233 mm above the gripper's. The two M3 screws take up that offset.
SEAT = np.array([-93.159, 0., 30.233])         # DM end_link, middle of the stack on the mount's hole line
GRIPPER_HOLES_Z = 30.                          # the gripper's upper hole pair


def origin(element):
    tf = np.eye(4)
    if element is not None:
        tf[:3, :3] = Rotation.from_euler("xyz", np.fromstring(element.get("rpy", "0 0 0"), sep=" ")).as_matrix()
        tf[:3, 3] = np.fromstring(element.get("xyz", "0 0 0"), sep=" ")
    return tf


def mount_frame_mm():
    """D405_305_Mount.step axes in the DM end_link frame, translation in mm."""
    tf = np.eye(4)
    tf[:3, :3] = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]
    tf[:3, 3] = SEAT - tf[:3, :3] @ CLAMP
    return tf


def assembly():
    """Orbbec's links in the DM end_link frame, metres. The housing link is the 1/4-20 face."""
    robot = ET.parse(URDF).getroot()
    frames = {"camera_bottom_screw":np.eye(4)}
    joints = robot.findall("joint")
    while joints:
        waiting = [j for j in joints if j.find("parent").get("link") not in frames]
        if len(waiting) == len(joints) or any(j.get("type") != "fixed" for j in joints):
            raise ValueError("The Gemini 305 model must be one rigid tree from its bottom screw")
        for joint in joints:
            if joint not in waiting:
                frames[joint.find("child").get("link")] = frames[joint.find("parent").get("link")] @ origin(joint.find("origin"))
        joints = waiting
    # Both rear M3 holes sit on the mount's holes, with the rear cover on the pocket floor.
    rear = (frames["camera_rear_screw_L"][:3, 3] + frames["camera_rear_screw_R"][:3, 3])/2
    held = np.eye(4)
    held[:3, :3] = np.column_stack([AXIS, np.cross(UP, AXIS), UP])
    held[:3, 3] = (POCKET["floor"]*AXIS + POCKET["holes"]*UP)/1000 - held[:3, :3] @ rear
    mount = mount_frame_mm()
    mount[:3, 3] /= 1000
    return robot, {name:mount @ held @ frame for name, frame in frames.items()}


def mount_mesh():
    """Tessellate the pinned STEP once. Renderers and the native export read a mesh file."""
    digest = hashlib.sha256(MOUNT_STEP.read_bytes()).hexdigest()
    if digest != MOUNT_SHA256:
        raise ValueError("D405_305_Mount.step differs from the pinned Seeed file")
    target = ROOT / f"vendor/Seeed-D405_305_Mount-{digest[:12]}.stl"
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=target.parent) as folder:
            staged = Path(folder) / target.name
            if not export_stl(import_step(MOUNT_STEP), staged, tolerance=.01, angular_tolerance=.1):
                raise RuntimeError("The mount did not tessellate")
            staged.replace(target)
    return target


def camera_visuals():
    """Return named mesh files and mesh-to-DM-end_link matrices (source STL to metres)."""
    robot, frames = assembly()
    mount = mount_frame_mm()
    mount[:3] /= 1000
    result = [dict(name="wrist_camera_bracket", file=str(mount_mesh()), transform=mount,
                   finish="wrist_camera_bracket", colour=COLORS["bracket"])]
    for link in robot.findall("link"):
        name = PARTS.get(link.get("name"))
        if name is None:
            continue
        visual = link.find("visual")
        file = (CAMERA / "meshes/gemini305" / visual.find("geometry/mesh").get("filename").rsplit("}", 1)[1]).resolve(strict=True)
        result.append(dict(name="wrist_camera_"+name, file=str(file), transform=frames[link.get("name")] @ origin(visual.find("origin")),
                           finish="wrist_camera_"+name, colour=COLORS[name]))
    if len(result) != 5:
        raise ValueError("Expected the mount, housing, rear cover and two lenses")
    return result


def camera_meshes_mm():
    """Five meshes indexed by name in the DM end_link frame, millimetres."""
    result = {}
    for row in camera_visuals():
        mesh = trimesh.load_mesh(row["file"], process=False)
        mesh.apply_transform(row["transform"])
        mesh.apply_scale(1000)
        result[row["name"]] = mesh
    return result


def camera_optical_frame_mm():
    """Unscaled nominal left-lens optical-to-DM-end_link transform with translation in mm.

    Colour and depth share this origin, 3.95 mm behind the front glass.
    """
    _, frames = assembly()
    tf = frames["camera_left_color_optical_frame"].copy()
    tf[:3, 3] *= 1000
    return tf


def camera_envelope_mm():
    """Datasheet depth × width × height box and its center frame in DM end_link, millimetres."""
    _, frames = assembly()
    tf = frames["camera_bottom_screw"].copy()
    tf[:3, 3] *= 1000
    rear = 1000*(np.linalg.inv(frames["camera_bottom_screw"]) @ frames["camera_rear_screw_L"])[0, 3]
    size = np.array(P.WRIST_CAM)
    tf[:3, 3] += tf[:3, :3] @ [rear+size[0]/2, 0, size[2]/2]
    return size, tf


def usb_port_mm():
    """Center of the USB-C port on the camera's left side, with camera axes, in DM end_link mm."""
    _, frames = assembly()
    tf = frames["camera_bottom_screw"].copy()
    tf[:3, 3] = 1000*tf[:3, 3] + tf[:3, :3] @ [-2.74, 21., 21.]
    return tf


def crossings(mesh, start, direction):
    """Distances from start to every surface met along a unit direction."""
    a, b, c = mesh.triangles.transpose(1, 0, 2)
    e1, e2, s = b-a, c-a, np.asarray(start)-a
    p = np.cross(direction, e2)
    det = np.einsum("ij,ij->i", e1, p)
    inv = np.divide(1, det, out=np.zeros_like(det), where=abs(det) > 1e-9)
    q = np.cross(s, e1)
    u, v, t = inv*np.einsum("ij,ij->i", s, p), inv*(q @ direction), inv*np.einsum("ij,ij->i", e2, q)
    return np.unique(t[(abs(det) > 1e-9) & (u >= -1e-9) & (v >= -1e-9) & (u+v <= 1+1e-9)].round(3))


def clamp_datum():
    """Measure the mount's clamp gap, back wall, hole axes, camera holes and pocket in its STEP."""
    gap, back, clamp, holes, floor = [], [], set(), set(), []
    for face in import_step(MOUNT_STEP).faces():
        points = np.array([tuple(v) for v in face.vertices()])
        if face.geom_type == GeomType.PLANE:
            normal = np.array(tuple(face.normal_at()))
            if abs(normal[2]) > .999999 and points[:, 1].max() < -15:
                gap.append(points[0, 2])
            if normal[1] < -.999999 and face.area > 500:
                back.append(points[0, 1])
            if normal @ AXIS > .999999 and face.area > 1500:
                floor.append(points[0] @ AXIS)
        elif face.geom_type == GeomType.CYLINDER and abs(face.radius-1.65) < 1e-4:
            line = face.axis_of_rotation
            direction, point = np.array(tuple(line.direction)), np.array(tuple(line.position))
            if abs(direction[2]) > .999999:
                clamp.add(tuple(point[:2].round(2)))
            elif abs(direction @ AXIS) > .999999:
                holes.add((point[0].round(2), (point @ UP).round(2)))
    if len(gap) != 2 or len(back) != 1 or len(clamp) != 2 or len(holes) != 2 or len(floor) != 1:
        raise ValueError("Cannot find the mount's clamp and camera datums")
    clamp, holes = np.array(sorted(clamp)), np.array(sorted(holes))
    if max(abs(clamp.mean(axis=0)-CLAMP[:2]).max(), abs(np.mean(gap)-CLAMP[2]), abs(holes.mean(axis=0)-[0, POCKET["holes"]]).max(),
           abs(floor[0]-POCKET["floor"]), abs(np.ptp(holes[:, 0])-P.WRIST_CAM_HOLES), abs(back[0]-BACK)) > .02:
        raise ValueError("The mount's clamp or camera pocket moved")
    return dict(gap_mm=round(float(np.ptp(gap)), 3), hole_spacing_mm=round(float(np.ptp(clamp[:, 0])), 3),
                back_wall_above_holes_mm=round(float(back[0]-CLAMP[1]), 3),
                camera_hole_spacing_mm=round(float(np.ptp(holes[:, 0])), 3))


def gripper_datum():
    """Measure the clamped bracket stack, its top edge and its hole pairs in the pinned DM gripper mesh."""
    path = ARM / "DM/urdf/ReBot_Arm_DM.urdf"
    for visual in ET.parse(path).getroot().findall("./link[@name='end_link']/visual"):
        shape = visual.find("geometry/mesh")
        if Path(shape.get("filename")).stem == "colored_gripper_base_metal":
            mesh = trimesh.load_mesh(path.parent/shape.get("filename"), process=False)
            mesh.apply_scale(np.fromstring(shape.get("scale", "1 1 1"), sep=" "))
            mesh.apply_transform(origin(visual.find("origin")))
            mesh.apply_scale(1000)
            break
    else:
        raise ValueError("Cannot find the pinned DM gripper plate")
    stacks, spacing = [], []
    for z in (-GRIPPER_HOLES_Z, GRIPPER_HOLES_Z):
        for y in (0., 6.):
            faces = crossings(mesh, [-300., y+.1, z], np.array([1., 0, 0])) - 300
            stacks.append(faces[[0, -1]])
        rims = []
        for side in (-11, 11):
            near = mesh.vertices[np.hypot(mesh.vertices[:, 1]-side, mesh.vertices[:, 2]-z) < 2.2]
            near = near[near[:, 0] < -80]
            rims.append((near.min(axis=0)+near.max(axis=0))/2)
        spacing.append(rims[1][1]-rims[0][1])
        if max(abs(rims[0][1]+rims[1][1]), *(abs(r[2]-z) for r in rims)) > .05:
            raise ValueError("The gripper's camera holes moved")
    stacks = np.array(stacks)
    zone = mesh.vertices[(mesh.vertices[:, 0] > stacks.min()-.01) & (mesh.vertices[:, 0] < stacks.max()+.01)
                         & (abs(mesh.vertices[:, 1]) < 13) & (mesh.vertices[:, 2] > GRIPPER_HOLES_Z)
                         & (mesh.vertices[:, 2] < GRIPPER_HOLES_Z+10)]
    top = zone[:, 2].max()
    if np.ptp(stacks, axis=0).max() > .02 or abs(stacks.mean()-SEAT[0]) > .02 or abs(top-(BACK-CLAMP[1])-SEAT[2]) > .02:
        raise ValueError("The gripper's clamped bracket stack moved")
    return dict(stack_mm=round(float(np.ptp(stacks[0])), 3), hole_spacing_mm=round(float(np.mean(spacing)), 3),
                hole_z_mm=[-GRIPPER_HOLES_Z, GRIPPER_HOLES_Z], top_edge_z_mm=round(float(top), 3))


def registration():
    clamp, gripper = clamp_datum(), gripper_datum()
    slack = clamp["gap_mm"]-gripper["stack_mm"]
    if not 0 < slack < .6 or abs(clamp["hole_spacing_mm"]-gripper["hole_spacing_mm"]) > .1:
        raise ValueError("The mount's clamp no longer fits the DM gripper bracket")
    result = dict(source_revision=MOUNT_REVISION, source_sha256=MOUNT_SHA256,
                  arm_revision="131dcf2c252802be54903e3f14c3222e16ce4125", camera_revision=CAMERA_REVISION,
                  mount_clamp=clamp, gripper_bracket=gripper, clamp_slack_mm=round(slack, 3),
                  mount_holes_above_gripper_holes_mm=round(float(SEAT[2]-GRIPPER_HOLES_Z), 3),
                  mount_to_end_link_mm=mount_frame_mm().round(4).tolist(),
                  optical_to_end_link_mm=camera_optical_frame_mm().round(7).tolist(), meshes={})
    for name, mesh in camera_meshes_mm().items():
        result["meshes"][name] = dict(bounds_mm=mesh.bounds.round(4).tolist(), facets=len(mesh.faces))
    size, frame = camera_envelope_mm()
    points = np.vstack([mesh.vertices for name, mesh in camera_meshes_mm().items() if name.endswith(("housing", "rear_cover"))])
    if abs(np.abs((points-frame[:3, 3]) @ frame[:3, :3]).max(axis=0)-size/2).max() > .1:
        raise ValueError("Orbbec's housing mesh differs from the datasheet envelope")
    return result


if __name__ == "__main__":
    result = registration()
    (ROOT/"docs/footprint/wrist.json").write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")
    print(f"{result['gripper_bracket']['stack_mm']} mm bracket in a {result['mount_clamp']['gap_mm']} mm clamp. Five registered wrist camera meshes.")
