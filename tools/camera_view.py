"""Where should the overview camera go so it can see the arm's work area?

For each candidate camera position, with the arm working on the floor (lift
down) and on a kitchen counter (lift up), this measures how much of the work
area the camera sees: inside its field of view and not hidden behind the
robot or the arm. It also saves what each camera would see.

Run:  uv run python tools/camera_view.py [--pictures docs/img]

Work area: a 400 x 500 mm patch starting 50 mm ahead of the robot's front
edge, on the floor or on the counter top. Field of view: 103 degrees across,
77 degrees up and down (4:3), the innoMaker board's 130 degree diagonal lens.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import robot_model as R            # sets the graphics backend before mujoco loads
import mujoco
import numpy as np
from designs import C, MM
import params as P
import parts as K

HFOV, VFOV = 103.0, 77.0
COUNTER = 0.914
FRONT = C["deck"][0] / 2
MAST_X = (P.MAST_REAR_X + P.MAST_PROFILE / 2) * MM
MAST_TOP = (P.DECK_TOP + P.MAST_BODY + P.MAST_COUPLER + P.LIFT_MOTOR_L) * MM
CAM_X = (P.CAM_POST_X + K.CAM_PAD[0]) * MM        # overview camera, on the shelf's post
CAM_Y = (P.CAM_POST_Y + K.CAM_PAD[1]) * MM


def cameras(lift):
    """Candidate overview cameras: name, position, whether it rides the lift.
    Positions in metres; a riding camera's height is given with the lift down."""
    base = C["arm_base_min"] + lift
    back = CAM_X                  # on a post at the shelf's rear-left corner, beside the lift
    chosen = (CAM_X, CAM_Y, base + P.HEAD_CAM_HEIGHT * MM)
    return [
        ("A  side of the lift, fixed (first drawing)", (0.102, 0.102, C["deck_top"] + 0.735), False),
        ("B  top of the lift, centred, fixed", (MAST_X + 0.04, 0.0, MAST_TOP + 0.05), False),
        ("C  top of the lift, 150 mm to the left, fixed", (MAST_X + 0.04, 0.15, MAST_TOP + 0.05), False),
        ("D  shelf post, centred, 500 mm, rides", (back, 0.0, base + 0.50), True),
        ("E  shelf post, 130 mm left, 400 mm, rides", (back, 0.13, base + 0.40), True),
        ("F  shelf post, this build", chosen, True),
        ("G  shelf post, 180 mm left, 500 mm, rides", (back, 0.18, base + 0.50), True),
        ("H  shelf post, 180 mm left, 600 mm, rides", (back, 0.18, base + 0.60), True),
    ]


def look(pos, target):
    """Rotation matrix of a camera at pos looking at target: columns are right, up, back."""
    f = np.array(target, float) - np.array(pos, float)
    f /= np.linalg.norm(f)
    r = np.cross(f, [0, 0, 1.0])
    r /= np.linalg.norm(r)
    u = np.cross(r, f)
    return np.stack([r, u, -f], axis=1)


def coverage(model, data, pos, rot, points, surface_geoms):
    """Fraction of points inside the field of view and not hidden."""
    pos = np.array(pos, float)
    seen = 0
    geomid = np.zeros(1, np.int32)
    for p in points:
        v = p - pos
        c = rot.T @ v                               # camera frame: x right, y up, z back
        if c[2] >= 0:
            continue
        if abs(math.degrees(math.atan2(c[0], -c[2]))) > HFOV / 2 or abs(math.degrees(math.atan2(c[1], -c[2]))) > VFOV / 2:
            continue
        dist = np.linalg.norm(v)
        hit = mujoco.mj_ray(model, data, pos, v / dist, None, 1, -1, geomid)
        if hit < 0 or hit > dist - 0.02 or (geomid[0] in surface_geoms and hit > dist - 0.05):
            seen += 1
    return seen / len(points)


def gripper_seen(model, data, pos, rot):
    """True if the camera has a clear line to the gripper: the first thing a
    ray toward the fingertips meets is the gripper itself."""
    pos = np.array(pos, float)
    tip_body = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, "arm_" + R.ARM_TIP[C["arm"]])
    wrist = model.body_parentid[tip_body]
    hand = {b for b in range(model.nbody) if b in (tip_body, wrist) or model.body_parentid[b] == tip_body}
    v = data.xpos[tip_body] - pos
    c = rot.T @ v
    if c[2] >= 0 or abs(math.degrees(math.atan2(c[0], -c[2]))) > HFOV / 2 or abs(math.degrees(math.atan2(c[1], -c[2]))) > VFOV / 2:
        return False
    dist = np.linalg.norm(v)
    geomid = np.zeros(1, np.int32)
    hit = mujoco.mj_ray(model, data, pos, v / dist, None, 1, -1, geomid)
    return hit < 0 or hit > dist - 0.02 or model.geom_bodyid[geomid[0]] in hand


