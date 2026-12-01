# Fit of the 24 × 22 in chassis

In the selected transport park, the arm fits inside the **609.6 × 558.8 mm** chassis. The centered turning diameter is **805.7 mm**. In the zero-joint reference fold, the robot is 771.1 mm long and sweeps 934.0 mm. In the raised counter pose, it is 964.1 mm long and sweeps 1,321.3 mm. All three native models project 565.0, 578.9 and 594.4 mm across an opening at ±1°, ±3° and ±5° yaw. [Reopened CAD measurements](../../cad/out/24x22/native-validation.json) · [Park and transfer study](motion.md)

The lift carrier and cable chain fit inside the wheel and deck envelope in the modeled arrangement. The chain approaches the right edge to within 0.8 mm. Fit cable boots, covers and guards before measuring the finished width. [Build guide](../../BUILD.md) · [Lowered assembly STEP](../../cad/out/24x22/assembly-lowered.step) · [Parked robot](../../cad/out/24x22/robot-parked.FCStd) · [Zero-joint fold](../../cad/out/24x22/robot-folded.FCStd) · [Raised robot](../../cad/out/24x22/robot-raised.FCStd) · [Balance](balance.md)

![Rectangular packing study with folded arm outline and rear dock guide detail](fit-plan.png)

*The packing drawing locates the wheel modules, lift, trays and rear guides. For the fixed overview mount, wrist camera and current transport pose, open the selected native assembly.* [Transport park in FreeCAD](../../cad/out/24x22/robot-parked.FCStd)

## Selected layout

Coordinates use +x forward, +y left and floor z=0. The deck remains 18 mm thick, its top 130 mm above the floor. The selected nominal wheel contacts are (±233.81, ±208.41) mm, with 28 mm between the hub mounting faces and 38.4 mm across the rollers. The comparison model previously used the full width when locating each hub. All four bearings, adapters and printed pods retain their original alignment. The nominal clearances under the pods and rear docking keel stay at 41.5 and 72 mm respectively. The drive wheels retain their 152 mm diameter, 38.4 mm width and 45° angles. [Selected deck](../../cad/out/24x22/deck.step) · [Fabrication coordinates](../../cad/out/24x22/deck_holes.csv) · [Vector shop drawing](../deck_drilling.svg)

- **Lift and arm.** The complete mechanism sits 1.0 mm forward and 25.4 mm left of its square-reference position. The arm axis is at (206.0, 25.4) mm throughout 300–900 mm of mounting-face height. Both backers and all eight M8 deck holes follow. The least M8 drill-rim distance to the new perimeter is 39.5 mm. The closest pair of active deck drill rims is 22.5 mm apart. An original drilled sheet would leave only 1.42 mm between a new hole and a different existing hole. The fit uses fresh correctly placed holes. The R38 drag chain keeps its travel, clips and bend. Its rightmost edge has only 0.8 mm nominal inset from the wheel envelope, so an external cover, dress-out or tie head can set the final width.
- **Pack.** Mount the battery with its center at (−130, +60) mm. Two 130 × 20 × 10 mm runners support the case above the 7 mm reserved pod head/washer stack. The fit file gives their positions and clearance. The side stops and strap eyes move together along the sides. The eyes mount to the tops of the 38 mm side stops, with separate hardware for the strap pull. Two 26 mm extensions on the stand engage the rear face of the case. The original stand body left just 4.7 mm behind the illustrated connector. This arrangement leaves 30.7 mm for its wire exit. The modeled terminal/tool reservation covers the full battery top and 40 mm vertically. Match those allowances to the insulated lugs, actual connector tails and cable manufacturer's minimum bend radii. Position and proof-load the stops, runners and strap attachments on the real panel.
- **Electronics and lidar.** Two reservations, each 120 mm fore–aft × 230 mm across × 60 mm high, form a stack centered near (69,109) mm. The lower envelope spans z140–200, the upper z215–275. An open, removable tray and standoffs occupy the intervening 15 mm. The right bay rotates 90°. The lidar moves to (180,44) mm with its original scan height. The individual power devices, drive heat sink, boots and plug bodies require an equipment-level layout, cooling and cable-access check. Place the power terminals at the forward side of the accessible tray to retain the Stage 5 spanner access, and verify the lidar's actual blind sectors with the tray and wiring fitted. The mass model uses allowances for the tray, runners and retention hardware. Weigh the installed assemblies and dressed wiring. [Mass assumptions](mass.md)
- **Wiring.** Existing modules and pockets preserve the motor socket mounting orientation. Adjacent motor separations shorten or stay the same. Lay the 500 mm Stage 4 leads along the underside, tie the extra length clear of the hubs and preserve strain relief at each plug. The swept tray and arm envelopes exclude rigid obstacles. The individual cable paths from the main fuse, drive and battery lugs, the plug's bend at full float and the cable-chain fill still need a physical mock-up. [Base wiring](../../WIRING.md) · [Wheel cable routing](../../instructions/stage-04-deck-and-first-drive/index.html)

