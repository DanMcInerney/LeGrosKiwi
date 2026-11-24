"""The parts you print or cut for LeGrosKiwi, each in its own local frame.

Millimetres throughout. build.py places them on the robot.
"""
import math

from build123d import Box, Cylinder, Plane, Polygon, Pos, Rot, extrude

import params as P


# --- helpers -----------------------------------------------------------------
def cyl_x(d, length, x0=0.0):
    """Cylinder along +X starting at x0."""
    return Pos(x0 + length / 2, 0, 0) * Cylinder(d / 2, length, rotation=(0, 90, 0))


def cyl_y(d, length, y0=0.0):
    return Pos(0, y0 + length / 2, 0) * Cylinder(d / 2, length, rotation=(90, 0, 0))


def cyl_z(d, length, z0=0.0):
    return Pos(0, 0, z0 + length / 2) * Cylinder(d / 2, length)


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def prism_xy(points, z0, z1):
    return Pos(0, 0, z0) * extrude(Polygon(*points, align=None), z1 - z0)


def prism_xz(points, y0, y1):
    """Extrude an (x, z) outline from y0 to y1."""
    plane = Plane(origin=(0, y1, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0))
    return extrude(plane * Polygon(*points, align=None), y1 - y0)


def prism_yz(points, x0, x1):
    """Extrude a (y, z) outline from x0 to x1."""
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * Polygon(*points, align=None), x1 - x0)


def ring(n, bolt_circle, phase=0.0):
    return [(bolt_circle / 2 * math.cos(math.radians(phase + 360 * i / n)),
             bolt_circle / 2 * math.sin(math.radians(phase + 360 * i / n))) for i in range(n)]


# --- deck ----------------------------------------------------------------------
def deck(holes=()):
    """Plywood deck, top face at z = 0, with the four corners cut for the wheels."""
    hx, hy, c = P.DECK_X / 2, P.DECK_Y / 2, P.CORNER_CUT
    a, b = c - hx, c - hy                            # where each corner cut meets the side and the end
    pts = [(hx, a), (b, hy), (-b, hy), (-hx, a), (-hx, -a), (-b, -hy), (b, -hy), (hx, -a)]
    d = prism_xy(pts, -P.DECK_T, 0)
    for x, y, dia in holes:
        d -= Pos(x, y, 0) * cyl_z(dia, P.DECK_T + 2, -P.DECK_T - 1)
    return d


# --- drivetrain ------------------------------------------------------------------
POD_W = 100.0        # across the axle
POD_FLANGE = 60.0    # how far the top flange runs inboard
POD_BOLTS = [(-18, 32), (-18, -32), (-46, 32), (-46, -32)]   # x inboard, y across
BRG_BOSS_OD = P.BRG_OD + 12


def wheel_pod():
    """Holds one wheel motor under the deck and carries the wheel's weight on a
    6907 bearing, so the motor only has to turn the wheel. +X points outward
    along the axle; the origin is on the axle at the pod wall's outer face.
    The motor's output-side face bolts to the inner face with six countersunk
    M3 x 10 screws that end up under the bearing."""
    t = P.POD_WALL
    top = P.DECK_BOTTOM - P.AXLE_Z                   # deck underside above the axle
    bottom = -(P.MOTOR_D / 2 + 6)
    pod = box(-t, 0, -POD_W / 2, POD_W / 2, bottom, top)
    pod += box(-POD_FLANGE, 0, -POD_W / 2, POD_W / 2, top - 6, top)
    for y0, y1 in ((POD_W / 2 - 6, POD_W / 2), (-POD_W / 2, -POD_W / 2 + 6)):
        pod += prism_xz([(-t, top - 6), (-POD_FLANGE, top - 6), (-t, bottom)], y0, y1)
    pod += cyl_x(BRG_BOSS_OD, P.BRG_W)                              # bearing boss
    pod -= cyl_x(P.BRG_OD + 0.1, P.BRG_W + 1, 0)                    # bearing seat
    pod -= cyl_x(P.MOTOR_OUT_D + 2, t + 2, -t - 1)                  # output disc passes through
    for y, z in ring(P.MOTOR_MOUNT_N, P.MOTOR_MOUNT_BC, P.MOTOR_HOLE_PHASE):
        pod -= Pos(0, y, z) * cyl_x(P.M3, t + 2, -t - 1)
        pod -= Pos(0, y, z) * cyl_x(6.6, 1.8, -1.8)                 # countersink, cut as a flat pocket
    for x, y in POD_BOLTS:
        pod -= Pos(x, y, 0) * cyl_z(P.M5, 10, top - 8)
    return pod


