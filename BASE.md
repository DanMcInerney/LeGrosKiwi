# Phase 1: the mobile base

> **Historical estimate, 2026-11-24.** For purchases use the [current BOM](BOM.md). For wheel assembly use the [staged instructions](instructions/index.html). For electrical work use the [chassis review](docs/footprint/chassis.md) and [current wiring plan](WIRING.md). The original direct-pack wheel circuit and centered battery layout below have been superseded. The 24 V wheel drives allow 28 V maximum and the proposed pack can reach 29.2 V.


The first thing to build: a base that drives, stops safely and charges itself on a dock, with everything in place for the lift and arm to bolt on later. Amazon listings were checked on 2026-11-24.

This document covers phase 1 only. The whole robot is in [BUILD.md](BUILD.md), [WIRING.md](WIRING.md) and [BOM.md](BOM.md).

**The prototype already had these parts when this estimate was made:** the Raspberry Pi, the arm, the arm's power supply, and Seeed's emergency-stop and discharge module.

## Summary

- **From Amazon: 28 listings, $859.79.** Most have hundreds or thousands of ratings. Six have fewer than 20: the contactor, the ideal diode, the relay modules, the plywood, the countersunk screws and the strap loops.
- **From elsewhere: about $1,182.55.** The wheel motors, the wheels, the charging connector and the charger.
- **Phase 1 total: about $2,040**, plus about $80 of small unsearched items, before tax and shipping.
- **Amazon is weak exactly where the robot is unusual.** It has no well-reviewed large omni wheels, the wheel motors come only from an unreviewed reseller at a 50% markup, and it has no charging connector made for a robot to dock onto.
- **Three Amazon parts need a bench test before they go on the robot:** the contactor, the ideal diode and the 5 V supply.

## Buy on Amazon

"Ratings" is the number of customer ratings. "Monthly" is Amazon's "bought in past month" badge where it showed one.