## Footprints compared

The eight-layout comparison below holds the earlier moving overview-camera post, wrist envelope and wheel-contact proxy constant. Current rectangular assemblies carry the fixed mast camera and registered wrist mount. [Current native files](../../cad/README.md) · [Camera fit](cameras.md)

The original square-base 342-component side-lift assembly supplies the physical geometry. The tire, bearing, hub, motor and pod move as one unit at each corner. The two rail uprights, both stays, backers, carriage, shelf, arm, cameras, chain clips and cable bend move as one assembly. The arm is folded at the released zero-yaw park pose. The turning diameter is twice the farthest point from the deck center for a full in-place turn. The doorway column is the projected width of the entire folded robot at either sign of 3° yaw, before adding localization error, bumpers, panel tolerance or a driving margin. [Square source assembly](../../cad/out/consumer-lift/assembly-low.step) · [Square reference model](../../cad/out/consumer-lift/robot-folded.FCStd) · [Exact transforms and hull dimensions](fit.json)

| Deck and wheels, length × width (in) | Upper carrier plus wheels, L × W (mm) | Complete folded robot, L × W (mm) | Folded turn Ø (mm) | Doorway at 3° (mm) | Packaging |
|---|---:|---:|---:|---:|---|
| 24 × 24 | 610 × 610 | 770 × 610 | 931 | 633 | Original square |
| 23½ × 23½ | 597 × 597 | 770 × 597 | 944 | 621 | Single tier |
| 23 × 23 | 597 × 584 | 773 × 584 | 962 | 604 | Single tier |
| 22½ × 22½ | 596 × 572 | 771 × 572 | 971 | 595 | Stacked |
| 22 × 22 | 595 × 559 | 770 × 559 | 983 | 583 | Stacked |
| 24 × 23 | 610 × 584 | 777 × 584 | 944 | 608 | Single tier |
| 24 × 22 | 610 × 559 | 771 × 559 | 934 | 583 | Stacked |
| 23 × 22 | 596 × 559 | 771 × 559 | 959 | 583 | Stacked |

The 22-inch square saves 16.0% of the original rectangular wheel footprint and 19.8% of the original chamfered plywood area. The 24 × 22 saves 8.3% of the wheel footprint and 10.3% of the plywood area. The backward shift of the front wheel axle on shorter decks is offset by having to move the mast forward to clear the rear pod and backer. This explains the nearly constant folded length.

**Why moving the pods matters.** The original envelope model placed the nominal square wheel contacts at ±237.48 mm and kept its tire tips at a 609.6 mm span. Cutting only wood gives zero reduction in wheel-to-wheel width or length. The exported plate already has four 45° corner cuts. At each corner, each leg is 188.66 mm, the diagonal cut is 266.8 mm, the pod's outer face is flush with that cut, and the outer M5 hole row lies 18 mm inboard perpendicular to it. Its 5.5 mm hole leaves about 15.25 mm of plywood to the cut. Cutting farther along the pod face would remove flange support. When the whole wheel module moves, this local pattern stays the same. In that comparison the half contact spacings were half the deck dimensions minus 67.32 mm. Current wheel midplanes sit another 3.68 mm inward on each axis. [Wheel dimensions](../../cad/params.py) · [Pod and corner geometry](../../cad/parts.py) · [Ordered module hardware](../../BOM.md)

## Dock capture

The stock guide is 38 mm thick. On the compact versions retain the original 89 mm height and the complete 117.05 mm inner guide face. Reduce the guide to 19 mm thick, then taper only its **outer** face to 8 mm at the mouth over the final 45 mm. Set the two original inner faces, keel and contact datum from the same jig. The straight clearance test translates the complete rear wheel assemblies through the final 140 mm against the dock baseboard and guides, with fixed yaw about the chassis center. Keel-to-guide contact serves alignment. The rear pod must clear the *outer* face independently.

| Width and guide | Minimum gap, centered and straight | Minimum gap at either ±1° yaw and ±4 mm offset | Lateral offset retaining 2 mm gap at ±1° |
|---|---:|---:|---:|
| 24 in, released guides | 14.4 mm | 7.3 mm | 11.4 mm |
| 23½ in square, released guides | 9.9 mm | 2.9 mm | 5.2 mm |
| 23 in square, released guides | 5.4 mm | 0 in projection | Centered gap under 2 mm |
| 22 in wide, 24 in long, constant 19 mm guides | 4.5 mm | 0 in projection | Centered gap under 2 mm |
| 22 in wide, 24 in long, tapered guides | 13.7 mm | 6.1 mm | 8.1 mm |
| 22 in square, tapered guides | 13.7 mm | 6.6 mm | 8.6 mm |

