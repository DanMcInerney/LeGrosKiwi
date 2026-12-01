"""The parts you print or cut for LeGrosKiwi, and stand-ins for bought parts,
each in its own local frame.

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
    return extrude(plane * Polygon(*points, align=None), y1 - y0, dir=(0, -1, 0))


def prism_yz(points, x0, x1):
    """Extrude a (y, z) outline from x0 to x1."""
    plane = Plane(origin=(x0, 0, 0), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return extrude(plane * Polygon(*points, align=None), x1 - x0)


def ring(n, bolt_circle, phase=0.0):
    return [(bolt_circle / 2 * math.cos(math.radians(phase + 360 * i / n)),
             bolt_circle / 2 * math.sin(math.radians(phase + 360 * i / n))) for i in range(n)]


# --- deck ----------------------------------------------------------------------
def deck_outline():
    """The deck's corners, (x, y) in mm, going round anticlockwise from the front right."""
    hx, hy, c = P.DECK_X / 2, P.DECK_Y / 2, P.CORNER_CUT
    a, b = c - hx, c - hy                            # where each corner cut meets the side and the end
    return [(hx, a), (b, hy), (-b, hy), (-hx, a), (-hx, -a), (-b, -hy), (b, -hy), (hx, -a)]


def deck(holes=()):
    """Plywood deck, top face at z = 0, with the four corners cut for the wheels."""
    d = prism_xy(deck_outline(), -P.DECK_T, 0)
    for x, y, dia in holes:
        d -= Pos(x, y, 0) * cyl_z(dia, P.DECK_T + 2, -P.DECK_T - 1)
    return d


# --- drivetrain ------------------------------------------------------------------
POD_W = 100.0        # across the axle
POD_FLANGE = 60.0    # how far the top flange runs inboard
POD_BOLTS = [(-18, 32), (-18, -32), (-46, 32), (-46, -32)]   # x inboard, y across
BRG_BOSS_OD = P.BRG_OD + 12
CSK_POCKET = (P.M3_CSK_HEAD[0] + 0.5, P.M3_CSK_HEAD[1] + 0.4)   # flat pocket for a countersunk M3 head


def wheel_pod():
    """Holds one wheel motor under the deck, with a 6907 bearing that shares the
    wheel's load with the motor's own bearings (the wheel overhangs the bearing,
    so the motor still carries part of it). +X points outward
    along the axle; the origin is on the axle at the pod wall's outer face.
    The motor's output-side face bolts to the inner face with six countersunk
    M3 x 10 screws that end up under the bearing; their heads sit in flat
    pockets below the face the bearing seats on."""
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
        pod -= Pos(0, y, z) * cyl_x(CSK_POCKET[0], CSK_POCKET[1], -CSK_POCKET[1])
    for x, y in POD_BOLTS:
        pod -= Pos(x, y, 0) * cyl_z(P.M5, 10, top - 8)
    return pod


HUB_FLANGE_OD = P.HUB_BC + 15
HUB_PILOT = 6.0                                  # length of the spigot in the wheel's bore
HUB_DISC_X = -P.POD_WALL + 1.0                   # face of the motor's output disc
HUB_HEAD_POCKET = (P.M3_SHCS_HEAD[0] + 0.7, P.M3_SHCS_HEAD[1] + 0.3)
HUB_SCREW_SEAT = P.HUB_FLANGE_X - HUB_HEAD_POCKET[1]     # where the M3 heads bear