def patch(z):
    xs = np.linspace(FRONT + 0.05, FRONT + 0.45, 9)
    ys = np.linspace(-0.25, 0.25, 11)
    return np.array([(x, y, z) for x in xs for y in ys])


def yaw_of(pos):
    """Turn each camera inward so it points at the middle of the work area."""
    return math.atan2(-pos[1], FRONT + 0.25 - pos[0])


def aim(pos, tilt):
    t, y = math.radians(tilt), yaw_of(pos)
    return np.array([math.cos(t) * math.cos(y), math.cos(t) * math.sin(y), -math.sin(t)])


def best_tilt(model_for, name, cam_for, tasks):
    """Fixed cameras get one tilt for both jobs; pick the one whose worse job is best."""
    best = None
    for tilt in range(10, 81, 5):
        scores = []
        for task in tasks:
            model, data, lift, points, surf = model_for[task]
            pos = cam_for(lift)
            rot = look(pos, np.array(pos) + aim(pos, tilt))
            scores.append(coverage(model, data, pos, rot, points, surf))
        if best is None or min(scores) > min(best[1]) + 1e-9:
            best = (tilt, scores)
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pictures")
    ap.add_argument("--hfov", type=float, default=HFOV, help="lens field of view across, degrees")
    ap.add_argument("--vfov", type=float, default=VFOV, help="lens field of view up and down, degrees")
    args = ap.parse_args()
    globals().update(HFOV=args.hfov, VFOV=args.vfov)

    model_for = {}
    for task, scene, lift, pose, z in (("floor", None, 0.0, "floor", 0.012), ("counter", "counter", C["stroke"], "counter", COUNTER + 0.012)):
        m = R.build(C, scene)
        d = mujoco.MjData(m)
        R.set_pose(m, d, C, lift, pose, 0.0)
        surf = {i for i in range(m.ngeom) if mujoco.mj_id2name(m, mujoco.mjtObj.mjOBJ_GEOM, i) in ("floor", "counter")}
        model_for[task] = (m, d, lift, patch(z), surf)

    print(f"Share of the work area each camera sees ({HFOV:.0f} x {VFOV:.0f} degree lens). One tilt per camera, chosen to favour its worse job.")
    print(f"{'camera':52s} {'tilt down':>9s} {'floor job':>10s} {'counter job':>12s} {'gripper seen':>13s} {'height, lift down / up':>24s}")
    rows = []
    for idx, (name, _, rides) in enumerate(cameras(0.0)):
        cam_for = lambda lift, i=idx: cameras(lift)[i][1]
        tilt, scores = best_tilt(model_for, name, cam_for, ("floor", "counter"))
        lo, hi = cam_for(0.0)[2], cam_for(C["stroke"])[2]
        grip = []
        for task in ("floor", "counter"):
            m, d, lift, points, surf = model_for[task]
            pos = cam_for(lift)
            grip.append(gripper_seen(m, d, pos, look(pos, np.array(pos) + aim(pos, tilt))))
        gtxt = "/".join("yes" if g else "no" for g in grip)
        print(f"{name:52s} {tilt:6d} deg {scores[0]*100:8.0f} % {scores[1]*100:10.0f} % {gtxt:>13s} {lo*1000:11.0f} / {hi*1000:.0f} mm")
        rows.append((name, cam_for, tilt))

    if args.pictures:
        from PIL import Image, ImageDraw
        os.makedirs(args.pictures, exist_ok=True)
        tiles = []
        for name, cam_for, tilt in rows:
            for task in ("floor", "counter"):
                m, d, lift, points, surf = model_for[task]
                pos = np.array(cam_for(lift))
                m.vis.global_.fovy = VFOV
                r = mujoco.Renderer(m, 360, 480)
                cam = mujoco.MjvCamera()
                cam.lookat[:] = pos + aim(pos, tilt) * 0.5
                cam.distance = 0.5
                cam.azimuth = math.degrees(yaw_of(pos))
                cam.elevation = -tilt
                r.update_scene(d, cam)
                img = Image.fromarray(r.render())
                ImageDraw.Draw(img).text((6, 4), f"{name}\n{task} job", fill=(255, 255, 0))
                tiles.append(img)
                r.close()
        sheet = Image.new("RGB", (480 * 2, 360 * len(rows)))
        for i, t in enumerate(tiles):
            sheet.paste(t, (480 * (i % 2), 360 * (i // 2)))
        path = os.path.join(args.pictures, "camera_views.png")
        sheet.save(path)
        print("pictures:", path)


if __name__ == "__main__":
    main()
