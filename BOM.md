# LeGrosKiwi bill of materials

Draft v0.1, 2026-11-24. LeGrosKiwi is a 24 V mobile base in the spirit of LeKiwi, sized to carry a Seeed reBot Arm B601-DM. It uses off-the-shelf parts, a plywood deck, and 3D-printed mounts.

## Totals

| Build | Base only | With the arm |
| --- | --- | --- |
| Minimal | $1,504.99 | $3,103.99 |
| Recommended | $2,005.16 | $3,604.16 |

For comparison, a LeKiwi base is about $250. Most of the difference is the wheel motors: $129 each here against about $14 for LeKiwi's hobby servos, which cannot move a robot this heavy.

Price status: **Verified** means the seller's page was read. **Reported** means the price came from a search result or a secondary source. **Estimate** is an allowance. Check every price before ordering.

## Design in brief

| Decision | Choice | Why |
| --- | --- | --- |
| Wheel layout | Four omni wheels in an X, contact points about 500 mm apart | A square footprint resists tipping far better than a three-wheel triangle of the same width. This is HEI ReBot Lift's layout. |
| Wheel motors | Damiao DM-J4310, the motor in the arm's wrist | Same motor family, voltage, and CAN protocol as the arm, which is the LeKiwi principle. Drivers are built in. |
| Wheels | Nexus 152 mm double omni | Mass-produced, rated 40 kg each, available from U.S. sellers. |
| Deck | One 610 mm square of 18 mm birch plywood | $16, stiff, drillable anywhere, and heavy enough to help as ballast. |
| Voltage | 24 V lithium iron phosphate | Inside the arm's 15 to 32 V range with no converter. |
| Arm height | On the deck, or on an optional 350 mm riser | The riser puts the shoulder at about 0.6 to 0.7 m for tables and counters. |
| Software | LeRobot host on a Raspberry Pi 5, client on a PC | The same pattern LeKiwi and HEI ReBot Lift use. |

## Drivetrain

| Part | Qty, minimal | Qty, recommended | Unit | Source | Price status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Damiao DM-J4310-2EC V1.1 motor, 24 V, driver built in | 4 | 4 | $129.00 | Foxtech (store.foxtech.com/damiao) | Verified | Same motor family and CAN protocol as the arm. 3 N·m rated, 7 N·m peak, 120 rpm. |
| Nexus 152 mm double aluminium omni wheel, #14085 | 4 | 4 | $70.40 | OzRobotics; alternative RobotShop RB-Nex-10 at $83.47, in stock | Verified | Rated 40 kg each. 19 mm rubber rollers. |
| Shipping for the wheels (OzRobotics) | 1 | 1 | $22.00 | OzRobotics | Verified | Not needed if bought from RobotShop. |
| Outboard wheel bearing, 6907-2RS (35x55x10) or AndyMark am-2986 | 4 | 4 | $4.00 | AndyMark / bearing supplier | Reported | Takes the wheel load off the motor's output bearing. |
| XT30(2+2) motor cable | 4 | 4 | $3.60 | Foxtech | Verified | Power and CAN in one cable. |
| Wheel mount hardware allowance (axle stubs, flange bolts) | 1 | 1 | $30.00 | Hardware store | Estimate | Printed mounts are counted under filament. |
| Damiao USB-CAN adapter for the wheel bus | 1 | 1 | $23.90 | Foxtech | Verified | The arm ships with its own adapter; wheels get a second bus. |

Subtotal: minimal $903.90, recommended $903.90.

## Chassis

| Part | Qty, minimal | Qty, recommended | Unit | Source | Price status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Birch plywood, 18 mm (3/4 in), 2x2 ft | 1 | 1 | $15.89 | Home Depot 311925829 | Reported | Deck, 610 x 610 mm with corners cut at 45 degrees for the wheels. |
| 2020 aluminium extrusion, 500 mm, 4-pack | — | 1 | $30.99 | Amazon B08CMZ2D8N | Reported | Four posts for a 350 mm arm riser. |
| PETG or ASA filament, per kg | 2.5 | 3 | $18.00 | Bambu or similar | Estimate | See printed parts list. |
| Stainless screw kit, M2 to M5, 1,290 pieces | 1 | 1 | $22.72 | Home Depot 334334772 | Reported |  |
| Brass heat-set insert kit, M3/M4/M5 | 1 | 1 | $23.99 | Walmart | Reported |  |
| 2020 slide-in M5 T-nuts | — | 1 | $22.00 | Amazon | Estimate | For the riser. |

Subtotal: minimal $107.60, recommended $169.59.

## Power

