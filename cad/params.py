"""Every dimension the CAD uses, in millimetres.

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
DECK = 610.0
DECK_T = 18.0                      # birch plywood
DECK_TOP = 130.0                   # above the floor
DECK_BOTTOM = DECK_TOP - DECK_T

# --- wheels: Nexus 152 mm double aluminium omni wheel (14083 or 14085) -------
WHEEL_D = v("wheel_diameter", 152.0, "sheet", "Nexus drawing 14085")
WHEEL_W = v("wheel_width", 38.4, "sheet", "Nexus drawing; resellers say 29")
HUB_BORE = v("wheel_hub_bore", 25.0, "sheet", "Nexus drawing")
HUB_BC = v("wheel_hub_bolt_circle", 47.5, "sheet", "6 holes of 5.2 mm")
HUB_N = 6
HUB_BOLT = v("wheel_hub_bolt", 5.0, "assumed", "M5 through the 5.2 mm holes; bolt size not published")
WHEEL_XY = 255.0                   # contact point, each corner
AXLE_Z = WHEEL_D / 2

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
LIFT_MOTOR_L = v("lift_motor_length", 136.5, "listing", "StepperOnline 23HS30-5004D-E1000-B280")
STROKE = 600.0
MAST_REAR_X = 40.0                 # rear (mounting) face of the stage

# --- arm: Seeed reBot B601-DM -------------------------------------------------
ARM_X = MAST_REAR_X + MAST_TO_CARRIAGE + 90.0     # joint 1 axis; 100 mm behind the front edge
ARM_BASE_MIN = 300.0               # mounting face above the floor, lift down
ARM_PLATE_X = v("arm_plate_x", 140.0, "sheet", "Seeed 01_BASE_Plate.step")
ARM_PLATE_Y = v("arm_plate_y", 200.0, "sheet")
ARM_PLATE_T = v("arm_plate_thickness", 13.0, "sheet", "from Seeed's base_link mesh")

# --- battery: LiTime 24 V 50 Ah -----------------------------------------------
BATT_X = v("battery_depth_x", 168.0, "listing", "6.61 in")
BATT_Y = v("battery_width_y", 260.0, "listing", "10.24 in")
BATT_Z = v("battery_height", 211.0, "listing", "8.31 in")
BATT_CX = -156.0

# --- electronics ----------------------------------------------------------------
PI_HOLES = (58.0, 49.0)            # Raspberry Pi 5, M2.5 (Raspberry Pi drawing)
DRIVER_HOLES = v("stepper_driver_hole_spacing", 112.0, "assumed", "CL57T-V41; tray uses a hole grid instead")
TRAY_X = 10.0
TRAY_Y = 181.0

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
FUNNEL_MOUTH = 45.0                # extra half-width at the funnel mouth
TAG = 150.0                        # AprilTag side

# --- fasteners --------------------------------------------------------------------
M3, M4, M5, M6 = 3.4, 4.5, 5.5, 6.6     # clearance holes
INSERT_M5 = 6.4                          # heat-set insert bore

# --- derived ------------------------------------------------------------------------
POD_WALL = 6.0
HUB_FLANGE_X = 20.0                # wheel's inner face, measured out from the pod wall
WHEEL_CENTRE_R = WHEEL_XY * math.sqrt(2)
WHEEL_FACE_R = WHEEL_CENTRE_R - WHEEL_W / 2 - HUB_FLANGE_X   # pod outer face = deck corner cut
CARRIAGE_FACE_X = MAST_REAR_X + MAST_TO_CARRIAGE
STRUT_TOP = 470.0                  # struts meet the stage this far above the deck
STRUT_FOOT_X = -100.0
STRUT_FOOT_Y = 200.0
BATT_SIDE_STOP_X = -185.0      # side stops sit behind the strut feet
