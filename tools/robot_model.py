"""Whole-robot model of LeGrosKiwi for balance checks and pictures.

A design is a plain dict (see designs.py). build() turns it into a MuJoCo
model: deck, four wheels, battery, electronics, lift column, a carriage that
slides up and down, and Seeed's arm bolted to the carriage.

Axes: x forward, y left, z up. Origin on the floor under the deck centre.
"""
import math
import os
import sys
import xml.etree.ElementTree as ET

import numpy as np

if sys.platform.startswith("linux"):
    os.environ.setdefault("MUJOCO_GL", "egl")
import mujoco

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "vendor", "reBotArm_control_py", "urdf")
ARM_URDF = {"DM": "DM/urdf/ReBot_Arm_DM.urdf", "RS": "RS/urdf/ReBot_Arm_RS.urdf"}
ARM_TIP = {"DM": "end_link", "RS": "gripper_end"}
G = 9.81


def arm_spec(arm):
    """Seeed's arm as a MuJoCo spec, with its meshes."""
    path = os.path.join(VENDOR, ARM_URDF[arm])
    root = ET.parse(path).getroot()
    mj = ET.SubElement(root, "mujoco")
    ET.SubElement(mj, "compiler", fusestatic="false", discardvisual="false",
                  strippath="false", balanceinertia="true")
    for link in root.findall("link"):
        inertial = link.find("inertial")
        # The DM finger links carry no mass in the URDF; MuJoCo needs some.
        if inertial is not None and float(inertial.find("mass").get("value")) == 0:
            inertial.find("mass").set("value", "0.001")
            for k in ("ixx", "iyy", "izz"):
                inertial.find("inertia").set(k, "1e-7")
    spec = mujoco.MjSpec.from_string(ET.tostring(root, encoding="unicode"))
    spec.modelfiledir = os.path.dirname(path)
    return spec


def _box(body, name, size, pos, mass, rgba):
    body.add_geom(name=name, type=mujoco.mjtGeom.mjGEOM_BOX,
                  size=[s / 2 for s in size], pos=pos, mass=mass, rgba=rgba,
                  contype=0, conaffinity=0)


def build(design, scene=None):
    """scene: None, "counter" (a kitchen counter ahead) or "dock" (the charging
    dock behind). Scene objects are for pictures only and weigh nothing."""
    d = design
    spec = mujoco.MjSpec()
    spec.modelname = d["name"]
    world = spec.worldbody
    world.add_light(pos=[0.5, -1, 3], dir=[-0.2, 0.3, -1])
    world.add_light(pos=[1.5, 1.5, 2.5], dir=[-0.5, -0.5, -1])
    world.add_geom(name="floor", type=mujoco.mjtGeom.mjGEOM_PLANE, size=[4, 4, 0.1],
                   rgba=[0.93, 0.93, 0.9, 1])
    L, W, T = d["deck"]
    if scene == "counter":
        x0 = L / 2 + 0.01
        world.add_geom(name="counter", type=mujoco.mjtGeom.mjGEOM_BOX,
                       size=[0.3175, 0.7, 0.457], pos=[x0 + 0.3175, 0, 0.457],
                       rgba=[0.75, 0.78, 0.82, 1], contype=0, conaffinity=0)
    if scene == "dock":
        x0 = -L / 2 - 0.03
        world.add_geom(name="wall", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.02, 0.9, 0.6],
                       pos=[x0 - 0.20, 0, 0.6], rgba=[0.85, 0.85, 0.83, 1], contype=0, conaffinity=0)
        world.add_geom(name="dock", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.09, 0.16, 0.09],
                       pos=[x0 - 0.09, 0, 0.09], rgba=[0.2, 0.55, 0.3, 1], contype=0, conaffinity=0)
        world.add_geom(name="dock_tag", type=mujoco.mjtGeom.mjGEOM_BOX, size=[0.004, 0.075, 0.075],
                       pos=[x0 - 0.176, 0, 0.42], rgba=[1, 1, 1, 1], contype=0, conaffinity=0)

    base = world.add_body(name="base")
    zt = d["deck_top"]
    _box(base, "deck", (L, W, T), [0, 0, zt - T / 2], d["deck_mass"], [0.82, 0.66, 0.42, 1])

    r = d["wheel_radius"]
    for i, (x, y) in enumerate(d["wheels"]):
        # The pod's axle stays normal to its 45-degree corner chamfer on a rectangle.
        yaw = math.atan2(math.copysign(1, y), math.copysign(1, x)) + math.pi / 2
        quat = [math.cos(yaw / 2) * math.cos(math.pi / 4), math.cos(yaw / 2) * math.sin(math.pi / 4),
                math.sin(yaw / 2) * math.sin(math.pi / 4), math.sin(yaw / 2) * math.cos(math.pi / 4)]
        base.add_geom(name=f"wheel{i}", type=mujoco.mjtGeom.mjGEOM_CYLINDER,
                      size=[r, d["wheel_width"] / 2, 0], pos=[x, y, r], quat=quat,
                      mass=d["wheel_mass"], rgba=[0.2, 0.2, 0.22, 1], contype=0, conaffinity=0)

    # Parts fixed to the base. z is measured up from the deck top to the part's
    # underside, so a part sitting on the deck has z = 0.
    for part in d["parts"]:
        x, y, z = part["pos"]
        _box(base, part["name"], part["size"], [x, y, zt + z + part["size"][2] / 2], part["mass"],
             part.get("rgba", [0.3, 0.3, 0.35, 1]))

    # Middle stage of a telescoping column: rises at half the carriage's rate.
    if d.get("mid_stage"):
        part = d["mid_stage"]
        x, y, z = part["pos"]
        mid = base.add_body(name="mid_stage", pos=[x, y, zt + z + part["size"][2] / 2])
        mid.add_joint(name="lift_mid", type=mujoco.mjtJoint.mjJNT_SLIDE, axis=[0, 0, 1],
                      range=[0, d["stroke"] / 2])
        _box(mid, part["name"], part["size"], [0, 0, 0], part["mass"], part.get("rgba", [0.3, 0.3, 0.35, 1]))

    # The carriage origin is the arm's mounting face. At lift = 0 it sits
    # arm_base_min above the floor. Carriage parts are placed relative to it.
    ax, ay = d["arm_xy"]
    carriage = base.add_body(name="carriage", pos=[ax, ay, d["arm_base_min"]])
    carriage.add_joint(name="lift", type=mujoco.mjtJoint.mjJNT_SLIDE, axis=[0, 0, 1],
                       range=[0, d["stroke"]])
    for part in d["carriage_parts"]:
        _box(carriage, part["name"], part["size"], part["pos"], part["mass"],
             part.get("rgba", [0.15, 0.15, 0.17, 1]))
    mount = carriage.add_frame(name="arm_mount", pos=[0, 0, 0])
    spec.attach(arm_spec(d["arm"]), prefix="arm_", frame=mount)
    return spec.compile()


