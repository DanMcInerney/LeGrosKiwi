# LeGrosKiwi-24M: software plan

What runs the robot, what already exists, what still has to be written, and the limits the host process must enforce. This document owns the software plan and those limits. Dimensions are in [BUILD.md](BUILD.md), wiring in [WIRING.md](WIRING.md), parts in [BOM.md](BOM.md).

**Status, December 2026.** The base has [motor bring-up, wheel kinematics and keyboard-driving scripts](instructions/scripts/README.md) with tests using a simulated motor interface. Whole-robot control, lift firmware and autonomous docking are planned. The Pi 5's load with three cameras still needs to be measured.

## The shape of it

- **On the robot:** a Raspberry Pi 5 runs the LeRobot *host*: it talks to the arm, the wheels, the lift controller, the cameras and the battery monitor, enforces the limits below, and streams observations to the client.
- **Off the robot:** a separate GPU machine runs the LeRobot *client*: teleoperation with the leader arm, recording, training and running policies.
- **Microcontroller:** a Raspberry Pi Pico on USB generates the lift's step pulses and handles its switches, alarm and brake. It also reads the stop button's second contact, the dock's "seated" loop and the motor-bus voltage, and drives the contactor's enable relay and the charge-loop relay ([WIRING.md](WIRING.md)).

This is the pattern LeKiwi and HEI ReBot Lift use.

## Start from HEI ReBot Lift's fork

HEI ReBot Lift's LeRobot fork (https://github.com/lipengdong/hei-rebot-lift, LeRobot 0.6.2, commit `dd2bf18` of 2026-11-03 as read by the review) already has most of what this robot needs:

- the arm, as `rebot_b601_follower` with `motor_family=dm`, through `motorbridge` and the Damiao serial bridge on `/dev/ttyACM*`; the same support is upstream in LeRobot (https://huggingface.co/docs/lerobot/rebot_b601);
- a base of four DM-J4310 wheels, with wheel acceleration limiting (`chassis_max_wheel_accel_rad_s2`);
- a lift class with homing and limits;
- camera handling;
- a host with a 1 s watchdog (`watchdog_timeout_ms = 1000`) and a client;
- a wizard that binds serial ports to fixed names.

**Use it with one arm and its host on the Pi.** HEI's robot has two arms, a lift driven by a fifth DM-J4310 on a 10 mm lead screw, and its own wheel positions; each of those differs here.

## What still has to be written, in order

1. **Lift firmware on the Pico**, and a lift class in the fork to replace HEI's. See [below](#lift-firmware-on-the-pico). YOR publishes a MicroPython lift controller for a Pico, written for a different actuator, that is a starting point: https://build.yourownrobot.ai/6.-pico-lift-controller-setup.md
2. **Integrate the wheel maths into the host.** The [base scripts](instructions/scripts/kinematics.py) implement the four-wheel geometry. Each wheel sits 336 mm from the robot's centre and has a 76 mm radius. Use this mapping in the host and check each motor's sign on the bench. [Chassis geometry](BUILD.md#footprint-24-inches-square)
3. **The host limits** listed below.
4. **Battery monitor reading:** the Victron SmartShunt's VE.Direct text output on the Pi's UART ([WIRING.md](WIRING.md#computer)). State of charge decides when to go and charge.
5. **Docking, teleoperated first,** then **tag-guided**: drive to a staging point about 0.7 m in front of the dock, detect the tag with the rear camera at 1080p (OpenCV or pupil-apriltags), and close three proportional loops: sideways speed from lateral offset, turn rate from yaw, reverse speed from distance. Creep the last 100 to 150 mm. Docked means the "seated" loop reads closed, not that charge current flows. Before leaving, open the charge loop and wait for the charge current to fall ([WIRING.md](WIRING.md#charging-dock)). After three failed attempts, stop and raise an alert.
6. **A second project: localisation and navigation.** Getting to the staging point from elsewhere in the house needs the robot to know where it is. LeRobot has none of this. That is what the phase 2 lidar is for. The approach (a ROS 2 navigation stack or something lighter) is not chosen.

**First docking test.** A geometry check found clearance for up to 40 mm of sideways error over the last 150 mm of a straight approach. Teleoperated trials still need to establish how much yaw the funnel can tolerate and whether the connector seats reliably. Returning to the dock from elsewhere also needs the localisation in item 6.

## Lift firmware on the Pico

What the firmware must do. Numbers here are starting values to tune on the bench.

- **Step generation** at up to 32,000 steps per second (50 mm/s), with acceleration ramps.
- **Homing** at every power-up: down slowly to the bottom switch, set zero, then count steps.
- **Limits:** stop at either limit switch, and at software limits a few millimetres inside them. Switches are wired normally closed, so a broken wire reads as "at the limit".
- **Slow over the last 100 mm** above the bottom of travel, about 10 mm/s, because the 33 mm gap under the shelf brackets is a pinch point ([BUILD.md](BUILD.md#lift-safety)).
- **Alarm:** stop at once and report when the driver raises its following-error alarm. Do not retry automatically.
- **Brake:** release only while the motor is enabled and holding; engage before disabling.
- **Serial protocol** to the host: move to height, stop, report height, switches, alarm and brake state. Also report the stop button's contact, the seated loop and the motor-bus voltage, and accept commands for the enable relay and the charge-loop relay.
- **Start-up check of the stop circuit,** as set out in [WIRING.md](WIRING.md#emergency-stop): bus voltage absent with the enable relay off, then present with it on.
- **Watchdog:** if the host stops talking, stop the lift and drop the enable relay.

## Limits the host enforces

These live in the host process on the Pi, not in a policy, so no trained model or teleoperator can exceed them. They are starting values.

| Limit | Value | Why |
|---|---|---|
| Base speed | 0.3 m/s whenever the lift is above its lowest 100 mm or the arm is extended; 0.6 m/s otherwise | The robot tips at 0.32 g with the lift up, the arm out and 1.5 kg ([BUILD.md](BUILD.md#what-the-checks-cover)), but those are static figures. If a wheel stops dead against a threshold, a crude energy bound (the review's, ignoring losses) says the robot can go over from about 0.68 m/s with the lift up and the arm out, 1.06 m/s with the lift up and the arm stowed, and 1.19 m/s with the lift down and stowed. The motors could drive it at about 1.35 m/s. LeKiwi's fastest teleoperation mode is 0.3 m/s |
| Acceleration and braking | 0.5 m/s² with the lift up; 1.0 m/s² otherwise | Well under the 0.32 g (about 3.1 m/s²) static limit, leaving room for bumps and for rubber rollers gripping harder than expected |
| Command watchdog | Stop the wheels if commands stop arriving; HEI's host uses 1 s, shorter is better | A crashed client or a dropped network link must not leave the robot driving |
| Arm keep-out zones | The lift stage behind the arm; the camera post on the shelf's rear left, about 140 mm from the arm's axis; the stop button and drag chain beside the stage on the right | The arm can reach all three ([BUILD.md](BUILD.md#layout)) |
| Park before releasing torque | Move the arm to a low folded pose, turned 90° so it clears the stage, before torque is released: on shutdown, and on a host crash where possible | The arm has no brakes and falls when torque goes. LeRobot's default is `disable_torque_on_disconnect = True`, which drops it. **Check** what the Damiao motors do when CAN commands stop |
| Motor temperatures | Stop and alert above a threshold for each motor | Needed before any unattended running. Damiao's feedback includes temperature (**check** the manual); thresholds are not chosen |
| Lift | Speed and the slow zone as in [Lift firmware](#lift-firmware-on-the-pico) | Pinch point under the shelf |

**Voltage headroom** depends on these caps: braking energy grows with the square of speed. With 28.0 V charging and the caps above, measure the motor bus while braking on the bench, as described in [WIRING.md](WIRING.md#voltage-headroom).

**Known limits the software cannot fix:** one wheel can lift on an uneven floor; the wheels roll freely with power cut; nothing senses stairs or bumps ([BUILD.md](BUILD.md#known-limits-of-the-chassis)). Do not run unattended in a house with stairs until downward range sensors are fitted and read by the host.

## Recording

Camera names and settings for policies are in [BUILD.md](BUILD.md#recording-for-policies): `front` and `wrist` at 640 × 480, 30 frames a second, MJPEG; the rear camera is for docking only.

## Not checked

- The integrated host, lift and docking sequence still need hardware tests.
- The Pi 5's CPU and USB load with three cameras and two motor buses.
- Whether HEI's fork runs as described with one arm; the review read its source but did not run it.
- What the Damiao motors do on a CAN timeout.
- VE.Direct parsing on the Pi.

## Sources

- HEI ReBot Lift: https://github.com/lipengdong/hei-rebot-lift
- LeRobot reBot B601 documentation: https://huggingface.co/docs/lerobot/rebot_b601
- LeKiwi in LeRobot (speed modes 0.1, 0.2 and 0.3 m/s): https://huggingface.co/docs/lerobot/lekiwi
- LeKiwi robot code: https://github.com/huggingface/lerobot/blob/main/src/lerobot/robots/lekiwi/lekiwi.py
- motorbridge: https://github.com/motorbridge/motorbridge
- YOR Pico lift controller: https://build.yourownrobot.ai/6.-pico-lift-controller-setup.md
- Arm drops when torque is released: https://github.com/Seeed-Projects/reBot-DevArm/issues/91
- Nori (temperature supervision for unattended running): https://arxiv.org/html/2605.16537v2
- Marker docking accuracy: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12196723/
- Energy bound and docking clearance: independent review of 2026-11-24 (`run_hand_calcs.txt`, `run_dock_approach_clearance.txt`, kept outside this repository)
