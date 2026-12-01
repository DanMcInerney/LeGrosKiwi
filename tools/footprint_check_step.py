"""Open CASCADE spot and collision checks on repacked low STEP assemblies (millimetres)."""
import argparse
import itertools
import json
from pathlib import Path

import numpy as np
from build123d import Color, Compound, Pos, Rot, export_step, import_step
import footprint_fit as F
import parts as K


def map_shape(obj,t):
    x,y=t["pivot_xy"]
    return Pos(t["dx"]+x,t["dy"]+y,t["dz"])*Rot(0,0,t["yaw_deg"])*Pos(-x,-y,0)*obj


def guide(which,tip):
    sign=1 if which.endswith("left") else -1
    origin=np.array([-312.8,sign*49])
    u=np.array([110,sign*40])/np.hypot(110,40)
    n=np.array([-40,sign*110])/np.hypot(110,40)
    end=origin+u*np.hypot(110,40)
    pts=[origin,end,end+tip*n,end-45*u+19*n,origin+19*n]
    # Mirroring reverses winding; build123d extrudes along the profile normal.
    p=K.prism_xy(pts if sign==1 else pts[::-1],12,101)
    b=p.bounding_box()
    if abs(b.min.Z-12)>.001 or abs(b.max.Z-101)>.001: raise ValueError("Dock guide elevation")
    return p


def solids(source,row):
    T=row["transforms_by_label"]
    shapes={}
    for label,obj in source.items():
        if label=="deck":continue
        if "stacked" in row["layout"] and label.startswith("funnel_block"): obj=guide(label,8)
        shapes[label]=map_shape(obj,T[label])
    return shapes


def volume(a,b):
    common=a.intersect(b)
    return sum(p.volume for p in common) if common else 0.


def check(shapes,row):
    T=row["transforms_by_label"]
    bounds={}
    for n,obj in shapes.items():
        b=obj.bounding_box();bounds[n]=(np.array(tuple(b.min)),np.array(tuple(b.max)))
    counts=0;hits=[]
    for a,b in itertools.combinations(shapes,2):
        ta,tb=T[a],T[b]
        same=all(ta[k]==tb[k] for k in ("dx","dy","dz","yaw_deg"))
        if same and not ta["yaw_deg"]:continue
        alo,ahi=bounds[a];blo,bhi=bounds[b]
        if np.any((np.minimum(ahi,bhi)-np.maximum(alo,blo))[:2]<.05):continue
        am=F.META[a]["group"] in ("moving","arm")
        bm=F.META[b]["group"] in ("moving","arm")
        if bm and not am:
            a,b=b,a;alo,ahi,blo,bhi=blo,bhi,alo,ahi;am,bm=bm,am
        if am and not bm:
            start=max(0.,blo[2]-ahi[2]+.05);end=min(600.,bhi[2]-alo[2]-.05)
            if start>end:continue
            zs=sorted({start,end,(start+end)/2,*np.arange(start+5,end,25)})
        else:
            if min(ahi[2],bhi[2])-max(alo[2],blo[2])<.05:continue
            zs=(0.,)
        for z in zs:
            counts+=1
            v=volume(Pos(0,0,z)*shapes[a],shapes[b])
            if v>.5:
                hits.append([a,b,round(z,3),round(v,3)]);break
    dock=[]
    for angle in (-1.,0.,1.):
        offsets=(-4.,0.,4.) if angle==0 else (-4.,4.)
        for side in offsets:
            best=1e4;pair=None;maximum_volume=0.
            # End and two near-mouth positions cross-check the continuous projection sweep.
            for x in (0.,15.,45.,90.,140.):
                move=Pos(x,side,0)*Rot(0,0,angle)
                for lab,w in (("wheel_pod_1","funnel_block_left"),("wheel_pod_2","funnel_block_right")):
                    pose=move*shapes[lab]
                    d=pose.distance_to(shapes[w])
                    if d<1e-6: maximum_volume=max(maximum_volume,volume(pose,shapes[w]))
                    if d<best:best=d;pair=[lab,w,x]
            dock.append(dict(yaw_deg=angle,side_mm=side,gap_mm=round(best,3),maximum_overlap_mm3=round(maximum_volume,3),pair=pair))
    return dict(changed_pair_intersection_calls=counts,unexpected_intersections=hits,dock_spot_checks=dock,
                tread_to_positive_stop_mm=round(shapes["wheel_3"].distance_to(shapes["positive_stop_0"]),3),
                backer_to_rear_pod_mm=round(shapes["stay_backer_1"].distance_to(shapes["wheel_pod_2"]),3))


