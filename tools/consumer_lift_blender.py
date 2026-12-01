"""Blender scene for the mesh, studio and projection stages of render_consumer_lift.py."""
import json
import math
import re
import sys
from pathlib import Path

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

WORK = Path(sys.argv[sys.argv.index("--") + 1])
CFG = json.loads((WORK / "config.json").read_text())
CAD = Path(CFG["cad"])
INFO = json.loads((CAD / "geometry.json").read_text())
VERTS = np.load(CAD / "geometry.npz")
OUT = Path(CFG["out"])
PREVIEW = CFG["preview"]
bpy.ops.wm.read_factory_settings(use_empty=True)
SCENE = bpy.context.scene
MATS = {}
PARTS = {}
POSE_MESHES = {}
ARM = []
EXTRAS = []
ENV = []


def rgb(hexcolor):
    srgb = [int(hexcolor[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in srgb) + (1.,)


def material(name, color, metal=0., rough=.42):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.diffuse_color = rgb(color)
    m.use_nodes = True
    s = m.node_tree.nodes.get("Principled BSDF")
    s.inputs["Base Color"].default_value = rgb(color)
    s.inputs["Metallic"].default_value = metal
    s.inputs["Roughness"].default_value = rough
    if metal >= .6:
        bevel = m.node_tree.nodes.new("ShaderNodeBevel")
        bevel.inputs["Radius"].default_value = .00028
        bevel.samples = 3
        m.node_tree.links.new(bevel.outputs["Normal"], s.inputs["Normal"])
    MATS[name] = m
    return m


def wood(plywood):
    name = "Birch plywood" if plywood else "Wood stop"
    if name in MATS:
        return MATS[name]
    m = material(name, "#c8a571", rough=.47)
    n, link = m.node_tree.nodes, m.node_tree.links.new
    geom = n.new("ShaderNodeNewGeometry")
    scale = n.new("ShaderNodeVectorMath")
    scale.operation = "MULTIPLY"
    scale.inputs[1].default_value = (8, 142, 75)
    link(geom.outputs["Position"], scale.inputs[0])
    noise = n.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.6
    noise.inputs["Detail"].default_value = 3.2
    noise.inputs["Distortion"].default_value = .7
    link(scale.outputs[0], noise.inputs["Vector"])
    grain = n.new("ShaderNodeValToRGB")
    grain.color_ramp.elements[0].color = rgb("#a77c52")
    grain.color_ramp.elements[1].color = rgb("#e9c695")
    link(noise.outputs["Fac"], grain.inputs[0])
    color = grain.outputs[0]
    if plywood:
        xyz = n.new("ShaderNodeSeparateXYZ")
        link(geom.outputs["Position"], xyz.inputs[0])
        phase = n.new("ShaderNodeMath")
        phase.operation = "MULTIPLY"
        phase.inputs[1].default_value = 2 * math.pi / .003
        link(xyz.outputs["Z"], phase.inputs[0])
        sine = n.new("ShaderNodeMath")
        sine.operation = "SINE"
        link(phase.outputs[0], sine.inputs[0])
        ply = n.new("ShaderNodeValToRGB")
        ply.color_ramp.elements[0].color = rgb("#966a43")
        ply.color_ramp.elements[1].color = rgb("#dbb889")
        link(sine.outputs[0], ply.inputs[0])
        norm = n.new("ShaderNodeSeparateXYZ")
        link(geom.outputs["Normal"], norm.inputs[0])
        abs_z = n.new("ShaderNodeMath")
        abs_z.operation = "ABSOLUTE"
        link(norm.outputs["Z"], abs_z.inputs[0])
        mix = n.new("ShaderNodeMixRGB")
        link(abs_z.outputs[0], mix.inputs[0])
        link(ply.outputs[0], mix.inputs[1])
        link(color, mix.inputs[2])
        color = mix.outputs[0]
    s = n.get("Principled BSDF")
    link(color, s.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = .12
    bump.inputs["Distance"].default_value = .0008
    link(noise.outputs[0], bump.inputs["Height"])
    link(bump.outputs[0], s.inputs["Normal"])
    return m


def cad_finish(name, color):
    if name == "deck" or name == "dock_baseboard":
        return wood(True)
    if "battery_block" in name or "funnel_block" in name:
        return wood(False)
    if name == "battery":
        return material("Battery case", "#315878", rough=.38)
    if "estop_button" in name or "stop_mushroom" in name:
        return material("Stop button", "#c23726")
    if "zone" in name or "electronics" in name:
        key = "Electronics space reservation"
        if key not in MATS:
            m = material(key, "#468f95", rough=.5)
            n, link = m.node_tree.nodes, m.node_tree.links.new
            mix = n.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = .115
            link(n.new("ShaderNodeBsdfTransparent").outputs[0], mix.inputs[1])
            link(n.get("Principled BSDF").outputs[0], mix.inputs[2])
            link(mix.outputs[0], n.get("Material Output").inputs["Surface"])
        return MATS[key]
    if any(t in name for t in ("camera_body", "head_camera", "rear_camera", "lidar_body")) or name == "lidar":
        return material("Sensor envelope", "#32383a", rough=.39)
    if name == "drag_chain":
        return material("Cable chain", "#353b3a", rough=.58)
    if any(t in name for t in ("wheel_pod", "dock_keel", "dock_holder", "connector_stand", "hub_adapter", "lidar_riser")):
        return material("Printed brackets", "#b96c38", rough=.57)
    if color in ("#363d40", "#263b40", "#3a4446", "#423e40"):
        return material(color, color, .23, .38)
    if color == "#83a7ae":
        m = material("Clear polycarbonate", "#f4fafa", rough=.11)
        shader = m.node_tree.nodes["Principled BSDF"]
        shader.inputs["Transmission Weight"].default_value = .98
        shader.inputs["IOR"].default_value = 1.585
        return m
    if color in ("#b94131", "#c77635", "#588079"):
        return material(color, color, .04, .43)
    return material("Metal " + color, color, .67, .32)


def mesh_data(name, vv, ff, mat):
    m = bpy.data.meshes.new(name)
    m.from_pydata((vv / 1000.).tolist(), [], ff.tolist())
    m.update()
    m.materials.append(mat)
    m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), dtype=bool))
    m.set_sharp_from_angle(angle=math.radians(29))
    return m


