"""Triangle-mesh clearance of the compact chassis and the articulated DM arm (mm).

Requires python-fcl (tested with 0.7.0.11). File names follow the selected STEP
and pinned Seeed URDF. Each side of a query retains the original triangle mesh.
"""
import hashlib
import itertools
import json
from pathlib import Path
import sys
import tempfile
import xml.etree.ElementTree as ET

import fcl
import mujoco
import numpy as np
import trimesh
from build123d import Pos, import_step

from check_consumer_lift import ROOT
from footprint_camera_mass import InstalledArm

sys.path.insert(0, str(ROOT / "cad"))
from consumer_lift import SWITCHES, chain_at
from consumer_lift_export import URDF, transform
from compact_camera import HISTORICAL, camera_shapes
from wrist_camera import camera_meshes_mm, usb_port_mm

DOC = ROOT / "docs/footprint"
HIGH = ROOT / "cad/out/24x22/assembly-raised.step"
LOW = ROOT / "cad/out/24x22/assembly-lowered.step"
ORIGINAL = DOC / "concept-24x22.step"
GROUPS = {r["label"]:r["group"] for r in json.loads(
    (ROOT / "cad/out/consumer-lift/geometry.json").read_text())["parts"]}
MOUNT = np.array([206., 25.4, 300.])
PARK = np.array([0., -20., -20., -80., 30., 0.])
READY = np.array([0., -90., -150., -55., 30., 0.])
FIT = next(r for r in json.loads((DOC/"fit.json").read_text())["candidates"] if r["id"]=="24x22")
HEAD = {"head_camera_down","camera_head_down"}
COLUMN = HISTORICAL


def mesh_of(shape):
    vertices, triangles = shape.tessellate(.12, .12)
    return trimesh.Trimesh([tuple(v) for v in vertices], triangles, process=False)


def at_bounds(lo, hi):
    lo, hi = np.array(lo), np.array(hi)
    mesh = trimesh.creation.box(hi-lo)
    mesh.apply_translation((lo+hi)/2)
    return mesh


def step_meshes(path):
    # CAD import and tessellation dominate startup; invalidate on any STEP edit.
    version = hashlib.sha256(path.read_bytes()+b".12/.12/v1").hexdigest()
    cache = Path(tempfile.gettempdir()) / f"kiwi-motion-{version}.npz"
    if not cache.exists():
        shapes = import_step(path).children
        data = {}
        for shape in shapes:
            m = mesh_of(shape)
            data[shape.label] = m.vertices.astype("float32")
            data[shape.label+"__faces"] = m.faces.astype("int32")
        with tempfile.NamedTemporaryFile(dir=cache.parent, suffix=".npz", delete=False) as out:
            np.savez_compressed(out, **data)
            temp = Path(out.name)
        temp.replace(cache)
    with np.load(cache) as data:
        return {name:trimesh.Trimesh(data[name],data[name+"__faces"],process=False)
                for name in data.files if not name.endswith("__faces")}


def shift(shape, name):
    placement = FIT["transforms_by_label"][name]
    assert placement["yaw_deg"] == 0
    return Pos(*(placement[k] for k in ("dx","dy","dz"))) * shape


class Part:
    def __init__(self, name, mesh, body=None):
        self.name, self.mesh, self.body = name, mesh, body
        bounds = mesh.bounds
        self.center = bounds.mean(axis=0)
        self.half = (bounds[1]-bounds[0])/2
        model = fcl.BVHModel()
        model.beginModel(len(mesh.faces),len(mesh.vertices))
        model.addSubModel(np.ascontiguousarray(mesh.vertices),np.ascontiguousarray(mesh.faces))
        model.endModel()
        self.obj = fcl.CollisionObject(model)
        self.transform(np.eye(3),np.zeros(3))

    def transform(self, rotation, xyz):
        self.rot, self.xyz = rotation, xyz
        self.mid = rotation @ self.center + xyz
        self.ext = abs(rotation) @ self.half
        self.obj.setTransform(fcl.Transform(rotation,xyz))


