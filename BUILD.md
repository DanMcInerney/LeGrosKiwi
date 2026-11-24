# LeGrosKiwi-24M: build document

The 24 V build chosen on 2026-11-24: a Seeed reBot B601-DM arm on a ball-screw lift, on a plywood deck with four omni wheels, with a charging dock it backs onto.

- Wiring is in [WIRING.md](WIRING.md).
- The base parts list is [BOM.md](BOM.md). This document lists what this build adds or changes.
- Why this lift and layout: [DESIGNS.md](DESIGNS.md).

**Status.** Modelled in CAD and checked in simulation. Nothing has been bought, printed or built. Of 44 vendor dimensions in the model, 33 come from the vendors' drawings or 3D models, 4 from listings, and 7 are still assumed (listed below). **Do not print the parts that touch an assumed dimension until the real part is on the bench.**

![The robot from the front](docs/img/cad_front.png)
![The robot on its dock, from behind](docs/img/cad_rear.png)

## The robot in numbers

| | |
|---|---|
| Footprint | 610 × 610 mm (24.0 in square). The deck reaches the wheels' outer edges on all four sides |
| Turning circle | 862 mm (33.9 in) across |
| Height | 1,102 mm (43.4 in) with the lift down; 1,416 mm (55.7 in) to the top of the camera post with the lift fully up |
| Mass | about 39 kg without payload |
| Arm base travel | 300 to 900 mm above the floor |
| Ground clearance | 42 mm under the wheel mounts, 72 mm under the dock guide |
| Lift speed | 50 mm/s at 600 rpm, so 12 s for full travel |
| Printed parts | 29 pieces in 20 designs, about 2.3 kg of filament |
| Rough cost with arm, lift, dock, lidar and cameras | about $4,700 before tax and shipping |

## What the checks cover

Passed:
- **Fit.** No two parts overlap, with the lift at the bottom and at the top, and with the robot seated on the dock (`cad/build.py`).
- **Drilling.** All 48 through-holes in the deck are at least 17 mm from an edge, none run into each other, and none comes down through a wheel mount. Two more are shallow pilot holes for the lidar riser.
- **Reach.** The gripper reaches the floor up to about 470 mm ahead of the robot, and about 490 mm deep onto a 914 mm counter, holding 0.5 kg (`tools/check_designs.py`).
- **Balance.** The worst case is the arm stretched straight ahead at full height with 1.5 kg: it tips at 18° of tilt or 0.33 g. Stretched sideways it tips at 20° or 0.36 g.
- **Sensor views.** The lidar has a 261° unbroken view, and the overview camera sees 56% of the floor work area and 75% of the counter work area (`tools/lidar_view.py`, `tools/camera_view.py`).

Not checked:
- **Stiffness and strength** of printed parts, the plywood, or the lift stage. No vendor publishes a moment rating for the stage.
- **The arm's own sweep.** The arm's links are not checked against the mast, struts or battery. The arm must fold sideways to park, because the mast stands where its upper arm would otherwise swing back.
- **Anything electrical or in software.**

## Layout

Top view, front of the robot at the bottom:

![Top view](docs/img/cad_top.png)

- **Arm** at the front edge on the centreline, on a shelf bolted to the lift carriage. The shelf holds the arm's 140 × 200 mm base plate with two clamp bars, the same way Seeed clamps it to a table. The plate has no mounting holes of its own.
- **Lift stage** stands on the deck behind the arm. It bolts through its back face, so a foot bracket holds it from behind and two struts brace it back and out to the deck, one each side of the battery.
- **Battery** at the rear, long side across the robot, held by three stops and a strap.
- **Charging connector** on a stand at the rear edge, which also stops the battery sliding back. A guide block (the keel) hangs under the rear edge.
- **Two electronics trays**, one each side of the lift.
- **Wheel mounts** under each cut-off corner.
- **Sensors:** lidar on a short riser at the front-left corner, an overview camera on a post that rides the lift, a wrist camera, and a rear camera on the connector stand. See below.

## Footprint: 24 inches square

Chosen on 2026-11-24 after comparing six footprints with `tools/size_sweep.py`. Two numbers set it: `WIDTH` and `LENGTH` in `cad/params.py`.

