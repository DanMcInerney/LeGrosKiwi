"""Render the right-side lift installation using its exported CAD and Seeed's arm.

Run with the project Python after generating cad/out/consumer-lift:
    python tools/render_consumer_lift.py
Blender 4.2+ must be on PATH or selected using BLENDER. The .png outputs are
in docs/lift/images; the scene, projection data and native meshes are temporary.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from build123d import Pos
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/guide"))
import models
import scenes
from robot import ARM_DIR, arm_links

OUT = ROOT / "docs/lift/images"
DATA = ROOT / "cad/out/consumer-lift"
VIEWS = ("folded-at-dock", "raised-at-counter", "lift-cutaway")
# Forward, downward counter approach from the 900 mm endpoint study.
COUNTER_POSE = tuple(np.radians((0, -95.6, -63.8, 33.6, 0, 0)))


def detailed_base(path, pod_at=models.square_pod_location, strap=None):
    """Use the construction manual's detailed purchased parts and wheel bolts."""
    wheel_pieces = scenes.module((), new=("motor", "csk", "bearing", "inserts", "m3", "wheel", "m5"))
    pieces = [
        (pod_at(i) * shape, colour)
        for i in range(4) for shape, colour in wheel_pieces
    ]
    pieces += scenes.bolts(pod_at=pod_at)
    pieces += sum((scenes.nut_stack(i, pod_at=pod_at) for i in range(4)), [])
    battery = scenes.battery_box()[1:]  # Keep the actual battery CAD envelope.
    # The battery strap follows the loops' measured x coordinate in the CAD.
    if strap is None:
        strap = [(Pos(models.P.STRAP_X - models.P.BATT_CX, 0, 0) * s, c) for s, c in scenes.strap()]
    battery += strap
    batches = defaultdict(list)
    for group, shapes in (("wheel", pieces), ("battery", battery)):
        for shape, colour in shapes:
            vertices, triangles = shape.tessellate(0.2, 0.18)
            vertices = np.array([list(v) for v in vertices], dtype=np.float32)
            vertices[:, 2] += models.P.AXLE_Z
            batches[group + colour].append((vertices, np.asarray(triangles, dtype=np.int32)))
    packed = {}
    for colour, mesh_list in batches.items():
        vi, fi, count = [], [], 0
        for v, f in mesh_list:
            vi.append(v)
            fi.append(f + count)
            count += len(v)
        packed[colour + "_v"] = np.concatenate(vi)
        packed[colour + "_f"] = np.concatenate(fi)
    np.savez_compressed(path, **packed)


def arm_meshes(high_pose=COUNTER_POSE, include_wrist=False, low_pose=(0,)*6):
    """Preserve each URDF visual's origin, file, finish and joint-chain transform."""
    arm_dir = Path(ARM_DIR) / "urdf"
    materials = {}
    root, low = arm_links(pose=low_pose, grip=0)
    _, high = arm_links(pose=high_pose, grip=0)
    for material in root.findall("material"):
        rgba = list(map(float, material.find("color").get("rgba").split()))
        materials[material.get("name")] = "#" + "".join(f"{round(c * 255):02x}" for c in rgba[:3])
    parts = []
    from scipy.spatial.transform import Rotation
    for link in root.findall("link"):
        name = link.get("name")
        for visual in link.findall("visual"):
            mesh = visual.find("geometry/mesh")
            source = (arm_dir / mesh.get("filename")).resolve(strict=True)
            origin = visual.find("origin")
            transform = np.eye(4)
            if origin is not None:
                transform[:3, 3] = np.fromstring(origin.get("xyz", "0 0 0"), sep=" ")
                transform[:3, :3] = Rotation.from_euler("xyz", np.fromstring(origin.get("rpy", "0 0 0"), sep=" ")).as_matrix()
            transform[:3, :3] *= np.fromstring(mesh.get("scale", "1 1 1"), sep=" ")
            finish = visual.find("material").get("name")
            parts.append(dict(name=visual.get("name") or source.stem, link=name, file=str(source), colour=materials[finish],
                              finish=finish, low=(low[name] @ transform).tolist(), high=(high[name] @ transform).tolist()))
    if include_wrist:
        from wrist_camera import camera_visuals
        for row in camera_visuals():
            transform = row.pop("transform")
            parts.append(dict(**row, link="end_link", low=(low["end_link"] @ transform).tolist(),
                              high=(high["end_link"] @ transform).tolist()))
    return parts


