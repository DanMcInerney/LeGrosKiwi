"""The parts list: read bom.csv, write BOM.md, and hand rows to the build manual.

bom.csv is the only parts list. BOM.md and every shopping list in
instructions/ are written from it, so they cannot disagree.

    uv run python tools/make_bom.py

Columns of bom.csv:
  stage     1 to 12: the stage of instructions/ that first needs the part
  kind      part or tool
  part, qty, unit_usd (blank when not known), where, link
  status    have | ordered | in cart | buy | wait
  sure      exact (a checked listing) | spec (what to get is known, no listing
            picked) | open (depends on a choice or a measurement not yet made)
  note, basket (common, anderson, te-reference, or shelf-camera-reference)
"""
import csv
import sys
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = {1: "One motor on the bench", 2: "One wheel module", 3: "Four wheel modules", 4: "Deck and first drive",
          5: "Battery power", 6: "Stop button", 7: "Raspberry Pi on board", 8: "Lidar", 9: "Charging dock",
          10: "Lift", 11: "Arm and cameras", 12: "Whole-robot checks"}
WRITTEN = (1, 2, 3, 4, 5)        # stages whose instructions exist
STATUS = {"have": "On hand", "ordered": "Bought or ordered", "in cart": "In the cart",
          "buy": "Buy for this stage", "wait": "Do not buy yet"}
SURE = {"exact": "checked listing", "spec": "no listing picked", "open": "not settled"}


