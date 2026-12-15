# Build the 24 × 22 in LeGrosKiwi

Build the chassis **24 in front to rear and 22 in left to right**. The four 152 mm omni wheels retain their 45° mounts. A right-side ball-screw lift carries the Seeed B601-DM on a short bridge, and the chassis reverses into a rear charging station. The wheelbase is under construction. The side lift, installed arm and autonomous dock are engineering designs awaiting physical tests. [Staged build manual](instructions/index.html) · [Parts and purchase status](BOM.md)

![Low transport park on the selected rectangular chassis, with a plan showing the zero-joint reference overhang](docs/story/parked-layout.jpg)

## Layout

Read coordinates from the center of the plywood in plan. Positive x points to the front, positive y to the robot's left and z is height above the floor. All dimensions below are nominal. [Dimensioned plan](docs/footprint/fit-plan.png) · [Fit and service clearances](docs/footprint/fit.md#selected-layout)

| Feature | Current design |
|---|---|
| Deck | 609.6 × 558.8 × 18 mm. Top face at z = 130 mm. Mark each 45° corner cut 188.66 mm along both adjoining edges. |
| Wheel contacts | x = ±233.81 mm, y = ±208.41 mm at the wheel midplanes, spanning 467.61 mm fore–aft and 416.81 mm across. Roller row changes move each contact about 6.72 mm on each chassis axis. Ground clearance is about 41.5 mm under the pods and 72 mm under the rear keel. |
| Lift and arm | Four guide trucks, two 1,000 mm HGR20 rails and an RM1605 screw. The arm yaw axis is at (+206.0, +25.4) mm. The mounting face travels from z = 300 to 900 mm. |
| Battery | Center (−130, +60) mm. The case sits on two fixed 10 mm runners at z = 140 mm. Strap it against the front, side and rear restraints. |
| Service trays | Stacked near (+69, +109) mm. The reserved volumes span z = 140–200 and 215–275 mm. Mock up fuse covers, terminal tools, airflow and harness bends with the actual electronics before drilling their mounts. |
| Transport park | At 300 mm mounting height, J1–J6 = [0, −20, −20, −80, +30, 0]° with empty, closed jaws, the arm fits inside the 609.6 × 558.8 mm wheel envelope. Centered turn 805.7 mm. Across an opening it projects 565.0 mm at ±1°, 578.9 mm at ±3° and 594.4 mm at ±5° yaw. Verify the dressed loom, support and yaw transfer on the physical robot. [Motion study](docs/footprint/motion.md) |
| Original zero-joint fold | With the fixed overview and wrist cameras installed, this reference pose measures 771.1 × 558.8 mm and sweeps 934.0 mm in place. At ±3° yaw it projects 578.9 mm across an opening. [Reopened CAD measurements](cad/out/24x22/native-validation.json) |
| Mass | About 55.61 kg empty, or 57.11 kg with the 1.5 kg chassis stress load, from the as-fitted rectangular mass model. Weigh the assembled robot to set operating limits. |

### Files for this deck

| Job | File |
|---|---|
| Mark the fresh blank | [Dimensioned deck drawing (SVG)](docs/deck_drilling.svg) · [Hole centers, diameters and depths](cad/out/24x22/deck_holes.csv) · [Deck solid](cad/out/24x22/deck.step) |
| Check parts in position | [Transport park in FreeCAD](cad/out/24x22/robot-parked.FCStd) · [Zero-joint reference fold](cad/out/24x22/robot-folded.FCStd) · [Lowered mechanical STEP](cad/out/24x22/assembly-lowered.step) |
| Check access with the shelf raised | [Raised robot in FreeCAD](cad/out/24x22/robot-raised.FCStd) · [Raised mechanical STEP](cad/out/24x22/assembly-raised.step) |

Use a fresh panel. The selected drill pattern has **36 through-holes and two 12 mm-deep pilots**. The minimum ligament between active hole rims is 22.5 mm. Reusing a drilled square deck could leave just 1.42 mm between a new hole and an old one. The 16 wheel-mount holes belong to Stage 4. Transfer later interfaces only after checking the delivered hardware, backer positions, and screw access on both faces. Electronics, strap fixings and temporary restraint fasteners need separate fitting. [Stage 4 instructions](instructions/stage-04-deck-and-first-drive/index.html) · [Deck and docking checks](docs/footprint/fit.md)

## Order of work

