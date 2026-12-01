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
  note
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STAGES = {1: "One motor on the bench", 2: "One wheel module", 3: "Four wheel modules", 4: "Deck and first drive",
          5: "Battery power", 6: "Stop button", 7: "Raspberry Pi on board", 8: "Lidar", 9: "Charging dock",
          10: "Lift", 11: "Arm and cameras", 12: "Whole-robot checks"}
WRITTEN = (1, 2, 3, 4, 5)        # stages whose instructions exist
STATUS = {"have": "On hand", "ordered": "Bought or ordered", "in cart": "In the cart",
          "buy": "Buy for this stage", "wait": "Do not buy yet"}
SURE = {"exact": "checked listing", "spec": "no listing picked", "open": "not settled"}


def rows():
    out = []
    with open(ROOT / "bom.csv", newline="", encoding="utf-8") as f:
        for n, r in enumerate(csv.DictReader(f), 2):
            try:
                r["stage"] = int(r["stage"])
                r["qty"] = int(r["qty"])
                r["usd"] = float(r["unit_usd"]) if r["unit_usd"] else None
            except ValueError as e:
                sys.exit(f"bom.csv line {n}: {e}")
            if r["status"] not in STATUS or r["sure"] not in SURE or r["kind"] not in ("part", "tool") or r["stage"] not in STAGES:
                sys.exit(f"bom.csv line {n}: bad stage, kind, status or sure value")
            out.append(r)
    return out


def money(x):
    return f"${x:,.2f}"


def line_total(r):
    return r["qty"] * r["usd"] if r["usd"] is not None else 0.0


def where(r):
    if r["link"]:
        return f"[{r['where']}]({r['link']})"
    return r["where"] or ""


def markdown():
    rs = rows()
    md = ["# LeGrosKiwi-24M: the parts list", "",
          "The [source CSV](bom.csv) lists the parts and tools for the LeGrosKiwi prototype. Each stage of the [build manual](instructions/index.html) uses the same list. Edit the CSV to update the generated lists.", "",
          "The stage 6 stop-control allowances, stage 9 dock basket, stage 10 side-lift basket and mobile-power notes were reviewed on 1 December 2026. Other prices are from 24–25 November 2026. Totals include priced rows, before shipping, taxes and fabrication. [Side-lift CAD and checks](docs/lift/README.md) · [Wheel and battery compatibility](docs/footprint/chassis.md)", "",
          "## How to read it", "",
          "- **Status** records the prototype builder's inventory and buying plans. When planning your own build, count the parts and tools you already have against the quantities for each stage.",
          "- **How sure** says how far to trust the row: a *checked listing* is a specific product whose page was read; *no listing picked* means what to get is known but no product has been chosen; *not settled* means it depends on a choice or a measurement that has not been made.",
          f"- **Stages {WRITTEN[0]} to {WRITTEN[-1]} have written instructions**, and their rows cover every part, wire, connector and tool those instructions use.",
          f"- **Stages {WRITTEN[-1] + 1} to 12 are not written yet.** Their rows list the main parts from the design, including items already bought for the prototype. Defer new purchases until each stage specifies its wiring, connectors and fit checks.", ""]
    md += ["## Money", "", "| | Parts and tools |", "|---|---|"]
    for key, label in STATUS.items():
        if any(r["status"] == key for r in rs) and key != "have":
            md.append(f"| {label} | {money(sum(line_total(r) for r in rs if r['status'] == key))} |")
    md.append(f"| **Everything with a price** | **{money(sum(line_total(r) for r in rs))}** |")
    unpriced = sum(1 for r in rs if r["usd"] is None and r["status"] not in ("have",))
    md += ["", f"{unpriced} rows have no price yet and are not in these sums.", ""]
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
            name_ = r["part"] + (" *(tool)*" if r["kind"] == "tool" else "")
            md.append(f"| {name_} | {r['qty']} | {money(r['usd']) if r['usd'] is not None else ''} | {where(r)} | {STATUS[r['status']]} | {SURE[r['sure']]} | {r['note']} |")
        md.append("")
    md += ["## Printed parts", "", "Printed in PETG from the files in `cad/out/print/`. They cost filament only.", "",
           "| Stage | Parts |", "|---|---|",
           "| 2 and 3 | `wheel_pod` x 4, `hub_adapter` x 4 |",
           "| 6 | `estop_bracket` |", "| 8 | `lidar_riser` |",
           "| 9 | `connector_stand`, `dock_keel`, `dock_holder` |",
           "| 10 | The retail side-lift frame uses drilled metal stock. Open the [side-lift fabrication parts](cad/out/consumer-lift/parts/) for its individual shapes. |",
           "| 11 | `clamp_bar` x 2, `camera_socket`, `camera_head`; the wrist camera mount is Seeed's own file |", ""]
    return "\n".join(md) + "\n"


def stage_lists(n):
    """For the manual: rows to buy now, deferred rows, and the builder's inventory or cart."""
    rs = [r for r in rows() if r["stage"] == n]
    return ([r for r in rs if r["status"] == "buy"], [r for r in rs if r["status"] == "wait"],
            [r for r in rs if r["status"] in ("have", "ordered", "in cart")])


if __name__ == "__main__":
    (ROOT / "BOM.md").write_text(markdown(), encoding="utf-8")
    rs = rows()
    print(f"BOM.md: {len(rs)} rows from bom.csv")
