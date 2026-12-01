"""Build the VEVOR twin-rail retrofit in chassis coordinates, all dimensions mm.

Run from the repository: .venv/Scripts/python cad/consumer_lift.py --private-arm
The vendor plate is the Git blob pinned in consumer_lift_export.py. The optional
GLBs require Seeed's local DM visual meshes. Transfer-drill kit mating parts
only after measuring the delivered guides, nut and screw end machining.
"""
import argparse
import csv
from dataclasses import dataclass
import math

import numpy as np
from build123d import Cone, Plane, Pos, Rot, Vector, import_step

import parts as K
import params as P
from consumer_lift_export import COLORS, HERE, Item, save, vendor_plate
from consumer_lift_limits import SWITCHES, limits


@dataclass(frozen=True)
class Kit:
    rail_face: float = 72
    rail_ys: tuple = (-230, -130)
    rail_z: float = 130
    rail_length: float = 1000
    block_stack: float = 34     # largest of two conflicting listed stacks; measure actual
    block_width: float = 44
    block_length: float = 77
    block_z: tuple = (222, 362)
    spacer: float = 19.05
    screw_y: float = -180
    spindle_offset: float = 25
    motor_length: float = 136.5

    @property
    def spindle(self):
        return self.rail_face + 6.35 + self.spindle_offset

    @property
    def carrier(self):
        return self.rail_face + self.block_stack + self.spacer


KIT = Kit()
AL, STEEL = 2700, 7850
T = 6.35
box = K.box


def pin(axis, xyz, d, length):
    return Pos(*xyz) * {"x": K.cyl_x, "y": K.cyl_y, "z": K.cyl_z}[axis](d, length)


def drill(shape, axis, points, diameter, length):
    return shape.cut(*(pin(axis, point, diameter, length) for point in points))


def tube(axis, lo, hi, side, wall, midpoint):
    s, hollow = side / 2, side / 2 - wall
    a, b = midpoint
    if axis == "x":
        return box(lo,hi,a-s,a+s,b-s,b+s) - box(lo-1,hi+1,a-hollow,a+hollow,b-hollow,b+hollow)
    if axis == "y":
        return box(a-s,a+s,lo,hi,b-s,b+s) - box(a-hollow,a+hollow,lo-1,hi+1,b-hollow,b+hollow)
    return box(a-s,a+s,b-s,b+s,lo,hi) - box(a-hollow,a+hollow,b-hollow,b+hollow,lo-1,hi+1)


class Build:
    def __init__(self):
        self.items, self.deck_drills = [], []
        self.checks = {}

    def add(self, label, part, group="fixed", material="al", density=AL, weight=None, basis=None, make=False):
        mass = part.volume * density * 1e-9 if weight is None else weight
        self.items.append(Item(label, group, part, COLORS[material], mass,
                               basis or f"net CAD volume × {density} kg/m3", make))
        return part

    def fasteners(self, label, axis, points, dia, grip, group="fixed", reverse=False, nut=True):
        """Each row is a physical smooth-shank screw with a head and optional nut envelope."""
        for n, xyz in enumerate(points, 1):
            p = np.asarray(xyz, dtype=float)
            v = np.eye(3)["xyz".index(axis)]
            head_at = p + grip*v if reverse else p - dia*v
            nut_at = p - .8*dia*v if reverse else p + grip*v
            shank = pin(axis, p, dia, grip)
            head = pin(axis, head_at, 1.65*dia, dia)
            body = shank + head
            if nut:
                body += pin(axis, nut_at, 1.75*dia, .8*dia)
            self.add(f"{label}_{n:02}", body, group, "steel", STEEL)

    def sleeve(self, label, axis, points, od, id_, length, group):
        material, density = ("steel", STEEL) if od == 12.7 else ("al", AL)
        for n, p in enumerate(points, 1):
            self.add(f"{label}_{n:02}", pin(axis,p,od,length)-pin(axis,p,id_,length),
                     group,material,density)