Tilt the floor could lean before the robot tips, with the lift up, the arm at full stretch and 1.5 kg in the gripper:

| Footprint | Arm ahead | Arm diagonal | Arm sideways | Turning circle |
|---|---|---|---|---|
| 25.4 × 25.4 in (first drawing) | 20° | 23° | 22° | 35.9 in |
| 25.4 long × 22 wide | 20° | 20° | 17° | 33.6 in |
| **24 × 24 in (this build)** | **18°** | **21°** | **20°** | **33.9 in** |
| 23 × 23 in | 16° | 18° | 19° | 32.5 in |
| 22 × 22 in | 13° | 16° | 17° | 31.1 in |

- **24 inches is the smallest square that fits without moving the arm.** The arm, lift, battery and charging connector sit in a line on the centreline and need 606 mm of deck. A smaller square means standing the arm closer to, or past, the front wheels, which is why the figures drop quickly below 24.
- **The wheels are 67 mm inside the footprint's edge**, because each sits at 45°. So the wheel contact points are 237 mm from centre in both directions.
- **Drive maths.** The wheels are on a square again, so the usual four-wheel formula applies with a turning distance of 336 mm from centre to each wheel. For a wheel whose axle points along angle θ (45°, 135°, 225°, 315°), wheel rim speed = −sin θ × forward speed + cos θ × leftward speed + 336 mm × turn rate. Signs depend on which way each motor faces; check them on the bench.
- **A policy does not see any of this** as long as it commands the base in forward, sideways and turn speeds, the way LeKiwi does, and the conversion to wheel speeds happens underneath.
- **The dock funnel catches a sideways error of 40 mm.** The rear wheels pass either side of it, which is what limits its width.
- **Cap speed and acceleration when the lift is up.** These are static figures. The base controller should limit how hard the robot can brake or turn with the lift raised and the arm out.

## Sensors

Placed by measurement and by what other open robots do, not by where they happened to fit. The first drawing put the lidar under the front edge and the overview camera on the side of the lift; both tested badly.

| Sensor | Where | Mount |
|---|---|---|
| Lidar: RPLIDAR C1 | Front-left corner of the deck on a 60 mm riser, upright. Scan plane 220 mm above the floor | `lidar_riser` |
| Overview camera, `front` | On a 450 mm post at the rear-left corner of the arm's shelf. It rides the lift: 800 mm above the floor with the lift down, 1,400 mm with it up. Tilted 40° down, turned 17° in toward the arm | socket in `arm_shelf`, and `camera_head` |
| Wrist camera, `wrist` | On the arm, behind the gripper, looking at the fingertips | Seeed's own `UVC32_mount`, printed from Seeed's file |
| Rear camera, for docking | On top of the connector stand, 274 mm above the floor, tilted 15° up at the dock's tag | part of `connector_stand` |

All three cameras are the same part: a generic 32 × 32 mm USB camera board with a 28 × 28 mm screw pattern. That is the board Seeed's wrist mount is made for and the kind LeKiwi and SO-101 builders use, at about $13 each.

### Lidar

![What the lidar sees from each position](docs/lidar_view.png)

| Position | Scan height | Widest unbroken view |
|---|---|---|
| Under the front edge, upside down (first drawing) | 69 mm | 159° |
| Under the deck, dead centre | 69 mm | 63° (four separate windows) |
| On the deck at the front-left corner | 165 mm | 234° |
| **Front-left corner on a 60 mm riser (this build)** | **220 mm** | **261°** |
| On top of the lift | 1,144 mm | 360° |

- **Why the corner riser.** It gives one continuous view from the right, through straight ahead and the whole left side, to straight behind. Only the rear-right quarter is hidden, behind the lift and the battery. At 220 mm it looks over the wheels and the electronics.
- **Why not the top of the lift.** It sees all round, but only at 1.1 m, above chairs, low tables, beds and most furniture.
- **What other robots do.** Hello Robot's Stretch puts its lidar on the base beside the mast, at roughly 170 mm going by its model file, and filters out the sector the mast blocks. Safety-scanner guidance from SICK is to mount at or below 300 mm so legs are seen.
- **What 220 mm misses.** Anything lower than that: shoes, toys, a pet bowl, a door threshold. The first drawing's 69 mm would have seen those, but only across 159° and with the lidar upside down, which no lidar maker I checked says is allowed. Low clutter is a job for the cameras or a bump strip.
- **Software.** Remove the blocked rear-right sector with an angle filter before the scan reaches mapping or obstacle avoidance. The robot's own wheels are closer than 250 mm; the C1 measures from 50 mm, so they would otherwise show up as obstacles.
- **Mounting.** Screw the lidar to the riser first (four M2.5 × 8 up into its base, no longer), then fix the riser with two short wood screws. They must not go through the deck: a wheel mount is underneath.

