# CAD for the 24 × 22 in robot

Cut a fresh **609.6 mm fore–aft × 558.8 mm across × 18 mm** birch plywood deck. Mark 188.656 mm along both adjoining edges of each uncut corner and connect the marks. View the panel from above, with +X forward and +Y left. The centre of the rectangular blank is (0, 0). The downloadable deck STEP sets its underside at z = 0. In the assembled robot the underside is 112 mm above the floor.

| Task | File |
|---|---|
| Cut the deck and lay out all 38 final holes | [Dimensioned shop drawing (vector)](../docs/deck_drilling.svg) · [PNG](../docs/deck_drilling.png) · [Hole coordinates, diameters and depths](out/24x22/deck_holes.csv) |
| Machine the panel | [Drilled deck STEP](out/24x22/deck.step) |
| Mount the four wheel pods | [Stage 4 instructions and printable corner template](../instructions/stage-04-deck-and-first-drive/index.html) |
| Inspect the recommended low transport posture | [Parked robot with arm and wrist camera in FreeCAD](out/24x22/robot-parked.FCStd) · [Pose and clearance checks](../docs/footprint/motion.json) |
| Inspect the lowered mechanism or factory zero pose | [Lowered mechanical STEP](out/24x22/assembly-lowered.step) · [Zero-pose robot in FreeCAD](out/24x22/robot-folded.FCStd) |
| Inspect the raised mechanism or the counter-work pose | [Raised assembly STEP](out/24x22/assembly-raised.step) · [Raised robot with arm in FreeCAD](out/24x22/robot-raised.FCStd) |
| Build the fixed overview camera mount | [Bracket STEP](out/24x22/overview_fixed_bracket.step) · [Bracket STL](out/24x22/overview_fixed_bracket.stl) · [Revised motor lower plate STEP](out/24x22/motor_lower_plate.step) |
| Print or measure the wrist camera mount | [Seeed D405/305 mount STEP](https://github.com/Seeed-Projects/reBot-DevArm/blob/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step) |
| Check mating geometry, placement and envelope | [Deck and mechanical assembly checks](out/24x22/cad-validation.json) · [Native document measurements](out/24x22/native-validation.json) · [Collision and docking study](../docs/footprint/step-check.json) |

Stage 4 uses the 16 wheel-pod holes, Ø5.5 mm through. The final schedule includes 20 additional through holes and two Ø2.5 mm pilots drilled 12 mm from the top, leaving 6 mm of wood. The six holes for the battery stops accept screws from the underside. The eyes for the battery strap fasten to the tops of the side stops. The Stage 5 temporary rear retainer has its own installation step. [Stage 5 instructions](../instructions/stage-05-battery-power/index.html)

**Wheel contact datum.** Assemble the Nexus 14085 with its 28.0 mm hub clamped against the adapter. Measured outward along each 45° axle from the 6907 bearing midplane, the adapter seats the hub at 14.0 mm, the opposite hub face is at 42.0 mm and the tread midplane is at 28.0 mm. The roller rows occupy a 38.4 mm axial envelope from 8.8 to 47.2 mm. In the deck frame, the nominal contacts are (±233.8065, ±208.4065) mm, giving a 467.6130 mm wheelbase and 416.8130 mm track. The STEP represents the tread with a continuous annular clearance envelope. The load-bearing roller contact moves relative to this nominal centre as the wheel turns. [Datums measured from both exported assemblies](out/24x22/cad-validation.json) · [Measured roller contact variation](../docs/footprint/roller.json)

Each pose STEP contains 348 named mechanical assembly products, including Seeed’s arm mounting plate. The FreeCAD files add the articulated arm, Seeed’s printed D405/305 wrist mount as a measurable solid and Orbbec’s Gemini 305 housing, rear cover and two lens meshes. The camera meshes come from Orbbec’s ROS 2 description. Check the actual camera, M3 × 6 fasteners, field of view, plug and cable loop on the wrist. [Mount provenance](https://github.com/Seeed-Projects/reBot-DevArm/tree/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts) · [Camera model](https://github.com/orbbec/OrbbecSDK_ROS2/tree/95549d55840211dd1f3e5d8ccf6e2115b08dbb41/orbbec_description) · [DM wrist registration](../docs/footprint/wrist.json)

The overview camera bolts to the stationary upper motor support plate. Two Ø5.5 mm holes in the 6.35 mm plate have assembled XY centres (112, −215) and (138, −215) mm. The bracket puts the nominal lens at (186, −205, 1180) mm, yawed 22° toward robot left and pitched 49° down. The fabrication STEP files use an origin at each part’s minimum X, Y and Z. Use the assembly for installed coordinates.

The raised pose uses 600 mm of carriage travel and puts the arm mounting face at (206.0, 25.4, 900.0) mm. The flexible R38 chain and four roller actuators use their raised shapes. The holes in the wood, printed pods, keel, stand, riser, lift feet and backers can be inspected together in either assembly.

For transport the mounting face is at 300 mm and joint angles J1–J6 are 0°, −20°, −20°, −80°, +30°, 0°. This brings the hand and camera inside the 609.6 × 558.8 mm plan envelope. All-zero calibration home extends the gripper 466.3 mm forward of the deck centre. CAD records the commanded joint positions. Validate encoder zeros, dressed cable clearance, physical park support and loss-of-power retention before relying on the pose for travel. [Native measurements](out/24x22/native-validation.json) · [Arm motion study](../docs/footprint/motion.json)

The electronics solids show equipment space. The thin plate between them reserves space for the tray. Lay out the actual terminal boots, cable exits, standoffs and component mounts on the delivered hardware. The assemblies retain the TE connector reference envelope at the dock. The Anderson installation requires its own adapter plates and pilot mounting. [Mechanical fit](../docs/footprint/fit.md) · [Dock interface](../docs/footprint/docking.md)

## Rebuild the selected exports

From the repository root, use the project Python environment for the mechanical STEP and drawing. For the wrist-equipped native documents, fetch Seeed’s and Orbbec’s pinned assets with the supplied Bash script, then give the project Python the path to FreeCAD’s bundled Python. Rebuild the native files after exporting the STEPs so their recorded hashes match. Open CASCADE can serialize equivalent colour entries in a different order between exports.

```powershell
.venv/Scripts/python cad/build.py
.venv/Scripts/python tools/deck_drawing.py
bash tools/fetch_vendor.sh --pinned
.venv/Scripts/python cad/compact_native.py "<FreeCAD>/bin/python.exe"
```

The build extracts the deck from the accepted footprint study and checks its outline, drilling and mating bores against the selected row. Both current assemblies carry forward the deck, tapered dock guides, runners, stand extensions and electronics tray, register the 14085 hub and rollers to the bearing datums, and install the fixed overview camera. Each native document records the SHA-256 of its mechanical STEP, arm mesh source and the wrist mount STEP. The folded study files preserve the shelf-camera arrangement and the original flat-sided wheel proxies used in the fit sweep. [Frozen lowered STEP](../docs/footprint/concept-24x22.step) · [Frozen folded FreeCAD](../docs/footprint/robot-24x22-folded.FCStd) · [Selected placement data](../docs/footprint/fit.json) · [Builder](compact.py)

## Square reference models

The original enclosed-stage chassis uses the square dimensions in `params.py`, the top-level `out/deck_holes.csv` and `out/step/assembly.step`. The command `python cad/build.py --reference-square` rebuilds that reference. The wheel pod and hub adapter retain their printed interfaces on the rectangle. [Wheel pod STL](out/print/wheel_pod.stl) · [Hub adapter STL](out/print/hub_adapter.stl)

The files under `out/consumer-lift/` record the square side-lift parent assembly, including its battery shift, moving components and local fabrication parts. The 24 × 22 fit translates the lift, pods and other groups onto the selected fresh panel. Use the 24 × 22 drawing and STEP above for the panel and use the selected assemblies for installation coordinates. [Lift fabrication parts](out/consumer-lift/parts) · [Footprint comparison and provenance](../docs/footprint/fit.md)