def baseline(b):
    nodes = {s.label: s for s in import_step(HERE / "out/step/assembly.step").children}
    for name, s in nodes.items():
        group, color, mass = "retained", "steel", None
        if name.startswith("wheel_"):
            if name.startswith("wheel_pod_"): color, mass = "plastic", .095
            elif name.startswith("wheel_motor_"): color, mass = "motor", .3
            else: color, mass = "dark", .63
        elif name.startswith("motor_output_"): mass = .010
        elif name.startswith("bearing_"): mass = .039
        elif name.startswith("hub_adapter_"): color, mass = "plastic", .026
        elif name == "battery": color, mass = "battery", 9.6
        elif name.startswith("battery_block_"): color, mass = "wood", s.volume * 450e-9
        elif name.startswith("strap_loop_"): mass = .015
        elif name.startswith(("dock_holder", "dock_connector", "funnel_block", "dock_baseboard")):
            group, color, mass = "dock", "dock", 0
        elif name == "dock_keel": color, mass = "plastic", .15
        elif name == "connector_stand": color, mass = "plastic", .37
        elif name == "robot_connector_flange": mass = .03
        elif name == "robot_connector_body": mass = .10
        elif name == "lidar_riser": color, mass = "plastic", .09
        elif name == "lidar": color, mass = "dark", .11
        elif name == "rear_camera": color, mass = "dark", .025
        elif name.startswith("electronics_zone"):
            color, mass = "board", 1 if name.endswith("left") else 1.2
            if name.endswith("right"):
                s = Pos(173,-10,160) * Rot(0,0,90) * Pos(-5,181,-160) * s
        elif name in ("camera_socket_down","camera_post_2020_down","camera_head_down","head_camera_down"):
            group = "moving"
            color, mass = {"camera_socket_down":("plastic",.05),"camera_post_2020_down":("al",.218),
                           "camera_head_down":("plastic",.075),"head_camera_down":("dark",.025)}[name]
        else:
            continue
        if name in ("battery","battery_block_0","battery_block_2","strap_loop_0","strap_loop_1"):
            s=Pos(0,60,0)*s
        b.add(name,s,group,color,weight=mass,basis="existing design estimate; individual assembly allowance")
    return nodes


