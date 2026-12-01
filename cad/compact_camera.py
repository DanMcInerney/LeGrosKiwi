"""Fixed overview camera mounted to the 24 × 22 stationary upper support plate (mm)."""
import math

import numpy as np
from build123d import Color, Pos, RegularPolygon, Rot, extrude

import parts as K


EYE = np.array([186., -205., 1180.])
YAW, TILT = 22., 49.
BASE_TOP = 1136.35
HOLE_XY = ((112., -215.), (138., -215.))
HISTORICAL = {"camera_socket_down", "camera_post_2020_down", "camera_head_down", "head_camera_down",
              "camera_socket_M5_01", "camera_socket_M5_02", "camera_socket_M5_03"}
MOUNT = "overview_fixed_bracket"
CAMERA = "overview_camera"


def bores():
    return [Pos(x, y, 0)*K.cyl_z(5.5, 20, BASE_TOP-10) for x,y in HOLE_XY]


def drill_cap(cap):
    """Apply in selected chassis coordinates to the actual motor_lower_plate."""
    drilled = cap.cut(*bores())
    removal = 2*math.pi*2.75**2*6.35
    if abs(cap.volume-drilled.volume-removal) > .01:
        raise ValueError("Both 5.5 mm holes must remove complete 6.35 mm-thick cap sections")
    drilled.label, drilled.color = cap.label, cap.color
    return drilled


def camera_shapes():
    """Fixed hardware only; nominal lens centre is the forward face of the board allowance."""
    yaw, pitch = np.radians([YAW, TILT])
    f = np.array([np.cos(pitch)*np.cos(yaw), np.cos(pitch)*np.sin(yaw), -np.sin(pitch)])
    pad = EYE-(K.PAD_STANDOFF+.3+K.P.CAMERA_DEPTH)*f
    plane = Pos(*pad)*Rot(0,0,YAW)
    aim = plane*Rot(0,TILT,0)
    foot = K.box(102, 178, -228, -203, BASE_TOP, BASE_TOP+6).cut(*bores())
    # A single side rib meets the board pad outside the central rear cable exit.
    z0 = BASE_TOP+4-pad[2]
    top_x = lambda z: math.tan(pitch)*z-1.0/math.cos(pitch)
    profile = [(-13,z0),(8,z0),(top_x(6),6),(top_x(-8),-8),(-16,-13)]
    # Carry the rib past the tilted PCB on its outer edge; join the pad from behind.
    rib = (plane*K.prism_xz(profile, -20.5, -16.8)).fuse(aim*K.box(-7,-1,-20,-9,-9,8))
    bracket = foot.fuse(rib, aim*K.camera_pad()).clean()
    shapes = {MOUNT:(bracket, "#96aeb4"), CAMERA:(aim*K.camera_body(), "#334146")}
    for i,(x,y) in enumerate(HOLE_XY, 1):
        # M5 × 20 socket screw, washer below the cap, M5 nyloc nut. Nominal smooth threads.
        z = BASE_TOP+6
        screw = K.cyl_z(5,20,z-20).fuse(K.cyl_z(8.5,5,z))
        washer = K.cyl_z(10,1,BASE_TOP-7.35).cut(K.cyl_z(5.3,2,BASE_TOP-7.85))
        nut = Pos(0,0,BASE_TOP-12.35)*extrude(RegularPolygon(8/math.sqrt(3),6),5)
        nut = nut.cut(K.cyl_z(5.1,7,BASE_TOP-13))
        for role,shape in [("screw",screw),("washer",washer),("nut",nut)]:
            shapes[f"overview_M5_{role}_{i}"] = (Pos(x,y,0)*shape, "#89969a")
    for label,(item,colour) in shapes.items():
        if not item.is_valid or len(item.solids())!=1:
            raise ValueError(f"Invalid or disconnected overview component {label}")
        item.label, item.color = label, Color(colour)
    if bracket.distance_to(shapes[CAMERA][0]) < .29:
        raise ValueError("The angled support must clear the full board and lens gauge")
    return {name:item for name,(item,_) in shapes.items()}


def install(parts):
    """Return an updated named low or high assembly. Both poses use the same fixed kit."""
    if not HISTORICAL <= parts.keys():
        raise ValueError("Expected the historical shelf camera and three mounting fasteners")
    result = {name:item for name,item in parts.items() if name not in HISTORICAL}
    result["motor_lower_plate"] = drill_cap(parts["motor_lower_plate"])
    result.update(camera_shapes())
    return result
