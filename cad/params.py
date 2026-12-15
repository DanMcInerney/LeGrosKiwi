"""Square reference chassis and common hardware dimensions, in millimetres.

The selected rectangle is the 24x22 candidate in docs/footprint/fit.json.
Its dimensions and rigid placement deltas are applied by cad/compact.py.

Each vendor dimension carries a status:
  "sheet"    read from the vendor's drawing, datasheet or 3D model
  "listing"  from a product page or reseller text
  "assumed"  my placeholder; measure the real part before printing
build.py prints the assumed values so they are not forgotten.

Axes: x forward, y left, z up. Origin on the floor under the deck centre.
"""
import math

STATUS = {}


def v(name, value, status, note=""):
    STATUS[name] = (value, status, note)
    return value


# --- deck -----------------------------------------------------------------
WIDTH = 609.6                      # overall width of the robot: 24.0 in
LENGTH = 609.6                     # overall length: 24.0 in
DECK_X = LENGTH                    # deck is as long as the wheels' outer edges
DECK_T = 18.0                      # birch plywood
DECK_TOP = 130.0                   # above the floor
DECK_BOTTOM = DECK_TOP - DECK_T

# --- wheels: Nexus 152 mm double aluminium omni wheel (14083 or 14085) -------
WHEEL_D = v("wheel_diameter", 152.0, "sheet", "Nexus drawing 14085")
WHEEL_W = v("wheel_width", 38.4, "sheet", "Nexus drawing; resellers say 29")
WHEEL_HUB_GRIP = v("wheel_hub_grip", 28.0, "sheet", "Nexus 14085 hub face-to-face; roller envelope is wider")
HUB_BORE = v("wheel_hub_bore", 25.0, "sheet", "Nexus drawing")
HUB_BC = v("wheel_hub_bolt_circle", 47.5, "sheet", "6 holes of 5.2 mm")
HUB_N = 6
HUB_BOLT = v("wheel_hub_bolt", 5.0, "assumed", "M5 through the 5.2 mm holes; bolt size not published")
AXLE_Z = WHEEL_D / 2
# Each wheel sits at 45 degrees, so it reaches this far sideways from its contact point.
WHEEL_REACH = (WHEEL_W / 2 + WHEEL_D / 2) / math.sqrt(2)
WHEEL_X = LENGTH / 2 - WHEEL_REACH # contact point, forward of centre
WHEEL_Y = WIDTH / 2 - WHEEL_REACH  # contact point, left of centre
DECK_Y = WIDTH                     # deck is as wide as the wheels' outer edges

# --- wheel motors: Damiao DM-J4310-2EC ---------------------------------------
MOTOR_D = v("wheel_motor_diameter", 57.0, "sheet", "Damiao drawing")
MOTOR_L = v("wheel_motor_housing_length", 45.0, "sheet", "46 including the output disc")
MOTOR_MOUNT_BC = v("wheel_motor_mount_bolt_circle", 50.0, "sheet", "6 x M3, 5 deep, output-side face")
MOTOR_MOUNT_N = 6
MOTOR_OUT_D = v("wheel_motor_output_disc", 35.0, "sheet", "stands 1 mm proud")
MOTOR_OUT_BC = v("wheel_motor_output_bolt_circle", 27.0, "sheet", "6 x M3, 5 deep")
MOTOR_OUT_N = 6
MOTOR_HOLE_PHASE = v("wheel_motor_hole_angle", 0.0, "assumed", "angle of the first hole; check on the motor")

# --- wheel support bearing: 6907-2RS -----------------------------------------
BRG_ID, BRG_OD, BRG_W = 35.0, 55.0, 10.0

# --- wheel hub adapter ------------------------------------------------------------
HUB_RUN_GAP = 1.0                  # turning hub flange to the mount's bearing boss
HUB_FLANGE_T = 8.0                 # holds a short M5 heat-set insert (5.8 mm); a standard 9.5 mm one is too long
HUB_FLANGE_X = BRG_W + HUB_RUN_GAP + HUB_FLANGE_T   # wheel's inner face, out from the pod wall

# --- lift: VXB enclosed stage, 600 mm travel ---------------------------------
MAST_BODY = v("mast_body_length", 779.0, "sheet", "VXB listing drawing")
MAST_W = v("mast_width", 112.0, "sheet", "112 at the carriage side, 100 at the base")
MAST_PROFILE = v("mast_profile_depth", 67.2, "sheet")
MAST_TO_CARRIAGE = v("mast_depth_to_carriage_top", 75.0, "sheet")
MAST_COUPLER = v("mast_coupler_housing", 57.0, "sheet")
MAST_ROWS = v("mast_base_hole_rows", 70.0, "sheet", "two rows of M6 tapped holes, this far apart")
MAST_ROW_PITCH = v("mast_base_hole_pitch", None, "assumed", "spacing along the stage is illegible; brackets use slots")
CARRIAGE = v("carriage_size", 100.0, "sheet", "100 x 100")
CARRIAGE_HOLES_Z = v("carriage_holes_along", 70.0, "sheet", "4 x M6, 12 deep")
CARRIAGE_HOLES_Y = v("carriage_holes_across", 90.0, "assumed", "scaled from the drawing; shelf uses slots")
CARRIAGE_MIN = v("carriage_centre_min", 90.0, "assumed", "lowest carriage centre above the stage's bottom end")
LIFT_MOTOR = 57.0
LIFT_MOTOR_L = v("lift_motor_length", 116.0, "sheet", "StepperOnline 23HS22-4004D-E1000-B280, 1.2 N m, 4 A, brake and encoder")
STROKE = 600.0
MAST_REAR_X = 40.0                 # rear (mounting) face of the stage
CARRIAGE_FACE_X = MAST_REAR_X + MAST_TO_CARRIAGE
# Carriage centre below the arm's mounting face. Puts the upper carriage bolts
# clear of the shelf brackets' gussets, and the carriage's lowest position
# above the stage's assumed minimum.
CARRIAGE_DROP = 75.0