def hub_adapter():
    """Joins the motor's output disc to the wheel. Drawn in the pod's frame.
    The 35 mm journal runs in the 6907 bearing and is solid apart from six M3
    clearance holes. The flange carries six M5 heat-set inserts for the wheel
    bolts. Six M3 socket head screws go in from the wheel side, before the
    wheel; their heads sit in pockets in the flange, just under the wheel's hub
    face, which notches the spigot that centres the wheel."""
    f0 = P.HUB_FLANGE_X - P.HUB_FLANGE_T
    part = cyl_x(P.BRG_ID, P.BRG_W + 0.3 - HUB_DISC_X, HUB_DISC_X)     # journal
    part += cyl_x(P.BRG_ID + 5, f0 - P.BRG_W - 0.3, P.BRG_W + 0.3)     # shoulder against the inner race
    part += cyl_x(HUB_FLANGE_OD, P.HUB_FLANGE_T, f0)
    part += cyl_x(P.HUB_BORE - 0.2, HUB_PILOT, P.HUB_FLANGE_X)         # spigot in the wheel's bore
    part -= cyl_x(6, 60, HUB_DISC_X - 1)
    for y, z in ring(P.MOTOR_OUT_N, P.MOTOR_OUT_BC, P.MOTOR_HOLE_PHASE):
        part -= Pos(0, y, z) * cyl_x(P.M3, 60, HUB_DISC_X - 1)
        part -= Pos(0, y, z) * cyl_x(HUB_HEAD_POCKET[0], HUB_PILOT + 10, HUB_SCREW_SEAT)
    for y, z in ring(P.HUB_N, P.HUB_BC, 30):
        part -= Pos(0, y, z) * cyl_x(P.INSERT_M5, P.HUB_FLANGE_T + 2, f0 - 1)
    return part


def hub_numbers():
    """Wheel overhang past the bearing's centre, the plastic between the M3
    holes and the journal's surface, and the M3 screw's grip (head seat to the
    motor's output disc), all in mm."""
    overhang = P.HUB_FLANGE_X + P.WHEEL_HUB_GRIP / 2 - P.BRG_W / 2
    wall = (P.BRG_ID - P.MOTOR_OUT_BC - P.M3) / 2
    return overhang, wall, HUB_SCREW_SEAT - HUB_DISC_X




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


ESTOP_PLATE_Z = (-70.0, 28.0)      # bracket plate, relative to the button's centre
ESTOP_SLOTS_Z = [(-62, -46), (-6, 10)]
ESTOP_PLATE_Y = (-110.0, P.MAST_W / 2)
ESTOP_TAB_Z = (-46.0, -40.0)       # shelf for the drag chain's fixed end
ESTOP_TAB_X = P.CHAIN_FIXED_X - P.MAST_REAR_X + 15


def estop_bracket():
    """Carries the emergency-stop button on the stage's rear face, to the right
    of the stage, and the drag chain's fixed end on a shelf under it. The
    origin is on the stage's rear face on its centreline, level with the
    button's centre; the stage is in +X. Four M6 bolts go into the stage's
    tapped holes through slots, as on mast_foot. The button faces backwards;
    its switch body sits beside the stage."""
    y0, y1 = ESTOP_PLATE_Y
    part = box(-8, 0, y0, y1, *ESTOP_PLATE_Z)
    for y in (-P.MAST_ROWS / 2, P.MAST_ROWS / 2):
        for z0, z1 in ESTOP_SLOTS_Z:
            part -= box(-9, 1, y - P.M6 / 2, y + P.M6 / 2, z0, z1)
    # the panel is thinned around the button to suit its ring nut
    part -= Pos(0, P.ESTOP_Y, 0) * cyl_x(P.ESTOP_BODY_D + 2, 8 - P.ESTOP_PANEL + 1, -8 + P.ESTOP_PANEL)
    part -= Pos(0, P.ESTOP_Y, 0) * cyl_x(P.ESTOP_HOLE, 10, -9)
    # shelf for the chain's fixed end, with a rib each side
    ch, cw = P.CHAIN_OUTER
    c0, c1 = P.CHAIN_Y - cw / 2 - 2, P.CHAIN_Y + cw / 2 + 2
    part += box(0, ESTOP_TAB_X, c0, c1, *ESTOP_TAB_Z)
    for r0 in (c0, c1 - 4):
        part += prism_xz([(0, ESTOP_TAB_Z[1]), (ESTOP_TAB_X - 10, ESTOP_TAB_Z[1]), (0, ESTOP_TAB_Z[1] + 15)], r0, r0 + 4)
    for dy in (-12, 12):
        part -= Pos(P.CHAIN_FIXED_X - P.MAST_REAR_X, P.CHAIN_Y + dy, 0) * cyl_z(P.M4, 10, ESTOP_TAB_Z[0] - 1)
    return part