def frame(b, k):
    ys, rf = k.rail_ys, k.rail_face
    front, rear, q = rf, rf-50.8, rf-25.4
    saddle_rows = (148, 168, 1101, 1121)
    root_bolts = [(x,y,105.65) for x in (-38,3) for y in (-236,-125)]
    shoe = box(rear-76.2,rear,-258,-102,130,136.35) + box(rear-T,rear,-258,-102,130,206.2)
    shoe = drill(shoe,"z",root_bolts,8.6,32)
    shoe_xholes = [(rear-T-1,y+dy,162) for y,dy in zip(ys,(-17,17))]
    shoe_xholes += [(rear-T-1,y,z) for y in (-213,-147) for z in saddle_rows[:2]]
    shoe = drill(shoe,"x",shoe_xholes,6.6,T+2)
    b.add("foot_primary_angle",shoe,make=True)
    for i, y in enumerate((-236,-125)):
        plate=box(-52,17,y-14,y+14,105.65,112)
        b.add(f"foot_backer_{i}",drill(plate,"z",root_bolts,8.6,24),material="steel",density=STEEL,make=True)
    b.deck_drills.extend(root_bolts)
    b.fasteners("foot_M8","z",root_bolts,8,30.7,reverse=True)
    b.fasteners("post_foot_M6","x",[(rear-T,y+dy,162) for y,dy in zip(ys,(-17,17))],6,57.15,reverse=True)
    for i,y in enumerate(ys):
        holes = [(front-10,y,k.rail_z+20+j*60) for j in range(17)]
        upright=tube("z",130,1130,50.8,3.175,(q,y))
        upright=drill(upright,"x",holes,5.5,13)
        outside=-1 if i==0 else 1
        upright=drill(upright,"x",[(rear-1,y+outside*17,162)],6.6,53)
        upright=drill(upright,"y",[(q-8,y-26,700)],8.6,53)
        saddle_y = y+(17 if i==0 else -17)
        upright=drill(upright,"x",[(rear-1,saddle_y,z) for z in saddle_rows],6.6,53)
        upright=drill(upright,"x",[(rear-1,y+outside*12,1111)],6.6,6)
        b.add(f"upright_{i}",upright,make=True)
        strip=box(front-9.525,front-3.175,y-12.7,y+12.7,130,1130)
        strip=drill(strip,"x",holes,4.2,13)
        # Narrow reliefs in the flat clear the ends of the transverse crush sleeves.
        strip=drill(strip,"x",[(front-11,saddle_y,z) for z in saddle_rows]+[(front-11,y+outside*17,162)],10.2,12)
        b.add(f"rail_tap_strip_{i}",strip,material="steel",density=STEEL,make=True)
        # 20 × 17.5 two-shoulder reference profile. Raceways and recirculating balls are omitted.
        prof=[(0,-10),(3.5,-10),(5,-7),(10,-7),(12.5,-10),(17.5,-10),(17.5,10),
              (12.5,10),(10,7),(5,7),(3.5,10),(0,10)]
        rail=Pos(front,y,0)*K.prism_xy(prof,k.rail_z,k.rail_z+k.rail_length)
        rail=drill(rail,"x",holes,5.5,30)
        rail=drill(rail,"x",[(front+9,y,p[2]) for p in holes],9.5,10)
        b.add(f"hgr20_rail_{i}",rail,material="guide",density=STEEL)
        b.fasteners(f"rail_M5_{i}","x",[(front-11,y,p[2]) for p in holes],5,20,reverse=True,nut=False)
        b.sleeve(f"foot_sleeve_{i}","x",[(rear+3.175,y+outside*17,162)],10,6.6,44.45,"fixed")
        b.sleeve(f"stay_post_sleeve_{i}","y",[(q-8,y-22.225,700)],12.7,8.6,44.45,"fixed")
        # Backstay upper end nests against the outer cheek of the square post.
        cy=y-38.1
        a=np.array([-100.,cy,155.]); end=np.array([q-8,cy,700.]); d=end-a
        place=Plane(origin=a,x_dir=(0,1,0),z_dir=d).location
        brace=place*tube("z",-13,np.linalg.norm(d)+13,25.4,3.175,(0,0))
        pins=[(a[0],cy-14,155),(q-8,cy-14,700)]
        brace=drill(brace,"y",pins,8.6,29)
        b.add(f"backstay_{i}",brace,make=True)
        b.sleeve(f"stay_tube_sleeve_{i}","y",[(x,cy-9.525,z) for x,_,z in pins],12.7,8.6,19.05,"fixed")
        b.fasteners(f"stay_upper_M8_{i}","y",[(q-8,cy-12.7,700)],8,76.2)
        # Mirror the feet toward the narrow clear strip between battery stops and wheel pods.
        if i==0:
            y0,y1,wall0,wall1,fy=cy+12.7,cy+47.625,cy+12.7,cy+19.05,-240
        else:
            y0,y1,wall0,wall1,fy=cy-47.625,cy-12.7,cy-19.05,cy-12.7,-198
        foot = box(-132,-68,y0,y1,130,136.35)+box(-132,-68,wall0,wall1,130,168.1)
        bolts=[(x,fy,105.65) for x in (-120,-80)]
        foot=drill(foot,"z",bolts,8.6,40)
        foot=drill(foot,"y",[(-100,wall0-1,155)],8.6,T+2)
        b.add(f"stay_foot_{i}",foot,make=True)
        back=drill(box(-131,-69,fy-11,fy+11,105.65,112),"z",bolts,8.6,10)
        b.add(f"stay_backer_{i}",back,material="steel",density=STEEL,make=True)
        b.deck_drills.extend(bolts)
        b.fasteners(f"stay_deck_M8_{i}","z",bolts,8,30.7,reverse=True)
        b.fasteners(f"stay_lower_M8_{i}","y",[(-100,min(cy-12.7,wall0),155)],8,31.75)
    for tag,zb,zc in (("lower",138,151),("upper",1091,1113)):
        ysadd=[ys[0]+17,ys[1]-17]
        holes=[(rf-1,y,z) for y in ysadd for z in saddle_rows if zb<=z<=zb+41]
        bh=[(rf-1,k.screw_y+d,zc) for d in (-23,23)]
        saddle=box(rf,rf+T,-218,-142,zb,zb+39)
        saddle=drill(drill(saddle,"x",holes,6.6,9),"x",bh,5,9)
        xstart=rear-T if tag=="lower" else rear
        for j,(_,yy,zz) in enumerate(holes):
            tip=rf+T
            cone=Pos(tip-1.425,yy,zz)*Rot(0,90,0)*Cone(3.3,6.15,2.85)
            saddle-=cone
            screw=pin("x",(xstart-4.8,yy,zz),6,tip-2.85-xstart+4.8)+cone+pin("x",(xstart-4.8,yy,zz),10.5,4.8)
            b.add(f"tie_CSK_M6_{tag}_{j}",screw,material="steel",density=STEEL)
        b.add(f"bearing_tie_{tag}",saddle,material="steel",density=STEEL,make=True)
        b.sleeve(f"tie_spacer_{tag}","x",[(rear+3.175,y,z) for _,y,z in holes],10,6.6,44.45,"fixed")
        # Purchased housings shown with the stepped mounting ears and central axial bore.
        sz=25 if tag=="upper" else 20
        x0=rf+T
        block=(box(x0,x0+12,-210,-150,zc-sz/2,zc+sz/2)+
               box(x0+12,x0+43,-197,-163,zc-sz/2,zc+sz/2))
        block=drill(block,"x",bh,6.6,35)-pin("z",(k.spindle,-180,zc-sz/2-1),12.2,sz+2)
        b.add("BK12_fixed" if tag=="upper" else "BF12_float",block,material="block",density=STEEL)
        b.fasteners(f"bearing_M6_{tag}","x",[(rf,-180+d,zc) for d in (-23,23)],6,T+12,reverse=True,nut=False)


