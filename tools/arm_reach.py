"""How high must the arm's base sit to reach the floor and a kitchen counter?

Loads Seeed's URDF for the B601-DM or B601-RS arm, sweeps the three parallel
pitch joints (2, 3, 4), and for each mounting height reports where the gripper
tip can go while the motors hold the pose within their rated torque.

Run:  uv run python tools/arm_reach.py            (both arms, text tables)
      uv run python tools/arm_reach.py --plot out_dir

Simplifications: joints 1, 5 and 6 stay at zero (the arm works in one vertical
plane); links are treated as lines with a clearance margin rather than checked
mesh against mesh; the lift column itself is not an obstacle here.
"""
import argparse
import os
import sys
import xml.etree.ElementTree as ET

import numpy as np

if sys.platform.startswith("linux"):
    os.environ.setdefault("MUJOCO_GL", "egl")
import mujoco

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "vendor", "reBotArm_control_py", "urdf")

# Motor torque, N*m: (rated, peak) for joints 2, 3, 4.
# DM: joints 2-3 are DM-J4340 (9 / 27), joint 4 is DM-J4310 (3 / 7).
# RS: joints 2-3 are RobStride 06 (11 / 36), joint 4 is RobStride 00 (5 / 14).
ARMS = {
    "DM": dict(urdf="DM/urdf/ReBot_Arm_DM.urdf", tip="end_link",
               rated=(9.0, 9.0, 3.0), peak=(27.0, 27.0, 7.0), payload=1.5),
    "RS": dict(urdf="RS/urdf/ReBot_Arm_RS.urdf", tip="gripper_end",
               rated=(11.0, 11.0, 5.0), peak=(36.0, 36.0, 14.0), payload=2.5),
}

COUNTER = 0.914      # 36 in kitchen counter top, m
G = 9.81


def load(arm):
    """Return a MuJoCo model of the arm with meshes and fingers removed."""
    spec = ARMS[arm]
    root = ET.parse(os.path.join(VENDOR, spec["urdf"])).getroot()
    finger_mass = 0.0
    drop = set()
    for j in list(root.findall("joint")):
        if j.get("type") == "prismatic":
            drop.add(j.find("child").get("link"))
            root.remove(j)
    for l in list(root.findall("link")):
        if l.get("name") in drop:
            m = l.find("inertial/mass")
            finger_mass += float(m.get("value")) if m is not None else 0.0
            root.remove(l)
            continue
        for tag in ("visual", "collision"):
            for e in l.findall(tag):
                l.remove(e)
    tip = [l for l in root.findall("link") if l.get("name") == spec["tip"]][0]
    m = tip.find("inertial/mass")
    m.set("value", str(float(m.get("value")) + finger_mass))
    mj = ET.SubElement(root, "mujoco")
    ET.SubElement(mj, "compiler", fusestatic="false", discardvisual="true")
    return mujoco.MjModel.from_xml_string(ET.tostring(root, encoding="unicode"))


def sweep(arm, n=(80, 80, 64)):
    """Sample joints 2-4. Lengths in metres, measured from the arm's mounting
    face (z) and from the joint 1 axis along the working plane (r)."""
    spec = ARMS[arm]
    model = load(arm)
    data = mujoco.MjData(model)
    jid = [mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_JOINT, f"joint{i}") for i in (2, 3, 4)]
    qadr = [model.jnt_qposadr[j] for j in jid]
    dadr = [model.jnt_dofadr[j] for j in jid]
    rng = [model.jnt_range[j] for j in jid]
    tip = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, spec["tip"])
    elbow = model.jnt_bodyid[jid[1]]
    wrist = model.jnt_bodyid[jid[2]]

    # Working-plane direction: horizontal, perpendicular to the joint 2 axis.
    mujoco.mj_forward(model, data)
    axis = data.xaxis[jid[0]]
    d = np.cross(axis, [0, 0, 1.0])
    d /= np.linalg.norm(d)
    if data.xpos[tip] @ d < 0:      # forward is where the gripper sits at zero pose
        d = -d

    grids = [np.linspace(lo, hi, k) for (lo, hi), k in zip(rng, n)]
    N = n[0] * n[1] * n[2]
    out = {k: np.empty(N) for k in ("r", "z", "pitch", "re", "ze", "rw", "zw")}
    tau_arm = np.empty((N, 3))
    tau_load = np.empty((N, 3))    # per kg of payload
    jacp = np.zeros((3, model.nv))
    i = 0
    for a in grids[0]:
        for b in grids[1]:
            for c in grids[2]:
                data.qpos[qadr] = (a, b, c)
                mujoco.mj_forward(model, data)
                p = data.xpos[tip]
                tool = data.xmat[tip].reshape(3, 3)
                # Fingers point along +x of the tip frame (checked against the meshes).
                ax = tool[:, 0]
                out["r"][i] = p @ d
                out["z"][i] = p[2]
                out["pitch"][i] = np.degrees(np.arctan2(-ax[2], ax @ d))
                out["re"][i], out["ze"][i] = data.xpos[elbow] @ d, data.xpos[elbow][2]
                out["rw"][i], out["zw"][i] = data.xpos[wrist] @ d, data.xpos[wrist][2]
                tau_arm[i] = data.qfrc_bias[dadr]
                mujoco.mj_jac(model, data, jacp, None, p, tip)
                tau_load[i] = G * jacp[2, dadr]
                i += 1
    out["tau_arm"], out["tau_load"] = tau_arm, tau_load
    out["shoulder_z"] = float(data.xanchor[jid[0]][2])
    out["mass"] = float(model.body_mass.sum())
    return out