HUB_FLANGE_T = 8.0
HUB_FLANGE_OD = P.HUB_BC + 15


def hub_adapter():
    """Joins the motor's output disc to the wheel. Drawn in the pod's frame.
    The 35 mm journal runs in the 6907 bearing; the flange carries six M5
    heat-set inserts for the wheel bolts; six M3 x 16 screws, sunk deep in the
    journal, hold it to the motor."""
    x0 = -P.POD_WALL + 1.0                      # face of the motor's output disc
    f0 = P.HUB_FLANGE_X - HUB_FLANGE_T
    part = cyl_x(P.BRG_ID, P.BRG_W + 0.3 - x0, x0)                     # journal
    part += cyl_x(P.BRG_ID + 5, f0 - P.BRG_W - 0.3, P.BRG_W + 0.3)     # shoulder against the inner race
    part += cyl_x(HUB_FLANGE_OD, HUB_FLANGE_T, f0)
    part += cyl_x(P.HUB_BORE - 0.2, 6, P.HUB_FLANGE_X)                 # pilot in the wheel's bore
    part -= cyl_x(6, 60, x0 - 1)
    for y, z in ring(P.MOTOR_OUT_N, P.MOTOR_OUT_BC, P.MOTOR_HOLE_PHASE):
        part -= Pos(0, y, z) * cyl_x(P.M3, 60, x0 - 1)
        part -= Pos(0, y, z) * cyl_x(6.2, 40, x0 + 12)                 # head pocket; 12 mm left under it
    for y, z in ring(P.HUB_N, P.HUB_BC, 30):
        part -= Pos(0, y, z) * cyl_x(P.INSERT_M5, HUB_FLANGE_T + 2, f0 - 1)
    return part


# --- mast ------------------------------------------------------------------------
FOOT_PLATE = 75.0
FOOT_H = 160.0
FOOT_DECK_BOLTS = [(-30, 40), (-30, -40), (-58, 40), (-58, -40)]
FOOT_SLOTS_Z = [(40, 70), (105, 135)]


def mast_foot():
    """Bolts the lift stage to the deck. The origin is on the deck at the middle
    of the stage's rear face; the stage is in +X. Four M6 bolts go into the
    stage's tapped holes through slots, because the hole spacing along the
    stage is not published."""
    w = P.MAST_W / 2
    part = box(-8, 0, -w, w, 0, FOOT_H) + box(-FOOT_PLATE, 0, -w, w, 0, 8)
    for y0, y1 in ((w - 7, w), (-w, -w + 7)):
        part += prism_xz([(-8, 8), (-FOOT_PLATE, 8), (-8, FOOT_H)], y0, y1)
    for y in (-P.MAST_ROWS / 2, P.MAST_ROWS / 2):
        for z0, z1 in FOOT_SLOTS_Z:
            part -= box(-9, 1, y - P.M6 / 2, y + P.M6 / 2, z0, z1)
    for x, y in FOOT_DECK_BOLTS:
        part -= Pos(x, y, 0) * cyl_z(P.M6, 10, -1)
    return part


SOCKET_DEPTH = 35.0


def strut_points(side=1):
    """Top and foot points of one brace strut, in robot coordinates. The two
    struts run from the back of the stage down and out to the deck, one each
    side of the battery. side = +1 is the left strut."""
    top = (P.MAST_REAR_X - 24, side * 22, P.DECK_TOP + P.STRUT_TOP)
    foot = (P.STRUT_FOOT_X, side * P.STRUT_FOOT_Y, P.DECK_TOP + 24)
    return top, foot


def strut_frame(side=1):
    """Unit vector down the strut, a sideways unit vector that fixes how the
    square extrusion is turned about its own axis, and the point-to-point length."""
    top, foot = strut_points(side)
    d = [f - t for f, t in zip(foot, top)]
    n = math.sqrt(sum(c * c for c in d))
    d = [c / n for c in d]
    m = math.hypot(d[0], d[1])
    return tuple(d), (d[1] / m, -d[0] / m, 0.0), n


