"""Pair the Blender portrait with an orthographic drawing of the selected layout."""
import json
from pathlib import Path

from build123d import import_step
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull
from shapely import MultiPoint, union_all
import trimesh

from render_consumer_lift import arm_meshes


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs/footprint"
PAPER, INK, GRAY, OCHRE = "#faf8f2", "#213438", "#586c69", "#97552c"


def main():
    cad = ROOT / "cad/out/24x22"
    layout = json.loads((cad / "cad-validation.json").read_text())
    native = json.loads((cad / "native-validation.json").read_text())
    half_length = layout["length_mm"] / 2
    half_width = layout["width_mm"] / 2
    cut = layout["chamfer_leg_mm"]
    front = native["folded"]["envelope"]["xy_bounds_mm"][2]
    transport = json.loads((DOC/"motion.json").read_text())["poses"]["transport"]
    mount = np.array(layout["raised"]["raised_mount_xyz_mm"])
    mount[2] = transport["h_mm"]
    plate = np.array([[half_length,half_width-cut], [half_length-cut,half_width],
                      [-half_length+cut,half_width], [-half_length,half_width-cut],
                      [-half_length,-half_width+cut], [-half_length+cut,-half_width],
                      [half_length-cut,-half_width], [half_length,-half_width+cut]])

    fig = plt.figure(figsize=(14.4, 7.2), facecolor=PAPER)
    portrait = fig.add_axes([0, 0, .475, 1])
    with Image.open(DOC / "transport.png") as render:
        portrait.imshow(render)
    portrait.axis("off")
    fig.text(.51, .90, "Tucked for travel", fontsize=28, fontfamily="DejaVu Serif", color=INK)

    plan = fig.add_axes([.48, .17, .51, .67], aspect="equal", facecolor=PAPER)
    plan.add_patch(Polygon(plate, facecolor="#dfc6a0", edgecolor="#ad8967", lw=1.5))
    pieces = [(f"wheel_pod_{i}", "#8b9997") for i in range(4)]
    pieces += [(f"wheel_{i}", "#304448") for i in range(4)]
    pieces += [("battery","#287477"), ("electronics_zone_left","#b0bcb2"),
               ("foot_primary_angle","#827c72"), ("upright_0","#687877"),
               ("upright_1","#687877"), ("seeed_base_plate","#a69577"),
               ("drag_chain","#819293"), ("chain_travel_clip",OCHRE)]
    parts = {p.label: p for p in import_step(cad / "assembly-lowered.step").children}
    for name, color in pieces:
        vertices, _ = parts[name].tessellate(.25, .15)
        xy = np.array([(v.X, v.Y) for v in vertices])
        outline = xy[ConvexHull(xy).vertices]
        plan.add_patch(Polygon(outline, facecolor=color, edgecolor=PAPER, lw=.8))
        if name == "chain_travel_clip":
            turning_corner = xy[np.linalg.norm(xy, axis=1).argmax()]
            if abs(2*np.linalg.norm(turning_corner)-transport["envelope"]["centered_turn_diameter_mm"]) > .1:
                raise ValueError("The cable-chain clip no longer sets the parked turning circle")
            plan.annotate("Cable-chain\nclip", xy=turning_corner, xytext=(410,-175),
                          ha="center", fontsize=12, color=OCHRE,
                          arrowprops=dict(arrowstyle="-", color=OCHRE, lw=1))

    outlines = []
    for visual in arm_meshes(include_wrist=True, low_pose=np.deg2rad(transport["q_deg"])):
        mesh = trimesh.load_mesh(visual["file"], process=False)
        mesh.apply_transform(visual["low"])
        mesh.apply_scale(1000)
        poly = MultiPoint(mesh.vertices[:,:2]+mount[:2]).convex_hull
        outlines.append(poly)
    arm = union_all(outlines)
    for poly in (arm.geoms if arm.geom_type=="MultiPolygon" else [arm]):
        plan.add_patch(Polygon(np.array(poly.exterior.coords), facecolor="#d8e8d8", alpha=.79,
                               edgecolor="#207060", lw=1.4))

    plan.text(-130,60,"Pack",ha="center",va="center",color="white",size=12,weight="bold")
    plan.text(68,111,"Trays",ha="center",va="center",color=INK,size=12,weight="bold")
    plan.text(185,25,"Arm",ha="center",va="center",color=INK,size=11,weight="bold")
    plan.text(7,-161,"Lift",ha="center",va="center",color="white",size=11,weight="bold",rotation=90)
    for y in (-half_width, half_width):
        plan.plot([-365,-210], [y,y], color=GRAY, lw=.85)
    plan.annotate("", xy=(-352,half_width), xytext=(-352,-half_width),
                  arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.1))
    box = dict(facecolor=PAPER, edgecolor="none", pad=3)
    plan.text(-352,0,"22 in",ha="center",va="center",rotation=90,fontsize=14,color=INK,bbox=box)
    # Mark the joint-zero fingertip separately from the tucked arm outline.
    plan.plot([half_length,front], [0,0], ls="--", lw=1.2, color=OCHRE)
    plan.plot([front,front], [-17,17], color=OCHRE, lw=2.3)
    plan.annotate("Fingertip at\njoint zero",xy=(front,18),xytext=(front-26,112),
                  ha="center", fontsize=12, color=OCHRE,
                  arrowprops=dict(arrowstyle="-", color=OCHRE, lw=1))
    for x in (-half_length, half_length):
        plan.plot([x,x], [-90,-333], color=GRAY, lw=.85)
    plan.annotate("", xy=(half_length,-320), xytext=(-half_length,-320),
                  arrowprops=dict(arrowstyle="<->", color=GRAY, lw=1.1))
    plan.text(0,-320,"24 in",ha="center",va="center",fontsize=14,color=INK,bbox=box)
    plan.set(xlim=(-390,515),ylim=(-365,320))
    plan.axis("off")
    folded = transport["envelope"]
    fig.text(.51,.082,f"{folded['length_mm']:.0f} × {folded['width_mm']:.0f} mm in the transport pose",size=16,color=INK)
    fig.text(.51,.039,f"{folded['centered_turn_diameter_mm']:.0f} mm to turn about the chassis center",size=12,color=GRAY)
    out = ROOT / "docs/story"
    out.mkdir(exist_ok=True)
    fig.savefig(out / "parked-layout.jpg", dpi=135, pil_kwargs={"quality":92, "optimize":True})
    plt.close(fig)


if __name__ == "__main__":
    main()
