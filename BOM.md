# LeGrosKiwi-24M: the parts list

**This is the only parts list.** It is written from `bom.csv` by `tools/make_bom.py`, and the shopping list in each stage of `instructions/` is written from the same file. Edit `bom.csv`, never this page.

Prices were read on 24 and 25 November 2026. A blank price means no listing has been picked.

## How to read it

- **Status** says where each part stands: you have it, you bought or ordered it, buy it for this stage, or do not buy it yet. The bought-or-ordered rows were checked against your Amazon and Seeed order pages on 25 November 2026, except where the note says otherwise.
- **How sure** says how far to trust the row: a *checked listing* is a specific product whose page was read; *no listing picked* means what to get is known but no product has been chosen; *not settled* means it depends on a choice or a measurement that has not been made.
- **Stages 1 to 5 have written instructions**, and their rows cover every part, wire, connector and tool those instructions use.
- **Stages 6 to 12 are not written yet.** Their rows list the main parts from the design. The small wiring parts for those stages (lugs, terminals, short leads) are only known once each stage is designed joint by joint, so every one of those rows says *do not buy yet*.

## Money

| | Parts and tools |
|---|---|
| Bought or ordered | $4,062.13 |
| Buy for this stage | $637.64 |
| Do not buy yet | $1,438.28 |
| **Everything with a price** | **$6,138.05** |

6 rows have no price yet and are not in these sums.

| Stage | Total with a price | Still to buy now |
|---|---|---|
| 1. One motor on the bench | $675.84 | $0.00 |
| 2. One wheel module | $1,155.32 | $25.00 |
| 3. Four wheel modules | $25.00 | $0.00 |
| 4. Deck and first drive | $30.89 | $30.89 |
| 5. Battery power | $581.75 | $581.75 |
| 6. Stop button | $67.98 | $0.00 |
| 7. Raspberry Pi on board | $371.15 | $0.00 |
| 8. Lidar | $74.99 | $0.00 |
| 9. Charging dock | $393.62 | $0.00 |
| 10. Lift | $463.12 | $0.00 |
| 11. Arm and cameras | $2,298.39 | $0.00 |

