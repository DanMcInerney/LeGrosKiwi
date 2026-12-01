"""Check that the CAD and simulation tools work on this machine.

Run:  uv run python tools/smoke_test.py [output_dir]
Writes deck.step, deck.stl and mujoco.png to the output directory.
"""
import os
import sys
import tempfile

# MuJoCo picks its graphics backend at import time. EGL renders on the GPU
# without a display on Linux. Other platforms use MuJoCo's native default.
if sys.platform.startswith("linux"):
    os.environ.setdefault("MUJOCO_GL", "egl")

out = sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="lgk_smoke_")
os.makedirs(out, exist_ok=True)

# CAD: a 610 mm deck with four bolt holes, exported and read back.
from build123d import Box, Cylinder, Pos, export_step, export_stl, import_step

deck = Box(610, 610, 18)
for x in (-250, 250):
    for y in (-250, 250):
        deck -= Pos(x, y, 0) * Cylinder(3, 18)
step_path = os.path.join(out, "deck.step")
export_step(deck, step_path)
export_stl(deck, os.path.join(out, "deck.stl"))
back = import_step(step_path)
assert abs(back.volume - deck.volume) < 1.0, (back.volume, deck.volume)
print(f"build123d: ok  deck volume {deck.volume / 1e3:.0f} cm3, STEP round trip matches")

# Simulation: drop the deck onto a floor and let it settle.
import mujoco

XML = """
<mujoco>
  <worldbody>
    <light pos="0 0 3"/>
    <geom type="plane" size="2 2 0.1" rgba=".9 .9 .9 1"/>
    <body pos="0 0 0.5">
      <freejoint/>
      <geom type="box" size="0.305 0.305 0.009" mass="4" rgba=".8 .6 .3 1"/>
    </body>
  </worldbody>
</mujoco>
"""
model = mujoco.MjModel.from_xml_string(XML)
data = mujoco.MjData(model)
for _ in range(2000):
    mujoco.mj_step(model, data)
z = data.qpos[2]
assert 0.005 < z < 0.02, z
print(f"mujoco {mujoco.__version__}: ok  deck settled at z = {z * 1000:.1f} mm")

# Off-screen picture of the scene.
from PIL import Image

renderer = mujoco.Renderer(model, 480, 640)
renderer.update_scene(data)
Image.fromarray(renderer.render()).save(os.path.join(out, "mujoco.png"))
print(f"mujoco render ({os.environ.get('MUJOCO_GL') or 'platform default'}): ok")

print("output:", out)
