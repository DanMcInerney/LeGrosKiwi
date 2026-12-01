"""Recompute the 24 × 22 in folded-arm yaw and deployment study."""
import json
import math
import hashlib
import tempfile
from pathlib import Path
from functools import lru_cache

import fcl
import numpy as np
from build123d import CenterOf, Face, Wire, import_step
from scipy.optimize import least_squares

from footprint_motion_geometry import DOC, HIGH, LOW, ORIGINAL, PARK, READY, ROOT, Scene, shift

HOME=np.zeros(6)
RATED=np.array([9,9,9,3,3,3])
HEIGHTS=(300,450,600,750,900)
FLOOR_NEAR=np.array([0,-169.22,-33.04,-71.19,0,0])
COUNTER_NEAR=np.array([0,-90.18,-61.57,46.39,0,0])


def at_yaw(q,a):
    out=q.copy()
    out[0]=a
    return out


def pose_row(s,q):
    s.pose(q)
    row=dict(q_deg=q.tolist(),h_mm=s.h,envelope=s.footprint(),
             tcp_xyz_mm=(1000*s.fk.data.xpos[s.fk.tip]).round(3).tolist(),
             signed_empty_Nm=s.moments().round(3).tolist(),closed_external=s.environment(),
             closed_self=s.self_clearance())
    s.pose(q,57.)
    row.update(open_envelope=s.footprint(),open_external=s.environment(),open_self=s.self_clearance())
    return row


def edge(s, q, sign):
    def at(yaw):
        s.pose(at_yaw(q,sign*yaw))
        return dict(yaw_deg=round(sign*yaw,3),**s.environment())
    result={}
    before=at(0)
    for yaw in range(1,151):
        now=at(yaw)
        for threshold,label in [(10.,"reserve_10mm"),(0.,"contact")]:
            if label in result or now["mm"]>threshold:
                continue
            lo,hi=yaw-1.,float(yaw)
            while hi-lo>.02:
                mid=(lo+hi)/2
                if at(mid)["mm"]>threshold:
                    lo=mid
                else:
                    hi=mid
            result[label]=dict(inner=at(lo),outer=at(hi))
            if label=="contact":
                result["last_clear"]=before
        if "contact" in result:
            break
        before=now
    result["end_if_no_contact_deg"]=sign*150 if "contact" not in result else None
    return result


@lru_cache(maxsize=3)
def cad_parts(path):
    return {p.label:p for p in import_step(path).children}


