"""The LeGrosKiwi designs under test.

Lengths in metres, masses in kg. x forward, y left. Numbers marked "est" are
my estimates, not vendor figures; DESIGNS.md lists which ones to measure.

A, B and C are historical square-deck studies. C takes its centered-mast
geometry from the preserved cad/params.py and cad/parts.py. Current rectangular
mass and wheel loads are computed by tools/footprint_balance.py.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cad"))
import params as P
import parts as K
from build123d import Pos, Rot

DECK = dict(
    deck=(0.61, 0.61, 0.018), deck_top=0.13, deck_mass=4.6,     # 18 mm birch ply
    wheel_radius=0.076, wheel_width=0.045,
    wheels=[(0.255, 0.255), (0.255, -0.255), (-0.255, 0.255), (-0.255, -0.255)],
    arm_xy=(0.205, 0.0),            # joint 1 axis, 100 mm behind the front edge
    arm_setback=0.10,
    arm_base_min=0.30,              # arm mounting face above the floor, lift down
)

BLUE, GREY, STEEL, ORANGE = [0.1, 0.3, 0.6, 1], [0.3, 0.3, 0.35, 1], [0.6, 0.62, 0.65, 1], [0.85, 0.45, 0.1, 1]

# Design A: 24 V, B601-DM arm, standing-desk column with a drop sled.
# Column: Progressive Automations LG-02, 597 mm retracted, 648 mm travel, 6.8 kg.
# The arm hangs from the column's top plate on a sled 427 mm long, which puts
# the arm's base 300 mm above the floor with the column down.
A = dict(
    DECK, name="LeGrosKiwi-24 (B601-DM, desk column)", arm="DM", volts=24,
    wheel_mass=1.2,                 # est: Nexus 152 mm wheel + DM-J4310 + mount
    stroke=0.648,
    parts=[
        dict(name="battery", size=(0.172, 0.33, 0.214), pos=(-0.205, 0, 0), mass=10.4, rgba=BLUE),   # est: 24 V 50 Ah LiFePO4
        dict(name="electronics", size=(0.16, 0.20, 0.07), pos=(-0.03, 0.19, 0), mass=1.5, rgba=GREY),
        dict(name="column_outer", size=(0.08, 0.06, 0.597), pos=(0.05, 0, 0), mass=3.0, rgba=STEEL),  # split of the 6.8 kg is est
        dict(name="dock_connector", size=(0.03, 0.10, 0.05), pos=(-0.29, 0, -0.068), mass=0.2, rgba=ORANGE),  # under the rear edge
        dict(name="rear_camera", size=(0.02, 0.04, 0.03), pos=(-0.29, 0, 0.215), mass=0.05, rgba=GREY),
    ],
    mid_stage=dict(name="column_mid", size=(0.07, 0.052, 0.59), pos=(0.05, 0, 0.004), mass=1.9, rgba=[0.5, 0.52, 0.55, 1]),
    carriage_parts=[
        dict(name="arm_shelf", size=(0.16, 0.21, 0.008), pos=(0, 0, -0.004), mass=0.4),
        dict(name="sled_upright", size=(0.02, 0.08, 0.435), pos=(-0.08, 0, 0.2135), mass=0.9, rgba=GREY),   # 2080 extrusion
        dict(name="sled_top", size=(0.20, 0.10, 0.008), pos=(-0.155, 0, 0.431), mass=0.3),
        dict(name="column_inner", size=(0.06, 0.045, 0.59), pos=(-0.155, 0, 0.132), mass=1.9, rgba=STEEL),   # est
    ],
)

# Design B: 48 V, B601-RS arm, ball-screw linear module as a fixed mast.
# Module: VXB enclosed stage, 600 mm travel, 1605 ball screw, two MGN15 rails.
# Its overall length and mass are not published; 0.83 m and 8 kg are estimates.
B = dict(
    DECK, name="LeGrosKiwi-48 (B601-RS, ball-screw mast)", arm="RS", volts=48,
    wheel_mass=1.3,                 # est: Nexus 152 mm wheel + RobStride 02 + mount
    stroke=0.600,
    parts=[
        dict(name="battery", size=(0.18, 0.26, 0.276), pos=(-0.20, 0, 0), mass=17.1, rgba=BLUE),      # 48 V 30 Ah GC2 LiFePO4
        dict(name="electronics", size=(0.16, 0.20, 0.07), pos=(-0.03, 0.19, 0), mass=2.2, rgba=GREY),
        dict(name="mast", size=(0.07, 0.09, 0.83), pos=(0.07, 0, 0), mass=8.0, rgba=STEEL),            # est
        dict(name="lift_motor", size=(0.057, 0.057, 0.137), pos=(0.07, 0, 0.83), mass=1.5, rgba=GREY), # brake stepper
        dict(name="dock_connector", size=(0.03, 0.10, 0.05), pos=(-0.29, 0, -0.068), mass=0.2, rgba=ORANGE),  # under the rear edge
        dict(name="rear_camera", size=(0.02, 0.04, 0.03), pos=(-0.29, 0, 0.277), mass=0.05, rgba=GREY),
    ],
    carriage_parts=[
        dict(name="arm_shelf", size=(0.16, 0.21, 0.008), pos=(0, 0, -0.004), mass=0.4),
        dict(name="shelf_back", size=(0.008, 0.12, 0.16), pos=(-0.084, 0, 0.076), mass=0.4),
        dict(name="shelf_gussets", size=(0.07, 0.008, 0.07), pos=(-0.045, 0.06, 0.035), mass=0.2),
        dict(name="carriage", size=(0.02, 0.10, 0.12), pos=(-0.098, 0, 0.076), mass=0.6, rgba=GREY),
    ],
)

# Design C: 24 V, B601-DM arm, ball-screw mast. This is the build chosen on
# 2026-11-24. Masses are from listings except where marked est.
MM = 0.001
PLY_DENSITY = 680.0      # kg/m3, birch plywood (est)
STEEL_DENSITY = 7850.0   # kg/m3


def deck_mass(area_m2):
    return PLY_DENSITY * area_m2 * P.DECK_T * MM


def _area(points):
    return abs(sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(points, points[1:] + points[:1]))) / 2


def _base_box(name, size, centre_xy, z_bottom, mass, rgba):
    """A box on the base, in mm: size, centre in plan, underside above the deck top."""
    return dict(name=name, size=tuple(s * MM for s in size), pos=(centre_xy[0] * MM, centre_xy[1] * MM, z_bottom * MM),
                mass=mass, rgba=rgba)


def _carriage_box(name, size, centre, mass, rgba):
    """A box on the carriage, in mm: size and centre relative to the arm's mounting face."""
    return dict(name=name, size=tuple(s * MM for s in size), pos=tuple(c * MM for c in centre), mass=mass, rgba=rgba)


