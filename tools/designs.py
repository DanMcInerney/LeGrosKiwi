"""The two LeGrosKiwi designs under test.

Lengths in metres, masses in kg. x forward, y left. Numbers marked "est" are
my estimates, not vendor figures; DESIGNS.md lists which ones to measure.
"""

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
# 2026-11-24. Sizes and positions match cad/params.py, which uses the vendors'
# drawings; masses are from listings except where marked est.
C = dict(
    DECK, name="LeGrosKiwi-24M (B601-DM, ball-screw mast)", arm="DM", volts=24,
    deck=(0.6096, 0.6096, 0.018), deck_mass=4.2,        # 24 in square, corners cut
    wheels=[(0.2375, 0.2375), (0.2375, -0.2375), (-0.2375, 0.2375), (-0.2375, -0.2375)],
    wheel_mass=1.1,                 # wheel 0.63 + motor 0.30 + bearing, pod and adapter (est)
    stroke=0.600,
    parts=[
        dict(name="battery", size=(0.168, 0.26, 0.211), pos=(-0.156, 0, 0), mass=9.6, rgba=BLUE),    # LiTime 24 V 50 Ah
        dict(name="electronics_left", size=(0.12, 0.23, 0.06), pos=(0.005, 0.181, 0), mass=1.0, rgba=GREY),   # est
        dict(name="electronics_right", size=(0.12, 0.23, 0.06), pos=(0.005, -0.181, 0), mass=1.2, rgba=GREY), # est
        dict(name="mast", size=(0.0672, 0.112, 0.779), pos=(0.0736, 0, 0), mass=8.5, rgba=STEEL),     # shipping weight is 9.9 kg with its motor
        dict(name="lift_motor", size=(0.057, 0.057, 0.1935), pos=(0.0736, 0, 0.779), mass=1.6, rgba=GREY),   # est, with coupler housing
        dict(name="mast_foot_and_struts", size=(0.075, 0.112, 0.16), pos=(0.0025, 0, 0), mass=0.9, rgba=ORANGE),  # est
        dict(name="connector_stand", size=(0.061, 0.13, 0.12), pos=(-0.2745, 0, 0), mass=0.5, rgba=ORANGE),  # est, with connector
        dict(name="dock_keel", size=(0.045, 0.12, 0.04), pos=(-0.2825, 0, -0.058), mass=0.15, rgba=ORANGE),
        dict(name="lidar_and_riser", size=(0.062, 0.062, 0.101), pos=(0.165, 0.185, 0), mass=0.2, rgba=GREY),   # est
    ],
    carriage_parts=[
        dict(name="camera_post", size=(0.02, 0.02, 0.45), pos=(-0.09, 0.108, 0.227), mass=0.25, rgba=STEEL),   # est
        dict(name="camera_head", size=(0.03, 0.04, 0.05), pos=(-0.097, 0.108, 0.455), mass=0.1, rgba=ORANGE),  # est, with camera; kept behind the lens
        dict(name="arm_shelf", size=(0.17, 0.25, 0.008), pos=(-0.005, 0, -0.004), mass=0.45, rgba=ORANGE),   # est
        dict(name="shelf_back", size=(0.012, 0.14, 0.13), pos=(-0.084, 0, -0.065), mass=0.25, rgba=ORANGE),
        dict(name="carriage", size=(0.0078, 0.10, 0.10), pos=(-0.0939, 0, -0.065), mass=0.6, rgba=GREY),      # est
    ],
)

DESIGNS = {"A": A, "B": B, "C": C}
