# LeGrosKiwi-24M wiring plan

The 24 × 22 in chassis carries four DM-J4310 wheel drives, the B601-DM arm, a braked ball-screw lift and a Raspberry Pi 5. Stages 1–4 use the bench supply. Stage 5 covers stationary battery distribution with actuators disconnected. Mobile power, whole-robot stop controls, arm, lift and charging circuits below require bench qualification. [Mechanical layout](BUILD.md#layout) · [Parts and stage status](BOM.md) · [Software limits](SOFTWARE.md)

The wheel circuit was reviewed on 2026-12-01. Use the ordered nominal 24 V Seeed supply for the staged bench setup. The proposed LiTime battery can reach 29.2 V. Damiao gives **28 V maximum** for both common 24 V wheel-drive revisions. Leave the raw battery disconnected from the wheels. The [chassis review](docs/footprint/chassis.md) lists the checks before the first motor, first floor drive and battery drive. No physical test result is recorded here.

## Power, in one picture

```mermaid
flowchart LR
  BAT["Battery<br/>25.6 V 50 Ah LiFePO4<br/>up to 29.2 V at the pack"] --> F0["Main fuse 40 A"]
  F0 --> NB(("battery<br/>node"))
  NB --> SW["Main switch"]
  SW --> NA(("switched<br/>node"))

  NA --> FL["Fuse 5 A"] --> REG["5 V regulator"] --> PI["Raspberry Pi 5<br/>+ powered USB hub<br/>+ Pico"]
  FL --> CTRL["Qualified control supplies"]
  CTRL --> SAFE["Two-channel safety monitor<br/>manual RESET and EDM"]
  ES["Stop button<br/>two independent NC channels"] --> SAFE
  SAFE --> RUN["Hardwired run latch<br/>fresh physical START after RESET"]
  PICO -.->|veto only| RUN
  RUN --> COILS["Separate protected coil paths<br/>K1 and K2"]

  NA --> K["DC load contacts<br/>K1 and K2 in series"] --> MB(("motor<br/>bus"))
  COILS -.-> K
  K -.->|mirror feedback from both| SAFE
  MB --> FB["Fuse block"]
  FB -->|fused arm branch| AS["Qualified 24 V arm supply<br/>verify regen and peak current"] --> PDM["Seeed discharge<br/>module"] -->|drag chain| SBA["Separation board<br/>on the shelf"] --> ARM["Arm<br/>7 motors"]
  FB -->|protected wheel branch| SBW["Qualified 24 V wheel rail<br/>with braking-energy path"] --> WH["4 wheel motors"]
  FB -->|10 A| DRV["Stepper driver"] --> LM["Lift motor"]
  FB -->|same fused lift branch| BC["18–36 V input DC/DC<br/>24 V brake rail"] --> BR["Normally open relay contact"] --> BK["Power-off lift brake"]

  SAFE -.->|diagnostic indication| PICO["Pico inputs"]
  MB -.->|divider| PICO

  DOCK["NPB-450-24<br/>two-stage pack profile"] -. connector .-> CS["Charge-branch current sensor"] --> ID["Reverse block"] --> CF["20 A fuse at battery node"] --> NB

  NEG["Negative bus bar"] --> SH["Battery monitor shunt"] --> BATN["Battery negative"]
```

Return all pack-side branches, including converter inputs and the charge input, to the load side of the shunt via the negative bus bar. Only the shunt's battery side connects to pack negative. For an isolated converter, return its loads to its output negative and define the CAN reference and bonding deliberately.

What this layout does on purpose:

- **The stop cuts motor power.** Logic stays alive to record the monitor indication and bus voltage. Both mushroom contacts go to the safety monitor.
- **RESET and START are separate physical actions.** The monitor releases the safety outputs after manual reset. The hardwired run latch remains dropped until a fresh START. Software can veto or drop run permission.
- **The lift brake is fed from motor power.** A stop or supply loss removes brake-release power. Measure load travel during brake application on a supported fixture. The motor-side brake can hold only through an intact drivetrain.
- **The charger connects on the battery side of the main switch.** The robot charges on the dock with the switch off.

**The arm has no brakes.** For a planned shutdown, lower the arm onto a physical support before cutting motor power. An emergency stop cuts motor power immediately. An unexpected supply loss also drops torque immediately, so the arm can fall under its own weight wherever it is. Keep people and fragile objects clear of the fall path. [Host limits](SOFTWARE.md#limits-the-host-enforces)

## Fuses and wire

| Run | Fuse | Wire | Why this size |
|---|---|---|---|
| Battery to main switch | Proposed 40 A, within 150 mm of the battery's positive terminal | 8 AWG | Match the fuse and holder to maximum DC voltage and prospective short-circuit current. Check cable ampacity, inrush and simultaneous loads against the fuse curve. The pack has a 50 A continuous BMS rating. |
| Arm | Proposed 15 A | 14 AWG | The ordered Seeed arm supply is 14.6 A. Confirm the rating of each lead, mated connector and drive pass-through in the arm's chain, then coordinate the arm branch fuse. |
| Wheel motors | 15 A is a design ceiling pending coordination | 14 AWG feeder, ordered 16 AWG bench pigtail, motor lead of unknown gauge, 18 AWG PwrCAN links | Protect the weakest shared positive and return, connector and motor pass-through. The first feed carries four motors. Measure current, temperatures and voltage drop before loading the chain. |
| Lift driver and brake | Proposed 10 A | 16 AWG | The brake draws 0.155 A at regulated 24 V. Coordinate protection against measured DC input current and wire, terminal and converter ratings. |
| Logic (regulator, Pi, contactor coil supply) | 5 A | 18 AWG | The regulator draws about 1.5 A at 24 V. Add the selected coil supply and verify input current at startup and low pack voltage. |
| Charge input | Proposed 20 A DC fuse at battery-side source | Selected Anderson prototype uses preterminated 12 AWG Powerpole leads | Qualify the entire 13.5 A charge path and its connections. The historical TE option uses 10 or 8 AWG power contacts. |
| Arm lead through the drag chain | (arm fuse) | 14 AWG flexible silicone | Bends 600 mm of travel thousands of times |

These sizes are my calculation from the published currents, not a manufacturer's table.

The Blue Sea 5025 is rated 32 V DC, 30 A per circuit and 100 A total. Check each fitted fuse separately. The 6006 m-Series switch is a 48 V DC service disconnect. Its instructions call for loads off before opening it. Specify a separate load-breaking contactor for the battery-powered stop. [5025 ratings](https://www.bluesea.com/products/5025) · [6006 installation instructions](https://www.bluesea.com/products/6006)

**Ground.** Trace continuity between each USB-CAN board's signal ground, USB shield/ground and motor power return with power removed. Give each motor circuit a return to its own supply rated for the full branch current. Size the common return on the wheel chain for the sum of its loads. A loose return on a non-isolated adapter can send motor current through the USB cable and Pi. Resolve that path and establish a CAN reference before powered tests.

**Thread-locker** on every metal-to-metal fastener, including terminal studs where the maker allows it.

## Emergency stop

**Stage 6 is a design to validate before battery-powered motion.** The mushroom has two independent normally closed safety contacts, both wired to a dual-channel monitor. The proposed operator position is the rear-facing bracket 880 mm above the floor. Place separate RESET and START buttons where the operator can see the hazard area and reach the stop. Check access with the mast, arm and charging dock in place. [Stage 6 parts](BOM.md#stage-6-stop-button-instructions-not-written-yet) · [Side-mast layout](docs/lift/README.md#where-the-steel-goes)

1. **Monitor both stop channels.** The DOLD UF6925-22-DC8-36 example has two safety NO outputs and an NC monitoring output. Configure cross-fault detection (S1) and manual restart (S2) before energizing. Wire the two channels and monitored momentary RESET according to the applicable DOLD drawing. On manual start the S33–S34 closing circuit requires a press and release. Monitor external devices through their mechanically linked NC mirror/feedback contacts in the reset circuit. Its 8–36 V DC range covers the pack nominal range. Confirm SELV/PELV supply, actual order suffix, contact loads and DC inductive coil ratings. The relay is listed at $167 and weighs 140 g. [DOLD manual, pp. 15–19](https://cdn.automationdirect.com/static/manuals/safetyrelays/uf6925.pdf#page=15) · [AutomationDirect price list](https://cdn.automationdirect.com/static/full_pl.pdf#page=1307)
2. **RESET only permits a new START.** Pressing the stop, loss of power, a channel fault or loss of the host run permission drops the hardwired run latch. After both channels recover and the final devices prove open, a fresh manual RESET arms the safety outputs. Their closure alone must leave motor power off, brake applied and start latch clear. Use an independently monitored, zero-voltage-release START circuit: it must observe the physical START button released after RESET, then require a fresh press. A held or shorted START at reset or power restoration must keep the latch dropped. A Pico output may withhold run permission and drop that latch. A stuck-high output or welded permissive relay cannot supply RESET, START or the start edge. Keep the anti-repeat function and contactor coil path independent of firmware. Clear all pending axis commands before a separate deliberate motion command.
3. **Open the load even with one welded power contact.** Use two independently dropped, appropriately DC-rated final switching elements in series in the traction/arm/lift power path, or a documented equivalent validated for that fault. Route each coil through its safety output and validated start circuit. Check external-device monitoring (EDM) on both elements and on start interposing contacts where their welding could bypass restart inhibition. A suitable NC mirror contact must prove a main contact has opened. Route only isolated diagnostics to the Pico. The DOLD NC indicator reports the monitor's state. It does not report an external main contact's position. Select inductive suppression and measure release time, including at maximum rail voltage and worst load. Keep the lift brake release downstream and the wheel braking-energy path on the motor side.
4. **Select and test the final parts.** The TE LEV100A5ANG has a 24 V, 96 Ω coil (approximately 0.25 A), a 28 V maximum coil supply, and no auxiliary contact. It cannot furnish the required mirror feedback by itself. The listed HCZ02 has unverified DC breaking, polarity, coil and feedback data. The Adafruit Pico relay's resistive rating does not establish its suitability for a contactor coil. The final contactor pair, supervised START logic and validated schematic are open Stage 6 items. The separate BOM control allowance includes controls, feedback and mounting hardware with price pending. [TE part data](https://www.te.com/en/product-9-1618389-8.html) · [Stage 6 BOM](BOM.md#stage-6-stop-button-instructions-not-written-yet)
5. **Prove the sequence first with a dummy load.** Record coil voltage, the actual final-device feedback and downstream voltage for normal stop, one open/shorted/crossed stop channel, held RESET or START, stuck-high Pico, welded permissive, one simulated welded final contact, bus backfeed, power loss/recovery, host reboot and a contactor that fails to close. Simulate faults on an energy-limited test fixture. Releasing the mushroom or clearing a fault must leave the power path open. RESET alone must leave it open. START held through RESET or supply return must leave it open. A single welded final power contact must leave the second element able to cut power and EDM must inhibit reset. DOLD warns clearing a line fault with its supply on can activate its outputs. Isolate power before repairing faults and verify the independent START blocks recovery. On the restrained machine, confirm a new START and neutral commands are required after each case, and measure contactor break, bus discharge, brake-apply and wheel-coast times.

Require the monitored hardware to return to its RESET-required state on every drop of the run latch, including host veto with the mushroom released. Check both final elements have opened within the validated drop-out interval before accepting the next RESET. A START with the safety relay left armed from the previous run must not bypass this new feedback check.

For software diagnostics, a 100 kΩ / 10 kΩ divider at the common motor bus input gives 2.55 V at 28 V. Isolate or scale for the actual Pico circuit and supply state. Record motor-bus decay and compare it to the selected threshold (provisionally below 2 V after the measured discharge interval). On deliberate physical START check that bus voltage reaches the expected pack-side value. If either test fails, keep commands disabled, drop run permission, and isolate for inspection. The ADC is an additional diagnostic. It cannot replace hardwired anti-restart or EDM.

The Victron SmartShunt also has an auxiliary voltage input that might measure the bus instead of the divider. That use has not been checked.

Determine bus capacitance and current at startup on an energy-limited setup before connecting the full drive bank to the battery. If measured or calculated inrush exceeds the contactor make rating, provide controlled precharge and a bus-voltage check before closing the main contacts. Verify the precharge path cannot sustain motion after a stop.

Seeed's "power discharge module" (sold as the arm's protection and emergency-stop module) goes in the arm's branch. It soaks up energy the arm's motors push back onto the bus. Seeed does not document what its red button does to the bus, so the contactor above is the stop this plan relies on.

## Motors on CAN

Use **two USB-CAN adapters**, one per chain. The software expects one Damiao adapter per arm, and HEI ReBot Lift (the closest existing robot) gives each of its arms, its wheels and its lift their own adapter.

| Chain | Adapter | Where it sits | Motors | CAN IDs | Master IDs |
|---|---|---|---|---|---|
| Arm | The Damiao USB-CAN board that comes with the arm | On the shelf plate, with the arm's separation board | 3 × DM-J4340P, 4 × DM-J4310 | 0x01 to 0x07 (as shipped) | 0x11 to 0x17 |
| Wheels | Ordered Damiao USB-CAN board | At the wheel harness entry | 4 × DM-J4310 | 0x01 to 0x04 | 0x11 to 0x14 |

- **Wheel harness.** The ordered factory breakout lead takes wheel power from two separate lever connectors and CAN from the wheel USB adapter. Confirm its 2-pin termination and pin order on arrival. There is no second separation board in the wheel order. For a linear bus, fit three checked 500 mm links between adjacent motors and leave the fourth cable spare. The supplies are electrically in parallel. A single power feed puts the sum of the motor currents through the first lead and connector. If the assembled path lacks sufficient current capacity, use separately fused power pairs with a continuous CAN trunk and isolate inter-module power conductors to prevent backfeeds. [Damiao drawings](https://github.com/dmBots/DM-J4310-2EC/tree/master/manual) · [M5Stack cable and Amass datasheet](https://docs.m5stack.com/en/accessory/PwrCAN_Cable)
- **Do not make your own XT30(2+2) cables** unless you have checked the pin order on a motor. Damiao shows it only as a picture, and Seeed warns that at least one of its own boards has CAN high and low swapped relative to the motors.
- **Bit rate** is 1 Mbit/s. Do not raise it: above 1 Mbit/s the motors switch to CAN-FD and stop answering an ordinary adapter.
- **Setting IDs.** Set them over the CAN cable with `motorbridge-cli scan` and `motorbridge-cli id-set` (motorbridge's own command line; see instructions/stage-01-one-motor), one motor connected at a time. The fallback is Seeed's documented route: Damiao's DM_Tools (Windows) through the 3-pin debug lead that comes with the arm. In DM_Tools the "Set" button beside the CAN ID field writes the same ID to every motor on the bus. Never set a master ID of 0x00.
- **Termination.** With power and USB removed and voltage at zero, identify any integral terminators in the adapter and motors. Provide one 120 Ω across H/L at each physical end. With all nodes, including the adapter, connected, measure about 60 Ω between H and L. A DMM alone cannot locate the resistors. [TI CAN physical-layer guide](https://www.ti.com/lit/an/slla270/slla270.pdf)
- **Adapters appear as serial ports** (`/dev/ttyACM*`), not as `can0`. Give each a fixed name with a udev rule so the arm and the wheels cannot swap.
- **Never plug or unplug motor cables with power on.**

## Cables that ride the lift

The arm and wrist camera ride through 600 mm of travel. The fixed overview camera mounts on the motor support plate. Run its USB lead along the stationary mast with strain relief and connector service slack. On the side lift, the carrier runs along the right edge, with its stationary anchor 1,075 mm above the floor. The CAD centerline is **954.4 mm** at a nominal 38 mm bend radius. A 1 m length leaves about 46 mm for link pitch and termination differences. The retail carrier is listed as 20 × 39 mm outside. The inherited CAD body is 20 × 38 mm, so allow another 0.5 mm on either side and include the real chain end mounts in the mock-up. Verify the delivered carrier’s actual bend, link pitch, inner dimensions and usable length against a full-stroke mock-up. [Selected assembly and cable carrier](cad/out/24x22/assembly-lowered.step) · [Retail chain](https://makerstore.cc/product/us-hard-dragchain-1530/)

In the chain:
- the arm's 24 V lead, 14 AWG flexible silicone pair, from the discharge module on the deck to the arm's separation board on the shelf;
- two USB runs for the arm's USB-CAN adapter and the wrist camera. The fixed rise from deck to chain plus the carrier already consumes about 1.9 m, so the Gemini 305's supplied 1 m lead cannot reach. Orbbec asks for a USB-IF certified USB 3 lead of at most 3 m, with the locking USB-C screws at the camera. Measure the remaining routes to the electronics, cameras and wrist, including service loops, before choosing lead lengths. A USB 3 lead has more conductors than a USB 2 lead, so check its rating for continuous flex at the carrier bend.

The arm's separation board and USB-CAN adapter mount on the shelf plate. Their exact mounts and the final arm harness need layout. Strain-relieve all leads at both carrier ends, keep joints and plugs outside the bend, and check every lead's continuous-flex radius against its actual path. For scale, a Cicoil USB-2000 flat lead is 7.87 mm wide and wants 38.1 mm for continuous flex. Two occupy 15.7 mm of a 30 mm carrier before power conductors, separators and clearance. The candidate carrier's vendor does not specify its radius. A loaded bend and fill check may call for a wider carrier or a separate arm power carrier. Cycle the wrist and log camera link errors while the lift moves. [Cicoil cable dimensions and bending limits](https://www.cicoil.com/usb-cable/flex)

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
- **USB.** The Pi has four ports. With the arm fitted, six devices use USB (three cameras, two CAN adapters and the Pico). Adding the lidar brings that to seven. Cameras need the bandwidth, so they get the Pi's own ports:
  - The Pi 5 has two USB controllers, each serving one blue port and one black port, paired diagonally. Put the `front` and `wrist` cameras on one controller, and the rear camera on the other. The wrist Gemini 305 takes that controller's blue USB 3 port and `front` its black port. Check the layout with `lsusb -t`.
  - Put a powered hub, fed from the 5 V rail, on the fourth port. The CAN adapters, the Pico and later the lidar go on the hub; they are slow serial devices.
  - Set the `front` camera and the wrist camera's colour stream to MJPEG at 640 × 480, 30 frames a second. The rear camera runs at 1080p MJPEG for docking ([BUILD.md](BUILD.md#rear-camera-and-docking)), on the controller it shares only with the hub.
  - The Gemini 305 needs at least 0.7 A at 5 V, about 2 W. With `usb_max_current_enable=1` the Pi 5 shares 1.6 A across its four ports; add up the cameras and any hub draw before relying on it. A 640 × 480 depth stream at 30 frames a second adds about 150 Mbit/s. On a USB 2 port Orbbec limits the camera to 640 × 480 at 30 frames a second or 1280 × 800 at 10. [Gemini 305 datasheet](https://new-orbbec3d-s3.s3.amazonaws.com/wp-content/uploads/2026/01/06031142/Orbbec_Gemini-305-Datasheet-V1.0_20260105.pdf)
  - Keep the wrist USB lead clear through the gripper, wrist rotation and lift stroke. Check a live wrist image during a complete park and work sequence. This USB arrangement is from Raspberry Pi forum reports and Seeed's advice not to share a hub between cameras. The Pi 5's load with three cameras has not been measured.

## Where things go

The selected deck reserves two trays stacked near (+69, +109) mm, measured from chassis center with x forward and y left. Each reservation spans 120 mm fore–aft, 230 mm across and 60 mm vertically. The lower tier spans z = 140–200 mm and the upper tier z = 215–275 mm. The battery is centered at (−130, +60) mm on 10 mm runners. Keep both tiers removable and preserve the area over the terminals for insulated tools. [Current layout and CAD plan](docs/footprint/fit.md#selected-layout)

Mock up the Pi, Pico, USB hub, fuses, safety monitor, contactors, brake relay, wheel and arm supplies and braking-energy hardware with their leads fitted. The CL57T drive's 69.2 mm face is taller than one 60 mm tier in its recommended vertical mounting orientation. The 6006 battery switch needs a reachable panel and the SmartShunt needs clearance for lugs and cables. A converter under consideration is 131 × 187 × 71 mm before the energy sink. Allow separate ventilated mounts where needed, then recheck the folded width, service access, heat dissipation, mass and corner loads. The shelf carries the arm's CAN adapter and separation board. [Equipment envelopes and supply comparisons](docs/footprint/chassis.md) · [Deck and tray reservations](docs/footprint/README.md)

## Charging dock

Stage 9 plans a floating Anderson rear dock with four independent signal contacts alongside the power shells. Build new adapter plates for the plug, receptacle and registered pilots. The existing rectangular assembly shows the retained TE reference cutouts. Qualify the Anderson guide, seat timing, charge current and release on the prototype before mobile charging. [Mechanisms, parts, cost and acceptance tests](docs/footprint/docking.md)

**Charger profile.** The LiTime 25.6 V, 50 Ah pack calls for 28.8 ±0.4 V CC/CV. Its manual recommends 10 A, with a 50 A continuous charge maximum. The fixed, two-stage 28.8 V program on a factory-programmed **NPB-450-24 without NFC** supplies 13.5 A. A starting bench configuration is DIP 1 on, 2 off and 3 off, with auto-ranging disabled. Verify the actual pack label, stored curve, temperature limits, termination and measured battery voltage. Use the documented programmer or CAN settings if qualifying 10 A. The 28.0 V gel preset falls below the published charge range. Test the charger and pack with the wheel and arm branches disconnected. The wheel drives have a 28 V maximum and must remain within rating after undocking as well. [LiTime pack](https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery) · [NPB profiles and controls, pp. 6–13](https://www.meanwell.com/Upload/PDF/NPB-450/NPB-450-spec.pdf) · [Motor supply qualification](#voltage-headroom)

```mermaid
flowchart LR
  CH["NPB-450-24 output +"] --> CP["Dock + and robot +"] --> S["Charge-branch current sensor"] --> RB["Qualified reverse-current block"] --> F["20 A DC fuse near battery node"] --> B["Battery node upstream of main switch"]
  CN["NPB output −"] --> CM["Dock − and robot −"] --> N["Negative bus on load side of SmartShunt"]
  C8["Charger pin 8, auxiliary +12 V"] --> SW["Dock cam switch, NO, late close"] --> P1["Pilot contact 1"] --> R["Isolated charge-inhibit relay, NC on robot"] --> P2["Pilot contact 2"] --> C7["Charger pin 7, enable"]
  GP["Pico 3.3 V input with pull-up"] --> P3["Seat sense 3"] --> L["Independent jumper on station"] --> P4["Seat sense 4"] --> G["Pico ground"]
```

1. **Seat and enable.** Remove the factory jumper between NPB pins 7 and 8. Use its isolated auxiliary circuit through the station cam and robot relay dry contact. Keep the charger's auxiliary wiring separate from Pico ground. The normally open station switch closes only after both power poles engage and opens early on departure. Measure its current against the switch's microload limits and adjust the cam with the actual connector. The independent seat loop on signals 3–4 works with a full pack. The NC robot inhibit retains the ability to charge with the main switch off after mechanical seating. On reset, inhibit motion and re-establish state before any release. A stuck switch or incomplete insertion must not enable a departure under load. [MEAN WELL remote control](https://www.meanwell.com/Upload/PDF/NPB-450/NPB-450-spec.pdf#page=13) · [Omron switch specification](https://omronfs.omron.com/en_US/ecb/products/pdf/en-d2f.pdf)
2. **Stop before withdrawing.** Energize the inhibit relay while mechanically seated. Confirm actual branch current has fallen below a calibrated release threshold for the measured settling time. A Pololu 5230 on the robot charge lead gives a 3.3 V-compatible analog output centered at 1.65 V. Wire its current path with appropriate heavy conductors and reserve a Pico ADC input. Check zero offset and polarity at known current. VE.Direct on the SmartShunt supplies battery state of charge and **net** current. A running computer can consume current supplied by the charger even when the shunt reads zero. Hold position on missing data, pilot bounce or timeout. [Pololu 5230](https://www.pololu.com/product/5230) · [Victron SmartShunt operation](https://www.victronenergy.com/media/pg/SmartShunt/en/operation.html)
3. **Protect both faces.** Cover or recess opposite polarities and mechanically key them. The battery-side 20 A fuse protects the charge branch against a battery-fed fault and belongs close to its source. Route the charger negative to the load side of the shunt. Bench-test the proposed reverse-blocking module for polarity, reverse leakage, hot soak and drop at 13.5 A. Pololu 5389 (4–60 V, 25 A) is a documented, lower-cost candidate. Check its assembled behavior and battery detection before substitution. With the remote loop open, record station open-circuit voltage, loaded voltage, available energy and decay after inhibit and AC restoration. “Stop charging” defines the control input. The terminal energy needs separate measurement. [Charger specification](https://www.meanwell.com/Upload/PDF/NPB-450/NPB-450-spec.pdf) · [Pololu 5389](https://www.pololu.com/product/5389/specs)
4. **Prove startup and separation.** Test cold plug, AC return, partly charged and full packs, BMS asleep, and charge-temperature lockout using the battery maker's procedures. MEAN WELL specifies a battery-presence check within five seconds of power-on. An absent battery stops output. After connection the manual calls for restart or a remote off/on cycle. The 24 V model also has 16 V low-battery protection. A blocking diode can hide a healthy pack and a sleeping BMS may present only a few volts. A permanent resistor across it exposes battery voltage on the robot face. Keep any required sensing or precharge path **switched after mechanical seating** and current-limited. Size it from measured capacitance, voltage difference, detect-current threshold, pulse energy and resistor rating. If the charger cannot start or inhibit reliably, keep unattended charging deferred. Measure how far the robot can retreat between pilot opening and loss of power contact under the fastest credible separation. Add a station-side rated DC disconnect or captive release if the measured shutdown time exceeds that window. [MEAN WELL NPB/NPP manual, §8.1](https://www.meanwellusa.com/Upload/PDF/NPB%2CNPP-E.pdf#page=38) · [Dock test plan](docs/footprint/docking.md#bench-and-floor-tests)
5. **Historical TE option.** TE rates the two power poles at 35 A on 10 AWG or 40 A on 8 AWG. The reference harness uses two 2390328-1 sockets and two 2390329-1 pins on 10 AWG. Both kits include the signal mating faces. Use one 794192-1 rear housing and four 1-794219-0 22–26 AWG harness contacts on each side for the four signal wires. TE specifies DMC M305 with TP1846 positioner for the power crimps. The two-pole version has no guaranteed first-make/last-break power pole. The cam supplies the mechanical sequencing. [TE application and tooling](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=114-160271&DocType=Specification+Or+Standard&PartCntxt=2399991-1) · [TE electrical and mechanical specification](https://www.te.com/commerce/DocumentDelivery/DDEController?Action=srchrtrv&DocFormat=pdf&DocLang=English&DocNm=108-160493&DocType=Specification+Or+Standard&PartCntxt=2399991-1)

## Voltage headroom

The 24 V DM-J4310-2EC V1.1 and V1.2 manuals specify 24–28 V operation, 20 V minimum and 28 V maximum. The configurable 32 V fault threshold cannot extend that rating. The proposed pack's charge specification reaches 29.2 V. Stage 5 checks the battery distribution with the wheel feed capped. Leave the battery-powered drive on hold until its supply and return-energy path are qualified. [Damiao revision manuals, pp. 7–8](https://github.com/dmBots/DM-J4310-2EC/tree/master/manual) · [LiTime charging and BMS limits](https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery)

Braking sends energy from the wheel drives back onto their local DC rail. A full or cold pack, an open contactor and a source-only converter can all remove the return path. With the load supported, verify the downstream energy sink and transient margin on a current-limited source or dummy load before increasing kinetic energy. Capture the peak at the motor terminals on starts, decels and power removal. Include wiring overshoot and meter uncertainty in the margin below 28 V. [Bench and mobile power paths](docs/footprint/chassis.md)

## Mistakes that damage hardware

1. CAN high and low, or power, swapped in an XT30(2+2) cable.
2. Plugging or unplugging motor, stepper or driver connectors with power on.
3. The stepper driver's signal switch on 5 V while a 24 V signal is connected.
4. Driving the brake coil straight from the driver's BRK output, leaving out the series resistor, or leaving out the flyback diodes.
5. Pressing "Set" in DM_Tools with more than one motor connected.
6. Enabling charging before checking the measured pack profile, the remote-stop circuit and isolation of the 24 V drive loads.
7. A wiring slip on the Pi's 5 V header pins, or 5 V logic on the Pi's UART pin.
8. Motor current sharing the Pi's supply wiring. Keep motor and logic branches separate, provide a full-current return to each supply and establish how an isolated output references the signal bus.

## Sources

- [Damiao DM-J4310-2EC revision-specific manuals](https://github.com/dmBots/DM-J4310-2EC/tree/master/manual)
- Damiao DM-J4340P-2EC manual: https://f.foxtech.com/manual/DM-J4340P-2EC.pdf
- [Seeed Damiao setup guide](https://wiki.seeedstudio.com/damiao_series/) · [Revision-specific supply limits used for this chassis](docs/footprint/chassis.md)
- Seeed B601-DM getting started: https://wiki.seeedstudio.com/rebot_b601_dm_getting_started/
- Seeed B601-DM with LeRobot: https://wiki.seeedstudio.com/rebot_arm_b601_dm_lerobot/
- Seeed arm hardware and parts list: https://github.com/Seeed-Projects/reBot-DevArm/blob/main/hardware/reBot_B601_DM/readme.md
- Arm drops on power loss: https://github.com/Seeed-Projects/reBot-DevArm/issues/91
- HEI ReBot Lift parts list: https://github.com/lipengdong/hei-rebot-lift/blob/main/hardware/HEI_ReBot_Lift_BOM.md
- [StepperOnline 23HS30-5004D-E1000-B280 motor and brake](https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-2-0nm-283-28oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs30-5004d-e1000-b280)
- StepperOnline CL57T-V41 (24 to 48 V in its title): https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41
- CL57T kit manual (label and connector pins): https://manuals.plus/asin/B0C693HJTL.pdf
- CL42T V4.1 manual (input levels, brake output): https://forum.linuxcnc.org/media/kunena/attachments/36700/CL42T-V41Manual2.pdf
- [TE Kilovac LEV100A5ANG and series sheet](https://www.te.com/en/product-9-1618389-8.html)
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