def mesh_object(name, vv, ff, mat):
    ob = bpy.data.objects.new(name, mesh_data(name, vv, ff, mat))
    SCENE.collection.objects.link(ob)
    return ob


def load_cad():
    replaced = re.compile(r"^(wheel|wheel_motor|bearing|motor_output)_[0-3]$")
    for p in INFO["parts"]:
        name = p["label"]
        if p["group"] == "arm" or replaced.match(name):
            continue
        mat = cad_finish(name, p["color"])
        ob = mesh_object(name, VERTS[name + "__vertices"], VERTS[name + "__faces"], mat)
        PARTS[name] = (ob, p)
        high = name + "_high"
        if high + "__vertices" in VERTS.files:
            POSE_MESHES[name] = (ob.data, mesh_data(high, VERTS[high + "__vertices"], VERTS[high + "__faces"], mat))
    if not CFG["arm"]:
        return
    data = np.load(WORK / "details.npz")
    battery = PARTS["battery"][1]
    bmin, bmax = np.array(battery["min_mm"]), np.array(battery["max_mm"])
    origin = (bmin + bmax) / 2
    origin[2] = bmin[2]
    shift = (origin - np.array(CFG["guide_battery_origin"])) / 1000
    for key in data:
        if key.endswith("_v"):
            batch = key[:-2]
            group, color = batch.split("#")
            c = "#" + color
            metal = .67 if c in ("#c9ced6", "#8d96a0", "#b9c4ce", "#c5ccd4", "#d4a017") else .06
            display = "#262a2c" if c == "#4a5058" else c
            m = material("Manual " + c, display, metal, .34 if metal > .5 else .57)
            ob = mesh_object(batch, data[key], data[batch + "_f"], m)
            if group == "battery":
                ob.location = shift
            EXTRAS.append(ob)
    for p in CFG["arm"]:
        bpy.ops.wm.stl_import(filepath=p["file"])
        ob = bpy.context.selected_objects[0]
        ob.name = p["name"]
        metal = .62 if any(t in p["finish"] for t in ("metal", "silver", "anodized")) else .13
        ob.data.materials.append(material(p["finish"], p["colour"], metal, .34 if metal > .5 else .45))
        m = ob.data
        m.polygons.foreach_set("use_smooth", np.ones(len(m.polygons), dtype=bool))
        m.set_sharp_from_angle(angle=math.radians(31))
        ARM.append((ob, p))


def box(name, lo, hi, mat, bevel=0):
    lo, hi = Vector(lo), Vector(hi)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(lo + hi) / 2)
    ob = bpy.context.object
    ob.name = name
    ob.dimensions = hi - lo
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    if bevel:
        mod = ob.modifiers.new("Edge finish", "BEVEL")
        mod.width, mod.segments = bevel, 4
        ob.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return ob


