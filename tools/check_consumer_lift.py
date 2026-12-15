"""Check the retail lift against the DM arm, using the exported CAD assembly.

Run from the project root after cad/consumer_lift.py. The mass calculation uses
the component centroids and the joint-dependent arm inertias. Collision checks
use the convex hull of each individual CAD solid and Seeed collision link.
"""
import argparse
import csv
import json
from pathlib import Path

import mujoco as mj
import numpy as np
from scipy.spatial import ConvexHull
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.stats import qmc

from robot_model import arm_spec
from designs import C

ROOT = Path(__file__).resolve().parents[1]
LOW, TRAVEL = 300., 600.
FRONT = .3048
WORK = np.array([0., -1.95, -1.75, .35, 0., 0.])
FLOOR = np.radians([0, -162.7, -41.5, -55.9, 0, 0])
COUNTER = np.radians([0, -95.6, -63.8, 33.6, 0, 0])


def separated_solids(vertices, faces):
    points, indices = np.unique(np.round(vertices,7), axis=0, return_inverse=True)
    faces = indices[faces]
    edges = coo_matrix((np.ones(faces.size,dtype=np.uint8),
                       (faces.ravel(),np.roll(faces,1,axis=1).ravel())),
                       shape=(len(points),len(points))).tocsr()
    count, labels = connected_components(edges,directed=False)
    for component in range(count):
        p = points[labels==component]
        if len(p)>=4 and np.linalg.matrix_rank(p-p[0],tol=1.e-8)==3:
            yield p


class Machine:
    def __init__(self, origin, parts=(), arrays=None):
        self.origin = np.array(origin)/1000
        spec = mj.MjSpec()
        shelf = spec.worldbody.add_body(name='mount', mocap=True, pos=self.origin)
        arm = arm_spec('DM')
        # Same link6 envelope and transform as consumer_lift_export.arm_visuals: the
        # released 25 g reference camera of the square-chassis studies. The selected
        # robot replaces it with the registered Gemini 305 and its mount
        # (tools/footprint_camera_mass.py).
        wrist = arm.body('link6').add_body(name='wrist_camera', pos=[.056, 0, .045])
        wrist.add_geom(name='wrist_camera_box', type=mj.mjtGeom.mjGEOM_BOX,
                       size=[.011, .017, .017], mass=.025)
        spec.attach(arm, frame=shelf.add_frame(), prefix='dm_')
        for name,lo,hi in [('floor',[-2.,-2.,-.1],[2.,2.,0.]),
                           ('counter',[FRONT,-.8,0.],[1.55,.8,.914])]:
            lo,hi=np.array(lo),np.array(hi)
            spec.worldbody.add_geom(name='external_'+name,type=mj.mjtGeom.mjGEOM_BOX,
                                    pos=(lo+hi)/2,size=(hi-lo)/2,contype=0,conaffinity=0)
        self.obstacles = []
        ids=[]
        for part in parts:
            group, name = part['group'], part['label']
            if group not in ('retained','fixed','moving'):
                continue
            pts = arrays[name+'__vertices']/1000
            if name=='drag_chain' and 'drag_chain_high__vertices' in arrays:
                # Conservative reservation for the two endpoint cable-chain shapes.
                solids=[np.vstack((pts,arrays['drag_chain_high__vertices']/1000))]
            elif name.startswith('limit_actuator_') and name+'_high__vertices' in arrays:
                # Reserve both lever positions and 1 mm for the intervening arc.
                ends = np.vstack((pts, arrays[name+'_high__vertices']/1000))
                low, high = ends.min(axis=0)-.001, ends.max(axis=0)+.001
                solids = [np.array(np.meshgrid(*zip(low,high))).reshape(3,-1).T]
            else:
                solids=separated_solids(pts,arrays[name+'__faces'])
            for points in solids:
                hull = ConvexHull(points)
                points = points[hull.vertices]
                center = points.mean(axis=0)
                meshname = 'shape_'+str(len(ids))
                spec.add_mesh(name=meshname, uservert=(points-center).astype('f').ravel())
                parent = shelf if group=='moving' else spec.worldbody
                pos = center-self.origin if group=='moving' else center
                ident='part_'+str(len(ids))
                parent.add_geom(name=ident, type=mj.mjtGeom.mjGEOM_MESH, meshname=meshname,
                                pos=pos, contype=0, conaffinity=0, mass=0)
                self.obstacles.append(name)
                ids.append(ident)
        self.model = spec.compile()
        self.data = mj.MjData(self.model)
        self.joints = [self.model.joint(f'dm_joint{i}') for i in range(1,7)]
        self.addr = [j.qposadr.item() for j in self.joints]
        self.limits = np.array([j.range for j in self.joints])
        self.links = [i for i in range(self.model.ngeom) if self.model.geom_contype[i]
                      and self.model.body(self.model.geom_bodyid[i]).name != 'dm_base_link']
        self.base = self.model.body('dm_base_link').id
        self.tip = self.model.body('dm_end_link').id
        self.arm_mass = self.model.body_subtreemass[self.base]
        self.obs_ids = np.array([self.model.geom(n).id for n in ids],dtype=int)

    def pose(self, q, h):
        self.data.qpos[self.addr] = q
        self.data.mocap_pos[0] = [*self.origin[:2],h/1000]
        mj.mj_kinematics(self.model,self.data)
        mj.mj_comPos(self.model,self.data)
        return self.data.subtree_com[self.base].copy(),self.data.xpos[self.tip].copy()

    def clearance(self, external=None):
        model, data = self.model,self.data
        # Bound pairs by their transformed local AABBs before narrow-phase distance.
        rotations = data.geom_xmat.reshape(-1,3,3)
        centers = data.geom_xpos + (rotations@model.geom_aabb[:,:3,None])[:,:,0]
        half = (np.abs(rotations)@model.geom_aabb[:,3:,None])[:,:,0]
        a = np.asarray(self.links)[:,None]
        b = self.obs_ids[None,:]
        gaps = np.linalg.norm(np.maximum(0,abs(centers[a]-centers[b])-half[a]-half[b]),axis=2)
        best = .5
        nearest = ('','')
        for pair in np.argsort(gaps,axis=None):
            i,j = np.unravel_index(pair,gaps.shape)
            if gaps[i,j] > max(best,0):
                break
            dist = mj.mj_geomDistance(model,data,self.links[i],self.obs_ids[j],.51,None)
            if dist < best:
                best = dist
                nearest = (model.body(model.geom_bodyid[self.links[i]]).name,self.obstacles[j])
        if external:
            for i in self.links:
                for name,b in external.items():
                    dist=mj.mj_geomDistance(model,data,i,b,.51,None)
                    if dist<best:
                        best=dist
                        nearest=(model.body(model.geom_bodyid[i]).name,name)
        return round(float(best*1000),2),nearest