def estop_button():
    """Stand-in for the button: head in front of the panel, switch body behind
    it. Same frame as estop_bracket."""
    face = -8 + P.ESTOP_PANEL
    head = cyl_x(P.ESTOP_HEAD_D, P.ESTOP_HEAD_H, -8 - P.ESTOP_HEAD_H)
    body = cyl_x(P.ESTOP_BODY_D, P.ESTOP_DEPTH, face)
    return Pos(0, P.ESTOP_Y, 0) * (head + body)


# --- drag chain ------------------------------------------------------------------
CHAIN_FIXED_TOP = P.ESTOP_Z + ESTOP_TAB_Z[0]          # fixed end, under the e-stop bracket's shelf
CHAIN_MOVING_TOP = P.ARM_BASE_MIN - P.SHELF_PLATE_T   # moving end, under the shelf plate, lift down
CHAIN_MOVING_X = P.CHAIN_FIXED_X + 2 * P.CHAIN_R


def chain_length():
    """Length of chain along its centreline, mm: two straight runs that reach
    from the fixed end to CHAIN_SLACK below the moving end's lowest position,
    plus the half turn."""
    straight = CHAIN_FIXED_TOP - CHAIN_MOVING_TOP + 2 * P.CHAIN_SLACK
    return straight + math.pi * P.CHAIN_R


def drag_chain(lift):
    """Stand-in for the drag chain that carries the arm's power lead and USB
    cables from the stage to the shelf, in robot coordinates, with the shelf
    `lift` mm above its lowest position. It hangs in a U to the right of the
    stage: the fixed run beside the stage, the moving run under the shelf."""
    h, w = P.CHAIN_OUTER
    r = P.CHAIN_R
    top_m = CHAIN_MOVING_TOP + lift
    turn = (CHAIN_FIXED_TOP + top_m - (chain_length() - math.pi * r)) / 2    # centre of the half turn
    if turn > min(CHAIN_FIXED_TOP, top_m):
        raise ValueError(f"drag chain too short at lift {lift}: its turn would be above an end")
    y0, y1 = P.CHAIN_Y - w / 2, P.CHAIN_Y + w / 2
    xf, xm = P.CHAIN_FIXED_X, CHAIN_MOVING_X
    part = box(xf - h / 2, xf + h / 2, y0, y1, turn, CHAIN_FIXED_TOP)
    part += box(xm - h / 2, xm + h / 2, y0, y1, turn, top_m)
    ring_ = cyl_y(2 * r + h, w, y0) - cyl_y(2 * r - h, w + 2, y0 - 1)
    part += (Pos(xf + r, 0, turn) * ring_) & box(xf - h, xm + h, y0 - 1, y1 + 1, turn - r - h, turn)
    return part


# --- arm shelf -----------------------------------------------------------------------
# Shelf frame: origin at the centre of the arm's mounting face (on its joint 1
# axis), which is the shelf plate's top; +X forward.
SHELF_FRONT = 80.0
SHELF_BACK = P.CARRIAGE_FACE_X - P.ARM_X     # the plate's back edge is on the carriage face
SHELF_HALF_W = 125.0
EAR_Y = P.MAST_W / 2 + 8                     # rear-left ear beside the stage, for the camera post
EAR_BACK = SHELF_BACK - 45
SOCKET_XY = (P.CAM_POST_X - P.ARM_X, P.CAM_POST_Y)
SOCKET_FLOOR = 14.0
SOCKET_BOLTS = [(-30, 4), (-30, -18), (0, -31)]     # relative to the post's centre
CLAMP_BOLT = (45.0, 12.5)                    # in the clamp bar's frame
CLAMP_BOLTS = [(sx * CLAMP_BOLT[0], sy * (P.ARM_PLATE_Y / 2 + CLAMP_BOLT[1])) for sx in (1, -1) for sy in (1, -1)]
BRACKET_BOLTS_X = (-65.0, 35.0)              # countersunk M5, flush under the arm's base plate
STOP_STRIP = (18.0, 12.0, 120.0)             # stop behind the arm's base plate: x, z, y; cut from the shelf plywood
STOP_SCREWS_Y = (-20.0, 20.0)