def aim(ob, target):
    ob.rotation_euler = (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()


def area(name, xyz, target, size, watts, color):
    d = bpy.data.lights.new(name, "AREA")
    d.energy = watts
    d.shape = "DISK"
    d.size = size
    d.color = color
    ob = bpy.data.objects.new(name, d)
    SCENE.collection.objects.link(ob)
    ob.location = xyz
    aim(ob, target)


def setup():
    SCENE.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for backend in ("OPTIX", "CUDA", "HIP", "METAL"):
        try:
            prefs.compute_device_type = backend
        except TypeError:
            continue
        prefs.get_devices()
        usable = [d for d in prefs.devices if d.type == backend]
        if usable:
            for d in prefs.devices:
                d.use = d.type == backend
            SCENE.cycles.device = "GPU"
            break
    SCENE.cycles.samples = 12 if PREVIEW else 80
    SCENE.cycles.use_denoising = True
    SCENE.cycles.adaptive_threshold = .08 if PREVIEW else .018
    SCENE.cycles.max_bounces = 6
    SCENE.render.resolution_percentage = 100
    SCENE.render.image_settings.file_format = "PNG"
    SCENE.render.image_settings.color_depth = "8"
    SCENE.render.image_settings.color_mode = "RGBA"
    SCENE.view_settings.view_transform = "Khronos PBR Neutral"
    SCENE.view_settings.look = "None"
    SCENE.view_settings.exposure = -.40
    SCENE.world = bpy.data.worlds.new("Studio ambience")
    SCENE.world.use_nodes = True
    bg = SCENE.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.72, .80, .90, 1)
    bg.inputs[1].default_value = .16
    area("Broad key", (1.2, -1.8, 3.1), (0, 0, .45), 1.3, 155, (1., .93, .84))
    area("Side fill", (-2.1, -1.0, 1.55), (0, 0, .45), 1.5, 32, (.86, .94, 1.))
    area("Rim softbox", (-.45, 1.5, 2.4), (0, 0, .65), 1.2, 155, (1., .97, .89))
    area("Front card", (2.2, 1.3, 1.15), (0, 0, .62), .9, 28, (.85, .95, 1.))
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.0006))
    floor = bpy.context.object
    floor.name = "Studio floor"
    floor.data.materials.append(material("Neutral cyclorama", "#a8b3b4", rough=.71))
    # Scene context only. Top surface at 914 mm, front edge at the deck's x datum.
    ENV.append(box("Countertop", (.3048, -.21, .885), (1.30, .405, .914),
                   material("Mineral laminate", "#d1d1c7", rough=.35), .002))
    ENV.append(box("Counter reference cabinet", (.319, -.201, .081), (1.29, .395, .885),
                   material("Cabinet", "#788785", rough=.54), .0015))
    ENV.append(box("Recessed plinth", (.363, -.157, 0), (1.28, .378, .081),
                   material("Plinth", "#515e5e", rough=.64), .0015))
    ENV.append(box("45 mm reference cube", (.5695, -.0225, .914), (.6145, .0225, .959),
                   material("Reference cube", "#a85d2d", rough=.56), .001))
    bpy.ops.object.camera_add()
    SCENE.camera = bpy.context.object
    return floor


def pose(high, detail=False):
    travel = INFO["stroke_mm"] / 1000. if high else 0.
    for name, (ob, row) in PARTS.items():
        ob.location = (0, 0, travel if row["group"] == "moving" and name not in POSE_MESHES else 0)
        if name in POSE_MESHES:
            ob.data = POSE_MESHES[name][int(high)]
        ob.hide_render = False
        if row["group"] == "dock":
            # The dock is parked 75 mm behind its nominal mated coordinate.
            ob.location.x = -.075
            ob.hide_render = high or detail
    origin = Vector(INFO["arm_origin_mm"]) / 1000 + Vector((0, 0, travel))
    for ob, part in ARM:
        ob.matrix_world = Matrix.Translation(origin) @ Matrix(part["high" if high else "low"])
        ob.hide_render = detail
    for ob in EXTRAS:
        ob.hide_render = detail
    for ob in ENV:
        ob.hide_render = not high or detail


def camera(direction, target, width, size, transparent=False):
    cam = SCENE.camera
    cam.data.type = "ORTHO"
    cam.data.ortho_scale = width
    cam.location = Vector(target) + Vector(direction).normalized() * 5
    aim(cam, target)
    SCENE.render.resolution_x, SCENE.render.resolution_y = [
        round(s * (.44 if PREVIEW else 1.)) for s in size
    ]
    SCENE.render.film_transparent = transparent
    bpy.context.view_layer.update()


def render(path):
    SCENE.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)