def camera_geometry():
    yield from camera_meshes_mm().items()
    # Candidate locking USB-C plug, 30 x 20 x 8.6 mm out of the camera's left side through
    # the mount's slot, then a 6 mm lead bending back along the gripper. Both move with
    # the hand. Measure the delivered plug and the dressed lead.
    plug = trimesh.creation.box((8.6, 30, 20))
    plug.apply_translation((0, 15, 0))
    lead = trimesh.creation.cylinder(radius=3, segment=[[0,30,0],[-17.3,40,-10]])
    mesh = trimesh.util.concatenate([plug, lead])
    mesh.apply_transform(usb_port_mm())
    yield "wrist_USB_allowance",mesh


class Scene:
    def __init__(self):
        self.fk = InstalledArm(MOUNT)
        self.arm = []
        for link in ET.parse(URDF).getroot().findall("link"):
            geom = link.find("collision/geometry/mesh")
            if geom is None:
                continue
            mesh = trimesh.load_mesh(URDF.parent/geom.get("filename"))
            mesh.apply_transform(transform(link.find("collision/origin")))
            mesh.apply_scale(1000)
            name=link.get("name")
            self.arm.append(Part(name,mesh,self.fk.model.body("dm_"+name).id))
        for name,mesh in camera_geometry():
            self.arm.append(Part(name,mesh,self.fk.tip))
        self.low = step_meshes(LOW)
        self.high = step_meshes(HIGH)
        if self.low.keys()!=self.high.keys():
            raise ValueError("The two selected STEP poses have different component labels")
        variable={"drag_chain",*(s.actuator for s in SWITCHES)}
        for name,mesh in self.low.items():
            if name in variable:
                continue
            dz=600 if GROUPS.get(name) in ("moving","arm") else 0
            if not np.allclose(mesh.bounds+[0,0,dz],self.high[name].bounds,rtol=0,atol=.03):
                raise ValueError(f"Incorrect lift motion assigned to {name}")
        plate=self.low["seeed_base_plate"].bounds
        if not np.allclose([*plate.mean(axis=0)[:2],plate[0,2]],MOUNT,atol=.02,rtol=0):
            raise ValueError("STEP mounting face no longer agrees with the arm datum")
        fixed = camera_shapes()
        self.rigid = {n:Part(n,m) for n,m in self.low.items()
                      if n!="seeed_base_plate" and GROUPS.get(n) != "dock"}
        self.fixed_camera_names=set(fixed)
        for n,shape in fixed.items():
            if n not in self.rigid:
                self.rigid[n]=Part(n,mesh_of(shape))
        missing=COLUMN-self.rigid.keys()
        if missing:
            old=step_meshes(ORIGINAL)
            for n in missing:
                self.rigid[n]=Part(n,old[n])
        self.inner_overview=[]
        for n in fixed:
            part=Part("inner_"+n,self.rigid[n].mesh)
            part.transform(np.eye(3),np.array([0.,118.,0.]))
            self.inner_overview.append(part)
        self.floor = Part("floor",at_bounds([-2200,-2200,-100],[2200,2200,0]))
        self.counter = Part("counter",at_bounds([304.8,-800,0],[1550,800,914]))
        self.mast = {}
        self.self_cache = {}
        self.h = None
        self.request = fcl.DistanceRequest(enable_nearest_points=True)

    def set_height(self,h):
        if self.h == h:
            return
        for name,part in self.rigid.items():
            if GROUPS.get(name)=="moving":
                part.transform(np.eye(3),[0,0,h-300])
        if h not in self.mast:
            if h in (300,900):
                mesh = self.low if h==300 else self.high
                variable = {n:mesh[n] for n in ["drag_chain",*(s.actuator for s in SWITCHES)]}
            else:
                variable = {"drag_chain":mesh_of(shift(chain_at(h-300),"drag_chain"))}
                for s in SWITCHES:
                    variable[s.actuator] = mesh_of(shift(s.mechanism(h),s.actuator))
            self.mast[h]={n:Part(n,m) for n,m in variable.items()}
        self.rigid.update(self.mast[h])
        self.h = h
        self.set_camera("fixed")

    def set_camera(self,name, extras=()):
        self.camera = name
        omit = (self.fixed_camera_names | HEAD if name=="head_only_removed" else
                self.fixed_camera_names if name=="stock" else
                COLUMN | self.fixed_camera_names if name in ("no_overview","inner") else COLUMN)
        self.world = [p for n,p in self.rigid.items() if n not in omit]+[self.floor,*extras]
        if name=="inner":
            self.world.extend(self.inner_overview)
        self.world_mid = np.array([p.mid for p in self.world])
        self.world_ext = np.array([p.ext for p in self.world])

    def pose(self,q,opening=0.):
        m,d=self.fk.model,self.fk.data
        for name,sign in [("left",1),("right",-1)]:
            d.qpos[m.joint("dm_finger_"+name).qposadr] = sign * opening / 2000
        self.fk.pose(np.radians(q),self.h)
        for p in self.arm:
            p.transform(d.xmat[p.body].reshape(3,3),1000*d.xpos[p.body])
        self.key = (*np.round(q[1:],7),opening)
        return 1000*d.xpos[self.fk.tip].copy()

    def nearest(self, pairs, lower, cap=1e4):
        best, names, points = cap, None, None
        for k in np.argsort(lower):
            if lower[k]>=best:
                break
            a,b=pairs(k)
            result=fcl.DistanceResult()
            gap=fcl.distance(a.obj,b.obj,self.request,result)
            if gap < best:
                best, names = max(0.,gap), [a.name,b.name]
                # FCL returns a distance witness for separated meshes only.
                points=np.round(result.nearest_points,2).tolist() if best>0 else None
            if best==0:
                break
        return dict(mm=round(float(best),3),pair=names,points_mm=points)

    def environment(self):
        arms=self.arm[1:]  # base link is bolted to the carrier
        mid=np.array([p.mid for p in arms]); ext=np.array([p.ext for p in arms])
        lower=np.linalg.norm(np.maximum(0,abs(mid[:,None]-self.world_mid)-ext[:,None]-self.world_ext),axis=2)
        count=len(self.world)
        return self.nearest(lambda i:(arms[i//count],self.world[i%count]),lower.ravel())

    def self_clearance(self):
        if self.key not in self.self_cache:
            # 'end_link', fingers and their accessories form the hand. Link 6 is
            # its mounting interface; link 5 is upstream of that interface.
            groups=["base_link","link1","link2","link3","link4","link5","link6"]
            group=lambda p:groups.index(p.name) if p.name in groups else 7
            pairs=[(a,b) for a,b in itertools.combinations(self.arm,2) if abs(group(a)-group(b))>1]
            pairs.extend((a,b) for a in self.arm if a.name.startswith("finger")
                         for b in self.arm if b.name.startswith("wrist"))
            lower=np.array([np.linalg.norm(np.maximum(0,abs(a.mid-b.mid)-a.ext-b.ext)) for a,b in pairs])
            witness=self.nearest(pairs.__getitem__,lower)
            # Coordinates depend on height and yaw, but the internal distance does not.
            self.self_cache[self.key] = {k:v for k,v in witness.items() if k!="points_mm"}
        return self.self_cache[self.key]

    def moments(self, payload=0):
        m,d=self.fk.model,self.fk.data
        mujoco.mj_forward(m,d)
        addr=[j.dofadr.item() for j in self.fk.joints]
        old=self.fk.reference_camera
        g=-m.opt.gravity[2]
        tip=d.xpos[self.fk.tip]
        board,bracket=self.fk.camera_world_m()
        jac=np.zeros((3,m.nv))
        out=d.qfrc_bias[addr].copy()
        for body,point,mass in [(old,d.xipos[old],-self.fk.reference_camera_mass),
              (self.fk.tip,board,self.fk.camera_weights[0]),
              (self.fk.tip,bracket,self.fk.camera_weights[1]),
              (self.fk.tip,tip,payload)]:
            mujoco.mj_jac(m,d,jac,None,point,body)
            out += mass*g*jac[2,addr]
        return out

    def footprint(self):
        physical=[p for p in self.world if p.name!="floor" and p.name!="counter"]+self.arm
        pts=np.vstack([p.mesh.vertices@p.rot.T+p.xyz for p in physical])
        lo,hi=pts.min(axis=0),pts.max(axis=0)
        return dict(xyz_bounds_mm=np.round([lo,hi],3).tolist(),
                    length_mm=round(hi[0]-lo[0],3),width_mm=round(hi[1]-lo[1],3),
                    centered_turn_diameter_mm=round(2*np.linalg.norm(pts[:,:2],axis=1).max(),3))