def font(size, bold=False):
    import matplotlib
    family = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(str(Path(matplotlib.get_data_path()) / "fonts/ttf" / family), size)


def detail_plate(path, work):
    """Lay out the part callouts using the projected coordinates read from Blender."""
    bg, ink, muted, accent = "#f7f8f7", "#192d33", "#3f565b", "#006d6b"
    canvas = Image.new("RGB", (2000, 1470), bg)
    d = ImageDraw.Draw(canvas)
    d.text((74, 48), "Right-side lift", font=font(66, True), fill=ink)
    d.text((77, 139), "Drive, carriage and chassis attachments", font=font(28), fill=muted)
    d.line([(76, 207), (1924, 207)], fill="#b9c6c6", width=2)
    reports = json.loads((work / "detail.json").read_text())
    for shot, x, y, w, h in (("tower", 34, 255, 730, 1050), ("bridge", 1048, 312, 845, 610)):
        im = Image.open(work / (shot + ".png")).convert("RGBA")
        im = im.resize((w, h), Image.Resampling.LANCZOS)
        canvas.paste(im, (x, y), im)
        for item in reports[shot]:
            px, py = item["xy"]
            anchor = x + px * w, y + (1 - py) * h
            # The numbered rings sit outside the section, with a fine lead to the part.
            ring = item["ring"]
            d.line((anchor, (ring[0], ring[1])), fill=bg, width=5)
            d.line((anchor, (ring[0], ring[1])), fill=accent, width=3)
            ax, ay = anchor
            d.ellipse((ax - 5, ay - 5, ax + 5, ay + 5), fill=accent, outline=bg, width=1)
            rx, ry = ring
            d.ellipse((rx - 22, ry - 22, rx + 22, ry + 22), fill=accent, outline=bg, width=3)
            d.text(ring, str(item["id"]), anchor="mm", font=font(23, True), fill="white")
    d.text((94, 245), "Lift assembly", font=font(31, True), fill=ink)
    d.text((1050, 245), "Carriage and drive detail", font=font(31, True), fill=ink)
    for item in reports["tower"] + reports["bridge"]:
        x, y = item["legend"]
        d.text((x, y), str(item["id"]).zfill(2), font=font(21, True), fill=accent)
        d.text((x + 44, y - 2), item["title"], font=font(24, True), fill=ink)
        for n, line in enumerate(item["lines"]):
            d.text((x + 44, y + 37 + n * 31), line, font=font(21), fill=muted)
    d.line([(76, 1322), (1924, 1322)], fill="#b9c6c6", width=2)
    d.text((76, 1351), "CAD study  •  Dimensions in millimetres", font=font(22, True), fill=ink)
    d.text((76, 1391), "The right view exposes the guides behind the carriage plate. The screw is drawn at its nominal outside diameter.", font=font(22), fill=muted)
    canvas.save(path, optimize=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--cad", type=Path, default=DATA)
    ap.add_argument("--out", type=Path, default=OUT)
    ap.add_argument("--work", type=Path, help="Keep intermediate render assets for inspection")
    ap.add_argument("--views", nargs="+", choices=VIEWS, default=VIEWS)
    ap.add_argument("--preview", action="store_true", help="Quick, lower-resolution lighting/composition pass")
    args = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="kiwi_renders_") as tmp:
        work = args.work.resolve() if args.work else Path(tmp)
        work.mkdir(parents=True, exist_ok=True)
        args.out.mkdir(parents=True, exist_ok=True)
        full_assembly = any(view != "lift-cutaway" for view in args.views)
        if full_assembly:
            detailed_base(work / "details.npz")
        config = dict(cad=str(args.cad.resolve()), out=str(args.out.resolve()), arm=arm_meshes() if full_assembly else [],
                      guide_battery_origin=[models.P.BATT_CX, 0, models.P.DECK_TOP],
                      views=args.views, preview=args.preview)
        (work / "config.json").write_text(json.dumps(config), encoding="utf-8")
        blender = os.environ.get("BLENDER") or shutil.which("blender")
        if not blender:
            ap.error("Set BLENDER to the Blender executable or put blender on PATH.")
        subprocess.run([blender, "-b", "--python-exit-code", "1", "-P", str(ROOT / "tools/consumer_lift_blender.py"),
                        "--", str(work)], check=True)
        if "lift-cutaway" in args.views:
            detail_plate(args.out / "lift-cutaway.png", work)


if __name__ == "__main__":
    main()
