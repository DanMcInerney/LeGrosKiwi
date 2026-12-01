# Test programs for stages 1 to 4

**Untested on real motors.** These programs have been run only against a fake
motor library (`tests/fake/motorbridge`), written from motorbridge's source
code, not from recorded motor behaviour. The first run on real motors is
stage 1, with one motor on the table.

| Program | Stage | What it does |
|---|---|---|
| `spin_one.py` | 1, 2 | Turns one motor slowly one way, stops, turns it the other way |
| `spin_four.py` | 3, 4 | Turns each of motors 1 to 4 alone, both ways, then all four together |
| `drive_base.py` | 4 | Drives the base from the keyboard |
| `kiwi_motors.py` | all | The safety layer every program goes through |
| `kinematics.py` | 4 | Wheel speeds for a wanted base motion |

Stage 4 uses the selected 24 × 22 in deck. Its nominal wheel centres sit at (±233.806, ±208.406) mm about the deck centre, with +x forward and +y left. The Nexus 14085 has 28 mm between the hub mounting faces and 38.4 mm across the rollers. Its centre plane lies 14 mm outboard of the adapter seat. The fixed 45° axles give a nominal yaw lever of 312.69 mm. Measure the assembled geometry on the bench. After the restrained drive checks pass, compare a slow, measured turn on the test floor with the commanded angle to calibrate for roller contact and slip.

Every program takes `--read` (where it makes sense) to read the motors without
moving them, and `--help` for its options.

Use the nominal 24 V bench source for stages 1–4. The proposed battery reaches 29.2 V. The 24 V wheel drives allow 28 V maximum. Stage 5 is a no-load distribution check with the wheel feed isolated. Wheel bench wiring, stop tests and mobile-rail design are covered in the [chassis review](../../docs/footprint/chassis.md).

## Install

The programs use **motorbridge**, the motor library Seeed's reBot arm software
uses (`reBotArm_control_py` lists it as its dependency and calls it directly).
It needs Python 3.10 or newer; these programs need motorbridge 0.6.0 or newer.

Linux:

```
python3 -m venv ~/kiwi-venv
source ~/kiwi-venv/bin/activate
pip install motorbridge
```

Windows (Command Prompt):

```
py -m venv %USERPROFILE%\kiwi-venv
%USERPROFILE%\kiwi-venv\Scripts\activate
pip install motorbridge
```

Run the programs from this folder, with the environment active:

```
python spin_one.py --port /dev/ttyACM0 --id 1 --read
```

The port is the USB-CAN adapter: `/dev/ttyACM0` (or similar) on Linux,
`COM5` (or similar) on Windows. Seeed's guide gives `sudo chmod 666 /dev/ttyACM0`
for permission on Linux. motorbridge's own documentation says Linux is its main
platform; it lists the adapter's serial route (`dm-serial`) as working on
Windows COM ports too.

## Safety settings

All in `kiwi_motors.py` and `drive_base.py`, as constants at the top of the
file. Nothing is read from anywhere else.

| Setting | Value | Meaning |
|---|---|---|
| `MAX_SPIN_RAD_S` | 4.0 rad/s | Hard cap on any wheel, about 38 rpm, 0.30 m/s at the rim. Commands over it are refused |
| `--speed` default (spin programs) | 1.0 rad/s | About 10 rpm |
| `MAX_SPEED_M_S` | 0.3 m/s | Cap for `drive_base.py` (BASE.md's first limit). Default 0.1 m/s |
| `MAX_TURN_RAD_S` | 0.8 rad/s | Turning cap for `drive_base.py`. Default 0.3 rad/s |
| `HOLD_S` | 0.7 s | After the last movement key, the commanded speed starts ramping down at 0.3 m/s². Space starts that ramp immediately. Measure coast and actual stopping distance. |
| `CAN_TIMEOUT_MS` | 200 ms | The motor's own communication-loss protection (below) |
| `WATCHDOG_S` | 0.5 s | The program's own watchdog (below) |
| `FEEDBACK_STALE_S` | 0.5 s | A motor that has not answered for this long stops the program |

Velocity control only: the programs select the motors' velocity mode and send
speeds. They never send positions or torques.

## How the programs stop the motors

- At startup the motion programs require fresh disabled feedback from every drive. They leave recorded faults for diagnosis and read back the 200 ms timeout before enabling. Check the timeout and USB loss on an unloaded restrained module. A fault-free software run alone cannot verify physical stop time.
- On exit, Ctrl-C or an error, the program attempts zero speed, disable and adapter closure. Its normal completion message confirms the disable request was sent. Verify the physical stop before approaching. Use the physical power cut if communication or shutdown fails. The wheels can coast after disable or power loss.
- **Program watchdog:** if the program sends no command for 0.5 s (it has
  hung), a separate thread attempts to disable the motors and ends the program with
  exit code 3.
- **Motor's communication-loss protection:** at start-up each motor's
  timeout register is set to 200 ms. If commands stop arriving for that long,
  for any reason (crashed laptop, pulled USB cable, stop button), the motor
  is expected to exit enabled mode and report fault D, "communication lost", while still powered. motorbridge writes
  this as Damiao register 9 (`TIMEOUT`) in units of 50 µs (Seeed's wiki gives
  the same unit), through `set_can_timeout_ms()`. It is **not** saved in the
  motor's memory, so it is set again every time a program starts.
- **Faults and silence:** a motor that reports a fault, or stops answering
  (as when the stop button cuts its power), ends the program with a message
  naming the motor.

## Setting motor IDs

`motorbridge-cli` comes with motorbridge. Stage 1 explains each step; in
short, with **one motor connected**:

```
motorbridge-cli scan --vendor damiao --transport dm-serial --serial-port /dev/ttyACM0 --model 4310 --start-id 0x01 --end-id 0x10
motorbridge-cli id-set --vendor damiao --transport dm-serial --serial-port /dev/ttyACM0 --model 4310 --motor-id OLD --feedback-id OLDFB --new-motor-id 0x01 --new-feedback-id 0x11 --store 1 --verify 1
```

Wheel motors use IDs 1 to 4 with feedback IDs 0x11 to 0x14 (WIRING.md).

## Tests

From the repository root:

```
uv run python -m unittest discover -s instructions/scripts/tests -v
```

They compile every program, check the wheel geometry against `cad/params.py`,
check the kinematics, and run each program end to end against the fake
library: normal runs, read-only runs, speed caps, Ctrl-C, adapter errors, the
watchdog, motor faults, the stop button (motors going silent), a missing
motor, and keyboard driving through a pipe.