def drive(b,k):
    x,y=k.spindle,k.screw_y
    # 1000 mm overall screw with illustrative turned journals; verify vendor end-drawing at receipt.
    screw=(pin("z",(x,y,143),12,18)+pin("z",(x,y,161),16,939.5)+
           pin("z",(x,y,1100.5),12,28.5)+pin("z",(x,y,1129),10,14))
    b.add("rm1605_screw",screw,material="steel",density=STEEL)
    step_holes=[(x+a,y+c,1158) for a in (-23.57,23.57) for c in (-23.57,23.57)]
    stands=[(x+a,y+c,1129) for a in (-5,36) for c in (-36,36)]
    cap=box(0,149,-253,-107,1130,1136.35)-pin("z",(x,y,1129),31,9)
    cap=drill(cap,"z",stands,6.6,10)
    for i,cy in enumerate(k.rail_ys):
        cy+= -12 if i==0 else 12
        # 1.5-in angle against the back of each upright ties the cap down.
        clip=box(2,21.2,cy-11,cy+11,1123.65,1130)+box(14.85,21.2,cy-11,cy+11,1091.9,1130)
        top=[(10,cy+d,1122) for d in (-6,6)]
        cap=drill(cap,"z",top,5.5,16)
        clip=drill(drill(clip,"z",top,5.5,16),"x",[(14,cy,1111)],6.6,9)
        b.add(f"motor_cap_clip_{i}",clip,make=True)
        b.fasteners(f"cap_clip_M5_{i}","z",[(10,cy+d,1123.65) for d in (-6,6)],5,12.7,reverse=True)
        b.fasteners(f"cap_post_M6_{i}","x",[(14.85,cy,1111)],6,9.525)
    b.add("motor_lower_plate",cap,make=True)
    top=box(x-45,x+45,y-43,y+43,1159.65,1166)-pin("z",(x,y,1158),38.5,10)
    top=drill(drill(top,"z",step_holes,5.5,10),"z",[(a,c,1158) for a,c,_ in stands],6.6,10)
    b.add("motor_face_plate",top,make=True)
    b.sleeve("motor_standoff","z",[(a,c,1136.35) for a,c,_ in stands],12.7,6.6,23.3,"fixed")
    b.fasteners("motor_standoff_M6","z",[(a,c,1130) for a,c,_ in stands],6,36,reverse=True)
    motor=box(x-28.5,x+28.5,y-28.5,y+28.5,1166,1166+k.motor_length)
    motor=drill(motor,"z",step_holes,5.1,18)
    for a,c,_ in step_holes:
        # Clearance around the flange ears; validate the actual casting before purchasing bolts.
        motor-=box(a-5.5,a+5.5,c-5.5,c+5.5,1172.35,1182)
        motor-=box(a-5.5,a+5.5,min(c,y-30) if c<y else c,
                   c if c<y else y+30,1172.35,1182)
    b.add("23HS30_braked_NEMA23",motor,material="motor",weight=1.61,basis="StepperOnline 23HS30-5004D-E1000-B280 product mass")
    b.add("motor_shaft_8",pin("z",(x,y,1145),8,21),material="steel",density=STEEL)
    b.fasteners("motor_face_M5","z",[(a,c,1159.65) for a,c,_ in step_holes],5,12.7)
    coupling=pin("z",(x,y,1130),25,30)-pin("z",(x,y,1129),10.2,16)-pin("z",(x,y,1145),8.2,16)
    b.add("MH2530_8_to_10",coupling)


