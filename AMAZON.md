# LeGrosKiwi-24M: what can come from Amazon

> **Superseded for buying (2026-11-25).** This page is kept as a record of the research. The only parts list is [BOM.md](BOM.md), written from `bom.csv`; the build steps are in [instructions/](instructions/index.html). Where this page disagrees with them, they are right.


Checked on amazon.com on 2026-11-24, for the 24 V build in [BUILD.md](BUILD.md). Prices, ratings and "bought in past month" figures are what the search results showed that day and will move. Nothing was added to a cart or ordered.

"Ratings" is the number of customer ratings. "Monthly" is Amazon's "bought in past month" badge, where it showed one. Links go to the listing.

## Summary

- **Most of the robot can come from Amazon.** Of 36 parts or part groups checked, 23 have a listing with a solid review record, 9 are listed but thinly reviewed or dearer than elsewhere, and 4 are not on Amazon at all.
- **Three expensive items are worth buying elsewhere:** the arm, the wheel motors and the omni wheels. Amazon has them, but with one rating or none, and for about $680 more in total.
- **One big saving:** the lift stage I priced at $544.88 from VXB is an Amazon listing at $250.
- **Four things are not on Amazon:** the charging connector pair, the brake stepper motor, and Seeed's two small boards.

## How the build uses this list (added 2026-11-24)

The tables below are the search results as recorded and are not edited. [BOM.md](BOM.md) is what to buy. Since this was written:

- **Now the first choice:** the FBX100 lift stage ($250; VXB is the fallback), the ideal diode module (to be bench-tested first), and every well-reviewed row not named below.
- **No longer used:**
  - Raspberry Pi 5 8 GB kit: the build uses a 4 GB Pi.
  - APIELE e-stop button: the listing names one normally closed contact; the build needs two.
  - 24 V 30/40 A relay for the e-stop: replaced by a contactor with a stated DC rating.
  - ACS712 current sensor: "seated" is now a wire loop and charge current comes from a battery monitor.
  - 24 V to 5 V converter: the Pololu regulator stays; the converter is an option only after a load test.
  - Stepper kit with a 2 N·m motor, and the FUYU FSL40 stage.
  - CANable-type USB-CAN adapter: the wheels use Damiao's own adapter.
  - Amazon plywood: a hardware store's panel is about a third of the price.
  - ELP fisheye camera, XT30(2+2) connector pairs, and the Coolgear 7 to 48 V hub.
- **Corrections to the text below:** the lift motor is now StepperOnline's 23HS22-4004D-E1000-B280, not the 23HS30 named under "Not on Amazon"; the extrusion four-pack is now three-quarters used, not all; the lidar is a phase 2 purchase.

## Buy on Amazon: well reviewed