Open CASCADE returned zero unexpected intersections in the nominally seated, repacked STEP assemblies. A separate test sampled five axial positions from seated to 140 mm out at 0° and ±1° yaw and 0 or ±4 mm offset. The smallest sampled **three-dimensional** pod-to-guide gaps were 5.36 mm on the 24 × 22 and 5.73 mm on the 22-inch square with tapered tips. With the released 38 mm guides they were 2.90 mm on the 23½-inch square and zero on the skewed 23-inch square and 24 × 23. These two skew poses intersect by 37.54 and 46.11 mm³, respectively. The horizontal table measures separation in the height band shared by the guide and the moving hardware. In 3D the closest pair can sit just above and below the guide's top edge.

On the selected 24 × 22 the rear pod is 2.69 mm from the inner stay backer. The earlier flat-tire packing study put the front-right tread 47.02 mm from the lower steel lift stop. Verify the delivered roller and retained hardware on the production assembly. The 22-inch square brings those gaps down to 2.03 mm and **1.69 mm**. Tread runout, deck twist and assembly tolerance could close either of the square's gaps. The practical fit depends on checking those loaded clearances before powered motion. [Shelf-camera packing reference STEP](concept-24x22.step) · [Named B-rep checks and docking offsets](step-check.json)

The rigid keel contacts an inner guide around ±11.3 mm at the fully seated axial position in the centered-yaw drawing. The bare pair of 38 mm guides intersects each rear pod by about 295 mm³ at 22 inches width. The revised tip's strength, screws and station hard stop need to withstand docking forces. The electrical connector's allowable offset and yaw, resilient capture, self-centering under drive friction, floor-induced pitch, and safe charge enable still require testing with the actual dock. [Charge interface and bench acceptance](docking.md) · [Open CASCADE checks](step-check.json)

## Historical serviced 24 × 24 in reference

The service comparison uses a fresh 609.6 mm square blank with the same four corner cuts, wheel centers, lift, arm mounting axis and complete dock as the released square. Its folded envelope is **770.1 × 609.6 mm**, with a **930.6 mm** center-pivot turning diameter. This is the same footprint as the first row above. Its pack supports and connector clearance are the changes to compare against the narrower layouts. [Serviced 24-inch STEP](concept-24x24-serviced.step) · [Serviced reference transforms](fit.json) · [Reimport and drill checks](step-check.json)

All positions below are millimeters relative to the wheelbase center, with x forward, y left and z above the floor.

| Item | Installed position and interface |
|---|---|
| Battery | Center (−130, +60), x −214 to −46, y −70 to +190, z 140 to 351. This retains the released +60 mm lateral offset. Moving the case 26 mm forward gives 30.7 mm behind the charge connector. The reserved straight tail uses 30.0 mm. Verify the delivered crimp body, insulated boot and bend. |
| Two runners | 130 × 20 × 10 each. Right runner x −200 to −70, y −35 to −15. Left runner x −190 to −60, y +135 to +155. Both bear on z130 and support the case at z140. Each has 2,600 mm² contact at both ends of the load path. The nearest runner clears a wheel-bolt head gauge by 5.10 mm. The case clears the top of the 7 mm head-and-washer allowance by 3.00 mm. Secure the runners against migration and fit the strap and stops before moving the base. |
| Front and side wood stops | The front stop shifts 26 mm forward to x −46 to −16, y ±44.5. Both side stops shift 11.54 mm forward to x −142.96 to −53.96. Their lateral spans are −100 to −70 and +190 to +220. All run from deck z130 to 168, leaving 28 mm of case height restrained. The strap eyes sit on the side stops centered at x −98.46 and y −80/+200, bottom z168. Use dedicated strap fastenings with sufficient pullout capacity. |
| Rear stop before the dock is fitted | In Stage 5, the fourth wood block is a temporary rear retainer. Use x −244 to −214, y +15.5 to +104.5, z 130 to 168. Temporary pilot centers are (−229, +35) and (−229, +85). The block contacts the case, clears the nearest wheel head by 47.0 mm and leaves at least 21.53 mm of plywood between a temporary pilot rim and the final active holes. Remove this block when fitting the charging stand. |
| Rear stop with the dock fitted | Two 26 × 6 × 28 mm extensions of the stand occupy x −240 to −214, y −65 to −59 and +59 to +65, z 140 to 168. Both touch the stand and the battery's rear wall. This leaves the center open for the charging leads. The STEP shows their finished envelopes. Detail firm attachment or incorporate them into the stand before relying on them under braking. |
| Electronics and lidar | Both unrotated single-tier reservations rise 10 mm, giving z140 to 200. The left bay shifts 14 mm forward to (19,181), leaving 5 mm from the case. The right bay retains (173,−10). The lidar and riser center moves to (162.1,162.1), clearing the wheel fasteners. Actual device bodies, cooling, boot access and cable routes need equipment-level layout. |