def carrier(b,k):
    x0,x1=k.carrier,k.carrier+T
    points=[]
    for i,y in enumerate(k.rail_ys):
        for j,z in enumerate(k.block_z):
            face=k.rail_face+k.block_stack
            half_w,half_l=k.block_width/2,k.block_length/2
            block=box(k.rail_face+2,face,y-half_w,y+half_w,z-half_l,z+half_l)
            block-=box(k.rail_face-1,k.rail_face+18,y-10.4,y+10.4,z-half_l-.5,z+half_l+.5)
            bolts=[(x1-30,y+v,z+w) for v in (-16,16) for w in (-18,18)]
            block=drill(block,"x",bolts,4.2,7)
            b.add(f"guide_block_{i}_{j}",block,"moving","block",weight=.32,basis="provisional HG20 carriage mass")
            spacer=box(face,x0,y-20.5,y+20.5,z-30,z+30)
            spacer=drill(spacer,"x",bolts,5.5,28)
            b.add(f"block_spacer_{i}_{j}",spacer,"moving",make=True)
            points+=bolts
    plate=box(x0,x1,-273,-86,179,405)
    plate=drill(plate,"x",points,5.5,34)
    for n,(xx,yy,zz) in enumerate(points):
        head=Pos(x1-1.125,yy,zz)*Rot(0,90,0)*Cone(2.75,5,2.25)
        plate-=head
        b.add(f"block_CSK_M5_{n}",pin("x",(xx,yy,zz),5,x1-2.25-xx)+head,"moving","steel",STEEL)
    nutx,ny=k.spindle,k.screw_y
    nz=321
    nut_holes=[(nutx+14,ny+a,nz+c) for a in (-20,20) for c in (-12,12)]
    housing=box(nutx-20,nutx+20,ny-26,ny+26,nz-20,nz+20)
    housing-=pin("z",(nutx,ny,nz-21),28.1,42)
    flange_holes=[(nutx+19*math.cos(math.radians(deg)),ny+19*math.sin(math.radians(deg)),nz-30)
                  for deg in (45,90,135,225,270,315)]
    housing=drill(housing,"z",flange_holes,4.2,18)
    housing=drill(housing,"x",nut_holes,4.2,10)
    b.add("DSG16H_housing",housing,"moving")
    flange=pin("z",(nutx,ny,nz-30),48,10) & box(nutx-20,nutx+20,ny-25,ny+25,nz-30,nz-20)
    nut=flange+pin("z",(nutx,ny,nz-20),28,40)
    nut=drill(nut,"z",flange_holes,5.5,11)-pin("z",(nutx,ny,nz-31),16.3,53)
    b.add("SFU1605_flanged_ballnut",nut,"moving","steel",STEEL)
    b.fasteners("nut_flange_M5","z",flange_holes,5,17,"moving",nut=False)
    shim=box(nutx+20,x0,ny-26,ny+26,nz-20,nz+20)
    b.add("nut_housing_shim",drill(shim,"x",nut_holes,5.5,22),"moving",make=True)
    plate=drill(plate,"x",nut_holes,5.5,22)
    b.fasteners("housing_M5","x",nut_holes,5,x1-nutx-14,"moving",reverse=True,nut=False)
    # The shelf is a bolted grillage. Crossing bolts have sleeves in both hollow members.
    yz=(217.45,255.55,293.65)
    crossing=[(x,y,217.45) for x in (152,258) for y in k.rail_ys]
    shelfholes=[(x,y,255.55) for x in (152,258) for y in (81,)]
    for i,y in enumerate(k.rail_ys):
        qx=x1+37
        cross=tube("x",x1,284,38.1,3.175,(y,236.5))
        such=[(x,yy,z-1) for x,yy,z in crossing if yy==y]
        ypts=[(qx,y-26,z) for z in (226,247)]
        cross=drill(drill(cross,"z",such,8.6,41),"y",ypts,6.6,53)
        b.add(f"shelf_crossbeam_{i}",cross,"moving",make=True)
        b.sleeve(f"cross_M6_sleeve_{i}","y",[(qx,y-15.875,z) for _,_,z in ypts],10,6.6,31.75,"moving")
        b.fasteners(f"cross_M6_{i}","y",[(qx,y-25.4,z) for _,_,z in ypts],6,50.8,"moving")
        for j,sign in enumerate((-1,1)):
            edge=y+sign*19.05
            outer=edge+sign*30
            ca,cb=sorted((edge,outer))
            va,vb=sorted((edge,edge+sign*T))
            clip=box(x1,x1+T,ca,cb,yz[0],yz[1])+box(x1,x1+50.8,va,vb,yz[0],yz[1])
            pts=[(x0-1,edge+sign*16,z) for z in (226,247)]
            clip=drill(drill(clip,"x",pts,6.6,15),"y",ypts,6.6,53)
            plate=drill(plate,"x",pts,6.6,15)
            b.add(f"shelf_angle_{i}_{j}",clip,"moving",make=True)
            b.fasteners(f"angle_M6_{i}_{j}","x",[(x0,cy,z) for _,cy,z in pts],6,12.7,"moving")
    for i,x in enumerate((152,258)):
        long=tube("y",-251,128,38.1,3.175,(x,274.6))
        long=drill(long,"z",[(a,c,254) for a,c,z in crossing if a==x],8.6,42)
        long=drill(long,"z",[(a,c,254) for a,c,z in shelfholes if a==x],6.6,42)
        # Clearance for the clamp through-bolts passing through the tube near each end of the arm base.
        clampx=160 if i==0 else 250
        long=drill(long,"z",[(clampx,y,288) for y in (-105.5,105.5)],5.5,9)
        b.add(f"shelf_long_beam_{i}",long,"moving",make=True)
    for n,z in enumerate((220.625,258.725)):
        b.sleeve(f"crossing_sleeve_{n}","z",[(a,c,z) for a,c,_ in crossing],12.7,8.6,31.75,"moving")
    b.sleeve("shelf_end_sleeve","z",[(a,c,258.725) for a,c,_ in shelfholes],10,6.6,31.75,"moving")
    b.fasteners("crossing_M8","z",crossing,8,82.55,"moving",reverse=True)
    # Flush fixing heads under the arm footprint; conical heads and countersinks are explicit.
    shelf=K.prism_xy([(132,-252),(284,-252),(284,130),(70,130),(70,65),(132,65)],293.65,300)
    shelf=drill(shelf,"z",crossing,8.6,84)
    shelf=drill(shelf,"z",shelfholes,6.6,46)
    for i,(x,y,z) in enumerate(shelfholes):
        cone=Pos(x,y,298.65)*Cone(3.3,6,2.7)
        shelf-=cone
        shank=pin("z",(x,y,252),6,45.3)
        nut=pin("z",(x,y,250.75),10.5,4.8)
        b.add(f"shelf_end_CSK_M6_{i}",shank+cone+nut,"moving","steel",STEEL)
    clamps=[(x,y,254) for x in (160,250) for y in (-105.5,105.5)]
    shelf=drill(shelf,"z",clamps,5.5,70)
    for i,(cx,cy,_) in enumerate(clamps):
        tap=box(cx-6.35,cx+6.35,cy-12.7,cy+12.7,284.125,290.475)
        tap=drill(tap,"z",[(cx,cy,283)],4.2,9)
        b.add(f"clamp_tap_plate_{i}",tap,"moving","steel",STEEL,make=True)
    for i,sg in enumerate((-1,1)):
        ca,cb=sorted((92*sg,125*sg))
        ha,hb=sorted((114.5*sg,122*sg))
        pts=[(x,sg*105.5,254) for x in (160,250)]
        pad=drill(box(135,275,ca,cb,314,320.35),"z",pts,5.5,70)
        b.add(f"arm_toe_clamp_{i}",pad,"moving",make=True)
        # Separate edge packer shims set heel height to 14 mm at assembly.
        b.add(f"arm_heel_packer_{i}",box(135,275,ha,hb,300,314),"moving",make=True)
    b.fasteners("arm_clamp_M5","z",[(a,c,280.35) for a,c,_ in clamps],5,40,"moving",reverse=True,nut=False)
    sockholes=[(P.CAM_POST_X+dx,P.CAM_POST_Y+dy,292) for dx,dy in K.SOCKET_BOLTS]
    shelf=drill(shelf,"z",sockholes,5.5,12)
    b.fasteners("camera_socket_M5","z",[(a,c,293.65) for a,c,_ in sockholes],5,14.35,"moving",reverse=True)
    b.add("shelf_plate",shelf,"moving",make=True)
    # Single-shear tang on the near cheek, where neither the overhanging arm nor backstays pass.
    tang=box(46,x0,-103.5,-97.15,330,363)+box(x0-T,x0,-103.5,-86,330,363)
    tang=drill(tang,"y",[(57.5,-105,346)],8.6,12)
    tangpts=[(x0-7,-92,z) for z in (337,356)]
    tang=drill(tang,"x",tangpts,5.5,15)
    plate=drill(plate,"x",tangpts,5.5,15)
    b.add("service_lock_tang",tang,"moving","steel",STEEL,make=True)
    b.fasteners("service_tang_M5","x",[(x0-T,-92,z) for z in (337,356)],5,12.7,"moving")
    b.add("carriage_plate",plate,"moving",make=True)
    b.add("seeed_base_plate",vendor_plate(),"arm","motor",weight=0,basis="entire arm mass is modeled separately from its URDF")


