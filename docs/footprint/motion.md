# Can the folded arm turn?

**Yes, but the encoder-zero fold has a short direct turn to the left.** On the selected 24 × 22 in chassis, it reaches the fixed lift upright at **+18.9°**. Removing the moving overview post frees the right side, where the gripper hits the leadscrew at **−90.5°** with the lift down, or the upper bearing at **−87.0°** with it raised. The useful solution is a different transport posture and a short unfolding move before yaw. With the wrist camera fitted, the empty arm can then turn through the full **−150° to +150° catalogue range** at both ends of the lift. Use **±140°** as the initial command limit when commissioning the dressed robot. [Sweeps, joint angles and named collision pairs](motion.json) · [Seeed specifications](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html)

![Direct yaw from encoder zero, external clearance while turning at three lift heights, and a height-by-yaw map of interference at intermediate lifts](motion-yaw.png)

## Park, unfold, turn, return

Angles below are J1–J6 in degrees. Positive J1 turns left when looking down on the chassis. Coordinates are measured from the floor under deck center, with X forward and Y left. The mounting face is at (+206, +25.4) mm. The Gemini 305 wrist camera, Seeed’s complete printed D405/305 mount and an allowance for a locking USB-C plug and cable ride on the arm in every test.

| Configuration at 300 mm mount | J1, J2, J3, J4, J5, J6 | Gripper tool center, mm | Complete robot length × width | Centered turn diameter |
| --- | --- | --- | --- | --- |
| Encoder-zero reference | 0, 0, 0, 0, 0, 0 | +466, +25, 492 | 771.1 × 558.8 mm | 934.0 mm |
| **Transport park, empty hand** | **0, −20, −20, −80, +30, 0** | **+264, −66, 818** | **609.6 × 558.8 mm** | **805.7 mm** |
| Ready to turn, J1 centered | 0, −90, −150, −55, +30, 0 | +203, −66, 1,157 | 633.8 × 558.8 mm | 805.7 mm |

The transport pose brings the wrist inside the deck. The smallest arm-to-chassis clearance is 61.85 mm between link 1 and the carriage plate. Internally link 4 passes 4.58 mm from the camera mount with the jaws closed or at 57 mm of total commanded finger travel. The closed fingers keep 4.86 mm from the mount. Both jaw settings fit the same transport envelope. The higher fixed mast sets total height at 1,302.5 mm with the lift down. The all-zero reference leaves just **0.50 mm between link 2 and link 5**. Use this tight datum only for commissioning after checking encoder registration. For a planned power-down, seat the empty arm on a verified mechanical rest before releasing joint torque. The Stage 10 service pin holds the lift carriage. The arm needs its own support and retention for travel. Its geometry and clearances remain open in the [Stage 11 BOM](../../BOM.md). [Parked native CAD](../../cad/out/24x22/robot-parked.FCStd) · [Mass and wheel loads](balance.md)

| Movement with stationary chassis and empty closed jaws | Model time | Minimum chassis/floor clearance, 300 / 900 mm mounts |
| --- | ---: | ---: |
| Encoder zero → transport, J1 centered, first setup only | 12 s | 60.23 / 60.23 mm |
| Transport → ready, hold J1 at zero while unfolding | 18 s | 55.00 / 61.85 mm |
| Ready → J1 −150°, all five other joints held | 20 s | 21.93 / 56.17 mm |
| Ready → J1 +150°, all five other joints held | 20 s | 56.14 / 61.83 mm |

The sequence uses simultaneous joint interpolation with zero velocity and acceleration at both ends. **To restow, reverse the yaw move until measured J1 is centered, confirm the ready joint angles, then reverse the unfold.** A full 150° demonstration on one side takes 76 seconds out and back from transport. Stop and validate each pose using encoders before enabling the next movement. Lock the base and the lift while the arm unfolds or turns. Hold the arm in transport at J1 zero for lift changes. The parked-arm lift sweep gave a minimum 26.38 mm between link 3 and the upper limit-switch bracket around 610 mm mount height. The suggested timing has not been commissioned on a motor controller.

At either endpoint the largest empty-hand gravity demands during transport → ready are **2.70 N·m shoulder, 5.94 N·m elbow and 1.31 N·m wrist pitch**. J1 rotates about a vertical axis. The largest gravity demand during the ready yaw sweep stays at 1.31 N·m. Measure acceleration, joint current, cable pull, braking and temperature before choosing operating rates. [Signed static moments and per-segment maxima](motion.json)