def _socket(axis, u):
    """Block with a square pocket for 20 x 20 extrusion, opening along `axis`."""
    block = box(-17, 17, -17, 17, -14, SOCKET_DEPTH)
    block -= box(-10.2, 10.2, -10.2, 10.2, 0, SOCKET_DEPTH + 1)
    block -= Pos(0, 0, SOCKET_DEPTH - 12) * cyl_x(P.M5, 40, -20)       # cross bolt
    return Plane(origin=(0, 0, 0), x_dir=u, z_dir=axis).location * block


STRUT_FOOT_BOLTS = [(-31, -26), (-31, 26), (31, -26), (31, 26)]


def strut_foot(side=1):
    """Deck end of a brace strut. The origin is on the deck under the strut's
    foot point; axes match the robot's."""
    d, u, _ = strut_frame(side)
    up = tuple(-c for c in d)
    part = box(-40, 40, -35, 35, 0, 6) + Pos(0, 0, 24) * _socket(up, u)
    part -= box(-80, 80, -80, 80, -60, 0)                              # flat on the deck
    for x, y in STRUT_FOOT_BOLTS:
        part -= Pos(x, y, 0) * cyl_z(P.M5, 8, -1)
        part -= Pos(x, y, 0) * cyl_z(11, 60, 6)                        # room for the bolt head
    return part


CROWN_SLOTS_Z = [(34, 54), (-78, -58)]


def strut_crown():
    """Stage end of both brace struts. The origin is on the stage's rear face at
    the struts' height, on the centreline; the stage is in +X."""
    w = P.MAST_W / 2
    part = box(-8, 0, -w, w, -84, 60)
    for side in (1, -1):
        d, u, _ = strut_frame(side)
        part += Pos(-24, side * 22, 0) * _socket(d, u)
    part -= box(0, 90, -150, 150, -150, 150)                           # flat on the stage
    for y in (-P.MAST_ROWS / 2, P.MAST_ROWS / 2):
        for z0, z1 in CROWN_SLOTS_Z:
            part -= box(-9, 1, y - P.M6 / 2, y + P.M6 / 2, z0, z1)
            part -= box(-90, -8, y - 7, y + 7, z0 - 4, z1 + 4)         # room for the bolt head
    return part


def post_foot():
    """Holds an upright 20 x 20 extrusion on the dock's baseboard."""
    part = box(-30, 30, -30, 30, 0, 6) + Pos(0, 0, 14) * _socket((0, 0, 1), (1, 0, 0))
    part -= box(-60, 60, -60, 60, -30, 0)
    for x, y in ((-22, -22), (22, 22), (-22, 22), (22, -22)):
        part -= Pos(x, y, 0) * cyl_z(P.M4, 8, -1)
    return part


# --- arm ---------------------------------------------------------------------------
SHELF_T = 8.0
SHELF_BACK = -90.0       # carriage face, relative to the arm's axis
SHELF_FRONT = 80.0
SHELF_HALF_W = 125.0
SHELF_WALL = 12.0
SHELF_WALL_HALF_W = 70.0
SHELF_DROP = 130.0       # back wall height below the shelf top
CLAMP_BOLTS = [(45, 112.5), (-45, 112.5), (45, -112.5), (-45, -112.5)]


def arm_shelf():
    """Carries the arm on the lift carriage, and the post for the overview
    camera. The origin is the centre of the arm's mounting face (on its joint 1
    axis); +X points forward. Four M6 bolts go into the carriage through
    sideways slots, because the hole spacing across the carriage is not
    dimensioned on the vendor's drawing."""
    part = box(SHELF_BACK, SHELF_FRONT, -SHELF_HALF_W, SHELF_HALF_W, -SHELF_T, 0)
    part += box(SHELF_BACK, SHELF_BACK + SHELF_WALL, -SHELF_WALL_HALF_W, SHELF_WALL_HALF_W, -SHELF_DROP, 0)
    x0 = SHELF_BACK + SHELF_WALL
    for y0, y1 in ((SHELF_WALL_HALF_W - 8, SHELF_WALL_HALF_W), (-SHELF_WALL_HALF_W, -SHELF_WALL_HALF_W + 8)):
        part += prism_xz([(x0, -SHELF_T), (60, -SHELF_T), (x0, -SHELF_DROP + 5)], y0, y1)
    part += box(-P.ARM_PLATE_X / 2 - 8, -P.ARM_PLATE_X / 2 - 0.5, -60, 60, 0, 6)     # stop rib behind the arm
    zc = -SHELF_DROP / 2
    for sy in (-1, 1):
        y = sy * P.CARRIAGE_HOLES_Y / 2
        for z in (zc - P.CARRIAGE_HOLES_Z / 2, zc + P.CARRIAGE_HOLES_Z / 2):
            part -= box(SHELF_BACK - 1, SHELF_BACK + SHELF_WALL + 1, y - 7, y + 7, z - P.M6 / 2, z + P.M6 / 2)
    for x, y in CLAMP_BOLTS:
        part -= Pos(x, y, 0) * cyl_z(P.INSERT_M5, SHELF_T + 2, -SHELF_T - 1)
    # socket for the overview camera's post, at the rear-left corner beside the lift
    part += Pos(SHELF_BACK, P.CAM_POST_Y, 0) * _socket((0, 0, 1), (1, 0, 0))
    return part


