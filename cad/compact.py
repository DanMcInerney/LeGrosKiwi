"""Publish the selected 24 × 22 chassis from the accepted lowered STEP and fit datums."""
import csv
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from build123d import CenterOf, Compound, GeomType, Pos, export_step, export_stl, import_step

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import compact_camera
import compact_wheels
import footprint_fit as F
from footprint_check_step import map_shape

# Use the accepted geometry revision date in the derived STEP headers.
STEP_DATE = "2026-12-01T11:35:11"


def read_assembly(path):
    items = list(import_step(path).children)
    shapes = {item.label: item for item in items}
    if len(shapes) != len(items):
        raise ValueError(f"Repeated part label in {path}")
    for item in items:
        item.parent = None
    return shapes


def vertical_bores(shape):
    for face in shape.faces():
        if face.geom_type == GeomType.CYLINDER:
            axis = face.axis_of_rotation
            if abs(axis.direction.Z) > .99999:
                bb = face.bounding_box()
                yield axis.position.X, axis.position.Y, 2 * face.radius, bb.min.Z, bb.max.Z


def write_deck(low, row):
    # Preserve the entire purchased-layout outline and drilled topology; datum the part on its underside.
    deck = Pos(0, 0, -F.P.DECK_BOTTOM) * low["concept_deck"]
    deck.label = "24x22 deck"
    dest = F.SELECTED / "deck.step"
    export_step(deck, dest, timestamp=STEP_DATE)
    part = import_step(dest)
    bb = part.bounding_box()
    if not part.is_valid or not np.allclose(tuple(bb.size), [row["length_mm"], row["width_mm"], F.P.DECK_T]):
        raise ValueError("Deck extents changed during export")
    holes = F.placed_holes(row)
    # Check the actual 38 cylindrical faces, diameters, top openings and floors on the shop part.
    observed = sorted(tuple(round(v, 4) for v in bore) for bore in vertical_bores(part))
    scheduled = []
    rows = []
    for role, x, y, diameter in holes:
        depth = 12. if role.startswith("lidar") else F.P.DECK_T
        scheduled.append((round(x, 4), round(y, 4), diameter, F.P.DECK_T - depth, F.P.DECK_T))
        rows.append([f"{x:.1f}", f"{y:.1f}", diameter, role, depth])
    if len(holes) != 38 or observed != sorted(scheduled):
        raise ValueError("Finished deck bore axes, diameters or depths disagree with fit.json placement")
    outline = F.deck_shape(row["length_mm"], row["width_mm"])
    top = max(part.faces(), key=lambda face: face.area)
    vertices = sorted((round(v.X, 4), round(v.Y, 4)) for v in top.outer_wire().vertices())
    if vertices != sorted((round(x, 4), round(y, 4)) for x, y in list(outline.exterior.coords)[:-1]):
        raise ValueError("Cut-line vertices disagree with the chosen chamfer")
    # The real mating parts can have a different diameter to a deck bore (e.g., lidar pilot).
    # Only collect cylindrical faces opening on their deck side, excluding recesses away from it.
    max_offsets = {}
    for purpose, names, target_d, mounting_z in [
        ("wheel pod", [f"wheel_pod_{i}" for i in range(4)], 5.5, F.P.DECK_BOTTOM),
        ("lift anchor", ["foot_primary_angle", "stay_foot_0", "stay_foot_1"], 8.6, F.P.DECK_TOP),
        ("lift anchor", ["foot_backer_0", "foot_backer_1", "stay_backer_0", "stay_backer_1"], 8.6, F.P.DECK_BOTTOM),
        ("dock keel", ["dock_keel"], 6.4, F.P.DECK_BOTTOM),
        ("connector stand", ["connector_stand"], 5.5, F.P.DECK_TOP),
        ("lidar riser", ["lidar_riser"], 3.6, F.P.DECK_TOP),
    ]:
        axes = [(x, y) for name in names for x, y, d, z0, z1 in vertical_bores(low[name])
                if abs(d - target_d) < .001 and min(abs(z0 - mounting_z), abs(z1 - mounting_z)) < .001]
        centres = [(x, y) for role, x, y, d in holes if role.startswith(purpose)]
        if len(axes) != len(centres):
            raise ValueError(f"Mating {purpose} hole count differs between deck and {names}")
        miss = max(min(np.hypot(x-u, y-v) for u, v in axes) for x, y in centres)
        if miss > .05:
            raise ValueError(f"Deck to {purpose} hole offset is {miss:.3f} mm")
        max_offsets[purpose] = max(max_offsets.get(purpose, 0), round(float(miss), 4))
    # The wood stops are transferred from the panel. Each screw axis must enter one block.
    blocks = [low[f"battery_block_{i}"] for i in range(3)]
    for role, x, y, diameter in holes:
        if role.startswith("battery block") and sum(block.is_inside((x, y, F.P.DECK_TOP + 1)) for block in blocks) != 1:
            raise ValueError(f"Battery stop screw misses its wood block at {x:g}, {y:g}")
    with (F.SELECTED / "deck_holes.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["x_mm_from_centre_forward", "y_mm_from_centre_left", "drill_mm", "for", "depth_mm_from_top"])
        writer.writerows(rows)
    return dict(active_bores=len(holes), through_bores=sum(d == F.P.DECK_T for *_, d in rows),
                blind_bores=sum(d < F.P.DECK_T for *_, d in rows), outline_vertices=len(vertices),
                maximum_mating_bore_axis_offset_mm=max_offsets, wood_stop_screws_seated=6)


def shape_signature(shape):
    bounds = shape.bounding_box()
    return [shape.volume, *bounds.min, *bounds.max, *shape.center(CenterOf.MASS)]


def write_pose(shapes, pose):
    signatures = {name: shape_signature(part) for name, part in shapes.items()}
    dest = F.SELECTED / f"assembly-{pose}.step"
    export_step(Compound(label=f"24x22 side lift - {pose}", children=list(shapes.values())), dest,
                timestamp=STEP_DATE)
    reloaded = read_assembly(dest)
    if reloaded.keys() != shapes.keys():
        raise ValueError(f"{pose} STEP failed named-component round trip")
    for name, part in reloaded.items():
        if not np.allclose(shape_signature(part), signatures[name], rtol=0, atol=.001):
            raise ValueError(f"{pose} STEP altered {name}")
    return reloaded


def camera_parts(low):
    for name in (compact_camera.MOUNT, "motor_lower_plate"):
        part = Pos(*(-np.asarray(tuple(low[name].bounding_box().min)))) * low[name]
        part.label = name
        path = F.SELECTED / f"{name}.step"
        export_step(part, path, timestamp=STEP_DATE)
        if not np.allclose(shape_signature(part), shape_signature(import_step(path)), rtol=0, atol=.001):
            raise ValueError(f"Fabrication STEP altered {name}")
        if name == compact_camera.MOUNT:
            export_stl(part, F.SELECTED / f"{name}.stl", tolerance=.05, angular_tolerance=.10)


def write_raised(low, row):
    lifted = read_assembly(F.CAD / "assembly-high.step")
    with np.load(F.CAD / "geometry.npz", allow_pickle=False) as archive:
        flexible = {key.removesuffix("_high__vertices") for key in archive.files if key.endswith("_high__vertices")}
    stroke = json.loads((F.CAD / "geometry.json").read_text(encoding="utf-8"))["stroke_mm"]
    shapes = {}
    for name, lowered in low.items():
        if name in flexible:
            # The loop of chain and each roller mechanism change shape through travel.
            part = map_shape(lifted[name], row["transforms_by_label"][name])
        elif F.META.get(name, {}).get("group") in ("moving", "arm"):
            part = Pos(0, 0, stroke) * lowered
            reference = map_shape(lifted[name], row["transforms_by_label"][name])
            if not np.allclose(shape_signature(part), shape_signature(reference), rtol=0, atol=.001):
                raise ValueError(f"Raised placement disagrees with source kit for {name}")
        else:
            part = lowered
        part.label, part.color = name, lowered.color
        shapes[name] = part
    reloaded = write_pose(shapes, "raised")
    wheel_datums = compact_wheels.check(reloaded)
    mount = reloaded["seeed_base_plate"].bounding_box()
    if not np.allclose([mount.center().X, mount.center().Y, mount.min.Z], [206., 25.4, 900.]):
        raise ValueError("Raised arm datum differs from the accepted layout")
    return dict(components=len(reloaded), raised_mount_xyz_mm=[206., 25.4, 900.],
                stroke_mm=stroke, reshaped_components=sorted(flexible), wheel_datums=wheel_datums)


def main():
    F.SELECTED.mkdir(parents=True, exist_ok=True)
    lowered = F.OUT / "concept-24x22.step"
    reference = read_assembly(lowered)
    row = F.selected_layout()
    checks = dict(length_mm=row["length_mm"], width_mm=row["width_mm"], thickness_mm=F.P.DECK_T,
                  chamfer_leg_mm=round(F.LEG, 5), source_components=len(reference),
                  source_sha256=hashlib.sha256(lowered.read_bytes()).hexdigest())
    low = write_pose(compact_wheels.install(compact_camera.install(reference)), "lowered")
    checks["lowered_assembly_components"] = len(low)
    checks["wheel_datums"] = compact_wheels.check(low)
    checks["overview"] = dict(fixed_lens_xyz_mm=compact_camera.EYE.tolist(), yaw_deg=compact_camera.YAW,
                              downward_pitch_deg=compact_camera.TILT, cap_bore_xy_mm=compact_camera.HOLE_XY,
                              bracket_volume_mm3=round(low[compact_camera.MOUNT].volume, 3),
                              bracket_to_camera_gap_mm=round(low[compact_camera.MOUNT].distance_to(
                                  low[compact_camera.CAMERA]), 3))
    camera_parts(low)
    checks["deck"] = write_deck(low, row)
    checks["raised"] = write_raised(low, row)
    (F.SELECTED / "cad-validation.json").write_text(json.dumps(checks, indent=2) + "\n", encoding="utf-8")
    print(f"{F.SELECTED}: checked {checks['deck']['active_bores']} deck bores and "
          f"{checks['raised']['components']} raised assembly components")


if __name__ == "__main__":
    main()
