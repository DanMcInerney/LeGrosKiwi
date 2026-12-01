# Why the chassis is 24 in long and 22 in wide

The selected robot combines the ordered B601-DM arm and four Damiao wheel drives with a right-side lift and a 609.6 × 558.8 mm chassis. Keeping the longer wheelbase preserves rear dock and front wheel clearance. Moving the four wheel modules inboard laterally keeps the folded width at 558.8 mm. A supported battery and stacked service trays make the narrower layout possible. [Builder dimensions](BUILD.md) · [Transport park](cad/out/24x22/robot-parked.FCStd) · [Zero-pose reference](cad/out/24x22/robot-folded.FCStd) · [Footprint decision and measurements](docs/footprint/README.md)

| Design decision | Evidence | Work remaining |
|---|---|---|
| Right-side mast with an offset arm bridge | The folded shoulder reaches 272.5 mm behind the yaw axis. The bridge leaves room there and supports the arm through 600 mm of vertical travel. | Check the delivered guides, joint range and dressed cables, then qualify the brake and stops on a supported dummy load. [Lift design](docs/lift/README.md) |
| 24 × 22 in deck | In the original zero-joint fold comparison, length was 771 mm and the centered turn 934 mm. A 22 in square had nearly the same folded length and a 983 mm turn. In the raised 1.5 kg surrogate study the selected fixed-camera rectangle retains 15.57 N on its lightest parked wheel across the tested preload and roller combinations. | Weigh the installed equipment, measure all four corners across roller phases, and establish grade and braking limits with the arm low. [CAD fit](docs/footprint/fit.md) · [Balance](docs/footprint/balance.md) |
| Rear, base-driven charging | Tapered outer guide tips give the rear pods clearance. Docking uses a rear camera and can be attempted while the arm is stowed. | Prototype the floating Anderson adapter and separate pilots, measure capture and stop charge current before withdrawal. [Dock study](docs/footprint/docking.md) |

## Historical lift comparison, 24 November 2026

