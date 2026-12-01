"""Make the mass distribution and wheel-reaction figures from the study exports."""
import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Polygon

DOC = Path(__file__).resolve().parents[1] / "docs/footprint"
PAPER, INK, TEAL, RUST = "#faf9f5", "#1d3335", "#007271", "#ab482d"
plt.rcParams.update({"figure.facecolor": PAPER, "axes.facecolor": PAPER, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False, "font.size": 11})


def wheel_figure(cases, selected):
    keys = ["24x24-serviced", "23.5x23.5", "23x23", "22.5x22.5", "22x22", "24x23", "24x22", "23x22"]
    y = np.arange(len(keys))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12, 6), sharey=True, gridspec_kw=dict(wspace=.20))
    fig.subplots_adjust(left=.14, right=.97, top=.78, bottom=.22)
    fig.suptitle("How much weight stays on the lightest wheel?", x=.075, y=.97, ha="left",
                 fontsize=23, fontweight="bold")
    fig.text(.075, .877, "900 mm lift  ·  1.5 kg full-extension stress load  ·  least favorable heading  ·  level floor")
    for index, (axis, key, title) in enumerate([(ax, "rest_lightest_N", "Parked"),
                                               (bx, "level_stop_lightest_N", "Braking at 0.5 m/s²")]):
        axis.set_title(title, loc="left", fontweight="bold", fontsize=15, pad=12)
        for pos, name in zip(y, keys):
            candidate = cases[name]
            record = (selected["full_reach"] if name=="24x22" else
                      candidate.get("with_candidate_mounting_hardware", candidate["full_reach"]))
            best = record["nominal"][key]
            lower = record["roller_rows_and_preload"][key]
            axis.plot([lower, best], [pos, pos], color="#abc5bd", lw=3, zorder=1)
            axis.scatter(best, pos, c=TEAL, s=55, zorder=2)
            axis.scatter(lower, pos, facecolors=PAPER, edgecolors=RUST, marker="D", s=39, zorder=3)
            axis.annotate(f"{best:.1f}", (best, pos), xytext=(7, 0), textcoords="offset points",
                          va="center", fontsize=10, color=INK)
        axis.set_xlabel("Normal force (N)")
        axis.set_xlim(-2, 41 if index==0 else 15)
        axis.grid(axis="x", color="#d6deda", linewidth=.65)
        axis.spines["left"].set_visible(False)
        axis.tick_params(axis="y", length=0, pad=10)
    ax.set_yticks(y, [f'{name.split("-")[0].replace("x", " × ")} in' for name in keys])
    ax.invert_yaxis()
    fig.text(.075,.098,"●   Nominal contact center and equal wheel preload",color=TEAL,fontsize=11)
    fig.text(.515,.098,"◇   Worst roller row and ±2% diagonal preload",color=RUST,fontsize=11)
    fig.text(.075,.032,"Each layout uses the 28 mm Nexus hub datum. The selected 24 × 22 has a fixed overview camera. The other layouts carry the earlier camera post.",fontsize=9)
    fig.savefig(DOC / "wheel-loads.png", dpi=160)
    plt.close(fig)