def rows(*, include_reference=False):
    out = []
    with open(ROOT / "bom.csv", newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            try:
                r["stage"] = int(r["stage"])
                r["qty"] = int(r["qty"])
                r["usd"] = Decimal(r["unit_usd"]) if r["unit_usd"] else None
            except (ValueError, InvalidOperation) as e:
                sys.exit(f"bom.csv line {n}: {e}")
            if r["status"] not in STATUS or r["sure"] not in SURE or r["kind"] not in ("part", "tool") or r["stage"] not in STAGES:
                sys.exit(f"bom.csv line {n}: bad stage, kind, status or sure value")
            if None in r or r["basket"] not in {"common", "anderson", "te-reference", "shelf-camera-reference"}:
                sys.exit(f"bom.csv line {n}: bad column count or basket")
            if include_reference or not r["basket"].endswith("-reference"):
                out.append(r)
    return out


def money(x):
    return f"${x:,.2f}"


def line_total(r):
    return (r["qty"] * r["usd"]).quantize(Decimal("0.01")) if r["usd"] is not None else Decimal(0)


def where(r):
    if r["link"]:
        return f"[{r['where']}]({r['link']})"
    return r["where"] or ""


def markdown():
    all_rows = rows(include_reference=True)
    rs = [r for r in all_rows if not r["basket"].endswith("-reference")]
    te = [r for r in all_rows if r["basket"] == "te-reference"]
    md = ["# Parts for the 24 × 22 in LeGrosKiwi", "",
          "The 24 × 22 in side-lift build uses a fresh 18 mm deck, four ordered wheel modules and a rear guided dock. The build manual draws its shopping lists from this ledger. [Source CSV](bom.csv) · [Build manual](instructions/index.html) · [Deck and dock dimensions](docs/footprint/fit.md)", "",
          "Prices are in US dollars. The stop controls, docking interface and side-lift basket were reviewed on 1 December 2026. Other prices are from 24–25 November 2026. Freight, tax, fabrication and unpriced items are additional. [Side-lift hardware](docs/lift/README.md) · [Mobile power requirements](WIRING.md#voltage-headroom)", "",
          "## How to read it", "",
          "- **Status** records the prototype builder's inventory and buying plans. When planning your own build, count the parts and tools you already have against the quantities for each stage.",
          "- **How sure** says how far to trust the row: a *checked listing* is a specific product whose page was read; *no listing picked* means what to get is known but no product has been chosen; *not settled* means it depends on a choice or a measurement that has not been made.",
          f"- **Stages {WRITTEN[0]} to {WRITTEN[-1]} have written instructions**, and their rows cover every part, wire, connector and tool those instructions use.",
          f"- **Stages {WRITTEN[-1] + 1} to 12 are not written yet.** Their rows list the main parts from the design, including items already bought for the prototype. Defer new purchases until each stage specifies its wiring, connectors and fit checks.", ""]
    md += ["## Money", "", "| | Parts and tools |", "|---|---|"]
    for key, label in STATUS.items():
        if any(r["status"] == key for r in rs) and key != "have":
            md.append(f"| {label} | {money(sum(line_total(r) for r in rs if r['status'] == key))} |")
    md.append(f"| **Compact build, priced purchases** | **{money(sum(line_total(r) for r in rs))}** |")
    unpriced = sum(1 for r in rs if r["usd"] is None and r["status"] not in ("have",))
    md += ["", f"{unpriced} compact-build rows still need a price, excluding items on hand. Allow for runner and strap hardware, the removable upper tray, qualified mobile actuator power and the fitted dock adapters and wiring. Totals include the $12 allowance for loose lugs if the crimper kit lacks the required sizes.", ""]
    md += ["| Stage | Total with a price | Still to buy now |", "|---|---|---|"]
    for n, name in STAGES.items():
        sr = [r for r in rs if r["stage"] == n]
        if sr:
            md.append(f"| {n}. {name} | {money(sum(line_total(r) for r in sr))} | {money(sum(line_total(r) for r in sr if r['status'] == 'buy'))} |")
    md.append("")
    for n, name in STAGES.items():
        sr = [r for r in rs if r["stage"] == n]
        if not sr:
            continue
        md += [f"## Stage {n}: {name}" + ("" if n in WRITTEN else " (instructions not written yet)"), "",
               "| Part | Qty | Each | Where | Status | How sure | Note |", "|---|---|---|---|---|---|---|"]
        for r in sr:
            md.append(part_row(r))
        if n == 9:
            anderson = sum(line_total(r) for r in sr if r["basket"] == "anderson")
            te_only = sum(line_total(r) for r in te)
            common = sum(line_total(r) for r in sr if r["basket"] == "common")
            md += ["", f"The Anderson shells, spacers, power cable and four pilot contacts per face cost **{money(anderson)}**. Shared station and robot components add **{money(common)}** in priced purchases. The drawings retain the TE mating datum. Fit the Anderson plates, leads, guards and full-seat cam to the delivered pair. [Dock details](docs/footprint/docking.md)", "",
                   "### TE reference option", "",
                   f"The following rows belong only to the TE comparison. They add **{money(te_only)}** to the shared parts, giving **{money(common + te_only)}** for a TE Stage 9 before crimping or tooling. Compact purchase totals above use the Anderson rows.", "",
                   "| Part | Qty | Each | Where | Status | How sure | Note |", "|---|---|---|---|---|---|---|",
                   *[part_row(r) for r in te]]
        if n == 11:
            md += ["", "The overview bracket has four M2 bosses on a 28 × 28 mm pattern. The innoMaker S1 manual specifies the board size, four Ø2.2 mm holes and a 1 m USB lead. Verify the delivered board pitch, lens and mated cable clearance before fitting four M2 board screws. The wrist carries the Orbbec Gemini 305 in Seeed's printed D405/305 mount. Fix the camera with two M3 × 6 screws only, because its rear holes are 4.8 mm deep. Its USB-C port faces the mount's side slot, so the camera fits upright only. The supplied 1 m lead cannot reach through the carrier; measure the route before choosing the USB 3 lead. Check the wrist clamp, plug and strain relief through the motion range. The shelf-post extrusion and three M5 × 25 socket fasteners remain in the source CSV for the earlier layout. [Seeed D405/305 mount](https://github.com/Seeed-Projects/reBot-DevArm/blob/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step) · [Gemini 305 datasheet](https://new-orbbec3d-s3.s3.amazonaws.com/wp-content/uploads/2026/01/06031142/Orbbec_Gemini-305-Datasheet-V1.0_20260105.pdf) · [innoMaker S1 manual](https://github.com/INNO-MAKER/U20CAM-1080P-S1/blob/main/U20CAM-1080P-S1%20UserManual-v1.1.pdf)"]
        md.append("")
    md += ["## Printed and fabricated parts", "", "The [base print files](cad/out/print/) cover the wheel pods, hub adapters, lidar riser and dock keel. The lift and camera parts have separate drawings below.", "",
           "| Stage | Parts |", "|---|---|",
           "| 2 and 3 | `wheel_pod` x 4, `hub_adapter` x 4 |",
           "| 8 | `lidar_riser` |",
           "| 9 | `dock_keel`. The rear camera and battery-restraint stand uses the TE geometry as its reference. The Anderson connector needs fitted adapter faces and pilot boards. |",
           "| 10 | Cut the lift frame from [metal stock](docs/lift/fabrication.md). Use the [selected motor support plate](cad/out/24x22/motor_lower_plate.step) for the two fixed-camera mounting holes. |",
           "| 11 | Print one [fixed overview bracket](cad/out/24x22/overview_fixed_bracket.stl) and one [Seeed D405/305 wrist mount](https://github.com/Seeed-Projects/reBot-DevArm/blob/9b530bbfd3150d4383e1dadb7fce864c2f64c638/hardware/camera-mounts/b601-camera-mounts/D405_305_Mount.step) in PETG, about 49 g as sliced. The mechanical arm rest is awaiting design. The Stage 10 service pin supports the lift carriage only. [Transport pose and clearance checks](docs/footprint/motion.md) |", ""]
    return "\n".join(md) + "\n"


def part_row(r):
    name = r["part"] + (" *(tool)*" if r["kind"] == "tool" else "")
    price = f"${r['unit_usd']}" if r["usd"] is not None else ""
    return f"| {name} | {r['qty']} | {price} | {where(r)} | {STATUS[r['status']]} | {SURE[r['sure']]} | {r['note']} |"


def stage_lists(n):
    """For the manual: rows to buy now, deferred rows, and the builder's inventory or cart."""
    rs = [r for r in rows() if r["stage"] == n]
    return ([r for r in rs if r["status"] == "buy"], [r for r in rs if r["status"] == "wait"],
            [r for r in rs if r["status"] in ("have", "ordered", "in cart")])


if __name__ == "__main__":
    (ROOT / "BOM.md").write_text(markdown(), encoding="utf-8")
    rs = rows()
    print(f"BOM.md: {len(rs)} compact-build rows, {len(rows(include_reference=True))-len(rs)} reference rows")