def chain_at(lift):
    """Retain the existing R38 U-bend, extending its stationary straight only."""
    return Pos(123,-202,12)*K.drag_chain(lift)+box(188,208,-304,-266,K.CHAIN_FIXED_TOP+12,1075)


def accessories(b,k,old):
    b.add("drag_chain",chain_at(0),material="wire",weight=.30,
          basis="chain and moving loom allowance at low-pose centroid")
    # Bolted bend tabs carry fixed and traveling end strain reliefs clear of the posts.
    fixed_z=1075
    # Bracket attaches to the outside tube wall; flange is outside, avoid burying in the wall.
    fixed=box(49,210,-304,-255.4,fixed_z,fixed_z+T)+box(49,70,-261.75,-255.4,fixed_z,fixed_z+45)
    fholes=[(60,-263,fixed_z+d) for d in (18,35)]
    fixed=drill(drill(fixed,"y",fholes,5.5,10),"z",[(198,-285+d,fixed_z-1) for d in (-12,12)],4.5,10)
    b.add("chain_fixed_clip",fixed,make=True)
    b.fasteners("chain_fixed_M5","y",[(60,-261.75,z) for _,_,z in fholes],5,9.525,nut=False)
    moving=K.prism_xy([(217,-304),(290,-304),(290,-241),(244,-241),(244,-219),(217,-219)],300,306.35)
    mholes=[(225,-228,292),(232,-244,292),(225,-244,292)]
    moving=drill(drill(moving,"z",mholes,4.5,16),"z",[(274,-285+d,299) for d in (-12,12)],4.5,10)
    b.add("chain_travel_clip",moving,"moving",make=True)
    b.fasteners("chain_clip_M4","z",[(x,y,293.65) for x,y,_ in mholes],4,12.7,"moving",reverse=True)
    # Fixed threaded inserts and holes in the matching parent components.
    for item in b.items:
        if item.label=="upright_0":
            item.part=drill(item.part,"y",fholes,4.2,13)
        elif item.label=="upright_1":
            item.part=drill(item.part,"y",[(57.5,-157,946)],8.6,55)
        elif item.label=="shelf_plate":
            item.part=drill(item.part,"z",mholes,4.5,16)
    limits(b,k,pin,drill)
    # Rear-facing 22-mm stop attached to the rear wall of the outer upright, accessible from behind.
    estop=Pos(-82,-145,0)*old["estop_button"]
    # Original operator sits on a plate with x=40. Push the whole button out to clear the post.
    b.add("estop_button",estop,material="red",weight=.10,basis="operator allowance")
    plate=box(-50,-46,-252,-208,850,910)+box(-50,21.2,-252,-208,906,910)+box(17.2,21.2,-252,-208,886,910)
    plate-=pin("x",(-51,-230,880),22.3,6)
    ep=[(16,-230+a,901.5) for a in (-15,15)]
    plate=drill(plate,"x",ep,5.5,8)
    b.add("estop_folded_bracket",plate,make=True)
    b.fasteners("estop_mount_M5","x",[(17.2,-230+a,901.5) for a in (-15,15)],5,7.175,nut=False)
    for item in b.items:
        if item.label=="upright_0":
            item.part=drill(item.part,"x",ep,4.2,12)
    # A full tube seats in 1.5-mm-deep concentric registers in the two fixed plates.
    guard=pin("z",(k.spindle,-180,1134.85),54,26.3)-pin("z",(k.spindle,-180,1133.85),48,29)
    b.add("coupling_guard",guard,material="glass",density=1200)
    for item in b.items:
        if item.label in ("motor_lower_plate","motor_face_plate"):
            z=1134.85 if item.label=="motor_lower_plate" else 1159.65
            ring=pin("z",(k.spindle,-180,z),54.3,1.5)-pin("z",(k.spindle,-180,z-1),47.7,3.5)
            item.part=item.part-ring
    rear=box(18.2,21.2,-213,-147,212,1084)
    rear-=box(17,22,-184,-152,545,709)
    rear-=box(17,22,-214,-205,841,917)
    shieldholes=[(17,-180+d,z) for d in (-30,30) for z in (223,525,1030)]
    rear=drill(rear,"x",shieldholes,3.4,10)
    b.add("screw_rear_shield",rear,material="glass",density=1200,make=True)
    b.fasteners("screw_shield_M3","x",[(18.2,y,z) for _,y,z in shieldholes],3,6.175,nut=False)
    for item in b.items:
        if item.label in ("upright_0","upright_1"):
            item.part=drill(item.part,"x",shieldholes,2.5,10)
    for n,(low,high) in enumerate(((130,174),(1010,1049))):
        stop=box(25,133,-261.75,-255.4,low,high)
        bolts=[(x,-263,137.5 if n==0 else (low+high)/2) for x in (34,53)]
        stop=drill(stop,"y",bolts,6.6,10)
        b.add(f"positive_stop_{n}",stop,material="steel",density=STEEL,make=True)
        b.fasteners(f"stop_M6_{n}","y",[(x,-261.75,z) for x,_,z in bolts],6,57.15)
        b.sleeve(f"stop_sleeve_{n}","y",[(x,-252.225,z) for x,_,z in bolts],10,6.6,44.45,"fixed")
        for item in b.items:
            if item.label=="upright_0":
                item.part=drill(item.part,"y",bolts,6.6,61)
    return chain_at(600)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--private-arm",action="store_true",help="write GLBs and arm meshes from the local Seeed checkout")
    args=p.parse_args()
    b=Build()
    old=baseline(b)
    frame(b,KIT)
    drive(b,KIT)
    carrier(b,KIT)
    chain_high=accessories(b,KIT,old)
    deck=drill(old["deck"],"z",b.deck_drills,8.6,40)
    with (HERE/"out/deck_holes.csv").open() as src:
        prior=list(csv.reader(src))[1:]
        for row in prior:
            x,y,d=map(float,row[:3])
            if "battery block" in row[3] and abs(y)>100:
                deck=drill(deck,"z",[(x,y+60,110)],d,23)
            elif "strap loop" in row[3]:
                deck=drill(deck,"z",[(x,y+60,118)],d,13)
    lig=min(math.hypot(x-float(row[0]),y-float(row[1]))-(8.6+float(row[2]))/2
            for x,y,_ in b.deck_drills for row in prior)
    b.checks["minimum_new_foot_hole_to_existing_hole_ligament_mm"]=round(lig,3)
    b.add("deck",deck,"retained","wood",density=680,make=True)
    b.checks.update(units="mm", rail_centers_y=list(KIT.rail_ys),block_low_centers_z=list(KIT.block_z),
                    arm_mount_heights=[300,900], stroke=600,
                    service_lock=dict(parked_mount_z=900,pin_diameter=8,axis="y",point_mm=[57.5,-130,946],
                                      action="insert removable pin only with electrical isolation; pin stored separately"),
                    deck_through_bolts=[[x,y,8.6] for x,y,_ in b.deck_drills],
                    battery_shift_mm=60, physical_stops_mount_heights_mm=[295,905],
                    limits="Separate direction-inhibit and feedback switches at each end. Adjust rollers to trip before normal endpoints; steel stops contact the carrier after 5 mm overtravel.",
                    vendor_status="Purchased kit represented by family reference geometry. Check as-supplied stack, bores, end machining and switch fit before fabricating mating holes.")
    high_shapes={"drag_chain":chain_high,**{s.actuator:s.mechanism(900) for s in SWITCHES}}
    save(b.items,high_shapes,b.checks,args.private_arm)


if __name__=="__main__":
    main()