| Part | Amazon listing | Price | Rating | Ratings | Monthly | Note |
|---|---|---|---|---|---|---|
| Battery, LiTime 24 V 50 Ah | [B0D94441RH](https://www.amazon.com/dp/B0D94441RH) | $267.74 | 4.6 | 88 | | $47 less than LiTime's own site |
| Fuse block, Blue Sea 5025 | [B000THQ0CQ](https://www.amazon.com/dp/B000THQ0CQ) | $37.40 | 4.8 | 2.6K | 1K+ | The exact part |
| Battery switch, Blue Sea m-Series on/off | [B00445KFZ2](https://www.amazon.com/dp/B00445KFZ2) | $27.56 | 4.6 | 2.4K | 1K+ | 48 V DC, 300 A. The exact part |
| Inline fuse holder with 40 A fuse, Scosche | [B072JHSW5J](https://www.amazon.com/dp/B072JHSW5J) | $12.99 | 4.5 | 282 | 500+ | For the main fuse |
| E-stop button, APIELE 22 mm | [B079FKJG26](https://www.amazon.com/dp/B079FKJG26) | $9.99 | 4.2 | 117 | 100+ | Normally closed contact |
| XT60 connectors, Amass, 10 pairs | [B074PN6N4K](https://www.amazon.com/dp/B074PN6N4K) | $10.99 | 4.7 | 2.6K | 100+ | |
| 12 AWG silicone wire, BNTECHGO, 25 ft each colour | [B01CJJU6NU](https://www.amazon.com/dp/B01CJJU6NU) | $32.98 | 4.8 | 1.2K | 50+ | |
| Raspberry Pi 5, 8 GB, CanaKit basic kit | [B0CVR1LP7G](https://www.amazon.com/dp/B0CVR1LP7G) | $209.99 | 4.7 | 207 | 50+ | No SD card. Dearer than the $175 on the base list |
| Raspberry Pi Pico with headers | [B08X7HN2VG](https://www.amazon.com/dp/B08X7HN2VG) | $12.19 | 4.8 | 297 | 300+ | |
| 74AHCT125 buffer chips, 10 | [B08R6BCSYC](https://www.amazon.com/dp/B08R6BCSYC) | $7.99 | 4.7 | 96 | 800+ | |
| Current sensor, ACS712 30 A, HiLetgo, 2 | [B07SPRL8DL](https://www.amazon.com/dp/B07SPRL8DL) | $7.49 | 4.1 | 73 | | |
| Bearings, 6907-2RS, XIKE, 10 | [B09D2DRQ88](https://www.amazon.com/dp/B09D2DRQ88) | $21.99 | 4.8 | 273 | | Four needed |
| 20 × 20 extrusion, 500 mm, 4 | [B08Y8KCJW4](https://www.amazon.com/dp/B08Y8KCJW4) | $24.79 | 4.6 | 1K | 50+ | All four are used |
| Heat-set inserts, ruthex M2 to M5 | [B08K1BVGN9](https://www.amazon.com/dp/B08K1BVGN9) | $23.99 | 4.7 | 883 | 500+ | |
| PETG filament, ELEGOO, 1 kg | [B0D41Y3WWZ](https://www.amazon.com/dp/B0D41Y3WWZ) | $11.04 | 4.6 | 2.5K | 4K+ | Three needed |
| Cameras, innoMaker 1080p USB, 130° | [B0CNCSFQC1](https://www.amazon.com/dp/B0CNCSFQC1) | $18.99 | 4.4 | 179 | 400+ | 32 × 32 mm board, four M2 holes, M12 lens thread. This is the board the camera pads and Seeed's wrist mount are made for. Three or four needed |
| Lidar, RPLIDAR C1, WayPonDEV | [B0CMTXV5RC](https://www.amazon.com/dp/B0CMTXV5RC) | $74.99 | 4.7 | 19 | 50+ | Slamtec's own listing is [B0FRM8KHZF](https://www.amazon.com/dp/B0FRM8KHZF) at $69, 4.2 from 5 ratings |
| 5 V supply for the Pi, 24 V to 5 V 5 A, USB-C | [B0CRVW7N2J](https://www.amazon.com/dp/B0CRVW7N2J) | $8.99 | 4.6 | 244 | 300+ | Replaces the $44.95 Pololu. A generic part: check it holds 5.1 V under load before trusting it |
| Stepper driver with motor, StepperOnline closed-loop kit, 2 N·m | [B0C694KQQP](https://www.amazon.com/dp/B0C694KQQP) | $81.00 | 5.0 | 11 | | Includes the CL57T driver. **The motor has no brake**; see below |
| Lift stage, FUYU FSL40, 600 mm, with motor | [B0784FYLWV](https://www.amazon.com/dp/B0784FYLWV) | $174.40 | 4.6 | 72 | | A lighter, open stage, not the one in the CAD. See "The lift stage" |
| USB-CAN adapter, CANable type | [B0CRB8KXWL](https://www.amazon.com/dp/B0CRB8KXWL) | $18.99 | 4.5 | 157 | 200+ | Not Damiao's own adapter. See "Equivalents that change something" |
| Plywood, Baltic birch 24 × 24 × ¾ in | [B0GL9FN8NZ](https://www.amazon.com/dp/B0GL9FN8NZ) | $45.89 | 4.9 | 13 | 50+ | About three times a hardware store's price |
| 24 V relay, 30/40 A, for the e-stop | [B0BKKPYW3F](https://www.amazon.com/dp/B0BKKPYW3F) | $12.99 | 4.2 | 52 | | Check the contacts' DC voltage rating on arrival |

## On Amazon, but thinly reviewed or dearer

| Part | Amazon listing | Price | Rating | Ratings | Elsewhere | Verdict |
|---|---|---|---|---|---|---|
| Arm, Seeed reBot B601-DM, assembled | [B0H2TWVFSW](https://www.amazon.com/dp/B0H2TWVFSW) | $1,899.00 | 4.0 | 1 | $1,599 at Seeed | $300 more. Buy from Seeed |
| Wheel motors, DM-J4310-2EC | [B0GWL9GD8B](https://www.amazon.com/dp/B0GWL9GD8B) | $194.40 | none | 0 | $129 at Foxtech | $262 more for four. Buy from Foxtech or Seeed |
| Omni wheels, 152 mm aluminium | [B0HMDFXJ9C](https://www.amazon.com/dp/B0HMDFXJ9C) | $99.19 | none | 0 | about $70 for the Nexus wheel | Unbranded and unreviewed; several near-identical listings at $215. Buy the Nexus wheel from a robotics shop |
| Lift stage, FBX100, 600 mm, enclosed | [B0C1422GCJ](https://www.amazon.com/dp/B0C1422GCJ) | $250.00 | 5.0 | 1 | $544.88 at VXB | The stage in the CAD. One rating, "only 1 left". See "The lift stage" |
| Charger, Mean Well NPB-450-24 | [B0GTTWP14J](https://www.amazon.com/dp/B0GTTWP14J) | $144.53 | none | 0 | $134.90 at DigiKey | Unreviewed reseller; another listing asks $384. Buy from DigiKey |
| Ideal diode module, 50 A, 80 V | [B0DDJFBF3B](https://www.amazon.com/dp/B0DDJFBF3B) | $13.99 | 3.9 | 16 | not chosen before | The first buyable candidate I have found. Low rating: test it on the bench at 15 A before it goes on the robot |
| Fisheye camera, ELP 180° 1080p | [B00LQ854AG](https://www.amazon.com/dp/B00LQ854AG) | $44.99 | 4.1 | 65 | | Board size not checked. The cheaper route is a fisheye M12 lens on the innoMaker board: [B0FPXLWTTW](https://www.amazon.com/dp/B0FPXLWTTW), $12.99, 4.1 from 19 ratings |
| XT30(2+2) connectors, 5 pairs | [B0H1Q973LM](https://www.amazon.com/dp/B0H1Q973LM) | $12.99 | 4.0 | 2 | | Ready-made cables are safer than making your own; see WIRING.md |
| USB hub with 7 to 48 V DC input, Coolgear | [B073XV65M4](https://www.amazon.com/dp/B073XV65M4) | $85.98 | 4.1 | 11 | | Runs straight off the battery. A cheaper ordinary powered hub on the 5 V rail also works |

## Not on Amazon

| Part | Where to buy |
|---|---|
| Charging connector pair, TE 2399991-1 and 2399992-1, and their contacts | DigiKey or Mouser. A search for the part number found nothing relevant, and nothing equivalent for robot charging contacts |
| Brake stepper motor, StepperOnline 23HS30-5004D-E1000-B280 | StepperOnline's own site. Amazon has their closed-loop motors, but none with a brake |
| Seeed power discharge module, and a second XT30(2+2) separation board | Seeed |
| Seeed's wrist camera mount | Print it from Seeed's file, or buy Seeed's bracket kit |

Not searched, because any listing will do: screws and nuts, T-nuts, wood screws, limit switches, a small 24 V relay, diodes, a microSD card, the Pi's cooler, and a battery strap.

## The lift stage

There are two real choices on Amazon:

- **FBX100, 600 mm, $250.** This is the same stage I had priced at $544.88 from VXB: enclosed, 1605 ball screw, two MGN15 rails, 600 mm travel. VXB's listing carries this Amazon item's code in its own part number. It is the one the CAD is drawn around. It has one rating and showed "only 1 left".
- **FUYU FSL40, 600 mm, $174.40.** Well reviewed (4.6 from 72), but a lighter stage with one open aluminium rail and a 20 kg vertical rating. I have not checked its dimensions or its stiffness against an arm hanging off it, and the mast foot and arm shelf would need redrawing.

Either way the stage's own motor has no brake, so the brake motor from StepperOnline is still needed.

## Equivalents that change something

- **USB-CAN adapter.** The plan used Damiao's own adapter, which shows up as a serial port. The Amazon ones are CANable-type and show up as a network CAN interface. Seeed's motor library lists both kinds as supported, but the LeRobot setup for this arm is written around the Damiao one. Buy the Damiao adapter for the arm (it comes with it) and treat the CANable as an option for the wheels only.
- **Charger.** A LiTime 24 V 20 A charger is on Amazon at $135.99 with 4.7 from 123 ratings ([B0BLRR73GD](https://www.amazon.com/dp/B0BLRR73GD)). It has no remote on-off input, so the dock's "dead until seated" loop would need a relay on the charger's output. The Mean Well does this with two signal wires and is the simpler build.
- **5 V supply.** The $9 converter has a USB-C lead, which is tidier than feeding the Pi's header pins. The Pi still has to be told the supply is good for 5 A, as described in WIRING.md.

## What it does to the cost

| | Change |
|---|---|
| Lift stage from Amazon, not VXB | about $295 less |
| Battery from Amazon | about $47 less |
| 5 V supply from Amazon | about $36 less |
| Pi 5 kit and plywood from Amazon | about $65 more |
| **Net, buying the arm, motors and wheels elsewhere** | **about $310 less** |
| Extra if the arm, motors and wheels also come from Amazon | about $680 more |

## How this was checked

Searched in the owner's Chrome through the Claude extension, read-only. For each part I recorded the top results' price, star rating, number of ratings and the "bought in past month" badge. I opened two listings to confirm details: the FBX100 stage and the innoMaker camera. I did not read individual reviews, check sellers' histories, or confirm stock beyond what the listing showed.