def service_pack_checks(parts,row):
    """Interrogate the reimported fresh deck, real supports and explicit screw-height gauges."""
    for obj in parts.values(): obj.parent=None
    pack=parts["battery"];deck=parts["concept_deck"]
    runners=[parts[f"pack_runner_{i}"] for i in range(2)]
    stack=[v for n,v in parts.items() if n.startswith("pod_head_keepout_")]
    if len(stack)!=16:raise ValueError("Incomplete head allowance")
    cable=K.box(-244.7,-214.7,-38.5,38.5,161,219)
    temp=K.box(-244,-214,15.5,104.5,130,168)
    inserts=[p for n,p in parts.items() if n.startswith("rear_stop_extension")]
    temp_holes=[(-229.,35.),(-229.,85.)]
    foot_check=[]
    for runner in runners:
        foot_check.append(dict(deck_seat_mm2=round(volume(Pos(0,0,-.1)*runner,deck)/.1,2),
                               pack_seat_mm2=round(volume(Pos(0,0,.1)*runner,pack)/.1,2),
                               pod_head_gap_mm=round(min(runner.distance_to(p) for p in stack),3)))
    groups={F.LIFT:"upright_0",F.PACK:"battery",F.BLOCKS:"battery_block_0",F.LIDAR:"lidar",F.DOCK:"dock_keel",
            **{F.W0+i:f"wheel_{i}" for i in range(4)}}
    bores=[];pilot_skin=[];temp_lig=[];temp_edge=[]
    outline=F.deck_shape(row["length_mm"],row["width_mm"])
    for role,x,y,d,g in F.named_holes():
        t=row["transforms_by_label"][groups[g]]
        x+=t["dx"];y+=t["dy"]
        z=118.01 if role.startswith("lidar") else 112.01
        bore=Pos(x,y,0)*K.cyl_z(d-.08,129.99-z,z)
        bores.append(volume(bore,deck))
        if role.startswith("lidar"):
            gauge=Pos(x,y,0)*K.cyl_z(d-.08,5.98,112.01)
            pilot_skin.append(volume(gauge,deck)/gauge.volume)
        temp_lig.extend(np.hypot(x-u,y-v)-(4+d)/2 for u,v in temp_holes)
    temp_edge=[outline.boundary.distance(F.Point(x,y))-2 for x,y in temp_holes]
    close=min(min(pack.distance_to(p) for p in stack), 1e4)
    from math import isclose
    if (max(bores)>.01 or min(pilot_skin)<.999 or not isclose(close,3,abs_tol=.01)
            or min(p["deck_seat_mm2"] for p in foot_check)<2599
            or min(p["pack_seat_mm2"] for p in foot_check)<2599
            or max(p.distance_to(pack) for p in inserts)>.01
            or max(p.distance_to(parts["connector_stand"]) for p in inserts)>.01
            or max(volume(cable,p) for p in [pack,*inserts])>.01):
        raise ValueError(("24-inch support & bore checks",bores,foot_check,close))
    return dict(active_holes_checked=len(bores),maximum_drill_gauge_intersection_mm3=round(max(bores),4),
                lidar_pilots_minimum_underside_witness_ratio=round(min(pilot_skin),4),runners=foot_check,
                case_to_top_pod_head_allowance_mm=round(close,3),
                connector_body_to_case_mm=round(pack.distance_to(parts["robot_connector_body"]),3),
                remaining_clearance_after_30mm_tail_mm=round(pack.distance_to(cable),3),
                rear_stop_to_pack_mm=[round(p.distance_to(pack),3) for p in inserts],
                rear_stop_to_stand_mm=[round(p.distance_to(parts["connector_stand"]),3) for p in inserts],
                temporary_rear_block=dict(bounds_mm=[[-244,15.5,130],[-214,104.5,168]],pilot_xy_mm=temp_holes,
                    pack_contact_mm=round(temp.distance_to(pack),3),pod_head_gap_mm=round(min(temp.distance_to(p) for p in stack),3),
                    minimum_pilot_to_active_hole_rim_mm=round(min(temp_lig),3),minimum_pilot_rim_to_edge_mm=round(min(temp_edge),3)))


