# Mobile base assembly

The base uses a **24 in long × 22 in wide** fresh plywood deck, four Nexus 152 mm wheels and four Damiao DM-J4310 drives at 45°. Use the rectangular deck file for drilling and the staged manual for assembly. [Build dimensions and CAD](BUILD.md#layout) · [Build manual](instructions/index.html) · [Bill of materials and inventory](BOM.md)

| Stage | What to build and verify |
|---|---|
| [1 · Motor on the bench](instructions/stage-01-one-motor/index.html) | Use the nominal 24 V bench supply. Identify one motor and confirm controlled motion and shutdown. |
| [2 · One wheel module](instructions/stage-02-one-wheel/index.html) | Prove one printed pod, bearing, hub and wheel fit. Check screw depth, runout, clear rotation and plug access. |
| [3 · Four modules](instructions/stage-03-four-wheels/index.html) | Build the remaining modules and check their CAN IDs and rotation directions individually. |
| [4 · Deck and first drive](instructions/stage-04-deck-and-first-drive/index.html) | Trim the panel to 609.6 × 558.8 mm and use the rectangular pod pattern. Route and secure the wheel links. Perform the staged bench-powered checks. |
| [5 · Stationary battery distribution](instructions/stage-05-battery-power/index.html) | Fit the insulated battery and runners, restraints, main fuse, disconnect and shunt. Check the supported pack above the wheel fasteners with the strap tensioned. Keep the wheel circuit disconnected. |

For battery-powered travel, qualify the regulated wheel supply and its braking-energy sink across the pack's operating range. The pack can reach 29.2 V and the drive maximum is 28 V. The final DC power contacts, monitored manual reset and independent physical start need tests under fault and power recovery. Higher stages also cover the computer, dock, lift and arm. Their costs are planning estimates and their hardware has separate inventory status. [Chassis and motor qualification](docs/footprint/chassis.md) · [Wiring and stop sequence](WIRING.md) · [Later-stage purchases](BOM.md)

The bench drive program defaults to 0.1 m/s and caps translation at 0.3 m/s. Measure the assembled machine's stopping distance with the arm low and folded before setting a floor speed. [Bench software](instructions/scripts/README.md) · [Operating limits](SOFTWARE.md#limits-the-host-enforces)

The November base estimate documented the original shopping and packaging choices. [Archived estimate of 24 November](https://github.com/DanMcInerney/LeGrosKiwi/blob/e553dd7fafa49ec41d143f497e5b478e08f8c62e/BASE.md)
