"""Render the extended DM pose from the footprint analysis using Blender Cycles."""
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from render_consumer_lift import DATA, ROOT, arm_meshes, detailed_base, font, models


def plate(work, results, target):
    paper, ink, grey, accent = "#f8f8f4", "#183034", "#52666a", "#b64e29"
    canvas = Image.new("RGB", (2000, 1450), paper)
    draw = ImageDraw.Draw(canvas)
    draw.text((58, 38), "Full reach at the top of the lift", font=font(61, True), fill=ink)
    draw.text((62, 127), "B601-DM   /   609.6 mm chassis   /   stationary, level floor",
              font=font(30), fill=grey)
    draw.line((60, 192, 1940, 192), fill="#aab9b5", width=2)
    x0, y0 = 15, 196
    robot = Image.open(work / "side.png").convert("RGBA")
    canvas.paste(robot, (x0, y0), robot)
    points = json.loads((work / "projection.json").read_text())

    def xy(name):
        x, y = points[name]
        return (round(x0 + x * robot.width), round(y0 + y * robot.height))

    left, tip = xy("joint1"), xy("tcp")
    dimension_y = min(tip[1], xy("joint2")[1]) - 87
    for px, py in (left, tip):
        draw.line((px, dimension_y - 10, px, py - 12), fill="#4c7775", width=2)
    draw.line((left[0], dimension_y, tip[0], dimension_y), fill=ink, width=3)
    label_x = (left[0] + tip[0]) // 2
    draw.text((label_x, dimension_y - 14), "794 mm from the yaw axis",
              font=font(26, True), anchor="mb", fill=ink)
    draw.ellipse([tip[0]-7,tip[1]-7,tip[0]+7,tip[1]+7], fill=accent, outline=paper,width=2)
    draw.line((tip[0],tip[1]+8,tip[0],tip[1]+75),fill=accent,width=4)
    draw.polygon([(tip[0],tip[1]+86),(tip[0]-7,tip[1]+72),(tip[0]+7,tip[1]+72)],fill=accent)
    draw.text((tip[0]-13,tip[1]+98),"1.5 kg",font=font(30,True),anchor="mt",fill=accent)
    x = 1360
    draw.text((x, 305), "Gravity at each joint", font=font(38, True), fill=ink)
    draw.text((x, 369), "N·m at rest with the test load", font=font(26), fill=grey)
    for i, name in enumerate(["Shoulder", "Elbow", "Wrist pitch"], start=1):
        y = 478 + (i - 1) * 185
        torque = abs(results["loaded_signed_Nm"][i])
        rated = results["motor_rated_Nm"][i]
        peak = results["motor_peak_Nm"][i]
        draw.text((x, y), name, font=font(28, True), fill=ink)
        draw.text((1935, y), f"{torque:.1f}", font=font(34, True), fill=accent, anchor="ra")
        draw.rounded_rectangle((x, y+52, x+550, y+68), 7, fill="#dce4df")
        draw.rounded_rectangle((x, y+52, x+550*torque/30, y+68), 7, fill=accent)
        for value in (rated, peak):
            xx = round(x+550*value/30)
            draw.line((xx, y+44, xx, y+78), fill=ink, width=4)
        draw.text((x, y+90), f"{rated} rated    /    {peak} peak", font=font(24), fill=grey)
    draw.text((x, 1095), "Seeed specifies 1.5 kg without", font=font(26), fill=ink)
    draw.text((x, 1133), "the gripper and recommends", font=font(26), fill=ink)
    draw.text((x, 1171), "70% reach.", font=font(26), fill=ink)
    draw.line((60, 1365, 1940, 1365), fill="#aab9b5", width=2)
    draw.text((62, 1387), "CAD and MuJoCo model   •   900 mm mount   •   1,041 mm tool height   •   Point load at tool frame",
              font=font(25), fill=grey)
    canvas.save(target, optimize=True)


def main():
    out = ROOT / "docs/footprint"
    results = json.loads((out / "arm.json").read_text())
    executable = os.environ.get("BLENDER") or shutil.which("blender")
    if not executable:
        raise SystemExit("Set BLENDER to the Blender executable.")
    # Blender interprets braces in some Windows sandbox temporary paths as templates.
    with tempfile.TemporaryDirectory(prefix="kiwi_mass_render_", dir=out) as folder:
        work = Path(folder)
        detailed_base(work / "details.npz")
        config = dict(cad=str(DATA), out=str(out), arm=arm_meshes(np.deg2rad(results["joint_degrees"])),
                      guide_battery_origin=[models.P.BATT_CX, 0, models.P.DECK_TOP],
                      datums_m=results["datums_m"], views=["footprint-stress"], preview=False)
        (work / "config.json").write_text(json.dumps(config))
        subprocess.run([executable, "-b", "--python-exit-code", "1", "-P",
                        str(ROOT / "tools/consumer_lift_blender.py"), "--", str(work)], check=True)
        plate(work, results, out / "full-reach.png")


if __name__ == "__main__":
    main()
