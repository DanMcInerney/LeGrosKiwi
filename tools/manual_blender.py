"""Blender side of tools/manual_render.py. Not run by hand.

Run by manual_render.py as:
    blender -b --factory-startup -P tools/manual_blender.py -- job.json

job.json gives the meshes (STL in mm, already placed), their colours, the
view direction, image size and margin, and 3D points to project. Writes the
render (transparent background) and points.json: every point's pixel position.
"""
import json
import math
import sys

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

job = json.load(open(sys.argv[sys.argv.index("--") + 1]))
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

objs = []
for o in job["objects"]:
    bpy.ops.wm.stl_import(filepath=o["stl"], global_scale=0.001)
    ob = bpy.context.selected_objects[0]
    ob.color = (*[c ** 2.2 for c in o["rgb"]], 1.0)   # sRGB -> linear, so the picture shows the colour asked for
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(30))
    objs.append(ob)

# view: the camera looks from `direction` towards the scene, z up
d = Vector(job["direction"]).normalized()
rot = d.to_track_quat("Z", "Y")
cx, cy = rot @ Vector((1, 0, 0)), rot @ Vector((0, 1, 0))
pts = [ob.matrix_world @ v.co for ob in objs for v in ob.data.vertices]
# arrows and arcs must fit in the frame too (points are in mm)
pts += [Vector(xyz) * 0.001 for k, xyz in job["points"].items() if k[0] in "ar"]
xs = [p.dot(cx) for p in pts]
ys = [p.dot(cy) for p in pts]
zs = [p.dot(d) for p in pts]
W, H = job["size"]
m = job["margin"]
wext, hext = max(xs) - min(xs), max(ys) - min(ys)
# Visible width of the frame in metres; Blender's ortho_scale is the longer side.
view_w = max(wext * (1 + 2 * m["x"]), hext * (1 + 2 * m["y"]) * W / H)
scale = view_w if W >= H else view_w * H / W
centre = cx * (max(xs) + min(xs)) / 2 + cy * (max(ys) + min(ys)) / 2
centre += cx * job.get("shift", [0, 0])[0] * view_w + cy * job.get("shift", [0, 0])[1] * view_w * H / W

cam_data = bpy.data.cameras.new("cam")
cam_data.type = "ORTHO"
cam_data.ortho_scale = scale
cam_data.clip_start = 0.001
cam_data.clip_end = 100
cam = bpy.data.objects.new("cam", cam_data)
scene.collection.objects.link(cam)
cam.rotation_mode = "QUATERNION"
cam.rotation_quaternion = rot
cam.location = centre + d * (max(zs) + 5)
scene.camera = cam

scene.render.engine = "BLENDER_WORKBENCH"
sh = scene.display.shading
sh.light = "STUDIO"
sh.color_type = "OBJECT"
sh.show_object_outline = True
sh.object_outline_color = (0.05, 0.05, 0.05)
sh.show_cavity = True
sh.cavity_type = "WORLD"
sh.show_specular_highlight = False
scene.display.render_aa = "16"
scene.view_settings.view_transform = "Standard"
scene.view_settings.exposure = job.get("exposure", 0.6)   # Workbench's studio light is dim; brighten so colours read true
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = W, H
scene.render.resolution_percentage = 100
scene.render.filepath = job["raw_png"]
bpy.context.view_layer.update()
bpy.ops.render.render(write_still=True)

out = {}
for key, xyz in job["points"].items():
    v = world_to_camera_view(scene, cam, Vector(xyz) / 1000)
    out[key] = [v.x * W, (1 - v.y) * H]
json.dump(out, open(job["points_json"], "w"))
print("MANUAL_RENDER_OK")
