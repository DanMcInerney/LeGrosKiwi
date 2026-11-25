"""Blender script: render the CAD assembly.

Run:  blender -b -P tools/render_cad.py -- cad/out/assembly_stl docs/img/cad
"""
import csv
import math
import os
import sys

import bpy
from mathutils import Vector

src, out = sys.argv[sys.argv.index("--") + 1:][:2]
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)

colors = {}
with open(os.path.join(src, "colors.csv")) as f:
    for label, hexcol, _ in csv.reader(f):
        h = hexcol.lstrip("#")
        colors[label] = tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
mats = {}
for label, rgb in colors.items():
    path = os.path.join(src, label + ".stl")
    if not os.path.exists(path):
        continue
    bpy.ops.wm.stl_import(filepath=path, global_scale=0.001)
    obj = bpy.context.selected_objects[0]
    if rgb not in mats:
        m = bpy.data.materials.new(str(rgb))
        m.use_nodes = True
        bsdf = m.node_tree.nodes["Principled BSDF"]
        bsdf.inputs["Base Color"].default_value = (*[c ** 2.2 for c in rgb], 1)
        bsdf.inputs["Roughness"].default_value = 0.6
        mats[rgb] = m
    obj.data.materials.append(mats[rgb])

bpy.ops.mesh.primitive_plane_add(size=8)
floor = bpy.context.object
fm = bpy.data.materials.new("floor")
fm.use_nodes = True
fm.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.8, 0.8, 0.78, 1)
floor.data.materials.append(fm)

world = bpy.data.worlds.new("w")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
scene = bpy.context.scene
scene.world = world
bpy.ops.object.light_add(type="SUN", rotation=(math.radians(50), 0, math.radians(30)))
bpy.context.object.data.energy = 3

scene.render.engine = "CYCLES"
scene.cycles.samples = 48
scene.render.resolution_x, scene.render.resolution_y = 1280, 960
target = bpy.data.objects.new("target", None)
scene.collection.objects.link(target)
bpy.ops.object.camera_add()
cam = bpy.context.object
track = cam.constraints.new("TRACK_TO")
track.target = target
scene.camera = cam
views = {"front": ((2.4, -1.9, 1.6), (0.0, 0, 0.65)),
         "rear": ((-2.3, -1.6, 1.3), (-0.1, 0, 0.5)),
         "under": ((1.3, -1.2, 0.03), (0.0, 0, 0.12)),
         "top": ((0.01, 0, 3.2), (0.0, 0, 0.1))}
for name, (pos, look) in views.items():
    cam.location = Vector(pos)
    target.location = Vector(look)
    floor.hide_render = name == "under"
    scene.render.filepath = f"{out}_{name}.png"
    bpy.ops.render.render(write_still=True)
print("RENDER_OK")