# --- arm: Seeed reBot B601-DM -------------------------------------------------
ARM_X = CARRIAGE_FACE_X + 90.0     # joint 1 axis; 100 mm behind the front edge
ARM_BASE_MIN = 300.0               # mounting face above the floor, lift down
ARM_PLATE_X = v("arm_plate_x", 140.0, "sheet", "Seeed 01_BASE_Plate.step")
ARM_PLATE_Y = v("arm_plate_y", 200.0, "sheet")
ARM_PLATE_T = v("arm_plate_thickness", 13.0, "sheet", "from Seeed's base_link mesh")

# --- arm shelf: plywood plate on two bought steel shelf brackets ------------------
SHELF_PLATE_T = 12.0               # birch plywood; its top is the arm's mounting face
BRACKET_LEGS = v("shelf_bracket_legs", (150.0, 125.0), "assumed",
                 "gusseted steel shelf bracket; 150 leg under the plate, 125 leg on the carriage")
BRACKET_W = v("shelf_bracket_width", 30.0, "assumed", "heavy-duty brackets are 25 to 30 wide")
BRACKET_T = v("shelf_bracket_thickness", 4.0, "assumed", "heavy-duty brackets are 3 to 4 thick")
BRACKET_GUSSET = v("shelf_bracket_gusset", 15.0, "assumed", "gusset size in the inside corner; the top carriage bolt head must clear it")

# --- battery: LiTime 24 V 50 Ah -----------------------------------------------
BATT_X = v("battery_depth_x", 168.0, "listing", "6.61 in")
BATT_Y = v("battery_width_y", 260.0, "listing", "10.24 in")
BATT_Z = v("battery_height", 211.0, "listing", "8.31 in")
BATT_CX = -156.0

BATT_SIDE_STOP_X = -110.0          # side stops sit beside the strut feet
STRAP_X = BATT_CX - 30.0           # battery strap, across the battery behind the side stops

# --- wood: blocks cut from a 2x4 stud --------------------------------------------
STUD = v("stud_section", (38.0, 89.0), "listing", "2x4 stud, dressed 1.5 x 3.5 in")
BATT_BLOCK_CUT = 30.0              # battery stops are 30 mm slices of the stud
STRAP_LOOP = v("strap_loop", (38.0, 16.0, 14.0), "assumed", "screw-in strap loop for a 25 mm strap")
STRAP_LOOP_SCREWS = v("strap_loop_screw_spacing", 26.0, "assumed", "two wood screws into the deck")

# --- electronics ----------------------------------------------------------------
# Boards are screwed to the deck on standoffs; these are their keep-out zones,
# one each side of the lift.
ELEC_ZONE = (120.0, 230.0, 60.0)
ELEC_X = 5.0
ELEC_Y = 181.0

# --- sensors ---------------------------------------------------------------------
LIDAR_BODY = v("lidar_body", (55.6, 55.6, 41.3), "sheet", "RPLIDAR C1 datasheet")
LIDAR_HOLES = v("lidar_holes", 43.0, "sheet", "4 x M2.5 on a 43 mm square; screws at most 4 mm in")
LIDAR_SCAN = v("lidar_scan_plane", 29.8, "sheet", "above the lidar's base")
LIDAR_XY = (165.0, 185.0)          # lidar centre: front-left of the deck, beside the arm's shelf
LIDAR_RISER = 60.0                 # riser height; the scan plane ends up 220 mm above the floor
# The overview and rear cameras are the same generic 32 x 32 mm USB camera board.
CAMERA_BOARD = v("camera_board", 32.0, "sheet", "32 x 32 mm innoMaker-style USB board")
CAMERA_HOLES = v("camera_holes", 28.0, "sheet", "28 x 28 mm, M2; check on the camera you buy")
CAMERA_DEPTH = v("camera_depth", 22.0, "assumed", "board plus lens; depends on the lens fitted")
# The wrist carries an Orbbec Gemini 305 in Seeed's printed D405/305 mount, cad/wrist_camera.py.
WRIST_CAM = (23.0, 42.0, 42.0)     # datasheet depth x width x height
WRIST_CAM_HOLES = 20.0             # two rear M3 holes, 4.8 mm deep at most: M3 x 6 through the mount's 3 mm web
WRIST_CAM_KG = 0.068               # datasheet, +/- 10 g
# 49 g for the mount as sliced (P2S, PETG, 4 walls, 40% gyroid, supports removed),
# 6 g of screws and 15 g for the locking USB-C plug and the lead on the wrist. Weigh it.
WRIST_KIT_KG = 0.070
# The overview camera rides the lift on a post at the shelf's rear-left corner,
# so it sees the arm from the same place at every height.
CAM_POST_X = CARRIAGE_FACE_X       # post centre: on a rear ear of the shelf plate, beside the lift
CAM_POST_Y = 108.0                 # post centre, left of the arm's axis
HEAD_CAM_HEIGHT = 500.0            # camera centre above the arm's mounting face
HEAD_CAM_TILT = 40.0               # degrees below level
REAR_CAM_TILT = 15.0               # degrees above level, toward the dock's tag

