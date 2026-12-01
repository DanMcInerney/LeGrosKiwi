"""Replay the front arm-handled charging plug study against the exported CAD.

From the repository root, run .venv/Scripts/python tools/footprint_dock.py.
Inputs are located relative to this file. Use --help for selection and output.
"""
import argparse
import csv
import itertools
import json
from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull

from check_consumer_lift import LOW, ROOT, WORK, Machine


CAD = ROOT / "cad/out/consumer-lift"
DOC = ROOT / "docs/footprint"
CANDIDATES = ("24x24", "24x22")
HANDLE_KG = 0.250
REACTION_N = 26.0
SEED_DEG = [20, -145, -45, -50, 0, 0]
TARGET_X_AXIS = [0, 0, -1]
TARGET_Y_AXIS = [0, 1, 0]
FIXTURES_MM = {
    "chassis_probe_pedestal": [[201, 161, 130], [219, 179, 310]],
    "station_probe_cradle": [[458, 148, 0], [492, 182, 310]],
}
# Whether the arm carries the cable handle along the incoming segment.
WAYPOINTS = [
    ("cradle_approach", (475, 165, 420), False),
    ("cradle_pickup", (475, 165, 375), False),
    ("cradle_lift", (475, 165, 420), True),
    ("socket_approach", (210, 170, 420), True),
    ("socket_seat", (210, 170, 375), True),
    ("socket_retract", (210, 170, 420), False),
]


def transform(points, placement):
    """Apply fit.json's rotation about the given XY pivot, then translation."""
    yaw = np.radians(placement["yaw_deg"])
    c, s = np.cos(yaw), np.sin(yaw)
    pivot = np.array(placement["pivot_xy"])
    transformed = np.array(points, dtype=float, copy=True)
    transformed[..., :2] = (transformed[..., :2] - pivot) @ [[c, s], [-s, c]] + pivot
    return transformed + [placement[key] for key in ("dx", "dy", "dz")]


def build_machine(candidate, layout, mesh):
    transforms = candidate["transforms_by_label"]
    arrays = dict(mesh)
    for name in mesh:
        if name.endswith("__vertices"):
            label = name.removesuffix("__vertices").removesuffix("_high")
            if label in transforms:
                arrays[name] = transform(mesh[name], transforms[label])
    parts = list(layout["parts"])
    for name, (low, high) in FIXTURES_MM.items():
        points = np.array(list(itertools.product(*zip(low, high))), dtype=float)
        arrays[name + "__vertices"] = points
        arrays[name + "__faces"] = ConvexHull(points).simplices
        parts.append(dict(label=name, group="fixed", min_mm=low, max_mm=high))
    origin = transform(layout["arm_origin_mm"], transforms["seeed_base_plate"])
    return Machine(origin, parts, arrays)


def solve_waypoint(machine, target_mm, seed):
    lower, upper = machine.limits.T
    target_m = np.array(target_mm) / 1000

    def residual(q):
        _, tcp = machine.pose(q, LOW)
        rotation = machine.data.xmat[machine.tip].reshape(3, 3)
        return np.r_[tcp - target_m, 0.25 * (rotation[:, 0] - TARGET_X_AXIS),
                     0.25 * (rotation[:, 1] - TARGET_Y_AXIS)]

    solution = least_squares(residual, np.clip(seed, lower + 1e-8, upper - 1e-8),
                             bounds=(lower + 1e-10, upper - 1e-10),
                             max_nfev=130, gtol=1e-12, ftol=1e-12)
    error = residual(solution.x)
    if not solution.success or np.linalg.norm(error) > 1e-6:
        raise RuntimeError(f"IK failed for {target_mm} mm: residual {error}")
    return solution.x, np.linalg.norm(error[:3]) * 1000, np.linalg.norm(error[3:]) / .25


def torque_basis(machine):
    """Static arm bias and world translational TCP Jacobian in J1–J6 order."""
    m, d = machine.model, machine.data
    mj.mj_forward(m, d)
    jac = np.zeros((3, m.nv))
    mj.mj_jac(m, d, jac, None, d.xpos[machine.tip], machine.tip)
    dofs = [joint.dofadr.item() for joint in machine.joints]
    return d.qfrc_bias[dofs].copy(), jac[:, dofs]


