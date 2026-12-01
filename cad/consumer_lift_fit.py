"""Audit low-pose STEP and through-travel mating geometry; run after consumer_lift.py."""
import argparse
from collections import Counter
import hashlib
from itertools import combinations
import json
from multiprocessing import Pool, freeze_support

from build123d import Pos, import_step
import numpy as np
from scipy.optimize import brentq

from consumer_lift import chain_at, pin
from consumer_lift_export import OUT
from consumer_lift_limits import OP, SWITCHES


def expected_thread(a,b):
    """Only drilled tap minors may overlap smooth screw-shank illustrations."""
    for male,female in ((a,b),(b,a)):
        if ((male.startswith("rail_M5_") and female.startswith("rail_tap_strip_"))
            or (male.startswith("block_CSK_M5_") and female.startswith("guide_block_"))
            or (male.startswith(("housing_M5_","nut_flange_M5_")) and female=="DSG16H_housing")
            or (male.startswith("arm_clamp_M5_") and female.startswith("clamp_tap_plate_"))
            or (male.startswith("bearing_M6_") and female.startswith("bearing_tie_"))
            or (male.startswith("switch_cam_M3") and female=="limit_cam")
            or (male.startswith(("screw_shield_M3","chain_fixed_M5","estop_mount_M5","limit_bracket_M4"))
                and female.startswith("upright_"))):
            return True
    return False


def volume(a,b):
    overlap=a.intersect(b)
    return sum(p.volume for p in overlap) if overlap else 0.


def box_limits(s):
    bounds=s.bounding_box()
    return np.array(tuple(bounds.min)),np.array(tuple(bounds.max))


