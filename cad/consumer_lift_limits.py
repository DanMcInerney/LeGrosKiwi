"""Omron D2F-01FL2-D roller switches, adjustable brackets and reversible trip cam.

Local switch u runs between mounting holes; v is Omron's operating direction.
Both sit in the chassis XZ plane. Input h is absolute arm mounting height in mm.
Omron D2F drawing pp. 3–5: https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf
"""
from dataclasses import dataclass
import math

from build123d import Pos
from scipy.optimize import brentq
from shapely.geometry import Point, Polygon

import parts as K


OP, FP, R = 13.0, 16.5, 2.4
X_DATUM = 38.0
PIVOT = (-2.25,5.15)  # hinge detail inferred from the dimensioned operating pose
OP_CENTER = (10.0,OP-R)
DU,DV = OP_CENTER[0]-PIVOT[0],OP_CENTER[1]-PIVOT[1]
LENGTH = math.hypot(DU,DV)
OP_ANGLE = math.atan2(DV,DU)


def angle_at(top_height):
    return math.asin((top_height-R-PIVOT[1])/LENGTH)


FREE, FULL = angle_at(FP), angle_at(OP-.55)
DWELL = X_DATUM+OP-.35
SLOPE = .5
# z is relative to the arm mount. The ramp is mirrored about the dwell face.
NOSE=[(DWELL+5.5,-18),(61.8,-18),(61.8,18),(DWELL+5.5,18),
      (DWELL,7),(DWELL,-7)]
PROFILE=Polygon(NOSE)
CONTACT_Z=7+(X_DATUM+OP-R+R*math.sqrt(1+SLOPE**2)-DWELL)/SLOPE


@dataclass(frozen=True)
class Switch:
    end: int
    channel: int

    @property
    def sign(self):
        return 1 if self.end==0 else -1

    @property
    def trip(self):
        return (300 if self.end==0 else 900)-self.sign*2.5*self.channel

    @property
    def hole_z(self):
        return self.trip-self.sign*(CONTACT_Z+OP_CENTER[0])

    @property
    def face_y(self):
        return (-94.,-77.5)[self.channel]

    @property
    def actuator(self):
        return f"limit_actuator_{self.end}_{self.channel}"

    def point(self,u,v,angle=OP_ANGLE):
        du,dv=u-PIVOT[0],v-PIVOT[1]
        a=angle-OP_ANGLE
        return (X_DATUM+PIVOT[1]+du*math.sin(a)+dv*math.cos(a),
                self.hole_z+self.sign*(PIVOT[0]+du*math.cos(a)-dv*math.sin(a)))

    def gap(self,h,angle):
        x,z=self.point(*OP_CENTER,angle)
        return PROFILE.distance(Point(x,z-h))-R

    def state(self,h):
        if self.gap(h,FREE)>=0:
            return FREE
        return brentq(lambda a:self.gap(h,a),FULL,FREE,xtol=1e-11)

    def top(self,h):
        return self.point(*OP_CENTER,self.state(h))[0]+R-X_DATUM

    def mechanism(self,h):
        a=self.state(h)
        yc=self.face_y+2.9
        def strip(points,lo,hi):
            return K.prism_xz([self.point(u,v,a) for u,v in points],yc+lo,yc+hi)
        leaf=strip([(-2.35,5.2),(8.9,6.45),(8.9,6.75),(-2.35,5.5)],-1.55,1.55)
        fork=[(8.05,6.52),(10.8,6.8),(11.0,10.6),(9.2,11.05)]
        x,z=self.point(*OP_CENTER,a)
        axle=Pos(x,yc-2.3,z)*K.cyl_y(1.4,4.6)
        roller=Pos(x,yc-1.4,z)*K.cyl_y(2*R,2.8)
        return leaf+strip(fork,-2.0,-1.4)+strip(fork,1.4,2.0)+axle+roller


SWITCHES=tuple(Switch(end,channel) for end in (0,1) for channel in (0,1))