def holds(s, arm, payload, level="rated", frac=1.0):
    lim = np.array(ARMS[arm][level]) * frac
    tau = np.abs(s["tau_arm"] + payload * s["tau_load"])
    return (tau <= lim).all(axis=1)


def analyse(s, arm, H, setback, payload, level="rated", frac=1.0, deck_top=0.16, link_r=0.045):
    """Reach at mounting height H (arm base above the floor).

    setback: distance from the joint 1 axis to the front edge of the robot.
    Returns distances measured forward from that front edge.
    """
    ok = holds(s, arm, payload, level, frac)
    z, r = s["z"] + H, s["r"]
    ze, zw = s["ze"] + H, s["zw"] + H
    fwd = r > setback
    res = {}

    # Floor: gripper pointing down (within 25 degrees), tip 20-50 mm above the
    # floor, wrist and elbow clear of the floor and in front of the deck edge
    # whenever they are below the deck top.
    down = np.abs(s["pitch"] - 90) <= 25
    clear = (ze > link_r) & (zw > link_r)
    clear &= (zw > deck_top + link_r) | (s["rw"] > setback + link_r)
    clear &= (ze > deck_top + link_r) | (s["re"] > setback + link_r)
    m = ok & fwd & down & clear & (z > 0.02) & (z < 0.05)
    res["floor"] = (r[m].min() - setback, r[m].max() - setback) if m.any() else None

    # Counter: robot's front edge against the counter. Anything past the edge
    # must stay above the counter top.
    over = lambda rr, zz: (rr < setback) | (zz > COUNTER + link_r)
    clear = over(s["re"], ze) & over(s["rw"], zw)
    top = ok & fwd & clear & down & (z > COUNTER + 0.03) & (z < COUNTER + 0.10)
    side = ok & fwd & clear & (np.abs(s["pitch"]) <= 20) & (z > COUNTER + 0.05) & (z < COUNTER + 0.15)
    res["counter_top"] = (r[top].min() - setback, r[top].max() - setback) if top.any() else None
    res["counter_side"] = (r[side].min() - setback, r[side].max() - setback) if side.any() else None
    return res


def fmt(v):
    return "   --    " if v is None else f"{v[0]*1000:4.0f}-{v[1]*1000:<4.0f}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plot", metavar="DIR")
    ap.add_argument("--setback", type=float, default=0.10,
                    help="joint 1 axis to the robot's front edge, m")
    ap.add_argument("--limit", choices=("brief", "sustained"), default="brief",
                    help="brief: 60%% of peak motor torque; sustained: rated torque")
    args = ap.parse_args()
    heights = np.arange(0.10, 1.151, 0.05)
    level, frac = ("peak", 0.6) if args.limit == "brief" else ("rated", 1.0)
    limit_text = "60% of peak motor torque" if args.limit == "brief" else "rated motor torque"
    results = {}
    for arm in ARMS:
        s = sweep(arm)
        print(f"\n=== B601-{arm}: mass {s['mass']:.2f} kg, shoulder {s['shoulder_z']*1000:.0f} mm above the mounting face")
        for payload in (0.5, ARMS[arm]["payload"]):
            print(f"\n  payload {payload} kg, held within {limit_text}, arm axis {args.setback*1000:.0f} mm behind the front edge")
            print("  reach in mm forward of the robot's front edge")
            print("  base height | floor, grip down | counter, grip down | counter, grip level")
            rows = []
            for H in heights:
                a = analyse(s, arm, H, args.setback, payload, level, frac)
                rows.append(a)
                print(f"     {H*1000:5.0f}    |    {fmt(a['floor'])}     |     {fmt(a['counter_top'])}      |     {fmt(a['counter_side'])}")
            results[(arm, payload)] = rows
    if args.plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        os.makedirs(args.plot, exist_ok=True)
        fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
        for ax, arm in zip(axes, ARMS):
            rows = results[(arm, 0.5)]
            for key, label, color in (("floor", "floor, grip down", "#b45309"),
                                      ("counter_top", "counter, grip down", "#1d4ed8"),
                                      ("counter_side", "counter, grip level", "#0f766e")):
                lo = [r[key][0] * 1000 if r[key] else np.nan for r in rows]
                hi = [r[key][1] * 1000 if r[key] else np.nan for r in rows]
                ax.fill_between(heights * 1000, lo, hi, alpha=0.35, color=color, label=label)
            ax.set_title(f"B601-{arm}, 0.5 kg in hand")
            ax.set_xlabel("arm base height above floor, mm")
            ax.grid(alpha=0.3)
        axes[0].set_ylabel("reach forward of robot's front edge, mm")
        axes[0].legend(loc="upper left", fontsize=8)
        fig.tight_layout()
        p = os.path.join(args.plot, f"arm_reach_{args.limit}.png")
        fig.savefig(p, dpi=130)
        print("\nplot:", p)


if __name__ == "__main__":
    main()