def _size(solid):
    bb = solid.bounding_box()
    return (bb.size.X, bb.size.Y, bb.size.Z), bb


def _base_cad(name, solid, mass, rgba):
    """A base box around a CAD solid placed in robot coordinates."""
    size, bb = _size(solid)
    return _base_box(name, size, (bb.center().X, bb.center().Y), bb.min.Z - P.DECK_TOP, mass, rgba)


def _carriage_cad(name, solid, mass, rgba):
    """A carriage box around a CAD solid placed in the shelf frame."""
    size, bb = _size(solid)
    c = bb.center()
    return _carriage_box(name, size, (c.X, c.Y, c.Z), mass, rgba)


# kg; est unless a listing is cited
SHELF_MASS = {
    "carriage": 0.6,
    "shelf_plate": PLY_DENSITY * K.shelf_plate().volume * 1e-9,
    "shelf_bracket_left": STEEL_DENSITY * K.shelf_bracket().volume * 1e-9,
    "shelf_bracket_right": STEEL_DENSITY * K.shelf_bracket().volume * 1e-9,
    "shelf_stop_strip": PLY_DENSITY * K.stop_strip().volume * 1e-9,
    "clamp_bar_left": 0.06,             # with two M5 bolts, washers and nuts
    "clamp_bar_right": 0.06,
    "camera_socket": 0.05,              # with its bolts
}
SHELF_RGBA = dict(wood=[0.78, 0.63, 0.4, 1], printed=ORANGE, bought=GREY)


