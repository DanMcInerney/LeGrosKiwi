# LeGrosKiwi-24M

A home-built mobile manipulator: one Seeed reBot B601-DM arm on a vertical ball-screw lift, on a 24 in square plywood deck with four omni wheels, with a charging dock it backs onto. It runs Hugging Face LeRobot, with a Raspberry Pi 5 on the robot and heavy compute on a separate GPU machine. It is meant to be cheap, built from off-the-shelf parts, and buildable by one hobbyist.

![The finished robot from the front right: deck, four wheel modules, battery, lift, arm on its shelf, and the cables](docs/img/final_front.png)

## The finished robot

Drawn by `uv run python tools/guide/robot.py`, which needs `vendor/` for the arm's meshes.

| | |
|---|---|
| ![From the rear left](docs/img/final_rear.png) | ![The deck from above, shelf and arm left out, every part labelled](docs/img/final_wiring.png) |
| From the rear left: battery, dock connector, rear camera, stop button. | The deck from above with the shelf and arm left out. The front is on the left. |

![The base from below: the wheel motors' cable chain](docs/img/final_under.png)

What is exact in these pictures and what is not:

- **Exact:** the deck, wheel modules, lift, shelf, struts, battery, dock connector, lidar and cameras are placed by the same numbers as `cad/build.py`. The arm is Seeed's own mesh, posed from Seeed's joint layout.
- **About right:** the electronics are plain boxes of roughly the right size, placed as [WIRING.md](WIRING.md#where-things-go) says.
- **Not designed yet:** the cables show what connects to what. Their exact routes, the cable hole through the deck, and the positions of the parts from stages 6 to 12 are not settled.

## Status

2026-11-25: designed in CAD and checked in simulation. The parts for stages 1 to 3 of the [build manual](instructions/) are bought or ordered; [BOM.md](BOM.md) has each part's status. **Nothing has been printed, wired or run.** Fifteen vendor dimensions are still assumed ([BUILD.md](BUILD.md)). The manual covers stages 1 to 5; stages 6 to 12 are not written.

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
