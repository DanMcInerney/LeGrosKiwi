# LeGrosKiwi-24M wiring plan

For the 24 V build: B601-DM arm, four DM-J4310 wheel motors, ball-screw lift with a brake stepper, Raspberry Pi 5, and the charging dock. See [BUILD.md](BUILD.md) for the mechanical side.

Status: a plan drawn from manuals and datasheets on 2026-11-24. Nothing has been wired or powered. Items marked **check** are things the documents do not settle; confirm them on the real part with a meter before applying power.

## Power, in one picture

```mermaid
flowchart LR
  BAT["Battery<br/>24 V 50 Ah LiFePO4<br/>29.2 V full"] --> F0["Main fuse 40 A"]
  F0 --> NB(("battery<br/>node"))
  NB --> SW["Main switch"]
  SW --> NA(("switched<br/>node"))

  NA --> FL["Fuse 5 A"] --> REG["5 V regulator"] --> PI["Raspberry Pi 5<br/>+ powered USB hub"]
  FL --> ES["E-stop button<br/>(normally closed)"] --> KC["E-stop relay coil"]

  NA --> K["E-stop relay<br/>contact, 40 A"] --> FB["Fuse block<br/>(motor power)"]
  FB -->|20 A| PDM["Seeed power<br/>discharge module"] --> ARM["Arm<br/>7 motors"]
  FB -->|20 A| WH["4 wheel motors"]
  FB -->|10 A| DRV["Stepper driver"] --> LM["Lift motor"]
  FB -->|10 A, shared| BR["Brake relay"] --> BK["Lift brake"]

  DOCK["Dock charger<br/>29.2 V 13.5 A"] -. connector .-> CF["Fuse 20 A"] --> ID["Ideal diode"] --> NB
```

Three things this layout does on purpose:

- **The e-stop cuts motor power only.** The Pi and its regulator stay on, so the robot can still report what happened.
- **The lift brake is fed from motor power.** Hitting the e-stop, or losing the battery, drops the brake's supply and the brake clamps. The lift stays where it is.
- **The charger connects on the battery side of the main switch.** The robot charges on the dock with the switch off.

**The arm has no brakes.** When the e-stop opens, the arm goes limp and falls under its own weight (Seeed issue 91 reports exactly this). Keep hands and breakables out from under it, and park the arm low before any planned power-down.

## Fuses and wire

| Run | Fuse | Wire | Why this size |
|---|---|---|---|
| Battery to main switch | 40 A, within 150 mm of the battery's positive terminal | 8 AWG | Sum of the branches; under the battery BMS's 50 A continuous limit |
| Arm | 20 A | 14 AWG | Arm is rated 24 V 10 A; Seeed ships a 15 A supply |
| Wheel motors | 20 A | 14 AWG | Four motors at 2.5 A rated, about 7.5 A peak each |
| Lift driver and brake | 10 A | 16 AWG | 5 A motor; brake draws about 0.2 A |
| Logic (regulator, e-stop coil) | 5 A | 18 AWG | Regulator draws about 1.5 A at 24 V |
| Charge input | 20 A | 12 AWG up to the connector's crimp, 10 AWG at the crimp | 13.5 A continuous; the connector's contacts take 10 or 8 AWG only |

These sizes are my calculation from the published currents, not a manufacturer's table.

The Blue Sea 5025 fuse block and ATO/ATC blade fuses are rated 32 V DC. The battery reaches 29.2 V, so they are inside their rating with 2.8 V to spare. The Blue Sea 6006 switch is rated 48 V DC.

## E-stop

1. The e-stop button's normally closed contact sits in series with the relay coil, fed from the 5 A logic fuse.
2. The relay's contact carries all motor power from the switched node to the fuse block.
3. Fit a flyback diode (1N4007) across the coil.

The base parts list has a 40 A relay. **Check** that the one you buy has a 24 V coil and contacts rated for at least 30 V DC; many automotive relays are 12 V coil, 14 V contacts.

Seeed's "power discharge module" (the $59.90 item sold as the arm's protection and emergency-stop module) goes in the arm's branch. It soaks up energy the arm's motors push back onto the bus. Seeed does not document what its red button does to the bus, so the relay above is the e-stop this plan relies on.

