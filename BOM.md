# Parts for the 24 × 22 in LeGrosKiwi

The 24 × 22 in side-lift build uses a fresh 18 mm deck, four ordered wheel modules and a rear guided dock. The build manual draws its shopping lists from this ledger. [Source CSV](bom.csv) · [Build manual](instructions/index.html) · [Deck and dock dimensions](docs/footprint/fit.md)

Prices are in US dollars. The stop controls, docking interface and side-lift basket were reviewed on 1 December 2026. Other prices are from 24–25 November 2026. Freight, tax, fabrication and unpriced items are additional. [Side-lift hardware](docs/lift/README.md) · [Mobile power requirements](WIRING.md#voltage-headroom)

## How to read it

- **Status** records the prototype builder's inventory and buying plans. When planning your own build, count the parts and tools you already have against the quantities for each stage.
- **How sure** says how far to trust the row: a *checked listing* is a specific product whose page was read; *no listing picked* means what to get is known but no product has been chosen; *not settled* means it depends on a choice or a measurement that has not been made.
- **Stages 1 to 5 have written instructions**, and their rows cover every part, wire, connector and tool those instructions use.
- **Stages 6 to 12 are not written yet.** Their rows list the main parts from the design, including items already bought for the prototype. Defer new purchases until each stage specifies its wiring, connectors and fit checks.

## Money

| | Parts and tools |
|---|---|
| Bought or ordered | $4,291.13 |
| Buy for this stage | $637.64 |
| Do not buy yet | $1,801.31 |
| **Compact build, priced purchases** | **$6,730.08** |

13 compact-build rows still need a price, excluding items on hand. Allow for runner and strap hardware, the removable upper tray, qualified mobile actuator power and the fitted dock adapters and wiring. Totals include the $12 allowance for loose lugs if the crimper kit lacks the required sizes.

| Stage | Total with a price | Still to buy now |
|---|---|---|
| 1. One motor on the bench | $675.84 | $0.00 |
| 2. One wheel module | $1,155.32 | $25.00 |
| 3. Four wheel modules | $25.00 | $0.00 |
| 4. Deck and first drive | $30.89 | $30.89 |
| 5. Battery power | $581.75 | $581.75 |
| 6. Stop button | $234.98 | $0.00 |
| 7. Raspberry Pi on board | $371.15 | $0.00 |
| 8. Lidar | $74.99 | $0.00 |
| 9. Charging dock | $304.49 | $0.00 |
| 10. Lift | $814.10 | $0.00 |
| 11. Arm and cameras | $2,461.57 | $0.00 |

## Stage 1: One motor on the bench

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Wheel motor, Damiao DM-J4310-2EC, 24 V (each box has a short cable: motor plug, two thick power wires, two thin signal wires) | 4 | $133.99 | [Seeed, US warehouse](https://www.seeedstudio.com/Damiao-4310-Actuator-Motor-p-6823.html) | Bought or ordered | checked listing | Stage 1 uses one; stages 2 and 3 use all four. |
| 24 V power supply, Seeed Power Adapter Kit for B601-DM, with mains cord and XT60-to-XT30 cable | 1 | $65.99 | [Seeed, US warehouse](https://www.seeedstudio.com/Power-Adapter-Kit-for-reBot-Arm-B601-DM-p-6874.html) | Bought or ordered | checked listing | Bench supply for wheel tests in Stages 1 to 4 and separate arm commissioning. The mobile branches require qualified supplies. |
| USB-CAN board, Damiao (Seeed USB2CAN driver board) | 1 | $15.00 | [Seeed, China warehouse](https://www.seeedstudio.com/DM-CAN-USB-Driver-Borad-p-6706.html) | Bought or ordered | checked listing | Allow for shipping from China. This one stays with the wheels; the arm brings its own. |
| XT30 leads, 5 pairs, 16 AWG, 10 cm, tinned ends | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B09LYHHS9J) | Bought or ordered | checked listing | One lead joins the supply's yellow cable to the motor's short cable. |
| Lever connectors, Wago 221, 28-piece set | 1 | $21.45 | [Amazon](https://www.amazon.com/dp/B0CJ5QF3VX) | Bought or ordered | checked listing | Spare set. The 36-piece set also covers the build. |
| Lever connectors, Wago 221, 36-piece set (sixteen 2-way, twelve 3-way, eight 5-way) | 1 | $26.45 | [Amazon](https://www.amazon.com/dp/B08W3QXN9B) | Bought or ordered | checked listing | Two 2-way connectors are used in stages 1 to 5. |
| USB-C data cable with a USB-A plug | 1 |  |  | On hand | checked listing | Use a USB cable that carries data. |
| Thin 2-pin lead, GH1.25, for the USB-CAN board's signal socket | 1 | $2.00 | [Foxtech](https://store.foxtech.com/damiao-joint-motor-cables/) | Do not buy yet | not settled | Only needed if the motor's short cable does not already end in this plug. Decide from a photo of that cable. Foxtech sells two kinds, 'reverse' and 'same-side'; which is right is not confirmed. |
| Power strip with its own on/off switch *(tool)* | 1 |  |  | On hand | checked listing | The builder has a TESSAN tower power strip. Check that the strip has its own on/off switch. |
| Painter's tape *(tool)* | 1 |  |  | On hand | checked listing | Flags and labels. |
| Laptop (Windows or Linux) or the Raspberry Pi 5 *(tool)* | 1 |  |  | On hand | checked listing | Linux is the motor software's main platform. The Raspberry Pi 5 is in stage 7's list. |

## Stage 2: One wheel module

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Omni wheel, Nexus 152 mm double aluminium, 14085 | 4 | $83.47 | [RobotShop](https://www.robotshop.com/products/152mm-omnidirectional-wheel) | Bought or ordered | checked listing | RobotShop explicitly identifies the ordered RB-Nex-10 as Nexus 14085. Its prose disagrees with Nexus on width. Use the maker's drawing and measure one wheel before printing. |
| Bearings 6907-2RS, pack of 10 | 1 | $21.99 | [Amazon](https://www.amazon.com/dp/B09D2DRQ88) | Bought or ordered | checked listing | Four used. |
| M3 x 10 countersunk screws, 160 | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B0GDWC5T1D) | Bought or ordered | checked listing | 24 used: motor to wheel mount. |
| M3 x 25 socket head screws, 60 | 1 | $7.19 | [Amazon](https://www.amazon.com/dp/B0DJQGF665) | Bought or ordered | checked listing | 24 used: hub adapter to motor. |
| M5 x 35 socket head screws, 60 | 1 | $8.55 | [Amazon](https://www.amazon.com/dp/B0GHN7JPL8) | Bought or ordered | checked listing | Use 24 for the four wheels and 16 for the four pod-to-deck joints. Four stand bolts can come from the remaining 20 after checking the fitted grip. |
| M5 heat-set inserts, short, ruthex RX-M5Sx5.8, 50 | 1 | $7.99 | [Amazon](https://www.amazon.com/dp/B09MTRT9T7) | Bought or ordered | checked listing | 24 used. The standard 9.5 mm insert is too long for the hub. |
| Thread-locker, Loctite 243, 6 ml | 1 | $10.49 | [Amazon](https://www.amazon.com/dp/B004L439FE) | Bought or ordered | checked listing | On the M3 screws into the motors. |
| Screw kit M2 to M6, Hapric, 2,160 pieces | 1 | $24.99 | [Amazon](https://www.amazon.com/dp/B0FK9THQ3D) | Bought or ordered | checked listing | Supplies 16 sets of M5 nuts, flat washers and lock washers for Stage 4 plus hex keys. Use suitable surplus fixings for the dock and camera after checking their grip. |
| PETG filament, Bambu Lab, 1 kg with spool, black | 2 | $20.99 | [Amazon, Bambu Lab Store](https://www.amazon.com/dp/B0GS568LQ1) | Bought or ordered | checked listing | Two PETG spools ordered. Print the pods, hubs, keel, fixed overview bracket and Seeed's D405/305 wrist mount. Check the wrist mount's clamp fit and stiffness with the chosen material. The TE dock stand and holder remain reference shapes. |
| 3D printer, Bambu Lab P2S Combo *(tool)* | 1 | $649.99 | [Amazon](https://www.amazon.com/dp/B0FT818HCH) | Bought or ordered | checked listing |  |
| Soldering iron, for the heat-set inserts *(tool)* | 1 |  |  | On hand | checked listing | The prototype has a Hakko FX888DX soldering station. A heat-set insert tip is optional. |
| Calipers, or a steel rule that reads millimetres *(tool)* | 1 | $15.00 | any | Buy for this stage | no listing picked | Skip if you have one. |
| C-clamp, 6 in *(tool)* | 1 | $14.28 | [Amazon](https://www.amazon.com/dp/B0000CCXVU) | Bought or ordered | checked listing | Holds a wheel module to the bench for its powered test. |
| Craft knife and flush cutters *(tool)* | 1 | $10.00 | hardware store | Buy for this stage | no listing picked | Removing print supports. Skip if you have them. |

## Stage 3: Four wheel modules

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Motor-to-motor cables, 50 cm, an XT30(2+2) plug on both ends: M5Stack PwrCAN Cable A146-B, pack of 2 | 2 | $12.50 | [M5Stack store](https://shop.m5stack.com/products/pwrcan-cable-for-module) | Bought or ordered | checked listing | Two two-cable packs ordered, three links fitted and one spare. Verify motor socket keying, pinout and power continuity with a meter. The 500 mm leads use 18 AWG power and a twisted 26 AWG data pair. Tie excess length along the compact deck clear of the wheels. |

## Stage 4: Deck and first drive

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Plywood, 18 mm (3/4 in), 24 x 24 in | 1 | $15.89 | hardware store | Buy for this stage | no listing picked | Cut a fresh 609.6 x 558.8 mm deck from this 24 x 24 in blank. Measure the thickness against the 18 mm drawing. Retain the 50.8 mm rip for the battery runners if it can be machined flat to 10 mm. |
| 2 x 4 stud, 8 ft | 2 | $5.00 | hardware store | Buy for this stage | no listing picked | Stage 4 test stands and Stage 5 front, side and temporary rear battery stops share this stock with the Stage 9 guides. Make two 117.05 x 19 x 89 mm guides. Taper the outer face to 8 mm over the final 45 mm at the mouth. Keep the inner faces intact. |
| Cable ties, small | 1 | $5.00 | hardware store | Buy for this stage | no listing picked |  |
| Drill and a 5.5 mm bit (7/32 in is the nearest inch size) *(tool)* | 1 |  |  | Buy for this stage | no listing picked | Skip if you have them. |
| Saw for plywood, square, tape measure, pencil, awl, sandpaper, string, a scrap board to drill into *(tool)* | 1 |  |  | Buy for this stage | no listing picked | Skip what you have. |
| 8 mm spanner or socket (M5 nuts) *(tool)* | 1 |  |  | Buy for this stage | no listing picked | An adjustable spanner also does stage 5. |

## Stage 5: Battery power

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Battery, LiTime 24 V 50 Ah LiFePO4 with Bluetooth | 1 | $267.74 | [Amazon](https://www.amazon.com/dp/B0D94441RH) | Buy for this stage | checked listing | Group 24 Bluetooth version, 260 x 168 x 211 mm. Confirm the delivered case supports both runners and the lugs clear the strap. The Stage 5 battery test keeps actuator power disconnected. |
| Battery monitor, Victron SmartShunt 500 A (thin red lead with fuse is in its box) | 1 | $100.30 | [Amazon](https://www.amazon.com/dp/B0856PHNLX) | Buy for this stage | checked listing |  |
| Fuse block, Blue Sea 5025, 6 circuits with negative bus | 1 | $37.40 | [Amazon](https://www.amazon.com/dp/B000THQ0CQ) | Buy for this stage | checked listing |  |
| Main switch, Blue Sea m-Series on/off | 1 | $27.56 | [Amazon](https://www.amazon.com/dp/B00445KFZ2) | Buy for this stage | checked listing |  |
| Main fuse holder with 40 A fuse, Scosche | 1 | $12.99 | [Amazon](https://www.amazon.com/dp/B072JHSW5J) | Buy for this stage | checked listing | Candidate only. Verify DC voltage rating of holder and fuse, fuse interrupt rating at the pack fault current, and clamp suitability before purchase or connection. |
| Blade fuse assortment, 1 to 40 A | 1 | $7.19 | [Amazon](https://www.amazon.com/dp/B0B18NVT5Z) | Buy for this stage | checked listing | 15 A shown for the unloaded distribution branch. Size the mobile wheel protection to the qualified supply and weakest conductor or contact. Keep raw pack leads isolated from motors. |
| 8 AWG silicone wire, 10 ft red and 10 ft black | 1 | $23.99 | [Amazon](https://www.amazon.com/dp/B0BYJRDT19) | Buy for this stage | checked listing | The five heavy leads use about 1.7 m; the rest is for stages 6 and 9. |
| 14 AWG silicone wire, 20 ft red and 20 ft black | 1 | $19.98 | [Amazon](https://www.amazon.com/dp/B01AO7586O) | Buy for this stage | checked listing | Branches from the fuse block. |
| 8 AWG lugs: 2 with 5/16 in (M8) holes, 4 with 3/8 in (M10) holes, 2 with #10 holes | 1 | $12.00 | not picked | Buy for this stage | no listing picked | Allowance if the crimper kit lacks the required sizes. Check its included 78 lugs before ordering a separate set. Deduct $12 if the kit supplies all eight. |
| Insulated ring terminals, blue (16 to 14 AWG), #8 hole | 1 | $8.00 | not picked | Buy for this stage | no listing picked | Two used at the fuse block. |
| Battery strap, 1 in x 48 in | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B0D46WHNXS) | Buy for this stage | checked listing |  |
| Strap loops, 1 in, stainless | 1 | $5.82 | [Amazon](https://www.amazon.com/dp/B0GQ3PYQN6) | Buy for this stage | checked listing | Two strap eyes are fitted to the tops of the two side stops. Check the package contains both. Provide dedicated fastenings for the actual strap load. |
| Wood screws, 4 x 50 mm | 1 | $6.00 | hardware store | Buy for this stage | no listing picked | For front/side and temporary rear wood stops. Check screw length against each actual grip. Short runner and strap-eye hardware appears separately. |
| Lug crimper with 78 lugs and heat-shrink, for 10 to 1/0 AWG *(tool)* | 1 | $23.79 | [Amazon](https://www.amazon.com/dp/B0BCDSNWKS) | Buy for this stage | checked listing |  |
| Ratchet crimper for insulated terminals *(tool)* | 1 | $20.00 | not picked | Buy for this stage | no listing picked |  |
| Multimeter *(tool)* | 1 |  |  | On hand | checked listing |  |
| Wire cutters and strippers; heat gun or lighter; adjustable spanner; screwdriver *(tool)* | 1 |  |  | Buy for this stage | no listing picked | The prototype already has a Wera screwdriver set and an electric screwdriver. Check which other tools you need. |
| Battery runner and strap-eye fixings | 1 |  | Fit to the deck | Buy for this stage | no listing picked | One fitted set. Machine two 130 x 20 x 10 mm flat birch runners from the deck rip or suitable scrap. Recess runner heads and keep screw tips clear below. Fit separate strap-eye hardware. Buy only missing hardware after checking the Stage 2 assortment. |
| Mobile actuator supply and braking-energy hardware | 1 |  | Qualify against actuator and pack | Do not buy yet | not settled | Stationary Stage 5 distribution test uses no powered wheels. For mobile operation select wheel conditioning and an energy sink, plus a qualified arm supply when fitted. Count any shared device once and allow for its enclosure, wiring and cooling. |

## Stage 6: Stop button (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Contactor, 24 V coil, 100 A, sealed (HCZ02-100F-24P) | 1 | $27.99 | [Amazon](https://www.amazon.com/dp/B0F6C17P91) | Do not buy yet | not settled | Historical candidate. DC breaking and linked feedback remain unverified. The TE LEV100A5ANG alternative has no auxiliary contact. Qualify redundant final DC switching and external-device monitoring before selecting either. |
| Emergency-stop button, 22 mm, two normally closed contacts, pack of 2 | 1 | $11.99 | [Amazon](https://www.amazon.com/dp/B07R8PTTDX) | Do not buy yet | checked listing | Verify direct-opening contacts and mechanical latch on the actual device. Both NC channels feed the hardwired safety monitor. |
| Inline blade fuse holder, for the 5 A logic fuse | 1 | $6.00 | not picked | Do not buy yet | no listing picked |  |
| 18 AWG wire, red and black | 1 | $12.00 | not picked | Do not buy yet | no listing picked | Coil and logic wiring here and in stage 7. |
| 8 AWG lugs to fit the contactor's studs | 2 |  | not picked | Do not buy yet | not settled | Size known only when the contactor is in hand. |
| Diodes 1N4007 and resistors 100 k and 10 k, small pack | 1 | $10.00 | not picked | Do not buy yet | no listing picked | Resistors are candidate diagnostic bus-divider values. Use each selected coil manufacturer's suppression arrangement and measure turn-off time. A plain diode can delay contact opening. |
| Two-channel emergency-stop monitoring relay, DOLD UF6925-22-DC8-36 | 1 | $167.00 | [AutomationDirect](https://www.automationdirect.com/adc/shopping/catalog/safety/safety_relay_modules/2-channel_e-stop_-z-_safety_gate_relays/uf6925-22-dc8-36) | Do not buy yet | checked listing | Reference candidate only. 8–36 V DC, 140 g. Configure monitored manual RESET and cross-fault detection. A separate hardwired START and monitored final contactors are required. Stage 6 requires a validated circuit. |
| Monitored RESET and separate physical START, contactor feedback and mounting parts | 1 |  | not picked | Do not buy yet | not settled | Allow for pushbuttons, anti-repeat/zero-voltage START circuit, monitored final switching devices and feedback, DIN mounting, terminals and leads. Additional hardware and price depend on the validated Stage 6 design. The mass budget carries a provisional 100 g controls allowance and must be reweighed. |

## Stage 7: Raspberry Pi on board (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Raspberry Pi 5, CanaKit Starter Kit PRO (8 GB, 128 GB card, case, power supply) | 1 | $259.99 | [Amazon](https://www.amazon.com/dp/B0CRSNCJ6Y) | Bought or ordered | checked listing |  |
| 5 V supply for the Pi from the battery, 8 to 32 V in, 5 A, USB-C | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B0CRVW7N2J) | Do not buy yet | not settled | A generic part that needs a load test. The alternative is Pololu's D36V50F5 at $44.95. |
| Raspberry Pi Pico with headers | 1 | $12.19 | [Amazon](https://www.amazon.com/dp/B08X7HN2VG) | Do not buy yet | checked listing | Reads the stop button and, later, runs the lift. |
| Relay modules, 3.3 V drive, 10 A at 30 V DC, pack of 10 | 1 | $12.99 | [Amazon](https://www.amazon.com/dp/B09SZ71K4L) | Do not buy yet | checked listing | Two modules are provisioned for enable and charge inhibit. Stage 10 has its own brake relay. |
| Powered USB hub, 5 V input | 1 | $25.00 | not picked | Do not buy yet | no listing picked | The Pi runs out of USB sockets once the cameras go on. |
| VE.Direct to USB cable, Victron, for the battery monitor | 1 | $30.00 | not picked | Do not buy yet | no listing picked | Lets the Pi read the battery. |
| Micro-USB cable for the Pico | 1 | $5.00 | not picked | Do not buy yet | no listing picked |  |
| Nylon standoffs, M2.5, 350 pieces | 1 | $9.99 | [Amazon](https://www.amazon.com/dp/B0CKBWQSNY) | Do not buy yet | checked listing | For small boards in the two service bays. The removable upper tray needs separate structural feet and hardware. |
| Jumper wires for the Pico's pins | 1 | $7.00 | not picked | Do not buy yet | no listing picked |  |
| Removable electronics tray, feet and retention hardware | 1 |  | Fit to installed devices | Do not buy yet | not settled | The mass budget assumes one 230 x 120 x 6 mm plywood tray blank and structural feet, attachments, panel and covers. The two 60 mm equipment reservations lie at z140-200 and z215-275 mm. The tray spans z209-215. Locate devices, cooling, fuse access and cable bends before choosing or drilling the hardware. |

## Stage 8: Lidar (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Lidar, RPLIDAR C1, with its USB adapter and cable | 1 | $74.99 | [Amazon](https://www.amazon.com/dp/B0CMTXV5RC) | Do not buy yet | checked listing | Nothing uses it until navigation software is written. |

## Stage 9: Charging dock (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Charger, Mean Well NPB-450-24 | 1 | $134.90 | [DigiKey](https://www.digikey.com/en/products/detail/mean-well-usa-inc/NPB-450-24/22119249) | Do not buy yet | checked listing | Bench-test pack-only at 28.8 V two-stage fixed CC/CV. Verify actual pack, output, inhibit and reverse block before integration. Drives need qualified supplies. |
| Pololu 5230 isolated 3.3 V charge-branch current sensor | 1 | $8.95 | [Pololu](https://www.pololu.com/product/5230) | Do not buy yet | checked listing | Reads actual connector current before undocking. Cross-check with a calibrated meter. |
| D2F-01FL2-D microload SPDT roller switch for station full-seat pilot | 1 | $4.23 | [DigiKey](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/D2F-01FL2-D/368436) | Do not buy yet | checked listing | Separate normally open cam switch in the remote-enable circuit. Verify switching current and release timing. |
| Ideal diode module, 50 A, 9 to 80 V | 1 | $13.99 | [Amazon](https://www.amazon.com/dp/B0DDJFBF3B) | Do not buy yet | not settled | Thinly reviewed. Needs a bench test at 15 A. |
| Inline fuse holder for the 20 A charge fuse | 1 | $6.00 | not picked | Do not buy yet | no listing picked |  |
| Rear camera, innoMaker 1080p USB, 32 x 32 mm board | 1 | $18.99 | [Amazon](https://www.amazon.com/dp/B0CNCSFQC1) | Do not buy yet | checked listing | For docking. |
| Plywood, 12 mm (1/2 in), 2 x 2 ft | 1 | $12.00 | hardware store | Do not buy yet | no listing picked | Cut the anchored station baseboard to 220 x 259 mm. The side lift uses the separately listed aluminum arm shelf. The compact upper electronics tray uses its own 6 mm blank. |
| Heat-set inserts, ruthex assortment M2 to M5 | 1 | $23.99 | [Amazon](https://www.amazon.com/dp/B08K1BVGN9) | Do not buy yet | checked listing | Two M5 inserts for the keel and small inserts for camera interfaces. Check actual insert lengths before cutting. The wheel hubs use the short M5 inserts already ordered. |
| Rear battery stop extensions and their fasteners | 1 |  | Project stock or local supplier | Do not buy yet | no listing picked | Two finished 26 x 6 x 28 mm inserts on the rear stand plus their attachments. Allow for aluminum offcut if unavailable. The two inserts replace the temporary rear wood stop when the dock is fitted and leave space for the cable tail. |
| Anderson BMPP10-45P floating station plug shell kit | 1 | $29.43 | [DigiKey](https://www.digikey.com/en/products/detail/anderson-power-products-inc/BMPP10-45P/13150588) | Do not buy yet | checked listing | Station half with spring-mount hardware and retaining pins. Fit the keyed housings and spacers to the assembly drawing. |
| Anderson BMPP10-45R robot receptacle shell kit | 1 | $20.43 | [DigiKey](https://www.digikey.com/en/products/detail/anderson-power-products-inc/BMPP10-45R/10650317) | Do not buy yet | checked listing | Robot half with hardware and retaining pins. Register the pilot board to the power face and check the cable exit behind it. |
| Anderson 1399G1 short spacer with retaining hole | 12 | $0.901 | [DigiKey](https://www.digikey.com/en/products/detail/anderson-power-products-inc/1399G1/10650505) | Do not buy yet | checked listing | Six spacers in each 2 x 4 shell with two populated power positions. US 10-piece pricing tier gives $10.81 for twelve. |
| Powerwerx EX-12-1, 1 ft, 12 AWG two-ended Powerpole cable | 1 | $8.99 | [Powerwerx](https://powerwerx.com/powerpole-extension-cable-12-awg-1-ft) | Do not buy yet | checked listing | Split once for one terminated two-pole tail on each side. Verify the supplied housings, contact plating, retention and mating force before installation. |
| Adafruit 394 P75-LM3 low-current pilot probes, pack of ten | 1 | $7.50 | [Adafruit](https://www.adafruit.com/product/394) | Do not buy yet | checked listing | Fit four probes on the guarded station pilot board. Six spares. Check pilot timing and stroke with the hardware seat switch. |
| Mill-Max 2036-0-57-15-00-00-03-0 pilot target pad | 4 | $1.07 | [DigiKey](https://www.digikey.com/en/products/detail/mill-max-manufacturing-corp/2036-0-57-15-00-00-03-0/14307094) | Do not buy yet | checked listing | Four 6 mm targets on the robot, for the two isolated signal loops. |
| Dock adapters, pilot boards, guards and installation hardware | 1 |  | Fit to the mating pair | Do not buy yet | not settled | Two adapter faces and two pilot boards, seat-switch cam, mechanical thrust stop, guide and station anchors, strain reliefs and fitted branch wire and terminations beyond the short tails. Select after measuring full float, mated depth and cable bend. |

The Anderson shells, spacers, power cable and four pilot contacts per face cost **$81.44**. Shared station and robot components add **$223.05** in priced purchases. The drawings retain the TE mating datum. Fit the Anderson plates, leads, guards and full-seat cam to the delivered pair. [Dock details](docs/footprint/docking.md)

### TE reference option

The following rows belong only to the TE comparison. They add **$278.79** to the shared parts, giving **$501.84** for a TE Stage 9 before crimping or tooling. Compact purchase totals above use the Anderson rows.

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Charging connector, robot side, TE 2399991-1 | 1 | $98.65 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/2399991-1/16718087) | Do not buy yet | checked listing | Reference CAD. Defer until charger and lower-cost rear docking fixture trials. |
| Charging connector, dock side, TE 2399992-1 | 1 | $101.02 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/2399992-1/16718105) | Do not buy yet | checked listing | Floating plug. Stage 9 TE prices reviewed 2026-12-01. |
| TE 2390328-1 robot power socket | 2 | $11.59 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/2390328-1/16681003) | Do not buy yet | checked listing | 10 AWG crimp for the reference design. |
| TE 2390329-1 station power pin | 2 | $16.89 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/2390329-1/17878782) | Do not buy yet | checked listing | 10 AWG crimp for the reference design. |
| TE 794192-1 rear signal plug housing | 2 | $2.36 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/794192-1/332860) | Do not buy yet | checked listing | One on each side of the TE assembly. |
| TE 1-794219-0 signal crimp socket | 8 | $0.68 | [DigiKey](https://www.digikey.com/en/products/detail/te-connectivity-amp-connectors/1-794219-0/1860732) | Do not buy yet | checked listing | Four populated signal positions per side, 22–26 AWG. |
| Qualified crimps or borrowed tooling for the TE reference harness *(tool)* | 1 |  | [DMC](https://dmctools.com/m305) | Do not buy yet | not settled | TE reference only. Obtain a harness quote or borrow the specified tools. DMC M305 plus TP1846 positioner were listed at $1900 new. Crimps and tooling are unpriced. |
| 10 AWG wire, red and black, 1 m each | 1 | $12.00 | not picked | Do not buy yet | no listing picked | TE reference harness only. Its terminals accept 8 or 10 AWG. The compact Anderson basket includes a 12 AWG cable with two terminated ends. |

## Stage 10: Lift (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| VEVOR HGR20 1000 mm twin rails and four guide blocks, RM1605 screw and BK12/BF12 bearings | 1 | $119.90 | [VEVOR US](https://www.vevor.com/linear-guide-rail-c_10531/2x-linear-rail-hgr20-1000mm-4x-blocks-ballscrew-rm1605-1000mm-bf12-bk12-cnc-set-p_010531549953) | Do not buy yet | checked listing | ZXDGTZHGR20-10001V0. Confirm supplied nut housing, journal diameter, rail pattern, block threads and shim height before machining the interfaces. |
| 23HS30-5004D-E1000-B280 closed-loop NEMA23 brake motor | 1 | $68.10 | [StepperOnline, China stock](https://www.omc-stepperonline.com/s-series-nema-23-closed-loop-stepper-motor-2-0nm-283-28oz-in-with-2-8nm-396-51oz-in-electromagnetic-brake-23hs30-5004d-e1000-b280) | Do not buy yet | checked listing | Drive. One assembly, 20 listed China. Selected motor. 5 A phase, 8 mm shaft, 136.5 mm, 2.8 Nm brake. |
| CL57T-V41 drive and tuning cable | 1 | $36.39 | [StepperOnline, China stock](https://www.omc-stepperonline.com/closed-loop-stepper-driver-v4-1-0-8-0a-24-48vdc-for-nema-17-23-24-stepper-motor-cl57t-v41) | Do not buy yet | checked listing | Drive. One unit, 497 listed China. Stage 10 driver, 18-50 V. US warehouse costs $13.70 more. |
| CE2-M2-20 motor and encoder cable pair | 1 | $10.86 | [StepperOnline, China stock](https://www.omc-stepperonline.com/1-7m-67-awg20-motor-and-encoder-extension-cable-kit-for-nema-23-and-24-closed-loop-stepper-motors-ce2-m2-20) | Do not buy yet | checked listing | Drive. One kit, 83 listed China, 1.7 m. Mating GX16 and DB15 cable to bare end / terminals. Brake pigtail separate. |
| MH2530-8-10 8 mm x 10 mm jaw coupling | 1 | $3.60 | [StepperOnline, China stock](https://www.omc-stepperonline.com/8mm-10mm-flexible-jaw-coupling-25x30mm-cnc-stepper-motor-shaft-coupler-mh2530-8-10) | Do not buy yet | checked listing | Drive. One coupling, 32 listed in China. Ø25 x L30, rated 6 Nm. Verify direct drive journal/bore. Stage 10 coupling substitute. |
| SD-15B-24, enclosed 24 V brake DC/DC regulator | 1 | $15.20 | [DigiKey](https://www.digikey.com/en/products/detail/mean-well-usa-inc/SD-15B-24/7706483) | Do not buy yet | checked listing | Drive. One 15 W regulator; 201 listed. 18 to 36 V input, 24 V/625 mA output. Replaces series resistor. |
| G2R-1-E DC24 brake relay | 1 | $6.49 | [DigiKey](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/G2R-1-E-DC24/154284) | Do not buy yet | checked listing | Drive. One relay; 3703 listed. Use NO contact. 21.8 mA coil, PCB mount. Replaces the unqualified shared relay board only for the brake. |
| 1N4007-TP flyback rectifier | 2 | $0.24 | [DigiKey](https://www.digikey.com/en/products/detail/mcc-micro-commercial-co/1N4007-TP/773694) | Do not buy yet | checked listing | Drive. Sold singly. One per coil (relay and brake); take two from planned Stage 5/6 pack if available. |
| SN74ACT244N 5 V TTL-input buffer | 1 | $2.19 | [DigiKey](https://www.digikey.com/en/products/detail/texas-instruments/SN74ACT244N/13506972) | Do not buy yet | checked listing | Drive. One DIP20, 24 mA drive. Replaces planned AHCT125. Keep relay current out of this part. |
| Vishay 100 nF radial ceramic bypass capacitor K104K15X7RF5TH5 | 1 | $0.29 | [DigiKey](https://www.digikey.com/en/products/detail/vishay-beyschlag-draloric-bc-components/K104K15X7RF5TH5/286555) | Do not buy yet | checked listing | Drive. Sold singly. Mount directly across logic IC supply. |
| D2F-01FL2-D microload SPDT roller limit switch | 4 | $4.23 | [DigiKey](https://www.digikey.com/en/products/detail/omron-electronics-inc-emc-div/D2F-01FL2-D/368436) | Do not buy yet | checked listing | Drive. Aratas (formerly Omron), DigiKey D2F-01FL2-D-ND. Solder lugs, 100 mA max at 30 V DC. Two NC operational contacts use 5 V wetting and 3.3 V-compatible sensing, two NC directional gates. 734+ shown available. |
| Adafruit 1609 Perma-Proto board | 1 | $4.50 | [Adafruit](https://www.adafruit.com/product/1609) | Do not buy yet | checked listing | Drive. 83 in stock. One solder PCB for logic. Brake relay has non-DIP pin spacing; mount separately on insulating support/adapter with soldered, strain-relieved leads. |
| 16 AWG red/black wire, 25 ft, Wire-RB-16-25 | 1 | $12.49 | [Powerwerx](https://powerwerx.com/red-black-zip-cord-16-awg-25-ft) | Do not buy yet | checked listing | Wiring. One fixed chassis power harness stock length. Stage 10 wire substitution. Do not treat this as continuous-flex chain-rated wire. |
| 2 x 2 x 1/8 in 6061-T6 square tube, 96 in | 1 | $80.10 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/2-x-0-125-aluminum-square-tube-6061-t6-extruded/pid/14952) | Do not buy yet | checked listing | Structure. SKU 14952, select 96 in, two 1000 mm uprights. Two separate 48 in blanks at $45.42 each can ship shorter. |
| 1 x 1 x 1/8 in 6061-T6 square tube, 48 in | 1 | $26.12 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/1-x-0-125-aluminum-square-tube-6061-t6-extruded/pid/18014) | Do not buy yet | checked listing | Structure. SKU 18014. Two approximately 590 mm backstays plus saw kerf. |
| 1 x 1/4 in A36 steel flat bar, 96 in | 1 | $16.58 | [Online Metals](https://www.onlinemetals.com/en/buy/carbon-steel/0-25-x-1-carbon-steel-rectangle-bar-a36-hot-rolled/pid/10026) | Do not buy yet | checked listing | Structure. SKU 10026. Two 1000 mm rail nut strips plus four 12.7 x 25.4 x 6.35 clamp tap pads from the long offcut. Two separate 48 in blanks at $9.43 each. |
| 1.5 x 1.5 x 1/8 in 6061-T6 square tube, 48 in | 1 | $38.84 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/1-5-x-0-125-aluminum-square-tube-6061-t6-extruded/pid/14466) | Do not buy yet | checked listing | Structure. SKU 14466. Two 379 mm fore-aft tubes and two ~153 mm transverse tubes. One 48 in length covers cuts and kerfs. |
| 1.5 x 1.5 x 1/4 in 6061-T6 angle, 12 in | 1 | $12.54 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/1-5-x-1-5-x-0-25-aluminum-angle-6061-t6-extruded-structural/pid/980) | Do not buy yet | checked listing | Structure. SKU 980. Two 64 mm stay feet and two 22 mm motor-cap clips. Trim leg widths as drawn. |
| 3 x 3 x 1/4 in 6061-T6 equal angle, 12 in | 1 | $26.12 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/3-x-3-x-0-25-aluminum-angle-6061-t6-extruded-structural/pid/1000) | Do not buy yet | checked listing | Structure. SKU 1000. Cut 156 mm primary foot and one 38.1 mm bridge angle; trim bridge legs to 50.8 and 30 mm. Fit mating faces to the stock root radius. |
| 2 x 1/4 in A36 steel flat bar, 36 in | 1 | $15.27 | [Online Metals](https://www.onlinemetals.com/en/buy/carbon-steel/0-25-x-2-carbon-steel-rectangle-bar-a36-hot-rolled/pid/9600) | Do not buy yet | checked listing | Structure. SKU 9600. Two 76 x 39 ties, 108 x 44 and 108 x 39 hard stops, two 69 x 28 main backing plates, two 62 x 22 stay backers and fitted or welded service tang pieces. All mm. Use 6.35 mm thickness. |
| 6061-T651 plate, 1/4 x 12 x 36 in | 1 | $90.73 | [Grainger](https://www.grainger.com/product/Aluminum-Plate-6061-2ARH9) | Do not buy yet | checked listing | Structure. SKU 2ARH9. Shelf 214 x 382, carriage 187 x 226, two motor plates, 12 truck spacer layers 41 x 60, two toe clamps, four heel layers, moving chain tab 73 x 85. Verified 290 x 804 mm net cut layout with 3 mm kerfs. |
| Aluminum 0.040 in full-face shim blank, 12 x 12 in | 1 | $10.79 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/0-04-aluminum-sheet-6061-o/pid/23083) | Do not buy yet | checked listing | Structure. SKU 23083. Full-face heel and housing packing. Finish two layers of thick sheet stock to net ~1.30 mm at each clamp heel and ~1.70 mm at nut housing, or machine from larger 5052/6061 offcuts. Confirm real plate and mounting plane. |
| Clear polycarbonate, nominal 1/8 x 12 x 48 in | 1 | $22.49 | [eStreet Plastics](https://estreetplastics.com/clear-polycarbonate-lexan-125/) | Do not buy yet | checked listing | Guard. SKU 3001251248 nominal 3 mm. Cut rear shield 66 x 872 mm with reliefs, form coupling shell OD54/ID48 x 26.3 mm. Two 1.5 mm annular plate recesses with 0.3 mm diametral clearance locate the shell. Front nips need independent guarding. |
| HARD-DRAGCHAIN-1530 cable carrier, 1 m | 1 | $18.73 | [Maker Store USA](https://makerstore.cc/product/us-hard-dragchain-1530/) | Do not buy yet | checked listing | Chain. One carrier with both ends, in stock, 20 x 39 mm outside. Counted here for the arm cable run. Listed bend radius unpublished; mock up cable pack. |
| 2 x 2 x 1/4 in 6061-T6 angle, 12 in | 1 | $17.46 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/2-x-2-x-0-25-aluminum-angle-6061-t6-extruded-structural/pid/989) | Do not buy yet | checked listing | Structure. SKU 989. Cut 161 mm fixed chain bracket plus three 38.1 mm shelf angles = 275.3 mm plus kerfs. Trim angle legs. Fourth shelf angle uses the 3-inch foot offcut. |
| 1/8 in 5052-H32 sheet, 12 x 12 in | 1 | $27.71 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/0-125-aluminum-sheet-5052-h32/pid/4786) | Do not buy yet | checked listing | Structure. SKU 4786. Cut two main switch backplates (81 x 65 and 81 x 61 mm), four bent independently slotted carriers (each blank <=40 x 26), moving flag (formed ~63.25 x 31 x 24.5) and E-stop bracket. Sheet 3.175 mm, transfer bend allowances and adjust stop nut to actual stock. |
| 1/2 OD x .120 wall A513 DOM sleeve stock, 24 in | 1 | $9.97 | [Online Metals](https://www.onlinemetals.com/en/buy/carbon-steel/0-5-od-x-0-12-wall-x-0-26-id-carbon-steel-round-tube-a513-type-5-dom/pid/7760) | Do not buy yet | checked listing | Structure. SKU 7760. Four 23.3 mm motor standoffs retain 6.60 mm bore. Bore fourteen 12.7 mm OD M8 sleeves to 8.6 mm: two 44.45, four 19.05 and eight 31.75 mm. Net 512.3 mm plus 18 kerfs fits 609.6 mm. |
| 10 mm diameter 6061-T6 rod for M6 crush sleeves, 48 in | 1 | $12.96 | [Orange Aluminum](https://orangealuminum.com/rb610394/) | Do not buy yet | checked listing | Structure. RB610394-48M. Bore to 6.6 mm, close-fit length flush with inside faces. Fourteen 44.45 mm sleeves across uprights, six 31.75 mm across bridge tubes. Net 812.8 mm plus saw kerfs. |
| 8 x 70 mm 304 stainless clevis pin, one | 1 | $7.49 | [Walmart / Uxcell](https://www.walmart.com/ip/726622447) | Do not buy yet | checked listing | Service. Single-lap parked support between tang and opposite walls of square tube. CAD nominal 58.25 mm stack. Verify clear grip, keeper fit, pin bending and tang/tube bearing. |
| Cotterless hairpin clip, 1/4 to 3/8 in shaft | 1 | $0.12 | [Bolt Depot](https://boltdepot.com/Product-Details?product=27196) | Do not buy yet | checked listing | Service. Retain 8 mm park pin. Confirm clip passes seller's 3.2 mm keeper hole. |
| Monoprice 6989 shielded 24 AWG, four pairs, 15 ft | 1 | $7.79 | [Monoprice](https://www.monoprice.com/product?p_id=6989) | Do not buy yet | checked listing | Wiring. Cut to length for stationary limit and logic harnesses. Separate from motor wiring. Cable-carrier arm/USB leads are shared kit items. |
| 4.7k axial pullup resistors, 25-pack | 1 | $0.75 | [Adafruit](https://www.adafruit.com/product/2783) | Do not buy yet | checked listing | Drive. #2783, 54 packs in stock. One 25-pack for logic bias and two parallel 4.7k wetting resistors per operational NC switch, used with existing Stage 6 10k divider resistors. |
| 2N3904BU NPN logic-enable transistor | 1 | $0.29 | [DigiKey](https://www.digikey.com/en/products/detail/onsemi/2N3904BU/1413) | Do not buy yet | checked listing | Drive. Hold SN74ACT244 output enables high with a 5 V pullup until the Pico arms pulses. Drive base through a resistor and fit a base-emitter pulldown. |
| M5 x 30 flush socket screws, 90 degree class 12.9 | 16 | $0.25 | [Bolt Depot](https://boltdepot.com/Product-Details?product=13272) | Do not buy yet | checked listing | Hardware. Four per truck. Overall 30 minus 6.35 carriage plate and 19.05 mm pad gives 4.60 mm thread in nominal 6 mm blind hole. Countersink each head to flush with its actual diameter. |
| M5 x 20 class 12.9 socket cap screws | 46 | $0.15 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6523) | Do not buy yet | checked listing | 34 rail bolts, four motor flange, four cap clips, two service tang and two fixed overview bracket bolts. Check grip and access at motor and camera. Twelve through bolts use nuts. |
| M5 x 16 class 12.9 socket cap screws | 6 | $0.14 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6522) | Do not buy yet | checked listing | Hardware. Six through 10 mm ball-nut flange into six tapped holes in DSG16H. Nominal 6 mm thread bite; check available depth. |
| M5 x 14 class 12.9 socket cap screws | 4 | $0.14 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6521) | Do not buy yet | checked listing | Hardware. DSG16H housing. 6.35 mm plate + 1.70 mm shim + ~1 mm washer gives ~4.95 mm bite. Measure shims, tap depth and flat seating on delivery. |
| M5 x 40 class 12.9 socket cap screws | 4 | $0.24 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6527) | Do not buy yet | checked listing | Hardware. Toe clamps through arm base clamp-stack, shelf and tube top wall into four 6.35 mm A36 captive pads. Check protruding tip inside tube with installed clamp. |
| M5 x 12 class 12.9 socket cap screw | 2 | $0.13 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6520) | Do not buy yet | checked listing | Hardware. Two fixed cable-carrier bracket attachments into tapped tube wall. Confirm wall thread/pull-out and strain relief. |
| M5 x 10 class 12.9 socket cap screws | 2 | $0.13 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6519) | Do not buy yet | checked listing | Hardware. E-stop bracket to tapped tube wall. Account for 3.175 mm selected bracket gauge and check tip clearance. |
| M5 class 8.8 nylon insert nuts | 12 | $0.09 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4803) | Do not buy yet | checked listing | Four motor flange, four cap clips, two service tang and two fixed overview joints. Check full nylon engagement. |
| M5 zinc flat washers | 28 | $0.05 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4526) | Do not buy yet | checked listing | Four fewer washers than the shelf-post comparison: remove six at its three socket joints and fit two under the stationary motor plate for the overview bracket. Keep washers out of rail counterbores. |
| M6 x 75 flush socket screws, 90 degree class 12.9 | 4 | $0.58 | [Bolt Depot](https://boltdepot.com/Product-Details?product=19034) | Do not buy yet | checked listing | Hardware. Lower bearing tie through 6.35 mm tie + 50.8 mm tube + 6.35 mm foot = 63.5 mm. Nut-side washer and locknut. Recess fully and clear BK/BF housing. |
| M6 x 70 flush socket screws, 90 degree class 12.9 | 4 | $0.53 | [Bolt Depot](https://boltdepot.com/Product-Details?product=19033) | Do not buy yet | checked listing | Hardware. Upper bearing tie at 57.15 mm grip, with one nut-side washer and locknut. |
| M6 x 55 flush socket screws, 90 degree class 12.9 | 2 | $0.44 | [Bolt Depot](https://boltdepot.com/Product-Details?product=19030) | Do not buy yet | checked listing | Hardware. Outer end of shelf, 44.45 mm grip through plate and tube. Single nut-side washer and nut, head flush under arm footprint. |
| M6 x 70 class 8.8 hex bolts | 6 | $0.43 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6218) | Do not buy yet | checked listing | Hardware. Two primary foot-to-upright and four hard-stop through bolts, 57.15 mm grip plus two washers and locknut. |
| M6 x 65 class 8.8 hex bolts | 4 | $0.41 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6217) | Do not buy yet | checked listing | Hardware. Two crossbeam bolts per rail position through two angle legs and 38.1 mm tube. 50.8 mm grip plus washers and nut. |
| M6 x 50 class 8.8 hex bolts | 4 | $0.27 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6214) | Do not buy yet | checked listing | Hardware. Four motor stand-offs, 36 mm grip through two 6.35 mm plates and 23.3 mm spacer. Check coupler clearance and tip projection. |
| M6 x 25 class 12.9 socket cap screws | 10 | $0.18 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6541) | Do not buy yet | checked listing | Hardware. Eight bridge clips through carriage (12.7 mm), two cap-to-post studs through 9.525 mm (shorten if needed). Through bolts with washers and nuts. |
| M6 x 20 class 12.9 socket cap screws | 4 | $0.18 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6540) | Do not buy yet | checked listing | Hardware. Two per BK/BF in reference CAD. Through nominal 12 mm mounting ear into 6.35 mm tapped tie, fit underhead washer only if head still clears support recess. Transfer actual hole count/positions. |
| M6 class 8.8 nylon insert nuts | 34 | $0.10 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4804) | Do not buy yet | checked listing | Hardware. Eight ties, two end shelf screws, six stop/foot bolts, four bridge cross bolts, four motor spacer bolts and ten cap/angle bolts. |
| M6 zinc flat washers | 64 | $0.05 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4527) | Do not buy yet | checked listing | Hardware. One on nut side of countersunk fasteners, generally two per other through joint. Surplus for bearing fits. |
| M8 x 50 class 8.8 hex bolts | 10 | $0.49 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6226) | Do not buy yet | checked listing | Hardware. Eight deck bolts in 30.7 mm grip and two stay-foot pivots in 31.75 mm grip. Include washers and locknuts. Trim excess after checking deck/wheel clearance. |
| M8 x 100 class 8.8 hex bolts | 4 | $1.02 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6234) | Do not buy yet | checked listing | Hardware. Crossing of two 38.1 mm beams plus 6.35 mm shelf = 82.55 mm grip. Add washers and nut, verify installed tip clearance. |
| M8 x 90 class 8.8 hex bolts | 2 | $0.86 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6233) | Do not buy yet | checked listing | Hardware. Upper stay to post, 76.20 mm grip plus washers and locknut. Confirm washer + nut stack leaves full thread projection; switch to 100 mm if needed. |
| M8 class 8.8 nylon insert nuts | 16 | $0.15 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4806) | Do not buy yet | checked listing | Hardware. Eight deck, two stay-foot, two stay-post and four crossed bridge joints. |
| M8 zinc flat washers | 32 | $0.05 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4529) | Do not buy yet | checked listing | Hardware. Two per through joint; backed plywood also receives continuous 6.35 mm steel plates. |
| M4 x 20 class 12.9 socket cap screws | 7 | $0.14 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6510) | Do not buy yet | checked listing | Hardware. Three moving chain tab-to-shelf bolts and four chain-end screws, two per end. Confirm carrier mounting slots and actual foot thickness. |
| M4 x 8 class 12.9 socket cap screws | 4 | $0.12 | [Bolt Depot](https://boltdepot.com/Product-Details?product=6505) | Do not buy yet | checked listing | Hardware. Two housing bracket screws per limit station, 3.175 mm bracket into tapped post wall. |
| M4 nylon insert nuts | 7 | $0.08 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4802) | Do not buy yet | checked listing | Hardware. Three moving tab and four chain-end fasteners; verify physical end fittings. |
| M4 zinc flat washers | 18 | $0.05 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4525) | Do not buy yet | checked listing | Hardware. Two per through-bolt and four for bracket screws. |
| M2 x 14 class 12.9 socket cap screws | 8 | $0.19 | [Bolt Depot](https://boltdepot.com/Product-Details?product=15694) | Do not buy yet | checked listing | Hardware. Two per Omron switch on 6.50 mm pitch, through 5.8 mm body and 3.175 mm adjustable bracket plus plain washers and jam nuts. OEM mounting torque 0.08 to 0.10 Nm. |
| M3 x 16 zinc socket cap screws | 2 | $0.21 | [Bolt Depot](https://boltdepot.com/Product-Details?product=23067) | Do not buy yet | checked listing | Hardware. Limit flag to carriage with washers and locknuts. Check real grip after bending. |
| M3 x 8 zinc socket cap screws | 6 | $0.13 | [Bolt Depot](https://boltdepot.com/Product-Details?product=23064) | Do not buy yet | checked listing | Hardware. Six rear shield screws into tapped upright holes. Use a load-spreading washer on plastic, verify tip clearance. The coupling shell is retained by annular plate registers. |
| M3 zinc nylon insert nuts | 10 | $0.06 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4370) | Do not buy yet | checked listing | Hardware. Eight independently adjustable switch-carrier bolts plus two moving flag-to-carriage screws. Switch-body fasteners are separate M2 hardware. |
| M3 zinc flat washers | 28 | $0.05 | [Bolt Depot](https://boltdepot.com/Product-Details?product=4524) | Do not buy yet | checked listing | Hardware. Sixteen for the slotted carrier bolts, four for the moving flag, six for the rear shield and two spare. |
| M2 zinc flat washers | 16 | $0.05 | [Bolt Depot](https://boltdepot.com/Product-Details?product=18073) | Do not buy yet | checked listing | Hardware. Two per switch mounting screw, one against switch under head, one against metal bracket under nut. Keep molded case below OEM torque. |
| M2 zinc hex nuts | 16 | $0.07 | [Bolt Depot](https://boltdepot.com/Product-Details?product=18057) | Do not buy yet | checked listing | Hardware. Two plain nuts per M2 switch screw for jam locking. Hold first nut at mounting torque while locking second. |
| 1/2 x 1-1/4 in 6061-T6511 rectangular bar, 12 in | 1 | $11.90 | [Online Metals](https://www.onlinemetals.com/en/buy/aluminum/0-5-x-1-25-aluminum-rectangle-bar-6061-t6511-extruded/pid/1166) | Do not buy yet | checked listing | Structure. SKU 1166. Cut at least 40 mm from the 12.7 x 31.75 mm bar. Machine the single dual-lane cam to 11.15 x 29 x 36 mm and transfer the two tapped screw holes. Use a verified same-grade solid shop offcut if available. |
| M3 x 14 zinc socket cap screws | 8 | $0.17 | [Bolt Depot](https://boltdepot.com/Product-Details?product=23070) | Do not buy yet | checked listing | Hardware. Two per independently slotted switch carrier. Two 3.175 mm sheet legs, two plain washers and one nylon nut per screw. Head faces switch, projection behind plate. |
| M3 x 10 zinc socket cap screws | 2 | $0.16 | [Bolt Depot](https://boltdepot.com/Product-Details?product=23066) | Do not buy yet | checked listing | Hardware. Attach one-piece dual-lane aluminum switch cam through flag to tapped back of cam. Confirm screw projection and blind thread depth. |

## Stage 11: Arm and cameras (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Arm, Seeed reBot B601-DM, assembled, with gripper (includes a USB-CAN board, a splitter board and cables) | 1 | $1899.00 | [Amazon](https://www.amazon.com/dp/B0H2TWVFSW) | Bought or ordered | checked listing |  |
| Stop and braking-energy module, Seeed, for the B601-DM | 1 | $61.99 | Seeed, US warehouse | Bought or ordered | checked listing |  |
| Soft gripper, Seeed | 1 | $11.99 | Seeed, US warehouse | Bought or ordered | checked listing | An accessory; the build does not depend on it. |
| Leader arm, Seeed Star Arm 102, with its 12 V 2 A adapter | 1 | $209.90 | Seeed | Do not buy yet | checked listing | Needed to record demonstrations for the arm. |
| Camera, innoMaker 1080p USB, 32 x 32 mm board | 1 | $18.99 | [Amazon](https://www.amazon.com/dp/B0CNCSFQC1) | Do not buy yet | checked listing | Fixed overview on the upper motor support. The gripper carries the Gemini 305 below. The S1 manual specifies four 2.2 mm holes on a 32 mm board. Check 28 x 28 mm centers, lens height and plugged USB cable exit on the delivered board. Fit four M2 screws from existing stock after checking grip and clearance. |
| Flexible USB cables, length and cable-carrier bend radius to verify | 2 | $8.00 | not picked | Do not buy yet | no listing picked | One fixed overview USB run along the upright and one moving run for the arm's USB-CAN board. The wrist camera has its own USB 3 lead below. The overview camera manual lists a 1 m lead. Allow for the actual hub routes and strain relief at each board. Source continuous-flex wire for the moving run. Verify plugs, bend and carrier fill. |
| Table clamps for the arm, Seeed | 1 | $14.70 | Seeed | Do not buy yet | checked listing | Holds the arm on a bench for its first tests. |
| Mechanical rest for the tucked arm, including retention and mounting hardware | 1 |  | Design pending | Do not buy yet | not settled | One fitted assembly for the empty arm at the 300 mm travel park. Check that it carries the arm with power off and clears the wrist camera and cable throughout deployment. Record its installed mass and position before updating the balance study. |
| Wrist depth camera, Orbbec Gemini 305, USB | 1 | $229.00 | [Orbbec store](https://store.orbbec.com/products/gemini-305) | Bought or ordered | checked listing | Bought from the Orbbec store; tax and shipping not recorded. Stereo depth and RGB in a 42 x 42 x 23 mm, 68 g body with a screw-locking USB-C port and a 1 m USB-C to USB-A lead. Print Seeed's current D405/305 wrist mount, which clamps the gripper's camera bracket. Fix the camera with two M3 x 6 screws only: the rear holes are 4.8 mm deep and the mount's web is 3 mm. Clamp the mount with two M3 screws and nuts from stock after checking grip. Needs Orbbec SDK v2 and a USB 3 port giving at least 0.7 A. |
| USB 3 cable for the wrist camera, USB-C with locking screws to USB-A, USB-IF certified, up to 3 m | 1 |  | not picked | Do not buy yet | no listing picked | The included 1 m lead cannot reach the Pi: about 1.9 m goes in the fixed rise and the cable carrier before the shelf and the arm. Orbbec recommends a certified cable of 3.0 m or less. Measure the dressed route first. If it needs more than 3 m, qualify an active cable or a hub on the moving shelf. Check the locking plug fits the mount's 29 x 12.5 mm side slot. |

The overview bracket has four M2 bosses on a 28 × 28 mm pattern. The innoMaker S1 manual specifies the board size, four Ø2.2 mm holes and a 1 m USB lead. Verify the delivered board pitch, lens and mated cable clearance before fitting four M2 board screws. The wrist carries the Orbbec Gemini 305 in Seeed's printed D405/305 mount. Fix the camera with two M3 × 6 screws only, because its rear holes are 4.8 mm deep. Its USB-C port faces the mount's side slot, so the camera fits upright only. The supplied 1 m lead cannot reach through the carrier; measure the route before choosing the USB 3 lead. Check the wrist clamp, plug and strain relief through the motion range. The shelf-post extrusion and three M5 × 25 socket fasteners remain in the source CSV for the earlier layout. [Seeed D405/305 mount](https://github.com/Seeed-Projects/reBot-DevArm/blob/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step) · [Gemini 305 datasheet](https://new-orbbec3d-s3.s3.amazonaws.com/wp-content/uploads/2026/01/06031142/Orbbec_Gemini-305-Datasheet-V1.0_20260105.pdf) · [innoMaker S1 manual](https://github.com/INNO-MAKER/U20CAM-1080P-S1/blob/main/U20CAM-1080P-S1%20UserManual-v1.1.pdf)

## Printed and fabricated parts

The [base print files](cad/out/print/) cover the wheel pods, hub adapters, lidar riser and dock keel. The lift and camera parts have separate drawings below.

| Stage | Parts |
|---|---|
| 2 and 3 | `wheel_pod` x 4, `hub_adapter` x 4 |
| 8 | `lidar_riser` |
| 9 | `dock_keel`. The rear camera and battery-restraint stand uses the TE geometry as its reference. The Anderson connector needs fitted adapter faces and pilot boards. |
| 10 | Cut the lift frame from [metal stock](docs/lift/fabrication.md). Use the [selected motor support plate](cad/out/24x22/motor_lower_plate.step) for the two fixed-camera mounting holes. |
| 11 | Print one [fixed overview bracket](cad/out/24x22/overview_fixed_bracket.stl) and one [Seeed D405/305 wrist mount](https://github.com/Seeed-Projects/reBot-DevArm/blob/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step) in PETG, about 49 g as sliced. The mechanical arm rest is awaiting design. The Stage 10 service pin supports the lift carriage only. [Transport pose and clearance checks](docs/footprint/motion.md) |

