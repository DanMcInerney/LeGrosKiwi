# LeGrosKiwi-24M: build document

**Building the side-mounted lift?** Use the [consumer lift assembly, current shop list and engineering checks](docs/lift/README.md). The centered-mast drawings, drilling pattern, shelf and stability numbers below document the earlier layout. The wheel modules and rear docking hardware carry forward. Use the side-lift deck file for its mounting holes.

The 24 V build chosen on 2026-11-24: a Seeed reBot B601-DM arm on a ball-screw lift, on a plywood deck with four omni wheels, with a charging dock it backs onto.

This document owns the robot's dimensions, printed and cut parts, fasteners and layout. Other facts live elsewhere:
- Parts to buy, prices and totals: [BOM.md](BOM.md).
- Wiring, the emergency stop, fuses and charging: [WIRING.md](WIRING.md).
- Software, and the speed and arm limits the host must enforce: [SOFTWARE.md](SOFTWARE.md).
- Why this lift and layout: [DESIGNS.md](DESIGNS.md) (an earlier comparison, kept as a record).

**Build status, December 2026.** The base is under construction. The lift, arm installation and dock shown below are proposed layouts. The checks cover geometry, reach and static balance. Of 57 vendor dimensions in the model, 35 come from drawings or 3D models, 7 from listings, and 15 are still assumed (listed below). **Measure the real part before printing or drilling anything that touches an assumed dimension.**

![The robot from the front](docs/img/cad_front.png)
![The robot on its dock, from behind](docs/img/cad_rear.png)

## The robot in numbers

All from `cad/out/report.txt` and `tools/check_designs.py` unless marked.

| | |
|---|---|
| Footprint | 610 × 610 mm (24.0 in square). The deck reaches the wheels' outer edges on all four sides |
| Turning circle | 862 mm (33.9 in) across |
| Height | 1,082 mm (42.6 in) with the lift down; 1,416 mm (55.7 in) to the top of the camera post with the lift fully up |
| Mass | about 39 kg without payload (simulation; several masses are estimates) |
| Arm base travel | 300 to 900 mm above the floor |
| Ground clearance | 42 mm under the wheel mounts, 72 mm under the dock keel |
| Gap under the lowest moving part | 33 mm, under the shelf brackets, with the lift down. **A pinch point**; see [Lift safety](#lift-safety) |
| Lift speed | 50 mm/s at 600 rpm, so 12 s for full travel |
| Load on the lift carriage | 8.4 kg with 1.5 kg in the gripper, including the carriage, against the stage's only published rating of 10 kg vertical. 35 N·m in pitch at full stretch ahead; the stage has no published moment rating (review's calculation, 2026-11-24) |
| Printed parts | 21 pieces in 14 designs, 2,314 cm³ solid, about 1.5 kg of PETG |

## What the checks cover

`cad/build.py` exits with an error if any of its checks fail. Passed on the current model:
- **Fit.** No two parts overlap, with the lift at the bottom and at the top, and with the robot seated on the dock. No robot part reaches past the deck's outline, apart from the wheels.
- **Drilling.** All 40 through-holes in the deck are at least 15 mm from an edge, none run into each other, and no bolt lands on a wheel mount. Six more are shallow pilot holes. The shelf plate's 15 holes do not run into each other.
- **Travel.** The carriage's lowest position (95 mm above the stage's lower end) is above the assumed minimum of 90 mm.
- **Reach** (`tools/check_designs.py`), measured ahead of the deck's front edge:

  | Job | 0.5 kg, short moves | 0.5 kg, sustained | 1.5 kg, short moves | 1.5 kg, sustained |
  |---|---|---|---|---|
  | Floor, lift down, gripper pointing down | 0 to 468 mm | 0 to 195 mm | 0 to 317 mm | 0 to 119 mm |
  | 914 mm counter, lift up, gripper pointing down | 0 to 492 mm | 0 to 287 mm | 0 to 367 mm | 0 to 155 mm |

  "Short moves" allows 60% of the motors' peak torque; "sustained" holds the motors to their rated torque. Teleoperated data collection holds poses for seconds at a time, so **plan tasks around the sustained figures and drive the base close**. Seeed rates the arm at 1.5 kg without the gripper and recommends working within 70% of its reach.