def set_pose(model, data, design, lift=0.0, pose="stow", yaw=0.0):
    """Put the arm in a named pose. 'reach' is straight out and level."""
    def q(name, val):
        j = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        data.qpos[model.jnt_qposadr[j]] = val

    def far(name, frac):
        j = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, name)
        lo, hi = model.jnt_range[j]
        end = lo if abs(lo) > abs(hi) else hi
        q(name, end * frac)

    q("lift", lift)
    if mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, "lift_mid") >= 0:
        q("lift_mid", lift / 2)
    q("arm_joint1", yaw)
    if pose == "stow":          # URDF home pose: folded low over its own base
        q("arm_joint2", 0.0)
        q("arm_joint3", 0.0)
    elif pose == "reach":       # upper arm and forearm level, pointing out
        far("arm_joint2", 1.0)
        far("arm_joint3", 1.0)
    elif pose == "floor":       # upper arm level, forearm and gripper down
        far("arm_joint2", 1.0)
        far("arm_joint3", 0.5)
    elif pose == "counter":     # upper arm up and forward, forearm level
        far("arm_joint2", 0.72)
        far("arm_joint3", 0.72)
    q("arm_joint4", 0.0)
    mujoco.mj_forward(model, data)


def balance(model, data, design, payload=0.0):
    """Centre of mass and how far it is from tipping over each wheel line."""
    base = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "base")
    tip = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "arm_" + ARM_TIP[design["arm"]])
    m = float(model.body_subtreemass[base])
    com = data.subtree_com[base].copy()
    if payload:
        com = (com * m + data.xpos[tip] * payload) / (m + payload)
        m += payload
    w = np.array(design["wheels"])
    edges = {"front": w[:, 0].max() - com[0], "rear": com[0] - w[:, 0].min(),
             "left": w[:, 1].max() - com[1], "right": com[1] - w[:, 1].min()}
    side, margin = min(edges.items(), key=lambda kv: kv[1])
    return dict(mass=m, com=com, edges=edges, worst=side, margin=margin,
                tilt_deg=math.degrees(math.atan2(margin, com[2])),
                brake_g=margin / com[2],
                tip_xyz=data.xpos[tip].copy())


def render(model, data, path, lookat=(0.1, 0, 0.55), distance=2.9, azimuth=-55, elevation=-16,
           size=(720, 960)):
    from PIL import Image
    model.vis.global_.offheight = max(model.vis.global_.offheight, size[0])
    model.vis.global_.offwidth = max(model.vis.global_.offwidth, size[1])
    r = mujoco.Renderer(model, size[0], size[1])
    cam = mujoco.MjvCamera()
    cam.lookat[:] = lookat
    cam.distance, cam.azimuth, cam.elevation = distance, azimuth, elevation
    r.update_scene(data, cam)
    Image.fromarray(r.render()).save(path)
    r.close()
