# LeGrosKiwi

Put a screwdriver on a workbench three feet off the ground. Now knock it onto the floor. It's the same screwdriver, but a robot that can pick it up in one place may have no way to reach it in the other. I want a robot that can put it back on the bench, drive home, and plug itself in.

LeGrosKiwi is my next build after LeKiwi. LeKiwi is a lovely first robot because you can drive sideways up to something, look through a wrist camera, and try a grasp yourself. You also learn exactly where the little arm runs out of strength and reach. Driving closer helps until the wheels touch the workbench. Then you need a different robot. [The original LeKiwi by SIGRobotics](https://github.com/SIGRobotics-UIUC/LeKiwi)

**I'm building the base now.** The chassis and wheel modules have CAD files and a staged build manual. The lift and charging dock are still design studies. The arm in the pictures is the planned Seeed Studio reBot B601-DM.

| The base I'm building | Where I want to take it |
| --- | --- |
| ![CAD of the bare plywood deck on four powered omni wheels](instructions/img/base-done.png) | ![Engineering render of the complete LeGrosKiwi with its B601-DM folded over the side-mounted lift](docs/lift/images/folded-at-dock.png) |

*Both views are renders. The side lift is modeled with the actual Seeed arm geometry. The base is the part being built today.* [Side-lift renders, CAD and shopping list](docs/lift/README.md) · [Seeed arm model](https://github.com/Seeed-Projects/reBotArm_control_py/tree/main/urdf)

Open the [local render gallery](docs/lift/index.html) after downloading the project, or open the complete robot directly in FreeCAD. [Folded robot](cad/out/consumer-lift/robot-folded.FCStd) · [Raised robot](cad/out/consumer-lift/robot-raised.FCStd)

## What two inches of plywood buy you

I wanted to know how much smaller I could make the base. I tried eight layouts, down to a 22-inch square, and put a 1.5 kg test weight at the end of the fully extended arm in the model. The little square still had about 96 mm to its tipping edge. Then I looked at the *individual wheels*. One of them could already be off the floor. A four-wheel robot can lose traction well before it falls over.

The version I’d prototype for a narrow doorway is 24 inches long by 22 inches wide. It gives up two inches of width, carries more weight on its lightest wheel in the modeled stop than the square with its battery on runners, and turns in almost the same circle as the original. A 22-inch square takes more room to turn because its folded gripper sticks farther out from the center. I’d keep the first deck at 24 inches square until I’ve weighed the real hardware. [Eight layouts, wheel loads and the full parts ledger](docs/footprint/README.md) · [Offline engineering reader](docs/footprint/index.html)

## Start with one wheel

The chassis is a 24-inch square of birch plywood with the corners cut off. A 152 mm omni wheel sits in each cutout at 45 degrees. The four wheels let the base slide along the face of a workbench while keeping the gripper pointed at the work. The battery sits low and behind the lift. Moving the arm out over the front wheels makes that placement matter.

If you're at the drill press now, use the wheel-pod pattern for the base and leave the old center-mast holes out of a fresh deck. The side-lift drawing locates its foot, backstays and shifted battery mounts. A deck already drilled for the original design needs a check of the remaining plywood around the new rear bolts. [Side-lift deck STEP](cad/out/consumer-lift/parts/deck.step) · [Existing-deck measurements](docs/lift/structure.md)

![Exploded wheel assembly, from the omni wheel through the printed hub and bearing to the orange motor mount and motor](instructions/stage-02-one-wheel/img/exploded.png)

The little silver ring in the middle is a bearing. The printed hub runs through it, so the wheel load is shared with the motor's own bearings. The centre of the wheel still sits 33 mm outboard of that ring. That's the part I'd want to inspect after driving over a threshold. It's also why the manual starts with one motor and one wheel module before asking anyone to print the other three. [One-wheel illustrated guide (PDF)](instructions/pdf/02-one-wheel.pdf)

## A bigger arm still needs a lift

Seeed Studio's reBot B601 family is the step up from LeKiwi's SO-101 arm. The **B601-DM reaches 767 mm** with the gripper fitted. Seeed quotes **1.5 kg without the gripper** and recommends working at 70% reach. Its B601-RS sibling is rated at 2.5 kg with 755 mm reach. I chose the 24 V DM for this build. The 48 V RS has its own design study. [DM specifications](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html) · [Seeed family comparison](https://wiki.seeedstudio.com/robotics/rebot_physical_ai_course_chapter_2/) · [DM and RS layouts](DESIGNS.md)

The surprise came when I tried to park the arm. Point the gripper forward and fold the shoulder, and the upper arm sticks out **273 mm behind its base**. My first mast ran right through that space. The new design puts a pair of steel guides on the robot’s right and carries the arm on a bridge. The screw and its four bearing blocks can then lift the shoulder from 300 to 900 mm while the arm stays on the centerline.

![CAD render of LeGrosKiwi reaching over a counter with the side lift raised](docs/lift/images/raised-at-counter.png)

The rails and screw cost about $120. The lift around them takes roughly $800 in retail parts before freight or machining. Where does the rest go? Start with the pair of square aluminum tubes that carry the twisting load from the robot’s shoulder back into the deck. Then follow the load all the way to the wheels. The battery gets a second job here. Moving it 60 mm to the left puts weight back onto the wheel most likely to lift during a stop. [Side-lift renders, parts and engineering results](docs/lift/README.md)

![Cutaway of the right-side lift showing the four sliding blocks, ball screw, brake motor and arm bridge](docs/lift/images/lift-cutaway.png)

## The job after the job is charging

If I have to find the robot and plug it in after every session, its next job starts whenever I remember to charge it. That's why the dock already gets space on the deck while the base is still on the bench.

The first design has the robot reverse toward a marker it can see with its rear camera. Two pieces of wood form a funnel. They catch a guide under the back of the chassis and line the connectors up for the last few centimetres. A separate pair of contacts tells the controller the plug is seated, even when a full battery draws almost no current. The first test will be to steer it into the dock by remote and see where it catches. [Dock geometry](BUILD.md#layout) · [Charging circuit](WIRING.md#charging-dock)

<p align="center"><img src="docs/img/design_C_docked.png" width="570" alt="Docking simulation showing the robot backed up to a wall station, with its rear wheels straddling the dock"></p>

There's another version I'd like to try. Leave a **low-voltage charging plug** in a cradle at the station, put a socket where the robot can reach it on its own chassis, and give the plug a handle the gripper can hold. The base would only have to park within arm's reach. Could the arm pick up the plug, seat it, and return it to the cradle before driving away? The cradle and plug handle still need a physical prototype. It would give the arm useful work to do even on a day when nobody drops a screwdriver.

I tried that reach in the model. The arm can make the trip. Pulling a snug plug back out could take more torque than the elbow is rated to hold. For the first prototype, I’d have the base back into a floating connector with the arm folded. The parts for the Anderson power interface and its four pilot contacts total about $81 before the charger and controls. [Dock layouts, hardware prices and the arm experiment](docs/footprint/docking.md)

## On the bench

- **Build along.** Start with the [manual overview (PDF)](instructions/pdf/00-overview.pdf). Five illustrated stages cover one motor, one wheel, four wheels, the deck and first drive, and battery power. After cloning, open [the HTML manual](instructions/index.html) locally to use it offline.
- **Inspect a part.** Open the [side-lift assembly](cad/out/consumer-lift/assembly-low.step) in FreeCAD or rotate the [wheel pod STL](cad/out/print/wheel_pod.stl) on GitHub. The [engineering drawings](docs/lift/README.md) show where the arm, mast and cable carrier sit.
- **Price or change the build.** The [parts list](BOM.md) groups purchases by stage. The [CAD parameters](cad/params.py) control the geometry, and the [rebuild instructions](BUILD.md#rebuilding-everything) reproduce the exports.
- **Try the software.** The [base scripts](instructions/scripts/README.md) cover wheel bring-up and keyboard driving, with tests against simulated motor responses. The [software plan](SOFTWARE.md) covers the later LeRobot integration, lift control and autonomous docking.

Original LeGrosKiwi hardware is licensed under CERN-OHL-P-2.0, code under MIT, and documentation under CC BY 4.0. [License scope and third-party credits](LICENSE)