def limits(b,k,pin,drill):
    box=K.box
    for n in (0,1):
        end=300+600*n
        low,high=(end-38,end+27) if n==0 else (end-23,end+38)
        plate=box(18,21.2,-147,-66,low,high)
        tabs=[(17,-130,end+4+d) for d in (-12,12)]
        plate=drill(plate,"x",tabs,4.5,8)
        for s in (sw for sw in SWITCHES if sw.end==n):
            y,z,sign=s.face_y,s.hole_z,s.sign
            mid=z+sign*3.25
            holder=box(21.2,46.6,y-3.175,y,mid-13,mid+13)+box(21.2,24.375,y-3.175,y+9.5,mid-13,mid+13)
            bolts=[(18,y+4,mid+d) for d in (-8,8)]
            for _,yy,zz in bolts:
                cut=box(17,22,yy-1.7,yy+1.7,zz-4,zz+4)
                cut+=pin("x",(17,yy,zz-4),3.4,5)+pin("x",(17,yy,zz+4),3.4,5)
                plate-=cut
            holder=drill(holder,"x",bolts,3.4,10)
            for zz in (z,z+sign*6.5):
                cut=box(X_DATUM-3,X_DATUM+3,y-4,y+1,zz-1.1,zz+1.1)
                cut+=pin("y",(X_DATUM-3,y-4,zz),2.2,5)+pin("y",(X_DATUM+3,y-4,zz),2.2,5)
                holder-=cut
            tag=f"{n}_{s.channel}"
            b.add("limit_adjust_angle_"+tag,holder,make=True)
            for j,(_,yy,zz) in enumerate(bolts):
                # M3x14 enters from the angle. Extra thread is behind the backplate.
                bolt=pin("x",(10.875,yy,zz),3,14)+pin("x",(24.875,yy,zz),5.5,3)
                bolt+=pin("x",(17.5,yy,zz),7,.5)+pin("x",(24.375,yy,zz),7,.5)
                bolt+=pin("x",(13.5,yy,zz),6.35,4)
                b.add(f"adjust_angle_M3_{tag}_{j}",bolt,material="steel",density=7850)
            z0,z1=sorted((z-sign*3.15,z+sign*(12.8-3.15)))
            body=box(X_DATUM-1.5,X_DATUM+5,y,y+5.8,z0,z1)
            pts=[(X_DATUM,y-.5,z+sign*q) for q in (0,6.5)]
            body=drill(body,"y",pts,2,7)
            b.add("limit_switch_"+tag,body,material="dark",weight=.0007,basis="D2F body estimate; lever and terminal masses separate")
            for j,(_,_,zz) in enumerate(pts):
                head_y=y+6.1
                bolt=pin("y",(X_DATUM,head_y-14,zz),1.98,14)+pin("y",(X_DATUM,head_y,zz),3.8,2)
                for yy in (y-3.475,y+5.8):
                    bolt+=pin("y",(X_DATUM,yy,zz),4.5,.3)
                bolt+=pin("y",(X_DATUM,y-6.675,zz),3.9,3.2)
                b.add(f"switch_M2_{tag}_{j}",bolt,material="steel",density=7850)
            # Compact solder lugs are 0.4 mm thick; include space for a dressed, sleeved solder joint.
            solder=None
            for q in (-1.83,3.25,8.33):
                zz=z+sign*q
                lug=box(X_DATUM-4.0,X_DATUM-1.5,y+2.7,y+3.1,zz-.8,zz+.8)
                lug-=pin("y",(X_DATUM-3.,y+2.6,zz),.8,.8)
                boot=box(X_DATUM-10.,X_DATUM-4.,y+1.9,y+3.9,zz-1.15,zz+1.15)
                solder=lug+boot if solder is None else solder+lug+boot
            b.add("limit_terminals_"+tag,solder,material="wire",weight=.002,basis="solder lug, insulated joint and lead-end allowance")
            b.add(s.actuator,s.mechanism(300),material="steel",weight=.00025,basis="hinge, fork and POM roller allowance")
        b.add(f"limit_bracket_{n}",plate,make=True)
        b.fasteners(f"limit_bracket_M4_{n}","x",[(18,-130,z) for _,_,z in tabs],4,6.4,nut=False)
        for item in b.items:
            if item.label=="upright_1":
                item.part=drill(item.part,"x",tabs,3.3,9)
    cam=K.prism_xz([(x,z+300) for x,z in NOSE],-97,-68)
    flag=box(61.8,k.carrier,-97,-68,308.5,311.675)+box(61.8,64.975,-97,-68,297.5,311.675)
    flag+=box(k.carrier-4,k.carrier,-99,-68,299,322)
    camholes=[(54.975,y,302) for y in (-90,-76)]
    cam=drill(cam,"x",camholes,2.5,8)
    flag=drill(flag,"x",camholes,3.4,12)
    b.fasteners("switch_cam_M3","x",camholes,3,10,"moving",reverse=True,nut=False)
    b.add("limit_cam",cam,"moving",make=True)
    fh=[(k.carrier-5,-93,z) for z in (304,317)]
    flag=drill(flag,"x",fh,3.4,13)
    b.add("limit_flag",flag,"moving",make=True)
    b.fasteners("limit_flag_M3","x",[(k.carrier-4,y,z) for _,y,z in fh],3,10.35,"moving")
    for item in b.items:
        if item.label=="carriage_plate":
            item.part=drill(item.part,"x",fh,3.4,13)
