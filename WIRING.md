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
  FB -->|fused arm branch| AS["Qualified 24 V arm supply<br/>verify regen and peak current"] --> PDM["Seeed discharge<br/>module"] -->|drag chain| SBA["Separation board<br/>on the shelf"] --> ARM["Arm<br/>7 motors"]
  FB -->|15 A| SBW["Separation board"] --> WH["4 wheel motors"]
  FB -->|10 A| DRV["Stepper driver"] --> LM["Lift motor"]
  FB -->|same fused lift branch| BC["18–36 V input DC/DC<br/>24 V brake rail"] --> BR["Normally open relay contact"] --> BK["Power-off lift brake"]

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

This circuit was drawn around a TE Kilovac LEV100A5ANG contactor and an IDEC XW1E-BV402MR button. The stage 6 parts list proposes a different contactor and button. Check the actual coil, suppression and contact ratings before applying the component-specific details below. The proposed button sits 880 mm above the floor on a rear-facing bracket on the robot’s right-side upright. Verify access from the operator position. [Stage 6 parts](BOM.md#stage-6-stop-button-instructions-not-written-yet) · [Side-mast layout](docs/lift/README.md#where-the-steel-goes)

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

The arm, wrist camera and overview camera ride through 600 mm of travel. On the side lift, the carrier runs along the right edge, with its stationary anchor 1,075 mm above the floor. The CAD centerline is **954.4 mm** at a nominal 38 mm bend radius. A 1 m length leaves about 46 mm for link pitch and termination differences. The retail carrier is listed as 20 × 39 mm outside. The inherited CAD body is 20 × 38 mm, so allow another 0.5 mm on either side and include the real chain end mounts in the mock-up. Verify the delivered carrier’s actual bend, link pitch, inner dimensions and usable length against a full-stroke mock-up. [Carrier and anchors](cad/consumer_lift.py) · [Retail chain](https://makerstore.cc/product/us-hard-dragchain-1530/)

In the chain:
- the arm's 24 V lead, 14 AWG flexible silicone pair, from the discharge module on the deck to the arm's separation board on the shelf;
- three USB runs for the arm's USB-CAN adapter, wrist camera and overview camera. The fixed rise from deck to chain plus the carrier already consumes about 1.9 m. Measure the remaining routes to the electronics, cameras and wrist, including service loops, before choosing lead lengths.

The arm's separation board and USB-CAN adapter mount on the shelf plate. Their exact mounts and the final arm harness need layout. Strain-relieve all leads at both carrier ends, keep joints and plugs outside the bend, and check every lead's continuous-flex radius against its actual path. For scale, a Cicoil USB-2000 flat lead is 7.87 mm wide and wants 38.1 mm for continuous flex. Three occupy 23.6 mm of a 30 mm carrier before power conductors, separators and clearance. The candidate carrier's vendor does not specify its radius. A loaded bend and fill check may call for a wider carrier or a separate arm power carrier. Cycle the wrist and log camera link errors while the lift moves. [Cicoil cable dimensions and bending limits](https://www.cicoil.com/usb-cable/flex)

## Lift

![Electrical block diagram for the side-lift driver, regulated brake release, direction inhibits and operating feedback](docs/lift/images/lift-power.svg)

The side lift uses the StepperOnline **23HS30-5004D-E1000-B280**, CL57T-V41 closed-loop driver and a 5 mm lead screw. The motor’s 8 mm shaft drives the screw through a clamping jaw coupling. The motor brake holds when its coil loses power. The screw’s BK12 fixed-end bearing takes axial thrust. The main motor bus and the brake coil have different allowable voltages. [Retail lift design and BOM](docs/lift/README.md) · [CL57T-V41 manual](https://www.omc-stepperonline.com/download/CL57T-V41_user_manual.pdf)

| Connection | Proposed implementation |
|---|---|
| Motor bus to driver | Feed the CL57T through the switched, fused lift branch. The drive specifies 18–50 V DC with 24–48 V recommended. Size the branch for the cable and connector, then measure DC input current and voltage at full pack, at minimum pack voltage and on a loaded stop. Motor phase current and battery current are different quantities. |
| Motor and encoder | Use the matching CE2-M2-20 harness. Identify A+/A− and B+/B−, encoder supply/return and differential A/B pairs against the purchased motor drawing and driver terminal labels. Keep motor leads separate from the encoder cable and never unplug a powered drive. |
| Direction and end limits | In double-pulse CW/CCW mode, each direction has its own pulse input. Set the driver signal selector to 5 V and buffer Pico 3.3 V outputs with a 5 V SN74ACT244. Route one normally closed directional travel switch in series with each buffered pulse circuit. Confirm which circuit drives up on the supported carriage. An open switch blocks further pulses into that end. Provide readable home/limit feedback for software and a mechanical overrun allowance. |
| Brake and alarm | Supply the brake circuit from a switched Mean Well SD-15B-24 regulated to 24 V. The manufacturer lists 0.155 A nominal for the brake and a **100 mA** ceiling on the driver’s BRK output. Use BRK to operate a compatible low-current 24 V relay coil. Feed the motor brake through its normally open contact. Provide inductive suppression on coil and brake matched to the relay/driver ratings and measured apply time. Use the isolated ALM output with a 3.3 V interface. |
| Stop and restart | On normal stop, hold supporting motor torque until the brake engages. On start, establish torque before release. A hardware stop must remove brake-release power even with an externally powered Pico. After power or reference loss, latch motion off, inspect the load, and re-home slowly before enabling height commands. The motor-side brake cannot support the shelf after a coupling or nut failure. Install a rated mechanical support for service. |

For the proposed common-anode pulse circuit, set S3 to 5 V, SW6 OFF for closed loop and SW7 ON for CW/CCW input. Feed each optocoupler '+' via its respective normally closed final switch. Sink the '−' inputs with the buffer. Hold the buffer disabled during reset, bias the Pico pulse inputs to idle at 3.3 V, and decouple the 5 V buffer. Buffer output-enable needs a pull-up on the 5 V side and the specified open-collector transistor interface. Keep 5 V and 24 V away from Pico pins. Identify the physical up direction on the supported slide. Place the normal switches before the final switches and the stops. The operating range has only 5 mm of modeled overtravel per end. Measure switch repeatability, latency and stopping travel before setting them. [Driver manual](https://www.omc-stepperonline.com/download/CL57T-V41_user_manual.pdf) · [Buffer data](https://www.ti.com/product/SN74ACT244)

The 24 V relay's normally open contact feeds the brake. Wire the isolated converter return to the drive's COMO per its brake diagram. Suppress the relay and brake coils with the specified flyback components and check apply time under load. At minimum pack voltage and at full charge, record brake voltage, drive bus voltage and vertical travel when the contactor opens. A drive or regulator input capacitor and flyback current can delay application. [Omron relay](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/G2R-1-E-DC24/154284) · [Brake output, Figure 9](https://www.omc-stepperonline.com/download/CL57T-V41_user_manual.pdf#page=11)

Use four **Omron D2F-01FL2-D** low-force roller switches with solder terminals. The contact's minimum applicable load reference is 1 mA at 5 V DC. For each of the two operating-feedback switches, feed +5 V into COM. Connect NC to a sense node with two 4.7 kΩ pulldowns in parallel, drawing about 2.13 mA through that branch when closed. Pass the node through a 10 kΩ / 10 kΩ divider to the Pico. The powered input then sees approximately 2.5 V closed and 0 V when tripped or disconnected. Keep the sense supply off while the Pico is unpowered. Verify thresholds and noise margins on the actual controller. The other two switches interrupt the separate 5 V optocoupler circuits for the two drive directions. Use the drawing for the COM/NC/NO terminal positions and check continuity before fitting the leads. [Orderable switch](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/D2F-01FL2-D/368436) · [Manufacturer dimensions and contact ratings](https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf)

Nominal trigger heights, measured from the floor at the arm mounting face, are 300 and 900 mm for normal operation and 297.5 and 902.5 mm for the independent final limits. The physical stops lie at 295 and 905 mm. Each bracket adjusts across the roller and along the direction of travel. The catalog operating-position tolerance is ±2 mm, larger than the cam's intended 0.35 mm dwell past operation. With an independent carriage support, gauge each switch, traverse by hand in both directions and record trip and release heights. Two neighboring M2 fastener envelopes have 0.50 mm clearance. The straight wire-sleeve allowance comes within 0.125 mm of an M3 adjuster head. Dress and strain-relieve insulated leads away from this screw, then recheck across the adjustment slots. The final contact has only 2.5 mm of commanded-direction travel left before its stop. The machine needs a shorter stopping distance than the measured remaining reserve. Check the unpowered hold and this sequence again with a warm brake and a dummy load. [Cam and stop checks](cad/out/consumer-lift/mechanical-fit.json)

At 3,200 command pulses per revolution and 5 mm of travel per revolution, **25 mm/s takes 16,000 pulses/s**. Choose current and speed from a supported, loaded test at the lowest operating pack voltage; neither holding torque nor the microstep size establishes achievable torque, accuracy or allowable pinch force. Guard the screw and moving shelf, confirm both direction limits independently, and measure power-off travel before operating the arm above the base. [Structural and drive calculations](docs/lift/structure.md)

The LiTime 25.6 V nominal pack can reach 29.2 V at the upper end of its charge specification. Keep charging upstream of the motor contactor. For the complete arm and its discharge board, Seeed specifies a 24 V follower supply. Verify the complete assembly’s allowable input before any direct-pack wiring, or provide a regulated 24 V arm branch sized for the 15 A supply recommendation, inrush and regeneration. Keep the Seeed brake resistor on the arm side. The driver’s 50 V rating does not protect other equipment on the shared bus. Check regenerated bus peaks at a full pack with the contactor open and with charging inhibited. [Seeed follower quick start](https://wiki.seeedstudio.com/rebot_b601_dm_getting_started/) · [LiTime battery](https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery)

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
- [StepperOnline 23HS30-5004D-E1000-B280 motor and brake](https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-2-0nm-283-28oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs30-5004d-e1000-b280)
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