1. **Bring up one wheel motor on the bench.** Follow Stage 1 with the ordered 24 V supply. Establish the CAN ID, polarity and verified stop behavior. [Stage 1](instructions/stage-01-one-motor/index.html)
2. **Fit one wheel before making four.** Check bearing retention, screw engagement, hub runout and both cable connections. Then assemble and check all four modules. [Stage 2](instructions/stage-02-one-wheel/index.html) · [Stage 3](instructions/stage-03-four-wheels/index.html)
3. **Cut the rectangular deck and fit the modules.** Dry-fit backers and compare both diagonals and all four contact heights. Restrain the chassis for the first bench-powered drive checks. [Stage 4](instructions/stage-04-deck-and-first-drive/index.html)
4. **Mount the pack and test stationary distribution.** With the actual hardware and strap installed, verify pack clearance over bolt heads, restraint, terminal access and the connector tail. Leave the wheels disconnected from the battery. [Stage 5](instructions/stage-05-battery-power/index.html)
5. **Qualify mobile power before battery driving.** The pack can reach 29.2 V and the 24 V wheel drives have a 28 V maximum. The wheel rail and braking-energy sink need loaded tests. The two-channel stop, monitored final contacts, manual RESET and separate physical START also need validation. [Wheel circuit](docs/footprint/chassis.md) · [Stop and restart](WIRING.md#emergency-stop)
6. **Fit the later systems on a restrained prototype.** Use a supported dummy load to qualify the lift stroke, clearances, guards, brake and power-off stopping distance. Check wheel loads before fitting the arm. Prove the rear funnel and a de-energized connector before attempting charging. Stages 6 onward have preliminary parts allocations. [Lift design and tests](docs/lift/README.md) · [Dock tests](docs/footprint/docking.md) · [Purchase status](BOM.md)

## Known limits of the chassis

The lightest nominal wheel carries 31.35 N parked with the arm fully extended and the 1.5 kg surrogate at the tool, and 6.68 N during a modeled 0.5 m/s² level stop. The tested adverse roller positions and diagonal preload can unload one wheel during that stop. The stressed gripper pose also exceeds the shoulder's continuous torque rating. Use secured ballast for that test. Park for raised work and lower and fold before driving. Floor grip, coasting distance, cable routing, anti-drop protection and clearance over thresholds need physical checks. The current chassis has no validated stair or obstacle protection. [Wheel loads and test setup](docs/footprint/balance.md) · [Arm torque and reach](docs/footprint/arm.md) · [Host limits](SOFTWARE.md#limits-the-host-enforces)

## Rear camera and docking

The rear camera sights a wall tag as the keel enters two tapered guides. The Anderson floating connector and separate pilot contacts need new adapter plates. The CAD shows the earlier TE mounting envelope as a reference. Check capture and withdrawal on the actual floor and confirm charge-branch current has fallen before separation. [Guide dimensions and swept clearances](docs/footprint/fit.md#dock-capture) · [Station and electrical interface](docs/footprint/docking.md)

## Recording for policies

The overview camera bolts to the fixed motor support plate. The wrist camera is an Orbbec Gemini 305 in Seeed’s printed D405/305 mount beside the gripper. Fix it with two M3 × 6 screws only, USB-C port toward the mount’s side slot. Record the two views as `front` and `wrist` at 640 × 480 and 30 fps MJPEG, taking the wrist view from the Gemini’s colour stream. The rear camera is dedicated to docking at 1080p. The forward overview lens is on the mast support plate, nominally (+186, −205, 1180) mm in floor coordinates. It points 22° left of forward and 49° down. The sightline model gives the overview a clear view of 99 of 99 forward-lane points in transport, 63 of 99 floor targets and 98 of 99 counter targets. The tucked wrist camera sees none of the lane grid. Use the overview for driving and the wrist image for approaches at the gripper. The Gemini needs a USB 3 port and a certified USB 3 lead of at most 3 m; its 1 m lead does not reach. Verify the Pi's USB throughput, the Orbbec SDK on the Pi, the wrist service loop, cable-chain travel and counter/floor visibility on the build. [Camera positions and sightlines](docs/footprint/cameras.md) [Computer wiring](WIRING.md#computer)

## Rebuilding everything

Use Python 3.12 and the locked project environment (`uv sync`). Run `uv run python cad/build.py` for the selected rectangle and `uv run python tools/deck_drawing.py` for its dimensioned drawing. The CAD guide identifies the source inputs, optional native FreeCAD export and output paths. The footprint study retains the square component assembly as an input to its layout transforms. [Current CAD and rebuild commands](cad/README.md) · [Footprint calculations](docs/footprint/fit.md#how-the-fit-was-checked) · [Balance calculations](docs/footprint/balance.md#reproduction)

The November centered-mast design and earlier price estimates remain available for historical comparison. [Design history](DESIGNS.md) · [Archived centered-mast build](https://github.com/DanMcInerney/LeGrosKiwi/blob/e553dd7fafa49ec41d143f497e5b478e08f8c62e/BUILD.md)
