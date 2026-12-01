"""Find maximum horizontal TCP radius and calculate static B601-DM joint torques."""
import csv
import json

import mujoco
import numpy as np
from scipy.optimize import differential_evolution

from check_consumer_lift import COUNTER, FLOOR, Machine, ROOT
from consumer_lift import chain_at


def right_side_chain_witness(machine, extended):
    """Confirm a physical mesh vertex inside the full-height chain B-rep."""
    q = extended.copy()
    q[0] = -np.pi/2
    machine.pose(q, 900)
    m, d = machine.model, machine.data
    solid = chain_at(600)
    bounds = solid.bounding_box()
    for geom in machine.links:
        if m.body(m.geom_bodyid[geom]).name != "dm_link2":
            continue
        mesh = m.geom_dataid[geom]
        start = m.mesh_vertadr[mesh]
        vertices = m.mesh_vert[start:start + m.mesh_vertnum[mesh]]
        world = 1000 * (vertices @ d.geom_xmat[geom].reshape(3, 3).T + d.geom_xpos[geom])
        within = np.all((world >= tuple(bounds.min)) & (world <= tuple(bounds.max)), axis=1)
        for vertex in world[within]:
            if solid.is_inside(tuple(vertex)):
                return vertex.round(5).tolist()
    raise RuntimeError("No arm vertex inside raised cable carrier at -90 degrees")


def cad_checks(extended, wrist):
    folder = ROOT / "cad/out/consumer-lift"
    layout = json.loads((folder / "geometry.json").read_text(encoding="utf-8"))
    with np.load(folder / "geometry.npz") as mesh:
        machine = Machine(layout["arm_origin_mm"], layout["parts"], mesh)
    m, d = machine.model, machine.data
    jac = np.zeros((3, m.nv))
    dofs = [j.dofadr.item() for j in machine.joints]
    cases = {}
    for task, h, published, shorter in [
        ("counter", 900, COUNTER, [-90.18, -61.57, 46.39]),
        ("floor", 300, FLOOR, [-169.22, -33.04, -71.19]),
    ]:
        surfaces = {k: m.geom("external_" + k).id for k in (["floor", "counter"] if task == "counter" else ["floor"])}
        for label, q in [("published", published), ("closer", np.deg2rad([0, *shorter, 0, 0]))]:
            _, tcp = machine.pose(q, h)
            mujoco.mj_forward(m, d)
            mujoco.mj_jac(m, d, jac, None, tcp, machine.tip)
            torques = d.qfrc_bias[dofs] - (.5 + wrist) * m.opt.gravity[2] * jac[2, dofs]
            gap, pair = machine.clearance(surfaces)
            cases[task + "_" + label] = dict(q_deg=np.degrees(q).round(3).tolist(), mount_mm=h,
                TCP_xyz_mm=(1000 * tcp).round(2).tolist(), signed_static_torque_Nm=torques.round(3).tolist(),
                endpoint_min_gap_mm=gap, gap_between=pair)
    at_height = 900
    # Find the sectors where an extended endpoint touches the release chassis.
    # Keep the yaw actual to the joint; the tool direction is reported separately.
    hits = []
    paths = {}
    for yaw in sorted(set(range(-150, 151, 2)) | {-45, 45}):
        q = extended.copy()
        q[0] = np.deg2rad(yaw)
        _, tcp = machine.pose(q, at_height)
        gap, pair = machine.clearance()
        if gap <= 0:
            hits.append(yaw)
        if yaw in (0, -45, 45, -90, 90):
            heading = np.degrees(np.arctan2(*(tcp[:2] - machine.origin[:2])[::-1]))
            route = []
            # Start folded facing forward. Try extending forward, then yawing.
            for t in np.linspace(0, 1, 51):
                straight = extended * t
                machine.pose(straight, at_height)
                route.append(machine.clearance()[0])
            for t in np.linspace(0, 1, 51):
                turn = extended.copy()
                turn[0] = t * q[0]
                machine.pose(turn, at_height)
                route.append(machine.clearance()[0])
            paths[str(yaw)] = dict(tool_heading_deg=round(float(heading), 2), endpoint_gap_mm=gap,
                                   closest_parts=list(pair), path_gap_mm=min(route), samples=len(route))
    return cases, dict(mount_mm=at_height, yaw_sampling="2 degrees plus +/-45 degrees",
                       endpoint_yaw_with_collision_deg=hits, fold_extend_then_yaw=paths,
                       link2_vertex_inside_raised_chain_at_minus90_mm=right_side_chain_witness(machine, extended))


