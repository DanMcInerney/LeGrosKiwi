"""Draw the selected deck and its complete ordinate schedule. Run cad/build.py first."""
import csv
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.hashsalt"] = "LeGrosKiwi-24x22"
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Polygon, Rectangle

import footprint_fit as F


INK, MUTED = "#193033", "#496366"
POD, LIFT, PACK, STAND, KEEL, LIDAR = "#a64422", "#395e9b", "#4c724e", "#655382", "#835931", "#217185"
STYLES = {
    "wheel pod": ("Wheel pods", POD),
    "lift anchor": ("Lift anchors", LIFT),
    "battery block (wood screw from below)": ("Battery stops", PACK),
    "connector stand": ("Connector stand", STAND),
    "dock keel": ("Dock keel", KEEL),
    "lidar riser (pilot hole, 12 mm deep, not through)": ("Lidar riser", LIDAR),
}


def signed(value):
    return f"{value:+g}".replace("-", "−")


def ordinate_lines(rows):
    """Compress a Cartesian grid, keeping each group's exact signed X/Y pairs."""
    by_x = defaultdict(list)
    for x, y, d, depth in rows:
        by_x[x].append(y)
    by_y = defaultdict(list)
    for x, ys in sorted(by_x.items()):
        by_y[tuple(sorted(ys))].append(x)
    return ["X  " + ", ".join(map(signed, xs)) + "     Y  " + ", ".join(map(signed, ys))
            for ys, xs in by_y.items()]


