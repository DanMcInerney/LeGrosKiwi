# How much wheel contact does the raised robot have?

The **24 × 22 in** robot carries **10.46 N** on its lightest wheel during a nominal 0.5 m/s² level stop with the arm raised and extended. The serviced **24 × 24 in** square carries **6.20 N** there. While parked, the two shapes retain **18.5 and 12.8 N** respectively across the tested roller positions and diagonal preloads. The square has more distance to its outer tipping edge, **116 versus 108 mm**. By comparison, the **22 × 22 in** square has 96 mm to a tipping edge yet can unload a wheel while parked. The rectangle saves 50.8 mm of width and requires the stacked electronics and revised dock guides. [Fitted layouts](fit.md) · [Headline results by mass and geometry](balance-headlines.csv)

These are chassis stress tests with the mounting face at 900 mm and an additional 1.5 kg centered at the extended gripper tool frame. Seeed specifies 1.5 kg with the gripper removed and recommends 70% reach. At the modeled extension the shoulder needs **28.7 N·m** to hold the load. Its rated and peak torques are **9 and 27 N·m**. A wider base cannot make that pick sustainable. A 0.5 kg full-extension comparison is included below. [Seeed B601-DM specifications](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html) · [Arm joint loads and clearances](arm.md)

## Which 24-inch square is being compared?

The original CAD ledger gives **52.32 kg folded and empty**, or 53.82 kg with the stress payload. The revised common equipment ledger, including the 0.24 kg allowance for hardwired restart hardware, gives **56.05 kg empty** in those same positions. Both numbers omit the new battery support and retention pieces. With the corrected ledger, the original positions give **9.04 N** on the lightest wheel during the level stop. The released mass estimates under the same optimized reach give **5.52 N**. The machine-readable results retain both reference cases. [Audited installed masses](mass.md) · [Release-only analysis](balance-released.json)

The **serviced 24 × 24** keeps the wheel, mast and arm locations. Its battery moves 26 mm forward and 10 mm up to clear the wiring and fixings. The battery supports, rear stop extensions, strap eyes, electronics and lidar follow the serviced layout. At the new positions the common equipment alone gives **5.85 N** during the stop. Installing the runners and retention hardware takes that to **6.20 N**. The complete empty serviced estimate is **56.12 kg**. [Serviced fit and pack supports](fit.json)

All redesign rows below include the hardware they need. Two 130 × 20 × 10 mm birch runners, two 26 × 6 × 28 mm aluminum rear-stop extensions and 20 g of retention fixings add 79 g. The stacked layouts also carry a 120 × 230 × 6 mm birch tray and 60 g in feet and fixings, for a total addition of 252 g. The density inputs are 680 kg/m³ for birch and 2,700 kg/m³ for aluminum. Station-side guides add no onboard mass. On **24 × 22**, including the mounts takes the common-ledger stop result from **9.62 to 10.46 N**. On the 23.5-inch square it changes zero to **0.29 N**. [CAD packaging](fit.md) · [Common-ledger and fitted variants](balance-headlines.csv)

## Parked on a level floor

Dimensions are deck length × width, with forward along length and left along width. Mass includes the robot, gripper, camera, wiring allowances and 1.5 kg test load. The nominal calculation puts all four floor contacts under the wheel centres with equal vertical stiffness. The second parked wheel-load figure is the minimum across 16 independent roller-row choices and both signs of the preload. Each value is the worst across arm headings. Results for a specific physical orientation can be better.

| Deck, in | Plywood, kg | Loaded mass, kg | Nearest nominal tipping edge, mm | Lightest parked wheel, nominal / sensitivity, N | Nominal tip angle |
|---|---:|---:|---:|---:|---:|
| 24 × 24, original positions | 3.66 | 57.55 | 115.5 | 31.9 / 15.5 | 12.2° |
| 24 × 24, serviced | 3.66 | 57.62 | 115.6 | 29.2 / 12.8 | 12.2° |
| 23.5 × 23.5 | 3.47 | 57.44 | 112.4 | 23.9 / 7.4 | 11.8° |
| 23 × 23 | 3.29 | 57.25 | 112.1 | 19.9 / 3.4 | 11.7° |
| 22.5 × 22.5 | 3.11 | 57.25 | 107.5 | 20.1 / 3.3 | 11.2° |
| 22 × 22 | 2.93 | 57.07 | 96.0 | 15.2 / 0.0 | 10.0° |
| 24 × 23 | 3.47 | 57.44 | 110.0 | 26.9 / 10.4 | 11.6° |
| 24 × 22 | 3.28 | 57.42 | 108.4 | 35.0 / 18.5 | 11.3° |
| 23 × 22 | 3.11 | 57.24 | 108.1 | 25.5 / 8.8 | 11.3° |