def main():
    with (ROOT / "docs/footprint/mass-adjustments.csv").open(encoding="utf-8", newline="") as f:
        wrist = sum(float(row["mass_kg"]) for row in csv.DictReader(f) if row["anchor"] == "arm_end")
    machine = Machine([205, 0, 300])
    m, d = machine.model, machine.data
    machine.pose(np.zeros(6), 900)
    shoulder_axis = d.xanchor[machine.joints[0].id, :2].copy()

    def evaluate(angles):
        # J1 rotates the assembly about vertical. J6 rolls about the tool axis.
        q = np.r_[0., angles, 0.]
        _, tcp = machine.pose(q, 900)
        return -np.linalg.norm(tcp[:2] - shoulder_axis)

    opt = differential_evolution(evaluate, machine.limits[1:5], seed=601,
                                 tol=1e-12, polish=True)
    if not opt.success:
        raise RuntimeError(opt.message)
    q = np.r_[0., opt.x, 0.]
    _, tcp = machine.pose(q, 900)
    mujoco.mj_forward(m, d)
    addr = [j.dofadr.item() for j in machine.joints]
    gravity = -m.opt.gravity[2]
    jac = np.zeros((3, m.nv))
    mujoco.mj_jac(m, d, jac, None, tcp, machine.tip)
    per_kg = gravity * jac[2, addr]
    unloaded = d.qfrc_bias[addr].copy() + wrist * per_kg
    payload = 1.5
    torques = unloaded + payload * per_kg

    def energy(q_eval):
        _, tip = machine.pose(q_eval, 900)
        return gravity * (np.dot(m.body_mass, d.xipos[:, 2]) + (payload + wrist) * tip[2])

    increments = 1e-5 * np.eye(6)
    fd = np.array([(energy(q + inc) - energy(q - inc)) / 2e-5 for inc in increments])
    if not np.allclose(fd, torques, atol=1e-6, rtol=0):
        raise RuntimeError(f"Potential-energy and Jacobian checks disagree: {fd - torques}")
    machine.pose(q, 900)
    cam = m.body("dm_wrist_camera").id
    cam_jac = np.zeros((3, m.nv))
    mujoco.mj_jac(m, d, cam_jac, None, d.xipos[cam], cam)
    camera_torque = gravity * m.body_mass[cam] * cam_jac[2, addr]
    arm_only = machine.arm_mass - m.body_mass[cam]
    accessories = camera_torque + wrist * per_kg
    alternate_torques = (unloaded - accessories) * 4.5 / arm_only + accessories + payload * per_kg
    datums = {f"joint{n}": d.xanchor[joint.id].tolist() for n, joint in enumerate(machine.joints, start=1)}
    datums["mount"] = [*machine.origin[:2], .900]
    datums["tcp"] = tcp.tolist()
    cases, sweep = cad_checks(q, wrist)
    result = {
        "frame": "+X forward, +Y left, +Z up, TCP at the pinned Seeed end_link",
        "description": "1.5 kg point load at gripped TCP is an off-rating chassis stress case",
        "assembly": "pinned Seeed URDF, fitted gripper, 25 g wrist camera and installed wrist bracket/lead allowance",
        "wrist_bracket_and_lead_kg": wrist,
        "lift_mount_height_mm": 900,
        "max_horizontal_TCP_radius_from_J1_mm": float(-opt.fun * 1000),
        "TCP_height_above_floor_mm": float(tcp[2] * 1000),
        "joint_degrees": np.degrees(q).round(5).tolist(),
        "datums_m": datums,
        "unloaded_signed_Nm": unloaded.round(4).tolist(),
        "signed_demand_per_kg_Nm": per_kg.round(4).tolist(),
        "loaded_signed_Nm": torques.round(4).tolist(),
        "motor_rated_Nm": [9, 9, 9, 3, 3, 3],
        "motor_peak_Nm": [27, 27, 27, 7, 7, 7],
        "potential_energy_check_max_error_Nm": float(max(abs(fd - torques))),
        "sensitivity_scaled_arm_mass_kg": 4.5,
        "sensitivity_nominal_arm_ex_camera_kg": float(arm_only),
        "sensitivity_4p5kg_loaded_signed_Nm": alternate_torques.round(4).tolist(),
        "task_poses_at_0p5kg": cases,
        "full_reach_clearance": sweep,
    }
    out = ROOT / "docs/footprint/arm.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