def export_reference(source,shapes,row,path):
    T=row["transforms_by_label"]
    parts=list(shapes.values())
    for name,obj in shapes.items():
        obj.label=name;obj.color=source[name].color
    outline=F.deck_shape(row["length_mm"],row["width_mm"])
    deck=K.prism_xy(list(outline.exterior.coords)[:-1],112,130)
    groups={F.LIFT:"upright_0",F.PACK:"battery",F.BLOCKS:"battery_block_0",F.LIDAR:"lidar",F.DOCK:"dock_keel",
            **{F.W0+i:f"wheel_{i}" for i in range(4)}}
    for role,x,y,d,g in F.named_holes():
        t=T[groups[g]]
        lo=118 if role.startswith("lidar") else 111
        deck-=Pos(x+t["dx"],y+t["dy"],0)*K.cyl_z(d,131-lo,lo)
    deck.label="concept_deck";deck.color=source["deck"].color;parts.append(deck)
    def box_part(name,bounds,color):
        p=K.box(*bounds);p.label=name;p.color=Color(color);parts.append(p)
    for i,pad in enumerate(row["pack_supports"]):
        x,y=pad["center_xy_mm"];box_part("pack_runner_"+str(i),(x-65,x+65,y-10,y+10,130,140),"#b99a70")
    x=T["dock_keel"]["dx"]
    for y in (-62,62):
        box_part("rear_stop_extension_"+str(y),(x-240,x-214,y-3,y+3,140,168),"#aaa397")
    # Tray and feet are design reservations. Undrilled interfaces require the as-built items.
    x=5+T["electronics_zone_left"]["dx"];y=181+T["electronics_zone_left"]["dy"]
    if "stacked" in row["layout"]:
        box_part("upper_tray_reservation",(x-60,x+60,y-115,y+115,209,215),"#b6bec2")
    if row["id"]=="24x24-serviced":
        for i,(role,x,y,_,_) in enumerate(F.named_holes()):
            if role=="wheel pod":
                gauge=Pos(x,y,0)*K.cyl_z(11,7,130)
                gauge.label=f"pod_head_keepout_{i:02}"
                gauge.color=Color("#797f84");parts.append(gauge)
    export_step(Compound(label="Prospective "+row["id"]+" low mount; arm mounting plate",children=parts),path)
    reread={p.label:p for p in import_step(path).children}
    if len(reread)!=len(parts): raise ValueError("STEP round trip")
    for n in ("funnel_block_left","funnel_block_right"):
        b=reread[n].bounding_box()
        if abs(b.min.Z-12)>.001 or abs(b.max.Z-101)>.001:raise ValueError("Dock guide STEP elevation")
    return reread


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--export",type=Path,help="Optional 24x22 concept STEP (arm mounting plate)")
    a=p.parse_args()
    j=json.loads((F.OUT/"fit.json").read_text())
    source={p.label:p for p in import_step(F.CAD/"assembly-low.step").children}
    # Imported items are AnyTree children. Detach them so moving a single part never
    # recursively copies the entire 342-product assembly via its parent pointer.
    for obj in source.values(): obj.parent=None
    if len(source)!=342:raise ValueError("Unexpected input assembly revision")
    service=j["serviced_reference"]
    smodel=solids(source,service)
    service_results=check(smodel,service)
    service_file=F.OUT/"concept-24x24-serviced.step"
    reloaded=export_reference(source,smodel,service,service_file)
    service_results["assembly_nodes_including_16_head_gauges"]=len(reloaded)
    service_results["pack_and_deck"]=service_pack_checks(reloaded,service)
    checks={}
    for row in j["candidates"]:
        if row["id"]=="24x24":continue
        model=solids(source,row)
        checks[row["id"]]=check(model,row)
        if a.export and row["id"]=="24x22":export_reference(source,model,row,a.export)
        print(row["id"],checks[row["id"]]["unexpected_intersections"],flush=True)
    # A sharply-defined centered collision on the original 38 mm guides.
    retained=[]
    for W in (609.6,596.9,584.2,571.5,558.8):
        pod=Pos(0,(W-609.6)/2,0)*source["wheel_pod_1"]
        rail=source["funnel_block_left"]
        retained.append(dict(width_mm=W,gap_mm=round(pod.distance_to(rail),3),overlap_mm3=round(volume(pod,rail),3)))
    result=dict(input_nodes=len(source),method="Open CASCADE cross-group booleans for changed relative transforms of STEP components, low pose and up to 25 mm lift steps through feasible overlapping Z bands. New deck interfaces, service allowances, articulated arm links and flexible loom are separately screened in plan. Compact rows use the 8 mm tapered guide tips.",stock_dock_centered=retained,candidates=checks,serviced_reference=service_results)
    (F.OUT/"step-check.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    if service_results["unexpected_intersections"] or any(r["unexpected_intersections"] for r in checks.values()):raise SystemExit(1)


if __name__=="__main__":main()