## Motors on CAN

Use **two USB-CAN adapters**, one per chain. The software expects one Damiao adapter per arm, and HEI ReBot Lift (the closest existing robot) gives each of its arms, its wheels and its lift their own adapter.

| Chain | Adapter | Motors | CAN IDs | Master IDs |
|---|---|---|---|---|
| Arm | The Damiao USB-CAN board that comes with the arm | 3× DM-J4340P, 4× DM-J4310 | 0x01 to 0x07 (as shipped) | 0x11 to 0x17 |
| Wheels | A second Damiao USB-CAN board | 4× DM-J4310 | 0x01 to 0x04 | 0x11 to 0x14 |

- **Cabling.** Each motor has two XT30(2+2) sockets carrying power and CAN together. Chain the motors socket to socket with ready-made XT30(2+2) cables. Each chain starts at a "signal-power separation board", which splits the cable into a power input and a 2-pin CAN lead for the adapter. The arm comes with one; **buy a second for the wheels.**
- **Do not make your own XT30(2+2) cables** unless you have checked the pin order on a motor. Damiao shows it only as a picture, and Seeed warns that at least one of its own boards has CAN high and low swapped relative to the motors.
- **Bit rate** is 1 Mbit/s. Do not raise it: above 1 Mbit/s the motors switch to CAN-FD and stop answering an ordinary adapter.
- **Setting IDs.** Use Damiao's DM_Tools (Windows) through each motor's 3-pin debug port, one motor at a time. Seeed warns that the "Set" button beside the CAN ID field writes the same ID to every motor on the bus. Never set a master ID of 0x00.
- **Termination. Check:** no Damiao or Seeed document says whether the motors or the adapter include the 120 Ω terminator. Measure between CAN high and low with power off; a healthy bus reads about 60 Ω.
- **Adapters appear as serial ports** (`/dev/ttyACM*`), not as `can0`. Give each a fixed name with a udev rule so the arm and the wheels cannot swap.
- **Never plug or unplug motor cables with power on.**

## Lift

Stepper: StepperOnline 23HS30-5004D-E1000-B280 (5 A, encoder, 24 V brake). Driver: CL57T-V41. Controller: a Raspberry Pi Pico on USB to the Pi 5.

| From | To | Note |
|---|---|---|
| Fuse block, 10 A | Driver +Vdc, GND | Driver accepts 18 to 50 V |
| Motor plug pins 1, 2, 3, 4 | Driver A+, A−, B+, B− | |
| Encoder plug pins 1, 13, 11, 12 | Driver EA+, EA−, EB+, EB− | |
| Encoder plug pins 2, 3 | Driver VCC, EGND | |
| Pico step, direction, enable pins | 74AHCT125 buffer at 5 V, then driver PUL+, DIR+, ENA+ | Driver's signal switch set to **5 V**. PUL−, DIR−, ENA− to Pico ground. |
| Driver BRK and COM− | Coil of a small 24 V relay | BRK can sink only 100 mA; the brake needs about 190 mA |
| Relay contact | 24 V to the brake's red lead; black lead to ground | Flyback diode across the brake and across the relay coil |
| Driver ALM | Pico input | Through a divider if the output is pulled to 5 V |
| 2 limit switches, top and bottom | Pico inputs with pull-ups | Wire them normally closed, so a broken wire reads as "at the limit" |

Driver settings:
- **Current:** rotary switch S1 on A to F (7.0 A peak, 5 A RMS).
- **Steps:** 3200 per turn (SW1 off, SW2 off, SW3 on, SW4 on). The screw moves 5 mm per turn, so one step is 1.6 µm and 50 mm/s is 32,000 steps per second.
- **Closed loop:** SW6 off. **Pulse and direction mode:** SW7 off.

**Check before power:**
- The terminal names and switch table come from the driver's label and a kit manual. The input-level rule (3.3 V is marginal, so buffer to 5 V) comes from the manual of the smaller CL42T driver, because StepperOnline's site blocked the CL57T manual. Compare with the manual in the box.
- With the signal switch on 5 V, never let 24 V reach PUL, DIR or ENA. That destroys the driver's inputs.
- The stage ships with its own plain motor. The brake motor's shaft is 8 mm; the coupling's bore is not published, so you may need a new coupling.