The 22.5-inch square is the smallest tested square retaining a positive parked load across these roller/preload cases. Its **3.3 N** corresponds to about 340 g on a scale. Adding the full guide-kit mass uncertainty at the mast brings that down to **1.0 N**. The 22-inch square has **15.2 N** on its lightest wheel with nominal contact centres, falling to zero in the adverse case. Remaining inside the four-corner polygon permits a three-contact equilibrium. The changed contact pattern affects available drive thrust and how much the chassis rocks as the arm changes direction.

## Four scale readings at the governing parked arm yaw

Support the four wheels on equal-height scales with the base level and the gripper load represented at the tool frame. These predictions use nominal contact centres and zero diagonal preload. The rear-left wheel is lightest. Read all four scales at the same arm heading. Forces are in newtons, with equivalent scale kilograms in parentheses.

| Fitted layout and arm yaw | Front-left | Front-right | Rear-left | Rear-right | Total mass |
|---|---:|---:|---:|---:|---:|
| Serviced 24 × 24, −45.03° | 126.8 (12.93) | 253.4 (25.84) | 29.2 (2.98) | 155.8 (15.89) | 57.62 kg |
| 24 × 22, −48.26° | 126.9 (12.93) | 246.6 (25.14) | 35.0 (3.57) | 154.8 (15.78) | 57.42 kg |

The rear-left scale sees about 0.6 kg more on the rectangle during this parked test. Gross mass and the left/right and front/rear sums constrain the actual planar CG. Roller phase and clamp or deck preload can change individual readings even with a correct total. [Individual loads, poses and CGs](balance.json)

## Stops, grades and a lost contact