def shelf_outline():
    """The shelf plate's corners, (x, y) in mm in the shelf frame."""
    return [(SHELF_FRONT, -SHELF_HALF_W), (SHELF_FRONT, SHELF_HALF_W), (EAR_BACK, SHELF_HALF_W),
            (EAR_BACK, EAR_Y), (SHELF_BACK, EAR_Y), (SHELF_BACK, -SHELF_HALF_W)]


def shelf_plate_holes():
    """Holes through the shelf plate: (x, y, drill mm, what for), shelf frame."""
    holes = [(x, y, P.M5, "clamp bar bolt") for x, y in CLAMP_BOLTS]
    holes += [(x, sy * P.CARRIAGE_HOLES_Y / 2, P.M5, "shelf bracket (countersink from the top)")
              for x in BRACKET_BOLTS_X for sy in (1, -1)]
    x_strip = SHELF_BACK + 1 + STOP_STRIP[0] / 2
    holes += [(x_strip, y, P.M4, "stop strip (wood screw from below)") for y in STOP_SCREWS_Y]
    holes += [(SOCKET_XY[0] + x, SOCKET_XY[1] + y, P.M5, "camera post socket") for x, y in SOCKET_BOLTS]
    holes += [(CHAIN_MOVING_X - P.ARM_X, P.CHAIN_Y + dy, P.M4, "drag chain moving end (countersink from the top)") for dy in (-12, 12)]
    return holes


def bracket_clearances():
    """How far the top carriage bolt's head stays below the bracket's gusset,
    and how far the bracket's short leg runs past the lower carriage bolt, mm."""
    top_bolt = -P.CARRIAGE_DROP + P.CARRIAGE_HOLES_Z / 2
    low_bolt = -P.CARRIAGE_DROP - P.CARRIAGE_HOLES_Z / 2
    gusset_low = -P.SHELF_PLATE_T - P.BRACKET_T - P.BRACKET_GUSSET
    leg_end = -P.SHELF_PLATE_T - P.BRACKET_LEGS[1]
    return gusset_low - (top_bolt + P.M6_SHCS_HEAD[0] / 2), low_bolt - leg_end


def shelf_plate():
    """Plywood plate that carries the arm, on two steel shelf brackets bolted
    to the lift carriage. Top face at z = 0."""
    part = prism_xy(shelf_outline(), -P.SHELF_PLATE_T, 0)
    for x, y, d, _ in shelf_plate_holes():
        part -= Pos(x, y, 0) * cyl_z(d, P.SHELF_PLATE_T + 2, -P.SHELF_PLATE_T - 1)
    return part


def shelf_bracket():
    """Stand-in for a bought gusseted steel shelf bracket. The origin is the
    outside of its corner; the long leg runs along +X, the short leg down -Z.
    Drill the short leg for the carriage's M6 holes and the long leg for two
    M5 countersunk bolts through the plate."""
    h, v = P.BRACKET_LEGS
    w, t, g = P.BRACKET_W, P.BRACKET_T, P.BRACKET_GUSSET
    part = box(0, h, -w / 2, w / 2, -t, 0) + box(0, t, -w / 2, w / 2, -v, 0)
    part += prism_xz([(t, -t), (t + g, -t), (t, -t - g)], -t / 2, t / 2)
    return part


