# LeGrosKiwi-24M

A home-built mobile manipulator: one Seeed reBot B601-DM arm on a vertical ball-screw lift, on a 24 in square plywood deck with four omni wheels, with a charging dock it backs onto. It runs Hugging Face LeRobot, with a Raspberry Pi 5 on the robot and heavy compute on a separate GPU machine. It is meant to be cheap, built from off-the-shelf parts, and buildable by one hobbyist.

![The robot from the front](docs/img/cad_front.png)

## Status

2026-11-24: designed in CAD and checked in simulation. **Nothing has been bought, printed, wired or run.** Fifteen vendor dimensions are still assumed. The next step is to buy the lift stage, the arm, one wheel motor and one wheel, and measure them ([BUILD.md](BUILD.md#order-of-work)).

## What it must do

- **Reach the floor** in front of the robot, and **work top-down on a 914 mm kitchen counter.** No fixed arm height does both, which is why it has a lift.
- **Move like LeKiwi:** forward, sideways and turning, commanded in base speeds, so LeRobot policies drive it the same way.
- **Charge itself** by backing onto a dock, starting with teleoperated docking.

It does all three in simulation; the reach and balance figures, and what is not checked, are in [BUILD.md](BUILD.md#what-the-checks-cover).

## The documents

Each fact has one owner; the others link to it.

| Document | Current for |
|---|---|
| [BUILD.md](BUILD.md) | Dimensions, layout, printed and cut parts, fasteners, sensors, order of work, assumed dimensions, rebuilding the CAD |
| [BOM.md](BOM.md) | Parts to buy, prices and totals. Generated from [bom.csv](bom.csv) by `uv run python tools/make_bom.py` |
| [WIRING.md](WIRING.md) | Power, emergency stop, fuses and wire, CAN, lift electrics, computer connections, charging |
| [SOFTWARE.md](SOFTWARE.md) | Software plan, and the speed, arm and temperature limits the host must enforce |
| [AMAZON.md](AMAZON.md) | What Amazon had on 2026-11-24, with ratings. A snapshot; [BOM.md](BOM.md) says what to buy |
| [DESIGNS.md](DESIGNS.md) | Record of the earlier comparison that chose this layout. Not current where it differs from the others |

Code: `cad/` holds the parametric CAD (`params.py` for every dimension, `parts.py` for shapes, `build.py` to build and check); `tools/` holds the reach, balance, sensor-view and footprint checks and the BOM generator.
