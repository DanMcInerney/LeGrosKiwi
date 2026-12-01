# Stock and fabrication references

Stage 10 is a preliminary stock estimate. Fit the delivered hardware before drilling, tapping or ordering finished machining. [Current rectangular deck, hole schedule and assemblies](../../BUILD.md#layout)

The ¼ in aluminum plate blank is 304.8 × 914.4 mm. The arrangement below fits the major flat plates, the moving chain anchor, twelve truck spacer layers, four heel-packer layers, both arm clamps and a blank for the nut-housing shim. Grainger specifies ±0.084 in width and ±3 in length. The layout fits the minimum 302.67 × 838.2 mm blank, using rectangular bounding stock, 3 mm between cuts and a 3 mm edge reserve. Check the actual saw kerf, workholding and edge finishing allowances. The nut-housing shim is faced to fit. Measure the arm plate and truck stack before sizing the shims. Other thin folded tabs, the structural angles, the sleeves and the steel parts need their own stock. [Supplier dimensions and tolerances](https://www.grainger.com/product/Aluminum-Plate-6061-2ARH9)

The fixed overview camera mounts on the 6.35 mm motor support plate. Its two new Ø5.5 mm through-holes are at (112, −215) and (138, −215) mm in chassis x-forward, y-left coordinates. Transfer from the selected plate solid when marking the local blank. Print the ribbed bracket and check the delivered camera and cable before fastening it to the cap. The moving post and its socket are omitted. [Print the camera bracket (STL)](../../cad/out/24x22/overview_fixed_bracket.stl) · [Bracket STEP](../../cad/out/24x22/overview_fixed_bracket.step) · [Cap plate STEP](../../cad/out/24x22/motor_lower_plate.step)

## Plate layout

![Numbered rectangular blanks on the minimum-size ordered sheet](images/plate-stock.svg)

Coordinates in millimetres from the top-left of the drawing. The table gives x across the short side (down in the picture), then y along the long side (to the right).

| Drawing | Blank | x, y | Width × length |
|---:|---|---:|---:|
| 1 | shelf_plate | 3, 3 | 214 × 382 |
| 2 | carriage_plate | 3, 388 | 226 × 187 |
| 3 | motor_lower_plate | 3, 578 | 149 × 146 |
| 4 | motor_face_plate | 155, 578 | 90 × 86 |
| 5 | chain_travel_clip | 220, 3 | 73 × 85 |
| 6 | arm_toe_clamp_0 | 220, 91 | 33 × 140 |
| 7 | arm_toe_clamp_1 | 256, 91 | 33 × 140 |
| 8 | block_spacer_0_0 layer 1 | 220, 234 | 60 × 41 |
| 9 | block_spacer_0_0 layer 2 | 220, 278 | 60 × 41 |
| 10 | block_spacer_0_0 layer 3 | 220, 322 | 60 × 41 |
| 11 | block_spacer_0_1 layer 1 | 232, 366 | 60 × 41 |
| 12 | block_spacer_0_1 layer 2 | 232, 410 | 60 × 41 |
| 13 | block_spacer_0_1 layer 3 | 232, 454 | 60 × 41 |
| 14 | block_spacer_1_0 layer 1 | 232, 498 | 60 × 41 |
| 15 | block_spacer_1_0 layer 2 | 248, 542 | 41 × 60 |
| 16 | block_spacer_1_0 layer 3 | 248, 605 | 41 × 60 |
| 17 | block_spacer_1_1 layer 1 | 155, 667 | 60 × 41 |
| 18 | block_spacer_1_1 layer 2 | 218, 668 | 60 × 41 |
| 19 | block_spacer_1_1 layer 3 | 155, 711 | 60 × 41 |
| 20 | nut_housing_shim | 218, 712 | 52 × 40 |
| 21 | arm_heel_packer_0 layer 1 | 3, 727 | 140 × 7.5 |
| 22 | arm_heel_packer_0 layer 2 | 3, 737.5 | 140 × 7.5 |
| 23 | arm_heel_packer_1 layer 1 | 3, 748 | 140 × 7.5 |
| 24 | arm_heel_packer_1 layer 2 | 146, 755 | 140 × 7.5 |

## Individual part files

The three dimensions below are the installed chassis-axis extents x × y × z. These extents describe the finished solids and include any flanges or inclination. For a diagonal stay, measure the axis length in the STEP before sawing. For a bent or welded part, lay out its flat pattern or blanks from the profile and the chosen process. These local lift shapes carry over from the earlier assembly. For absolute placements and the fresh rectangular deck use the [selected mechanical STEP](../../cad/out/24x22/assembly-lowered.step). [Materials and purchase quantities](../../BOM.md#stage-10-lift-instructions-not-written-yet) · [Load checks](structure.md)

| STEP file | Installed extents (mm) |
|---|---:|
| [foot_primary_angle](../../cad/out/consumer-lift/parts/foot_primary_angle.step) | 76.2 × 156 × 76.2 |
| [foot_backer_0](../../cad/out/consumer-lift/parts/foot_backer_0.step) | 69 × 28 × 6.35 |
| [foot_backer_1](../../cad/out/consumer-lift/parts/foot_backer_1.step) | 69 × 28 × 6.35 |
| [upright_0](../../cad/out/consumer-lift/parts/upright_0.step) | 50.8 × 50.8 × 1000 |
| [rail_tap_strip_0](../../cad/out/consumer-lift/parts/rail_tap_strip_0.step) | 6.35 × 25.4 × 1000 |
| [backstay_0](../../cad/out/consumer-lift/parts/backstay_0.step) | 169.62 × 25.4 × 576.46 |
| [stay_foot_0](../../cad/out/consumer-lift/parts/stay_foot_0.step) | 64 × 34.93 × 38.1 |
| [stay_backer_0](../../cad/out/consumer-lift/parts/stay_backer_0.step) | 62 × 22 × 6.35 |
| [upright_1](../../cad/out/consumer-lift/parts/upright_1.step) | 50.8 × 50.8 × 1000 |
| [rail_tap_strip_1](../../cad/out/consumer-lift/parts/rail_tap_strip_1.step) | 6.35 × 25.4 × 1000 |
| [backstay_1](../../cad/out/consumer-lift/parts/backstay_1.step) | 169.62 × 25.4 × 576.46 |
| [stay_foot_1](../../cad/out/consumer-lift/parts/stay_foot_1.step) | 64 × 34.93 × 38.1 |
| [stay_backer_1](../../cad/out/consumer-lift/parts/stay_backer_1.step) | 62 × 22 × 6.35 |
| [bearing_tie_lower](../../cad/out/consumer-lift/parts/bearing_tie_lower.step) | 6.35 × 76 × 39 |
| [bearing_tie_upper](../../cad/out/consumer-lift/parts/bearing_tie_upper.step) | 6.35 × 76 × 39 |
| [motor_cap_clip_0](../../cad/out/consumer-lift/parts/motor_cap_clip_0.step) | 19.2 × 22 × 38.1 |
| [motor_cap_clip_1](../../cad/out/consumer-lift/parts/motor_cap_clip_1.step) | 19.2 × 22 × 38.1 |
| [motor_lower_plate](../../cad/out/24x22/motor_lower_plate.step) | 149 × 146 × 6.35 |
| [motor_face_plate](../../cad/out/consumer-lift/parts/motor_face_plate.step) | 90 × 86 × 6.35 |
| [block_spacer_0_0](../../cad/out/consumer-lift/parts/block_spacer_0_0.step) | 19.05 × 41 × 60 |
| [block_spacer_0_1](../../cad/out/consumer-lift/parts/block_spacer_0_1.step) | 19.05 × 41 × 60 |
| [block_spacer_1_0](../../cad/out/consumer-lift/parts/block_spacer_1_0.step) | 19.05 × 41 × 60 |
| [block_spacer_1_1](../../cad/out/consumer-lift/parts/block_spacer_1_1.step) | 19.05 × 41 × 60 |
| [nut_housing_shim](../../cad/out/consumer-lift/parts/nut_housing_shim.step) | 1.7 × 52 × 40 |
| [shelf_crossbeam_0](../../cad/out/consumer-lift/parts/shelf_crossbeam_0.step) | 152.6 × 38.1 × 38.1 |
| [shelf_angle_0_0](../../cad/out/consumer-lift/parts/shelf_angle_0_0.step) | 50.8 × 30 × 38.1 |
| [shelf_angle_0_1](../../cad/out/consumer-lift/parts/shelf_angle_0_1.step) | 50.8 × 30 × 38.1 |
| [shelf_crossbeam_1](../../cad/out/consumer-lift/parts/shelf_crossbeam_1.step) | 152.6 × 38.1 × 38.1 |
| [shelf_angle_1_0](../../cad/out/consumer-lift/parts/shelf_angle_1_0.step) | 50.8 × 30 × 38.1 |
| [shelf_angle_1_1](../../cad/out/consumer-lift/parts/shelf_angle_1_1.step) | 50.8 × 30 × 38.1 |
| [shelf_long_beam_0](../../cad/out/consumer-lift/parts/shelf_long_beam_0.step) | 38.1 × 379 × 38.1 |
| [shelf_long_beam_1](../../cad/out/consumer-lift/parts/shelf_long_beam_1.step) | 38.1 × 379 × 38.1 |
| [clamp_tap_plate_0](../../cad/out/consumer-lift/parts/clamp_tap_plate_0.step) | 12.7 × 25.4 × 6.35 |
| [clamp_tap_plate_1](../../cad/out/consumer-lift/parts/clamp_tap_plate_1.step) | 12.7 × 25.4 × 6.35 |
| [clamp_tap_plate_2](../../cad/out/consumer-lift/parts/clamp_tap_plate_2.step) | 12.7 × 25.4 × 6.35 |
| [clamp_tap_plate_3](../../cad/out/consumer-lift/parts/clamp_tap_plate_3.step) | 12.7 × 25.4 × 6.35 |
| [arm_toe_clamp_0](../../cad/out/consumer-lift/parts/arm_toe_clamp_0.step) | 140 × 33 × 6.35 |
| [arm_heel_packer_0](../../cad/out/consumer-lift/parts/arm_heel_packer_0.step) | 140 × 7.5 × 14 |
| [arm_toe_clamp_1](../../cad/out/consumer-lift/parts/arm_toe_clamp_1.step) | 140 × 33 × 6.35 |
| [arm_heel_packer_1](../../cad/out/consumer-lift/parts/arm_heel_packer_1.step) | 140 × 7.5 × 14 |
| [shelf_plate](../../cad/out/consumer-lift/parts/shelf_plate.step) | 214 × 382 × 6.35 |
| [service_lock_tang](../../cad/out/consumer-lift/parts/service_lock_tang.step) | 79.05 × 17.5 × 33 |
| [carriage_plate](../../cad/out/consumer-lift/parts/carriage_plate.step) | 6.35 × 187 × 226 |
| [chain_fixed_clip](../../cad/out/consumer-lift/parts/chain_fixed_clip.step) | 161 × 48.6 × 45 |
| [chain_travel_clip](../../cad/out/consumer-lift/parts/chain_travel_clip.step) | 73 × 85 × 6.35 |
| [limit_adjust_angle_0_0](../../cad/out/consumer-lift/parts/limit_adjust_angle_0_0.step) | 25.4 × 12.67 × 26 |
| [limit_adjust_angle_0_1](../../cad/out/consumer-lift/parts/limit_adjust_angle_0_1.step) | 25.4 × 12.67 × 26 |
| [limit_bracket_0](../../cad/out/consumer-lift/parts/limit_bracket_0.step) | 3.2 × 81 × 65 |
| [limit_adjust_angle_1_0](../../cad/out/consumer-lift/parts/limit_adjust_angle_1_0.step) | 25.4 × 12.67 × 26 |
| [limit_adjust_angle_1_1](../../cad/out/consumer-lift/parts/limit_adjust_angle_1_1.step) | 25.4 × 12.67 × 26 |
| [limit_bracket_1](../../cad/out/consumer-lift/parts/limit_bracket_1.step) | 3.2 × 81 × 61 |
| [limit_cam](../../cad/out/consumer-lift/parts/limit_cam.step) | 11.15 × 29 × 36 |
| [limit_flag](../../cad/out/consumer-lift/parts/limit_flag.step) | 63.25 × 31 × 24.5 |
| [estop_folded_bracket](../../cad/out/consumer-lift/parts/estop_folded_bracket.step) | 71.2 × 44 × 60 |
| [screw_rear_shield](../../cad/out/consumer-lift/parts/screw_rear_shield.step) | 3 × 66 × 872 |
| [positive_stop_0](../../cad/out/consumer-lift/parts/positive_stop_0.step) | 108 × 6.35 × 44 |
| [positive_stop_1](../../cad/out/consumer-lift/parts/positive_stop_1.step) | 108 × 6.35 × 39 |