def run_batch(args):
    worker,count=args
    meta=json.loads((OUT/"geometry.json").read_text())
    info={i["label"]:i for i in meta["parts"]}
    shape={p.label:p for p in import_step(OUT/"assembly-low.step").children}
    low={n:np.array(v["min_mm"]) for n,v in info.items()}
    high={n:np.array(v["max_mm"]) for n,v in info.items()}
    group={n:("moving" if v["group"]=="arm" else v["group"]) for n,v in info.items()}
    mechanisms={s.actuator for s in SWITCHES}
    hits,measures=[],Counter()
    for k,(a,b) in enumerate(combinations(shape,2)):
        if k%count!=worker or "drag_chain" in (a,b) or a in mechanisms or b in mechanisms:
            continue
        if group[a] in {"retained","dock"} and group[b] in {"retained","dock"}:
            continue
        if group[b]=="moving" and group[a]!="moving":
            a,b=b,a
        if np.any((np.minimum(high[a],high[b])-np.maximum(low[a],low[b]))[:2]<.05):
            continue
        if group[a]=="moving" and group[b]!="moving":
            lo=max(0.,low[b][2]-high[a][2]+.05)
            hi=min(600.,high[b][2]-low[a][2]-.05)
            if lo>hi:
                continue
            samples=sorted({lo,hi,(lo+hi)/2,*np.arange(lo+5,hi,30)})
            test="sampled_moving_fixed"
        else:
            if min(high[a][2],high[b][2])-max(low[a][2],low[b][2])<.05:
                continue
            samples=(0,)
            test="relative_static"
        measures[test+"_pairs"]+=1
        for h in samples:
            measures[test+"_booleans"]+=1
            v=volume(Pos(0,0,float(h))*shape[a],shape[b])
            if v>.5:
                if expected_thread(a,b):
                    measures["nominal_tapped_joints"]+=1
                else:
                    hits.append([a,b,round(float(h),2),round(v,3)])
                break
    for h in range(worker*25,601,count*25):
        chain=chain_at(h)
        lo,hi=box_limits(chain)
        for name,part in shape.items():
            if name=="drag_chain":
                continue
            dz=h if group[name]=="moving" else 0
            delta=np.array((0,0,dz))
            if np.any(np.minimum(hi,high[name]+delta)-np.maximum(lo,low[name]+delta)<.05):
                continue
            measures["chain_booleans"]+=1
            v=volume(chain,Pos(0,0,dz)*part)
            if v>.5:
                hits.append(["drag_chain",name,h,round(v,3)])
    for idx,switch in enumerate(SWITCHES):
        if idx%count!=worker:
            continue
        # Regenerate the real-width roller and fork at contact, both approach
        # directions, the dwell, both mechanical stops, and mid-stroke.
        poses={295.,300.,600.,900.,905.,*(min(905.,max(295.,switch.trip+switch.sign*d))
                for d in (-3,-1,0,.5,1,2,3,4,5,6,7))}
        for h in sorted(poses):
            actuator=switch.mechanism(h)
            lo,hi=box_limits(actuator)
            for name,part in shape.items():
                if name in mechanisms or name=="drag_chain":
                    continue
                dz=h-300 if group[name]=="moving" else 0
                delta=np.array((0,0,dz))
                if np.any(np.minimum(hi,high[name]+delta)-np.maximum(lo,low[name]+delta)<.01):
                    continue
                measures["switch_actuator_booleans"]+=1
                v=volume(actuator,Pos(0,0,dz)*part)
                if v>.1:
                    hits.append([switch.actuator,name,h,round(v,3)])
            if abs(h-switch.trip)<1e-9:
                actual=actuator.distance_to(Pos(0,0,h-300)*shape["limit_cam"])
                if actual>.01:
                    hits.append([switch.actuator,"roller misses cam at calibrated OP",h,round(actual,4)])
    return hits,measures


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers",type=int,default=4)
    args=parser.parse_args()
    if args.workers <1:
        parser.error("workers must be positive")
    with Pool(args.workers) as pool:
        results=pool.map(run_batch,[(i,args.workers) for i in range(args.workers)])
    issues=sorted(i for hit,_ in results for i in hit)
    measures=sum((m for _,m in results),Counter())
    shape={p.label:p for p in import_step(OUT/"assembly-low.step").children}
    stop_checks=[]
    for label,command,end,penetration in (("positive_stop_0",0,-5,-5.5),("positive_stop_1",600,605,605.5)):
        plate,stop=shape["carriage_plate"],shape[label]
        gap=(Pos(0,0,command)*plate).distance_to(stop)
        contact=(Pos(0,0,end)*plate).distance_to(stop)
        excess=volume(Pos(0,0,penetration)*plate,stop)
        stop_checks.append(dict(label=label,command_gap_mm=round(gap,4),at_stop_gap_mm=round(contact,4),
                                penetration_0p5_mm_volume_mm3=round(excess,4)))
        if abs(gap-5)>.01 or contact>.01 or excess<1:
            issues.append([label,"stop datum mismatch",command])
    gauge=pin("y",(57.5,-155.4,946),8,58.25)
    lock_overlap=volume(gauge,shape["upright_1"])+volume(gauge,Pos(0,0,600)*shape["service_lock_tang"])
    if lock_overlap>.01:
        issues.append(["service_lock_tang","service pin obstruction",round(lock_overlap,4)])
    switches=[]
    for s in SWITCHES:
        inner=s.trip+s.sign*8
        release=brentq(lambda h:s.top(h)-OP-.5,min(inner,s.trip),max(inner,s.trip))
        stop=295 if s.end==0 else 905
        samples=np.linspace(stop,inner,241)
        heights=np.array([s.top(float(h)) for h in samples])
        dwell=OP-s.top(stop)
        if (abs(s.top(s.trip)-OP)>1e-6 or not (0<dwell<.55)
                or np.min(np.diff(heights))<-.001 or s.top(inner)<OP+.5):
            issues.append([s.actuator,"operating position, return or dwell mismatch"])
        switches.append(dict(label=s.actuator,channel=("normal_feedback","directional_final")[s.channel],
                             arm_height_at_nominal_operation_mm=s.trip,
                             arm_height_at_maximum_differential_release_mm=round(release,3),
                             roller_depression_beyond_operation_at_steel_stop_mm=round(dwell,3)))
    report=dict(method="OpenCascade B-rep intersection volumes in mm3. Rigid overlapping XY pairs checked at ends and midpoint of possible Z overlap and at up to 30 mm spacing. Flexible chain rebuilt at 25 mm lift increments; four roller mechanisms articulated across their ramps and both steel stops. Pre-existing chassis-to-chassis pairs omitted.",
                tolerance_mm3=.5, mesh_arm_excluded="native vendor base plate included; articulated links use separate URDF collision checks",
                counts=measures,positive_stop_checks=stop_checks,parked_service_pin_overlap_mm3=round(lock_overlap,4),
                roller_switches=dict(part="Omron D2F-01FL2-D",source="https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf",
                    nominal_OP_mm=13,OP_tolerance_mm=2,free_position_max_mm=16.5,
                    minimum_overtravel_mm=.55,maximum_differential_mm=.5,transverse_slot_adjustment_mm=[-3,3],
                    independent_vertical_adjustment_mm=[-4,4],channels=switches,
                    calibration="The catalog operating height tolerance exceeds the nominal 0.35 mm dwell. Gauge and adjust each switch transversely, then set its trip with the independent vertical slots and verify the order and release by hand before power. Roller axle motion uses an inferred hinge pivot and the catalog operating and maximum free positions."),
                unexpected=issues)
    path=OUT/"mechanical-fit.json"
    path.write_text(json.dumps(report,indent=2),encoding="utf8")
    checksums=OUT/"sha256.txt"
    entries=[line for line in checksums.read_text().splitlines() if not line.endswith("  mechanical-fit.json")]
    entries.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  mechanical-fit.json")
    checksums.write_text("\n".join(entries)+"\n",encoding="utf8")
    print(json.dumps(report,indent=2))
    if issues:
        raise SystemExit(1)


if __name__=="__main__":
    freeze_support()
    main()