def main():
    row = F.selected_layout()
    length, width = row["length_mm"], row["width_mm"]
    with (F.SELECTED / "deck_holes.csv").open(newline="", encoding="utf-8") as stream:
        groups = defaultdict(list)
        for item in csv.DictReader(stream):
            groups[item["for"]].append(tuple(float(item[k]) for k in
                ("x_mm_from_centre_forward", "y_mm_from_centre_left", "drill_mm", "depth_mm_from_top")))
    if set(groups) != set(STYLES):
        raise ValueError("Every hole group needs a drawing callout")
    fig = plt.figure(figsize=(14.2, 9), facecolor="white")
    fig.text(.055, .943, "24 × 22 in drive deck", fontsize=29, weight="bold", color=INK)
    fig.text(.056, .903, "18 mm birch plywood   /   top view   /   all dimensions in millimetres", fontsize=13, color=MUTED)
    fig.add_artist(plt.Line2D([.055, .947], [.88, .88], transform=fig.transFigure, color="#bccacd", lw=.9))
    ax = fig.add_axes([.045, .158, .505, .69])
    ax.set_aspect("equal")
    ax.set_axis_off()
    ax.set_xlim(-350, 356)
    ax.set_ylim(-345, 354)
    L, W = length / 2, width / 2
    ax.add_patch(Rectangle((-W, -L), width, length, fill=False, ec="#9caeb0", ls=(0, (4, 4)), lw=.8))
    xy = [(-y, x) for x, y in F.deck_shape(length, width).exterior.coords]
    ax.add_patch(Polygon(xy, fc="#f1eee5", ec=INK, lw=1.6))
    ax.plot([-W, W], [0, 0], color="#8d9c9c", ls="-.", lw=.8)
    ax.plot([0, 0], [-L, L], color="#8d9c9c", ls="-.", lw=.8)
    for role, (_, col) in STYLES.items():
        for x, y, diameter, depth in groups[role]:
            ax.add_patch(Circle((-y, x), diameter / 2, fc="white", ec=col, lw=1))
            ax.plot([-y-4.4, -y+4.4], [x, x], c=col, lw=.55)
            ax.plot([-y, -y], [x-4.4, x+4.4], c=col, lw=.55)
    for yy in (-L, L):
        ax.plot([W+3, W+45], [yy, yy], color=MUTED, lw=.6)
    for xx in (-W, W):
        ax.plot([xx, xx], [L+3, L+38], color=MUTED, lw=.6)
    arrows = dict(arrowstyle="<->", lw=.9, color=INK, shrinkA=0, shrinkB=0)
    ax.annotate("", (-W, L+26), (W, L+26), arrowprops=arrows)
    ax.text(0, L+26, f"  {width:g}  ", ha="center", va="center", fontsize=11, color=INK, backgroundcolor="white")
    ax.annotate("", (W+33, -L), (W+33, L), arrowprops=arrows)
    ax.text(W+33, 0, f"  {length:g}  ", ha="center", va="center", rotation=90, fontsize=11, color=INK,
            backgroundcolor="white")
    for text, dest, at in (("+X  FRONT", (0, 92), (0, 49)), ("+Y  LEFT", (-106, 0), (-44, 0))):
        ax.annotate("", dest, at, arrowprops=dict(arrowstyle="-|>", color=INK, lw=.95))
        ax.text((dest[0]+at[0])/2 + (4 if dest[0] == 0 else 0),
                (dest[1]+at[1])/2 + (4 if dest[1] == 0 else 0),
                text, ha="left" if dest[0] == 0 else "center", va="bottom", fontsize=8, color=INK)
    ax.text(5, -5, "(0, 0)", va="top", fontsize=8, color=MUTED)
    # Extension lines locate the two endpoints of the rear-right chamfer on the rectangular blank.
    ax.annotate(f"{F.LEG:.3f}", (W-F.LEG/2, -L-15), ha="center", va="center", color=INK, fontsize=9,
                backgroundcolor="white", zorder=4)
    ax.annotate("", (W-F.LEG, -L-15), (W, -L-15), arrowprops=arrows)
    for xx in (W-F.LEG, W):
        ax.plot([xx, xx], [-L-22, -L], lw=.6, color=MUTED)
    fig.text(.063, .115, "Cut all four corners at 45°.", color=INK, fontsize=12, weight="bold")
    fig.text(.063, .081, f"On each adjoining edge, mark {F.LEG:.3f} from the uncut corner.", color=MUTED, fontsize=10.5)
    fig.text(.063, .053, "Strike centre lines halfway between the original opposing edges.", color=MUTED, fontsize=10.5)

    left = .574
    fig.text(left, .825, "Hole centres from panel centre", fontsize=17, color=INK, weight="bold")
    fig.text(left, .79, "Read pairs as (X forward, Y left). For the X and Y lists below,", fontsize=10.5, color=MUTED)
    fig.text(left, .761, "drill each X at every Y on the same line.", fontsize=10.5, color=MUTED)
    y = .728
    for role, (title, color) in STYLES.items():
        points = groups[role]
        (_, _, diameter, depth), *_ = points
        if any((d, z) != (diameter, depth) for _, _, d, z in points):
            raise ValueError(f"Mixed hole sizes or depths in {title}")
        bore = "through" if depth == F.P.DECK_T else f"{depth:g} deep from top"
        fig.text(left, y, f"{title}   ·   {len(points)} × Ø{diameter:g} {bore}", fontsize=12.5, color=color, weight="bold")
        if role == "wheel pod":
            quadrant = sorted({(abs(x), abs(v)) for x, v, _, _ in points})
            if len(quadrant)*4 != len(points):
                raise ValueError("Pod quadrant reflection failed")
            lines = [f"(±{x:.1f}, ±{v:.1f})" for x, v in quadrant]
            detail = ["      ".join(lines[:2]), "      ".join(lines[2:]), "Use all four sign combinations for each pair."]
        else:
            detail = ordinate_lines(points)
        for line in detail:
            y -= .031
            fig.text(left+.006, y, line, fontsize=10.3, color=INK)
        y -= .056
    fig.text(left, .072, "36 through holes and 2 blind pilots", fontsize=11, weight="bold", color=INK)
    fig.text(left, .045, "Stage 4 uses the 16 wheel-pod holes. Use listed dimensions.", fontsize=10, color=MUTED)
    for suffix in ("png", "svg"):
        target = F.ROOT / "docs" / f"deck_drilling.{suffix}"
        fig.savefig(target, dpi=175, facecolor="white", metadata={"Date": None})
        if suffix == "svg":
            lines = target.read_text(encoding="utf-8").splitlines()
            target.write_text("\n".join(line.rstrip() for line in lines) + "\n", encoding="utf-8", newline="\n")
    plt.close(fig)


if __name__ == "__main__":
    main()