On every power-up the lift homes: drive down slowly to the bottom switch, set zero, then count steps. The encoder lets the driver detect a stall, but it does not remember position across a power cycle.

## Computer

- **Power.** The Pololu D36V50F5 regulator feeds 5 V to the Pi 5's header: pins 2 and 4 for 5 V, pin 6 for ground, with short 18 AWG leads. The Pi cannot negotiate with a plain 5 V rail, so tell it the supply is good for 5 A: set `PSU_MAX_CURRENT=5000` in the bootloader configuration and `usb_max_current_enable=1` in `config.txt`.
- **Known weak point.** The regulator's output is 5.0 V ±4%, and the Pi 5 wants 5.1 V. If the Pi logs under-voltage warnings, shorten the leads first. I found no ready-made 24 V to 5.1 V 5 A USB-C supply.
- **Powering by the header bypasses the Pi's own input protection.** A wiring mistake here kills the Pi.
- **USB.** The Pi has four ports and this robot has eight devices: three cameras, two CAN adapters, the Pico, the lidar, and a hub. Cameras need the bandwidth, so they get the Pi's own ports:
  - The Pi 5 has two USB controllers, each serving one blue port and one black port, paired diagonally. Put two cameras on one controller and the third camera on the other. Check the layout with `lsusb -t`.
  - Put a powered hub, fed from the 5 V rail, on the fourth port. The CAN adapters, the Pico and the lidar go on the hub; they are slow serial devices.
  - Set every camera to MJPEG at 640 × 480, 30 frames a second. Uncompressed video from two cameras will not fit on one controller, and the error looks like "no space left on device".
  - This arrangement is from Raspberry Pi forum reports and Seeed's advice not to share a hub between cameras. I found no measured figures for four cameras on a Pi 5.

## Charging dock

The connector is TE's blind-mating pair. **The robot carries the receptacle, 2399991-1. The dock carries the floating plug, 2399992-1.** Each has 2 power contacts (40 A) and 8 small signal contacts (0.5 A). The power contacts are bought separately: sockets 2390328-1 for the robot, pins 2390329-1 for the dock.

```mermaid
flowchart LR
  subgraph Dock
    CH["Mean Well NPB-450-24"] -->|V+ and V-| P["Plug 2399992-1<br/>power pins"]
    CH -->|"control pins 7 and 8"| PS["Plug signal pins 1 and 2"]
  end
  subgraph Robot
    R["Receptacle 2399991-1<br/>power sockets"] --> CF["Fuse 20 A"] --> ID["Ideal diode"] --> B["Battery node"]
    RS["Receptacle signal pins 1 and 2"] --- J["Wire link"]
  end
  P -. mates .-> R
  PS -. mates .-> RS
```

How it stays safe:

1. **The dock's contacts are dead until the robot is seated.** The charger only runs while its control pins 7 (remote on-off) and 8 (+12 V auxiliary) are joined. It ships with a jumper across them. Remove the jumper and run the two pins to two of the plug's signal pins. On the robot, link the two matching signal pins with a wire. The loop closes only when the connector is mated.
2. **The robot's contacts are never live.** The ideal diode lets current flow from the dock into the battery and blocks it the other way, so a coin across the robot's contacts does nothing.
3. **The 20 A fuse** protects the charge lead if the diode fails.

Charger settings: DIP switches 2 and 3 both on select the LiFePO4 curve (29.2 V charge, 28.0 V float). The default is 28.8 V, which undercharges the pack.

**Check:**
- **Charger behaviour with the loop open.** The datasheet says open means "stop". Measure the plug's power pins with the loop open before trusting them to be dead.
- **The ideal diode is not chosen.** It needs to carry 20 A at 30 V or more. Candidates are a Victron Argofet or a board built on the LTC4359 chip; I could not confirm a price or a voltage rating for either. A plain Schottky diode (Vishay VS-60CTQ045) works but makes about 6 W of heat and stops the battery about half a volt short of full.
- **Which way up the connector goes.** TE's drawing gives the tolerance as ±15 mm on one axis and ±10 on the other. Mount it so the ±15 mm axis is sideways.