## Stage 1: One motor on the bench

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Wheel motor, Damiao DM-J4310-2EC, 24 V (each box has a short cable: motor plug, two thick power wires, two thin signal wires) | 4 | $133.99 | [Seeed, US warehouse](https://www.seeedstudio.com/Damiao-4310-Actuator-Motor-p-6823.html) | Bought or ordered | checked listing | Seen in your Seeed order 4000625847 (25 Nov, processing, US warehouse). Stage 1 uses one; stages 2 and 3 use all four. |
| 24 V power supply, Seeed Power Adapter Kit for B601-DM, with mains cord and XT60-to-XT30 cable | 1 | $65.99 | [Seeed, US warehouse](https://www.seeedstudio.com/Power-Adapter-Kit-for-reBot-Arm-B601-DM-p-6874.html) | Bought or ordered | checked listing | Seen in your Seeed order 4000625602 (24 Nov, processing, US warehouse). Runs the wheels in stages 1 to 4, then goes to the arm. |
| USB-CAN board, Damiao (Seeed USB2CAN driver board) | 1 | $15.00 | [Seeed, China warehouse](https://www.seeedstudio.com/DM-CAN-USB-Driver-Borad-p-6706.html) | Bought or ordered | checked listing | Seen in your Seeed order 4000625954 (25 Nov, processing, China warehouse, plus $7.82 shipping). This one stays with the wheels; the arm brings its own. |
| XT30 leads, 5 pairs, 16 AWG, 10 cm, tinned ends | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B09LYHHS9J) | Bought or ordered | checked listing | Seen in your Amazon orders (24 Nov, arriving Friday). One lead joins the supply's yellow cable to the motor's short cable. |
| Lever connectors, Wago 221, 28-piece set | 1 | $21.45 | [Amazon](https://www.amazon.com/dp/B0CJ5QF3VX) | Bought or ordered | checked listing | Seen in your Amazon orders (24 Nov, arriving 6 to 13 Dec). A spare now that the 36-piece set is bought; cancel it from your Amazon orders page if you do not want both. |
| Lever connectors, Wago 221, 36-piece set (sixteen 2-way, twelve 3-way, eight 5-way) | 1 | $26.45 | [Amazon](https://www.amazon.com/dp/B08W3QXN9B) | Bought or ordered | checked listing | You told me you bought it on 25 Nov; delivery was showing Friday 27 Nov. Two 2-way connectors are used in stages 1 to 5. |
| USB-C data cable with a USB-A plug | 1 |  |  | You have it | checked listing | You told me you have one. It must carry data, not only charge. |
| Thin 2-pin lead, GH1.25, for the USB-CAN board's signal socket | 1 | $2.00 | [Foxtech](https://store.foxtech.com/damiao-joint-motor-cables/) | Do not buy yet | not settled | Only needed if the motor's short cable does not already end in this plug. Decide from a photo of that cable. Foxtech sells two kinds, 'reverse' and 'same-side'; which is right is not confirmed. |
| Power strip with its own on/off switch *(tool)* | 1 |  |  | You have it | checked listing | A TESSAN tower power strip is in your Amazon orders (delivered 12 Nov). Check it has its own on/off switch; if not, buy one that does. |
| Painter's tape *(tool)* | 1 |  |  | You have it | checked listing | You told me you have it. Flags and labels. |
| Laptop (Windows or Linux) or the Raspberry Pi 5 *(tool)* | 1 |  |  | You have it | checked listing | Linux is the motor software's main platform. The Raspberry Pi 5 is in stage 7's list. |

## Stage 2: One wheel module

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Omni wheel, Nexus 152 mm double aluminium, 14085 | 4 | $83.47 | [RobotShop](https://www.robotshop.com/products/152mm-omnidirectional-wheel) | Bought or ordered | checked listing | You told me you bought them from RobotShop (RB-Nex-10); I could not see that order. RobotShop's listing looks like the Nexus 14085 but does not say so, which is why stage 2 starts by measuring one wheel before anything is printed. |
| Bearings 6907-2RS, pack of 10 | 1 | $21.99 | [Amazon](https://www.amazon.com/dp/B09D2DRQ88) | Bought or ordered | checked listing | Four used. |
| M3 x 10 countersunk screws, 160 | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B0GDWC5T1D) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. 24 used: motor to wheel mount. |
| M3 x 25 socket head screws, 60 | 1 | $7.19 | [Amazon](https://www.amazon.com/dp/B0DJQGF665) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. 24 used: hub adapter to motor. |
| M5 x 35 socket head screws, 60 | 1 | $8.55 | [Amazon](https://www.amazon.com/dp/B0GHN7JPL8) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. 40 used: 24 for the wheels, 16 for the deck. |
| M5 heat-set inserts, short, ruthex RX-M5Sx5.8, 50 | 1 | $7.99 | [Amazon](https://www.amazon.com/dp/B09MTRT9T7) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. 24 used. The standard 9.5 mm insert is too long for the hub. |
| Thread-locker, Loctite 243, 6 ml | 1 | $10.49 | [Amazon](https://www.amazon.com/dp/B004L439FE) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. On the M3 screws into the motors. |
| Screw kit M2 to M6, Hapric, 2,160 pieces | 1 | $24.99 | [Amazon](https://www.amazon.com/dp/B0FK9THQ3D) | Bought or ordered | checked listing | Seen in your Amazon orders (27 Oct). Supplies the M5 nuts, flat washers and lock washers for stage 4, and hex keys. |
| PETG filament, Bambu Lab, 1 kg with spool, black | 2 | $20.99 | [Amazon, Bambu Lab Store](https://www.amazon.com/dp/B0GS568LQ1) | Bought or ordered | checked listing | You told me you bought it on 25 Nov; delivery was showing 2 Dec. Bambu's own PETG has a tag the printer's spool holder reads, so the print settings load by themselves. About 1.5 kg covers every printed part. |
| 3D printer, Bambu Lab P2S Combo *(tool)* | 1 | $649.99 | [Amazon](https://www.amazon.com/dp/B0FT818HCH) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. |
| Soldering iron, for the heat-set inserts *(tool)* | 1 |  |  | You have it | checked listing | A Hakko FX888DX soldering station is in your Amazon orders (27 Oct). A heat-set insert tip for it is optional. |
| Calipers, or a steel rule that reads millimetres *(tool)* | 1 | $15.00 | any | Buy for this stage | no listing picked | Skip if you have one. |
| C-clamp, 6 in *(tool)* | 1 | $14.28 | [Amazon](https://www.amazon.com/dp/B0000CCXVU) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. Holds a wheel module to the bench for its powered test. |
| Craft knife and flush cutters *(tool)* | 1 | $10.00 | hardware store | Buy for this stage | no listing picked | Removing print supports. Skip if you have them. |

## Stage 3: Four wheel modules

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Motor-to-motor cables, 50 cm, an XT30(2+2) plug on both ends: M5Stack PwrCAN Cable A146-B, pack of 2 | 2 | $12.50 | [M5Stack store](https://shop.m5stack.com/products/pwrcan-cable-for-module) | Bought or ordered | checked listing | You told me on 25 Nov that you bought two packs; I have not seen the order. Two packs give four cables: three for the chain and one spare. Ships from China. 18 AWG power wires and a twisted 26 AWG signal pair. Made for M5Stack's own module, so the fit on these motors is not confirmed until one is in hand; stage 3 checks each cable with the multimeter before use. On the deck the sockets are about 320 mm apart and the routed run is about 400 mm. |

## Stage 4: Deck and first drive

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Plywood, 18 mm (3/4 in), 24 x 24 in | 1 | $15.89 | hardware store | Buy for this stage | no listing picked | The deck. You told me you are getting it from a hardware store. Measure the thickness: the wheel mounts assume 18 mm. |
| 2 x 4 stud, 8 ft | 2 | $5.00 | hardware store | Buy for this stage | no listing picked | Stage 4's two long blocks, stage 5's stands and four battery blocks, stage 9's dock blocks. One 8 ft stud is not quite enough. |
| Cable ties, small | 1 | $5.00 | hardware store | Buy for this stage | no listing picked |  |
| Drill and a 5.5 mm bit (7/32 in is the nearest inch size) *(tool)* | 1 |  |  | Buy for this stage | no listing picked | Skip if you have them. |
| Saw for plywood, square, tape measure, pencil, awl, sandpaper, string, a scrap board to drill into *(tool)* | 1 |  |  | Buy for this stage | no listing picked | Skip what you have. |
| 8 mm spanner or socket (M5 nuts) *(tool)* | 1 |  |  | Buy for this stage | no listing picked | An adjustable spanner also does stage 5. |

## Stage 5: Battery power

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Battery, LiTime 24 V 50 Ah LiFePO4 with Bluetooth | 1 | $267.74 | [Amazon](https://www.amazon.com/dp/B0D94441RH) | Buy for this stage | checked listing |  |
| Battery monitor, Victron SmartShunt 500 A (thin red lead with fuse is in its box) | 1 | $100.30 | [Amazon](https://www.amazon.com/dp/B0856PHNLX) | Buy for this stage | checked listing |  |
| Fuse block, Blue Sea 5025, 6 circuits with negative bus | 1 | $37.40 | [Amazon](https://www.amazon.com/dp/B000THQ0CQ) | Buy for this stage | checked listing |  |
| Main switch, Blue Sea m-Series on/off | 1 | $27.56 | [Amazon](https://www.amazon.com/dp/B00445KFZ2) | Buy for this stage | checked listing |  |
| Main fuse holder with 40 A fuse, Scosche | 1 | $12.99 | [Amazon](https://www.amazon.com/dp/B072JHSW5J) | Buy for this stage | checked listing | Its wire clamps are not confirmed on the real part. |
| Blade fuse assortment, 1 to 40 A | 1 | $7.19 | [Amazon](https://www.amazon.com/dp/B0B18NVT5Z) | Buy for this stage | checked listing | The 15 A fuse for the wheels; 5, 10 and 20 A for later stages. |
| 8 AWG silicone wire, 10 ft red and 10 ft black | 1 | $23.99 | [Amazon](https://www.amazon.com/dp/B0BYJRDT19) | Buy for this stage | checked listing | The five heavy leads use about 1.7 m; the rest is for stages 6 and 9. |
| 14 AWG silicone wire, 20 ft red and 20 ft black | 1 | $19.98 | [Amazon](https://www.amazon.com/dp/B01AO7586O) | Buy for this stage | checked listing | Branches from the fuse block. |
| 8 AWG lugs: 2 with 5/16 in (M8) holes, 4 with 3/8 in (M10) holes, 2 with #10 holes | 1 | $12.00 | not picked | Buy for this stage | no listing picked | The crimper kit below has 78 lugs but its listing does not give hole sizes. Buy these only if the kit lacks them. |
| Insulated ring terminals, blue (16 to 14 AWG), #8 hole | 1 | $8.00 | not picked | Buy for this stage | no listing picked | Two used at the fuse block. |
| Battery strap, 1 in x 48 in | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B0D46WHNXS) | Buy for this stage | checked listing |  |
| Strap loops, 1 in, stainless | 1 | $5.82 | [Amazon](https://www.amazon.com/dp/B0GQ3PYQN6) | Buy for this stage | checked listing | Two used. |
| Wood screws, 4 x 50 mm | 1 | $6.00 | hardware store | Buy for this stage | no listing picked | Eight for the battery blocks, plus the strap loops and the three power parts. |
| Lug crimper with 78 lugs and heat-shrink, for 10 to 1/0 AWG *(tool)* | 1 | $23.79 | [Amazon](https://www.amazon.com/dp/B0BCDSNWKS) | Buy for this stage | checked listing |  |
| Ratchet crimper for insulated terminals *(tool)* | 1 | $20.00 | not picked | Buy for this stage | no listing picked |  |
| Multimeter *(tool)* | 1 |  |  | You have it | checked listing | You told me you have one. |
| Wire cutters and strippers; heat gun or lighter; adjustable spanner; screwdriver *(tool)* | 1 |  |  | Buy for this stage | no listing picked | A Wera screwdriver set and an electric screwdriver are in your Amazon orders. Skip what you have. |

## Stage 6: Stop button (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Contactor, 24 V coil, 100 A, sealed (HCZ02-100F-24P) | 1 | $27.99 | [Amazon](https://www.amazon.com/dp/B0F6C17P91) | Do not buy yet | not settled | One rating only, and its terminal sizes are not confirmed. The alternative is TE's LEV100A5ANG at $108.03 from DigiKey. The choice is made when stage 6 is written. |
| Emergency-stop button, 22 mm, two normally closed contacts, pack of 2 | 1 | $11.99 | [Amazon](https://www.amazon.com/dp/B07R8PTTDX) | Do not buy yet | checked listing |  |
| Inline blade fuse holder, for the 5 A logic fuse | 1 | $6.00 | not picked | Do not buy yet | no listing picked |  |
| 18 AWG wire, red and black | 1 | $12.00 | not picked | Do not buy yet | no listing picked | Coil and logic wiring here and in stage 7. |
| 8 AWG lugs to fit the contactor's studs | 2 |  | not picked | Do not buy yet | not settled | Size known only when the contactor is in hand. |
| Diodes 1N4007 and resistors 100 k and 10 k, small pack | 1 | $10.00 | not picked | Do not buy yet | no listing picked | One diode across the contactor coil. |

## Stage 7: Raspberry Pi on board (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Raspberry Pi 5, CanaKit Starter Kit PRO (8 GB, 128 GB card, case, power supply) | 1 | $259.99 | [Amazon](https://www.amazon.com/dp/B0CRSNCJ6Y) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. |
| 5 V supply for the Pi from the battery, 8 to 32 V in, 5 A, USB-C | 1 | $8.99 | [Amazon](https://www.amazon.com/dp/B0CRVW7N2J) | Do not buy yet | not settled | A generic part that needs a load test. The alternative is Pololu's D36V50F5 at $44.95. |
| Raspberry Pi Pico with headers | 1 | $12.19 | [Amazon](https://www.amazon.com/dp/B08X7HN2VG) | Do not buy yet | checked listing | Reads the stop button and, later, runs the lift. |
| Relay modules, 3.3 V drive, 10 A at 30 V DC, pack of 10 | 1 | $12.99 | [Amazon](https://www.amazon.com/dp/B09SZ71K4L) | Do not buy yet | checked listing | One here, one at the dock, one for the lift brake. |
| Powered USB hub, 5 V input | 1 | $25.00 | not picked | Do not buy yet | no listing picked | The Pi runs out of USB sockets once the cameras go on. |
| VE.Direct to USB cable, Victron, for the battery monitor | 1 | $30.00 | not picked | Do not buy yet | no listing picked | Lets the Pi read the battery. |
| Micro-USB cable for the Pico | 1 | $5.00 | not picked | Do not buy yet | no listing picked |  |
| Nylon standoffs, M2.5, 350 pieces | 1 | $9.99 | [Amazon](https://www.amazon.com/dp/B0CKBWQSNY) | Do not buy yet | checked listing | Boards to the deck. |
| Jumper wires for the Pico's pins | 1 | $7.00 | not picked | Do not buy yet | no listing picked |  |

## Stage 8: Lidar (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Lidar, RPLIDAR C1, with its USB adapter and cable | 1 | $74.99 | [Amazon](https://www.amazon.com/dp/B0CMTXV5RC) | Do not buy yet | checked listing | Nothing uses it until navigation software is written. |

## Stage 9: Charging dock (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Charger, Mean Well NPB-450-24 | 1 | $134.90 | DigiKey | Do not buy yet | checked listing | Set to 28.0 V. |
| Charging connector, robot side, TE 2399991-1 | 1 | $77.18 | DigiKey | Do not buy yet | checked listing | Buy only after the charger has been tested on the bench. |
| Charging connector, dock side, TE 2399992-1 | 1 | $74.57 | DigiKey | Do not buy yet | checked listing |  |
| Contacts for the TE connector, power and signal | 1 | $20.00 | DigiKey | Do not buy yet | no listing picked | Sold separately. Exact part numbers and counts are settled when stage 9 is written. |
| Crimp tool for the TE connector's contacts | 1 |  | not picked | Do not buy yet | not settled | TE's contacts may need TE's own tool. Not checked. |
| Ideal diode module, 50 A, 9 to 80 V | 1 | $13.99 | [Amazon](https://www.amazon.com/dp/B0DDJFBF3B) | Do not buy yet | not settled | Thinly reviewed. Needs a bench test at 15 A. |
| Inline fuse holder for the 20 A charge fuse | 1 | $6.00 | not picked | Do not buy yet | no listing picked |  |
| 10 AWG wire, red and black, 1 m each | 1 | $12.00 | not picked | Do not buy yet | no listing picked | The connector's power contacts take 10 or 8 AWG only. |
| Rear camera, innoMaker 1080p USB, 32 x 32 mm board | 1 | $18.99 | [Amazon](https://www.amazon.com/dp/B0CNCSFQC1) | Do not buy yet | checked listing | For docking. |
| Plywood, 12 mm (1/2 in), 2 x 2 ft | 1 | $12.00 | hardware store | Do not buy yet | no listing picked | Dock baseboard, and the arm's shelf plate in stage 11. |
| Heat-set inserts, ruthex assortment M2 to M5 | 1 | $23.99 | [Amazon](https://www.amazon.com/dp/B08K1BVGN9) | Do not buy yet | checked listing | M5 for the dock keel; M2 and M3 for camera boards. |

## Stage 10: Lift (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Linear stage, FBX100, 600 mm travel, ball screw, enclosed | 1 | $250.00 | [Amazon](https://www.amazon.com/dp/B0C1422GCJ) | Do not buy yet | checked listing | Measure it on arrival: several lift dimensions depend on it. |
| Lift motor, StepperOnline 23HS22-4004D-E1000-B280, closed loop with brake | 1 | $62.95 | StepperOnline | Do not buy yet | checked listing |  |
| Lift motor driver, StepperOnline CL57T-V41 | 1 | $36.39 | StepperOnline | Do not buy yet | checked listing |  |
| Shaft coupling for the motor's 8 mm shaft | 1 | $10.00 | not picked | Do not buy yet | not settled | The stage's own bore is not published. Buy after measuring the stage. |
| Limit switches, roller lever | 2 | $5.00 | not picked | Do not buy yet | no listing picked |  |
| Buffer chips 74AHCT125, pack of 10 | 1 | $7.99 | [Amazon](https://www.amazon.com/dp/B08R6BCSYC) | Do not buy yet | checked listing | One used, between the Pico and the driver. |
| Resistor, 22 ohm, 2 W, for the brake | 1 | $1.00 | not picked | Do not buy yet | no listing picked |  |
| Aluminium extrusion 20 x 20, 500 mm, pack of 4 | 1 | $24.79 | [Amazon](https://www.amazon.com/dp/B08Y8KCJW4) | Do not buy yet | checked listing | Two struts, the camera post, one spare. |
| M6 bolts: 4 x M6x12, 12 x M6x16, 4 x M6x40, with washers | 1 | $15.00 | not picked | Do not buy yet | no listing picked | The Hapric kit's M6 screws stop at 20 mm and has only ten of the 16 mm. |
| M5 bolts: M5x25 countersunk, M5x30, M5x40, with nuts | 1 | $12.00 | not picked | Do not buy yet | no listing picked | Counts are settled when stages 10 and 11 are written. |
| 16 AWG wire, red and black; ferrules and a ferrule crimper | 1 | $25.00 | not picked | Do not buy yet | no listing picked | The driver has screw terminals. |
| Foam strip for the gap under the shelf | 1 | $8.00 | not picked | Do not buy yet | no listing picked | Covers a pinch point. |

## Stage 11: Arm and cameras (instructions not written yet)

| Part | Qty | Each | Where | Status | How sure | Note |
|---|---|---|---|---|---|---|
| Arm, Seeed reBot B601-DM, assembled, with gripper (includes a USB-CAN board, a splitter board and cables) | 1 | $1,899.00 | [Amazon](https://www.amazon.com/dp/B0H2TWVFSW) | Bought or ordered | checked listing | Seen in your Amazon order of 24 Nov. Arriving Friday when I looked. An earlier order for the same arm, placed 23 Nov, shows as cancelled. |
| Stop and braking-energy module, Seeed, for the B601-DM | 1 | $61.99 | Seeed, US warehouse | Bought or ordered | checked listing | Seen in your Seeed order 4000625602 (24 Nov, processing). |
| Soft gripper, Seeed | 1 | $11.99 | Seeed, US warehouse | Bought or ordered | checked listing | Seen in your Seeed order 4000625602 (24 Nov, processing). An accessory; the build does not depend on it. |
| Leader arm, Seeed Star Arm 102, with its 12 V 2 A adapter | 1 | $209.90 | Seeed | Do not buy yet | checked listing | Needed to record demonstrations for the arm. |
| Steel shelf brackets, gusseted, about 150 x 125 mm legs | 2 | $12.50 | hardware store | Do not buy yet | not settled | Carry the arm's shelf. Choose in the store against the drawing in stage 11. |
| Cameras, innoMaker 1080p USB, 32 x 32 mm board | 2 | $18.99 | [Amazon](https://www.amazon.com/dp/B0CNCSFQC1) | Do not buy yet | checked listing | Overview and wrist. |
| Flexible USB cables, 2 m | 3 | $8.00 | not picked | Do not buy yet | no listing picked | Through the drag chain: arm's USB-CAN board and two cameras. |
| Drag chain, nylon, 15 x 30 mm inside, 1 m | 1 | $13.83 | [Amazon](https://www.amazon.com/dp/B07H52HXDF) | Do not buy yet | checked listing |  |
| Table clamps for the arm, Seeed | 1 | $14.70 | Seeed | Do not buy yet | checked listing | Holds the arm on a bench for its first tests. |

## Printed parts

Printed in PETG from the files in `cad/out/print/`. They cost filament only.

| Stage | Parts |
|---|---|
| 2 and 3 | `wheel_pod` x 4, `hub_adapter` x 4 |
| 6 | `estop_bracket` |
| 8 | `lidar_riser` |
| 9 | `connector_stand`, `dock_keel`, `dock_holder` |
| 10 | `mast_foot`, `strut_crown`, `strut_foot_left`, `strut_foot_right` |
| 11 | `clamp_bar` x 2, `camera_socket`, `camera_head`; the wrist camera mount is Seeed's own file |