| Part | Qty, minimal | Qty, recommended | Unit | Source | Price status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Battery, minimal: ExpertPower EP2410, 24 V 10 Ah LFP | 1 | — | $94.99 | ExpertPower | Reported | 10 A continuous. Needs motor current limits and 3 to 5 kg of ballast. |
| Battery, recommended: LiTime 24 V 50 Ah Smart LFP with Bluetooth | — | 1 | $349.99 | litime.com | Verified | About 10 kg, which also serves as ballast. 260 x 168 x 211 mm. |
| Charger: ExpertPower EPC245, 28.8 V 5 A | 1 | 1 | $46.99 | ExpertPower | Reported | 28.8 V keeps headroom under the motors' 32 V limit. |
| Main fuse holders and ATC fuse kit, 1 to 40 A | 1 | 1 | $17.99 | eBay 222692967775 | Reported |  |
| Battery switch, Blue Sea 6006 | 1 | 1 | $26.95 | Blue Sea | Reported |  |
| Fuse block, Blue Sea 5025, 6 circuits | — | 1 | $34.99 | Powerwerx | Reported | Branches: wheels 25 A, arm 15 A, Pi converter 3 A. |
| Emergency-stop button, 22 mm latching, generic | 1 | — | $9.49 | Newegg | Reported |  |
| Emergency-stop button, 22 mm latching, Dayton | — | 1 | $17.79 | Zoro | Reported |  |
| Relay, 24 V coil, 40 A, with socket | 1 | 1 | $8.99 | eBay | Reported | Drops wheel power when the stop is pressed. |
| Seeed Circuit Protection and Emergency Stop Switch Module, B601-DM | — | 1 | $59.90 | Seeed SKU 100050746 | Verified | Absorbs the arm's braking energy. |
| XT60H connectors, 5 pairs | 1 | 1 | $8.99 | GetFPV | Reported |  |
| 12 AWG silicone wire, red and black, 10 ft each | 1 | 2 | $14.99 | Amazon | Reported |  |
| 5 V converter for the Pi: Pololu D36V50F5, 5.5 A | 1 | 1 | $39.95 | Pololu | Reported | Cheaper 12 V-class converters cannot take a 29 V battery. |
| Battery monitor: Adafruit INA228 | 1 | 1 | $14.95 | Adafruit | Reported |  |

Subtotal: minimal $284.28, recommended $657.46.

## Compute and cameras

| Part | Qty, minimal | Qty, recommended | Unit | Source | Price status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Raspberry Pi 5, 4 GB | 1 | — | $110.00 | PiShop | Verified | Shown out of stock on 2026-11-24. |
| Raspberry Pi 5, 8 GB | — | 1 | $175.00 | PiShop | Verified | Shown out of stock on 2026-11-24. |
| Raspberry Pi Active Cooler | 1 | 1 | $12.95 | PiShop | Verified |  |
| microSD card, 64 GB A2 | 1 | 1 | $34.95 | SparkFun | Reported |  |
| Front camera: Seeed X10 USB, 1080p | 1 | 1 | $16.31 | RobotShop | Reported |  |
| Wrist camera: Seeed RGB USB, 100 degrees, 720p | 1 | 1 | $30.00 | Seeed | Verified |  |
| Wrist camera mount kit | 1 | 1 | $5.00 | Seeed | Verified |  |

Subtotal: minimal $209.21, recommended $274.21.

## Arm

| Part | Qty, minimal | Qty, recommended | Unit | Source | Price status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Seeed reBot Arm B601-DM, assembled with gripper | 1 | 1 | $1,599.00 | Seeed | Verified | Includes its USB-CAN adapter. Unassembled kit is $1,256. |

Subtotal: minimal $1,599.00, recommended $1,599.00.

## Optional modules

| Module | Part | Qty | Cost | Source | Price status | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| Teleoperation | Seeed Star Arm 102 leader arm | 1 | $200.00 | Seeed | Verified | Needed to record demonstrations by hand. |
| Teleoperation | 12 V 2 A adapter for the leader arm | 1 | $9.90 | Seeed | Verified |  |
| Navigation | RPLIDAR C1 lidar | 1 | $69.00 | DFRobot / RobotShop | Reported |  |
| Navigation | Adafruit BNO085 motion sensor | 1 | $29.50 | Adafruit | Reported |  |
| Self-docking | Mean Well NPB-450-24 charger with remote enable | 1 | $138.00 | Bravo Electro | Reported | Replaces the plug-in charger for a dock. |
| Self-docking | Rosenberger RoPD C003 magnetic connector, wall and robot halves | 1 | $140.75 | DigiKey | Verified | 25 A. A 5 A RS PRO pair is about $50 (estimate). |
| Drivetrain upgrade | Damiao DM-J6006-2EC in place of the DM-J4310, extra cost for four | 1 | $120.00 | Foxtech | Verified | $159 each. More torque margin. |
| Chassis | Rocker pivot hardware for one wheel pair | 1 | $10.00 | Hardware store | Estimate | Keeps four wheels on the floor on rugs. |

## Printed parts

About 2.2 to 3.2 kg of filament in total. Masses are estimates.