def mass_totals(rows):
    totals = {}
    for group in ('retained','fixed','moving'):
        subset=[row for row in rows if row['group']==group and float(row['mass_kg'])>0]
        if not subset:
            raise ValueError(f'Missing positive masses for {group}')
        masses=np.array([float(row['mass_kg']) for row in subset])
        positions=np.array([[float(row[k])/1000 for k in ('cx_mm','cy_mm','cz_mm')] for row in subset])
        totals[group]=(masses.sum(), masses@positions)
    return totals


def case_at(machine, totals, name, q, h, payload):
    arm,tip = machine.pose(q,h)
    moving_mass, first = totals['moving']
    translated = first + np.array([0,0,(h-LOW)/1000])*moving_mass
    supported_mass = moving_mass+machine.arm_mass+payload
    supported_moment = translated + arm*machine.arm_mass + tip*payload
    mass = supported_mass + totals['retained'][0]+totals['fixed'][0]
    com = (supported_moment+totals['retained'][1]+totals['fixed'][1])/mass
    wheel_halfspan = np.max(np.abs(C['wheels']),axis=0)
    gap = min(wheel_halfspan-abs(com[:2]))
    return dict(name=name, height_mm=h, payload_kg=payload, q_deg=np.degrees(q).round(3).tolist(),
                mass_kg=round(mass,5), com_m=com.round(7).tolist(), arm_mass_kg=round(machine.arm_mass,5),
                arm_com_m=arm.round(7).tolist(), tip_m=tip.round(7).tolist(),
                supported_mass_kg=round(supported_mass,5), supported_com_m=(supported_moment/supported_mass).round(7).tolist(),
                tip_gap_mm=round(gap*1000,2), ideal_tip_g=round(gap/com[2],5))


