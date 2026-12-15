"""Maximum horizontal reach, static torque, and chassis clearance on the selected 24 × 22 base."""
import json
import hashlib

import mujoco
import numpy as np
from scipy.optimize import differential_evolution

from check_consumer_lift import COUNTER, FLOOR
from footprint_camera_mass import InstalledArm, P
from footprint_motion import COUNTER_NEAR, FLOOR_NEAR, HOME, at_yaw, segment, solid_witness, yaw_map
from footprint_motion_geometry import DOC, HIGH, LOW, MOUNT, Scene


def full_reach(arm):
    arm.pose(np.zeros(6),900)
    shoulder_axis = arm.data.xanchor[arm.joints[0].id,:2].copy()

    def objective(angles):
        _, tcp = arm.pose(np.r_[0.,angles,0.],900)
        return -np.linalg.norm(tcp[:2]-shoulder_axis)

    opt = differential_evolution(objective,arm.limits[1:5],seed=601,tol=1e-12,polish=True)
    if not opt.success:
        raise RuntimeError(opt.message)
    return np.r_[0.,opt.x,0.], -opt.fun*1000


def clearance(scene, deg):
    cases, sweeps = {}, {}
    for task, h, orig, closer in [("counter",900,np.degrees(COUNTER),COUNTER_NEAR),
                                  ("floor",300,np.degrees(FLOOR),FLOOR_NEAR)]:
        scene.set_height(h)
        scene.set_camera("fixed",[scene.counter] if task=="counter" else [])
        for label,q in [("published",orig),("closer",closer)]:
            tcp=scene.pose(q)
            g=scene.environment()
            cases[task+"_"+label]=dict(q_deg=q.round(4).tolist(),mount_mm=h,
                TCP_xyz_mm=tcp.round(2).tolist(),signed_static_torque_Nm=scene.moments(.5).round(3).tolist(),
                endpoint_min_gap_mm=g["mm"],gap_between=g["pair"],nearest_points_mm=g["points_mm"],
                self_clearance=scene.self_clearance())
        scene.set_camera("fixed")
        grid=yaw_map(scene,deg)
        unfolding=segment(scene,HOME,deg,24,step=2)
        paths={}
        for a in (-90,-45,0,45,90):
            end=at_yaw(deg,a)
            rotate=segment(scene,deg,end,20,step=2)
            tcp=scene.pose(end)
            axis=1000*scene.fk.data.xanchor[scene.fk.joints[0].id]
            heading=np.degrees(np.arctan2(*(tcp-axis)[:2][::-1]))
            endgap=scene.environment()
            paths[str(a)]=dict(tool_heading_deg=round(float(heading),2),endpoint_gap_mm=endgap["mm"],
                closest_parts=endgap["pair"],path_gap_mm=min(unfolding["min_external"]["mm"],rotate["min_external"]["mm"]),
                self_gap_mm=min(unfolding["min_self"]["mm"],rotate["min_self"]["mm"]),
                samples=unfolding["samples"]+rotate["samples"])
        sweeps[str(h)]=dict(mount_mm=h,endpoint_yaw_sampling_deg=2,endpoint_yaw_collision_ranges_deg=grid["collision_deg"],
                            endpoint_yaw_at_least_10mm_deg=grid["at_least_10mm_deg"],fold_extend_then_yaw=paths)
        if h==900:
            q=at_yaw(deg,-90)
            scene.pose(q)
            sweeps[str(h)]["right_side_contact"]=solid_witness(scene,q,h,scene.environment())
    return cases,sweeps


def main():
    installed=InstalledArm(MOUNT)
    q,radius=full_reach(installed)
    scene=Scene()
    scene.set_height(900)
    deg=np.degrees(q)
    tcp=scene.pose(deg).copy()
    zero=scene.moments()
    demand=scene.moments(1.5)
    m=installed.model
    d=installed.data
    check=installed.gravity_comparison(q,900.,1.5)
    difference=abs(check["registered_Nm"]-demand)
    if max(difference)>1e-6:
        raise RuntimeError(f"Independent gravity and Jacobian mismatch {difference}")
    installed.pose(q,900)
    addr=[j.dofadr.item() for j in installed.joints]
    jac=np.zeros((3,m.nv))
    mujoco.mj_forward(m,d)
    old=installed.reference_camera
    mujoco.mj_jac(m,d,jac,None,d.xipos[old],old)
    bare=d.qfrc_bias[addr]-(-m.opt.gravity[2])*installed.reference_camera_mass*jac[2,addr]
    bare_mass=installed.reference_mass-installed.reference_camera_mass
    scaled=demand+bare*(4.5/bare_mass-1)
    datums={f"joint{i}":d.xanchor[j.id].tolist() for i,j in enumerate(installed.joints,start=1)}
    datums.update(mount=[MOUNT[0]/1000,MOUNT[1]/1000,.9],tcp=(tcp/1000).tolist())
    cases,sweeps=clearance(scene,deg)
    result=dict(frame="+X forward, +Y left, +Z up. TCP is the pinned Seeed end_link",
        chassis="selected 24 x 22 in with fixed overview and registered Gemini 305 wrist",mount_origin_low_mm=MOUNT.tolist(),
        step_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (LOW,HIGH)},
        description="1.5 kg point load at TCP is an off-rating chassis stress case",
        wrist_camera_kg=P.WRIST_CAM_KG,wrist_mount_and_lead_kg=P.WRIST_KIT_KG,assembly="Gemini 305 mass at its registered envelope center; printed mount, fasteners and lead at the registered mount centroid.",
        lift_mount_height_mm=900,max_horizontal_TCP_radius_from_J1_mm=radius,TCP_height_above_floor_mm=float(tcp[2]),
        joint_degrees=deg.round(5).tolist(),datums_m=datums,unloaded_signed_Nm=zero.round(4).tolist(),
        signed_demand_per_kg_Nm=((demand-zero)/1.5).round(4).tolist(),loaded_signed_Nm=demand.round(4).tolist(),
        historical_camera_proxy_and_42g_at_TCP_Nm=check["proxy_and_tcp_Nm"].round(4).tolist(),
        motor_rated_Nm=[9,9,9,3,3,3],motor_peak_Nm=[27,27,27,7,7,7],
        potential_energy_check_max_error_Nm=float(max(difference)),sensitivity_scaled_arm_mass_kg=4.5,
        sensitivity_nominal_arm_ex_camera_kg=float(bare_mass),sensitivity_4p5kg_loaded_signed_Nm=scaled.round(4).tolist(),
        task_poses_at_0p5kg=cases,full_reach_clearance=sweeps)
    (DOC/"arm.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(f"Radius {radius:.2f} mm, shoulder torque {demand[1]:.3f} Nm. Verified {len(cases)} endpoints at two lift heights.")


if __name__=="__main__":
    main()