def clamp_bar():
    """Pins one short edge of the arm's base plate to the shelf, the same way
    Seeed clamps the arm to a table. Local +Y points away from the arm; y = 0
    is the plate's edge; z = 0 is the shelf top."""
    t = P.ARM_PLATE_T
    # the heel stops 0.5 mm short of the shelf, so tightening the bolts squeezes the plate
    part = box(-70, 70, 0.3, 25, 0.5, t + 8) + box(-70, 70, -8, 0.3, t, t + 8)
    for x in (-45, 45):
        part -= Pos(x, 12.5, 0) * cyl_z(P.M5, t + 10, -1)
    return part


# --- battery and electronics ----------------------------------------------------------
def battery_stop():
    """Block that stops the battery sliding; one at the middle of the front and
    side faces. The battery's face is the plane y = 0 and the battery sits in
    +Y. The slot takes a 25 mm strap over the top of the battery."""
    part = box(-35, 35, -6, 0, 0, 45) + box(-35, 35, -32, 0, 0, 6)
    for x0, x1 in ((-35, -30), (30, 35)):
        part += prism_yz([(-6, 6), (-32, 6), (-6, 45)], x0, x1)
    part -= box(-13.5, 13.5, -7, 1, 30, 35)
    for x in (-18, 18):
        part -= Pos(x, -19, 0) * cyl_z(P.M5, 8, -1)
    return part


TRAY = (120.0, 230.0, 4.0)