def solid_witness(s,q,h,gap):
    """Look for a strict interior mesh vertex in the original analytic STEP solid."""
    s.pose(q)
    armname,obs=gap["pair"]
    shapes=cad_parts(LOW if h==300 else HIGH)
    shape=shapes.get(obs)
    if shape is None:  # stock moving stalk after fitting the fixed overview
        src=ROOT/("cad/out/consumer-lift/assembly-low.step" if h==300 else "cad/out/consumer-lift/assembly-high.step")
        shape=shift(cad_parts(src)[obs],obs)
    arm=next(p for p in s.arm if p.name==armname)
    vertices=arm.mesh.vertices@arm.rot.T+arm.xyz
    b=shape.bounding_box()
    vertices=vertices[np.all((vertices>tuple(b.min))&(vertices<tuple(b.max)),axis=1)]
    for point in vertices[::max(1,len(vertices)//5000)]:
        if shape.is_inside(tuple(point),tolerance=1e-6):
            return dict(yaw_deg=q[0], pair=[armname,obs], vertex_inside_STEP_mm=point.round(4).tolist())
    # A narrow shaft can cut through a broad triangle before any of its corners
    # enters the solid. Intersect the original vendor triangle with the STEP.
    result=fcl.CollisionResult()
    fcl.collide(arm.obj,s.rigid[obs].obj,fcl.CollisionRequest(num_max_contacts=64,enable_contact=True),result)
    for index in sorted({c.b1 for c in result.contacts}):
        tri=arm.mesh.triangles[index]@arm.rot.T+arm.xyz
        face=Face(Wire.make_polygon([tuple(v) for v in tri],close=True))
        common=shape.intersect(face)
        for cut in (common or []):
            if cut.area>1e-4:
                witness=cut.center(CenterOf.MASS)
                if shape.is_inside(witness,tolerance=1e-6):
                    return dict(yaw_deg=q[0],pair=[armname,obs],mesh_triangle_index=index,
                                triangle_area_inside_STEP_mm2=round(cut.area,5),
                                triangle_point_inside_STEP_mm=np.round(tuple(witness),4).tolist())
    raise ValueError(f"No enclosed arm vertex at J1={q[0]} for {armname}/{obs}")


def segment(s,start,end,seconds,step=1.,payload=0.):
    """Uniform joint displacement samples with the corresponding minimum-jerk clock."""
    extent=max(abs(end-start))
    intervals=max(1,math.ceil(extent/step))
    worst_external,worst_self=None,None
    max_moments=np.zeros(6)
    for f in np.linspace(0,1,intervals+1):
        q=start+(end-start)*f
        s.pose(q)
        for kind,gap in (("external",s.environment()),("self",s.self_clearance())):
            prior=worst_external if kind=="external" else worst_self
            if prior is None or gap["mm"]<prior["mm"]:
                row=dict(**gap,q_deg=q.round(4).tolist(),fraction=round(float(f),6))
                if kind=="external":worst_external=row
                else:worst_self=row
        max_moments=np.maximum(max_moments,abs(s.moments(payload)))
    return dict(start_q_deg=start.tolist(),end_q_deg=end.tolist(),seconds=seconds,samples=intervals+1,
        max_spacing_deg=round(extent/intervals,4),peak_joint_speed_deg_s=round(1.875*extent/seconds,3),
        min_external=worst_external,min_self=worst_self,peak_absolute_static_Nm=max_moments.round(3).tolist(),
        all_static_demands_within_rated=bool(np.all(max_moments<=RATED)))


def front_pick(s,q):
    """40 mm lift with the same tool orientation at both endpoints."""
    target=s.pose(q)+[0,0,40]
    ref=s.fk.data.xmat[s.fk.tip].reshape(3,3).copy()
    def error(deg):
        angles=q.copy(); angles[1:4]=deg
        pos=s.fk.pose(np.radians(angles),s.h)[1]*1000
        rot=s.fk.data.xmat[s.fk.tip].reshape(3,3)
        return [pos[0]-target[0],pos[2]-target[2],200*(ref.T@rot)[2,0]]
    bounds=np.degrees(s.fk.limits[1:4].T)
    sol=least_squares(error,q[1:4],bounds=bounds,gtol=1e-11,xtol=1e-11,ftol=1e-11)
    if not sol.success or np.linalg.norm(sol.fun)>.01:
        raise ValueError(f"Could not solve pickup lift: {sol.fun}")
    hover=q.copy();hover[1:4]=sol.x
    pieces=dict(empty_park_to_hover=segment(s,PARK,hover,24),
        empty_approach=segment(s,hover,q,5),loaded_local_lift=segment(s,q,hover,5,payload=.5),
        loaded_return_to_park=segment(s,hover,PARK,24,payload=.5))
    s.pose(hover)
    rotation=ref.T@s.fk.data.xmat[s.fk.tip].reshape(3,3)
    error_deg=np.degrees(np.arccos(np.clip((np.trace(rotation)-1)/2,-1,1)))
    return dict(target_q_deg=q.tolist(),hover_q_deg=hover.round(6).tolist(),hover_xyz_mm=target.round(3).tolist(),
        endpoint_orientation_error_deg=float(error_deg),
        segments=pieces)


def yaw_map(s,pose,spacing=2):
    rows=[]
    for a in range(-150,151,spacing):
        s.pose(at_yaw(pose,a)); gap=s.environment()
        rows.append([a,gap["mm"],*gap["pair"]])
    def spans(predicate):
        merged=[]
        for yaw,gap,*_ in rows:
            if predicate(gap):
                if merged and yaw==merged[-1][1]+spacing:
                    merged[-1][1]=yaw
                else:
                    merged.append([yaw,yaw])
        return merged
    return dict(spacing_deg=spacing,collision_deg=spans(lambda gap:gap==0),
                at_least_10mm_deg=spans(lambda gap:gap>=10),
                worst=min(rows,key=lambda r:r[1]),samples=rows)


def write(what):
    with tempfile.NamedTemporaryFile("w",dir=DOC,encoding="utf-8",delete=False) as out:
        out.write(json.dumps(what,indent=2,allow_nan=False)+"\n")
        path=Path(out.name)
    path.replace(DOC/"motion.json")


def run():
    s=Scene()
    s.set_height(300)
    data=dict(chassis="selected compact STEP, 24 in forward / 22 in sideways",
        step_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (LOW,HIGH,ORIGINAL)},
        proposed_ready_command_yaw_deg=[-140,140],tested_catalog_ready_yaw_deg=[-150,150],
        axes="+X forward, +Y left, +Z up; mm, degrees, positive J1 toward left",
        jaw_travel="0 or 57 mm total commanded travel from URDF zero; operating paths empty and closed",
        interpolation="q=q0+(q1-q0)*(10u^3-15u^4+6u^5) where u=t/seconds; zero endpoint velocity and acceleration",
        urdf_limits_deg=np.degrees(s.fk.limits).round(4).tolist(),
        catalog_limits_deg=[[-150,150],[-220,0],[-220,0],[-90,90],[-90,90],[-90,90]],
        poses={name:pose_row(s,q) for name,q in [("home",HOME),("transport",PARK),("ready",READY)]},
        folded_yaw={},yaw_maps={},trajectories={},reach_examples={},joint_slices={})
    # Gripper carriage and guide/bracket clearances can vary between jaw end stops.
    jaw=[]
    for opening in np.linspace(0,57,115):
        s.pose(PARK,opening); jaw.append(dict(opening_mm=float(opening),**s.self_clearance()))
    data["wrist_vs_jaw_sweep"]=min(jaw,key=lambda r:r["mm"])
    for h in HEIGHTS:
        key=str(h)
        s.set_height(h)
        maps=data["yaw_maps"][key]={}
        if h in (300,600,900):
            folded=data["folded_yaw"][key]={}
            for fixture in ("stock","head_only_removed","no_overview","inner","fixed"):
                s.set_camera(fixture)
                sides=folded[fixture]={k:edge(s,HOME,sgn) for k,sgn in (("positive",1),("negative",-1))}
                if h in (300,900) and fixture in ("stock","fixed"):
                    for side,v in sides.items():
                        # Seek a real penetration, as opposed to an FCL distance at touching.
                        sign=1 if side=="positive" else -1
                        yaw=v["contact"]["outer"]["yaw_deg"]+sign*.5
                        test=at_yaw(HOME,yaw);s.pose(test);g=s.environment()
                        v["inside_witness"]=solid_witness(s,test,h,g)
        s.set_camera("fixed")
        maps["ready"]=yaw_map(s,READY)
        if h in (300,600,900):
            for name,q in [("home",HOME),("transport",PARK),("floor_posture",FLOOR_NEAR),
                           ("counter_posture",COUNTER_NEAR)]:
                maps[name]=yaw_map(s,q)
        flows=data["trajectories"][key]={}
        flows["home_to_transport"]=segment(s,HOME,PARK,12)
        flows["transport_to_ready"]=segment(s,PARK,READY,18)
        for angle in (-150,150):
            flows[f"ready_yaw_{angle}"]=segment(s,READY,at_yaw(READY,angle),20)
            end=at_yaw(READY,angle);s.pose(end)
            flows[f"ready_yaw_{angle}"]["endpoint_external"]=s.environment()
            s.pose(end,57)
            flows[f"ready_yaw_{angle}"]["open_endpoint_external"]=s.environment()
        if h in (300,900):
            s.set_camera("stock")
            maps["stock_ready"]=yaw_map(s,READY)
            s.set_camera("inner")
            maps["inner_ready"]=yaw_map(s,READY)
            s.set_camera("fixed")
            target=COUNTER_NEAR if h==900 else FLOOR_NEAR
            examples=data["reach_examples"][key]={}
            s.set_camera("fixed",[s.counter] if h==900 else [])
            data.setdefault("front_pick",{})[key]=front_pick(s,target)
            for a in (-135,-90,-45,0,45,90,135):
                q=at_yaw(target,a)
                ext=[] if a or h==300 else [s.counter]
                s.set_camera("fixed",ext)
                route=segment(s,at_yaw(READY,a),q,24,step=2,payload=.5)
                tcp=s.pose(q)
                examples[str(a)]=dict(tcp_xyz_mm=tcp.round(2).tolist(),endpoint_external=s.environment(),
                    endpoint_self=s.self_clearance(),endpoint_loaded_Nm=s.moments(.5).round(3).tolist(),
                    approach_0p5kg=route)
        print(f"completed clearance at {h} mm",flush=True)
    s.set_height(300);s.set_camera("fixed")
    limits=np.array(data["urdf_limits_deg"])
    limits[:,0]=np.maximum(limits[:,0],np.array(data["catalog_limits_deg"])[:,0])
    limits[:,1]=np.minimum(limits[:,1],np.array(data["catalog_limits_deg"])[:,1])
    for j,(lo,hi) in enumerate(limits):
        rows=[]
        for deg in sorted(set([lo,hi,*np.arange(math.ceil(lo/5)*5,hi,5)])):
            q=READY.copy();q[j]=deg;s.pose(q)
            env,self_gap=s.environment(),s.self_clearance()
            rows.append([round(float(deg),3),env["mm"],self_gap["mm"],env["pair"],self_gap["pair"]])
        data["joint_slices"][f"J{j+1}"]=rows
    # Vary only lift, with stationary compact park. Regenerate the real loop and
    # trip switches at every station, including the six millimetres at each end.
    lift=[]
    for h in sorted(set([300,301,303,306,894,897,899,900,*range(310,900,10)])):
        s.set_height(h);s.pose(PARK);g=s.environment();lift.append([h,g["mm"],*g["pair"]])
    data["lift_with_parked_arm"]=dict(samples=lift,worst=min(lift,key=lambda r:r[1]))
    grid={}
    for h in range(300,901,25):
        s.set_height(h)
        scan=yaw_map(s,READY,5)
        grid[str(h)]={k:v for k,v in scan.items() if k!="samples"}
    data["ready_lift_grid_25mm_5deg"]=grid
    write(data)
    return data


if __name__=="__main__":
    run()