def wrench_cases(machine, q, wrist_kg):
    machine.pose(q, LOW)
    bias, jac = torque_basis(machine)
    gravity = machine.model.opt.gravity
    wrist_torque = -jac.T @ (wrist_kg * gravity)
    holding = bias + wrist_torque - jac.T @ (HANDLE_KG * gravity)

    def potential(joints, reaction):
        _, tcp = machine.pose(joints, LOW)
        arm_first_moment = machine.model.body_mass @ machine.data.xipos
        return -arm_first_moment @ gravity - tcp @ ((wrist_kg + HANDLE_KG) * gravity + reaction)

    cases = {}
    for name, axial in [("hold", 0.), ("insert", REACTION_N), ("extract", -REACTION_N)]:
        reaction = [0, 0, axial]
        torque = holding - jac.T @ reaction
        step = 1e-5
        gradient = [(potential(q + dq, reaction) - potential(q - dq, reaction)) / (2 * step)
                    for dq in step * np.eye(len(q))]
        error = float(np.max(np.abs(gradient - torque)))
        if error > 1e-6:
            raise RuntimeError(f"Potential gradient and Jacobian disagree on {name}: {error} N m")
        cases[name] = dict(world_reaction_on_handle_N=reaction, signed_joint_Nm=torque.round(6).tolist(),
                           potential_gradient_max_error_Nm=error)
    return dict(arm_model_bias_Nm=bias.round(6).tolist(), wrist_accessory_delta_Nm=wrist_torque.round(6).tolist(),
                TCP_translational_J_world_m_per_rad=jac.round(9).tolist(), cases=cases)


def sweep_segment(machine, q0, q1, fractions, wrist_kg, loaded):
    samples, pairs, clearances, radii, positions, demands = [], [], [], [], [], []
    gravity = machine.model.opt.gravity
    for t in fractions:
        q = (1 - t) * q0 + t * q1
        _, tcp = machine.pose(q, LOW)
        gap, pair = machine.clearance({"floor": machine.model.geom("external_floor").id})
        bias, jac = torque_basis(machine)
        mass = wrist_kg + (HANDLE_KG if loaded else 0.)
        holding = bias - jac.T @ (mass * gravity)
        j1_xy = machine.data.xanchor[machine.joints[0].id, :2]
        radius = 1000 * np.linalg.norm(tcp[:2] - j1_xy)
        samples.append(np.r_[t, np.degrees(q), 1000 * tcp, radius, gap, holding].round(6).tolist())
        pairs.append(pair)
        clearances.append(gap)
        radii.append(radius)
        positions.append(1000 * tcp)
        demands.append(holding)
    worst = int(np.argmin(clearances))
    return dict(carries_handle=loaded, samples=samples, minimum_clearance_mm=clearances[worst],
                minimum_at_fraction=fractions[worst], closest_parts=pairs[worst],
                samples_in_contact=sum(gap <= 0 for gap in clearances),
                sampled_J1_to_TCP_horizontal_radius_mm=np.round([min(radii), max(radii)], 6).tolist(),
                sampled_TCP_xyz_min_mm=np.min(positions, axis=0).round(6).tolist(),
                sampled_TCP_xyz_max_mm=np.max(positions, axis=0).round(6).tolist(),
                max_abs_quasistatic_gravity_joint_Nm=np.max(np.abs(demands), axis=0).round(6).tolist())


def pedestal_clearance(machine):
    pairs = []
    obstacles = list(zip(machine.obs_ids, machine.obstacles))
    for geom, label in obstacles:
        if label != "chassis_probe_pedestal":
            continue
        for other, name in obstacles:
            if name == "deck" or name in FIXTURES_MM:
                continue
            gap = mj.mj_geomDistance(machine.model, machine.data, geom, other, .08, None)
            if gap < .08:
                pairs.append((gap, name))
    gap, name = min(pairs)
    return dict(gap_mm=round(gap * 1000, 2), nearest_robot_part=name)


