# What happens at the arm before the chassis tips?

The DM shoulder is the first problem in a fully horizontal, 1.5 kg pick. With the gripper fitted, the model calls for **29.1 N·m at the shoulder just to hold still**. Seeed specifies 9 N·m rated and 27 N·m peak for that joint. It rates the arm for 1.5 kg **without the gripper** and recommends 70% reach. A larger chassis can protect the wheels from unloading. It cannot reduce the torque required to hold the arm in this pose. [Arm specifications](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html) · [Joint-to-motor assignment](https://github.com/Seeed-Studio/wiki-documents/blob/docusaurus-version/sites/en/docs/Robotics/Robot_Kits/reBot_Arm/B601_DM/reBot_Arm_B601_DM_Getting_Started.md) · [Actuator ratings](https://wiki.seeedstudio.com/damiao_series/)

![CAD elevation of the complete robot with its arm extended, dimension from the yaw axis to the gripper, and gravity torque at the three loaded pitch joints](full-reach.png)

*The image uses the raised 24 × 22 in assembly with its fixed mast overview and registered wrist camera. The body loads include the 68 g Gemini 305 at its envelope centre and 70 g at the printed mount centroid for the mount, screws and lead.* [Rectangular chassis and loads](balance.md)

## The point we loaded

We raised the mount to 900 mm and searched the pinned Seeed model for the greatest horizontal distance from the first joint's vertical axis to the gripper's tool frame. This gives **794.3 mm**, with the tool **1,040.6 mm above the floor**. Seeed's catalogue lists 767 mm with the gripper and 607 mm without it. Use the catalogue figures when comparing arms. Use the model's joint axis and tool frame when reproducing these moments. A payload whose center is another 50 mm out along the arm adds approximately 0.74 N·m at the shoulder at 1.5 kg. [Seeed's DM model](https://github.com/Seeed-Projects/reBot-DevArm/tree/main/Rebot_Arm_description/DM) · [Machine-readable pose and results](arm.json)

| Joint | Motor | Empty gripper and camera, N·m | With 1.5 kg at tool, N·m | Rated / peak, N·m |
| --- | --- | ---: | ---: | ---: |
| 1 · Base yaw | J4340P | 0.00 | 0.00 | 9 / 27 |
| 2 · Shoulder | J4340P | 17.75 | 29.15 | 9 / 27 |
| 3 · Elbow | J4340P | 8.54 | 16.05 | 9 / 27 |
| 4 · Wrist pitch | J4310 | 2.46 | 6.31 | 3 / 7 |
| 5 · Wrist | J4310 | <0.01 | <0.01 | 3 / 7 |
| 6 · Tool roll | J4310 | <0.01 | <0.01 | 3 / 7 |

The table gives torque magnitudes at zero speed on a level floor. MuJoCo calculates robot gravity torque from the link masses and positions. We add the upward force needed to support the payload through the translational Jacobian of the tool. Differentiating gravitational potential energy at each of the six joints independently reproduces the answer within 0.000001 N·m. Joint acceleration, cable forces, a hand pushing on the robot and impact at grasp would change the load. [Reproduce the calculation](../../tools/footprint_arm.py)

For scale, a 1.5 kg object alone creates 8.93 N·m about a horizontal axis 607 mm from its line of gravity, or 6.25 N·m at 70% of that distance. Those lever-arm figures omit the moving links. A flange-only payload rating would require the actual tool mass, center and manufacturer load curve. Seeed's retail data gives a recommended reach fraction and a payload figure for the arm with its gripper removed. [Seeed specifications](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html)

**Can the arm reach the worst load direction?** At the 900 mm mount, the 115 sampled positions from the all-zero fold through forward extension to −45° yaw kept at least 60.23 mm from the chassis. The equivalent sweep at the 300 mm mount kept 59.70 mm. The smallest arm-to-arm gap along these reference paths was only 0.503 mm in the all-zero pose. At full extension and −90° yaw the raised forearm (link 3) enters the fixed chain clip, and the lowered forearm meets the chain itself. Open CASCADE confirmed the raised interference with a vertex inside the clip. A fully extended arm therefore has a smaller usable yaw interval than the ready pose. The all-heading chassis stress calculation also considers loads that could be applied with a surrogate. [Clearance results by height and yaw](arm.json) · [Practical transport park and yaw transfer](motion.md)

**How close is 29.1 to reality?** The simulated arm is 5.079 kg before the 68 g wrist camera and the 70 g mount, screws and lead allowance. Seeed describes the arm as about 4.5 kg. Scaling every arm link uniformly to that figure and preserving the payload and wrist accessories gives **27.23 N·m** at the shoulder. The real distribution could differ from either one. With the heavier wrist camera both estimates are above the 27 N·m peak, and both are about three times rated torque. Peak torque is a short-duration motor specification and supplies no dwell-time rating for a pick. [Arm specification](https://www.seeedstudio.com/reBot-Arm-B601-DM-p-6740.html) · [Motor specifications](https://wiki.seeedstudio.com/damiao_series/)

## What moving closer buys

For a more useful comparison we kept the pickup height and a 0.5 kg point load, and tried closer grasps with the parked chassis. Coordinates use the selected 609.6 × 558.8 mm deck, with its front edge at x = +304.8 mm. Each tool endpoint is at y = +25.4 mm. Counter height is 914 mm. The tool height leaves space for an object between the surface and the grasp.

| Stationary endpoint | Reach beyond front edge | Tool height from floor | Shoulder / elbow / wrist pitch | Smallest modeled clearance to robot or task surfaces |
| --- | ---: | ---: | ---: | ---: |
| Original counter pose | 288 mm | 982 mm | 9.90 / 8.83 / 1.87 N·m | 62 mm |
| Counter, 62 mm closer and steeper approach | 226 mm | 982 mm | 8.45 / 8.37 / 1.30 N·m | 62 mm |
| Original floor pose | 201 mm | 44 mm | 9.79 / 0.25 / 1.88 N·m | 44 mm |
| Floor, 50 mm closer | 151 mm | 44 mm | 8.36 / 1.97 / 1.90 N·m | 35 mm |

The tested off-axis floor approach paths at the 300 mm mount intersect chassis hardware. Face such low targets with the chassis before starting a verified forward approach. [Park, yaw and task paths](motion.md)

A 40 mm lift following the forward 0.5 kg examples stayed within the static motor ratings. The two tested straight loaded return-to-park blends exceeded a continuous rating, so the pickup and carry paths need separate qualification.

The four current endpoints leave 2.46 mm between link 4 and the wrist camera mount. The clearance column measures distance to the chassis or task surface separately. The closer grasps leave modest continuous torque headroom. A loaded motion needs collision-checked approach and retreat, measured joint current and temperature, and enough stopping margin. To validate the chassis at the extreme moment, use secured surrogate masses on a restrained fixture with the same mass and center of gravity. Keep the real arm inside its verified load envelope. [Joint angles, signed torques and closest parts](arm.json) · [Footprint decision](README.md)