| Part | Material | Mass |
| --- | --- | --- |
| Four wheel and motor mounts with bearing bosses | ASA or carbon-fibre nylon near the motors; no PLA | About 480 g |
| Arm adapter ring and reprinted arm base plate | ASA or PETG | About 200 g |
| Riser gussets for the 2020 posts | PETG | About 200 g |
| Battery corner blocks and strap guides | PETG | About 160 g |
| Electronics tray | PETG | About 200 g |
| Emergency-stop and switch panel | PETG | About 80 g |
| Bumpers | TPU or PETG | About 600 g |
| Two camera masts | PETG | About 120 g |
| Lidar and motion-sensor mounts | PETG | About 60 g |
| Cable clips | PETG | About 100 g |

Print settings to start from: 4 to 6 walls, 40 to 50% gyroid infill on load-bearing parts, at least 5 mm plate thickness, brass heat-set inserts. Keep these in metal: the deck fasteners, the wheel axles, the arm's own aluminium base reinforcement, and the battery strap.

## What is borrowed from each robot

| Robot | What LeGrosKiwi takes from it |
| --- | --- |
| LeKiwi | Wheels on the same motor family and bus as the arm; LeRobot host and client; Raspberry Pi 5; two USB cameras; printed mounts. |
| HEI ReBot Lift | Four omni wheels in an X on DM-J4310 motors; a 24 V battery feeding DM arms directly; an outboard bearing per wheel; its four-wheel LeRobot code. |
| XLeRobot | The lesson that hobby-servo bases are too weak and slow at this size. |
| AlohaMini2 | Printing large parts in sections with 4 to 6 walls; keeping pins and rails in metal. |
| YOR and MABEL | A fuse box and an emergency stop as standard; an extrusion riser. |
| OpenAMRobot | Its own stated gaps: fuse above stall current, add a battery disconnect. |

## Software plan

- **Robot class:** a new LeRobot robot that combines LeKiwi's host and client with the `rebot_b601_follower` arm class.
- **Wheel math:** LeKiwi's code builds its matrix from a list of wheel angles. Four angles, plus the new wheel radius (0.076 m) and base radius, gives the X layout.
- **Wheel motors:** the arm's LeRobot support runs on the motorbridge library, which drives the DM-J4310 in velocity mode. LeRobot's own Damiao bus has no velocity command yet.
- **Buses:** the arm on its own USB-CAN adapter, the four wheels on a second one.

## Open questions before building

- **Wheel motor side load.** Damiao publishes no radial load rating for the DM-J4310, which is why each wheel has its own bearing. How HEI fits its bearing is not documented.
- **Motor bolt pattern.** It has to be taken from the motor's CAD model.
- **Four rigid wheels.** One wheel can lift on a rug. A rocker pivot on one wheel pair is the likely fix.
- **Arm mounting.** Seeed publishes no bolt pattern for the arm's base, which is designed to be clamped to a desk. The plan is to reprint its base plate with through-holes.
- **Emergency stop.** The arm has no brakes and drops when power is cut. It is not confirmed whether the Seeed module's button cuts arm power or only signals.
- **Stability.** With contact points 500 mm apart, the estimate needs a base of at least 11.5 kg with the arm on the deck and 12.5 kg on the riser, before the arm. The minimal build is marginal and needs ballast. These figures rest on an estimate of the arm's mass distribution.
- **Thresholds.** Omni rollers cannot climb a 15 mm edge at an angle. Plan on rubber threshold ramps.
- **Voltage headroom.** A full battery is within about 3 V of the motors' 32 V limit, and braking pushes the voltage up.
- **Battery certification.** The makers' claims were not verified for any pack.
- **Raspberry Pi 5 stock.** Both models were out of stock at the seller checked.

## Sources

- [LeKiwi bill of materials](https://github.com/SIGRobotics-UIUC/LeKiwi/blob/main/BOM.md)
- [LeKiwi robot code in LeRobot](https://github.com/huggingface/lerobot/blob/main/src/lerobot/robots/lekiwi/lekiwi.py)
- [HEI ReBot Lift bill of materials](https://github.com/lipengdong/hei-rebot-lift/blob/main/hardware/HEI_ReBot_Lift_BOM.md)
- [MABEL bill of materials](https://github.com/robotmabel/open_mabel/blob/main/hardware/bom/data/core.csv)
- [TidyBot++ bill of materials](https://tidybot2.github.io/docs/bom)
- [AhaRobot parts list](https://aharobot.readthedocs.io/en/latest/get_parts.html)
- [AlohaMini](https://github.com/liyiteng/AlohaMini)
- [Foxtech Damiao motors](https://store.foxtech.com/damiao/)
- [Seeed wiki on Damiao motors](https://wiki.seeedstudio.com/damiao_series/)
- [motorbridge](https://github.com/motorbridge/motorbridge)
- [LeRobot reBot B601 documentation](https://huggingface.co/docs/lerobot/rebot_b601)
- [Seeed reBot arm repository](https://github.com/Seeed-Projects/reBot-DevArm)