**Yaw in ready only with a confirmed low or high lift position.** Testing every 25 mm of lift and 5° of yaw found triangle contact with the motor support plate at **375, 400, 475 and 500 mm** mount heights. At 375 mm the gripper body intersects the plate from −60° through −40° on the sampled grid. At 500 mm the arm interferes from −135° through −105°. The 350, 425 and 525 mm stations also fell below 10 mm clearance. The 300 mm right-hand turn comes closest at J1 = −65°, where the gripper body passes 21.93 mm from rail 1.

## What the old camera actually blocked

The table starts at zero joint angles and changes J1 alone. The hard-contact values are brackets on the first contact, refined to less than 0.02°. The 10 mm column is a proposed clearance reserve for the chassis model. It excludes internal arm margins, which are given separately.

| Overview arrangement | Mount height | Direct yaw with at least 10 mm external reserve | First contact right / left |
| --- | --- | --- | --- |
| Original shelf post and camera | 300, 600, 900 mm | −26.25° … +16.08° | −30.53° link 2 / post; +18.86° link 3 / upright |
| Remove just the head and PCB, keep post/socket | 300, 600, 900 mm | Same | Same |
| Remove the complete moving post, fit selected outer fixed camera | 300 and 600 mm | −87.27° … +16.08° | −90.50° gripper body / leadscrew; +18.86° link 3 / upright |
| Same fixed camera | 900 mm | −83.47° … +16.08° | −86.98° gripper body / BK12 bearing; +18.86° link 3 / upright |

The elbow projects *backward* when the hand points forward in the vendor fold. As J1 turns left, the long rearward link approaches the upright on the robot's right. With the original shelf camera a right turn instead sweeps the upper arm into the post on the left. Open CASCADE confirmed a real forearm mesh vertex inside the compact upright at +19.36° and an upper-arm vertex inside the old post at −31.03°. With the fixed camera, at −91.0° the low leadscrew cuts **10.72 mm²** through a gripper triangle. At high lift and −87.48° a gripper mesh vertex lies inside the BK12 bearing. These tests use the original STEP solids to distinguish component contact from bounding-box overlap. [CAD contact witnesses and precontact closest points](motion.json)

The selected overhead lens is fixed at **(+186, −205, 1,180) mm**, aimed 22° left of forward and 49° down. Removing only its old head leaves the interference in place. Moving the entire stalk away opens about 60° of direct rightward yaw at low lift. The remaining left limit comes from load-bearing lift hardware. The inner alternative uses the same complete fixed bracket translated 118 mm inward. The wrist optical axis, gripper occlusion and overview coverage each have separate line-of-sight checks. [Camera layout, alternative and visible work areas](cameras.md)

Both fixed locations give the same direct folded-yaw limits. During the 2° ready sweep, the inner bracket passed within **17.10 mm** of the right finger at the low mount, and its camera came within 41.15 mm of link 2 at high lift. The selected outer arrangement gave 22.08 mm and 56.18 mm on the same grid. It also kept the floor-pick hand in the overview. [Visibility by position](cameras.json) · [Inner and outer clearance grids](motion.json)

## Useful headings depend on the arm shape

**Broad turning clearance and useful reach at that heading are different measurements.** In ready the TCP is tucked nearly over the yaw axis and about 92 mm to its right. A forward working pose moves it out toward the heading indicated by J1. J1's ±150° catalogue limits leave a 60° sector centered behind the chassis; the initial ±140° command envelope leaves 80°. Reposition the chassis to face rear targets. It is possible to aim a wrist into that sector in some poses; the chassis-centered heading alone does not specify joint angles, payload or an approach path.

| Arm shape | Mount | Connected J1 samples from zero with ≥10 mm to chassis/floor |
| --- | --- | --- |
| Transport park | Low / high | −150° … +16° / −150° … +14° |
| Ready | Low / high | −150° … +150° at both |
| Close floor posture, tool 44 mm high | Low | −26° … +26° |
| Close counter posture, tool 982 mm high | High | −68° … +150° |
| Full horizontal extension, chassis stress case | Low / high | −78° … +150° at both |

The working and transport rows use 2° samples with the same joint shape. The internal and torque checks for the corresponding payloads remain separate. For example, the elevated close-counter shape has a small isolated clear endpoint near −150°. Crossing from the front with that same shape hits the mast. The front-facing floor and counter cases include the floor and a 914 mm counter respectively. Other headings include the chassis and floor; clearance to furniture must come from the actual scene. [Selected full-extension results](arm.json) · [Working-posture yaw maps and approach checks](motion.json)