### Overview camera

![What each candidate camera position sees](docs/img/camera_views.png)

Share of a 400 × 500 mm work area ahead of the robot that each position sees, for floor work with the lift down and counter work with the lift up. One fixed tilt per camera, 100° lens.

| Position | Floor work | Counter work | Sees the gripper (floor / counter) |
|---|---|---|---|
| Side of the lift, fixed (first drawing) | 13% | 2% | no / no |
| Top of the lift, centred, fixed | 73% | 60% | no / no |
| Top of the lift, 150 mm left, fixed | 74% | 80% | yes / no |
| **Post on the shelf, 130 mm left, 500 mm up, rides the lift (this build)** | **56%** | **75%** | **no / yes** |

- **The first drawing was wrong.** With the lift up, the arm's shelf was above that camera and it looked at the front of the counter.
- **Why it rides the lift, although a fixed camera at the top scores higher on floor work.** A camera fixed to the lift sees the arm from a different angle at every height. A camera on the shelf sees the arm from the same place always, which is what imitation-learning policies want: LeRobot's own advice is to keep cameras fixed relative to the robot. HEI ReBot Lift, which uses this arm, mounts its `front` camera on the lift carriage for that reason. The robots that fix the camera to the mast, like Stretch, give it a motorised pan and tilt.
- **No overview position sees the gripper in both jobs.** From behind the arm, the arm's own links hide it. That is the wrist camera's job.
- **A wider lens helps.** These boards take interchangeable M12 lenses; HEI uses 130°. The figures above assume 100°.
- **The post is an obstacle for the arm.** It stands at the shelf's rear-left corner, about 140 mm from the arm's axis. The lift already blocks the arm from swinging straight back; the post adds a keep-out to the rear-left. Put both in the arm's motion limits.

### Wrist camera

Seeed publishes a wrist mount for this arm that takes the same 32 mm camera board: `UVC32_mount`, about 38 × 102 × 61 mm. `tools/fetch_vendor.sh` downloads it to `vendor/reBot-DevArm/Rebot_Arm_description/Camera/` (a STEP file and an STL). Seeed's notes there give the mounting position on the arm and say the same mount fits the B601-DM and B601-RS. Seeed's print settings for its arm parts are ABS, 0.2 mm layers, 30% infill.

The mount's licence is CERN-OHL-W-2.0, so it is fetched from Seeed and not copied into this repository.

If you later want depth at the wrist, Seeed publishes mounts for the RealSense D405 and the Orbbec Gemini 305 as well. The Gemini 305 is the cheaper of the two, at about $229.

### Rear camera and docking

- The dock's tag is 150 mm across with its centre 346 mm above the floor, just above the connector upright. ArduPilot's docking guide reports a slightly larger tag, 165 mm, detected to about 1.5 to 2 m.
- The camera is the same rolling-shutter board as the others. That is fine if the robot creeps onto the dock. A mono global-shutter board (an OV9281 type, about $26) reads tags reliably while moving and is the upgrade if docking proves flaky.

### Recording for policies

- Record 640 × 480 at 30 frames a second, MJPEG, RGB only. SmolVLA, pi0 and ACT take no depth input.
- Name the cameras `front` and `wrist`, and keep the names and mounts unchanged across all your data. SmolVLA's authors found inconsistent camera naming harmful.
- The rear camera is for docking and need not be fed to a policy.

## Parts to buy for this build

Added to the recommended list in BOM.md:

| Part | Qty | Price | Status |
|---|---|---|---|
| VXB enclosed linear stage, 600 mm travel, 1605 ball screw (SKU VXB0C1422GCJ) | 1 | $544.88 | checked 2026-11-24, in stock |
| StepperOnline 23HS30-5004D-E1000-B280 brake stepper | 1 | $68.10 | checked 2026-11-24, in stock |
| StepperOnline CL57T-V41 driver | 1 | $36.39 | from research, not rechecked |
| Shaft coupling for the brake motor's 8 mm shaft | 1 | about $10 | estimate; the stage's coupling bore is not published |
| Raspberry Pi Pico | 1 | about $5 | estimate |
| Limit switches | 2 | about $10 | estimate |
| Mean Well NPB-450-24 charger | 1 | $134.90 | from research |
| TE 2399991-1 receptacle, robot side | 1 | about $85 | from research (a UK price, converted) |
| TE 2399992-1 plug, dock side | 1 | $87.35 | from research |
| TE power and signal contacts | set | about $20 | estimate; sold separately |
| Ideal diode, 20 A, 30 V or more | 1 | $25 to $60 | not chosen; see WIRING.md |
| Generic 32 × 32 mm USB camera board, wide-angle | 3 | about $13 each | price from LeKiwi's parts list; the exact board is not identified, so check its 28 mm hole pattern on arrival. Replaces the two cameras on the base list |
| RPLIDAR C1 lidar | 1 | $69 | DFRobot DFR1138, in stock, with USB adapter and cable. Optional on the base list; included here |
| Wiring extras: separation board, buffer, relay, USB hub, current sensor, fuse holders | | about $65 | estimate |
| 12 mm board for the dock base, about 400 × 245 mm | 1 | offcut | |

**Changes to the base list:**
- **Wheels.** The base list names Nexus 14085. That is the basic version with plain roller bushings. The version with ball-bearing rollers is 14083. Both have the same dimensions, so either fits.
- **Battery.** LiTime's 24 V 50 Ah is now listed at $314.99 (it was $349.99).
- **Charger.** The dock's charger replaces the $46.99 plug-in charger.
- **Extrusion.** The four-pack of 500 mm 20 × 20 extrusion is now used up: two struts, the dock's tag post, and the camera post.
- **Already on the base list and now used:** the four 6907-2RS bearings, heat-set inserts, and filament.

## Parts to print

All fit a 256 mm bed. PETG or better; PLA creeps under steady load. Files are in `cad/out/print/` (STL) and `cad/out/step/` (STEP).