The following A and B studies used a 610 mm square deck. They led to Design C, a centered ball-screw mast on a square DM base. Its dimensions, renders and simulated reach are preserved with that revision. The later rectangular side lift has a different mast, shelf, contact rectangle and mass distribution. [Archived Design C build](https://github.com/DanMcInerney/LeGrosKiwi/blob/e553dd7fafa49ec41d143f497e5b478e08f8c62e/BUILD.md)

| | Design A | Design B |
|---|---|---|
| Arm | Seeed reBot B601-DM | Seeed reBot B601-RS |
| Bus voltage | 24 V | 48 V |
| Lift | Standing-desk column with a drop sled | Ball-screw linear module as a fixed mast |
| Arm base travel above floor | 300 to 948 mm | 300 to 900 mm |
| Wheel motors | 4× Damiao DM-J4310 | 4× RobStride 02 |
| Battery | 24 V 50 Ah LiFePO4 | 48 V 30 Ah LiFePO4 (16 cells, 58.4 V full) |
| Simulated mass | 35 kg | 47 kg |
| Rough total with arm, lift and dock | about $4,250 | about $5,200 |

The totals are rough: several parts are estimates, and tax and shipping are not included.

Status at the November 2026 comparison: these two concepts had been checked in simulation only. The simulation covers geometry, reach, motor holding torque and balance. It does not cover how much the lift flexes, link-against-link collisions, or anything electrical.

### What the arm needs from the lift

Measured from Seeed's own arm models with `tools/arm_reach.py`.

- **The shoulder cannot point below level.** Joint 2 on both arms only sweeps the upper half. To touch the floor the arm reaches out level and then bends down at the elbow, which gives at most about 500 mm of drop below the shoulder.
- **Floor pick needs the arm base at or below about 410 mm** (DM) or 420 mm (RS). At 300 mm the gripper reaches the floor anywhere from the front edge to about 470 mm ahead of it.
- **Top-down work on a 914 mm counter needs the arm base at or above about 660 mm** (DM) or 700 mm (RS) to reach 300 mm deep. At 850 mm and above it reaches about 490 mm deep.
- **So the lift needs about 500 mm of travel, starting 300 mm above the floor.** Both designs give 600 mm or more.
- **A fixed pedestal at about 400 mm does not replace the lift.** It reaches the floor and can grab things on the counter from the side, but it cannot come down on top of anything on the counter.

![Reach against arm base height](docs/arm_reach_brief.png)

Rated payload is a close-in number. At the motors' rated (continuous) torque, the DM arm holds 1.5 kg only out to about 120 to 170 mm past the robot's front edge, and the RS arm holds 2.5 kg to about 130 to 140 mm. With 0.5 kg in hand both hold out to about 190 to 360 mm continuously, and further for short moves.

### Where the lift goes

Same layout in both designs:

- **Arm at the front edge, on the centreline.** Its joint 1 axis is 100 mm behind the front edge of the deck. Further back, the deck gets in the way of the floor: at the centre of the deck the arm would reach only about 170 mm past the edge.
- **Lift directly behind the arm.** The column or mast stands about 150 mm behind the arm's axis, so the load path is short.
- **Battery at the rear** as the counterweight, over the rear wheels.
- **Dock connector on a stand at the rear edge**, with the rear-facing camera on top of the stand *(corrected)*. The robot backs onto the dock with the arm facing the room.
- **Arm parks sideways.** The arm's folded home pose swings the upper arm backwards, where the lift now stands. Turning joint 1 by 90° first folds it across the front of the deck, inside the footprint.

### Design A: 24 V, B601-DM, standing-desk column

![Design A at the counter](docs/img/design_A_counter.png)

**Lift:** Progressive Automations LG-02 three-stage column.

| Fact | Value | Source |
|---|---|---|
| Price | $164.98, out of stock, back about 2 December 2026 | vendor page, 2026-11-24 |
| Supply | 24 V DC regulated. Qualify the supply and regenerative-energy path on the actual machine | vendor page |
| Travel | 648 mm (25.5 in) | vendor page |
| Height | 597 mm retracted, 1,245 mm extended | vendor page |
| Speed | 40 mm/s unloaded, 30 mm/s at full load | vendor page |
| Lifting capacity | 180 lb (about 800 N) | vendor page |
| Position feedback | Hall effect sensor | vendor page |
| Duty cycle | 10%: 2 minutes on, 18 minutes off | vendor page |
| Mass | 6.8 kg (15 lb) | vendor page |
| Bending-moment rating | not published | |
| Holds with power off | expected (desk screws normally do), not confirmed | |

**Why a drop sled.** A desk column's top plate never comes lower than its retracted height. Standing on the deck, the LG-02's top is 727 mm above the floor at its lowest, which is far above the 410 mm the arm needs to reach the floor. So the arm does not sit on top. It hangs from the top plate on a sled 427 mm long that runs down the front of the column, with the arm on a shelf at the bottom. That puts the arm base at 300 mm with the column down and 948 mm with it up.

**Control**, copied from the YOR and MABEL robots, which both drive a desk column this way: an H-bridge motor driver, a Raspberry Pi Pico counting the Hall pulses, and USB serial to the Pi 5. Add two limit switches. YOR's firmware has none and treats a stall as the end of travel.

**Parts added to the base BOM**

| Part | Price | Status |
|---|---|---|
| Progressive Automations LG-02 column | $164.98 | checked 2026-11-24, out of stock |
| LG-02 mounting bracket kit | $28.99 | checked 2026-11-24 |
| Pololu G2 24v13 motor driver | $44.95 | from research, not rechecked |
| Raspberry Pi Pico | about $5 | estimate |
| 2 limit switches | about $10 | estimate |
| Sled: 2080 extrusion, two plates, bolts | about $40 | estimate |
| **Lift subtotal** | **about $295** | |

**Risks specific to A**
- **Duty cycle.** Two minutes of motion in twenty is about six full strokes. Tidying that alternates floor and counter will hit that limit.
- **Wobble.** No desk-column vendor publishes a figure. Three-stage columns have visible play at full height, and the sled adds a 427 mm lever. The Nori robot's authors found that a rocking lift broke their trained policy.
- **Wiring.** The Hall pinout is documented for the vendor's rod actuators, not this column. Probe it before wiring.

### Design B: 48 V, B601-RS, ball-screw mast

![Design B reaching the floor](docs/img/design_B_floor.png)

**Lift:** VXB enclosed linear stage, 600 mm travel, 1605 ball screw (5 mm per turn), two MGN15 rails, $544.88, in stock (vendor page, 2026-11-24). The carriage runs the full height of a fixed mast, so the arm's shelf bolts straight to it and comes down to 300 mm without a sled.

**Motor:** the stage ships with a plain stepper, which would let the carriage fall when power is cut. Swap it for a StepperOnline brake stepper with an encoder and a 24 V brake that clamps when unpowered. The earlier RS proposal used the 1.2 N·m 23HS22. Its CL57T-V41 drive specifies 18–50 V DC. A nominal 48 V battery can exceed that limit at full charge or during a stop. This RS branch needs a suitably rated drive or a qualified supply before connection. Lifting the RS arm, a 2.5 kg load and the carriage takes about 0.1 N·m at the screw. At 600 rpm the carriage moves 50 mm/s.

**Parts for the lift**

| Part | Price | Status |
|---|---|---|
| VXB enclosed stage, 600 mm travel | $544.88 | checked 2026-11-24 |
| StepperOnline brake stepper (the build uses 23HS22-4004D-E1000-B280; see BOM.md) *(corrected)* | $68.10 as priced then | |
| StepperOnline CL57T-V41 driver | $36.39 | from research, not rechecked |
| Raspberry Pi Pico for step pulses | about $5 | estimate |
| 2 limit switches | about $10 | estimate |
| Arm shelf bracket | about $30 | estimate |
| **Lift subtotal** | **about $695** | |

**48 V parts that replace the 24 V ones** (from research; prices not rechecked unless marked)

| Part | Price | Note |
|---|---|---|
| LiTime 48 V 30 Ah GC2 LiFePO4 | $349.99 sale, $714.27 list | 17.1 kg. Sources disagree on its BMS rating (60 A or 100 A). No UL listing found. |
| 4× RobStride 02 wheel motors | $145 each | 24 to 60 V, 6 N·m rated. Same CAN protocol as the arm. Backordered. RobStride 00 at $125 is the fallback. |
| Mean Well SD-50C-5 | $31.70 | 5 V for the Pi 5, fed to its GPIO pins |
| 24 V converter for the lift brake | about $32 | estimate, part not chosen |
| 2-pole DC isolator, 32 A | about $50 | the 24 V design's battery switch is only rated 48 V |
| E-stop contactor rated for 60 V DC | about $100 | |
| 70 V main fuse, holder, branch fuses, anti-spark connectors | $80 to $150 | estimate. 32 V automotive fuses must not be used. |
| Seeed reBot B601-RS arm | $1,906.99 | |

**Risks specific to B**
- **Voltage headroom.** A full 16-cell pack sits at 58.4 V: 1.6 V under the RobStride motors' 60 V limit and 1.6 V under the 60 V touch-safety line. Stopping the charge at about 95% and fitting a clamp on the bus gives margin.
- **Unpublished figures.** VXB gives no overall length, mass or moment rating for the stage. The model assumes 0.83 m and 8 kg. RobStride publishes no radial load for its output shafts, so the wheels need the same outboard bearing as design A.
- **Cost and care.** About $950 more than A, of which roughly $300 is the dearer arm and $400 the dearer lift. Everything on the bus has to be checked against 58.4 V rather than assumed.

### Either lift on either robot

The pairing above follows the bus voltage: the desk column is a 24 V part, and a nominal 48 V arm was under consideration. A full 48 V pack exceeds the CL57T drive’s 50 V input limit. They swap:

- **Ball-screw mast on the 24 V robot:** works as is. The driver accepts 24 V and the brake is 24 V. It adds about $400 to design A and removes the duty-cycle and wobble risks.
- **Desk column on the 48 V robot:** needs a 48-to-24 V converter of about 10 A (Mean Well DDR-240C-24, $105.74) because the Pololu driver tops out at 40 V.

If the first build is A and the column wobbles too much, the mast is the fallback and bolts to the same deck.

### Self-docking, both designs

**Magnetic connectors are the wrong tool here.** The research found three problems:
- The well-made ones (Rosenberger RoPD) must not be connected or disconnected under load.
- The cheap magnetic pogo connectors are rated to about 28 to 30 V. That is too low for the 48 V robot and marginal for the 24 V one, whose proposed pack can reach 29.2 V.
- All of them tolerate only a few millimetres of misalignment.

**What works unattended is a funnel, wide contacts, and contacts that stay dead until the robot is seated.**

| Piece | Choice | Price |
|---|---|---|
| Contacts | TE Connectivity blind-mating AMR charging connector: receptacle 2399991-1 on the robot, plug 2399992-1 on the dock. 40 A, rated to 100 V, tolerates ±15 mm sideways, has 8 signal pins. | about $85 + $87.35 |
| Alignment | V-funnel on the dock, 98 mm wide at the throat and 178 mm at the mouth, made of two wood blocks *(corrected; this said a printed funnel about 60 mm wide at the mouth)*. Dock screwed to the wall or floor. | about $20, estimate |
| Finding the dock | AprilTag about 150 mm square above the dock, seen by a rear camera | $16.31 camera |
| Charger, 24 V | Mean Well NPB-450-24, 13.5 A model, qualify a 28.8 V two-stage profile and pack-appropriate current | $134.90 |
| Charger, 48 V | Mean Well NPB-450-48NFC, 6.8 A, LiFePO4 preset at 58.4 V | $147.80 |
| Dead-until-seated | Loop the charger's remote-on input through two of the connector's signal pins. The charger only turns on when the robot closes the loop. The December design also requires a mechanical pilot and branch-current verification before separation. | wire |
| Robot side | Ideal-diode controller (LTC4359 class) and fuse, so the robot's own contacts carry no battery voltage | about $25, estimate |
| **Dock subtotal** | | **about $370 (24 V), about $385 (48 V)** |

**Approach software.** Plain Python, no ROS. The base moves sideways, which Nav2's docking controller does not use.
1. Drive to a staging point about 0.7 m in front of the dock.
2. Detect the tag with OpenCV or pupil-apriltags and run three proportional loops: sideways speed from lateral offset, turn rate from yaw, reverse speed from distance.
3. Do the last 100 to 150 mm slowly.
4. Call it docked when the connector's "seated" loop closes *(corrected; this said when charge current rises above about 0.5 A, which a full battery does not draw)*. Otherwise back off and retry, and raise an alert after three failures. The current docking plan is in [SOFTWARE.md](SOFTWARE.md).

**How reliable to expect.** A published camera-and-marker system docked to within 2 cm on average, which is outside the connector's ±15 mm, so the funnel is doing real work. Home-built docks of this kind work after a period of tuning, not on day one. The usual failures are the dock being pushed away, the robot stopping short, a hidden or badly lit tag, and rugs changing ride height.

### Balance

From `tools/check_designs.py`. Margin is the distance from the robot's centre of mass to the nearest line between wheels. The last two columns say how far it can tilt, or how hard it can brake, before it tips.

| Case | A margin | A tips at | B margin | B tips at |
|---|---|---|---|---|
| Driving, lift down, arm stowed | 236 mm | 40°, 0.85 g | 227 mm | 35°, 0.70 g |
| Driving, lift up, arm stowed | 236 mm | 28°, 0.52 g | 227 mm | 28°, 0.53 g |
| Floor pick ahead, 0.5 kg | 233 mm | 44°, 0.95 g | 246 mm | 39°, 0.81 g |
| Full stretch ahead, lift up, rated payload | 183 mm | 21°, 0.38 g | 199 mm | 23°, 0.43 g |
| Full stretch sideways, lift up, rated payload | 166 mm | 19°, 0.34 g | 191 mm | 22°, 0.41 g |

Neither design tips in any pose tested. The worst case is the arm stretched sideways at full height with its rated payload. The robot should drive slowly, or not at all, with the lift up and the arm out. Wheel positions and several masses are estimates, so treat these as within about 20%.

### What to measure before trusting this

1. Tip deflection of the LG-02 at full height under about 40 N·m, with the sled fitted. This decides whether A is usable.
2. Whether the LG-02 holds its load with power off, and its Hall connector pinout.
3. The VXB stage's real length, mass and carriage bolt pattern.
4. Real wheel contact positions once the motor mounts are drawn.
5. Battery dimensions and mass against the listing.

### Running the checks

```bash
./tools/fetch_vendor.sh                                   # Seeed's arm models, about 130 MB, not in git
uv run python tools/arm_reach.py --plot docs              # reach against arm base height
uv run python tools/check_designs.py --pictures docs/img  # historical reach, balance and pictures for A, B and C
```

Design numbers live in `tools/designs.py`.

### Sources

Lifts
- Progressive Automations LG-02: https://www.progressiveautomations.com/products/lg-02
- VXB enclosed 600 mm stage: https://vxb.com/products/beefy-pro-grade-cnc-linear-actuator-kit-with-fully
- StepperOnline brake stepper: https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-1-2nm-169-97oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs22-4004d-e1000-b280
- StepperOnline CL57T-V41: https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41
- Pololu G2 24v13: https://www.pololu.com/product/2992
- YOR lift controller: https://build.yourownrobot.ai/6.-pico-lift-controller-setup.md
- MABEL bill of materials: https://robotmabel.github.io/website/assets/bom/core.csv
- HEI ReBot Lift: https://github.com/lipengdong/hei-rebot-lift
- Nori (lift stiffness): https://arxiv.org/html/2605.16537v2

Arm models
- Seeed reBotArm_control_py: https://github.com/Seeed-Projects/reBotArm_control_py

Docking
- TE blind-mating charging connector: https://www.te.com/en/products/connectors/pcb-connectors/wire-to-board-connectors/intersection/blind-mating-mobile-charging-connector.html
- Mean Well NPB-450: https://www.meanwell.com/Upload/PDF/NPB-450/NPB-450-SPEC.PDF
- Rosenberger RoPD: https://www.rosenberger.com/product/ropd/
- Marker docking accuracy: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12196723/
- Nav2 docking server: https://docs.nav2.org/jazzy/configuration_and_development/configuration_guide/core_servers/configuring_docking_server/

48 V parts
- LiTime 48 V 30 Ah: https://litime.com/products/48v-30ah-golf-cart-lithium-battery
- RobStride 02: https://aifitlab.com/products/robstride-02-motor
- Mean Well SD-50C-5: https://bravoelectro.com/sd-50c-5.html
- Mean Well DDR-240C-24: https://www.futureelectronics.com/p/electromechanical--power-supplies--dc-dc/ddr-240c-24-mean-well-9104278