At the low mount the close floor TCP is (+456, +25, 44) mm at J1 zero. At +45° it would be at (+383, +202, 44) mm, but the arm intersects its chassis. At the high mount the close-counter shape reaches (+531, +25, 982) mm forward, (+436, +255, 982) mm at +45°, and (+206, +350, 982) mm at +90°. Its −90° counterpart intersects the right-side structure. The forward 0.5 kg holds demand 8.36 N·m shoulder at the floor and 8.45 N·m at the counter. A naive ready-to-grasp straight joint blend with the load present reaches **16.81 N·m shoulder** at the floor and **10.85 N·m** at the counter, above the 9 N·m continuous rating. Carrying an object through an empty-arm turning demonstration requires its own trajectory and measured object envelope. [Signed endpoint loads](arm.md) · [Sampled approach loads](motion.json)

A shorter working stroke is possible. From PARK, approach forward through an empty hover 40 mm above the grasp, then descend. In the model a **0.5 kg point load can be lifted those 40 mm** at either workspace while keeping the endpoint tool orientation. The floor lift has 34.95 mm minimum external clearance and peaks at 8.36 N·m shoulder. The counter lift has 61.85 mm clearance and peaks at 8.58 N·m elbow. Internally, link 4 comes within 2.41 mm of the camera mount on the way from PARK to the hover. A straight loaded blend from hover back to PARK exceeds ratings in both cases, reaching 9.93 N·m shoulder at the floor and 11.00 N·m elbow at the counter. The local lift is a candidate pick-and-place stroke. Taking an item elsewhere requires a different loaded carry route. [Waypoints and peak demands](motion.json)

## Why each joint needs a pose-dependent limit

| Joint | Catalogue | Pinned URDF | What a 5° single-joint scan found at the low ready pose |
| --- | --- | --- | --- |
| J1 yaw | ±150° | ±160.4° | All catalogue samples cleared |
| J2 shoulder | −220° … 0° | −179.9° … 0° | −75° and −70° hit the upper rail fastener/upright; the connected sampled interval from −90° stops at −80° on this side |
| J3 elbow | −220° … 0° | −179.9° … 0° | −175° hits the rail; −170° has 7.76 mm to the upright; 0° brings links 2 and 4 within 0.71 mm |
| J4 wrist pitch | ±90° | −107.1° … +90.0° | All samples in the shared range cleared |
| J5 wrist bend | ±90° | ±90.0° | All samples in the shared range cleared |
| J6 roll | ±90° | ±179.9° | All catalogue samples cleared the rigid geometry; measure cable twist |

Each row fixes the other five joints at ready and J1 zero unless J1 itself is being scanned. Combining independently clear joint extremes may cause contact. The URDF prismatic fingers each travel up to 28.5 mm, with opposite signs. The jaw sweep checks wrist camera, mount and lead clearance every 0.5 mm of total opening. [Seeed product specification](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html) · [Pinned arm model](https://github.com/Seeed-Projects/reBotArm_control_py/blob/131dcf2c252802be54903e3f14c3222e16ce4125/urdf/DM/urdf/ReBot_Arm_DM.urdf)

## Reproduce and commission

Run the following from the repository root. The solver tessellates each selected assembly STEP part at 0.12 mm linear and 0.12 rad angular settings. FCL tests the vendor collision triangles against the individual chassis triangle meshes, including the shelf, moving fasteners, floor, switch levers and changing chain loop. Intermediate heights translate carriage parts rigidly and regenerate the roller switches and carrier using their mechanical model. Self checks include the fixed base, non-neighbor links and both moving jaws against each wrist accessory. Adjacent bearing/joint interfaces and internal gripper guides are intentional contacts and are excluded. The wrist uses Seeed’s mount mesh, Orbbec’s four camera meshes and a candidate locking USB-C plug, a 30 × 20 × 8.6 mm block with a 6 mm diameter, 22 mm cable tail, at the camera’s port. Measure the real plug and replace the reservation. The full flexible harness, carried object, motor latency and as-built alignment require physical qualification.

```sh
bash tools/fetch_vendor.sh --pinned
uv sync --frozen --extra motion
uv run --extra motion python tools/footprint_motion.py
uv run --extra motion python tools/footprint_motion_plot.py
uv run --extra motion python tools/footprint_arm.py
```

For first setup, support the arm and verify the motor sign and zero of each joint, tool-center transform, actual camera/USB clearance and jaw travel. With the base restrained, jog the empty arm through the measured waypoints and check the 10 mm external reservation with the loom dressed. Test a stop before increasing speed. Determine encoder acceptance windows, stopping distance and restraint behavior from those measurements. A lost zero, missing lift position or uncertain pose calls for supported recovery; a blind return-to-zero command can sweep through the mast. The CAD values are sampled model distances. They give no continuous-motion or hardware collision guarantee. [Source solver](../../tools/footprint_motion.py) · [Triangle geometry and pair selection](../../tools/footprint_motion_geometry.py) · [Registered wrist datum](wrist.json)