| Part | Qty | Size, mm | Notes |
|---|---|---|---|
| `wheel_pod` | 4 | 70 × 100 × 70 | Holds a wheel motor and a 6907 bearing under the deck |
| `hub_adapter` | 4 | 31 × 62 × 62 | Motor to wheel. Runs in the bearing, so print it dense, or have it turned in aluminium |
| `mast_foot` | 1 | 75 × 119 × 160 | Lift stage to deck |
| `strut_crown` | 1 | 55 × 114 × 144 | Top of both struts, on the back of the stage |
| `strut_foot_left`, `strut_foot_right` | 1 each | 80 × 70 × 63 | Bottom of each strut |
| `arm_shelf` | 1 | 187 × 250 × 165 | The most heavily loaded print. Many walls, high infill. Includes the socket for the camera post. A 256 mm bed is the minimum |
| `clamp_bar` | 2 | 140 × 33 × 20 | Hold the arm's base plate |
| `battery_stop` | 3 | 75 × 32 × 45 | Front and both sides of the battery |
| `electronics_tray_pi`, `electronics_tray_plain` | 1 each | 120 × 230 | 20 mm grid of pilot holes; one has Pi 5 standoffs |
| `connector_stand` | 1 | 61 × 190 × 162 | Robot's charging connector; rear battery stop; rear camera pad |
| `lidar_riser` | 1 | 84 × 84 × 60 | Lifts the lidar above the wheels and electronics |
| `camera_head` | 1 | 58 × 61 × 97 | Caps the camera post and holds the overview camera |
| `UVC32_mount` (Seeed's file) | 1 | 38 × 102 × 61 | Wrist camera mount. Not in `cad/out/`; see Sensors |
| `dock_keel` | 1 | 45 × 90 × 40 | Guide block under the rear edge |
| `funnel_wall_left`, `funnel_wall_right` | 1 each | 110 × 70 × 88 | Dock's guide walls |
| `dock_holder` | 1 | 75 × 146 × 240 | Dock's connector upright |
| `post_foot` | 1 | 60 × 60 × 49 | Holds the tag post on the dock |
| `tag_plate` | 1 | 170 × 170 | Carries the 150 mm AprilTag |

**How the wheel mount works.** The motor bolts to the inside of the mount. The adapter passes through a 6907 bearing pressed into the mount, then bolts to the wheel. The bearing carries the robot's weight, so the motor's own bearings only see torque. Damiao publishes no radial load rating for this motor, which is why the bearing is there. HEI ReBot Lift lists the same bearing for the same motor.

## Parts to cut

- **Deck:** 18 mm plywood, 610 mm square (24 × 24 in, the size a 2 × 2 ft panel comes in). Cut each corner off at 45°, 190 mm back along both edges. Drill 50 holes from `cad/out/deck_holes.csv`:

  ![Deck drilling](docs/deck_drilling.png)

- **Struts:** two pieces of 20 × 20 extrusion, 490 mm long. Drill a 5.5 mm cross hole 21 mm from each end.
- **Tag post:** one piece of 20 × 20 extrusion, 410 mm long.
- **Camera post:** one piece of 20 × 20 extrusion, 450 mm long. Drill a 5.5 mm cross hole 21 mm from each end.
- **Dock base:** 12 mm board, about 400 × 245 mm. It has to fit between the rear wheels.

## Fasteners, joint by joint

| Joint | Fasteners |
|---|---|
| Motor to wheel mount | 6× M3 × 10 countersunk, into the motor's face. They sit under the bearing, so they must be flush |
| Adapter to motor | 6× M3 × 16 socket head, sunk in deep pockets in the adapter |
| Wheel to adapter | 6× M5 into heat-set inserts. Length to suit the wheel's hub; the bolt size is my assumption from its 5.2 mm holes |
| Wheel mount to deck | 4× M5 × 35 each, nuts and washers below |
| Lift stage to foot and crown | 8× M6 × 16 into the stage's tapped holes, through slots |
| Foot to deck | 4× M6 × 40, large washers below |
| Strut feet to deck | 4× M5 × 35 each |
| Struts in their sockets | 4× M5 × 35 cross bolts with nuts |
| Shelf to carriage | 4× M6 × 20 with washers, through sideways slots |
| Clamp bars to shelf | 2× M5 × 30 each, into heat-set inserts |
| Battery stops, connector stand | 2 and 4× M5 × 35 |
| Keel | 2× M5 × 30 down through the deck into heat-set inserts |
| Trays | 4× M4 × 30 each |
| Lidar riser | 4× M2.5 × 8 into the lidar, no longer, or they hit its insides; 2 wood screws about 12 mm long into the deck, not through it |
| Camera post | 2× M5 × 35 cross bolts with nuts, one in the shelf's socket and one in the camera head |
| Cameras | 4× M2 self-tapping screws each, into the pad's standoffs |
| Dock parts to baseboard | wood screws |

## Order of work

1. **Before printing, measure.** With the stage, a motor, a wheel and the connector in hand, check the assumed dimensions below and edit `cad/params.py`. Rerun `cad/build.py`; it rebuilds every part and repeats the fit check.
2. **Bench-test the arm** on a table with Seeed's clamps and its own supply.
3. **Set the wheel motors' CAN IDs** one at a time, before they go in the mounts.
4. **Swap the stage's motor** for the brake motor and run the lift on the bench with a 5 kg weight. Confirm the brake holds with power off.
5. **Cut and drill the deck.** Fit the wheel mounts, motors, bearings, adapters and wheels.
6. **Fit the stage:** foot, then crown and struts. Check it is square to the deck before tightening.
7. **Fit the shelf and clamp the arm.**
8. **Fit the battery, stops and strap, then the connector stand and keel.**
9. **Wire it** following WIRING.md, one branch at a time, testing each before the next.
10. **Build the dock** and set the charger's switches.

## Dimensions still assumed

| Dimension | Assumed | What it affects |
|---|---|---|
| Wheel hub bolt size | M5 | `hub_adapter` insert bores |
| Angle of the first bolt hole on the motor's faces | 0° | `wheel_pod`, `hub_adapter`: only how the motor is turned in its mount |
| Hole spacing along the stage's back face | unknown | `mast_foot` and `strut_crown` use slots to cope |
| Carriage hole spacing across the stage | 90 mm | `arm_shelf` uses slots ±7 mm |
| Lowest carriage position | centre 90 mm above the stage's lower end | Whether the arm base really gets down to 300 mm. The model needs 105 mm |
| Stepper driver's mounting holes | 112 mm apart | Nothing printed; the tray has a hole grid |
| Camera depth, board plus lens | 22 mm | Clearance only. The 32 mm board and 28 mm hole pattern come from Seeed's wrist mount; check them on the camera you buy |

Also unconfirmed, and not in the model:
- **Which way up the charging connector mounts.** The model puts the 79 mm side of its cut-out across and the 61 mm side up.
- **The mated depth of the connector pair.** The model reads TE's 28 mm reference dimension as panel-to-panel. This sets how far the dock's upright stands from the robot.
- **The stage's vertical load rating is 10 kg.** The arm, shelf and a 1.5 kg payload come to about 7.5 kg.

## Rebuilding everything

```bash
./tools/fetch_vendor.sh                                    # Seeed's arm models, about 130 MB, not in git
uv run python cad/build.py                                 # parts, assembly, fit check -> cad/out/
uv run python tools/deck_drawing.py                        # docs/deck_drilling.png
blender -b -P tools/render_cad.py -- cad/out/assembly_stl docs/img/cad
uv run python tools/lidar_view.py --plot docs/lidar_view.png   # what the lidar sees from each position
uv run python tools/camera_view.py --pictures docs/img        # what each overview camera position sees
uv run python tools/check_designs.py --pictures docs/img   # reach and balance
```

Every dimension is in `cad/params.py`. Part shapes are in `cad/parts.py`.

## Sources for dimensions

- RPLIDAR C1 datasheet: https://cdn.shopify.com/s/files/1/0058/3145/8904/files/SLAMTEC_rplidar_datasheet_C1_v1.1_en.pdf
- Seeed wrist camera mounts and notes: https://github.com/Seeed-Projects/reBot-DevArm/blob/main/Rebot_Arm_description/Camera/README.md
- HEI ReBot Lift camera on the lift carriage: https://raw.githubusercontent.com/lipengdong/hei-rebot-lift/HEAD/docs/Camera_TF_SW2URDF_Guide_zh.md
- Stretch 3 hardware guide (lidar and head camera): https://docs-arch.hello-robot.com/0.3/hardware/hardware_guide_stretch_3/
- SICK on scanner mounting height: https://www.sick.com/blog-common-mistakes-setting-up-safety-laser-scanners
- SmolVLA camera guidance: https://huggingface.co/docs/lerobot/smolvla
- LeKiwi parts list and tips: https://raw.githubusercontent.com/SIGRobotics-UIUC/LeKiwi/main/BOM.md and https://huggingface.co/docs/lerobot/lekiwi
- ArduPilot dock mode (tag size and range): https://ardupilot.org/rover/docs/dock-mode.html

- Damiao DM-J4310 drawing: https://files.seeedstudio.com/wiki/robotics/Actuator/damiao/4310_2D.PDF
- Nexus 152 mm omni wheel drawing: https://www.nexusrobot.com/wp-content/uploads/2016/08/14085.pdf
- VXB stage listing (dimension drawings are in its images): https://vxb.com/products/beefy-pro-grade-cnc-linear-actuator-kit-with-fully
- StepperOnline brake stepper: https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-1-2nm-169-97oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs22-4004d-e1000-b280
- TE charging connector: https://www.te.com/en/products/connectors/pcb-connectors/wire-to-board-connectors/intersection/blind-mating-mobile-charging-connector.html
- LiTime 24 V 50 Ah: https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery
- Seeed arm base plate: https://github.com/Seeed-Projects/reBot-DevArm/blob/HEAD/hardware/reBot_B601_DM/3D_Printed_Parts/01_BASE_Plate.step
- Raspberry Pi 5 mechanical drawing: https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf
- HEI ReBot Lift parts list: https://github.com/lipengdong/hei-rebot-lift/blob/HEAD/hardware/HEI_ReBot_Lift_BOM.md
