"""Turn CAD parts into annotated pictures for the build manuals.

A picture is a View: build123d shapes placed in millimetres (robot or part
frame, z up), a direction to look from, and annotations given as 3D points:
numbered callouts, straight arrows, curved arrows round an axis, and text
labels. render() exports the shapes to STL, has Blender draw them
(Workbench engine: flat colours with black outlines, orthographic camera
fitted to the parts), projects the annotation points into the image, and
draws the annotations on a white background with Pillow.

Scenes for the manuals live in tools/manual_scenes.py; read that first.

Needs Blender 4.2 or later on PATH as `blender`, or set BLENDER=/path/to/blender.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field

from build123d import Shape, export_stl
from PIL import Image, ImageColor, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLENDER_SCRIPT = os.path.join(ROOT, "tools", "manual_blender.py")
MAX_WIDTH = 1600
MAX_KB = 480

# One colour per kind of thing, the same in every picture.
COLORS = dict(
    printed="#f08a24",      # PETG parts you print
    printed_alt="#ffc04d",  # a second printed part in the same picture
    motor="#50565e",
    motor_face="#8a929c",
    bearing="#b7c4cf",
    wheel_hub="#c9ced6",
    wheel_rim="#6b7280",
    screw="#7a838c",
    insert="#d4a017",
    wood="#d9b77e",
    nut="#8d969f",
    tape="#e8322d",
    plate="#e9ecef",
    table="#eef0f2",
)
ACCENT = "#d62728"          # arrows
CALLOUT = "#1f4e9c"         # callout circles
INK = "#1a1a1a"


def _rgb(hex_colour: str) -> list[float]:
    h = hex_colour.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


@dataclass
class Item:
    """A shape to draw, already placed, in mm: a build123d shape, or the path
    of an STL file that is already placed (such as cad/out/assembly_stl)."""
    name: str
    shape: Shape | str
    color: str


@dataclass
class Callout:
    """A numbered circle at `at` + offset (pixels), with a leader to `at`.
    `text` is written beside the circle, e.g. "x6"."""
    num: str
    at: tuple[float, float, float]
    offset: tuple[float, float] = (60, -60)
    text: str = ""


@dataclass
class Arrow:
    """A straight arrow from `start` to `end` (3D points, mm)."""
    start: tuple[float, float, float]
    end: tuple[float, float, float]


@dataclass
class Arc:
    """A curved arrow round `axis` through `centre`, `radius` mm, from
    start_deg to end_deg (right-hand rule about the axis); head at the end."""
    centre: tuple[float, float, float]
    axis: tuple[float, float, float]
    radius: float
    start_deg: float
    end_deg: float
    color: str = ACCENT


@dataclass
class Label:
    """Plain text at `at` + offset (pixels), with an optional leader."""
    text: str
    at: tuple[float, float, float]
    offset: tuple[float, float] = (0, 0)
    leader: bool = False


@dataclass
class View:
    items: list[Item]
    direction: tuple[float, float, float]          # from the scene towards the viewer
    size: tuple[int, int] = (1600, 1000)
    margin: tuple[float, float] = (0.10, 0.10)     # free space each side, as a fraction of the parts' extent
    shift: tuple[float, float] = (0.0, 0.0)        # move the parts in the frame, fraction of the image
    callouts: list[Callout] = field(default_factory=list)
    arrows: list[Arrow] = field(default_factory=list)
    arcs: list[Arc] = field(default_factory=list)
    labels: list[Label] = field(default_factory=list)


def view_dir(azimuth_deg: float, elevation_deg: float) -> tuple[float, float, float]:
    """Unit vector towards the viewer: azimuth from +x towards +y, elevation above the xy plane."""
    a, e = math.radians(azimuth_deg), math.radians(elevation_deg)
    return (math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))


def _arc_points(arc: Arc, n: int = 48) -> list[tuple[float, float, float]]:
    ax = _unit(arc.axis)
    ref = (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)
    u = _unit(_cross(ref, ax))
    w = _cross(ax, u)
    out = []
    for i in range(n + 1):
        t = math.radians(arc.start_deg + (arc.end_deg - arc.start_deg) * i / n)
        out.append(tuple(arc.centre[k] + arc.radius * (math.cos(t) * u[k] + math.sin(t) * w[k]) for k in range(3)))
    return out


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _inside(x, y, w, h, pad):
    """Move a point into the image, at least pad pixels from the edges."""
    return min(max(x, pad), w - pad), min(max(y, pad), h - pad)


def _blender() -> str:
    exe = os.environ.get("BLENDER") or shutil.which("blender")
    if not exe:
        raise RuntimeError("Blender not found: put `blender` on PATH or set BLENDER=/path/to/blender")
    return exe


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont:
    import matplotlib
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", name), size)


def _arrow_head(draw: ImageDraw.ImageDraw, tip, frm, color, size=26):
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]
    n = math.hypot(dx, dy) or 1.0
    ux, uy = dx / n, dy / n
    base = (tip[0] - ux * size, tip[1] - uy * size)
    left = (base[0] - uy * size * 0.45, base[1] + ux * size * 0.45)
    right = (base[0] + uy * size * 0.45, base[1] - ux * size * 0.45)
    draw.polygon([tip, left, right], fill=color)


def render(view: View, out_path: str) -> str:
    """Render `view` to `out_path` (.png). Returns the path. Fails if the
    image is wider than MAX_WIDTH or larger than MAX_KB."""
    w, h = view.size
    if w > MAX_WIDTH:
        raise ValueError(f"{out_path}: {w} px wide; the limit is {MAX_WIDTH}")
    points = {}
    for i, c in enumerate(view.callouts):
        points[f"c{i}"] = list(c.at)
    for i, a in enumerate(view.arrows):
        points[f"a{i}s"], points[f"a{i}e"] = list(a.start), list(a.end)
    for i, arc in enumerate(view.arcs):
        for j, p in enumerate(_arc_points(arc)):
            points[f"r{i}_{j}"] = list(p)
    for i, lb in enumerate(view.labels):
        points[f"l{i}"] = list(lb.at)

    with tempfile.TemporaryDirectory() as tmp:
        objects = []
        for k, it in enumerate(view.items):
            if isinstance(it.shape, str):
                stl = it.shape
            else:
                stl = os.path.join(tmp, f"{k:03d}.stl")
                export_stl(it.shape, stl, tolerance=0.05, angular_tolerance=0.15)
            objects.append(dict(stl=stl, rgb=_rgb(it.color), name=it.name))
        job = dict(objects=objects, direction=list(view.direction), size=[w, h],
                   margin=dict(x=view.margin[0], y=view.margin[1]), shift=list(view.shift),
                   points=points, raw_png=os.path.join(tmp, "raw.png"),
                   points_json=os.path.join(tmp, "points.json"))
        job_path = os.path.join(tmp, "job.json")
        json.dump(job, open(job_path, "w"))
        for _attempt in range(3):   # Blender's GPU drawing occasionally crashes; a second run is normally fine
            run = subprocess.run([_blender(), "-b", "--factory-startup", "-P", BLENDER_SCRIPT, "--", job_path],
                                 capture_output=True, text=True)
            if "MANUAL_RENDER_OK" in run.stdout:
                break
        if "MANUAL_RENDER_OK" not in run.stdout:
            raise RuntimeError(f"Blender failed for {out_path}:\n{run.stdout[-3000:]}\n{run.stderr[-3000:]}")
        px = json.load(open(job["points_json"]))
        raw = Image.open(job["raw_png"]).convert("RGBA")

    base = Image.new("RGBA", raw.size, "white")
    base.alpha_composite(raw)
    base = base.convert("RGB")
    overlay = _annotations(view, px, w, h)
    for colours in (128, 64, 40):
        flat = base.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
        if _save(flat, overlay, out_path):
            break
    else:
        raise ValueError(f"{out_path} is over {MAX_KB} KB even with {colours} colours. Make the picture smaller or simpler")
    return out_path


def _annotations(view: View, px: dict, w: int, h: int) -> Image.Image:
    """The arrows, callouts and labels on a transparent layer."""
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img)
    for i, a in enumerate(view.arrows):
        s, e = tuple(px[f"a{i}s"]), tuple(px[f"a{i}e"])
        draw.line([s, e], fill=ACCENT, width=7)
        _arrow_head(draw, e, s, ACCENT)
    for i, arc in enumerate(view.arcs):
        pts = [tuple(px[f"r{i}_{j}"]) for j in range(len(_arc_points(arc)))]
        draw.line(pts, fill=arc.color, width=7, joint="curve")
        _arrow_head(draw, pts[-1], pts[-4], arc.color)
    f_num, f_txt = _font(30), _font(30)
    r = 24
    for i, c in enumerate(view.callouts):
        ax, ay = px[f"c{i}"]
        cx, cy = _inside(ax + c.offset[0], ay + c.offset[1], w, h, r + 6)
        n = math.hypot(ax - cx, ay - cy) or 1.0
        draw.line([(cx + (ax - cx) * r / n, cy + (ay - cy) * r / n), (ax, ay)], fill=CALLOUT, width=3)
        draw.ellipse([ax - 6, ay - 6, ax + 6, ay + 6], fill=CALLOUT)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill="white", outline=CALLOUT, width=4)
        draw.text((cx, cy), c.num, font=f_num, fill=CALLOUT, anchor="mm")
        if c.text:
            tw = draw.textlength(c.text, font=f_txt)
            side = 1 if c.offset[0] >= 0 else -1
            if side > 0 and cx + r + 8 + tw > w - 4:      # no room on the right: put it on the left
                side = -1
            elif side < 0 and cx - r - 8 - tw < 4:
                side = 1
            draw.text((cx + side * (r + 8), cy), c.text, font=f_txt, fill=INK, anchor="lm" if side > 0 else "rm")
    for i, lb in enumerate(view.labels):
        ax, ay = px[f"l{i}"]
        tx, ty = ax + lb.offset[0], ay + lb.offset[1]
        bb = draw.multiline_textbbox((tx, ty), lb.text, font=f_txt, anchor="mm", align="center")
        tx += max(0, 16 - bb[0]) - max(0, bb[2] - (w - 16))
        ty += max(0, 14 - bb[1]) - max(0, bb[3] - (h - 14))
        if lb.leader:
            draw.line([(tx, ty), (ax, ay)], fill=INK, width=2)
        bbox = draw.multiline_textbbox((tx, ty), lb.text, font=f_txt, anchor="mm", align="center")
        draw.rectangle([bbox[0] - 6, bbox[1] - 4, bbox[2] + 6, bbox[3] + 4], fill="white")
        draw.multiline_text((tx, ty), lb.text, font=f_txt, fill=INK, anchor="mm", align="center")

    return img


def _save(flat: Image.Image, overlay: Image.Image, out_path: str) -> bool:
    """Lay the annotations over the colour-reduced render and save a palette
    PNG with every colour kept exactly (so arrows stay red). False if over MAX_KB."""
    # Hard-edged annotations in a handful of exact colours: each annotation pixel
    # is snapped to the nearest of INK, ACCENT, CALLOUT, white and the label grey.
    inks = [ImageColor.getrgb(c) for c in (INK, ACCENT, CALLOUT, "#ffffff", "#888888")]
    pal = Image.new("P", (1, 1))
    pal.putpalette([v for c in inks for v in c] + list(inks[0]) * (256 - len(inks)))
    rgb = overlay.convert("RGB").quantize(palette=pal, dither=Image.Dither.NONE).convert("RGB")
    a = overlay.getchannel("A").point(lambda v: 0 if v < 110 else 255)
    layer = rgb.convert("RGBA")
    layer.putalpha(a)
    img = flat.convert("RGBA")
    img.alpha_composite(layer)
    img = img.convert("RGB")
    n = img.getcolors(256)
    if n is None:
        raise ValueError(f"{out_path}: more than 256 colours after annotating; use fewer colours in the annotations")
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    img.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out_path, optimize=True)
    kb = os.path.getsize(out_path) / 1024
    if kb > MAX_KB:
        return False
    print(f"wrote {os.path.relpath(out_path, ROOT)} ({img.size[0]} x {img.size[1]}, {len(n)} colours, {kb:.0f} KB)",
          file=sys.stderr)
    return True
