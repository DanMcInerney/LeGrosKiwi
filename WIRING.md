# LeGrosKiwi-24M wiring plan

For the 24 V build: B601-DM arm, four DM-J4310 wheel motors, ball-screw lift with a brake stepper, Raspberry Pi 5, and the charging dock. This document owns the electrical design: power, the emergency stop, fuses and wire, CAN, the lift's electrics, the computer's connections and the dock's charging. Mechanical layout is in [BUILD.md](BUILD.md), parts and prices in [BOM.md](BOM.md), and the limits software enforces in [SOFTWARE.md](SOFTWARE.md).

Status: a plan drawn from manuals and datasheets on 2026-11-24. Nothing has been wired or powered. Items marked **check** are things the documents do not settle; confirm them on the real part with a meter before applying power.

## Power, in one picture

```mermaid
flowchart LR
  BAT["Battery<br/>24 V 50 Ah LiFePO4<br/>28.0 V when charging"] --> F0["Main fuse 40 A"]
  F0 --> NB(("battery<br/>node"))
  NB --> SW["Main switch"]
  SW --> NA(("switched<br/>node"))

  NA --> FL["Fuse 5 A"] --> REG["5 V regulator"] --> PI["Raspberry Pi 5<br/>+ powered USB hub<br/>+ Pico"]
  FL --> ES1["Stop button<br/>contact 1 (NC)"] --> EN["Enable relay<br/>(Pico)"] --> KC["Contactor coil<br/>24 V"]

  NA --> K["Contactor contacts<br/>100 A rated"] --> MB(("motor<br/>bus"))
  MB --> FB["Fuse block"]
  FB -->|15 A| PDM["Seeed discharge<br/>module"] -->|drag chain| SBA["Separation board<br/>on the shelf"] --> ARM["Arm<br/>7 motors"]
  FB -->|15 A| SBW["Separation board"] --> WH["4 wheel motors"]
  FB -->|10 A| DRV["Stepper driver"] --> LM["Lift motor"]
  FB -->|10 A, shared| BR["Brake relay"] --> RB["22 ohm 2 W"] --> BK["Lift brake"]

  ES2["Stop button<br/>contact 2 (NC)"] -.-> PICO["Pico inputs"]
  MB -.->|divider| PICO

  DOCK["Dock charger<br/>28.0 V 13.5 A"] -. connector .-> CF["Fuse 20 A"] --> ID["Ideal diode"] --> NB

  NEG["Negative bus bar"] --> SH["Battery monitor shunt"] --> BATN["Battery negative"]
```

Every negative (motors, driver, regulator, Pi, charge input) returns to the one negative bus bar, which is the only thing connected to the shunt. Nothing else connects to the battery's negative terminal.

What this layout does on purpose:

- **The stop cuts motor power only.** The Pi, the Pico and the regulator stay on, so the robot can report what happened, and the Pico can read the button's second contact.
- **Software can open the contactor, but cannot close it past the button.** The enable relay is in series with the button's first contact, so a pressed button wins whatever the software does.
- **The lift brake is fed from motor power.** Pressing the stop, or losing the battery, drops the brake's supply and the brake clamps. The lift stays where it is.
- **The charger connects on the battery side of the main switch.** The robot charges on the dock with the switch off.