def electronics_tray(with_pi=True):
    """Flat tray on four feet. A 20 mm grid of pilot holes takes M3 self-tapping
    screws, so boards can go anywhere; one tray has Raspberry Pi 5 standoffs."""
    lx, ly, t = TRAY
    part = box(-lx / 2, lx / 2, -ly / 2, ly / 2, 6, 6 + t)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (lx / 2 - 8), sy * (ly / 2 - 8)
            part += Pos(x, y, 0) * cyl_z(14, 6)
            part -= Pos(x, y, 0) * cyl_z(P.M4, t + 8, -1)
    pi_c = (0.0, ly / 2 - 45)
    nx, ny = int((lx - 30) // 20), int((ly - 30) // 20)
    for i in range(nx + 1):
        for j in range(ny + 1):
            x, y = -nx * 10 + i * 20, -ny * 10 + j * 20
            if with_pi and abs(x - pi_c[0]) < 45 and abs(y - pi_c[1]) < 32:
                continue
            part -= Pos(x, y, 0) * cyl_z(2.6, t + 2, 5)
    if with_pi:
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = pi_c[0] + sx * P.PI_HOLES[0] / 2, pi_c[1] + sy * P.PI_HOLES[1] / 2
                part += Pos(x, y, 0) * cyl_z(6.5, 6, 6 + t)
                part -= Pos(x, y, 0) * cyl_z(2.2, 12, 6)
    return part


# --- sensors ---------------------------------------------------------------------------
PAD_T = 3.0              # pad plate thickness
PAD_STANDOFF = 3.0       # the board sits this far off the plate, clear of the parts on its back


def camera_pad():
    """Pad for a 32 x 32 mm USB camera board. The camera looks along +X; the
    pad's front face is the plane x = 0 and its centre is the origin. Four
    standoffs take M2 self-tapping screws on the board's 28 mm hole square;
    the middle is open for the board's cable."""
    half = P.CAMERA_BOARD / 2 + 3
    pad = box(-PAD_T, 0, -half, half, -half, half) - box(-PAD_T - 1, 1, -9, 9, -9, 9)
    h = P.CAMERA_HOLES / 2
    for sy in (-1, 1):
        for sz in (-1, 1):
            pad += Pos(0, sy * h, sz * h) * cyl_x(6.0, PAD_STANDOFF)
            pad -= Pos(0, sy * h, sz * h) * cyl_x(1.8, PAD_T + PAD_STANDOFF + 2, -PAD_T - 1)
    return pad


def camera_body():
    """Stand-in for the camera, in the pad's frame, for fit checks."""
    b = P.CAMERA_BOARD / 2
    return box(PAD_STANDOFF + 0.3, PAD_STANDOFF + 0.3 + P.CAMERA_DEPTH, -b, b, -b, b)


CAM_PAD = (24.0, 22.0, 46.0)       # camera centre relative to the top of its post


def head_cam_yaw():
    """Turn the camera inward so it faces the middle of the arm's work area."""
    x = P.ARM_X + SHELF_BACK + CAM_PAD[0]
    y = P.CAM_POST_Y + CAM_PAD[1]
    return math.degrees(math.atan2(-y, P.DECK_X / 2 + 250 - x))


def camera_head():
    """Caps the camera post and holds the overview camera, tilted down and
    turned in toward the work area. The origin is the top of the post; axes
    match the robot's."""
    part = _socket((0, 0, -1), (1, 0, 0))                      # cap over the post, cross bolt through it
    part += box(-8, CAM_PAD[0] - 16, CAM_PAD[1] - 12, CAM_PAD[1] + 12, 0, CAM_PAD[2] - 17)   # stalk from the cap to the pad's lower edge
    part += Pos(*CAM_PAD) * (Rot(0, 0, head_cam_yaw()) * (Rot(0, P.HEAD_CAM_TILT, 0) * camera_pad()))
    return part


RISER_SIDE = 62.0
RISER_TABS = [(-45, 0), (0, -45)]      # screw tabs point inboard, away from the deck's cut corner


def lidar_riser():
    """Short tower that lifts the lidar above the wheels and the electronics.
    The origin is on the deck top under the lidar's centre. Screw the lidar on
    first: four M2.5 x 8 screws go up through the top into its base, reached
    from inside the tower. Then fix the tower with two short wood screws; they
    must not go through the deck, because a wheel mount is underneath."""
    h, r = P.LIDAR_RISER, RISER_SIDE / 2
    part = box(-r, r, -r, r, 0, h) - box(-r + 3, r - 3, -r + 3, r - 3, -1, h - 5)
    hole = P.LIDAR_HOLES / 2
    for sx in (-1, 1):
        for sy in (-1, 1):
            part -= Pos(sx * hole, sy * hole, 0) * cyl_z(2.8, 12, h - 8)
    part -= box(-r - 1, -r + 4, -10, 10, h - 22, h - 8)        # cable window, inboard side
    part += box(-r - 22, -r, -14, 14, 0, 5) + box(-14, 14, -r - 22, -r, 0, 5)
    for x, y in RISER_TABS:
        part -= Pos(x, y, 0) * cyl_z(3.6, 8, -1)
    return part


# --- charging: robot side ---------------------------------------------------------------
REAR_CAM = (28.0, 144.0)    # rear camera pad: forward of the rear edge, above the deck


def rear_cam_turn(shape):
    """Face a pad-frame shape backwards and tip it up toward the dock's tag."""
    return Rot(0, 0, 180) * (Rot(0, -P.REAR_CAM_TILT, 0) * shape)


STAND_W = 130.0
STAND_H = 120.0
STAND_PANEL_X = 4.0      # panel's rear face, inboard of the deck's rear edge
STAND_TAB_BOLTS = [(22, 80), (50, 80), (22, -80), (50, -80)]


def connector_stand(reach):
    """Holds the robot-side charging connector at the deck's rear edge, facing
    backwards, and doubles as the battery's rear stop. The origin is on the
    deck top at the middle of the rear edge; +X points forward. `reach` is the
    distance from the rear edge to the battery."""
    w = STAND_W / 2
    zc = P.CONN_Z - P.DECK_TOP
    part = box(STAND_PANEL_X, STAND_PANEL_X + 6, -w, w, 0, STAND_H)
    for y0, y1 in ((w - 6, w), (-w, -w + 6)):
        part += prism_xz([(STAND_PANEL_X + 6, 0), (reach, 0), (reach, 45), (STAND_PANEL_X + 6, STAND_H)], y0, y1)
    for y0, y1 in ((w, w + 30), (-w - 30, -w)):
        part += box(STAND_PANEL_X + 6, reach, y0, y1, 0, 6)
    cw, ch = P.RCPT_CUT
    part -= box(STAND_PANEL_X - 1, STAND_PANEL_X + 7, -cw / 2, cw / 2, zc - ch / 2, zc + ch / 2)
    hw, hh = P.RCPT_HOLES
    for sy in (-1, 1):
        for sz in (-1, 1):
            part -= Pos(0, sy * hw / 2, zc + sz * hh / 2) * cyl_x(4.4, 8, STAND_PANEL_X - 1)
    for x, y in STAND_TAB_BOLTS:
        part -= Pos(x, y, 0) * cyl_z(P.M5, 8, -1)
    # rear camera pad above the panel, facing backwards and tipped up toward the dock's tag
    part += box(STAND_PANEL_X, REAR_CAM[0] + 4, -12, 12, STAND_H - 2, STAND_H + 5)
    part += Pos(REAR_CAM[0], 0, REAR_CAM[1]) * rear_cam_turn(camera_pad())
    return part


KEEL_HALF_W = 45.0
KEEL_DEPTH = 45.0
KEEL_DROP = 40.0
KEEL_BOLTS = [(25, 28), (25, -28)]


def dock_keel():
    """Guide block under the deck's rear edge. The dock's funnel catches it and
    centres the robot before the connector meets. The origin is on the deck
    underside at the middle of the rear edge; +X points forward."""
    w = KEEL_HALF_W
    part = prism_xy([(0, -w + 10), (12, -w), (KEEL_DEPTH, -w), (KEEL_DEPTH, w), (12, w), (0, w - 10)], -KEEL_DROP, 0)
    for x, y in KEEL_BOLTS:
        part -= Pos(x, y, 0) * cyl_z(P.INSERT_M5, 14, -13)
    return part


# --- charging: dock side -------------------------------------------------------------------
FUNNEL_DEPTH = 110.0
FUNNEL_H = 88.0
FUNNEL_GAP = 4.0         # clearance each side of the keel at the throat


def funnel_wall():
    """One guide wall of the dock. The robot's keel slides between two of these.
    The origin is at the narrow end on the side facing the keel; +X points out
    toward the approaching robot, +Y away from the centreline. Mirror it for
    the other side."""
    m = P.FUNNEL_MOUTH
    part = prism_xy([(0, 0), (FUNNEL_DEPTH, m), (FUNNEL_DEPTH, m + 8), (0, 20)], 0, FUNNEL_H)
    part += prism_xy([(0, 0), (FUNNEL_DEPTH, m), (FUNNEL_DEPTH, m + 30), (0, 50)], 0, 5)
    for x, y in ((20, 36), (90, m + 20)):
        part -= Pos(x, y, 0) * cyl_z(P.M4, 7, -1)
    return part


HOLDER_W = 140.0
HOLDER_FOOT = 75.0


def dock_holder(height):
    """Upright that carries the dock-side connector, on a foot that screws to
    the dock's baseboard. The connector faces +X; the origin is on the
    baseboard under the upright's front face. `height` is the connector's
    centre above the baseboard."""
    w = HOLDER_W / 2
    top = height + 62
    part = box(-HOLDER_FOOT, 0, -w, w, 0, 6) + box(-8, 0, -w, w, 0, top)
    for y0, y1 in ((-w, -w + 6), (w - 6, w)):
        part += prism_xz([(-8, 6), (-HOLDER_FOOT, 6), (-8, top)], y0, y1)
    cw, ch = P.PLUG_CUT
    part -= box(-9, 1, -cw / 2, cw / 2, height - ch / 2, height + ch / 2)
    for sy in (-1, 1):
        for sz in (-1, 1):
            part -= Pos(0, sy * (cw / 2 + 7), height + sz * (ch / 2 + 7)) * cyl_x(P.M3, 10, -9)
    for x, y in ((-45, -45), (-45, 45), (-62, 0)):
        part -= Pos(x, y, 0) * cyl_z(P.M4, 8, -1)
    return part


def tag_plate():
    """Flat plate for the printed AprilTag, with a clip for 20 x 20 extrusion.
    The tag faces +X."""
    s = P.TAG + 20
    part = box(0, 3, -s / 2, s / 2, 0, s)
    part += box(-24, 0, -14, 14, 20, 60) - box(-22, -1.8, -10.2, 10.2, 19, 61)
    part -= Pos(-12, 0, 40) * cyl_y(P.M5, 30, -15)
    return part