def evaluate(candidate, layout, mesh, wrist_kg, count):
    machine = build_machine(candidate, layout, mesh)
    seed, previous_q, previous_name = np.radians(SEED_DEG), WORK, "forward_work"
    waypoints, segments, wrenches = {}, [], {}
    fractions = np.linspace(0, 1, count)
    for name, target, loaded in WAYPOINTS:
        q, position_error, axis_error = solve_waypoint(machine, target, seed)
        gap, pair = machine.clearance({"floor": machine.model.geom("external_floor").id})
        waypoints[name] = dict(target_mm=target, q_deg=np.degrees(q).round(6).tolist(),
                               position_error_mm=position_error, combined_axis_vector_error=axis_error,
                               clearance_mm=gap, closest_parts=pair)
        if name in ("cradle_pickup", "socket_seat"):
            wrenches[name] = wrench_cases(machine, q, wrist_kg)
        segment = sweep_segment(machine, previous_q, q, fractions, wrist_kg, loaded)
        segments.append(dict(start=previous_name, end=name, **segment))
        seed, previous_q, previous_name = q, q, name
    camera_mass = machine.model.body_mass[machine.model.body("dm_wrist_camera").id]
    return dict(id=candidate["id"], layout=candidate["layout"], mount_xyz_mm=(machine.origin * 1000).tolist(),
                model_gravity_world_m_s2=machine.model.opt.gravity.tolist(),
                modeled_arm_with_gripper_ex_camera_kg=float(machine.arm_mass - camera_mass),
                modeled_wrist_camera_kg=float(camera_mass), additional_TCP_wrist_accessories_kg=wrist_kg,
                joint_limits_deg=np.degrees(machine.limits).round(6).tolist(), waypoints=waypoints,
                segments=segments, pedestal_at_low_lift=pedestal_clearance(machine), static_at_contact=wrenches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--candidate", action="append", choices=CANDIDATES, help="repeat to select layouts (default both)")
    parser.add_argument("--samples-per-segment", type=int, default=41, help="inclusive uniform joint interpolation samples")
    parser.add_argument("--output", type=Path, default=DOC / "dock-arm.json", help="result JSON path")
    args = parser.parse_args()
    if args.samples_per_segment < 2:
        parser.error("--samples-per-segment must be at least 2")
    layout = json.loads((CAD / "geometry.json").read_text(encoding="utf-8-sig"))
    fit = json.loads((DOC / "fit.json").read_text(encoding="utf-8"))
    by_id = {row["id"]: row for row in fit["candidates"]}
    with (DOC / "mass-adjustments.csv").open(encoding="utf-8-sig", newline="") as stream:
        wrist_kg = sum(float(row["mass_kg"]) for row in csv.DictReader(stream) if row["anchor"] == "arm_end")
    with np.load(CAD / "geometry.npz") as archive:
        mesh = {name: archive[name] for name in archive.files}
    result = {
        "frame": "Origin is the floor below deck center. X forward, Y left, Z up. TCP is dm_end_link.",
        "scope": "Released 24x24 and 24x22 repack. Repack retains the full square deck as a conservative collision mesh. Serviced square and production socket/handle/cable geometry untested.",
        "lift_mount_height_mm": LOW, "fixture_bounds_mm": FIXTURES_MM,
        "work_q_deg": np.degrees(WORK).round(6).tolist(), "initial_IK_seed_deg": SEED_DEG,
        "waypoint_TCP_local_X_in_world": TARGET_X_AXIS, "waypoint_TCP_local_Y_in_world": TARGET_Y_AXIS,
        "samples_per_segment_inclusive": args.samples_per_segment,
        "sample_columns": ["fraction", *[f"J{i}_deg" for i in range(1, 7)], "TCP_X_mm", "TCP_Y_mm", "TCP_Z_mm",
                           "J1_to_TCP_horizontal_radius_mm", "clearance_mm",
                           *[f"J{i}_static_gravity_Nm" for i in range(1, 7)]],
        "force_model": "tau = qfrc_bias - J_transpose * ((wrist_accessories + carried_handle) * world_gravity + world_reaction_on_handle). Weight and reaction at TCP; applied moment is zero. Cable drag, acceleration and collision forces excluded.",
        "handle_kg_when_carried": HANDLE_KG, "joint_rated_Nm": [9, 9, 9, 3, 3, 3],
        "candidates": [evaluate(by_id[name], layout, mesh, wrist_kg, args.samples_per_segment)
                       for name in dict.fromkeys(args.candidate or CANDIDATES)],
    }
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    for row in result["candidates"]:
        torque = row["static_at_contact"]["socket_seat"]["cases"]["extract"]["signed_joint_Nm"][2]
        minimum = min(s["minimum_clearance_mm"] for s in row["segments"])
        print(f"{row['id']}: path clearance {minimum:.2f} mm, elbow extraction {torque:.3f} N m")


if __name__ == "__main__":
    main()
