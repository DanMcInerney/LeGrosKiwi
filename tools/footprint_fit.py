"""Fit a rigidly repacked consumer side lift to chamfered rectangular decks (mm)."""
import argparse
import csv
import hashlib
import itertools
import json
import os
from pathlib import Path
import sys

import numpy as np
from scipy.optimize import brentq, linprog
from shapely import MultiPoint, Point, Polygon, box
from shapely.affinity import translate, rotate

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "cad"))
import params as P

CAD = ROOT / "cad/out/consumer-lift"
OUT = ROOT / "docs/footprint"
SELECTED = ROOT / "cad/out/24x22"
FOLDED_REFERENCE = Path(os.environ.get("KIWI_FOLDED_REFERENCE", CAD / "private/arm-low.npz"))
META = {s["label"]: s for s in json.loads((CAD / "geometry.json").read_text())["parts"]}
N = np.array([[1,0],[0,1],[-1,0],[0,-1],[1,1],[-1,1],[-1,-1],[1,-1]], float)
N[4:] /= np.sqrt(2)
OPPOSITE = [2,3,0,1,6,7,4,5]
LEG = P.WHEEL_REACH * 2 + P.POD_INSET * 2
CORNERS = [(1,1),(-1,1),(-1,-1),(1,-1)]
# Rigid assembly translations. Rack, battery and electronics locations are solved in XY.
LIFT, PACK, LEFT, RIGHT, LIDAR, DOCK, W0, W1, W2, W3, BLOCKS, LOOPS = range(12)
NVAR = 10
Z_BANDS = (0,12,42,72,98,105.65,112,129.99,138,140,152,168,192,200,217,233,255,275,294,320,351,391)
KEEP = 2.0
WASHER_RADIUS = 5.5
HEAD_STACK = 7.0
TERMINAL_CLEAR = 40.0
TAIL = 30.0
PIVOTS = {"electronics_zone_left":(5,181), "electronics_zone_right":(173,-10)}


def selected_layout():
    fit = json.loads((OUT / "fit.json").read_text(encoding="utf-8"))
    return next(row for row in fit["candidates"] if row["id"] == "24x22")


def group(name):
    if name.startswith(("wheel_", "motor_output_", "bearing_", "hub_adapter_")) and META[name]["group"]=="retained":
        return W0+int(name.rsplit("_",1)[1])
    if name in ("battery_block_0","battery_block_2"):
        return BLOCKS
    if name.startswith("strap_loop"):
        return LOOPS
    if name.startswith("battery"):
        return PACK
    if name in PIVOTS:
        return LEFT if name.endswith("left") else RIGHT
    if name.startswith("lidar"):
        return LIDAR
    if name.startswith(("dock_", "funnel_", "connector_stand", "robot_connector", "rear_camera")):
        return DOCK
    return LIFT


def deck_shape(L,W):
    x,y=L/2,W/2
    return Polygon([(x,y-LEG),(x-LEG,y),(-x+LEG,y),(-x,y-LEG),
                    (-x,-y+LEG),(-x+LEG,-y),(x-LEG,-y),(x,-y+LEG)])