def stop_strip():
    """Wood strip screwed to the plate behind the arm's base plate, so the arm
    cannot slide back. Shelf frame."""
    x0 = SHELF_BACK + 1
    lx, lz, ly = STOP_STRIP
    return box(x0, x0 + lx, -ly / 2, ly / 2, 0, lz)


def camera_socket():
    """Holds the overview camera's 20 x 20 post upright on the plate's rear-left
    ear. The origin is on the plate top under the post's centre; three M5 bolts
    go through tabs and the plate, with nuts underneath."""
    part = Pos(0, 0, SOCKET_FLOOR) * _socket((0, 0, 1), (1, 0, 0))
    part += box(-40, -17, -25, 17, 0, 8) + box(-17, 17, -44, -17, 0, 8)
    for x, y in SOCKET_BOLTS:
        part -= Pos(x, y, 0) * cyl_z(P.M5, 10, -1)
    return part


def clamp_bar():
    """Pins one short edge of the arm's base plate to the shelf, the same way
    Seeed clamps the arm to a table. Two M5 bolts go down through the bar and
    the plate, with washers and nuts underneath. Local +Y points away from the
    arm; y = 0 is the plate's edge; z = 0 is the shelf top."""
    t = P.ARM_PLATE_T
    # the heel stops 0.5 mm short of the shelf, so tightening the bolts squeezes the plate
    part = box(-70, 70, 0.3, 25, 0.5, t + 8) + box(-70, 70, -8, 0.3, t, t + 8)
    for x in (-CLAMP_BOLT[0], CLAMP_BOLT[0]):
        part -= Pos(x, CLAMP_BOLT[1], 0) * cyl_z(P.M5, t + 10, -1)
    return part


def camera_post_length():
    """Post cut length: puts the camera HEAD_CAM_HEIGHT above the mounting face."""
    return P.HEAD_CAM_HEIGHT - CAM_PAD[2] - 4 - SOCKET_FLOOR


def shelf_layout():
    """Everything that rides the lift: (label, kind, part, location in the
    shelf frame). build.py places it at both ends of travel; tools/designs.py
    weighs it."""
    sx, sy = SOCKET_XY
    post_len = camera_post_length()
    head = Pos(sx, sy, SOCKET_FLOOR + 4 + post_len)
    e = P.EXTRUSION / 2
    car_x0 = P.MAST_REAR_X + P.MAST_PROFILE - P.ARM_X
    c = P.CARRIAGE / 2
    return [
        ("carriage", "bought", box(car_x0, SHELF_BACK, -c, c, -P.CARRIAGE_DROP - c, -P.CARRIAGE_DROP + c), None),
        ("shelf_plate", "wood", shelf_plate(), None),
        ("shelf_bracket_left", "bought", shelf_bracket(), Pos(SHELF_BACK, P.CARRIAGE_HOLES_Y / 2, -P.SHELF_PLATE_T)),
        ("shelf_bracket_right", "bought", shelf_bracket(), Pos(SHELF_BACK, -P.CARRIAGE_HOLES_Y / 2, -P.SHELF_PLATE_T)),
        ("shelf_stop_strip", "wood", stop_strip(), None),
        ("arm_base_plate", "arm", box(-P.ARM_PLATE_X / 2, P.ARM_PLATE_X / 2, -P.ARM_PLATE_Y / 2, P.ARM_PLATE_Y / 2, 0, P.ARM_PLATE_T), None),
        ("arm_base_motor", "arm", cyl_z(92, 71, P.ARM_PLATE_T), None),
        ("clamp_bar_left", "printed", clamp_bar(), Pos(0, P.ARM_PLATE_Y / 2, 0)),
        ("clamp_bar_right", "printed", clamp_bar(), Pos(0, -P.ARM_PLATE_Y / 2, 0) * Rot(0, 0, 180)),
        ("camera_socket", "printed", camera_socket(), Pos(sx, sy, 0)),
        ("camera_post_2020", "bought", box(sx - e, sx + e, sy - e, sy + e, SOCKET_FLOOR + 2, SOCKET_FLOOR + 2 + post_len), None),
        ("camera_head", "printed", camera_head(), head),
        ("head_camera", "bought", Pos(*CAM_PAD) * (Rot(0, 0, head_cam_yaw()) * (Rot(0, P.HEAD_CAM_TILT, 0) * camera_body())), head),
    ]