def study(folder):
    layout=json.loads((folder/'geometry.json').read_text(encoding='utf-8-sig'))
    with (folder/'mass.csv').open(encoding='utf-8-sig',newline='') as f:
        totals=mass_totals(list(csv.DictReader(f)))
    with np.load(folder/'geometry.npz') as mesh:
        m=Machine(layout['arm_origin_mm'],layout['parts'],mesh)
    high=LOW+layout['stroke_mm']
    lo,hi=m.limits.T
    reach=np.array([0,lo[1],lo[2],0.,0.,0.])
    cases=[]
    for h in [LOW,high]:
        cases.append(case_at(m,totals,f'folded {h:g} mm',np.zeros(6),h,0.))
        for p in (.5,1.5):
            for name,angle in [('front',0.),('front-right',-45.),('right',-90.),('front-left',45.),('left',90.)]:
                q=reach.copy()
                q[0]=np.radians(angle)
                cases.append(case_at(m,totals,f'{name} reach {h:g} mm {p:g} kg',q,h,p))
    cases.append(case_at(m,totals,'floor pickup task 0.5 kg',FLOOR,LOW,.5))
    cases.append(case_at(m,totals,'counter pickup task 0.5 kg',COUNTER,high,.5))
    # Search the complete pinned joint ranges, including non-operating poses.
    # Use the lightweight arm-only model for repeated FK.
    arm=Machine(layout['arm_origin_mm'])
    samples=qmc.scale(qmc.Sobol(6,scramble=True,seed=671).random_base2(12),lo,hi)
    nearby=np.radians([-90,-165,-166,-12,0,48])
    samples=np.vstack((samples,nearby,nearby*np.array([0,1,1,1,1,1]),reach))
    stress=(case_at(arm,totals,'sampled limiting raised pose',q,high,1.5) for q in samples)
    cases.append(min(stress,key=lambda c:c['ideal_tip_g']))
    sweeps={}
    floor={'floor':m.model.geom('external_floor').id}
    counter={**floor,'counter':m.model.geom('external_counter').id}
    for tag,target,heights in [('forward fold to work',WORK,np.linspace(LOW,high,61)),
                               ('floor witness',FLOOR,[LOW]),('counter witness',COUNTER,[high])]:
        closest=1e6
        external_clearance=1e6
        hits=0
        folded_gap=float('inf')
        folded_height=None
        for h in heights:
            for t in np.linspace(0,1,51):
                m.pose(target*t,h)
                mm,pair=m.clearance()
                if t==0 and mm<folded_gap:
                    folded_gap,folded_height=mm,float(h)
                if tag!='forward fold to work':
                    all_mm,_=m.clearance(counter if tag=='counter witness' else floor)
                    external_clearance=min(external_clearance,all_mm)
                hits+=int(mm<0)
                if mm < closest:
                    closest=mm
                    witness={'height_mm':float(h),'fraction':round(float(t),3),'pair':list(pair)}
        _,tip=m.pose(target,h)
        sweeps[tag]={'samples':len(heights)*51,'intersections':hits,'closest_mm':closest,'witness':witness,
                     'endpoint_above_floor_mm':round(tip[2]*1000,1),'endpoint_ahead_of_deck_mm':round((tip[0]-FRONT)*1000,1)}
        if tag!='forward fold to work':
            sweeps[tag]['min_with_task_surface_mm']=external_clearance
        else:
            sweeps[tag]['folded_at_zero']={'samples':len(heights),'closest_mm':folded_gap,'height_mm':folded_height}
    yaw=[]
    for deg in range(-150,151,2):
        m.pose(np.array([np.radians(deg),0,0,0,0,0]),LOW)
        dist,pair=m.clearance()
        if dist<0:
            yaw.append([deg,pair[1]])
    return {'software':'MuJoCo '+mj.__version__,'cad_mass_kg':{key:round(value[0],5) for key,value in totals.items()},
            'arm_mass_kg':round(m.arm_mass,5),'cases':cases,'paths':sweeps,'folded_yaw_hits_deg_part':yaw}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cad',type=Path,default=ROOT/'cad/out/consumer-lift')
    parser.add_argument('--output',type=Path,default=ROOT/'docs/lift/analysis.json')
    args=parser.parse_args()
    result=study(args.cad)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result['paths'],indent=2))
