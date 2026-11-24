"""Build every LeGrosKiwi part, place them on the robot, and check the fit.

Run:  uv run python cad/build.py

Writes to cad/out/:
  print/           one STL per part to print
  step/            one STEP per part, plus assembly.step with everything in place
  assembly_stl/    one STL per placed part, for rendering (not kept in git)
  deck_holes.csv   where to drill the deck
  report.txt       part sizes, fit checks, and the dimensions still assumed
"""
import csv
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from build123d import Box, Color, Compound, Plane, Pos, Rot, export_step, export_stl, mirror

import params as P
import parts as K

OUT = os.path.join(HERE, "out")
BED = 256.0     # printer bed, mm
KIND = {}
COLORS = dict(wood="#c8a165", printed="#e07b24", bought="#8a9099", motor="#2b2e33",
              battery="#1f4e9c", arm="#3a3d42", dock="#2f8f4e")


def placed(part, label, kind, loc=None):
    p = loc * part if loc is not None else part
    p.label = label
    p.color = Color(COLORS[kind])
    KIND[label] = kind
    return p


def overlaps(items, say, ignore=lambda a, b: False):
    boxes = [p.bounding_box() for p in items]
    hits = 0
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if ignore(a.label, b.label):
                continue
            A, B = boxes[i], boxes[j]
            if (A.max.X < B.min.X or B.max.X < A.min.X or A.max.Y < B.min.Y or B.max.Y < A.min.Y
                    or A.max.Z < B.min.Z or B.max.Z < A.min.Z):
                continue
            common = a & b
            vol = common.volume if common is not None and hasattr(common, "volume") else 0.0
            if vol > 1.0:
                hits += 1
                say(f"  OVERLAP {a.label} x {b.label}: {vol/1000:.2f} cm3")
    say("  none" if hits == 0 else f"  {hits} overlapping pairs")
    return hits