# --- battery -----------------------------------------------------------------------------
BATT_BLOCK_SCREWS = [(-25.0, -P.BATT_BLOCK_CUT / 2), (25.0, -P.BATT_BLOCK_CUT / 2)]


def battery_block():
    """Wood block that stops the battery sliding: a 30 mm slice of a 2x4 stud,
    lying on its wide face, screwed to the deck from below with two wood
    screws. The battery's face is the plane y = 0 and the battery sits in +Y."""
    thick, wide = P.STUD
    return box(-wide / 2, wide / 2, -P.BATT_BLOCK_CUT, 0, 0, thick)


def battery_block_places():
    """(x, y, turn in degrees) of the three blocks on the deck: one at the
    middle of the battery's front face and one on each side."""
    front = P.BATT_CX + P.BATT_X / 2
    return [(P.BATT_SIDE_STOP_X, -P.BATT_Y / 2, 0), (front, 0, 90), (P.BATT_SIDE_STOP_X, P.BATT_Y / 2, 180)]


def strap_loop():
    """Stand-in for a bought screw-in loop that anchors the battery strap.
    Centred on its footprint, on the deck."""
    lx, ly, lz = P.STRAP_LOOP
    return box(-lx / 2, lx / 2, -ly / 2, ly / 2, 0, lz)


def strap_loop_places():
    """(x, y) of the two loops, one each side of the battery."""
    y = P.BATT_Y / 2 + 2 + P.STRAP_LOOP[1] / 2
    return [(P.STRAP_X, y), (P.STRAP_X, -y)]


def strap_loop_screws(x, y):
    s = P.STRAP_LOOP_SCREWS / 2
    return [(x - s, y), (x + s, y)]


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
    x = P.CAM_POST_X + CAM_PAD[0]
    y = P.CAM_POST_Y + CAM_PAD[1]
    return math.degrees(math.atan2(-y, P.DECK_X / 2 + 250 - x))


def camera_head():
    """Caps the camera post and holds the overview camera, tilted down and
    turned in toward the work area. The origin is the top of the post; axes
    match the robot's."""
    part = _socket((0, 0, -1), (1, 0, 0))                      # cap over the post, cross bolt through it
    part += box(-8, CAM_PAD[0] - 16, CAM_PAD[1] - 12, CAM_PAD[1] + 12, 0, CAM_PAD[2] - 12)   # stalk overlaps the tilted pad's lower edge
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
REAR_CAM = (29.0, 144.0)    # rear camera pad: forward of the rear edge, above the deck; the tilted camera stays inside the deck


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
FUNNEL_GAP = 4.0         # clearance each side of the keel at the throat


def funnel_block_outline():
    """Plan outline of one funnel block: a length of 2x4 stud standing on edge,
    set at an angle. The origin is at the throat on the face toward the keel;
    +X points out toward the approaching robot, +Y away from the centreline.
    The inner face runs from the throat to FUNNEL_MOUTH further out at
    FUNNEL_DEPTH; the ends are cut square."""
    thick, _ = P.STUD
    length = math.hypot(FUNNEL_DEPTH, P.FUNNEL_MOUTH)
    ux, uy = FUNNEL_DEPTH / length, P.FUNNEL_MOUTH / length
    nx, ny = -uy * thick, ux * thick
    return [(0, 0), (FUNNEL_DEPTH, P.FUNNEL_MOUTH), (FUNNEL_DEPTH + nx, P.FUNNEL_MOUTH + ny), (nx, ny)]


def funnel_block():
    """One funnel block, left of the centreline; mirror it for the right. Two
    wood screws come up through the baseboard into it."""
    return prism_xy(funnel_block_outline(), 0, P.STUD[1])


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