def _design_c():
    rear = -P.DECK_X / 2
    mast_x = P.MAST_REAR_X + P.MAST_PROFILE / 2
    stand_reach = P.BATT_CX - P.BATT_X / 2 - rear
    parts = [
        _base_box("battery", (P.BATT_X, P.BATT_Y, P.BATT_Z), (P.BATT_CX, 0), 0, 9.6, BLUE),    # LiTime 24 V 50 Ah
        _base_box("electronics_left", P.ELEC_ZONE, (P.ELEC_X, P.ELEC_Y), 0, 1.0, GREY),        # est
        _base_box("electronics_right", P.ELEC_ZONE, (P.ELEC_X, -P.ELEC_Y), 0, 1.2, GREY),      # est
        _base_box("mast", (P.MAST_PROFILE, P.MAST_W, P.MAST_BODY), (mast_x, 0), 0, 8.5, STEEL),  # shipping weight is 9.9 kg with its motor
        _base_box("lift_motor", (P.LIFT_MOTOR, P.LIFT_MOTOR, P.MAST_COUPLER + P.LIFT_MOTOR_L), (mast_x, 0), P.MAST_BODY, 1.4, GREY),  # est, with coupler housing
        _base_box("mast_foot_and_struts", (K.FOOT_PLATE, P.MAST_W, K.FOOT_H), (P.MAST_REAR_X - K.FOOT_PLATE / 2, 0), 0, 0.9, ORANGE),  # est
        _base_cad("estop", Pos(P.MAST_REAR_X, 0, P.ESTOP_Z) * (K.estop_bracket() + K.estop_button()), 0.2, ORANGE),  # est, bracket and button
        _base_cad("drag_chain", K.drag_chain(0.0), 0.15, GREY),     # est, with its cables; carried on the base
        _base_box("connector_stand", (stand_reach, K.STAND_W, K.STAND_H), (rear + stand_reach / 2, 0), 0, 0.5, ORANGE),  # est, with connector
        _base_box("dock_keel", (K.KEEL_DEPTH, 2 * K.KEEL_HALF_W, K.KEEL_DROP), (rear + K.KEEL_DEPTH / 2, 0), -P.DECK_T - K.KEEL_DROP, 0.15, ORANGE),
        _base_box("lidar_and_riser", (K.RISER_SIDE, K.RISER_SIDE, P.LIDAR_RISER + P.LIDAR_BODY[2]), P.LIDAR_XY, 0, 0.2, GREY),   # est
    ]
    block = K.battery_block()
    for j, (x, y, rot) in enumerate(K.battery_block_places()):
        parts.append(_base_cad(f"battery_block_{j}", Pos(x, y, P.DECK_TOP) * Rot(0, 0, rot) * block, 450.0 * block.volume * 1e-9, ORANGE))  # pine, 450 kg/m3

    # Carriage parts are placed relative to the arm's mounting face.
    carriage = [_carriage_cad(label, loc * part if loc is not None else part, SHELF_MASS[label], SHELF_RGBA[kind])
                for label, kind, part, loc in K.shelf_layout()
                if label not in ("arm_base_plate", "arm_base_motor", "camera_post_2020", "camera_head", "head_camera")]
    # The camera's post and head are drawn as boxes that stop behind the lens, so
    # camera_view.py's rays start outside them.
    sx, sy = P.CAM_POST_X - P.ARM_X, P.CAM_POST_Y
    post = K.camera_post_length()
    post_z = K.SOCKET_FLOOR + 2
    carriage += [
        _carriage_box("camera_post", (P.EXTRUSION, P.EXTRUSION, post), (sx, sy, post_z + post / 2), 0.5 * post * MM, STEEL),  # 2020 extrusion, 0.5 kg/m
        _carriage_box("camera_head", (30, 40, 50), (sx - 7, sy, post_z + post + 3), 0.1, ORANGE),       # est, with camera
    ]
    hx, hy = P.WHEEL_X * MM, P.WHEEL_Y * MM
    return dict(
        DECK, name="LeGrosKiwi-24M (B601-DM, ball-screw mast)", arm="DM", volts=24,
        deck=(P.DECK_X * MM, P.DECK_Y * MM, P.DECK_T * MM), deck_top=P.DECK_TOP * MM,
        deck_mass=deck_mass(_area(K.deck_outline()) * MM * MM),
        wheel_radius=P.WHEEL_D / 2 * MM, wheel_width=P.WHEEL_W * MM,
        wheels=[(hx, hy), (hx, -hy), (-hx, hy), (-hx, -hy)],
        wheel_mass=1.1,                 # wheel 0.63 + motor 0.30 + bearing, pod and adapter (est)
        arm_xy=(P.ARM_X * MM, 0.0), arm_setback=(P.DECK_X / 2 - P.ARM_X) * MM,
        arm_base_min=P.ARM_BASE_MIN * MM, stroke=P.STROKE * MM,
        parts=parts, carriage_parts=carriage,
    )


C = _design_c()

DESIGNS = {"A": A, "B": B, "C": C}