# --- charging connector: TE blind-mating pair ------------------------------------
# Robot side is the receptacle 2399991-1; dock side is the floating plug 2399992-1.
RCPT_CUT = v("robot_connector_cutout", (79.0, 61.0), "sheet", "which side is horizontal is assumed")
RCPT_HOLES = v("robot_connector_holes", (86.0, 67.0), "sheet", "4 x 4.4 mm")
RCPT_FLANGE = v("robot_connector_flange", (100.0, 79.85), "sheet")
RCPT_DEPTH = v("robot_connector_depth", 50.1, "sheet", "behind the panel")
PLUG_CUT = v("dock_connector_cutout", (87.0, 69.0), "sheet", "which side is horizontal is assumed")
PLUG_PLATE = v("dock_connector_plate", (111.6, 102.6), "sheet")
PLUG_DEPTH = v("dock_connector_depth", 60.5, "sheet")
MATED = v("connector_mated_distance", 28.0, "sheet", "panel to panel is my reading of the reference dimension")
CONN_Z = DECK_TOP + 60.0           # connector centre above the floor
FUNNEL_MOUTH = 40.0                # extra half-width at the funnel mouth
DOCK_BOARD_T = 12.0                # dock baseboard, plywood
TAG = 150.0                        # AprilTag side
TAG_Z = 346.0                      # tag centre above the floor, on the wall behind the dock

# --- emergency stop: panel-mount 22 mm button on the stage's rear face ------------
ESTOP_HOLE = v("estop_hole", 22.3, "sheet", "standard 22 mm operator cut-out")
ESTOP_HEAD_D = v("estop_head_diameter", 40.0, "listing", "40 mm mushroom head")
ESTOP_HEAD_H = v("estop_head_height", 35.0, "assumed", "head and bezel in front of the panel")
ESTOP_BODY_D = v("estop_body_diameter", 42.0, "assumed", "contact blocks behind the panel")
ESTOP_DEPTH = v("estop_depth", 60.0, "assumed", "behind the panel; an IDEC XW with four contacts is 46")
ESTOP_PANEL = 4.0                  # panel thickness at the button; 22 mm operators take about 1 to 6
ESTOP_Y = -85.0                    # button centre: right of the stage
ESTOP_Z = 880.0                    # button centre above the floor

# --- drag chain from the stage to the shelf ----------------------------------------
CHAIN_OUTER = v("drag_chain_outer", (20.0, 38.0), "listing", "15 x 30 mm inside; height (in the bending plane) x width")
CHAIN_R = v("drag_chain_bend_radius", 38.0, "listing", "R28, R38 and R48 are offered")
CHAIN_Y = -83.0                    # chain centre, right of the stage
CHAIN_FIXED_X = 75.0               # fixed run, beside the stage
CHAIN_SLACK = 30.0                 # loop clearance below the lower end, each side

# --- fasteners --------------------------------------------------------------------
M3, M4, M5, M6 = 3.4, 4.5, 5.5, 6.6     # clearance holes
INSERT_M5 = 6.4                          # heat-set insert bore
M3_SHCS_HEAD = (5.5, 3.0)                # socket head cap screw, ISO 4762: diameter, height
M3_CSK_HEAD = (6.72, 1.86)               # countersunk screw, ISO 10642: diameter, depth
M6_SHCS_HEAD = (10.0, 6.0)               # socket head cap screw, ISO 4762: diameter, height
EXTRUSION = 20.0                         # 20 x 20 aluminium extrusion

# --- derived ------------------------------------------------------------------------
POD_WALL = 6.0
POD_INSET = (WHEEL_W / 2 + HUB_FLANGE_X) / math.sqrt(2)     # wheel centre to pod face, along x and along y
POD_FACE_X = WHEEL_X - POD_INSET   # pod outer face centre; the deck's corner cut passes through it
POD_FACE_Y = WHEEL_Y - POD_INSET
CORNER_CUT = POD_FACE_X + POD_FACE_Y                        # the cut is the line |x| + |y| = this
STRUT_TOP = 470.0                  # struts meet the stage this far above the deck
STRUT_FOOT_X = -100.0
STRUT_FOOT_Y = 200.0