| Part | Listing | Qty | Each | Rating | Ratings | Monthly | Note |
|---|---|---|---|---|---|---|---|
| Battery, LiTime 24 V 50 Ah LiFePO4, Bluetooth | [B0D94441RH](https://www.amazon.com/dp/B0D94441RH) | 1 | $267.74 | 4.6 | 88 |  | Checked: fits |
| Battery monitor, Victron SmartShunt 500 A | [B0856PHNLX](https://www.amazon.com/dp/B0856PHNLX) | 1 | $100.30 | 4.6 | 4.1K | 700+ | Reads state of charge and charge current |
| Fuse block, Blue Sea 5025, 6 circuits with negative bus | [B000THQ0CQ](https://www.amazon.com/dp/B000THQ0CQ) | 1 | $37.40 | 4.8 | 2.6K | 1K+ | Three circuits stay free for the lift and arm |
| Battery switch, Blue Sea m-Series on/off | [B00445KFZ2](https://www.amazon.com/dp/B00445KFZ2) | 1 | $27.56 | 4.6 | 2.4K | 1K+ | 48 V DC, 300 A |
| Bus bar, Blue Sea 2315, 100 A, 4 studs with cover | [B000OTJ8A0](https://www.amazon.com/dp/B000OTJ8A0) | 1 | $20.02 | 4.7 | 678 | 50+ | Negative bus |
| Main fuse holder with 40 A fuse, Scosche | [B072JHSW5J](https://www.amazon.com/dp/B072JHSW5J) | 1 | $12.99 | 4.5 | 282 | 500+ | Takes 8 AWG |
| Blade fuse assortment, 1 to 40 A | [B0B18NVT5Z](https://www.amazon.com/dp/B0B18NVT5Z) | 1 | $7.19 | 4.6 | 1.9K | 1K+ |  |
| Contactor, 24 V coil, 100 A, HCZ02-100F-24P | [B0F6C17P91](https://www.amazon.com/dp/B0F6C17P91) | 1 | $27.99 | 5.0 | 1 |  | Checked: see note. One rating only |
| E-stop button, 22 mm, two normally closed contacts, 2-pack | [B07R8PTTDX](https://www.amazon.com/dp/B07R8PTTDX) | 1 | $11.99 | 4.4 | 253 | 300+ | Checked: fits the printed bracket |
| Ideal diode module, 50 A, 9 to 80 V | [B0DDJFBF3B](https://www.amazon.com/dp/B0DDJFBF3B) | 1 | $13.99 | 3.9 | 16 |  | Checked: bench-test before use |
| 5 V supply for the Pi, 8 to 32 V in, 5 A, USB-C | [B0CRVW7N2J](https://www.amazon.com/dp/B0CRVW7N2J) | 1 | $8.99 | 4.6 | 244 | 300+ | Checked: load-test before trusting |
| Raspberry Pi Pico with headers | [B08X7HN2VG](https://www.amazon.com/dp/B08X7HN2VG) | 1 | $12.19 | 4.8 | 297 | 300+ |  |
| Relay modules, 3.3 V drive, 10 A at 30 V DC, 10-pack | [B09SZ71K4L](https://www.amazon.com/dp/B09SZ71K4L) | 1 | $12.99 | 4.8 | 17 |  | Checked. Two used; the rest are spares |
| Cameras, innoMaker 1080p USB, 130 degree | [B0CNCSFQC1](https://www.amazon.com/dp/B0CNCSFQC1) | 2 | $18.99 | 4.4 | 179 | 400+ | Rear (docking) and front (driving) |
| 8 AWG silicone wire, 10 ft red and 10 ft black | [B0BYJRDT19](https://www.amazon.com/dp/B0BYJRDT19) | 1 | $23.99 | 4.6 | 373 | 200+ | Battery, main and charge leads |
| 14 AWG silicone wire, 20 ft red and 20 ft black | [B01AO7586O](https://www.amazon.com/dp/B01AO7586O) | 1 | $19.98 | 4.7 | 1.6K | 100+ | Branches |
| Lug crimper with 78 copper lugs and heat shrink | [B0BCDSNWKS](https://www.amazon.com/dp/B0BCDSNWKS) | 1 | $23.79 | 4.4 | 2.1K | 400+ | For 10 to 1/0 AWG |
| XT60 connectors, Amass, 10 pairs | [B074PN6N4K](https://www.amazon.com/dp/B074PN6N4K) | 1 | $10.99 | 4.7 | 2.6K | 100+ | Branch plugs, including the capped ones for later |
| Bearings, 6907-2RS, 10-pack | [B09D2DRQ88](https://www.amazon.com/dp/B09D2DRQ88) | 1 | $21.99 | 4.8 | 273 |  | Four used |
| Plywood, Baltic birch 24 x 24 x 3/4 in | [B0GL9FN8NZ](https://www.amazon.com/dp/B0GL9FN8NZ) | 1 | $45.89 | 4.9 | 13 | 50+ | Listing says 18 mm. A hardware store is cheaper |
| PETG filament, ELEGOO, 1 kg | [B0D41Y3WWZ](https://www.amazon.com/dp/B0D41Y3WWZ) | 2 | $11.04 | 4.6 | 2.5K | 4K+ | About 1 kg is needed for the base parts |
| Heat-set inserts, ruthex M2 to M5 | [B08K1BVGN9](https://www.amazon.com/dp/B08K1BVGN9) | 1 | $23.99 | 4.7 | 883 | 500+ | Keel. Its M5 inserts are 9.5 mm, too long for the hub flange: the hubs take the short ones, [B09MTRT9T7](https://www.amazon.com/dp/B09MTRT9T7) |
| Screw assortment, M3 to M6 socket head, to 35 mm | [B0FG2964F5](https://www.amazon.com/dp/B0FG2964F5) | 1 | $23.99 | 4.6 | 2.8K | 1K+ |  |
| M3 x 10 countersunk screws, 160 | [B0GDWC5T1D](https://www.amazon.com/dp/B0GDWC5T1D) | 1 | $8.99 | 4.6 | 13 | 50+ | Motor to wheel mount: 24 used |
| Thread-locker, blue 243 type | [B0CHM5QS3N](https://www.amazon.com/dp/B0CHM5QS3N) | 1 | $9.99 | 4.7 | 1K | 2K+ |  |
| Nylon standoffs, M2.5, 350 pieces | [B0CKBWQSNY](https://www.amazon.com/dp/B0CKBWQSNY) | 1 | $9.99 | 4.5 | 271 | 100+ | Boards to the deck |
| Battery strap kit, 1 in x 48 in | [B0D46WHNXS](https://www.amazon.com/dp/B0D46WHNXS) | 1 | $8.99 | 4.6 | 307 | 500+ |  |
| Strap loops, 1 in, stainless | [B0GQ3PYQN6](https://www.amazon.com/dp/B0GQ3PYQN6) | 1 | $5.82 | 4.4 | 12 | 50+ |  |
| **Amazon subtotal** | | | **$859.79** | | | | |

Not searched, because any listing will do: a short length of 18 AWG wire for the logic, two inline blade-fuse holders (charge input and logic), a few resistors and 1N4007 diodes, wood screws, a USB lead for the battery monitor (Victron's VE.Direct to USB cable), and a powered USB hub. Allow about $80.

## Buy elsewhere

| Part | Qty | Each | Where | Why not Amazon |
|---|---|---|---|---|
| Wheel motors, Damiao DM-J4310-2EC, with their XT30(2+2) cables | 4 | $132.60 | Foxtech | Amazon has them at $194.40 from an unreviewed reseller, shipping in 2 to 4 weeks |
| Omni wheels, Nexus 152 mm aluminium (14083 or 14085) | 4 | $75.90 | OzRobotics or RobotShop | Price includes a share of $22 shipping. See the wheel section |
| Charging connector, TE 2399991-1 (robot) and 2399992-1 (dock), with contacts | 1 | $171.75 | DigiKey | Nothing equivalent on Amazon |
| Charger, Mean Well NPB-450-24 | 1 | $134.90 | DigiKey | Amazon alternative below |
| Second Damiao USB-CAN adapter and separation board | 1 | $33.90 | Seeed or Foxtech | Not needed yet: borrow the arm's until the arm goes on |
| 2x4 stud, one, and a 12 mm board offcut for the dock | 1 | $8.00 | hardware store | Battery blocks, funnel blocks, e-stop post, dock base |
| **Subtotal** | | **$1,182.55** | | |

## Wheels: what Amazon has

I searched six ways, including sorted by review score. There is no popular, well-reviewed omni wheel on Amazon above toy size.

| Wheel | Listing | Price each | Rating | What the listing says |
|---|---|---|---|---|
| 152 mm double aluminium omni, a copy of the Nexus 14085 | [B0HMDFXJ9C](https://www.amazon.com/dp/B0HMDFXJ9C) | $99.19 | none | 152 mm, 28 rollers, 804 g, 40 kg load, "for 14085". First listed 2026-09-30 |
| 127 mm aluminium omni, single row | [B0H1LWV8GB](https://www.amazon.com/dp/B0H1LWV8GB) | $48.99 | none | 11 silicone rollers, 30 kg load, set-screw or key mounting, bore not stated. First listed 2026-05-13 |
| 100 mm double plastic omni | [B0DQ5173WT](https://www.amazon.com/dp/B0DQ5173WT) | $42.29 | 5.0 from 4 | 20 kg load |
| Mecanum sets, 100 mm steel, set of 4 | several | $131 to $171 | none, or 3.0 from 1 | |

- **My recommendation is still the Nexus 152 mm wheel from a robotics shop**, at about $70 each. It has a published drawing, which the printed hub is drawn to, and it is the cheapest of the 152 mm options.
- **The $99 Amazon wheel is probably the same pattern** (its listing says "for 14085"), but that is the seller's claim and it has no reviews.
- **Smaller wheels are a worse trade here.** The robot weighs about 39 kg with the arm on, so each wheel carries about 10 kg and more over a bump. The 100 mm plastic wheel's 20 kg rating leaves little margin, and smaller wheels handle door thresholds and rugs worse. Changing wheel size would also mean redrawing the deck height, wheel mounts and dock.

## Spec checks on the chosen listings

I opened each of these listings and compared what it states with what the design needs.

| Part | The design needs | The listing states | Verdict |
|---|---|---|---|
| Battery | 260 x 168 x 211 mm, M8 terminals, 50 A continuous | 10.24 x 6.61 x 8.27 in (260 x 168 x 210 mm), M8 x 16 bolts, 50 A BMS, stops charging below 0 °C | Fits. Its weight is given as 21 lb in one place and 13.3 lb in another; the model uses 21 lb |
| Contactor | 24 V coil; contacts with a stated rating of at least 40 A at 32 V DC | 24 V coil, 100 A, 1000 V DC, sealed, plus an auxiliary contact. Main contacts are polarised | Meets the rating on paper, at $28 against $108 for the TE part. Only one rating. The auxiliary contact is useful: it tells the Pico whether the contactor has really opened. Wire the positive lead to the marked terminal |
| E-stop button | 22.3 mm hole, panel up to 4 mm, two normally closed contacts, 60 mm behind the panel | 22 mm hole, panel up to 6 mm, 2 NC, 40 mm head, 39 x 29 x 73 mm overall | Fits the printed bracket |
| Ideal diode | 20 A at 30 V, blocking reverse current | 9 to 80 V, 50 A, 0.04 V drop, extra cooling above 25 A | Enough on paper. Rated 3.9 from 16, so test at 15 A on the bench. The listing notes about 5 V appears on the input side with nothing connected; it cannot drive a load |
| 5 V supply | 5 V at up to 5 A from a battery that reaches 29.2 V | 8 to 32 V in, 5 V 5 A out, USB-C | Input range covers it. A generic part: confirm it holds 5.1 V with the Pi and cameras running |
| Relay modules | Switched from a 3.3 V Pico pin; contactor coil and charger-enable loop | 3.3 V drive, opto-isolated, 10 A at 30 V DC | Fine |
| Cameras | 32 mm board, 28 mm hole square, swappable lens | 32 x 32 mm board, four M2 holes, M12 lens, 103 degrees across | Fits the camera pads |
| Plywood | 610 mm square, 18 mm thick | 24 x 24 x 3/4 in, "18 mm" | Fits. Measure the thickness on arrival; the wheel mounts assume 18 mm |
| Lug crimper | 8 AWG lugs for the battery's M8 studs | Crimps 10 to 1/0 AWG, 78 lugs | Covers 8 AWG. Lug hole sizes are not listed; M8 lugs may need buying separately |
| Wheel motor (Amazon listing) | DM-J4310-2EC, 24 V | That part, $194.40, third-party seller, "usually ships within 5 to 6 days", delivery 2 to 4 weeks, no ratings | Not recommended at that price |

Three things I checked and decided against:

- **A $15.88 "continuous duty" 24 V solenoid** ([B0BDF52LK5](https://www.amazon.com/dp/B0BDF52LK5), 4.3 from 41). Its own listing says it needs breaks and is really a starter solenoid. Not suitable as the e-stop contactor, which is closed all day.
- **An XT30(2+2) cable** ([B0H7W3C7DD](https://www.amazon.com/dp/B0H7W3C7DD), $24.99, unrated). It is made for 3D-printer boards, with 18 AWG power wires. Nothing confirms its signal pins match Damiao's motors, and a swapped pair damages them. Buy the motor cables with the motors.
- **A CANable-type USB-CAN adapter** ([B0CRB8KXWL](https://www.amazon.com/dp/B0CRB8KXWL), $18.99, 4.5 from 157). It works as a network CAN interface, which Seeed's motor library supports, but HEI's LeRobot fork is written around Damiao's own adapter. Use the arm's adapter for the wheels for now.

## The charger: two routes

| | Mean Well NPB-450-24, DigiKey, $134.90 | LiTime 24 V 20 A, Amazon, $135.99 |
|---|---|---|
| Listing | | [B0BLRR73GD](https://www.amazon.com/dp/B0BLRR73GD), 4.7 from 123 |
| Charge voltage | Earlier proposal superseded. Bench-qualify the pack profile and isolate the wheel bus | Fixed 29.2 V exceeds the 24 V wheel-drive maximum |
| "Dead until seated" | Two signal wires to its remote input | Needs a 30 A relay and a small 12 V supply in the dock, switched through the connector's signal pins |
| Output | Terminals | Anderson plug on a lead |

The Mean Well is the simpler and safer build, and costs the same. The LiTime route works if you want everything from Amazon.

## The charging contacts

Amazon has nothing made for a robot to back onto. I searched for robot and mower charging contacts, spring contacts and magnetic connectors.

- **Magnetic pogo connectors** on Amazon are 2 to 5 A parts. The charger delivers 13.5 A.
- **Anderson SB50 plugs** are well reviewed and carry 50 A, but they need to line up within a couple of millimetres and take a firm push to mate. The dock's funnel only centres the robot to about 4 mm.
- **The TE pair from DigiKey** is built for this job: it tolerates 15 mm of sideways error and has spare signal pins for the "seated" and "enable" loops. It stays the choice.

## What is in the base, and what waits

| In phase 1 | Waits for the lift and arm |
|---|---|
| Deck, cut and drilled with **every** hole, including those for the lift's foot and struts | Lift stage, its motor, driver, brake, limit switches and drag chain |
| Four wheel mounts, motors, bearings, hubs and wheels | Arm, shelf plate, steel brackets, clamp bars |
| Battery, its three wood stops and strap | Second USB-CAN adapter and separation board |
| All power and safety parts: main fuse, switch, contactor, e-stop, fuse block, bus bar, battery monitor | Wrist and overview cameras |
| Pico, 5 V supply, rear camera, front camera | Lidar (when navigation is written) |
| Charging connector, stand and keel on the robot; the dock | |

**Printed parts for phase 1**, about 1 kg of filament: `wheel_pod` x4, `hub_adapter` x4, `connector_stand`, `dock_keel`, `dock_holder`, and `estop_bracket`, `camera_socket` and `camera_head`, which are used now and move onto the lift later.

**Two temporary mounts**, both using parts the finished robot needs anyway:

- **E-stop.** Its printed bracket bolts to the lift stage, which is not there yet. Screw a 300 mm offcut of the 2x4 upright to the deck where the lift's foot will go and fix the bracket to it with wood screws through its slots.
- **Front camera.** Screw `camera_socket` to the deck near the front edge and stand the 436 mm extrusion post and `camera_head` in it. The same three parts later move onto the arm's shelf.

## Wiring for the base

The full plan is [WIRING.md](WIRING.md). The base uses the same layout with the lift and arm branches left as capped plugs.

```mermaid
flowchart LR
  BAT["Battery 24 V 50 Ah"] --> F0["Main fuse 40 A"] --> NB(("battery node"))
  NB --> SW["Main switch"] --> NA(("switched node"))
  NA --> FL["Fuse 5 A"] --> REG["5 V supply"] --> PI["Pi, Pico, cameras"]
  FL --> ES["Two-channel stop monitor<br/>monitored RESET"] --> EN["Independent hardwired START latch<br/>Pico veto only"] --> KC["Monitored coil paths"]
  NA --> K["Redundant monitored DC load contacts"] --> FB["Fuse block"]
  FB -->|protected| WR["Qualified 24 V rail + braking-energy sink"] --> WH["4 wheel motors"]
  FB -.->|15 A, capped| ARM["Arm, later"]
  FB -.->|10 A, capped| LIFT["Lift, later"]
  DOCK["Dock charger"] -. connector .-> CF["Fuse 20 A"] --> ID["Ideal diode"] --> NB
```

Battery negative goes through the battery monitor's shunt to the bus bar, and every negative lead returns to that bar.

**Room left for the lift and arm:**

| Provision | Sized for the whole robot? |
|---|---|
| Battery, 50 Ah with a 50 A limit | Yes. The branch fuses add up to 45 A, and the main fuse is 40 A |
| Main protection and switchgear | Stage 6 still needs a validated stop and restart schematic, DC-rated final load contacts and external-device feedback for the combined loads. See [WIRING.md](WIRING.md#emergency-stop). |
| Fuse block | Six circuits: one for the wheels, one each reserved for the arm (15 A) and the lift (10 A), three spare |
| Arm and lift branches | Fit the XT60 plugs now and cap them, so adding the arm and lift needs no rewiring |
| 5 V supply | 5 A. The Pi with four cameras and the Pico stays inside that |
| USB ports | Phase 1 already has five devices: wheel CAN adapter, Pico, two cameras and the battery monitor. That is one more than the Pi's four ports, so the powered hub is needed now. Put the cameras on the Pi's own ports and the slow devices on the hub. The arm later adds three more |
| Pico pins | The base uses about seven: e-stop state, contactor state, enable relay, seated loop, charge-loop relay, bus voltage, and one spare. The lift later needs about seven more; the Pico has 26 |
| Charger and dock | Unchanged by the lift and arm |
| Deck holes | The old deck file locates the centered mast. Keep the wheel module pattern for the stock deck. Reserve the actual mast and battery geometry before drilling other holes. |

The documented Seeed module is a candidate for a wheel bench test if the prototype has it. Qualify its threshold and resistor energy rating before relying on it for a loaded stop. [Voltage limits and test sequence](docs/footprint/chassis.md)

**Wiring points to get right on the base:**

- **Contactor polarity.** The Amazon contactor's main contacts are polarised. Battery side to the terminal marked positive.
- **Contactor state.** Check the switched bus directly before enable. An auxiliary contact on a confirmed variant can provide a second indication.
- **E-stop.** Contact 1 in the contactor's coil circuit, contact 2 to a Pico input.
- **Charge lead in 8 AWG.** The TE connector's power contacts take 10 or 8 AWG only.
- **Motor cables.** Use the XT30(2+2) cables that come with the motors, and never plug or unplug them with power on.
- **Speed.** The first-drive program defaults to 0.1 m/s, caps translation at 0.3 m/s and ramps the command. Record stopping distance on the intended floor. [Bench software](instructions/scripts/README.md)

## Where to start

Decided on 2026-11-24: the base keeps its four printed omni-wheel mounts, because sideways motion matters. A prebuilt hub-motor kit (ODrive BotWheel and S1, $558) would have been simpler to build, but it only drives and turns.

The smallest base that proves the idea is wheels, motors, battery, power wiring, the Pi, and the dock. The cameras, their mounts and the lidar can wait; drive it by remote.

Each step is small and testable, and the risky part, the printed wheel module, is proved on one wheel before the other three are printed.

1. **Order everything for phase 1.** The motors and wheels are drawn from their makers' drawings, so buy all four of each; the risk is in the printed fits, not in the bought parts.
2. **Print one `wheel_pod` and one `hub_adapter` while you wait.** Check three fits when the parts arrive: the bearing presses into the pod, the hub turns freely in the bearing without rattling, and the hub's spigot fits the wheel's bore. If a fit is off, change the clearance in `cad/params.py`, rebuild, and reprint that one part.
3. **Build the power board on a bench.** Battery, main fuse, switch, contactor, e-stop, fuse block and battery monitor on a scrap of board. Check every voltage with a multimeter before anything else is connected. This is where you learn crimping, with nothing that moves.
4. **Spin one motor.** Set its ID with Damiao's Windows tool, then drive it from the Pi through the arm's USB-CAN adapter.
5. **Assemble one whole wheel module** and spin it by hand and under power. Look for wobble and listen for rubbing.
6. **Print the other three sets, cut and drill the deck, and fit all four modules,** then the battery and the wiring.
7. **Drive it by remote,** capped at 0.3 m/s to begin with.
8. **Charge it by hand** through a plug, watching the battery monitor.
9. **Build the dock:** the connector, the funnel and the "seated" wire. Drive on by remote and watch it charge. Automatic docking comes after that.

Tools beyond the parts list: a multimeter, a drill, a saw for the deck's corner cuts, wire strippers, a heat gun, and a soldering iron for the heat-set inserts and XT60 plugs.

## What I did not check

- Individual reviews, sellers' histories, or stock beyond what each listing showed.
- Anything on a bench: the contactor's coil current and closing behaviour, the diode at 15 A, the 5 V supply under load.
- The Amazon 152 mm wheel's hole pattern against the Nexus drawing.
- Lug hole sizes in the crimper kit.
- The lesser parts listed as "not searched".