def clips(v,f):
    """Project triangles clipped at horizontal planes; eight support directions bound each slab."""
    edges=np.unique(np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
    a,b=v[edges[:,0]],v[edges[:,1]]
    zs = v[:,2]
    planes={}
    for z in Z_BANDS:
        mask=(np.minimum(a[:,2],b[:,2])<z)&(np.maximum(a[:,2],b[:,2])>z)
        u,w=a[mask],b[mask]
        planes[z]=u[:,:2]+(w[:,:2]-u[:,:2])*((z-u[:,2])/(w[:,2]-u[:,2]))[:,None]
    out={}
    for i,(lo,hi) in enumerate(zip(Z_BANDS,Z_BANDS[1:])):
        if zs.max()<=lo+.015 or zs.min()>=hi-.015:
            continue
        points=np.vstack([v[(zs>=lo)&(zs<=hi),:2],planes[lo],planes[hi]])
        if len(points):
            out[i]=(points@N.T).max(axis=0)
    return out


def named_holes():
    holes=[]
    with (ROOT/"cad/out/deck_holes.csv").open() as src:
        for r in list(csv.reader(src))[1:]:
            x,y,d=map(float,r[:3]); role=r[3]
            if role=="wheel pod": g=W0+CORNERS.index((np.sign(x),np.sign(y)))
            elif role.startswith("battery block"):
                g=BLOCKS if abs(y)>100 else PACK
                if g==BLOCKS: y+=60
            elif role.startswith("strap loop"): continue  # Eyes on the tops of the two wood stops.
            elif role.startswith("lidar"): g=LIDAR
            elif role in ("connector stand","dock keel"): g=DOCK
            else: continue
            holes.append((role,x,y,d,g))
    for x,y,d in json.loads((CAD/"cad-validation.json").read_text())["deck_through_bolts"]:
        holes.append(("lift anchor",x,y,d,LIFT))
    return holes


def section_polygon(v,f,low,high):
    if v[:,2].min()>high or v[:,2].max()<low: return None
    a,b=v[f[:,[0,1,1,2,2,0]].reshape(-1,2)].transpose(1,0,2)
    points=[v[(v[:,2]>=low)&(v[:,2]<=high),:2]]
    for z in (low,high):
        valid=(np.minimum(a[:,2],b[:,2])<z)&(np.maximum(a[:,2],b[:,2])>z)
        u,w=a[valid],b[valid]
        points.append(u[:,:2]+(w[:,:2]-u[:,:2])*((z-u[:,2])/(w[:,2]-u[:,2]))[:,None])
    return MultiPoint(np.vstack(points)).convex_hull


def swept_bands(bands):
    # A slab remains occupied at higher lift positions anywhere up to 600 mm above it.
    # All service obstacles here end below z391, inside that stroke.
    return {i:np.max([h for j,h in bands.items() if j<=i],axis=0)
            for i in range(len(Z_BANDS)-1) if any(j<=i for j in bands)}


def rectangular_record(name,g,geom,zlo,zhi):
    support=(np.asarray(geom.exterior.coords)@N.T).max(axis=0)
    bands={i:support for i,(lo,hi) in enumerate(zip(Z_BANDS,Z_BANDS[1:]))
           if zlo<hi-.01 and zhi>lo+.01}
    return (name,g,bands,geom)


class Layout:
    def __init__(self,compact=False):
        self.compact=compact
        self.records=[]
        self.dock_sections={}
        self.holes=named_holes()
        self.base_geometry={}
        with np.load(CAD/"geometry.npz") as meshes:
            for name,p in META.items():
                if name=="deck": continue
                v=meshes[name+"__vertices"].astype(float)
                if compact and name.startswith("funnel_block"):
                    sign=1 if name.endswith("left") else -1
                    normal=np.array([-40,sign*110])/np.hypot(40,110)
                    datum=np.array([-312.8,sign*49])
                    v[:,:2]-=.5*np.outer((v[:,:2]-datum)@normal,normal)
                poly=MultiPoint(v[:,:2]).convex_hull
                self.base_geometry[name]=poly
                if name.startswith(("wheel_", "motor_output_", "hub_adapter_", "bearing_")) and p["group"]=="retained" and name.endswith(("_1","_2")):
                    for low,high,kind in [(12,101,"guide"),(0,12,"board")]:
                        section=section_polygon(v,meshes[name+"__faces"],low,high)
                        if section is not None: self.dock_sections[name,kind]=section
                if p["min_mm"][2]>=Z_BANDS[-1] or name.startswith(("rail_M5","tie_CSK","tap_strip","tie_spacer","cross_M6_sleeve","crossing_sleeve","stop_sleeve")):
                    continue
                if name.startswith("strap_loop"): v[:,0]+=76; v[:,2]+=38; poly=translate(poly,xoff=76)
                if name=="battery": v[:,2]+=10
                if name in PIVOTS: v[:,2]+=85 if compact and name.endswith("right") else 10
                bands=clips(v,meshes[name+"__faces"])
                if p["group"] in ("moving","arm"): bands=swept_bands(bands)
                self.records.append((name,group(name),bands,poly))
        self.folded={}
        with np.load(FOLDED_REFERENCE,allow_pickle=False) as arm:
            for key in arm.files:
                if not key.endswith("__vertices"): continue
                name=key.removesuffix("__vertices")
                vertices=arm[key]
                poly=MultiPoint(vertices[:,:2]).convex_hull
                self.folded[name]=poly
                if vertices[:,2].min()<Z_BANDS[-1]:
                    self.records.append((name,LIFT,swept_bands(clips(vertices,arm[name+"__faces"])),poly))
        if compact:
            self.records.append(rectangular_record("upper_tray_and_standoffs",LEFT,box(-55,66,65,296),200,215))
        for i,(role,x,y,d,g) in enumerate(self.holes):
            # Top heads on the 16 Stage 4 screws; tolerances cover the nominal washer OD.
            if role=="wheel pod":
                self.records.append(rectangular_record("pod_head_"+str(i),g,
                    box(x-WASHER_RADIUS,y-WASHER_RADIUS,x+WASHER_RADIUS,y+WASHER_RADIUS),130,130+HEAD_STACK))
            if role.startswith("battery block"):
                self.records.append(rectangular_record("wood_screw_head_"+str(i),g,box(x-4,y-4,x+4,y+4),109,112))
        self.records.append(rectangular_record("battery_terminal_service",PACK,box(-240,-70,-72,190),351,351+TERMINAL_CLEAR))
        self.records.append(rectangular_record("connector_tail_exit",DOCK,box(-244.7,-38.5,-244.7+TAIL,38.5),161,219))
        # Two small 26-mm extensions to the stand's battery stops leave the center free for leads.
        for s in (-1,1):
            y=s*62
            self.records.append(rectangular_record("rear_stop_spacer_"+str(s),DOCK,box(-240,y-3,-214,y+3),140,168))

    def compile(self,L,W,angles,contained,initial=None,fixed_reference=False):
        # q: mast XY, pack Y, each bay XY, lidar XY, and combined side-stop / strap-eye X.
        xtrim=(609.6-L)/2; ytrim=(609.6-W)/2
        # Front of the 50.1 mm-deep receptacle sits only 4.7 mm from the original battery.
        # 26 mm forward and the two stand extensions give a 30.7 mm nominal horizontal pocket.
        shift=np.zeros((12,2)); deriv=np.zeros((12,2,NVAR))
        shift[DOCK,0]=xtrim
        for g in (PACK,BLOCKS,LOOPS):
            shift[g,0]=xtrim+26; deriv[g,1,2]=1
        for g,j in ((LIFT,0),(LEFT,3),(RIGHT,5),(LIDAR,7)):
            deriv[g,0,j]=1; deriv[g,1,j+1]=1
        if self.compact:
            deriv[RIGHT]=deriv[LEFT]; shift[RIGHT]=[-168,191]
        deriv[BLOCKS,0,9]=1;deriv[LOOPS,0,9]=1
        for i,(sx,sy) in enumerate(CORNERS):
            shift[W0+i]=[-sx*xtrim,-sy*ytrim]
        deck=deck_shape(L,W)
        deck_h=(np.asarray(deck.exterior.coords)@N.T).max(axis=0)
        bounds=[(-55,65),(-10,85),(-35,3),(-55,125),(-100,50),(-65,45),(-80,100),(-110,85),(-210,65),(-60,8)]
        if fixed_reference:
            if self.compact or not np.allclose([L,W],609.6,rtol=0,atol=1e-6): raise ValueError("Fixed 24-inch reference required")
            bounds[:3]=[(0,0)]*3  # Wheeled chassis, lift, docking alignment and pack lateral datum.
        rows=[]; names=[]
        def condition(base,jac,label):
            rows.append((np.asarray(base),np.asarray(jac)));names.append(label)
        for role,x,y,d,g in self.holes:
            # Project the circular drill rather than its bounding square, with a reserve measured from its rim.
            reserve=12 if role=="lift anchor" else 8 if role=="wheel pod" else 5
            for k,axis in enumerate(N):
                condition([deck_h[k]-np.dot([x,y]+shift[g],axis)-d/2-reserve],[-axis@deriv[g]],role+" to deck edge")
        for i,(an,ax,ay,ad,ag) in enumerate(self.holes):
            for bn,bx,by,bd,bg in self.holes[i+1:]:
                if ag==bg: continue
                delta=(np.array([ax-bx,ay-by])+shift[ag]-shift[bg])@N.T
                condition(delta-(ad+bd)/2-(6 if "lift anchor" in (an,bn) else 4),
                          N@(deriv[ag]-deriv[bg]),an+" / "+bn+" hole ligament")
        # All elevated fixed/moving geometry (arm separately reported) inside the axis-aligned strip if requested.
        liftbounds=[p for n,p in META.items() if group(n)==LIFT and n!="deck"]
        for k,axis in enumerate(N[:4]):
            envelope=[L/2,W/2,L/2,W/2][k]
            maximum=max(p["max_mm"][k] if k<2 else -p["min_mm"][k-2] for p in liftbounds)
            if contained or k in (1,3):
                condition([envelope-maximum],[-axis@deriv[LIFT]],"lift, carrier and chain "+str(tuple(axis)))
        items=[]
        for name,g,bands,poly in self.records:
            if name in PIVOTS and angles[name]!=0:
                poly=rotate(poly,angles[name],origin=PIVOTS[name])
                h=(np.asarray(poly.exterior.coords)@N.T).max(axis=0)
                bands={i:h for i in bands}
            items.append((name,g,bands))
            attach = (name.startswith(("stay_foot","stay_backer","foot_primary","foot_backer","battery_block","strap_loop"))
                      or name in ("lidar_riser","electronics_zone_left","electronics_zone_right","connector_stand"))
            if attach:
                h=(np.asarray(poly.exterior.coords)@N.T).max(axis=0)
                reserve=0.0 if name=="connector_stand" else 2.0
                for k,axis in enumerate(N):
                    condition([deck_h[k]-h[k]-axis@shift[g]-reserve],[-axis@deriv[g]], name+" seating to cut")
        # Upper rim of case may cross a chamfer; full deck support is checked separately.
        # A 5 mm clearance around each electronics reservation allows individual boards to be set inboard.
        for (an,ag,aa),(bn,bg,bb) in itertools.combinations(items,2):
            if ag==bg or {ag,bg} <= {PACK,BLOCKS,LOOPS} or (self.compact and {ag,bg}=={LEFT,RIGHT}):
                continue
            if {ag,bg}=={PACK,DOCK} and ("rear_stop_spacer" in an or "rear_stop_spacer" in bn or "connector_tail_exit" in (an,bn)):
                # Stand extensions contact battery; the explicit envelope must still clear it.
                if "connector_tail_exit" not in (an,bn): continue
            if ag>=W0 and ag<=W3 and bg>=W0 and bg<=W3: continue
            gap= 0.5 if "connector_tail_exit" in (an,bn) else KEEP
            if ag in (LEFT,RIGHT) or bg in (LEFT,RIGHT): gap=5
            # This released interface measures 1.690 mm in the STEP and stays fixed
            # in the 24-inch service comparator. Record and check the real gap separately.
            if fixed_reference and {an,bn}=={"wheel_pod_2","stay_backer_1"}: gap=1.68
            # The native dock guide and receptacle travel with the stand; docking furniture is included.
            for slab in aa.keys() & bb.keys():
                # Positive if one separating plane is clear across the entire height band.
                base=(shift[ag]-shift[bg])@N.T-aa[slab][OPPOSITE]-bb[slab]-gap
                condition(base,N@(deriv[ag]-deriv[bg]),an+" / "+bn)
        # Prune constraints guaranteed by the parameter ranges and repeated slab checks.
        lo,hi=np.array(bounds).T
        unique={}; singles=[]; single_names=[]; multi=[]; multi_names=[]
        for (b,j),name in zip(rows,names):
            mn=b+np.sum(np.minimum(j*lo,j*hi),axis=1)
            if max(mn)>=0: continue
            key=(b.round(3).tobytes(),j.round(4).tobytes())
            if key in unique:continue
            unique[key]=True
            if len(b)==1:
                singles.append((b[0],j[0])); single_names.append(name)
            else: multi.append((b,j));multi_names.append(name)
        sb,sj=map(np.array,zip(*singles)) if singles else (np.empty(0),np.empty((0,NVAR)))
        mb,mj=map(np.array,zip(*multi))
        # Concave-free local LP. Keep the strongest separating direction per disjunction, then
        # resolve if the best plane changes. A deterministic multistart supplies alternate branches.
        near=np.array(initial if initial is not None else [max(0,ytrim-17),ytrim,0,28,-25,-20,0,-26,-24,-35.])
        if self.compact and initial is None:
            near=np.array([xtrim+1,ytrim,0,68,-72,0,0,15,-141,-35.])
        seeds=[near]
        rng=np.random.default_rng(151)
        for _ in range(18):
            seeds.append(np.clip(near+rng.normal(0,[11,8,8,22,15,18,16,15,15,12]),lo,hi))
        best=None
        for q in seeds:
            for step in range(9):
                raw=mb+np.einsum('ijk,k->ij',mj,q)
                plane=raw.argmax(axis=1)
                idx=np.arange(len(mb))
                b=np.r_[sb,mb[idx,plane]]; j=np.vstack([sj,mj[idx,plane]])
                # Maximize the worst slack, with tiny change costs toward the starting layout.
                costs=np.r_[np.zeros(NVAR),1.,np.full(NVAR,.0001)]
                A=np.block([[-j,-np.ones((len(j),1)),np.zeros((len(j),NVAR))],
                            [np.eye(NVAR),np.zeros((NVAR,1)),-np.eye(NVAR)],
                            [-np.eye(NVAR),np.zeros((NVAR,1)),-np.eye(NVAR)]])
                rhs=np.r_[b,near,-near]
                opt=linprog(costs,A_ub=A,b_ub=rhs,bounds=bounds+[(0,None)]+[(0,None)]*NVAR,method='highs')
                if not opt.success: raise RuntimeError(opt.message)
                new=opt.x[:NVAR]
                value=opt.x[NVAR]
                if best is None or opt.fun < best[0]: best=(opt.fun,new.copy(),value)
                if value<.00001 or np.max(abs(new-q))<.001: break
                q=new
            if best[2]<.00001: break
        _,q,error=best
        allv=np.r_[sb+sj@q,(mb+np.einsum('ijk,k->ij',mj,q)).max(axis=1)]
        allnames=single_names+multi_names
        bad=sorted({(round(float(v),3),label) for v,label in zip(allv,allnames) if v<.001})[:12]
        shift+=np.einsum('ijk,k->ij',deriv,q)
        return error,q,shift,bad


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe",nargs=2,type=float,metavar=("L","W"))
    parser.add_argument("--overhang",action="store_true")
    parser.add_argument("--compact",action="store_true")
    parser.add_argument("--angles",nargs=2,type=int,default=[0,90])
    args=parser.parse_args()
    layout=Layout(args.compact)
    if args.probe:
        angles=dict(zip(PIVOTS,args.angles))
        print(layout.compile(*args.probe,angles,not args.overhang))
        return
    generate()

def transformed(layout,L,W,shifts,angles,baseline):
    table={}
    for name in META:
        delta=shifts[group(name)].copy() if name!="deck" else np.zeros(2)
        dz=0; yaw=0
        if not baseline:
            if name.startswith("strap_loop"): delta[0]+=76; dz=38
            if name=="battery" or name in PIVOTS: dz=10
            if layout.compact and name=="electronics_zone_right": dz=85
            yaw=angles.get(name,0)
        table[name]=dict(dx=round(float(delta[0]),6),dy=round(float(delta[1]),6),
                         dz=dz,yaw_deg=yaw,pivot_xy=list(PIVOTS.get(name,(0,0))))
    return table


def envelope(layout,L,W,table):
    deck=deck_shape(L,W)
    points=list(deck.exterior.coords)
    def moved(name,g):
        t=table[name]
        shape=rotate(g,t["yaw_deg"],origin=tuple(t["pivot_xy"]))
        return translate(shape,xoff=t["dx"],yoff=t["dy"])
    for name,g in layout.base_geometry.items():
        if META[name]["group"]=="dock": continue
        points.extend(moved(name,g).exterior.coords)
    chassis=MultiPoint(points).convex_hull
    for g in layout.folded.values():
        points.extend(moved("seeed_base_plate",g).exterior.coords)
    folded=MultiPoint(points).convex_hull
    def measure(geom):
        x0,y0,x1,y1=geom.bounds
        return dict(xy_bounds_mm=np.round([x0,y0,x1,y1],3).tolist(),length_mm=round(x1-x0,3),
                    width_mm=round(y1-y0,3),centered_turn_diameter_mm=round(2*np.linalg.norm(np.array(geom.exterior.coords),axis=1).max(),3))
    sizes=measure(folded)
    for angle in (1,3,5):
        sizes[f"straight_aperture_at_{angle}deg_yaw_mm"]=round(max(
            r.bounds[3]-r.bounds[1] for r in [rotate(folded,s,origin=(0,0)) for s in (-angle,angle)]),3)
    return dict(carrier_and_wheels=measure(chassis),folded=sizes)


def docking(layout,row,tip_width=None):
    """Horizontal clearance through an entire 140 mm centered straight approach, at fixed yaw."""
    table=row["transforms_by_label"]
    def at(name,poly):return translate(poly,table[name]["dx"],table[name]["dy"])
    walls={name:at(name,layout.base_geometry[name]) for name in ("funnel_block_left","funnel_block_right","dock_baseboard")}
    if tip_width is not None:
        for n in ("funnel_block_left","funnel_block_right"):
            sign=1 if n.endswith("left") else -1
            u=np.array([110.,sign*40])/np.hypot(110,40)
            normal=np.array([-40.,sign*110])/np.hypot(110,40)
            origin=np.array([-312.8,sign*49])
            end=origin+u*np.hypot(110,40)
            outline=Polygon([origin,end,end+tip_width*normal,end-45*u+19*normal,origin+19*normal])
            walls[n]=at(n,outline)
    cache={}
    def clearance(yaw,lateral):
        if yaw not in cache:
            sections=[]
            for (name,kind),g in layout.dock_sections.items():
                p=rotate(at(name,g),yaw,origin=(0,0))
                swept=p.union(translate(p,xoff=140)).convex_hull
                obstacles=("dock_baseboard",) if kind=="board" else ("funnel_block_left","funnel_block_right")
                sections.extend((swept,walls[n],name+"/"+n) for n in obstacles)
            cache[yaw]=sections
        return min((translate(s,yoff=lateral).distance(w),pair) for s,w,pair in cache[yaw])
    out={}
    for angle in (0,1):
        def worst(off):
            return min(clearance(y,o) for y in set((-angle,angle)) for o in set((-off,off)))
        for offset in (0,4,10):
            distance,pair=worst(offset)
            out[f"yaw{angle}_offset{offset}"]=dict(conservative_xy_clearance_mm=round(distance,3),pair=pair)
        reach=brentq(lambda off:worst(off)[0]-2,0,70) if worst(0)[0]>2 else 0
        out[f"yaw{angle}_lateral_for_2mm_gap_mm"]=round(reach,3)
    # Keel engagement separately: vertical overlap z72..101. At zero yaw, lateral clearance
    # is governed by the 45-mm half-width reaching x=rear+12, 20 mm forward of the throat.
    keel=at("dock_keel",layout.base_geometry["dock_keel"])
    guide=walls["funnel_block_left"]
    ycontact=brentq(lambda d: translate(keel,yoff=d).intersection(guide).area-1e-5,0,50)
    out["seated_keel_lateral_to_contact_mm"]=round(ycontact,3)
    return out


def placed_holes(row):
    """Finished deck bore centres at the deck centre datum, in chassis millimetres."""
    table=row["transforms_by_label"]
    labels={LIFT:"upright_0",PACK:"battery",BLOCKS:"battery_block_0",LOOPS:"strap_loop_0",LIDAR:"lidar",DOCK:"dock_keel"}
    labels.update({W0+i:f"wheel_{i}" for i in range(4)})
    holes=[(role,x+table[labels[g]]["dx"],y+table[labels[g]]["dy"],d) for role,x,y,d,g in named_holes()]
    if row["id"]=="24x24":
        holes.extend(("strap loop pilot",x,y,2.5) for x in (-199,-173) for y in (-80,200))
    return holes


def drilling(layout,row):
    L,W=row["length_mm"],row["width_mm"]
    deck=deck_shape(L,W)
    holes=placed_holes(row)
    def edge(rows):
        return round(min(deck.boundary.distance(Point(x,y))-d/2 for _,x,y,d in rows),3)
    baseline=[]
    with (ROOT/"cad/out/deck_holes.csv").open() as src:
        for row0 in list(csv.reader(src))[1:]:
            x,y,d=map(float,row0[:3]); role=row0[3]; baseline.append((x,y,d))
            if role.startswith("strap loop") or (role.startswith("battery block") and abs(y)>100):
                baseline.append((x,y+60,d))
    baseline.extend((x,y,d) for _,x,y,d,g in layout.holes if g==LIFT)
    near=min((np.hypot(x-u,y-v)-(d+f)/2,role) for role,x,y,d in holes for u,v,f in baseline if np.hypot(x-u,y-v)>.07)
    return dict(active_deck_holes=len(holes),minimum_lift_rim_to_edge_mm=edge([h for h in holes if h[0]=="lift anchor"]),
                minimum_pod_rim_to_edge_mm=edge([h for h in holes if h[0]=="wheel pod"]),
                minimum_hole_ligament_mm=round(min(np.hypot(x-u,y-v)-(d+f)/2 for (a,x,y,d),(b,u,v,f) in itertools.combinations(holes,2)),3),
                minimum_new_to_released_noncoincident_ligament_mm=round(near[0],3),affected_new_role=near[1])


def rhs_shift(g,table):
    sample={PACK:"battery",LOOPS:"strap_loop_0",BLOCKS:"battery_block_0",LIFT:"upright_0",
            LEFT:"electronics_zone_left",RIGHT:"electronics_zone_right",DOCK:"dock_keel",LIDAR:"lidar",
            **{W0+i:f"wheel_{i}" for i in range(4)}}[g]
    t=table[sample]
    delta=np.array([t["dx"],t["dy"]])
    if g==LOOPS: delta[0]-=76
    return delta


def pack_runners(layout,row):
    table=row["transforms_by_label"]
    pack=table["battery"];cx,cy=-156+pack["dx"],60+pack["dy"]
    deck=deck_shape(row["length_mm"],row["width_mm"])
    candidates=[]
    idx=Z_BANDS.index(129.99)
    for s in (-1,1):
        choices=[]
        for lateral in (85,75,65,55,45):
            for fore in (0,-5,5):
                px,py=cx+fore,cy+s*lateral
                pad=box(px-65,py-10,px+65,py+10)
                if not deck.buffer(-2).covers(pad):continue
                h=(np.asarray(pad.exterior.coords)@N.T).max(axis=0)
                gap=1e4
                for n,g,b,_ in layout.records:
                    if idx not in b or n=="battery": continue
                    delta=rhs_shift(g,table)
                    distance=np.max(-h[OPPOSITE]-b[idx]-N@delta)
                    gap=min(gap,distance)
                # 2 mm minimum from hardware at the pad elevation.
                if gap>=2:choices.append((lateral,gap,px,py))
        if not choices:raise ValueError(("No pack support strip",row["id"],s))
        _,gap,px,py=max(choices)
        candidates.append(dict(center_xy_mm=[round(px,3),round(py,3)],dimensions_mm=[130,20,10],min_horizontal_clearance_mm=round(gap,3)))
    return candidates


def limits(flat,slim):
    matrix={}
    for tag,model,bounded in (("single_tier_contained",flat,True),("single_tier_front_overhang",flat,False),
                              ("stacked_front_overhang",slim,False)):
        low,high=530.,602.
        for i in range(10):
            size=(low+high)/2
            error,*_=model.compile(size,size,dict(zip(PIVOTS,(0,90))),bounded)
            if error<1e-5:high=size
            else:low=size
        matrix[tag]=[round(low,3),round(high,3)]
    return matrix


def generate():
    flat=Layout(); compact=Layout(True)
    rows=[]
    cases=[("24x24",24,24,flat,True),("23.5x23.5",23.5,23.5,flat,True),
           ("23x23",23,23,flat,False),("22.5x22.5",22.5,22.5,compact,False),
           ("22x22",22,22,compact,False),("24x23",24,23,flat,True),
           ("24x22",24,22,compact,True),("23x22",23,22,compact,False),
           ("24x24-serviced",24,24,flat,True)]
    for name,li,wi,layout,contained in cases:
        L,W=li*25.4,wi*25.4
        fixed_reference=name=="24x24-serviced"
        angles=dict(zip(PIVOTS,(0,0) if fixed_reference else (0,90)))
        baseline=name=="24x24"
        if baseline:
            shift=np.zeros((12,2));bad=[]
        else:
            initial=([0.]*(NVAR-1)+[-26.]) if fixed_reference else None
            error,q,shift,bad=layout.compile(L,W,angles,contained,initial,fixed_reference)
            if error>1e-4:raise ValueError((name,error,bad))
        table=transformed(layout,L,W,shift,angles,baseline)
        row=dict(id=name,length_mm=round(L,4),width_mm=round(W,4),deck_area_mm2=round(deck_shape(L,W).area,3),
                 layout="as exported" if baseline else ("stacked / 19 mm guides" if layout.compact else "single tier / 38 mm guides"),
                 transforms_by_label=table,active_fit_constraints=[n for v,n in bad],
                 envelopes=envelope(layout,L,W,table))
        row["drilling"]=drilling(layout,row)
        if not baseline: row["pack_supports"]=pack_runners(layout,row)
        row["dock_approach"]=docking(layout,row)
        if layout.compact: row["dock_approach_tapered"]=docking(layout,row,8)
        if fixed_reference:
            serviced=row
            serviced["rear_stop_extensions"]=[dict(bounds_mm=[[-240,y-3,140],[-214,y+3,168]]) for y in (-62,62)]
        else: rows.append(row)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"fit.json").write_text(json.dumps(dict(units="mm",geometry_sha256=hashlib.sha256((CAD/"geometry.npz").read_bytes()).hexdigest(),chamfer_leg_mm=round(LEG,5),square_local_search_brackets_mm=limits(flat,compact),candidates=rows,serviced_reference=serviced),indent=1)+"\n",encoding="utf-8")


if __name__=="__main__":main()