def mass_figure(case):
    with (DOC/"mass-24x22.csv").open(newline="", encoding="utf-8") as f:
        ledger = list(csv.DictReader(f))
    # Apply signed rows at the same point, including removing blanket allowances.
    centers = {}
    for row in ledger:
        if float(row["mass_kg"]) == 0:
            continue
        point = tuple(round(float(row[k]), 3) for k in ("cx_mm","cy_mm","cz_mm"))
        centers[point] = centers.get(point, 0.) + float(row["mass_kg"])
    with (DOC/"mass-24x22-groups.csv").open(newline="",encoding="utf-8") as f:
        groups = list(csv.DictReader(f))
    whole = next(r for r in groups if r["assembly"]=="WHOLE ROBOT")
    groups = sorted((r for r in groups if r["assembly"]!="WHOLE ROBOT" and float(r["estimated_kg"])>0),
                    key=lambda r: -float(r["estimated_kg"]))
    fig, (ax, bx) = plt.subplots(1,2,figsize=(13,7.7),gridspec_kw={"width_ratios":[1.23,1]})
    fig.subplots_adjust(left=.08,right=.95,top=.80,bottom=.19,wspace=.26)
    fig.suptitle("Where the mass sits",fontweight="bold",fontsize=25,x=.065,y=.968,ha="left")
    fig.text(.065,.882,"24 × 22 in chassis   ·   fixed overview camera   ·   lowered at joint zero   ·   modeled component masses")
    half = np.array(case["dimensions_mm"][:2])/2
    area = next(r for r in json.loads((DOC/"fit.json").read_text())["candidates"] if r["id"]=="24x22")["deck_area_mm2"]
    leg = np.sqrt((4*np.prod(half)-area)/2)
    h,k=half
    corners=[(-h,k-leg),(-h+leg,k),(h-leg,k),(h,k-leg),(h,-k+leg),(h-leg,-k),(-h+leg,-k),(-h,-k+leg)]
    ax.add_patch(Polygon(corners,closed=True,facecolor="#ecebe2",edgecolor="#72837c",linewidth=1.4))
    hx,hy=case["wheel_halfspans_mm"]
    ax.plot([-hx,hx,hx,-hx,-hx],[-hy,-hy,hy,hy,-hy],color="#5c7072",linestyle="--",lw=1.15,label="Wheel contact polygon")
    for (x,y,z),kg in sorted(centers.items(),key=lambda item:-item[1]):
        if kg>0.0005:
            ax.scatter(x,y,s=4+kg*50,color=TEAL,alpha=.37,lw=0)
    ax.scatter(float(whole["cx_mm"]),float(whole["cy_mm"]),marker="P",s=133,color=INK,
               edgecolors="white",lw=1,label="Folded, empty center of gravity",zorder=6)
    loaded = case["full_reach"]
    ax.add_patch(Circle(loaded["cg_circle_centre_mm"], loaded["cg_circle_radius_mm"],facecolor="none",
                        edgecolor=RUST,lw=1.75,label="Raised, loaded center as arm turns"))
    ax.set_aspect("equal")
    ax.set(xlim=(-350,505),ylim=(-360,365),xlabel="Chassis x (mm)    → forward",ylabel="Chassis y (mm)    → left")
    ax.grid(color="#cdd6cf",lw=.5)
    ax.set_axisbelow(True)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower left", bbox_to_anchor=(.102,.013), fontsize=10, frameon=False)
    bx.set_title("Folded assembly by mass",loc="left",fontsize=15,fontweight="bold",pad=16)
    names={"Fixed mast, drive and loom":"Mast, drive and loom","Battery and retention":"Battery and restraints",
           "Shelf, trucks and moving accessories":"Shelf and moving parts","Articulated arm and wrist":"Arm and wrist",
           "Wheel modules and links":"Four wheel modules","Mobile electrical and installation":"Electrical and installation"}
    for i,r in enumerate(groups):
        name=names.get(r["assembly"], r["assembly"])
        mass=float(r["estimated_kg"])
        bx.barh(i,mass,color=TEAL,height=.16)
        bx.text(0,i-.27,name,fontsize=10.5)
        bx.text(22.3,i-.22,f"{mass:.2f} kg",ha="right",fontsize=10.5,color=INK)
    bx.set_ylim(len(groups)-.55,-.75)
    bx.set_xlim(0,22.7)
    bx.axis("off")
    fig.savefig(DOC/"mass-distribution.png",dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    cases=json.loads((DOC/"balance-nexus.json").read_text())["cases"]
    selected=json.loads((DOC/"balance-24x22.json").read_text())["cases"]["24x22"]
    wheel_figure(cases, selected)
    mass_figure(selected)