The reimported model contains the 342 source components with a new drilled deck, two runners, two inserts and 16 circular keep-out gauges for the Stage 4 screw heads. All 38 active hole gauges cleared the wood. The two 12 mm-deep lidar pilots retained 6 mm of plywood beneath them. The nearest pair of active drill rims is 22.5 mm apart. The outer M5 and lift M8 rims have minimum edge distances of 15.24 and 38.79 mm respectively. The retained rear pod to inner stay backer gap is **1.69 mm**, and the tested worst skewed approach leaves **7.31 mm** to the original dock guides. Measure the as-built pod, backer, wheel runout and deflected deck before powered travel. [Dimensioned source](../../tools/footprint_fit.py) · [STEP gauges and test method](../../tools/footprint_check_step.py)

## Conditional lower limits

With the electronics bays in the single-tier orientations used here, the size search first found complete carrier/chain containment at about **593 mm square (23.35 in)**. Admitting forward chain-bracket overhang gave **581 mm (22.87 in)**. Stacking the two electronics bays, retaining the lateral chain envelope, and fitting 19 mm dock guides gave **552 mm (21.73 in)**. At 21½ inches the original connector stand tabs already cross the chamfer, and the untapered 19 mm dock guides crowd the pods. The stand width and rear-tab position alone require about 547.3 mm for full tab seating with these cuts. The stock 38 mm offboard guides meet the pods around 569 mm width with the robot centered. About 575 mm is needed for even 2 mm centered clearance.

These are 0.1 mm numerical search brackets for a particular arrangement, followed by sensible round-up sizes. Dimensions on the delivered parts and jig errors matter at the millimeter level. The solver searches multiple local arrangements with fixed deck orientation and bolt interfaces. Rotating the battery, changing mount geometry or developing a different enclosure opens other possibilities. [Search results and active constraints](fit.json)

## How the fit was checked

The parametric screen projects the source triangulations into bounded horizontal height bands and looks for separating planes in eight directions. New cross-group pairs with interacting heights require 2 mm horizontal separation, or 5 mm around the electronics reservations. Rigid moving members also occupy the bands up to the top of travel. Eight M8 anchors, all sixteen pod holes, active battery stops, stand, keel and lidar pilots are checked against the new chamfered polygon. The solver accounts for the top-mounted M5 screws and broad washers from Stage 4. The baseline battery box overlaps their plan and starts at the released deck top. The 10 mm runners remove that contact in the repacked layouts. Deck constraints allow original hardware interfaces such as the stand sitting flush at the rear. The fold uses the actual reference triangles at the released park pose. Full extension and stability have separate models. [Fit and envelope data](fit.json) · [Part checks and source](../../tools/footprint_fit.py) · [Raised-arm study](arm.md)

From the repository, run these with the project Python environment. The folded pose uses the reference arm meshes exported by the existing consumer-lift CAD builder with its private-arm option. The optional STEP export carries the mechanical assembly and native arm mounting plate. A checkout with only the public files can recover the same 35 mesh objects from the native folded model. Open `cad/out/consumer-lift/robot-folded.FCStd` in FreeCAD and run the following in its Python console. Set the shell environment variable `KIWI_FOLDED_REFERENCE` to the resulting NPZ when running the project scripts.

```python
from pathlib import Path
import numpy as np
import tempfile
mesh_file = Path(tempfile.gettempdir()) / "kiwi-folded-reference.npz"
arms = [o for o in App.ActiveDocument.Objects if o.isDerivedFrom("Mesh::Feature")]
assert len(arms) == 35
arrays = {o.Label+"__vertices": np.asarray([[v.x, v.y, v.z] for v in o.Mesh.Topology[0]]) for o in arms}
arrays.update({o.Label+"__faces": np.asarray(o.Mesh.Topology[1], dtype=int) for o in arms})
np.savez_compressed(mesh_file, **arrays)
print(mesh_file)
```

```powershell
.venv/Scripts/python tools/footprint_fit.py
.venv/Scripts/python tools/footprint_fit_plot.py
.venv/Scripts/python tools/footprint_check_step.py
.venv/Scripts/python tools/footprint_check_step.py --export docs/footprint/concept-24x22.step
# Use the frozen square arm arrays, then apply the selected offset once.
& "<FreeCAD>/bin/python.exe" cad/freecad_export.py docs/footprint/concept-24x22.step --manifest cad/out/consumer-lift/geometry.json --arm-reference cad/out/consumer-lift/private/arm-low.npz --arm-offset-mm 1 25.4 0 --output docs/footprint/robot-24x22-folded.FCStd
```