- **Balance** (`tools/check_designs.py`). Margin is the distance from the centre of mass to the nearest line between wheels:

  | Case | Margin | Tips at |
  |---|---|---|
  | Driving, arm stowed, lift down | 226 mm | 35° of tilt or 0.69 g |
  | Driving, arm stowed, lift up | 226 mm | 27° or 0.52 g |
  | Floor pick ahead, 0.5 kg | 190 mm | 33° or 0.64 g |
  | Full stretch ahead, lift up, 1.5 kg | 146 mm | 18° or 0.32 g |
  | Full stretch sideways, lift up, 1.5 kg | 164 mm | 20° or 0.36 g |

  These are static figures. A sudden stop can tip the robot well below them; the speed and acceleration caps in [SOFTWARE.md](SOFTWARE.md#limits-the-host-enforces) exist for this.
- **Sensor views.** The lidar has a 274° unbroken view (276° clear in total) with the lift down; the overview camera sees 56% of the floor work area and 75% of the counter work area (`tools/lidar_view.py`, `tools/camera_view.py`).

Not checked:
- **Stiffness and strength** of the printed parts, the plywood, the shelf brackets or the lift stage. No finite-element work.
- **The arm's own sweep** beyond one vertical plane and two swings checked by the review with the arm's meshes. The arm must fold sideways to park, because the stage stands where its upper arm would otherwise swing back.
- **Anything electrical or in software.**

## Layout

Top view, front of the robot at the bottom:

![Top view](docs/img/cad_top.png)

- **Arm** at the front edge on the centreline, its joint 1 axis 100 mm behind the front edge. It sits on a 12 mm plywood shelf plate carried by two steel shelf brackets bolted to the lift carriage. Two clamp bars pin the arm's 140 × 200 mm base plate, the way Seeed clamps it to a table; the plate has no mounting holes of its own.
- **Lift stage** stands on the deck behind the arm. It bolts through its back face, so a foot bracket holds it from behind and two struts brace it back and out to the deck, one each side of the battery.
- **Emergency-stop button** on a printed bracket on the stage's rear face, 880 mm above the floor and 85 mm right of centre, facing backwards. The same bracket holds the drag chain's fixed end.
- **Drag chain** hangs in a U to the right of the stage, from the bracket (834 mm above the floor) to the underside of the shelf plate. It carries the arm's 24 V lead and three USB cables ([WIRING.md](WIRING.md#cables-that-ride-the-lift)).
- **Battery.** On the serviced 24-inch side-mast layout the case centre is 130 mm aft and 60 mm left of deck centre, with its long side across the robot. Two fixed, flat 130 × 20 × 10 mm birch runners carry the case above the wheel-pod bolt heads and washers. Secure the front and both sides, add the temporary rear stop, and strap the case clear of its terminals. Verify positive clearance under strap load, terminal tool access and case removal. [Stage 5 support detail](instructions/stage-05-battery-power/img/battery-support.svg) · [Serviced footprint](docs/footprint/README.md)
- **Charging connector.** When the dock is fitted, replace the temporary rear block with the connector stand and its two 26 × 6 × 28 mm rear stop inserts. The inserts meet the case rear at x = −214 mm and leave the connector back and cable bend free. Check actual contact, cable clearance and retention. A guide keel hangs below the rear edge.
- **Two electronics zones**, one each side of the lift, each 120 × 230 mm and kept clear to 60 mm high. Boards screw straight to the deck on standoffs. What goes in each is in [WIRING.md](WIRING.md#where-things-go).
- **Wheel mounts** under each cut-off corner.
- **Sensors:** lidar on a short riser at the front-left corner, an overview camera on a post that rides the lift, a wrist camera, and a rear camera on the connector stand. See below.

## Footprint: 24 inches square

Chosen on 2026-11-24 after comparing footprints with `tools/size_sweep.py`. Two numbers set it: `WIDTH` and `LENGTH` in `cad/params.py`.

Tilt the floor could lean before the robot tips, with the lift up, the arm at full stretch and 1.5 kg in the gripper (rerun 2026-11-24):

| Footprint | Arm ahead | Arm diagonal | Arm sideways | Turning circle |
|---|---|---|---|---|
| 25.4 × 25.4 in (first drawing) | 20° | 22° | 22° | 35.9 in |
| 25.4 long × 22 wide | 19° | 19° | 17° | 33.6 in |
| **24 × 24 in (this build)** | **18°** | **20°** | **20°** | **33.9 in** |
| 23 × 23 in | 15° | 18° | 18° | 32.5 in |
| 22 × 22 in | 12° | 15° | 16° | 31.1 in |

- **24 inches is the smallest square that fits without moving the arm.** The arm, lift, battery and charging connector sit in a line on the centreline and need about 606 mm of deck. A smaller square means standing the arm closer to, or past, the front wheels, which is why the figures drop quickly below 24.
- **The wheels are 67 mm inside the footprint's edge**, because each sits at 45°. So the wheel contact points are 237 mm from centre in both directions, 475 mm apart.
- **Drive maths.** The wheels are on a square, so the usual four-wheel formula applies. Each wheel is 336 mm from the robot's centre (the radius at which a turn moves it). For a wheel whose axle points along angle θ (45°, 135°, 225°, 315°), wheel rim speed = −sin θ × forward speed + cos θ × leftward speed + 336 mm × turn rate. Wheel radius is 76 mm. Signs depend on which way each motor faces; check them on the bench. The code for this is listed in [SOFTWARE.md](SOFTWARE.md).
- **A policy does not see any of this** as long as it commands the base in forward, sideways and turn speeds, the way LeKiwi does, and the conversion to wheel speeds happens underneath.
- **The dock narrows as the keel approaches the power contacts.** The updated analysis checks combined lateral error and yaw against the wheel pods, including a tapered guide for the narrower deck. Measure the real capture range with the connector unpowered. [Dock clearances](docs/footprint/fit.md) · [Dock commissioning](docs/footprint/docking.md)

## Known limits of the chassis

- **Four rigid wheels.** On an uneven floor one wheel can lift and lose drive. An earlier draft suggested a rocker pivot on one wheel pair; it was dropped to keep the deck simple. Expect this on rugs and thresholds.
- **The wheels roll freely with power cut.** The motors do not hold the robot when the stop is pressed or the battery is off. Acceptable on level floors; do not park it on a slope.
- **Nothing senses stairs or bumps.** The lidar's scan plane is 220 mm up. Add downward range sensors at the leading edges before any unattended driving in a house with stairs.
- **Thresholds.** Omni rollers cannot climb a 15 mm edge at an angle. Plan on rubber threshold ramps.

## Lift safety

- **The 33 mm gap under the shelf brackets, with the lift down, is a pinch point** big enough for fingers, a paw or a tail. The lift must lower slowly over its last 100 mm, and a soft bumper or skirt goes on the underside of the brackets so nothing can sit in the gap unnoticed.
- **The motor can push far harder than the job needs.** At full current the 1.2 N·m motor on a 5 mm screw pushes about 1,360 N; lifting the 8.4 kg load takes about 0.07 N·m. The driver current setting and the stall alarm that limit this are in [WIRING.md](WIRING.md#lift).
- **The brake holds the lift when power is cut.** The arm has no brakes and falls; see [SOFTWARE.md](SOFTWARE.md#limits-the-host-enforces) for parking it first.

## Sensors

Placed by measurement and by what other open robots do, not by where they happened to fit.

| Sensor | Where | Mount |
|---|---|---|
| Lidar: RPLIDAR C1 (phase 2 purchase) | Front-left corner of the deck on a 60 mm riser, upright. Scan plane 220 mm above the floor | `lidar_riser` |
| Overview camera, `front` | On a 436 mm post at the rear-left ear of the arm's shelf plate, 130 mm left of centre. It rides the lift: 800 mm above the floor with the lift down, 1,400 mm with it up. Tilted 40° down, turned 17° in toward the arm | `camera_socket` and `camera_head` |
| Wrist camera, `wrist` | On the arm, behind the gripper, looking at the fingertips | Seeed's own `UVC32_mount`, printed from Seeed's file |
| Rear camera, for docking | On top of the connector stand, 274 mm above the floor, tilted 15° up at the tag | part of `connector_stand` |

All three cameras are the same part: a 32 × 32 mm USB camera board with a 28 × 28 mm screw pattern and an M12 lens. That is the board Seeed's wrist mount is made for. The one listed in [BOM.md](BOM.md) is the innoMaker 1080p board with a 130° lens; check its hole pattern on arrival.

### Lidar

![What the lidar sees from each position](docs/lidar_view.png)

| Position | Scan height | Widest unbroken view, lift down |
|---|---|---|
| Under the front edge, upside down (first drawing) | 69 mm | 159° |
| Under the deck, dead centre | 69 mm | 63° (four separate windows) |
| Under the front edge, 70 mm proud of it | 69 mm | 204° |
| On the deck at the front-left corner | 165 mm | 232° |
| **Front-left corner on a 60 mm riser (this build)** | **220 mm** | **274°** |
| On top of the lift | 1,124 mm | 360° |

- **Why the corner riser.** It gives one continuous view from the right, through straight ahead and the whole left side, to straight behind. Only the rear-right quarter is hidden, behind the lift and the battery. At 220 mm it looks over the wheels and the electronics.
- **Why not the top of the lift.** It sees all round, but only at 1.1 m, above chairs, low tables, beds and most furniture.
- **What other robots do.** Hello Robot's Stretch puts its lidar on the base beside the mast, at roughly 170 mm going by its model file, and filters out the sector the mast blocks. Safety-scanner guidance from SICK is to mount at or below 300 mm so legs are seen.
- **What 220 mm misses.** Anything lower: shoes, toys, a pet bowl, a door threshold. See [Known limits](#known-limits-of-the-chassis).
- **Software.** Remove the blocked rear-right sector with an angle filter before the scan reaches mapping or obstacle avoidance. The robot's own wheels are closer than 250 mm; the C1 measures from 50 mm, so they would otherwise show up as obstacles.
- **Mounting.** Screw the lidar to the riser first (four M2.5 × 8 up into its base, no longer), then fix the riser with two short wood screws into pilot holes. They must not go through the deck: a wheel mount is underneath.

### Overview camera

![What each candidate camera position sees](docs/img/camera_views.png)

Share of a 400 × 500 mm work area ahead of the robot that each position sees, for floor work with the lift down and counter work with the lift up. One fixed tilt per camera; the tool assumes a lens 103° across and 77° up and down. The innoMaker listing gives 130° without saying across which direction; check the real lens's view.

| Position | Floor work | Counter work | Sees the gripper (floor / counter) |
|---|---|---|---|
| Side of the lift, fixed (first drawing) | 7% | 2% | no / no |
| Top of the lift, centred, fixed | 57% | 52% | no / no |
| Top of the lift, 150 mm left, fixed | 74% | 81% | yes / no |
| **Post on the shelf, 130 mm left, 500 mm up, rides the lift (this build)** | **56%** | **75%** | **no / yes** |

- **Why it rides the lift, although a fixed camera at the top scores higher.** A camera fixed to the lift sees the arm from a different angle at every height. A camera on the shelf sees the arm from the same place always, which is what imitation-learning policies want: LeRobot's own advice is to keep cameras fixed relative to the robot. HEI ReBot Lift, which uses this arm, mounts its `front` camera on the lift carriage for that reason.
- **No overview position sees the gripper in both jobs.** From behind the arm, the arm's own links hide it. That is the wrist camera's job.
- **The post is an obstacle for the arm.** It stands on the shelf plate's rear-left ear, about 140 mm from the arm's axis. The lift already blocks the arm from swinging straight back. Both are arm keep-out zones ([SOFTWARE.md](SOFTWARE.md#limits-the-host-enforces)).

### Wrist camera

Seeed publishes a wrist mount for this arm that takes the same 32 mm camera board: `UVC32_mount`, about 38 × 102 × 61 mm. `tools/fetch_vendor.sh` downloads it to `vendor/reBot-DevArm/Rebot_Arm_description/Camera/` (a STEP file and an STL). Seeed's notes there give the mounting position on the arm and say the same mount fits the B601-DM and B601-RS. Seeed's print settings for its arm parts are ABS, 0.2 mm layers, 30% infill.

The mount's licence is CERN-OHL-W-2.0, so it is fetched from Seeed and not copied into this repository.

If you later want depth at the wrist, Seeed publishes mounts for the RealSense D405 and the Orbbec Gemini 305 as well.

### Rear camera and docking

- The AprilTag is 150 mm across, on the wall above the dock, its centre 346 mm above the floor. ArduPilot's docking guide reports a slightly larger tag, 165 mm, detected to about 1.5 to 2 m.
- Run the rear camera at 1080p for docking. At 640 × 480 the tag is about 32 pixels across at the 0.7 m staging point, enough for sideways offset but poor for yaw.
- The camera is a rolling-shutter board. That is fine if the robot creeps onto the dock. A mono global-shutter board (an OV9281 type) reads tags reliably while moving and is the upgrade if docking proves flaky.

### Recording for policies

- Record 640 × 480 at 30 frames a second, MJPEG, RGB only. SmolVLA, pi0 and ACT take no depth input.
- Name the cameras `front` and `wrist`, and keep the names and mounts unchanged across all your data. SmolVLA's authors found inconsistent camera naming harmful.
- The rear camera is for docking and need not be fed to a policy.

## Parts to buy

See [BOM.md](BOM.md). Buy the lift stage, the arm, one wheel motor and one wheel first, and measure them before printing or buying the rest.

## Parts to print

All fit a 256 mm bed. PETG or better; PLA creeps under steady load. Files are in `cad/out/print/` (STL) and `cad/out/step/` (STEP).

| Part | Qty | Size, mm | Notes |
|---|---|---|---|
| `wheel_pod` | 4 | 70 × 100 × 70 | Holds a wheel motor and a 6907 bearing under the deck |
| `hub_adapter` | 4 | 30 × 62 × 62 | Motor to wheel; runs in the bearing. Print it dense. Aluminium is the upgrade if it wears or cracks |
| `mast_foot` | 1 | 75 × 112 × 160 | Lift stage to deck |
| `strut_crown` | 1 | 55 × 114 × 144 | Top of both struts, on the back of the stage |
| `strut_foot_left`, `strut_foot_right` | 1 each | 80 × 70 × 63 | Bottom of each strut |
| `estop_bracket` | 1 | 58 × 166 × 98 | On the stage's rear face: the 22 mm stop button and the drag chain's fixed end |
| `clamp_bar` | 2 | 140 × 33 × 20 | Hold the arm's base plate; bolted through the shelf plate |
| `camera_socket` | 1 | 57 × 61 × 49 | Holds the camera post on the shelf plate's rear-left ear |
| `connector_stand` | 1 | 61 × 190 × 162 | Carries charging connector and rear camera. The two added rear stop inserts reach the serviced battery position. |
| `lidar_riser` | 1 | 84 × 84 × 60 | Lifts the lidar above the wheels and electronics |
| `camera_head` | 1 | 58 × 61 × 97 | Caps the camera post and holds the overview camera |
| `UVC32_mount` (Seeed's file) | 1 | 38 × 102 × 61 | Wrist camera mount. Not in `cad/out/`; see Sensors |
| `dock_keel` | 1 | 45 × 90 × 40 | Guide block under the rear edge |
| `dock_holder` | 1 | 75 × 140 × 240 | Dock's connector upright |

**How the wheel mount works.** The motor bolts to the inside of the mount. The hub adapter passes through a 6907 bearing pressed into the mount, then bolts to the wheel. The wheel's centre is 33.2 mm outboard of the bearing's centre, so the bearing does not take the load off the motor: it shares it with the motor's own bearings, which still carry part of the wheel load. That is better than no bearing, but Damiao publishes no radial load rating for this motor, so how much margin is left is unknown. The six M3 screws that hold the adapter to the motor have their heads in the adapter's flange, and 2.3 mm of plastic surrounds their holes through the bearing journal. **Printed PETG hubs are the first build; turned aluminium hubs are the upgrade if they wear or crack.** HEI ReBot Lift lists the same bearing for the same motor.

## Parts to cut

- **Deck:** 18 mm birch plywood, 609.6 mm square (24 × 24 in, the size a 2 × 2 ft panel comes in). Cut each corner off at 45°, 189 mm back along both edges. Drill 40 through-holes and 6 pilot holes (12 mm deep, not through) from `cad/out/deck_holes.csv`. No holes are drilled in advance for the electronics; screw their standoffs down where the parts fit.

  ![Deck drilling](docs/deck_drilling.png)

- **Shelf plate:** 12 mm plywood, 215 × 250 mm overall: a 170 × 250 mm main area plus a 45 × 61 mm ear at the rear left for the camera post. Corners and 15 holes are in `cad/out/shelf_plate_holes.csv`, measured from the arm's axis. Countersink the four bracket holes and the two drag chain holes from the top.
- **Stop strip:** 12 mm plywood, 18 × 120 mm, screwed to the plate behind the arm's base plate so the arm cannot slide back.
- **Shelf brackets:** two bought gusseted steel shelf brackets, assumed about 150 × 125 mm legs, 30 mm wide and 4 mm thick. Drill the 125 mm legs to match the carriage's M6 holes and the 150 mm legs for the plate's M5 countersunk bolts. The top carriage bolt's head clears the gusset by 4 mm in the model.
- **Battery support.** Two 130 × 20 × 10 mm birch runners carry the case. Three wood stops restrain the front and sides. Before the dock installation, a fourth 30 × 89 × 38 mm block restrains the rear. Centre it 229 mm aft and 60 mm left of deck centre. Remove it when fitting the final dock stand and rear stop inserts.
- **Funnel blocks:** two 117 mm pieces of the same stud, standing on edge at 20° to the dock's centreline.
- **Struts:** two pieces of 20 × 20 extrusion, 490 mm long. Drill a 5.5 mm cross hole 21 mm from each end.
- **Camera post:** one piece of 20 × 20 extrusion, 436 mm long. Drill a 5.5 mm cross hole 21 mm from each end. The fourth 500 mm length of the pack is spare.
- **Dock baseboard:** 12 mm plywood, 220 × 259 mm. It fits between the rear wheels. The funnel is 98 mm wide at its throat and 178 mm at its mouth, 110 mm deep.

## Fasteners, joint by joint

Thread-locker on every metal-to-metal fastener. The exception is a screw into a heat-set insert in a printed part (the wheel bolts): no thread-locker there, because undoing a locked screw can twist the insert out of the plastic; re-check those for tightness instead.

| Joint | Fasteners |
|---|---|
| Motor to wheel mount | 6 × M3 × 10 countersunk per wheel, into the motor's face. They sit under the bearing, so they must be flush |
| Hub adapter to motor | 6 × M3 × 25 socket head per wheel, heads in the adapter's flange |
| Wheel to hub adapter | 6 × M5 × 35 per wheel into short M5 heat-set inserts (ruthex RX-M5Sx5.8, 5.8 mm long). The wheel's drawing gives a 28 mm hub, which leaves 7 mm of bolt in the 8 mm flange; measure the hub before fitting, and use no washer thicker than 1 mm. A standard 9.5 mm insert is longer than the flange. The bolt size is assumed from the wheel's 5.2 mm holes |
| Wheel mount to deck | 4 × M5 × 35 each, nuts and washers below |
| Lift stage to foot and crown | 8 × M6 × 16 into the stage's tapped holes, through slots |
| Foot to deck | 4 × M6 × 40, large washers below |
| Strut feet to deck | 4 × M5 × 35 each |
| Struts in their sockets | 4 × M5 × 35 cross bolts with nuts |
| E-stop bracket to stage | 4 × M6 × 16 with washers, through slots |
| Shelf brackets to carriage | 4 × M6 × 12 socket head (M6 × 14 if available), through holes drilled in the brackets to suit |
| Shelf brackets to plate | 4 × M5 × 25 countersunk, washers and nyloc nuts |
| Clamp bars | 4 × M5 × 40 through the bars and plate, washers and nuts under the plate |
| Stop strip | 2 wood screws 4 × 20, up through the plate |
| Camera socket | 3 × M5 × 30 through its tabs and the plate, washers and nuts |
| Camera post | 2 × M5 × 35 cross bolts with nuts, one in the socket and one in the camera head |
| Drag chain | Moving end: 2 × M4 × 20 countersunk through the plate, with nuts. Fixed end: 2 × M4 × 16 into the e-stop bracket, with nuts |
| Battery blocks | 6 wood screws 4 × 45, up through the deck |
| Strap loops | 4 wood screws 4 × 12 into pilot holes |
| Connector stand | 4 × M5 × 35 |
| Keel | 2 × M5 × 30 down through the deck into heat-set inserts in the keel |
| Lidar riser | 4 × M2.5 × 8 into the lidar, no longer, or they hit its insides; 2 wood screws about 12 mm long into pilot holes, not through the deck |
| Cameras | 4 × M2 self-tapping screws each, into the pad's standoffs |
| Electronics | Standoffs on short wood screws into the deck |
| Funnel blocks | 4 wood screws 4 × 40, up through the baseboard |
| Dock holder to baseboard; dock to wall or floor | wood screws |

## Order of work

The [illustrated base manual](instructions/pdf/00-overview.pdf) and [staged parts list](BOM.md) give the current build and buying order. The sequence below records the proposed integration checks for the full robot, including the lift and dock.

1. **Buy the stage, the arm, one wheel motor and one wheel.** Measure the assumed dimensions below and edit `cad/params.py`. Rerun `cad/build.py`; it rebuilds every part and repeats every check.
2. **Test the stage.** Count the carriage blocks. Hang 8 kg at 400 mm from the carriage and measure how far the tip moves at both ends of travel. Find the carriage's real lowest position.
3. **Bench-test the arm** on a table with Seeed's clamps and Seeed's 24 V supply, both listed in [BOM.md](BOM.md).
4. **Bench-test one wheel motor** on the same supply. Set its CAN ID.
5. **Buy and print the rest.** Set each wheel motor's CAN ID one at a time, before they go in the mounts.
6. **Swap the stage's motor** for the brake motor and run the lift on the bench with a 5 kg weight. Confirm the brake holds with power off and set the driver current ([WIRING.md](WIRING.md#lift)).
7. **Cut and drill the deck.** Fit the wheel mounts, motors, bearings, hub adapters and wheels.
8. **Fit the stage:** foot, then crown and struts, then the e-stop bracket. Check the stage is square to the deck before tightening.
9. **Fit the shelf:** brackets to the carriage, plate to the brackets, then the arm with its clamp bars, the stop strip, the camera socket and post. Fit the drag chain and the soft bumper under the brackets.
10. **Fit the two runners, stops and strap.** Verify support and clearance before electrical connection. Fit the dock stand with both rear inserts in place of the temporary rear stop, then fit the keel.
11. **Wire it** following [WIRING.md](WIRING.md), one branch at a time, testing each before the next.
12. **Build the dock**, set the charger's switches, and run the charger bench test in [WIRING.md](WIRING.md#charging-dock) before buying the connector pair.

## Dimensions still assumed

From `cad/out/report.txt`. Measure each on the real part before printing or drilling what it affects.

| Dimension | Assumed | What it affects |
|---|---|---|
| Wheel hub bolt size | M5 | `hub_adapter` insert bores |
| Angle of the first bolt hole on the motor's faces | 0° | `wheel_pod`, `hub_adapter`: only how the motor is turned in its mount |
| Hole spacing along the stage's back face | unknown | `mast_foot`, `strut_crown` and `estop_bracket` use slots to cope |
| Carriage hole spacing across the stage | 90 mm | Holes in the shelf brackets and the shelf plate |
| Lowest carriage centre above the stage's lower end | 90 mm | Whether the arm base gets down to 300 mm. The model needs 95 mm |
| Shelf bracket legs | 150 mm under the plate, 125 mm on the carriage | Shelf plate holes, gap under the brackets |
| Shelf bracket width | 30 mm | Fit only |
| Shelf bracket thickness | 4 mm | Shelf height; the 33 mm gap |
| Shelf bracket gusset | 15 mm | The top carriage bolt's head must clear it |
| Strap loop | 38 × 16 × 14 mm | Pilot hole positions |
| Strap loop screw spacing | 26 mm | Pilot hole positions |
| Camera depth, board plus lens | 22 mm | Clearance only |
| E-stop head height in front of the panel | 35 mm | Clearance only |
| E-stop body diameter behind the panel | 42 mm | `estop_bracket` |
| E-stop depth behind the panel | 60 mm | `estop_bracket`. An IDEC XW with four contacts is 46 mm |

Also unconfirmed, and not in the model:
- **Which way up the charging connector mounts.** The model puts the 79 mm side of its cut-out across and the 61 mm side up. TE's drawing gives ±15 mm on one axis and ±10 mm on the other; mount it so the ±15 mm axis is sideways.
- **The mated depth of the connector pair.** The model reads TE's 28 mm reference dimension as panel-to-panel. This sets how far the dock's upright stands from the robot.
- **The stage's load rating.** See [The robot in numbers](#the-robot-in-numbers): 8.4 kg against 10 kg, and no moment rating.
- **The stage motor's coupling bore.** The brake motor's shaft is 8 mm; the stage's coupling bore is not published.

## Rebuilding everything

```bash
./tools/fetch_vendor.sh                                    # Seeed's arm models, about 130 MB, not in git
uv run python cad/build.py                                 # parts, assembly, all checks -> cad/out/; exits 1 if a check fails
uv run python tools/deck_drawing.py                        # docs/deck_drilling.png
blender -b -P tools/render_cad.py -- cad/out/assembly_stl docs/img/cad
uv run python tools/lidar_view.py --plot docs/lidar_view.png   # what the lidar sees from each position
uv run python tools/camera_view.py --pictures docs/img        # what each overview camera position sees
uv run python tools/check_designs.py --pictures docs/img   # reach and balance
uv run python tools/size_sweep.py                          # footprint comparison
uv run python tools/make_bom.py                            # BOM.md tables and totals from bom.csv
```

Every dimension is in `cad/params.py`. Part shapes are in `cad/parts.py`. `tools/designs.py` takes design C's sizes and positions from those two files, so the reach, balance and sensor tools follow any change.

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
- Seeed reBot B601-DM bundle (payload and reach advice): https://www.seeedstudio.com/reBot-Arm-B601-DM-Bundle.html
- Nexus 152 mm omni wheel drawing: https://www.nexusrobot.com/wp-content/uploads/2016/08/14085.pdf
- VXB stage listing (dimension drawings are in its images; vertical load 10 kg): https://vxb.com/products/beefy-pro-grade-cnc-linear-actuator-kit-with-fully
- StepperOnline 23HS22-4004D-E1000-B280 brake stepper (body 116 mm): https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-1-2nm-169-97oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs22-4004d-e1000-b280
- TE charging connector: https://www.te.com/en/products/connectors/pcb-connectors/wire-to-board-connectors/intersection/blind-mating-mobile-charging-connector.html
- LiTime 24 V 50 Ah: https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery
- Seeed arm base plate: https://github.com/Seeed-Projects/reBot-DevArm/blob/HEAD/hardware/reBot_B601_DM/3D_Printed_Parts/01_BASE_Plate.step
- Raspberry Pi 5 mechanical drawing: https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf
- HEI ReBot Lift parts list: https://github.com/lipengdong/hei-rebot-lift/blob/HEAD/hardware/HEI_ReBot_Lift_BOM.md
- Load on the carriage, reach with the arm's meshes: independent review of 2026-11-24 (`run_park_extent_and_loads.txt`, `run_arm_collision_check.txt`, kept outside this repository)