def complete_poses(floor):
    if "footprint-stress" in CFG["views"]:
        pose(True)
        for ob in ENV:
            ob.hide_render = True
        floor.hide_render = True
        camera((0, -4, .48), (.335, 0, .670), 1.67, (1320, 1220), True)
        SCENE.view_settings.view_transform = "AgX"
        SCENE.view_settings.exposure = .3
        datums = {}
        for name, xyz in CFG["datums_m"].items():
            hit = world_to_camera_view(SCENE, SCENE.camera, Vector(xyz))
            datums[name] = [hit.x, 1-hit.y]
        (WORK / "projection.json").write_text(json.dumps(datums))
        render(WORK / "side.png")
    if "folded-at-dock" in CFG["views"]:
        pose(False)
        floor.hide_render = False
        camera((-.85, 2.85, 1.33), (-.015, -.03, .635), 1.58, (1570, 1660))
        render(OUT / "folded-at-dock.png")
    if "raised-at-counter" in CFG["views"]:
        pose(True)
        floor.hide_render = False
        camera((-1.2, -3.2, 1.55), (.225, 0, .676), 2.03, (1940, 1580))
        render(OUT / "raised-at-counter.png")


def tower_parts(label, row):
    return row["group"] in ("fixed", "moving") and not any(
        s in label for s in ("camera", "chain", "estop", "limit", "switch", "guard", "harness")
    )


def opened_carriage(label, row):
    return label.startswith(("upright_", "hgr20_rail_", "rail_M5_", "guide_block_", "nut_flange_")) or label in (
        "rm1605_screw", "SFU1605_flanged_ballnut", "DSG16H_housing"
    )


# Each callout anchor is expressed as a fraction of the selected CAD part's
# bounding box; legends/rings are in final print pixels, independent of quality.
DETAIL = (
    ("tower", (.048, -.135, .710), (2.3, -1.4, .86), 1.39, (730, 1050), (
        ("23HS30_braked_NEMA23", (.9, .13, .52), (523, 365), (686, 335), "Brake motor",
         ("NEMA 23 stepper,", "brake and encoder.")),
        ("hgr20_rail_1", (1, .55, .62), (531, 636), (686, 581), "Twin guides",
         ("Two 1,000 mm rails", "on square uprights.")),
        ("backstay_0", (.23, .5, .23), (149, 999), (686, 829), "Chassis stays",
         ("Diagonal tubes carry", "load into the bolted", "feet and backers.")),
        ("shelf_long_beam_1", (.95, .60, .55), (523, 1132), (686, 1096), "Arm bridge",
         ("Crossed tubes carry", "the arm mounting plate.")),
    ), tower_parts),
    ("bridge", (.09, -.18, .295), (2.8, -.72, .54), .351, (845, 610), (
        ("guide_block_0_1", (.99, .18, .65), (1184, 449), (1050, 974), "Four guide blocks",
         ("Two blocks per rail guide the carriage.",)),
        ("rm1605_screw", (.99, .62, .258), (1777, 407), (1050, 1080), "RM1605 ball screw",
         ("16 mm nominal diameter, 5 mm lead.",)),
        ("DSG16H_housing", (.99, .35, .56), (1784, 723), (1050, 1186), "Ball nut and housing",
         ("The flanged nut drives the carriage plate.",)),
    ), opened_carriage),
)


def detail_views(floor):
    """Two transparent camera plates to combine into the cutaway sheet."""
    pose(False, detail=True)
    SCENE.view_settings.view_transform = "AgX"
    SCENE.view_settings.look = "AgX - Medium High Contrast"
    SCENE.view_settings.exposure = .25
    SCENE.world.node_tree.nodes["Background"].inputs[1].default_value = .45
    floor.hide_render = True
    reports = {}
    for name, datum, direction, width, size, callouts, selected in DETAIL:
        for label, (ob, row) in PARTS.items():
            ob.hide_render = not selected(label, row)
        camera(direction, datum, width, size, True)
        render(WORK / (name + ".png"))
        reports[name] = []
        for label, at, ring, leg, title, lines in callouts:
            ob, part = PARTS[label]
            lo, hi = (np.array(part[key]) for key in ("min_mm", "max_mm"))
            point = Vector((lo + (hi - lo) * at) / 1000.) + ob.location
            hit = world_to_camera_view(SCENE, SCENE.camera, point)
            reports[name].append(dict(id=sum(map(len, reports.values())) + 1, xy=(hit.x, hit.y),
                                      ring=ring, legend=leg, title=title, lines=lines))
    (WORK / "detail.json").write_text(json.dumps(reports), encoding="utf-8")


load_cad()
floor = setup()
complete_poses(floor)
if "lift-cutaway" in CFG["views"]:
    detail_views(floor)