**Knowing the robot has docked.** The plan is to watch for charge current. The INA228 breakout in the base parts list tops out at 10 A, below the 13.5 A charge current, so it cannot sit in the charge lead. Use a 30 A Hall-effect current sensor module on the charge lead, read by the Pico. The battery's own Bluetooth monitor is a second opinion.

## Voltage headroom

The Damiao motors accept 15 to 32 V. A full battery sits at 29.2 V, leaving 2.8 V. Two things eat into that:

- **Braking pushes energy back onto the bus.** If the battery is full and its BMS has closed the charge path, that energy has nowhere to go and the voltage rises. The discharge module covers the arm; the wheels have nothing equivalent in this plan.
- **Seeed notes the motors check for over-voltage only once, at start-up.** A spike later is not caught by the motor's own protection.

A cheap margin: have the software stop charging at about 95%, and brake gently when the battery is full. If wheel braking still lifts the bus, a second discharge module on the wheel branch is the fix.

## Parts this plan adds to the list

| Part | Why |
|---|---|
| Second XT30(2+2) signal-power separation board | Start of the wheel motor chain |
| 74AHCT125 buffer | Lifts the Pico's 3.3 V signals to 5 V for the stepper driver |
| Small 24 V relay and two 1N4007 diodes | Switches the lift brake |
| Powered USB hub | More devices than the Pi has ports |
| 30 A Hall-effect current sensor module | Detects charging |
| Ideal diode, 20 A or more, 30 V or more | Keeps the robot's charge contacts dead |
| TE power contacts: 2× 2390328-1, 2× 2390329-1, plus signal contacts | Sold separately from the connector housings |
| Inline fuse holders for 40 A, 20 A and 5 A | Main, charge and logic fuses sit outside the fuse block |

## Mistakes that damage hardware

1. CAN high and low, or power, swapped in an XT30(2+2) cable.
2. Plugging or unplugging motor, stepper or driver connectors with power on.
3. The stepper driver's signal switch on 5 V while a 24 V signal is connected.
4. Driving the brake coil straight from the driver's BRK output, or leaving out the flyback diodes.
5. Pressing "Set" in DM_Tools with more than one motor connected.
6. Leaving the charger's DIP switches at the default, or forgetting that removing the pin 7 to 8 jumper turns it off.
7. A wiring slip on the Pi's 5 V header pins.
8. Motor current sharing the Pi's supply wiring. Keep motor power and logic power as separate branches from the switched node.

## Sources

- Damiao DM-J4310-2EC manual: https://f.foxtech.com/manual/DM-J4310-2EC%20V1.1-V1.0.pdf
- Damiao DM-J4340P-2EC manual: https://f.foxtech.com/manual/DM-J4340P-2EC.pdf
- Seeed Damiao guide: https://wiki.seeedstudio.com/damiao_series/
- Seeed B601-DM getting started: https://wiki.seeedstudio.com/rebot_b601_dm_getting_started/
- Seeed B601-DM with LeRobot: https://wiki.seeedstudio.com/rebot_arm_b601_dm_lerobot/
- Seeed arm hardware and parts list: https://github.com/Seeed-Projects/reBot-DevArm/blob/main/hardware/reBot_B601_DM/readme.md
- Arm drops on power loss: https://github.com/Seeed-Projects/reBot-DevArm/issues/91
- HEI ReBot Lift parts list: https://github.com/lipengdong/hei-rebot-lift/blob/main/hardware/HEI_ReBot_Lift_BOM.md
- CL57T kit manual (label and connector pins): https://manuals.plus/asin/B0C693HJTL.pdf
- CL42T V4.1 manual (input levels, brake output): https://forum.linuxcnc.org/media/kunena/attachments/36700/CL42T-V41Manual2.pdf
- Mean Well NPB-450: https://www.meanwell.com/Upload/PDF/NPB-450/NPB-450-SPEC.PDF
- TE charging connector drawings: https://www.te.com/en/products/connectors/pcb-connectors/wire-to-board-connectors/intersection/blind-mating-mobile-charging-connector.html
- Raspberry Pi 5 power: https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
- Pololu D36V50F5: https://www.pololu.com/product/4091
- Vishay VS-60CTQ045: https://www.vishay.com/docs/96279/vs-60ctq035_040_045-m3.pdf