**The arm has no brakes.** When the stop opens, the arm goes limp and falls under its own weight (Seeed issue 91 reports exactly this). Keep hands and breakables out from under it. Parking the arm before power is cut is a software job: [SOFTWARE.md](SOFTWARE.md#limits-the-host-enforces).

## Fuses and wire

| Run | Fuse | Wire | Why this size |
|---|---|---|---|
| Battery to main switch | 40 A, within 150 mm of the battery's positive terminal | 8 AWG | Protects the battery lead, under the BMS's 50 A continuous limit (LiTime's figure; not verified). It is deliberately below the 45 A sum of the branch fuses: the arm, wheels and lift do not all draw their fuse rating at once |
| Arm | 15 A | 14 AWG | The arm's chain passes through one XT30(2+2) connector, commonly rated 15 A continuous (**not verified**), and Seeed's own arm supply is 15 A |
| Wheel motors | 15 A | 14 AWG | Same XT30(2+2) limit. Seeed's table gives each motor 3.7 A rated and 7.2 A peak *phase* current (read 2026-11-24); the supply current is lower and has not been measured |
| Lift driver and brake | 10 A | 16 AWG | 4 A motor; the brake draws about 0.19 A |
| Logic (regulator, Pi, contactor coil) | 5 A | 18 AWG | The regulator draws about 1.5 A at 24 V. The contactor coil's current is **not checked** |
| Charge input | 20 A | 12 AWG up to the connector's crimp, 10 AWG at the crimp | 13.5 A continuous; the connector's power contacts take 10 or 8 AWG only |
| Arm lead through the drag chain | (arm fuse) | 14 AWG flexible silicone | Bends 600 mm of travel thousands of times |

These sizes are my calculation from the published currents, not a manufacturer's table.

The Blue Sea 5025 fuse block and ATO/ATC blade fuses are rated 32 V DC. The battery reaches 28.0 V while charging at the setting below, so they are inside their rating with 4 V to spare. The Blue Sea m-Series switch is rated 48 V DC.

**Ground.** The two USB-CAN adapters join the Pi's ground to the motor bus's negative. If a motor's negative lead came loose, its current would look for a way home through the USB cables and the Pi. So: one negative bus bar, every motor and driver negative returned to it by a crimped and bolted lead, nothing returning through a connector you unplug for maintenance. Isolated USB-CAN adapters are the belt-and-braces option.

**Thread-locker** on every metal-to-metal fastener, including terminal studs where the maker allows it.

## Emergency stop

This circuit was drawn around a TE Kilovac LEV100A5ANG contactor and an IDEC XW1E-BV402MR button. The stage 6 parts list proposes a different contactor and button. Check the actual coil, suppression and contact ratings before applying the component-specific details below. The proposed button mount is 880 mm above the floor on the rear of the lift. [Stage 6 parts](BOM.md#stage-6-stop-button-instructions-not-written-yet) · [Mechanical layout](BUILD.md#layout)

A generic automotive relay is not acceptable here. Many are 12 V coil, 14 V contacts, and the ones that claim 40 A rarely state a DC voltage rating. A relay whose contacts weld or cannot break a 28 V arc fails silently: the button does nothing.

1. **Coil circuit:** 5 A logic fuse, then the button's contact 1, then the enable relay's normally open contact, then the contactor coil, then the negative bus bar. Fit a 1N4007 flyback diode across the coil unless TE's datasheet says the coil has suppression built in (**check**; some LEV100 versions are polarity-sensitive).
2. **Contacts:** the contactor carries all motor power from the switched node to the fuse block: arm, wheels, lift driver and lift brake.
3. **Enable relay:** an Adafruit 4409 relay board driven by a Pico pin. The Pico holds it off until the host asks for motor power, and drops it if the host stops talking. Its contact is rated 2 A at 30 V DC resistive; the contactor coil is inductive and its current is not checked, so measure the coil current first.
4. **Second contact to software:** the button's contact 2 runs from a Pico input (internal pull-up to 3.3 V) to ground. Closed reads low: released. Open reads high: pressed, or a broken wire, which is treated the same way.

**Check: coil voltage.** TE's datasheet, seen only through a search snippet, gives the 24 V coil a 28 V maximum. The battery sits at 28.0 V while charging, which is at that limit. Measure the coil's resistance; if 28 V is confirmed as the maximum, add a series resistor that drops about 2 V at 28 V, then confirm the contactor still pulls in at the lowest battery voltage you will run at (about 24 V).

**Start-up check, every time.** The host presses nothing; the Pico measures. A divider from the motor bus (the fuse block's input) to a Pico ADC pin, 100 kΩ above and 10 kΩ below, turns 28 V into 2.55 V and 32 V into 2.91 V.
1. With the enable relay off, read the motor bus. It must fall below about 2 V within a few seconds (the drives' capacitors may still hold charge from a previous run; set the wait after measuring). If it does not, the contactor has welded or something bypasses it: refuse to enable motors and report it.
2. Read the button's contact 2. If it says pressed, report it and wait.
3. Turn the enable relay on. The bus must rise to the battery voltage reported by the battery monitor within about half a second.
4. Only then let the host talk to the motors.

The Victron SmartShunt also has an auxiliary voltage input that might measure the bus instead of the divider. That use has not been checked.

**No pre-charge circuit is specified.** Closing the contactor puts the battery straight onto the input capacitors of eleven motor drives and the stepper driver, whose capacitance nobody publishes. On the bench, watch the first closures with a scope if one is available, and look at the contacts' behaviour over a few hundred cycles. If the inrush is severe, add a pre-charge resistor and a second relay.

Seeed's "power discharge module" (sold as the arm's protection and emergency-stop module) goes in the arm's branch. It soaks up energy the arm's motors push back onto the bus. Seeed does not document what its red button does to the bus, so the contactor above is the stop this plan relies on.

## Motors on CAN

Use **two USB-CAN adapters**, one per chain. The software expects one Damiao adapter per arm, and HEI ReBot Lift (the closest existing robot) gives each of its arms, its wheels and its lift their own adapter.

| Chain | Adapter | Where it sits | Motors | CAN IDs | Master IDs |
|---|---|---|---|---|---|
| Arm | The Damiao USB-CAN board that comes with the arm | On the shelf plate, with the arm's separation board | 3 × DM-J4340P, 4 × DM-J4310 | 0x01 to 0x07 (as shipped) | 0x11 to 0x17 |
| Wheels | A second Damiao USB-CAN board | Right electronics zone, with the second separation board | 4 × DM-J4310 | 0x01 to 0x04 | 0x11 to 0x14 |

- **Cabling.** Each motor has two XT30(2+2) sockets carrying power and CAN together. Chain the motors socket to socket with ready-made XT30(2+2) cables. Each chain starts at a signal-power separation board, which splits the cable into a power input and a 2-pin CAN lead for the adapter. The arm comes with one; the second, for the wheels, is on the parts list. The cable in each motor's box has a plug on one end only (bare power wires and a 2-pin CAN plug on the other, per Seeed's product photo), so motor-to-motor links need separate double-ended XT30(2+2) cables. On the deck the sockets of neighbouring motors are about 320 mm apart: use 500 mm cables, and check each is wired straight through before use.
- **Do not make your own XT30(2+2) cables** unless you have checked the pin order on a motor. Damiao shows it only as a picture, and Seeed warns that at least one of its own boards has CAN high and low swapped relative to the motors.
- **Bit rate** is 1 Mbit/s. Do not raise it: above 1 Mbit/s the motors switch to CAN-FD and stop answering an ordinary adapter.
- **Setting IDs.** Set them over the CAN cable with `motorbridge-cli scan` and `motorbridge-cli id-set` (motorbridge's own command line; see instructions/stage-01-one-motor), one motor connected at a time. The fallback is Seeed's documented route: Damiao's DM_Tools (Windows) through the 3-pin debug lead that comes with the arm. In DM_Tools the "Set" button beside the CAN ID field writes the same ID to every motor on the bus. Never set a master ID of 0x00.
- **Termination. Check:** no Damiao or Seeed document says whether the motors or the adapter include the 120 Ω terminator. Measure between CAN high and low with power off; a healthy bus reads about 60 Ω.
- **Adapters appear as serial ports** (`/dev/ttyACM*`), not as `can0`. Give each a fixed name with a udev rule so the arm and the wheels cannot swap.
- **Never plug or unplug motor cables with power on.**

## Cables that ride the lift

The arm, the wrist camera and the overview camera ride the carriage through 600 mm of travel. Their cables cross it in a 15 × 30 mm drag chain, 725 mm long on its centreline (buy 1 m), hanging in a U to the right of the stage ([BUILD.md](BUILD.md#layout)).

In the chain:
- the arm's 24 V lead, 14 AWG flexible silicone pair, from the discharge module on the deck to the arm's separation board on the shelf;
- three USB cables, flexible, about 2 m each: the arm's USB-CAN adapter, the wrist camera and the overview camera.

The arm's separation board and its USB-CAN adapter mount on the shelf plate, so only one power pair and USB cross the travel. Their positions on the plate are not drawn in the CAD; screw them to the plate where they clear the arm, the brackets and the stop strip.

## Lift

Stepper: StepperOnline 23HS22-4004D-E1000-B280 (NEMA 23, 1.2 N·m, 4 A, 1000-line encoder, 24 V 2.8 N·m power-off brake, 8 mm shaft). Driver: CL57T-V41. Controller: a Raspberry Pi Pico on USB to the Pi 5.

| From | To | Note |
|---|---|---|
| Fuse block, 10 A | Driver +Vdc, GND | 24 to 48 V recommended; the unit's label reads 18 to 50 V |
| Motor plug pins 1, 2, 3, 4 | Driver A+, A−, B+, B− | **Check** against the 23HS22 motor's own wiring diagram; these come from the CL57T kit manual |
| Encoder plug pins 1, 13, 11, 12 | Driver EA+, EA−, EB+, EB− | **Check**, as above |
| Encoder plug pins 2, 3 | Driver VCC, EGND | **Check**, as above |
| Pico step, direction, enable pins | 74AHCT125 buffer at 5 V, then driver PUL+, DIR+, ENA+ | Driver's signal switch set to **5 V**. PUL−, DIR−, ENA− to Pico ground |
| Driver BRK and COM− | Coil of a small 24 V relay | BRK can sink only 100 mA; the brake needs about 190 mA |
| Brake relay contact | Lift branch (after the contactor), then a 22 Ω 2 W resistor, then the brake's red lead; black lead to the negative bus bar | Flyback diode across the brake and across the relay coil |
| Driver ALM | Pico input | Through a divider if the output is pulled to 5 V |
| 2 limit switches, top and bottom | Pico inputs with pull-ups | Wire them normally closed, so a broken wire reads as "at the limit" |

**Brake resistor.** The brake coil is 24 V, 4.5 W: about 0.19 A, about 128 Ω. Fed straight from the battery it would see up to 28 V. The 22 Ω resistor drops about 4 V, so the coil sees about 24 V at a 28 V bus and the resistor dissipates under 1 W. **Check:** at a low battery (about 24 V) the coil sees only about 20.5 V. Confirm on the bench that the brake releases fully at the lowest voltage you will run at; if not, use a smaller resistor.

**Driver current: as low as works.** At full current the motor on the 5 mm screw pushes about 1,360 N; lifting the carriage's 8.4 kg load takes about 0.07 N·m, a small fraction of the motor's 1.2 N·m. A closed-loop stepper does not limit force; it pushes until it stalls, and the shelf comes down onto a 33 mm gap ([BUILD.md](BUILD.md#lift-safety)). So:
- **Current:** set rotary switch S1 to the lowest setting that lifts the load reliably. Start at the positions the driver's label gives as 2.8 A peak, and go lower if it still lifts with margin. (The switch table is on the driver's label; not checked against a unit.)
- **Stall:** the Pico stops the motor at once when the driver raises its following-error alarm (ALM).
- **Lowering:** slow over the last 100 mm above the bottom of travel. Speed numbers are in [SOFTWARE.md](SOFTWARE.md#lift-firmware-on-the-pico).

Other driver settings:
- **Steps:** 3200 per turn (SW1 off, SW2 off, SW3 on, SW4 on). The screw moves 5 mm per turn, so one step is 1.6 µm and 50 mm/s is 32,000 steps per second.
- **Closed loop:** SW6 off. **Pulse and direction mode:** SW7 off.

**Check before power:**
- The terminal names and switch table come from the driver's label and a kit manual. The input-level rule (3.3 V is marginal, so buffer to 5 V) comes from the manual of the smaller CL42T driver, because StepperOnline's site blocked the CL57T manual. Compare with the manual in the box.
- With the signal switch on 5 V, never let 24 V reach PUL, DIR or ENA. That destroys the driver's inputs.
- The stage ships with its own plain motor. The brake motor's shaft is 8 mm; the coupling's bore is not published, so you may need a new coupling.

On every power-up the lift homes: drive down slowly to the bottom switch, set zero, then count steps. The encoder lets the driver detect a stall, but it does not remember position across a power cycle.

## Computer

- **Power.** The Pololu D36V50F5 regulator feeds 5 V to the Pi 5's header: pins 2 and 4 for 5 V, pin 6 for ground, with short 18 AWG leads. The Pi cannot negotiate with a plain 5 V rail, so tell it the supply is good for 5 A: set `PSU_MAX_CURRENT=5000` in the bootloader configuration and `usb_max_current_enable=1` in `config.txt`.
- **Known weak point.** The regulator's output is 5.0 V ±4%, and the Pi 5 wants 5.1 V. If the Pi logs under-voltage warnings, shorten the leads first. The cheap 24 V to 5 V converter in [AMAZON.md](AMAZON.md) is an option only after a load test.
- **Powering by the header bypasses the Pi's own input protection.** A wiring mistake here kills the Pi.
- **Battery monitor.** The Victron SmartShunt's VE.Direct port is a serial port. Connect its transmit line to the Pi's UART receive pin (GPIO 15, header pin 10) and its ground to the Pi's ground. **Check** the port's logic level with a meter: if it idles at 5 V, put a divider on it before the Pi's 3.3 V pin.
- **USB.** The Pi has four ports. Phase 1 has six devices: three cameras, two CAN adapters and the Pico; the lidar makes seven in phase 2. Cameras need the bandwidth, so they get the Pi's own ports:
  - The Pi 5 has two USB controllers, each serving one blue port and one black port, paired diagonally. Put the `front` and `wrist` cameras on one controller, and the rear camera on the other. Check the layout with `lsusb -t`.
  - Put a powered hub, fed from the 5 V rail, on the fourth port. The CAN adapters, the Pico and later the lidar go on the hub; they are slow serial devices.
  - Set the `front` and `wrist` cameras to MJPEG at 640 × 480, 30 frames a second. The rear camera runs at 1080p MJPEG for docking ([BUILD.md](BUILD.md#rear-camera-and-docking)), on the controller it shares only with the hub.
  - This arrangement is from Raspberry Pi forum reports and Seeed's advice not to share a hub between cameras. The Pi 5's load with three cameras has not been measured.

## Where things go

Boards screw to the deck on standoffs in the two electronics zones ([BUILD.md](BUILD.md#layout)), each 120 × 230 mm. A suggested split, not checked for fit:

| Place | What |
|---|---|
| Left zone | Pi 5, regulator, powered USB hub, Pico with its buffer, enable relay, charge-loop relay |
| Right zone | Fuse block, contactor, stepper driver, brake relay and resistor, wheels' separation board and USB-CAN adapter, discharge module |
| Shelf plate | Arm's separation board and USB-CAN adapter |
| Beside the battery | Main fuse, main switch, shunt, negative bus bar, charge fuse and ideal diode |

**Not placed in the CAD:** the main switch, main fuse, shunt, negative bus bar, contactor and ideal diode. Check they fit, and that the main switch can be reached from behind the robot, before drilling for them.

## Charging dock

The connector is TE's blind-mating pair. **The robot carries the receptacle, 2399991-1. The dock carries the floating plug, 2399992-1.** Each has 2 power contacts (40 A) and 8 small signal contacts (0.5 A). The power contacts are bought separately: sockets 2390328-1 for the robot, pins 2390329-1 for the dock.

```mermaid
flowchart LR
  subgraph Dock
    CH["Mean Well NPB-450-24<br/>DIP 2 on, DIP 3 off"] -->|V+ and V-| P["Plug 2399992-1<br/>power pins"]
    CH -->|"control pins 7 and 8"| PS12["Plug signal pins 1 and 2"]
    L34["Wire link"] --- PS34["Plug signal pins 3 and 4"]
  end
  subgraph Robot
    R["Receptacle 2399991-1<br/>power sockets"] --> CF["Fuse 20 A"] --> ID["Ideal diode"] --> B["Battery node"]
    RS12["Receptacle signal pins 1 and 2"] --- NC["Charge-loop relay<br/>NC contact (Pico)"]
    RS34["Receptacle signal pins 3 and 4"] --> SEAT["Pico input: seated"]
  end
  P -. mates .-> R
  PS12 -. mates .-> RS12
  PS34 -. mates .-> RS34
```

How it works:

1. **The dock's contacts are dead until the robot is seated.** The charger only runs while its control pins 7 (remote on-off) and 8 (+12 V auxiliary) are joined. It ships with a jumper across them. Remove the jumper and run the two pins to the plug's signal pins 1 and 2. On the robot, receptacle pins 1 and 2 are joined through the normally closed contact of a small relay. The loop closes only when the connector is mated.
2. **The robot can stop the charge.** The Pico energises that relay to open the loop. Before driving off the dock, the robot opens the loop and waits for the battery monitor to show the charge current has fallen to near zero, so the power contacts do not break under load. TE states first-make-last-break only for the three-power-contact version of this connector, not the two-contact parts used here, so the signal pins cannot be relied on to open first. Because the contact is normally closed, the robot still charges with the main switch off.
3. **"Seated" is a wire loop, not charge current.** On the dock, plug signal pins 3 and 4 are joined by a wire. On the robot, receptacle pin 3 goes to a Pico input with a pull-up and pin 4 to ground. Seated reads low. This works with a full battery, which draws little or no charge current.
4. **The robot's contacts are never live.** The ideal diode lets current flow from the dock into the battery and blocks it the other way, so a coin across the robot's contacts does nothing.
5. **The 20 A fuse** protects the charge lead if the diode fails.

**Charger settings.** In the NPB-450's DIP table (datasheet dated 2026-07-06) the 24 V row "ON, OFF: Pre-defined, gel battery" gives 28.0 V boost and 27.2 V float. Set **DIP 2 on and DIP 3 off**, and leave DIP 1 off for three-stage charging. Do not use "ON, ON" (29.2 V boost, 28.0 V float). 28.0 V is 3.5 V per cell, close to full for LiFePO4, and leaves 4 V under the motors' 32 V limit. The factory default (both off) is 28.8 V.

**State of charge.** The Victron SmartShunt sits between the battery's negative terminal and the negative bus bar, so every amp in and out, charge included, passes through it. It reports state of charge, current and voltage over VE.Direct ([Computer](#computer)), which is how the robot decides when to go and charge and confirms the charge has stopped. The battery's own Bluetooth app is a second opinion.

**Check:**
- **Charger behaviour with the loop open.** The datasheet says open means "stop". Measure the plug's power pins with the loop open before trusting them to be dead.
- **Whether the charger starts through the diode.** The ideal diode hides the battery from the charger, and the datasheet is silent on whether the normal mode needs to see a battery before it starts. **Bench-test the charger into the ideal diode with a discharged battery before buying the connector pair.** If it will not start, a 10 kΩ resistor across the diode lets it see the battery while passing only about 3 mA.
- **The ideal diode.** The listed module (50 A, 80 V, Amazon) is thinly reviewed; test it at 15 A on the bench before it goes on the robot. A plain Schottky diode (Vishay VS-60CTQ045) works but makes about 6 W of heat and stops the battery about half a volt short of full.
- **Which way up the connector goes.** TE's drawing gives the tolerance as ±15 mm on one axis and ±10 on the other. Mount it so the ±15 mm axis is sideways.

## Voltage headroom

The Damiao motors accept 15 to 32 V. Charging to 28.0 V leaves 4 V. Two things eat into that:

- **Braking pushes energy back onto the bus.** Just after undocking with a full battery, the BMS may refuse charge, and that energy has nowhere to go. The discharge module covers the arm; the wheels have nothing equivalent.
- **Seeed notes the motors check for over-voltage only once, at start-up.** A spike later is not caught by the motor's own protection.

The speed caps in [SOFTWARE.md](SOFTWARE.md#limits-the-host-enforces) limit the energy to absorb. **Bench test:** with a fully charged battery, drive at the speed cap and brake hard, and measure the motor bus with a scope or a fast-sampling meter. If it rises past about 31 V, the proposed remedy is a second discharge module on the wheel branch.

## Mistakes that damage hardware

1. CAN high and low, or power, swapped in an XT30(2+2) cable.
2. Plugging or unplugging motor, stepper or driver connectors with power on.
3. The stepper driver's signal switch on 5 V while a 24 V signal is connected.
4. Driving the brake coil straight from the driver's BRK output, leaving out the series resistor, or leaving out the flyback diodes.
5. Pressing "Set" in DM_Tools with more than one motor connected.
6. Leaving the charger's DIP switches at the default, setting them to the 29.2 V row, or forgetting that removing the pin 7 to 8 jumper turns the charger off.
7. A wiring slip on the Pi's 5 V header pins, or 5 V logic on the Pi's UART pin.
8. Motor current sharing the Pi's supply wiring, or a motor negative that returns anywhere but the bus bar. Keep motor power and logic power as separate branches from the switched node.

## Sources

- Damiao DM-J4310-2EC manual: https://f.foxtech.com/manual/DM-J4310-2EC%20V1.1-V1.0.pdf
- Damiao DM-J4340P-2EC manual: https://f.foxtech.com/manual/DM-J4340P-2EC.pdf
- Seeed Damiao guide (DM-J4310 3.7 A rated, 7.2 A peak phase current, 15 to 32 V; over-voltage check at start-up): https://wiki.seeedstudio.com/damiao_series/
- Seeed B601-DM getting started: https://wiki.seeedstudio.com/rebot_b601_dm_getting_started/
- Seeed B601-DM with LeRobot: https://wiki.seeedstudio.com/rebot_arm_b601_dm_lerobot/
- Seeed arm hardware and parts list: https://github.com/Seeed-Projects/reBot-DevArm/blob/main/hardware/reBot_B601_DM/readme.md
- Arm drops on power loss: https://github.com/Seeed-Projects/reBot-DevArm/issues/91
- HEI ReBot Lift parts list: https://github.com/lipengdong/hei-rebot-lift/blob/main/hardware/HEI_ReBot_Lift_BOM.md
- StepperOnline 23HS22-4004D-E1000-B280: https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-1-2nm-169-97oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs22-4004d-e1000-b280
- StepperOnline CL57T-V41 (24 to 48 V in its title): https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41
- CL57T kit manual (label and connector pins): https://manuals.plus/asin/B0C693HJTL.pdf
- CL42T V4.1 manual (input levels, brake output): https://forum.linuxcnc.org/media/kunena/attachments/36700/CL42T-V41Manual2.pdf
- TE Kilovac LEV100 (100 A, 900 V DC, 24 V coil maximum 28 V): TE datasheet 6-1773450-9, seen through search snippets only
- IDEC XW1E-BV402MR (two normally closed contacts): https://findchips.com/detail/xw1e-bv402mr/IDEC-Corporation
- AhaRobot's e-stop with two normally closed contacts: https://aharobot.readthedocs.io/en/latest/get_parts.html
- Adafruit mini relay 4409 (2 A at 30 V DC, normally closed contact, 3 V logic): https://www.adafruit.com/product/4409
- Victron SmartShunt (VE.Direct port): https://www.fisheriessupply.com/victron-energy-smart-battery-shunt
- Mean Well NPB-450 (DIP table, remote pins): https://www.meanwell.com/Upload/PDF/NPB-450/NPB-450-SPEC.PDF
- TE charging connector drawings: https://www.te.com/en/products/connectors/pcb-connectors/wire-to-board-connectors/intersection/blind-mating-mobile-charging-connector.html
- Raspberry Pi 5 power: https://www.raspberrypi.com/documentation/computers/raspberry-pi.html
- Pololu D36V50F5: https://www.pololu.com/product/4091
- Vishay VS-60CTQ045: https://www.vishay.com/docs/96279/vs-60ctq035_040_045-m3.pdf
- YOR wiring and parts (drag chain, thread-locker): https://build.yourownrobot.ai/4.-wiring.md, https://build.yourownrobot.ai/1.-parts-and-materials.md
