# Cameras for the 24 × 22 robot

Bolt the overview camera to the front-right corner of the **stationary upper lift support plate**. The wrist camera stays beside the gripper. A third camera on the rear connector stand watches the docking tag. The fixed overview sees more of the counter and removes the 436 mm post from the arm’s left side. The rectangular build uses this arrangement at both ends of the 600 mm lift stroke. [Selected CAD](../../cad/out/24x22/) · [Arm poses and paths](motion.json)

![Plan view of the upper support with the two camera fasteners and the off-center lens, next to a vertical section through the field aimed at a floor or counter](camera-mount.png)

## Install the fixed camera

The lens datum is **(186, −205, 1180) mm**, measured from the floor below deck center. Positive X is forward and positive Y is left. The pad aims **22° left of forward and 49° down**. The 32 × 32 mm camera envelope includes an assumed 22 mm board-plus-lens depth. The print has four M2 pilot bosses on a 28 mm square and a rear cable opening. Check the purchased board’s hole pitch, populated rear face, connector exit and lens datum against the print before fitting it. [Bracket and drilled support plate](../../cad/out/24x22/) · [Camera manufacturer](https://www.inno-maker.com/product/u20cam-1080p/)

| Attachment | Dimensions and access |
| --- | --- |
| Fixed support plate | Two Ø5.5 mm holes at (112, −215) and (138, −215) mm. Both pass through 6.35 mm aluminum. The nearer hole’s rim is 9.25 mm from the front edge. |
| Printed bracket | 6 mm foot, approximately 1,133 mm² seated on the support plate. A side rib passes outside the board. The modeled board has 0.30 mm clearance to the standoff faces, accounting for the nominal seating tolerance. |
| Fasteners | Two M5 × 20 socket screws from above, each with a 10 mm OD washer and M5 locking nut under the metal plate. Hold the nuts from below. Fit four M2 screws to retain the board. The STEP models their pilot bosses and uses a single envelope for the purchased camera. |
| Service access | A Ø10 × 75 mm driver clears each bracket screw from above. A Ø14 × 75 mm socket clears all four existing motor standoff nuts by at least 5.1 mm from the new camera and bracket. Ø14 mm approach gauges below the two new fasteners clear neighboring hardware by at least 12.2 mm. |
| Envelope | Fixed hardware spans X = 102 to 203.2, Y = −236.2 to −185.6 and Z = 1122.4 to 1213.8 mm. It clears the nearest motor standoff by 6.05 mm. The motor remains the taller item. |

The fixed support takes the camera load. The arm shelf retains its three original socket holes after removal of the moving socket, post, head and fasteners. The new unit sits 43 mm inside the robot’s right-hand width plane. Its furthest point projects 16 mm outside the diagonal line of the wooden front-right chamfer, above 1.1 m. It stays clear of the rear docking hardware and adds no hole in the chassis deck. The overhanging shelf, arm, tool and cable sweep still matter when turning beside a wall. [Reproducible fit and tool-gauge measurements](cameras.json) · [Rear docking geometry](docking.md)

## What each camera sees

Each count below is the number of **99 visible points** in one scene. For a floor or counter pick, the grid lies 12 mm above the surface, from 50 to 450 mm ahead of the front deck edge and up to 250 mm to either side of center. For driving, the arm is in its low transport pose and the floor grid runs from 300 to 1,500 mm ahead. Each ray must fall within the assumed field and reach the point before hitting the posed robot. [Poses, per-point visibility and narrower-lens check](cameras.json)

| Camera and attachment | Floor | 914 mm counter | Forward floor in transport | First arm part seen looking toward the floor-pick tool point |
| --- | ---: | ---: | ---: | --- |
| Former shelf post, lens height 784 / 1384 mm | 45 | 69 | 99 | Upstream wrist joint housing hides the hand |
| Fixed support, outer corner, selected | **63** | **98** | **99** | Tool wrist visible |
| Same fixed bracket, 118 mm farther inboard | 67 | 93 | 99 | Upper arm hides the hand |
| Wrist Gemini 305 in Seeed's D405/305 mount | 23 | 32 | 0 | Finger visible at closed jaws |

The inboard bracket has a feasible two-hole seat and 2.25 mm minimum gap to a motor standoff. The outer bracket has better service clearance and shows the hand during the floor pickup. For a modeled 50 mm cube directly at that pickup, the outer overview sees only **2 of 9** points on its robot-facing face and **1 of 9** on top. The wrist sees **7 of 9** top points. At the counter, the outer overview sees **9 of 9** on each face and the wrist sees **8 of 9** on top. A grasped object can hide its underside from both cameras. A different approach or jaw opening changes these sightlines. [Object-face samples and exact poses](cameras.json)

![Three rows comparing the moving shelf camera, selected fixed camera and gripper camera across a floor pick, counter pick and forward driving grid](camera-coverage.png)

In the compact transport pose the wrist lens points upward. All 99 forward lane points lie outside its assumed field, while the stationary overview sees all 99. Each comparison uses the production lower or raised chassis, including its wheels and cable carrier, with Seeed’s posed arm visuals and the registered Gemini 305 and wrist mount. The alternative cameras substitute their own supports in that same scene. [Lowered assembly](../../cad/out/24x22/assembly-lowered.step) · [Raised assembly](../../cad/out/24x22/assembly-raised.step) · [STEP fingerprints and ray results](cameras.json)

The overview's optical field uses a 102° × 68° pinhole approximation. InnoMaker publishes a 102° horizontal field for the camera family. The delivered lens, video mode, distortion and usable vertical field require calibration. At a narrower assumed field of 90° × 54°, the fixed outer camera sees **45/99 floor and 93/99 counter points** and still shows the hand at both picks. The wrist uses the Gemini 305's colour field at 640 × 480, **82° × 68° ±3°** in Orbbec's datasheet. That is narrower than the 102° board it replaced, so the wrist now sees 23 rather than 39 floor points and 32 rather than 53 counter points. At the −3° tolerance it sees 23 and 30. The 50 mm cube counts above are unchanged. [Manufacturer specifications](https://www.inno-maker.com/product/u20cam-1080p/) · [Gemini 305 datasheet](https://new-orbbec3d-s3.s3.amazonaws.com/wp-content/uploads/2026/01/06031142/Orbbec_Gemini-305-Datasheet-V1.0_20260105.pdf) · [Reproduce the comparison](../../tools/footprint_cameras.py)

## Keep the wrist view at the jaws

The Orbbec Gemini 305 sits in Seeed’s printed D405/305 mount and moves rigidly with the DM gripper. Two **M3 × 6** screws hold the camera through the mount’s 5 mm back web; the camera’s holes are only 4.8 mm deep. The USB-C port faces the mount’s single side slot, so the camera fits upright only. The mount’s 20.4 mm clamp takes the gripper’s 20.1 mm bracket stack. Seated on the bracket’s top edge, the mount’s clamp holes sit 0.23 mm above the gripper’s. The left colour lens, Orbbec’s optical origin, lies **150.4 mm from the tool center point**, with the tool center **15.2°** off its axis and inside the colour field. That is inside the camera’s 4–100 cm depth range. In the CAD test, the wrist sees the tool center and points 30 and 75 mm beyond it with each jaw open by 10 or 28.5 mm. With the jaws closed, a finger cuts the center ray 2.1 mm before the tool center. The two farther points still have clear lines. Calibrate the installed camera’s pose using visible marks at the jaw tips and just ahead of them. [Seeed’s mount](https://github.com/Seeed-Projects/reBot-DevArm/tree/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts) · [Orbbec camera model](https://github.com/orbbec/OrbbecSDK_ROS2/tree/95549d55840211dd1f3e5d8ccf6e2115b08dbb41/orbbec_description) [Wrist mount registration](wrist.json) · [Ray intersections](wrist-sightlines.json) · [Wrist sightline tool](../../tools/wrist_view.py)

![Gemini 305 in Seeed’s D405/305 mount on the gripper, with dimensioned sightlines at the finger opening](wrist-view.png)

## Route the camera leads

Clip the overview USB lead to the fixed structure. Leave a removable tail behind the pad, take it around the support plate edge, then down the inside face of the outer upright and on to the electronics. A **6 mm diameter, 935 mm long** vertical cable gauge at X = 65, Y = −173 mm, from Z = 180 to 1115 mm, clears the lowered hardware by 2.9 mm at the nearest stop screw. The plate-edge bends, clip thickness, real connector and final run to the hub need a physical fit check. The 1 m supplied lead leaves just 65 mm after that straight section. Measure the full route for an appropriate USB lead before terminating it. Keep it clear of the motor, screw guard, travel stops and emergency-stop access. [Cable gauge](cameras.json) · [Manufacturer’s cable listing](https://github.com/INNO-MAKER/U20CAM-1080P-S1/blob/main/U20CAM-1080P-S1%20UserManual-v1.1.pdf)

The wrist lead crosses the lift in the carrier. The Gemini 305 needs a USB 3 port and at least 0.7 A at 5 V. Its supplied 1 m USB-C lead is too short for the carrier route, and Orbbec asks for a USB-IF certified lead no longer than 3 m. Tighten the plug’s locking screws at the camera and check that the plug fits the mount’s 29 × 12.5 mm side slot. Strain-relieve the cable at the moving end and allow movement at the shoulder, elbow and wrist roll. With the base immobilized and the arm unloaded, check the full lift stroke, the transport-to-ready path, open jaws and cable return. Check a floor target, a counter target and the front driving lane using the actual recording mode before trusting the framed images. The rear docking camera keeps its own fixed lead and calibration to the dock target. [Wiring and carrier details](../../WIRING.md#computer)
