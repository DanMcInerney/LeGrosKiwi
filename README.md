# LeGrosKiwi

Drop a screwdriver off a workbench. I want a robot that can pick it up, put it back, and go charge itself. That last part is how it gets a second job tomorrow.

![LeGrosKiwi with the arm tucked, beside a plan of the 610 × 559 mm robot. The old zero-joint pose put the fingertips 161 mm past the front of the same deck.](docs/story/parked-layout.jpg)

LeKiwi can teach you to drive sideways up to a bench and look through a gripper. The harder question is what you can lift once the wheels touch the bench and the tool is still out of reach. **LeGrosKiwi is my next build after LeKiwi.** It puts Seeed Studio’s B601-DM on a side lift over a **24-inch-long, 22-inch-wide** base. I’m building the chassis now. The lift and dock are still in CAD. [Original LeKiwi](https://github.com/SIGRobotics-UIUC/LeKiwi) · [Open the tucked robot in FreeCAD](cad/out/24x22/robot-parked.FCStd)

## One wheel before four

[![Exploded CAD animation of the omni wheel, hub, support bearing, printed pod and Damiao drive](docs/story/wheel.gif)](docs/story/wheel.mp4)

The little silver ring is a 6907 bearing. The printed hub runs through it. The Nexus wheel is **38.4 mm across the rollers** and **28 mm across the hub**. That difference puts each wheel center 5.2 mm closer to the chassis than my first model assumed. I’m printing one pod first. If a screw rubs or the hub creeps through the bearing, I’d like to find out before printing the other three. [Wheel film](docs/story/wheel.mp4) · [One-wheel workshop guide](instructions/pdf/02-one-wheel.pdf) · [Nexus wheel drawing and product](https://www.nexusrobot.com/product/6-inch152mm-double-aluminium-omni-wheel-basic-14085.html) · [Deck drawing](docs/deck_drilling.png)

## The wheel that almost left the floor

[![Exploded view of the compact chassis showing how the battery and stacked electronics fit around the lift](docs/story/packing.gif)](docs/story/packing.mp4)

I tried a 22-inch square. The mast had to move forward, and the gripper took back almost every millimeter I’d cut off the plywood. With every joint at zero, the robot was still **770 mm long**. Fully extend the raised arm with a test weight and the rear-left wheel could even lose contact while parked. I kept the longer wheelbase.

![Wheel-load chart comparing eight deck sizes. With the raised arm at full extension, the selected 24 × 22 build retains 32.1 N on its lightest wheel while stationary and 7.5 N during a nominal 0.5 m/s² stop.](docs/footprint/wheel-loads.png)

*Modeled at 900 mm lift with a 1.5 kg full-extension stress load. Under uneven preload and unfavorable roller contact, every layout can unload a wheel during the stop. My next test needs four scales.* [Packing film](docs/story/packing.mp4) · [Wheel loads](docs/footprint/balance.md) · [Mass distribution](docs/footprint/mass-distribution.png)

## The elbow needs somewhere to park

[![CAD animation of the B601-DM arm, its bridge and the side-mounted screw and linear guides](docs/story/lift.gif)](docs/story/lift.mp4)

Fold the Seeed arm with its gripper pointing forward. The first link sticks **273 mm behind its base**, right where I first put the mast. With the screw and guides off to the right, a bridge can lift the shoulder from **300 to 900 mm**.

Seeed quotes **767 mm reach with the gripper** and **1.5 kg payload with it removed**, and recommends working at 70% reach. My favorite half-kilo pickup in the simulation starts **62 mm closer** to the bench. A different wrist angle at the same height brings the shoulder below its 9 N·m continuous rating. [Lift film](docs/story/lift.mp4) · [Joint loads and poses](docs/footprint/arm.md) · [Seeed’s B601-DM](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html)

## Can it turn from rest?

[![Arm-motion film tracing the two sides of the fold and a checked route into a turning pose, with the wrist camera fitted](docs/story/park.gif)](docs/story/park.mp4)

At joint zero, roughly **30° right** put the upper arm into the overview-camera post. **19° left** put the next link into a steel upright. I moved the overview camera onto the fixed mast. The wrist camera stayed with the fingers.

Tuck the hand inward and it fits **inside the deck outline**. The turning circle drops from **934 to 806 mm**. Now a little clip on the cable chain traces the widest arc. At low lift, the tuck leaves room to turn right. A left turn still catches the upright at about 20°.

I’d stop the wheels, take the tucked arm to either lift endpoint, then unfold straight ahead. This gives the empty arm **150° of modeled turn each way**. Partway up the lift, the same turn can hit the motor support plate. I’d command ±140° at the endpoints, return to center, then tuck before moving the lift. The tightest gap in the tuck is **4.6 mm** between link 4 and the wrist-camera mount. The real loom and a support for the unbraked arm are the next bench checks. [Parking film](docs/story/park.mp4) · [Joint angles, clearances and route](docs/footprint/motion.md)

![Side view of the Gemini 305 wrist camera in Seeed’s printed mount on the gripper. The lens is 150 mm from the pinch point, which sits 15.2 degrees off the nominal optical axis.](docs/footprint/wrist-view.png)

Turning the wrist toward a tool and picking it up are different motions. At the low lift setting, all six sideways and diagonal floor approaches I tried hit the robot. My starting rule is to turn the wheels toward a floor pickup, then reach forward. There the hand hid most of a 50 mm block from the overview camera. The wrist camera still saw **seven of nine points on its top face**. [Camera placement and sightlines](docs/footprint/cameras.md)

## The last six inches to the charger

[![Rear docking animation showing the tapered wooden guides, the under-deck keel and the connector mounting faces](docs/story/dock.gif)](docs/story/dock.mp4)

Could the robot pick up its own charging plug? The arm reaches the cradle and the socket. The catch is *unplugging* it. A 26 N pull on a 250 g handle asks the elbow for **13 N·m**. Its continuous rating is 9.

The first dock gets two wooden guides. Back in, let the guides catch the keel, then let a floating connector take up the last few millimeters. Confirm it’s seated before charging. I can test the fit with an **$8.99 unpowered lead**. The Anderson interface and pilots total **$81.44** before charger and controls. The film shows the TE reference mount. The Anderson adapter is still to be made. [Dock film](docs/story/dock.mp4) · [Connector basket and force study](docs/footprint/docking.md)

## On the bench

The ordered wheel drives can run from the **24 V bench supply**. The planned battery reaches **29.2 V**, above their **28 V maximum**. The mobile wheel circuit still needs voltage regulation and a way to absorb braking energy. The manual covers the powered bench work and a stationary battery test with the wheels disconnected. [Wiring review](WIRING.md) · [Illustrated build manual](instructions/index.html) · [Printable overview](instructions/pdf/00-overview.pdf)

[Offline article and films](README.html) · [Bill of materials](BOM.md) · [Build drawings](BUILD.md) · [Raised FreeCAD assembly](cad/out/24x22/robot-raised.FCStd) · [Designs and alternatives](DESIGNS.md) · [Drive software](instructions/scripts/README.md)

Original hardware is CERN-OHL-P-2.0, code is MIT, and documentation is CC BY 4.0. [Licenses and CAD credits](LICENSE)