First unload is the acceleration at which a corner first reaches zero normal force. Ideal tip is the acceleration at which the required centre of pressure crosses the outer polygon. The braking columns use an assumed along-wheel friction coefficient of 0.30, 3 N·m per driven wheel and zero passive roller traction. They allow redistribution to three contacts and an optimal motor-force split with zero yaw acceleration. A given speed controller may achieve less. [Drive force solver](../../tools/traction_check.py) · [Motor ratings](https://wiki.seeedstudio.com/damiao_series/)

| Deck, in | First unload on level, nominal / sensitivity, m/s² | Ideal tip on level, m/s² | Lightest wheel at 0.5 m/s² on level, nominal, N | Brake ceiling on level / down 3°, nominal, m/s² |
|---|---:|---:|---:|---:|
| 24 × 24, original positions | 0.698 / 0.335 | 2.12 | 9.04 | 0.829 / 0.316 |
| 24 × 24, serviced | 0.635 / 0.274 | 2.12 | 6.20 | 0.814 / 0.300 |
| 23.5 × 23.5 | 0.506 / 0.155 | 2.05 | 0.29 | 0.788 / 0.275 |
| 23 × 23 | 0.411 / 0.068 | 2.04 | 0.00 | 0.769 / 0.256 |
| 22.5 × 22.5 | 0.399 / 0.065 | 1.95 | 0.00 | 0.768 / 0.255 |
| 22 × 22 | 0.293 / 0.000 | 1.73 | 0.00 | 0.744 / 0.231 |
| 24 × 23 | 0.568 / 0.217 | 2.01 | 3.22 | 0.798 / 0.285 |
| 24 × 22 | 0.713 / 0.372 | 1.97 | 10.46 | 0.832 / 0.318 |
| 23 × 22 | 0.507 / 0.173 | 1.96 | 0.33 | 0.790 / 0.277 |

Every layout has a roller/preload case with a wheel clear during the 0.5 m/s² level stop. At that nominal demand the 23.5-inch square carries **0.29 N** on the lightest wheel and 23 × 22 carries **0.33 N**, equivalent to 30–34 g on a scale. On a 3° downhill the serviced 24-inch square falls short of the 0.5 m/s² brake demand by **0.200 m/s²**, the 24 × 22 rectangle by **0.182 m/s²** and the 22-inch square by **0.269 m/s²**. From 0.30 m/s the rectangle needs about **141 mm** to stop at its calculated downhill ceiling after braking starts. Control delay, wheel slip and yaw can add distance.

With 0.5 kg at the same full extension, the nominal 0.5 m/s² level-stop wheel minima for serviced 24 square, 24 × 22 and 22 square are **18.2, 23.0 and 3.1 N**. Their worst downhill brake ceilings on 3° are **0.374, 0.393 and 0.312 m/s²**. The pose used for a real pick changes these numbers. The horizontal stress pose places more demand on the arm than the demonstrated counter approach. [Reach and torque study](arm.md) · [Released counter and floor pickup poses](../lift/traction.md)

A hard 0.30 g deceleration would move the centre of pressure **45 mm beyond** the nearest edge on the serviced 24-inch square, **54 mm beyond** on 24 × 22 and **67 mm beyond** on 22 square in their worst headings. The assumed smooth-floor wheel grip cannot deliver that commanded acceleration. A roller hitting an obstruction introduces a different pivot and can deliver a short impulse. These equivalents describe the fixed-posture force balance. Actual impact and arm-slew dynamics need measurements.

If one contact is physically held clear by uneven flooring, use the triangle of the three available contacts. Over the full arm-heading sweep, the 24 × 22 rectangle has a minimum signed parked margin of **+13 mm** with rear-left absent. The corresponding results for front-left, front-right and rear-right absent are **−43, −119 and −63 mm**. A negative value means some arm headings would rock the robot onto another support. Each triangle has its own worst arm heading.

## Pickup and contact with the tool

Accelerating only the 1.5 kg object upward at 1 m/s² on a parked chassis changes the nominal minimum wheel load on the serviced 24-inch square from **29.2 to 27.5 N**, and on the 24 × 22 rectangle from **35.0 to 33.2 N**. For a separate horizontal pull at the 1,041 mm-high tool frame, the worst-direction wheel unloads at **18.8 N** on the serviced square, **21.3 N** on 24 × 22 and **8.7 N** on 22 square. The corresponding ideal-tip forces are **62.8, 58.7 and 51.7 N**. These equivalent moments omit link acceleration, yaw, floor slip and impact. [Payload-acceleration and tool-force trials](balance.json)

## Pure support thresholds

Hold the serviced 24-inch robot's fitted mass, horizontal mass distribution and CG height fixed and move only the wheels. The following square sides put the indicated quantity exactly at zero. The sides include the 67.3 mm wheel-centre setback per side. Packaging and the change in mass distribution caused by an actual redesign are excluded from these limits.

| All-heading condition, 1.5 kg stress | Square side for ideal tip, mm | Square side for nominal first unload, mm | Square side for first unload with roller rows and ±2% preload, mm |
|---|---:|---:|---:|
| Parked on level | 378 | 511 | 564 |
| 0.5 m/s² level stop | 433 | 589 | 648 |
| 0.5 m/s² stop downhill on 3° | 489 | 668 | 734 |

For reference, freezing the corrected **original** positions instead gives 579 mm for first nominal unload at the 0.5 m/s² level stop. On the separately fitted **23-inch square**, the same equality occurs at **598 mm**, greater than its actual 584.2 mm. The battery and lift had to move. Moving the mast toward the centreline improves side loading in the 24 × 22 layout. An equality leaves no allowance for measurement error and says nothing about motor grip. [Per-candidate frozen-mass thresholds](balance.json)

## Mass, geometry and independent checks

- The original wheel centres form a 475.0 mm square. They form a 424.2 mm square on the 22-inch deck, or a 475.0 × 424.2 mm rectangle on 24 × 22. The 152 mm diameter, 38.4 mm wide wheels keep their 45° axles and corner setback as each deck changes. The four 45° corner cutouts remove a constant 71,182 mm². An 18 mm deck at 680 kg/m³ loses 0.73 kg between 24 square and 22 square. The calculation retains the released deck's small first moment from its holes. New hole details have sub-gram effects on the exposed deck comparison. The material density and actual mass of tray, runners, spacers and screws still need checking. [CAD dimensions](../../cad/params.py) · [Fit transforms and clipped areas](fit.json)
- All installed CAD parts and signed BOM adjustments follow their own translated or rotated placement, including the battery, dock hardware on the robot, wheel assemblies and reoriented electrical bay. The wall-side dock stays offboard. The moving shelf group rises 600 mm. The chain centre shifts about 24 mm forward and 151 mm up between end poses, measured from the two exported meshes. The arm uses the pinned link inertias with gripper and 25 g camera, totaling **5.104 kg**. The ledger adds 42 g at the wrist and applies the test load at the tool. The corrected reference empty mass is **56.05 kg** in the released positions, compared with **52.32 kg** using the earlier mass estimates. [Mass adjustments](mass-adjustments.csv) · [Release-only calculation](balance-released.json)
- Optimizing joints 2–6 from two independent differential-evolution seeds gives a maximum horizontal distance of **794.34 mm from the vertical yaw axis**, or **774.90 mm in plan from the joint-2 anchor**. The released end-stop pose reaches 788.39 mm from yaw. With base yaw zero, the maximum-reach tool is 794.25 mm forward and 140.62 mm above the mounting face. The arm's own CG is only 356.13 mm forward and 130.19 mm above it. The model's gripper frame and vendor's 767 mm catalog reach have different stated references. The published 607 mm applies without the gripper. [Pinned arm model](https://github.com/Seeed-Projects/reBotArm_control_py/blob/131dcf2c252802be54903e3f14c3222e16ce4125/urdf/DM/urdf/ReBot_Arm_DM.urdf) · [Seeed specifications](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html)
- At fixed extension the full robot's horizontal CG traces a circle. For the serviced 24-inch square its centre is **(+44.7, −69.1) mm**, radius **52.8 mm**, height **536.2 mm**. On 24 × 22 those figures become **(+42.2, −50.7), 53.0 and 540.8 mm**. For 22 square they become **(+62.7, −51.0), 53.3 and 543.4 mm**. At its weakest nominal contact heading, the rectangle's CG is **(+77.5, −90.2, 540.8) mm**. A separate joint search maximizes horizontal moment plus the height contribution for each stop. Compared with maximum reach, this consumes less than 0.02 mm more parked margin and about 0.2 mm more margin during the 3° stop. [Stress poses and CGs](balance.json)
- The full circle gives a conservative chassis envelope. Seeed lists ±150° for yaw. The released interference check found a clear 50.4 mm minimum along the checked path to −45° and a 46.6 mm overlap with the reserved cable-chain volume at the −90° endpoint. The latter heading contributes to the theoretical edge bound. Cable routing, arm capability and clear paths on a particular build determine its usable headings. [Raised full-reach path checks](arm.json)
- The Nexus 14085 STEP contains 28 rubber rollers in two rows. A plane-contact calculation sampled a full two-row period at 0.0714° increments. The undeformed model puts contact **9.50 mm either side of the wheel midplane**, with tangential displacement below 0.001 mm. The shift projects to **6.72 mm** on each chassis axis. The roller model radius is 76.2 mm and the drive calculation uses the released 76 mm nominal radius. Rubber deflection, roller wear, floor height, wheel mounting and deck warp require measurements on the built chassis. [Nexus wheel and STEP download](https://www.nexusrobot.com/product/6-inch152mm-double-aluminium-omni-wheel-basic-14085.html) · [Contact measurements](roller.json)

## What can change the result

The VEVOR guide and screw kit's quoted net mass exceeds the identifiable CAD items by about 2.6 kg before accounting for uninstalled pieces. Adding the full difference at the shifted mast position, initially (+90, −180, 630) mm, takes the nominal 0.5 m/s² level-stop wheel load from **6.20 to 4.11 N** on serviced 24 square and **10.46 to 8.45 N** on 24 × 22. In the parked roller/preload sensitivity the 22.5-inch square drops from **3.32 to 0.99 N**, with no physical margin for unmeasured installation variation implied by this result. Replacing the provisional 0.6 kg arm supply with 0 or 1.6 kg gives **8.78 to 13.27 N** in the 24 × 22 nominal level stop. Independently adding 1 kg of wheel-supply and energy-sink hardware to the same bay gives **13.27 N**. Those components must physically fit the bay and deliver the specified braking current. These are one-at-a-time mass trials in the fitted layouts. [Installed mass inputs](mass-adjustments.csv) · [Sensitivity cases](balance.json)

For an assembled prototype, match scale heights and weigh all four corners with the battery, routed cables and a secured dummy load in the intended poses. Repeat as the rollers change rows. On a nominal rectangle the measured diagonal bias is (FL + RR − FR − RL) divided by four times total weight. Fit that value and the measured CG to the wheel model, then measure actual braking force and stopping distance on the intended floor and grade. A powered hold and power-cut coast require separate tests. [Wheel weighing and braking protocol](../lift/traction.md#measure-the-running-chassis)

## Reproduction

Run the commands from the repository root in its Python environment. The first command uses the manufacturer’s wheel archive. The next two use the checked-in roller result, fit transforms, CAD mass/geometry and signed BOM adjustments. Each pose reserves the whole arm mass and tool-load moment. Whole-robot equilibrium is evaluated in floor coordinates.

```console
python tools/footprint_roller.py path/to/14085.zip
python tools/footprint_balance.py --release-only
python tools/footprint_balance.py
```

For a floor slope θ and downhill brake acceleration a, the required tangential-to-normal force ratio is q = (a + g sin θ)/(g cos θ). The centre of pressure moves by hq, with h the CG height. The edge test minimizes the signed perpendicular distance from that point to the four support edges. Equal-stiffness corner reactions are the affine equilibrium solution for the four contact coordinates. An independent diagonal preload is applied along the single zero-force, zero-moment mode, up to 0.02 times total weight at the most affected corner. The heading yielding the minimum of each affine reaction on the CG circle has a closed-form solution. Each hypothetical row state uses its own support edges and reaction equations.

The traction calculation sweeps arm yaw and force bearing independently at 3° and 2° respectively, then refines both around the weakest pair to 0.25°. Each motor can apply thrust up to the lesser of its friction capacity and its torque divided by wheel radius. Reactions and available traction change after first unload. A motor fault, commanded yaw, arm acceleration, impacts and power-off coasting each change the forces. [Footprint calculation](../../tools/footprint_balance.py) · [Drive allocator](../../tools/traction_check.py) · [Roller contact calculation](../../tools/footprint_roller.py)
