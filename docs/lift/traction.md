# Historical traction study on the 24 in square side-lift base

For the selected 24 × 22 in chassis, use the fitted rectangular wheel loads, grade sensitivities and mass ledger. The calculations below retain the earlier square wheel positions and original CAD mass assumptions. The force-gauge and four-scale test procedures also apply to the prototype. [Current braking results and test setup](../footprint/balance.md)

The four wheel contact centres form a 475.0 mm square. The 609.6 mm deck extends 67.3 mm beyond each nominal contact line. The drive uses four 152 mm Nexus omni wheels with radial axles at 45°, so crossing a floor in different directions engages different combinations of motors. The free rollers can turn along the axle even when the wheel motor holds position. [Chassis dimensions](../../cad/params.py) · [Drive kinematics](../../instructions/scripts/kinematics.py) · [Nexus 14085 roller arrangement](https://www.nexusrobot.com/product/6-inch152mm-double-aluminium-omni-wheel-basic-14085.html)

## What limits this lift

With the battery 60 mm left of centre and 0.5 kg in the gripper, the floor and counter pickup poses allow modeled downhill braking of **0.56 and 0.55 m/s² on 3°**, respectively, at μ = 0.30 and 3 N·m per wheel. At full reach with the arm mount raised, the worst-direction ceiling falls to **0.43 m/s² on that grade**, down from 0.94 m/s² on level ground. The project's proposed 0.5 m/s² raised stop therefore needs a measured grade and grip limit. With the 1.5 kg stress load, a single wheel is down to 6 N at 0.5 m/s² on level ground. Arm torque and clearances also determine which extended positions are usable. [Operating limits](../../SOFTWARE.md) · [Pose inputs](analysis.json)

The original square CAD ledger and arm model give 52.32 kg empty, including the 25 g wrist camera. The ledger uses steel density for the A513 sleeves and includes all four Omron D2F-01FL2-D switches with their levers and terminals. The 25 cases cover two folded heights, two pickup tasks, 20 full reaches and one additional raised pose from the joint-range tip search. Each full-reach set points forward, front-right, right, front-left and left. Each column gives the lowest value over that row's poses and 360 force bearings. First unload and ideal tip can occur at different arm and drive headings. The last two columns use μ = 0.30 and a 3 N·m wheel torque cap.

| Arm mount and payload | Lightest wheel at rest | Lightest wheel during 0.5 m/s² level stop | First wheel unload, level | Ideal tip, level | Brake ceiling, level | Brake ceiling, 3° downhill |
|---|---:|---:|---:|---:|---:|---:|
| Folded low, empty | 71 N | 56 N | 2.30 m/s² | 4.13 m/s² | 1.15 m/s² | 0.63 m/s² |
| Folded high, empty | 71 N | 50 N | 1.70 | 3.06 | 1.13 | 0.62 |
| Floor pickup, 300 mm, 0.5 kg | 60 N | 45 N | 2.01 | 4.32 | 1.07 | 0.56 |
| Counter pickup, 900 mm, 0.5 kg | 60 N | 39 N | 1.40 | 3.01 | 1.06 | 0.55 |
| Full reach, 300 mm, 0.5 kg | 39 N | 24 N | 1.25 | 3.11 | 0.96 | 0.44 |
| Full reach, 900 mm, 0.5 kg | 39 N | 18 N | 0.92 | 2.29 | 0.94 | 0.43 |
| Full reach, 300 mm, 1.5 kg stress | 28 N | 12 N | 0.87 | 2.79 | 0.88 | 0.36 |
| Full reach and sampled tip pose, 900 mm, 1.5 kg | 28 N | 6 N | 0.63 | 2.01 | 0.86 | 0.35 |

**Grip sensitivity.** With the lift raised, the following maxima include wheel torque, force allocation, normal load transfer and support loss in each heading. Each value is the minimum ceiling across that payload's sampled poses and headings. At μ = 0.30, raising the level target from 0.5 to 1.0 m/s² exceeds the calculated ceiling for both payloads.

| Assumed along-wheel μ | 0.5 kg level | 0.5 kg on 3° | 1.5 kg level | 1.5 kg on 3° |
|---|---:|---:|---:|---:|
| 0.15 | 0.67 m/s² | 0.15 m/s² | 0.62 m/s² | 0.10 m/s² |
| 0.30 | 0.94 | 0.43 | 0.86 | 0.35 |
| 0.50 | 1.04 | 0.52 | 0.92 | 0.41 |

For 0.5 kg raised, a 0.5 / 1.0 m/s² demand requires at least μ = 0.109 / 0.243 on level ground if wheel torque is unlimited. On 3° this rises to 0.248 / 0.461. With the 1.5 kg stress load, the corresponding pairs are 0.119 / 0.274 and 0.280 / 0.581. The 3 N·m cap can prevent a commanded stop even when friction alone would suffice. At μ = 0.15 the operational floor and counter poses each allow only 0.22 m/s² on 3°.

For example, from 0.30 m/s a constant 0.5 m/s² brake takes 90 mm after braking begins. On a 3° downhill at μ = 0.15, the 0.5 kg raised case has only about 0.15 m/s² available in its weakest direction, giving about 290 mm even with immediate optimal braking. Add distance travelled during control delay and measure the actual stop.

**Which wheel lifts.** In the raised, front-right 1.5 kg case the 53.82 kg robot's CG is 80 mm forward, 107 mm right and 554 mm high. From front-left clockwise through front-right, rear-right and rear-left, the level static loads are 117.0, 235.9, 146.9 and 28.1 N. A stop while moving front-right transfers weight toward front-right. Rear-left reaches zero at 0.63 m/s². With a 1.0 m/s² commanded stop the model can demand up to 297 N on one corner and leave another completely clear. A ±0.02 diagonal preload changes first unload to 0.39–0.87 m/s².

If a floor joint holds rear-left completely clear in that same pose, the 3-contact triangle still gives a 131 mm static margin. At μ = 0.30 the level brake ceiling drops to 0.73 m/s². Losing front-left instead leaves only 19 mm and a 0.15 m/s² ceiling. If front-right or rear-right is forced clear, the parked CG lies outside the remaining triangle. The chassis would rock until another contact, support or restraint carries load.

### Battery placement

Shifting the 9.60 kg battery, its two side stops and both strap rings moves 9.721 kg without adding ballast. The forward stop stays on the centreline. For each candidate the calculated CG shift is the component mass divided by total robot mass, times the lateral shift. Table entries use the physical pack centre measured left of the original centreline. The comparison keeps the other components fixed. Mechanical fit, hold-down and service clearance determine the placement the CAD can use.

| Battery centre, y | First unload, raised 0.5 kg | First unload, raised 1.5 kg | Lightest wheel at 0.5 m/s², stress | 3° braking at μ = 0.30, working / stress |
|---|---:|---:|---:|---:|
| 0 mm | 0.78 m/s² | 0.50 m/s² | 0 N | 0.396 / 0.318 m/s² |
| +30 mm | 0.85 | 0.56 | 2.9 N | 0.412 / 0.334 |
| +45 mm | 0.88 | 0.60 | 4.4 N | 0.421 / 0.342 |
| **+60 mm, selected** | **0.92** | **0.63** | **5.9 N** | **0.429 / 0.350** |
| +80 mm | 0.97 | 0.68 | 7.9 N | 0.440 / 0.361 |

With the pack centred, the rear-left wheel first unloads at 0.497 m/s² in the raised front-right stress pose. At a 0.5 m/s² stop it therefore carries zero load. Moving the pack 60 mm left raises that wheel to 5.88 N in the stress pose and from 11.85 to 17.87 N at the 0.5 kg full-reach load.

## Assumptions and calculation

Each case holds the arm fixed relative to the deck. Positive x points forward, positive y left, and height is measured normal to the local floor. All four wheel centres lie at x, y = ±237.48 mm. Force headings sweep through 360° in 1° increments. A forward-moving chassis that brakes applies ground force toward its rear. The inertial load shift is toward its front. In the slope tests the commanded acceleration is uphill, which also represents braking a downhill-moving chassis. Rotating that uphill direction covers the adverse alignment for an unknown floor bearing.

On a grade θ with commanded uphill acceleration a, total normal load is M g cos θ. Ground traction must provide M(a + g sin θ). Divide these forces to get the dimensionless demand q. For CG height h and uphill unit vector u, the required centre of pressure is CGxy − h q u. This must remain inside the active contact polygon. The level ideal tip limit is g times the nearest support-edge distance divided by h.

Four vertical reactions have three equilibrium equations. The nominal readings assume equal corner stiffness and a flat floor, giving an affine distribution of wheel loads. The first zero reading changes the system to three contacts. The solver redistributes the load onto that triangle and tests its edges. A wheel with zero normal load provides zero drive or brake force. Unequal stiffness, deck warp, roller phase and a floor joint can change which wheel unloads first. Use the diagonal preload or missing-wheel options below to check specific departures.

At each wheel the solver can assign thrust in either direction in the wheel plane, bounded by μ times its own normal load and by wheel torque divided by the 76 mm radius. It balances both force components and the moment about the actual CG for a straight translation. The computed ceiling assumes the best feasible torque split and gives zero credit to passive roller drag. With a centred CG and negligible load transfer, the friction ceiling is μg/√2 along a chassis axis and μg/2 diagonally. The diagonal thrust comes from one opposing wheel pair. With the arm extended, the limiting heading can move away from both axes and diagonals.

The assumed μ values 0.15, 0.30 and 0.50 bracket low, intermediate and higher grip. These are inputs for comparing slippery and smooth indoor floors. Assign a coefficient to a particular tile, wood or coating only after testing the actual roller, floor, load and surface condition. Nexus identifies rubber rollers on its 14085 listing. The 3 N·m examples use the published rated torque of the 24 V DM-J4310-2EC V1.1, equivalent to about 39 N per wheel before mechanical losses. The drive script sends wheel speeds. Its achievable split, braking torque and behaviour after power removal require measurement. [Motor ratings](https://wiki.seeedstudio.com/damiao_series/) · [Base drive](../../instructions/scripts/drive_base.py) · [Motor interface](../../instructions/scripts/kiwi_motors.py)

## Measure the running chassis

1. Put all four wheels on matched scales at the same height and level the setup. Use shallow locating pads that let each wheel settle. Measure the assembled robot with its cables and battery, first folded low, then with a secured 0.5 kg dummy in each intended reach direction and at each lift height. Restrain the chassis against a fall with a slack restraint that carries no weight during a reading. Log FL, FR, RL and RR together, repeating at different roller positions. The wheel names here are in geometry order. Their motor CAN IDs are 1, 4, 2 and 3 respectively.
2. Add the four scale readings to obtain total mass. Multiply each wheel coordinate by its share of total mass and add to recover CG x and y. With all four corners loaded, compute the diagonal bias as (FL + RR − FR − RL)/(4 × total), using all readings in the same units. Pass that fraction to the solver. CG height requires a separate measurement or the mass model. A level weigh-in determines only the horizontal projection.
3. Measure the along-wheel coefficient on a loose wheel in a weighted fixture. Lock the powered wheel axis, retain free roller motion, apply known normal load, and pull horizontally in the wheel plane with a force gauge close to floor level. Record the peak before slip and the steady sliding force. Divide each by normal load. Repeat at several normal loads and roller phases on each actual floor surface and condition. Use the lower repeatable applicable value and report the observed spread.
4. Cross-check the assembled base with the arm folded and a slack catch. Pull with a force gauge from a low chassis attachment along a line through the measured CG in plan. Repeat along the axes and diagonals while the wheel motors hold. Record attachment height, controller mode and current, the first wheel that slides or turns, overall yaw and force. The whole-base force-to-weight ratio includes the X-drive geometry and controller response. Compare it with the modeled base thrust in that direction. A low pull produces less load transfer than a moving brake test at the same force.
5. Increase speed in small steps on a clear level run, keeping the operator outside the moving envelope. Use video or an independent floor-position reference alongside commanded velocity and wheel encoders. Record actual deceleration, stop distance, yaw and wheel lift for forward, lateral and both diagonal runs. Repeat with a secured dummy and then the raised working pose once the low checks succeed. Test the configured stop and power-loss coast separately. Compare the weakest repeatable stop with the intended demand. Allow measured control delay in the stop distance.

The calculation covers a continuous floor, fixed arm and straight translation. A roller switching rows can move the support point. As a sensitivity example, a support line 10 mm farther inward consumes 10 mm of static margin and reduces the ideal tip acceleration by 0.20 m/s² for a 0.50 m CG height. A threshold can snag a small roller and pivot the deck about the obstacle. Soft carpet, a lifting or slewing arm, yaw acceleration, a power cut and impact stops need separate observations. A low assumed friction can indicate sliding on smooth ground while an obstruction can still produce a tip on the same route.

## Reproduce the checks

Run these commands from the repository root with the project Python environment. The JSON uses a total mass in kg and a whole-robot CG in metres for each case. Omitting the input selects the earlier Design C MuJoCo poses for a baseline.

```console
python tools/traction_check.py --input docs/lift/analysis.json --wheel-torque 3
python tools/traction_check.py --input docs/lift/analysis.json --missing RL --wheel-torque 3
python tools/traction_check.py --input docs/lift/analysis.json --diagonal-bias 0.02 --wheel-torque 3
python tools/traction_check.py --input docs/lift/analysis.json --shift-mass-y 9.721314 -0.060 --wheel-torque 3
python tools/traction_check.py --grade 0 --case "1.5kg yaw0"
```

Use the minimum over sampled headings to compare acceleration ceilings. A negative uphill value means the model cannot hold that grade in every heading. The reported required μ is the friction-only minimum. The reported acceleration ceiling also applies any supplied torque cap. [Calculation](../../tools/traction_check.py) · [Mass and pose inputs](analysis.json)
