# LeGrosKiwi

Put a screwdriver on a workbench three feet off the ground. Now knock it onto the floor. It's the same screwdriver, but a robot that can pick it up in one place may have no way to reach it in the other. I want a robot that can put it back on the bench, drive home, and plug itself in.

LeGrosKiwi is my next build after LeKiwi. LeKiwi is a lovely first robot because you can drive sideways up to something, look through a wrist camera, and try a grasp yourself. You also learn exactly where the little arm runs out of strength and reach. Driving closer helps until the wheels touch the workbench. Then you need a different robot. [The original LeKiwi by SIGRobotics](https://github.com/SIGRobotics-UIUC/LeKiwi)

**I'm building the base now.** The chassis and wheel modules have CAD files and a staged build manual. The lift and charging dock are still design studies. The arm in the pictures is the planned Seeed Studio reBot B601-DM.

| The base I'm building | Where I want to take it |
| --- | --- |
| ![CAD of the bare plywood deck on four powered omni wheels](instructions/img/base-done.png) | ![Assembly render with the B601 arm on a shelf halfway up the lift, and the battery behind the mast](docs/img/final_front.png) |

*Both views are renders. The one on the right uses [Seeed's arm meshes](https://github.com/Seeed-Projects/reBotArm_control_py/tree/main/urdf). Cable paths and electronics placement are provisional.*

## Start with one wheel

The chassis is a 24-inch square of birch plywood with the corners cut off. A 152 mm omni wheel sits in each cutout at 45 degrees. The four wheels let the base slide along the face of a workbench while keeping the gripper pointed at the work. The battery sits low and behind the lift. Moving the arm out over the front wheels makes that placement matter.

![Exploded wheel assembly, from the omni wheel through the printed hub and bearing to the orange motor mount and motor](instructions/stage-02-one-wheel/img/exploded.png)

The little silver ring in the middle is a bearing. The printed hub runs through it, so the wheel load is shared with the motor's own bearings. The centre of the wheel still sits 33 mm outboard of that ring. That's the part I'd want to inspect after driving over a threshold. It's also why the manual starts with one motor and one wheel module before asking anyone to print the other three. [One-wheel illustrated guide (PDF)](instructions/pdf/02-one-wheel.pdf)

## A bigger arm still needs a lift

Seeed Studio's reBot B601 family is the step up from LeKiwi's SO-101 arm. Seeed rates the **B601-DM** at **1.5 kg payload** with **767 mm reach**. Its **B601-RS** sibling is rated at **2.5 kg** with **755 mm reach**. I chose the 24 V DM for this build. The 48 V RS has its own design study. [Seeed's specifications](https://wiki.seeedstudio.com/robotics/rebot_physical_ai_course_chapter_2/) · [DM and RS layout comparison](DESIGNS.md)

The catch is the shoulder. In the arm model it can't pitch below horizontal. To get the gripper down to the screwdriver, the upper arm has to reach *out* before the elbow can bend *down*. Mount the arm low enough to do that and a tabletop gets in the way of a grasp from above.

| Floor pick | Workbench pick |
| --- | --- |
| ![Simulation with the arm shelf lowered and the gripper reaching down in front of the wheels](docs/img/design_C_floor.png) | ![Simulation with the shelf raised and the gripper reaching over a counter](docs/img/design_C_counter.png) |

The proposed ball-screw lift moves the arm mount from 300 to 900 mm above the floor. With a 0.5 kg load and the gripper pointing down, the model predicts a sustained hold 195 mm ahead of the deck at floor level, or 287 mm into a 914 mm counter with the lift up. Those numbers are a better guide to where I'd park than the reach on the arm's box. The open mechanical question is how far the lift carriage flexes with a loaded arm sticking out sideways. [Reach calculations, assumptions and bench checks](BUILD.md#what-the-checks-cover)

## The job after the job is charging

If I have to find the robot and plug it in after every session, its next job starts whenever I remember to charge it. That's why the dock already gets space on the deck while the base is still on the bench.

The first design has the robot reverse toward a marker it can see with its rear camera. Two pieces of wood form a funnel. They catch a guide under the back of the chassis and line the connectors up for the last few centimetres. A separate pair of contacts tells the controller the plug is seated, even when a full battery draws almost no current. The first test will be to steer it into the dock by remote and see where it catches. [Dock geometry](BUILD.md#layout) · [Charging circuit](WIRING.md#charging-dock)

<p align="center"><img src="docs/img/design_C_docked.png" width="570" alt="Docking simulation showing the robot backed up to a wall station, with its rear wheels straddling the dock"></p>

There's another version I'd like to try. Leave a **low-voltage charging plug** in a cradle at the station, put a socket where the robot can reach it on its own chassis, and give the plug a handle the gripper can hold. The base would only have to park within arm's reach. Could the arm pick up the plug, seat it, and return it to the cradle before driving away? That idea is still a sketch. It would give the arm useful work to do even on a day when nobody drops a screwdriver.

## On the bench

- **Build along.** Start with the [manual overview (PDF)](instructions/pdf/00-overview.pdf). Five illustrated stages cover one motor, one wheel, four wheels, the deck and first drive, and battery power. After cloning, open [the HTML manual](instructions/index.html) locally to use it offline.
- **Inspect a part.** Open the [STEP assembly](cad/out/step/assembly.step) in a CAD viewer or rotate the [wheel pod STL](cad/out/print/wheel_pod.stl) on GitHub. The [CAD report](cad/out/report.txt) lists the fifteen vendor dimensions that still need a measurement before making the affected parts.
- **Price or change the build.** The [parts list](BOM.md) groups purchases by stage. The [CAD parameters](cad/params.py) control the geometry, and the [rebuild instructions](BUILD.md#rebuilding-everything) reproduce the exports.
- **Try the software.** The [base scripts](instructions/scripts/README.md) cover wheel bring-up and keyboard driving, with tests against simulated motor responses. The [software plan](SOFTWARE.md) covers the later LeRobot integration, lift control and autonomous docking.

Original LeGrosKiwi hardware is licensed under CERN-OHL-P-2.0, code under MIT, and documentation under CC BY 4.0. [License scope and third-party credits](LICENSE)