def main():
    for sub in ("print", "step", "assembly_stl"):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    lines = []

    def say(s=""):
        print(s)
        lines.append(s)

    zt = P.DECK_TOP
    rear = -P.DECK_X / 2
    batt_rear = P.BATT_CX - P.BATT_X / 2
    batt_front = P.BATT_CX + P.BATT_X / 2
    stand_reach = batt_rear - rear
    board_t = 12.0                                    # dock baseboard
    dock_conn_h = P.CONN_Z - board_t

    # --- printed parts, in local frames ------------------------------------------
    printed = {
        "wheel_pod": (K.wheel_pod(), 4),
        "hub_adapter": (K.hub_adapter(), 4),
        "mast_foot": (K.mast_foot(), 1),
        "strut_crown": (K.strut_crown(), 1),
        "strut_foot_left": (K.strut_foot(1), 1),
        "strut_foot_right": (K.strut_foot(-1), 1),
        "arm_shelf": (K.arm_shelf(), 1),
        "clamp_bar": (K.clamp_bar(), 2),
        "battery_stop": (K.battery_stop(), 3),
        "electronics_tray_pi": (K.electronics_tray(True), 1),
        "electronics_tray_plain": (K.electronics_tray(False), 1),
        "connector_stand": (K.connector_stand(stand_reach), 1),
        "lidar_riser": (K.lidar_riser(), 1),
        "camera_head": (K.camera_head(), 1),
        "dock_keel": (K.dock_keel(), 1),
        "funnel_wall_left": (K.funnel_wall(), 1),
        "funnel_wall_right": (mirror(K.funnel_wall(), Plane.XZ), 1),
        "dock_holder": (K.dock_holder(dock_conn_h), 1),
        "post_foot": (K.post_foot(), 1),
        "tag_plate": (K.tag_plate(), 1),
    }
    say("PRINTED PARTS")
    say(f"{'part':24s} qty   size x*y*z mm        solid cm3   fits {BED:.0f} mm bed")
    total_cm3, count = 0.0, 0
    for name, (part, qty) in printed.items():
        bb = part.bounding_box().size
        dims = sorted((bb.X, bb.Y, bb.Z), reverse=True)
        fits = dims[0] <= BED and dims[1] <= BED
        total_cm3 += part.volume / 1000 * qty
        count += qty
        say(f"{name:24s} {qty:3d}   {bb.X:5.0f} x {bb.Y:5.0f} x {bb.Z:5.0f}   {part.volume/1000:8.1f}     {'yes' if fits else 'NO'}")
        export_stl(part, os.path.join(OUT, "print", name + ".stl"))
        export_step(part, os.path.join(OUT, "step", name + ".step"))
    say(f"{count} pieces in {len(printed)} designs; {total_cm3:.0f} cm3 if printed solid, "
        f"about {total_cm3*1.27*0.5/1000:.1f} kg of PETG at roughly half density (walls plus infill)")

    # --- assembly ------------------------------------------------------------------
    asm = []
    deck_holes = []        # (x, y, diameter, what for)

    # wheels, motors, bearings, pods, adapters
    pods = []
    for i, ang in enumerate((45, 135, 225, 315)):
        a = math.radians(ang)
        ux, uy = math.cos(a), math.sin(a)
        fx, fy = math.copysign(P.POD_FACE_X, ux), math.copysign(P.POD_FACE_Y, uy)
        pods.append((fx, fy, ux, uy))
        face = Pos(fx, fy, P.AXLE_Z) * Rot(0, 0, ang)
        t = P.POD_WALL
        asm.append(placed(K.wheel_pod(), f"wheel_pod_{i}", "printed", face))
        asm.append(placed(K.cyl_x(P.MOTOR_D, P.MOTOR_L, -t - P.MOTOR_L), f"wheel_motor_{i}", "motor", face))
        asm.append(placed(K.cyl_x(P.MOTOR_OUT_D, 1.0, -t), f"motor_output_{i}", "motor", face))
        asm.append(placed(K.cyl_x(P.BRG_OD, P.BRG_W) - K.cyl_x(P.BRG_ID, P.BRG_W + 2, -1), f"bearing_{i}", "bought", face))
        asm.append(placed(K.hub_adapter(), f"hub_adapter_{i}", "printed", face))
        wheel = K.cyl_x(P.WHEEL_D, P.WHEEL_W, P.HUB_FLANGE_X) - K.cyl_x(P.HUB_BORE, P.WHEEL_W + 2, P.HUB_FLANGE_X - 1)
        asm.append(placed(wheel, f"wheel_{i}", "bought", face))
        for x, y in K.POD_BOLTS:
            deck_holes.append((fx + x * ux - y * uy, fy + x * uy + y * ux, P.M5, "wheel pod"))

    # lift stage (the mast), its coupler housing and brake motor
    xr = P.MAST_REAR_X
    w = P.MAST_W / 2
    asm.append(placed(K.box(xr, xr + P.MAST_PROFILE, -w, w, zt, zt + P.MAST_BODY), "mast", "bought"))
    zc = zt + P.MAST_BODY
    xm = xr + P.MAST_PROFILE / 2
    asm.append(placed(K.box(xm - 30, xm + 30, -30, 30, zc, zc + P.MAST_COUPLER), "mast_coupler", "bought"))
    asm.append(placed(K.box(xm - 28.5, xm + 28.5, -28.5, 28.5, zc + P.MAST_COUPLER, zc + P.MAST_COUPLER + P.LIFT_MOTOR_L),
                      "lift_motor", "motor"))
    asm.append(placed(K.mast_foot(), "mast_foot", "printed", Pos(xr, 0, zt)))
    for x, y in K.FOOT_DECK_BOLTS:
        deck_holes.append((xr + x, y, P.M6, "mast foot"))

    # two brace struts from the back of the stage to the deck, either side of the battery
    asm.append(placed(K.strut_crown(), "strut_crown", "printed", Pos(xr, 0, zt + P.STRUT_TOP)))
    strut_len = 0.0
    for side, tag in ((1, "left"), (-1, "right")):
        top, foot = K.strut_points(side)
        d, u, n = K.strut_frame(side)
        strut_len = n - 4                                      # pocket floor to pocket floor, 2 mm short each end
        mid = [(a + b) / 2 for a, b in zip(top, foot)]
        bar = Plane(origin=tuple(mid), x_dir=u, z_dir=d).location * Box(20, 20, strut_len)
        asm.append(placed(bar, f"strut_2020_{tag}", "bought"))
        asm.append(placed(K.strut_foot(side), f"strut_foot_{tag}", "printed", Pos(foot[0], foot[1], zt)))
        for x, y in K.STRUT_FOOT_BOLTS:
            deck_holes.append((foot[0] + x, foot[1] + y, P.M5, "strut foot"))

    # carriage, shelf, clamps and the arm's base, at both ends of travel
    cf = P.CARRIAGE_FACE_X
    cam_post_len = P.HEAD_CAM_HEIGHT - K.CAM_PAD[2] - 4
    for tag, lift in (("down", 0.0), ("up", P.STROKE)):
        z = P.ARM_BASE_MIN + lift
        here = Pos(P.ARM_X, 0, z)
        zc2 = z - K.SHELF_DROP / 2
        asm.append(placed(K.box(xr + P.MAST_PROFILE, cf, -P.CARRIAGE / 2, P.CARRIAGE / 2, zc2 - P.CARRIAGE / 2, zc2 + P.CARRIAGE / 2),
                          f"carriage_{tag}", "bought"))
        asm.append(placed(K.arm_shelf(), f"arm_shelf_{tag}", "printed", here))
        asm.append(placed(K.box(-P.ARM_PLATE_X / 2, P.ARM_PLATE_X / 2, -P.ARM_PLATE_Y / 2, P.ARM_PLATE_Y / 2, 0, P.ARM_PLATE_T),
                          f"arm_base_plate_{tag}", "arm", here))
        asm.append(placed(K.cyl_z(92, 71, P.ARM_PLATE_T), f"arm_base_motor_{tag}", "arm", here))
        asm.append(placed(K.clamp_bar(), f"clamp_bar_left_{tag}", "printed", here * Pos(0, P.ARM_PLATE_Y / 2, 0)))
        asm.append(placed(K.clamp_bar(), f"clamp_bar_right_{tag}", "printed", here * Pos(0, -P.ARM_PLATE_Y / 2, 0) * Rot(0, 0, 180)))
        # overview camera on its post, riding the shelf
        px, py = P.ARM_X + K.SHELF_BACK, P.CAM_POST_Y
        asm.append(placed(K.box(px - 10, px + 10, py - 10, py + 10, z + 2, z + 2 + cam_post_len), f"camera_post_2020_{tag}", "bought"))
        top = Pos(px, py, z + 4 + cam_post_len)
        asm.append(placed(K.camera_head(), f"camera_head_{tag}", "printed", top))
        cam = top * Pos(*K.CAM_PAD) * (Rot(0, 0, K.head_cam_yaw()) * (Rot(0, P.HEAD_CAM_TILT, 0) * K.camera_body()))
        asm.append(placed(cam, f"head_camera_{tag}", "bought"))
    low = zt + P.CARRIAGE_MIN
    carriage_low = P.ARM_BASE_MIN - K.SHELF_DROP / 2
    carriage_high = carriage_low + P.STROKE + P.CARRIAGE / 2

    # battery and its stops
    asm.append(placed(K.box(batt_rear, batt_front, -P.BATT_Y / 2, P.BATT_Y / 2, zt, zt + P.BATT_Z), "battery", "battery"))
    for j, (x, y, rot) in enumerate(((P.BATT_SIDE_STOP_X, -P.BATT_Y / 2, 0), (batt_front, 0, 90), (P.BATT_SIDE_STOP_X, P.BATT_Y / 2, 180))):
        loc = Pos(x, y, zt) * Rot(0, 0, rot)
        asm.append(placed(K.battery_stop(), f"battery_stop_{j}", "printed", loc))
        for bx in (-18, 18):
            q = (loc * Pos(bx, -19, 0)).position
            deck_holes.append((q.X, q.Y, P.M5, "battery stop"))

    # electronics trays, one each side of the mast
    for name, sy, pi in (("electronics_tray_pi", 1, True), ("electronics_tray_plain", -1, False)):
        asm.append(placed(K.electronics_tray(pi), name, "printed", Pos(P.TRAY_X, sy * P.TRAY_Y, zt)))
        for sx in (-1, 1):
            for s2 in (-1, 1):
                deck_holes.append((P.TRAY_X + sx * (K.TRAY[0] / 2 - 8), sy * P.TRAY_Y + s2 * (K.TRAY[1] / 2 - 8), P.M4, "electronics tray"))

    # robot side of the charging connector, and the keel under it
    asm.append(placed(K.connector_stand(stand_reach), "connector_stand", "printed", Pos(rear, 0, zt)))
    cw, ch = P.RCPT_CUT
    asm.append(placed(K.box(rear + K.STAND_PANEL_X + 6, rear + K.STAND_PANEL_X + 6 + P.RCPT_DEPTH, -cw / 2 + 1, cw / 2 - 1,
                            P.CONN_Z - ch / 2 + 1, P.CONN_Z + ch / 2 - 1), "robot_connector_body", "bought"))
    fw, fh = P.RCPT_FLANGE
    asm.append(placed(K.box(rear, rear + K.STAND_PANEL_X, -fw / 2, fw / 2, P.CONN_Z - fh / 2, P.CONN_Z + fh / 2)
                      - K.box(rear - 1, rear + 5, -cw / 2 + 8, cw / 2 - 8, P.CONN_Z - ch / 2 + 8, P.CONN_Z + ch / 2 - 8),
                      "robot_connector_flange", "bought"))
    for x, y in K.STAND_TAB_BOLTS:
        deck_holes.append((rear + x, y, P.M5, "connector stand"))
    asm.append(placed(K.dock_keel(), "dock_keel", "printed", Pos(rear, 0, P.DECK_BOTTOM)))
    for x, y in K.KEEL_BOLTS:
        deck_holes.append((rear + x, y, P.M5, "dock keel"))

    # sensors: lidar on a riser at the front-left corner, overview camera on a post at the top of the stage
    lxy = P.LIDAR_XY
    asm.append(placed(K.lidar_riser(), "lidar_riser", "printed", Pos(lxy[0], lxy[1], zt)))
    lx, ly, lz = P.LIDAR_BODY
    lid_base = zt + P.LIDAR_RISER
    asm.append(placed(K.box(lxy[0] - lx / 2, lxy[0] + lx / 2, lxy[1] - ly / 2, lxy[1] + ly / 2, lid_base, lid_base + lz), "lidar", "bought"))
    pilot_holes = [(lxy[0] + x, lxy[1] + y, 2.5, "lidar riser (pilot hole, 12 mm deep, not through)") for x, y in K.RISER_TABS]

    rear_cam = Pos(rear + K.REAR_CAM[0], 0, zt + K.REAR_CAM[1]) * K.rear_cam_turn(K.camera_body())
    asm.append(placed(rear_cam, "rear_camera", "bought"))

    robot = list(asm)

    # --- dock, placed where the robot sits when charging --------------------------------
    dock = []
    panel_x = rear - P.MATED                                   # front face of the dock's connector panel
    dock.append(placed(K.dock_holder(dock_conn_h), "dock_holder", "dock", Pos(panel_x, 0, board_t)))
    pw, ph = P.PLUG_PLATE
    dock.append(placed(K.box(panel_x, panel_x + 6.5, -pw / 2, pw / 2, P.CONN_Z - ph / 2, P.CONN_Z + ph / 2), "dock_connector_plate", "bought"))
    throat = K.KEEL_HALF_W + K.FUNNEL_GAP
    fx = rear - 8                                              # narrow end, just behind the keel's docked position
    dock.append(placed(K.funnel_wall(), "funnel_wall_left", "dock", Pos(fx, throat, board_t)))
    dock.append(placed(mirror(K.funnel_wall(), Plane.XZ), "funnel_wall_right", "dock", Pos(fx, -throat, board_t)))
    board_x0, board_x1 = panel_x - 150, fx + K.FUNNEL_DEPTH + 5
    board_half = throat + P.FUNNEL_MOUTH + 34
    dock.append(placed(K.box(board_x0, board_x1, -board_half, board_half, 0, board_t), "dock_baseboard", "wood"))
    post_x = panel_x - 115
    post_h = 410.0                                             # puts the tag just above the connector upright
    dock.append(placed(K.post_foot(), "post_foot", "dock", Pos(post_x, 0, board_t)))
    dock.append(placed(K.box(post_x - 10, post_x + 10, -10, 10, board_t + 14, board_t + 14 + post_h), "tag_post_2020", "bought"))
    dock.append(placed(K.tag_plate(), "tag_plate", "dock", Pos(post_x + 12, 0, board_t + 14 + post_h - 175)))

    # deck last, so it gets every hole
    robot.append(placed(K.deck([(x, y, d) for x, y, d, _ in deck_holes]), "deck", "wood", Pos(0, 0, zt)))

    export_step(Compound(label="LeGrosKiwi-24M", children=robot + dock), os.path.join(OUT, "step", "assembly.step"))
    with open(os.path.join(OUT, "assembly_stl", "colors.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        for p in robot + dock:
            export_stl(p, os.path.join(OUT, "assembly_stl", p.label + ".stl"))
            wr.writerow([p.label, COLORS[KIND[p.label]]])

    # --- deck drilling ---------------------------------------------------------------------
    with open(os.path.join(OUT, "deck_holes.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["x_mm_from_centre_forward", "y_mm_from_centre_left", "drill_mm", "for"])
        for x, y, d, what in sorted(deck_holes + pilot_holes, key=lambda h: (h[3], h[0], h[1])):
            wr.writerow([round(x, 1), round(y, 1), d, what])
    hx, hy, cut = P.DECK_X / 2, P.DECK_Y / 2, P.CORNER_CUT
    margin = lambda x, y: min(hx - abs(x), hy - abs(y), (cut - abs(x) - abs(y)) / math.sqrt(2))

    def under_pod(x, y):
        # True if a bolt here would come down through a wheel mount's flange.
        for fx, fy, ux, uy in pods:
            along = (x - fx) * ux + (y - fy) * uy
            across = -(x - fx) * uy + (y - fy) * ux
            if -K.POD_FLANGE - 4 <= along <= 4 and abs(across) <= K.POD_W / 2 + 4:
                return True
        return False

    blocked = sorted({h[3] for h in deck_holes if h[3] != "wheel pod" and under_pod(h[0], h[1])})
    worst = min(deck_holes, key=lambda hole: margin(hole[0], hole[1]))
    close = [(a, b) for i, a in enumerate(deck_holes) for b in deck_holes[i + 1:]
             if math.hypot(a[0] - b[0], a[1] - b[1]) < (a[2] + b[2]) / 2 + 6]
    say()
    say(f"DECK: {P.DECK_X:.0f} mm long x {P.DECK_Y:.0f} mm wide; each corner cut runs from {hx - (cut - hy):.0f} mm along the end "
        f"to {hy - (cut - hx):.0f} mm along the side; {len(deck_holes)} holes (cad/out/deck_holes.csv)")
    say(f"closest hole to a deck edge: {margin(worst[0], worst[1]):.0f} mm ({worst[3]})")
    say("holes closer than 6 mm to each other: " + ("none" if not close else "; ".join(f"{a[3]} / {b[3]}" for a, b in close)))
    say("bolts that would land on a wheel mount: " + ("none" if not blocked else ", ".join(blocked)))

    # --- fit checks ---------------------------------------------------------------------------
    say()
    say("OVERLAP between robot parts (lift shown both down and up)")
    both_ends = lambda a, b: (a.rsplit("_", 1)[-1] in ("down", "up") and b.rsplit("_", 1)[-1] in ("down", "up")
                              and a.rsplit("_", 1)[-1] != b.rsplit("_", 1)[-1])
    overlaps(robot, say, both_ends)
    say("OVERLAP between the docked robot and the dock")
    hits = 0
    for dpart in dock:
        hits += overlaps([dpart] + robot, lambda s: None if s.strip() in ("none",) or s.endswith("pairs") else say(s),
                         lambda a, b: a != dpart.label and b != dpart.label)
    say("  none" if hits == 0 else f"  {hits} overlapping pairs")

    say()
    say("TRAVEL")
    say(f"  carriage centre at the bottom of travel: {carriage_low - zt:.0f} mm above the stage's lower end "
        f"(assumed minimum {P.CARRIAGE_MIN:.0f})")
    say(f"  carriage top edge at the top of travel: {carriage_high - zt:.0f} mm; the stage body is {P.MAST_BODY:.0f} mm long")
    say(f"  shelf underside above the deck with the lift down: {P.ARM_BASE_MIN - K.SHELF_DROP - zt:.0f} mm")

    allbb = Compound(children=robot).bounding_box()
    say()
    down_top = max(p.bounding_box().max.Z for p in robot if not p.label.endswith("_up"))
    say(f"ROBOT ENVELOPE: {allbb.size.X:.0f} long x {allbb.size.Y:.0f} wide ({allbb.size.Y/25.4:.1f} in); "
        f"{down_top:.0f} mm tall with the lift down, {allbb.max.Z:.0f} mm with it fully up")
    say(f"wheel contact points: {P.WHEEL_X:.0f} mm fore and aft of centre, {P.WHEEL_Y:.0f} mm either side")
    say(f"brace struts: 2 pieces of 20 x 20 extrusion, each {strut_len:.0f} mm long; tag post {post_h:.0f} mm")
    say(f"lidar scan plane: {lid_base + P.LIDAR_SCAN:.0f} mm above the floor; top of the lidar {lid_base + lz:.0f} mm")
    say(f"overview camera: rides the lift, {P.ARM_BASE_MIN + P.HEAD_CAM_HEIGHT:.0f} to {P.ARM_BASE_MIN + P.STROKE + P.HEAD_CAM_HEIGHT:.0f} mm above the floor, "
        f"{P.CAM_POST_Y + K.CAM_PAD[1]:.0f} mm left of centre, tilted {P.HEAD_CAM_TILT:.0f} deg down, turned {-K.head_cam_yaw():.0f} deg inward; "
        f"camera post {cam_post_len:.0f} mm")
    say(f"rear camera: {zt + K.REAR_CAM[1]:.0f} mm above the floor; "
        f"tag centre: {board_t + 14 + post_h - 175 + (P.TAG + 20) / 2:.0f} mm")
    say(f"ground clearance: {P.AXLE_Z - (P.MOTOR_D/2 + 6):.0f} mm under the wheel pods, {P.DECK_BOTTOM - K.KEEL_DROP:.0f} mm under the dock keel")

    say()
    say("DIMENSIONS STILL ASSUMED (measure the real part before printing)")
    for name, (value, status, note) in P.STATUS.items():
        if status == "assumed":
            say(f"  {name:32s} {value!s:8s} {note}")
    counts = {s: sum(1 for x in P.STATUS.values() if x[1] == s) for s in ("sheet", "listing", "assumed")}
    say(f"vendor dimensions: {counts['sheet']} from drawings or models, {counts['listing']} from listings, {counts['assumed']} assumed")

    with open(os.path.join(OUT, "report.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
