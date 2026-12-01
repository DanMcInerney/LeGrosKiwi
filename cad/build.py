"""Build the selected 24 × 22 deck and raised side-lift assembly.

Run:  uv run python cad/build.py  (writes cad/out/24x22)

Pass --reference-square to regenerate the earlier 24-inch square enclosed-stage model.
That historical model writes to cad/out/:
  print/                 one STL per part to print
  step/                  one STEP per part, plus assembly.step with everything in place
  assembly_stl/          one STL per placed part, for rendering (not kept in git);
                         colors.csv lists each part's colour and whether it is robot or dock
  deck_holes.csv         where to drill the deck
  shelf_plate_holes.csv  the arm shelf plate's outline and holes
  report.txt             part sizes, fit checks, and the dimensions still assumed

Exits with status 1 if any fit check fails; the report says which.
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
BED = 256.0          # printer bed, mm
MIN_HOLE_GAP = 6.0   # between the edges of two deck holes
MIN_EDGE = 15.0      # from a through-hole's edge to the deck's edge
KIND = {}
COLORS = dict(wood="#c8a165", printed="#e07b24", bought="#8a9099", motor="#2b2e33",
              battery="#1f4e9c", arm="#3a3d42", dock="#2f8f4e")
# Wheel assemblies stand outside the deck's cut corners by design.
OUTSIDE_DECK_OK = ("wheel_", "wheel_motor_", "motor_output_", "bearing_", "hub_adapter_", "wheel_pod_")


def placed(part, label, kind, loc=None):
    p = loc * part if loc is not None else part
    p.label = label
    p.color = Color(COLORS[kind])
    KIND[label] = kind
    return p


def overlaps(items, ignore=lambda a, b: False):
    """(label, label, cm3) for every pair of parts that share more than 1 mm3."""
    boxes = [p.bounding_box() for p in items]
    hits = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            if ignore(a.label, b.label):
                continue
            A, B = boxes[i], boxes[j]
            if (A.max.X < B.min.X or B.max.X < A.min.X or A.max.Y < B.min.Y or B.max.Y < A.min.Y
                    or A.max.Z < B.min.Z or B.max.Z < A.min.Z):
                continue
            vol = (a & b).volume
            if vol > 1.0:
                hits.append((a.label, b.label, vol / 1000))
    return hits


def outside_deck(items):
    """(label, cm3) for every part that reaches past the deck's outline in plan."""
    outline = K.deck_outline()
    inside = lambda x, y: all((bx - ax) * (y - ay) - (by - ay) * (x - ax) >= -1e-6
                              for (ax, ay), (bx, by) in zip(outline, outline[1:] + outline[:1]))
    column = K.prism_xy(outline, -1000, 4000)
    out = []
    for p in items:
        if p.label.startswith(OUTSIDE_DECK_OK):
            continue
        bb = p.bounding_box()
        if all(inside(x, y) for x in (bb.min.X, bb.max.X) for y in (bb.min.Y, bb.max.Y)):
            continue                                   # the outline is convex, so the box is enough
        vol = (p - column).volume
        if vol > 1.0:
            out.append((p.label, vol / 1000))
    return out


def build_square_reference():
    lines, failures = [], []

    def say(s=""):
        print(s)
        lines.append(s)

    def check(ok, what):
        if not ok:
            failures.append(what)

    def finish_report():
        say()
        say("CHECKS: " + ("all passed" if not failures else "FAILED: " + "; ".join(failures)))
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, "report.txt"), "w") as f:
            f.write("\n".join(lines) + "\n")
        if failures:
            sys.exit(1)

    zt = P.DECK_TOP
    rear = -P.DECK_X / 2
    batt_rear = P.BATT_CX - P.BATT_X / 2
    batt_front = P.BATT_CX + P.BATT_X / 2
    stand_reach = batt_rear - rear
    board_t = P.DOCK_BOARD_T
    dock_conn_h = P.CONN_Z - board_t

    # --- printed parts, in local frames ------------------------------------------
    printed = {
        "wheel_pod": (K.wheel_pod(), 4),
        "hub_adapter": (K.hub_adapter(), 4),
        "mast_foot": (K.mast_foot(), 1),
        "strut_crown": (K.strut_crown(), 1),
        "strut_foot_left": (K.strut_foot(1), 1),
        "strut_foot_right": (K.strut_foot(-1), 1),
        "estop_bracket": (K.estop_bracket(), 1),
        "clamp_bar": (K.clamp_bar(), 2),
        "camera_socket": (K.camera_socket(), 1),
        "connector_stand": (K.connector_stand(stand_reach), 1),
        "lidar_riser": (K.lidar_riser(), 1),
        "camera_head": (K.camera_head(), 1),
        "dock_keel": (K.dock_keel(), 1),
        "dock_holder": (K.dock_holder(dock_conn_h), 1),
    }
    say("PRINTED PARTS")
    for name, (part, _) in printed.items():
        check(len(part.solids()) == 1 and part.is_valid, f"{name} must be one valid solid")
    if failures:
        finish_report()
    say(f"All {len(printed)} printable designs are single valid solids.")
    for sub in ("print", "step", "assembly_stl"):          # start empty, so no stale part survives
        d = os.path.join(OUT, sub)
        os.makedirs(d, exist_ok=True)
        for old in os.listdir(d):
            os.remove(os.path.join(d, old))
    say(f"{'part':24s} qty   size x*y*z mm        solid cm3   fits {BED:.0f} mm bed")
    total_cm3, count = 0.0, 0
    for name, (part, qty) in printed.items():
        bb = part.bounding_box().size
        dims = sorted((bb.X, bb.Y, bb.Z), reverse=True)
        fits = dims[0] <= BED and dims[1] <= BED
        check(fits, f"{name} does not fit the {BED:.0f} mm bed")
        total_cm3 += part.volume / 1000 * qty
        count += qty
        say(f"{name:24s} {qty:3d}   {bb.X:5.0f} x {bb.Y:5.0f} x {bb.Z:5.0f}   {part.volume/1000:8.1f}     {'yes' if fits else 'NO'}")
        export_stl(part, os.path.join(OUT, "print", name + ".stl"))
        export_step(part, os.path.join(OUT, "step", name + ".step"))
    say(f"{count} pieces in {len(printed)} designs; {total_cm3:.0f} cm3 if printed solid, "
        f"about {total_cm3*1.27*0.5/1000:.1f} kg of PETG at roughly half density (walls plus infill)")

    # --- assembly ------------------------------------------------------------------
    asm = []
    deck_holes = []        # (x, y, diameter, what for), through the deck
    pilot_holes = []       # not through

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
    m = P.LIFT_MOTOR / 2
    asm.append(placed(K.box(xm - 30, xm + 30, -30, 30, zc, zc + P.MAST_COUPLER), "mast_coupler", "bought"))
    asm.append(placed(K.box(xm - m, xm + m, -m, m, zc + P.MAST_COUPLER, zc + P.MAST_COUPLER + P.LIFT_MOTOR_L),
                      "lift_motor", "motor"))
    asm.append(placed(K.mast_foot(), "mast_foot", "printed", Pos(xr, 0, zt)))
    for x, y in K.FOOT_DECK_BOLTS:
        deck_holes.append((xr + x, y, P.M6, "mast foot"))

    # emergency stop on the stage's rear face
    estop_at = Pos(xr, 0, P.ESTOP_Z)
    asm.append(placed(K.estop_bracket(), "estop_bracket", "printed", estop_at))
    asm.append(placed(K.estop_button(), "estop_button", "bought", estop_at))

    # two brace struts from the back of the stage to the deck, either side of the battery
    asm.append(placed(K.strut_crown(), "strut_crown", "printed", Pos(xr, 0, zt + P.STRUT_TOP)))
    strut_len = 0.0
    for side, tag in ((1, "left"), (-1, "right")):
        top, foot = K.strut_points(side)
        d, u, n = K.strut_frame(side)
        strut_len = n - 4                                      # pocket floor to pocket floor, 2 mm short each end
        mid = [(a + b) / 2 for a, b in zip(top, foot)]
        bar = Plane(origin=tuple(mid), x_dir=u, z_dir=d).location * Box(P.EXTRUSION, P.EXTRUSION, strut_len)
        asm.append(placed(bar, f"strut_2020_{tag}", "bought"))
        asm.append(placed(K.strut_foot(side), f"strut_foot_{tag}", "printed", Pos(foot[0], foot[1], zt)))
        for x, y in K.STRUT_FOOT_BOLTS:
            deck_holes.append((foot[0] + x, foot[1] + y, P.M5, "strut foot"))

    # the shelf and everything on it, and the drag chain, at both ends of travel
    for tag, lift in (("down", 0.0), ("up", P.STROKE)):
        here = Pos(P.ARM_X, 0, P.ARM_BASE_MIN + lift)
        for label, kind, part, loc in K.shelf_layout():
            asm.append(placed(part, f"{label}_{tag}", kind, here * loc if loc is not None else here))
        asm.append(placed(K.drag_chain(lift), f"drag_chain_{tag}", "bought"))
    carriage_low = P.ARM_BASE_MIN - P.CARRIAGE_DROP
    carriage_high = carriage_low + P.STROKE + P.CARRIAGE / 2

    # battery, its wood stops and strap loops
    asm.append(placed(K.box(batt_rear, batt_front, -P.BATT_Y / 2, P.BATT_Y / 2, zt, zt + P.BATT_Z), "battery", "battery"))
    for j, (x, y, rot) in enumerate(K.battery_block_places()):
        loc = Pos(x, y, zt) * Rot(0, 0, rot)
        asm.append(placed(K.battery_block(), f"battery_block_{j}", "wood", loc))
        for bx, by in K.BATT_BLOCK_SCREWS:
            q = (loc * Pos(bx, by, 0)).position
            deck_holes.append((q.X, q.Y, P.M4, "battery block (wood screw from below)"))
    for j, (x, y) in enumerate(K.strap_loop_places()):
        asm.append(placed(K.strap_loop(), f"strap_loop_{j}", "bought", Pos(x, y, zt)))
        pilot_holes += [(sx, sy, 2.5, "strap loop (pilot hole, 12 mm deep, not through)") for sx, sy in K.strap_loop_screws(x, y)]

    # electronics: boards screwed to the deck on standoffs; these are their keep-out zones
    ex, ey, ez = P.ELEC_ZONE
    for name, sy in (("electronics_zone_left", 1), ("electronics_zone_right", -1)):
        y = sy * P.ELEC_Y
        asm.append(placed(K.box(P.ELEC_X - ex / 2, P.ELEC_X + ex / 2, y - ey / 2, y + ey / 2, zt, zt + ez), name, "bought"))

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

    # sensors: lidar on a riser at the front-left corner; the overview camera rides the shelf
    lxy = P.LIDAR_XY
    asm.append(placed(K.lidar_riser(), "lidar_riser", "printed", Pos(lxy[0], lxy[1], zt)))
    lx, ly, lz = P.LIDAR_BODY
    lid_base = zt + P.LIDAR_RISER
    asm.append(placed(K.box(lxy[0] - lx / 2, lxy[0] + lx / 2, lxy[1] - ly / 2, lxy[1] + ly / 2, lid_base, lid_base + lz), "lidar", "bought"))
    pilot_holes += [(lxy[0] + x, lxy[1] + y, 2.5, "lidar riser (pilot hole, 12 mm deep, not through)") for x, y in K.RISER_TABS]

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
    dock.append(placed(K.funnel_block(), "funnel_block_left", "wood", Pos(fx, throat, board_t)))
    dock.append(placed(mirror(K.funnel_block(), Plane.XZ), "funnel_block_right", "wood", Pos(fx, -throat, board_t)))
    funnel = K.funnel_block_outline()
    board_x0 = panel_x - K.HOLDER_FOOT - 10
    board_x1 = fx + max(x for x, _ in funnel) + 5
    board_half = throat + max(y for _, y in funnel) + 5
    dock.append(placed(K.box(board_x0, board_x1, -board_half, board_half, 0, board_t), "dock_baseboard", "wood"))

    # deck last, so it gets every hole
    robot.append(placed(K.deck([(x, y, d) for x, y, d, _ in deck_holes]), "deck", "wood", Pos(0, 0, zt)))

    export_step(Compound(label="LeGrosKiwi-24M", children=robot + dock), os.path.join(OUT, "step", "assembly.step"))
    stl_dir = os.path.join(OUT, "assembly_stl")
    with open(os.path.join(stl_dir, "colors.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        for group, items in (("robot", robot), ("dock", dock)):
            for p in items:
                export_stl(p, os.path.join(stl_dir, p.label + ".stl"))
                wr.writerow([p.label, COLORS[KIND[p.label]], group])

    # --- drilling ---------------------------------------------------------------------------
    with open(os.path.join(OUT, "deck_holes.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["x_mm_from_centre_forward", "y_mm_from_centre_left", "drill_mm", "for"])
        for x, y, d, what in sorted(deck_holes + pilot_holes, key=lambda h: (h[3], h[0], h[1])):
            wr.writerow([round(x, 1), round(y, 1), d, what])
    shelf_holes = K.shelf_plate_holes()
    with open(os.path.join(OUT, "shelf_plate_holes.csv"), "w", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["x_mm_from_arm_axis_forward", "y_mm_from_arm_axis_left", "drill_mm", "for"])
        for i, (x, y) in enumerate(K.shelf_outline()):
            wr.writerow([round(x, 1), round(y, 1), "", f"outline corner {i + 1}"])
        for x, y, d, what in sorted(shelf_holes, key=lambda h: (h[3], h[0], h[1])):
            wr.writerow([round(x, 1), round(y, 1), d, what])

    hx, hy, cut = P.DECK_X / 2, P.DECK_Y / 2, P.CORNER_CUT
    edge = lambda h: min(hx - abs(h[0]), hy - abs(h[1]), (cut - abs(h[0]) - abs(h[1])) / math.sqrt(2)) - h[2] / 2

    def under_pod(x, y):
        # True if a bolt here would come down through a wheel mount's flange.
        for fx, fy, ux, uy in pods:
            along = (x - fx) * ux + (y - fy) * uy
            across = -(x - fx) * uy + (y - fy) * ux
            if -K.POD_FLANGE - 4 <= along <= 4 and abs(across) <= K.POD_W / 2 + 4:
                return True
        return False

    def too_close(holes):
        return [(a, b) for i, a in enumerate(holes) for b in holes[i + 1:]
                if math.hypot(a[0] - b[0], a[1] - b[1]) < (a[2] + b[2]) / 2 + MIN_HOLE_GAP]

    blocked = sorted({h[3] for h in deck_holes if h[3] != "wheel pod" and under_pod(h[0], h[1])})
    worst = min(deck_holes, key=edge)
    close = too_close(deck_holes)
    check(edge(worst) >= MIN_EDGE, f"a deck hole is {edge(worst):.0f} mm from the deck's edge ({worst[3]})")
    check(not close, "deck holes too close together")
    check(not blocked, "a bolt lands on a wheel mount")
    say()
    say(f"DECK: {P.DECK_X:.0f} mm long x {P.DECK_Y:.0f} mm wide; each corner cut runs from {hx - (cut - hy):.0f} mm along the end "
        f"to {hy - (cut - hx):.0f} mm along the side; {len(deck_holes)} holes through it and {len(pilot_holes)} pilot holes "
        f"(cad/out/deck_holes.csv)")
    say(f"closest through-hole to a deck edge: {edge(worst):.0f} mm from the hole's edge ({worst[3]}; at least {MIN_EDGE:.0f} required)")
    say(f"holes closer than {MIN_HOLE_GAP:.0f} mm to each other: " + ("none" if not close else "; ".join(f"{a[3]} / {b[3]}" for a, b in close)))
    say("bolts that would land on a wheel mount: " + ("none" if not blocked else ", ".join(blocked)))

    sx = [x for x, _ in K.shelf_outline()]
    sy = [y for _, y in K.shelf_outline()]
    shelf_close = too_close(shelf_holes)
    check(not shelf_close, "shelf plate holes too close together")
    say(f"SHELF PLATE: {P.SHELF_PLATE_T:.0f} mm plywood, {max(sx) - min(sx):.0f} x {max(sy) - min(sy):.0f} mm overall with a "
        f"{K.SHELF_BACK - K.EAR_BACK:.0f} x {K.SHELF_HALF_W - K.EAR_Y:.0f} mm ear at the rear left; {len(shelf_holes)} holes "
        f"(cad/out/shelf_plate_holes.csv); holes closer than {MIN_HOLE_GAP:.0f} mm to each other: "
        + ("none" if not shelf_close else "; ".join(f"{a[3]} / {b[3]}" for a, b in shelf_close)))

    head_gap, leg_past = K.bracket_clearances()
    check(head_gap >= 0, "the top carriage bolt's head hits the shelf bracket's gusset")
    check(leg_past >= P.M6, "the shelf bracket's short leg does not reach past the lower carriage bolt")
    say(f"SHELF BRACKETS: the top carriage bolt's head clears the gusset by {head_gap:.0f} mm; "
        f"the short leg runs {leg_past:.0f} mm past the lower carriage bolt")

    # --- fit checks ---------------------------------------------------------------------------
    say()
    say("OVERLAP between robot parts (lift shown both down and up)")
    end = lambda label: label.rsplit("_", 1)[-1]
    both_ends = lambda a, b: end(a) in ("down", "up") and end(b) in ("down", "up") and end(a) != end(b)
    hits = overlaps(robot, both_ends)
    for a, b, cm3 in hits:
        say(f"  OVERLAP {a} x {b}: {cm3:.2f} cm3")
    say("  none" if not hits else f"  {len(hits)} overlapping pairs")
    check(not hits, "robot parts overlap")
    say("OVERLAP between the docked robot and the dock")
    hits = [h for dpart in dock for h in overlaps([dpart] + robot, lambda a, b, d=dpart.label: d not in (a, b))]
    for a, b, cm3 in hits:
        say(f"  OVERLAP {a} x {b}: {cm3:.2f} cm3")
    say("  none" if not hits else f"  {len(hits)} overlapping pairs")
    check(not hits, "the docked robot overlaps the dock")
    say("CONTAINMENT: robot parts that reach past the deck's outline (wheel assemblies excepted)")
    out = outside_deck(robot)
    for label, cm3 in out:
        say(f"  OUTSIDE {label}: {cm3:.2f} cm3")
    say("  none" if not out else f"  {len(out)} parts outside")
    check(not out, "parts reach past the deck's outline")

    say()
    say("TRAVEL")
    say(f"  carriage centre at the bottom of travel: {carriage_low - zt:.0f} mm above the stage's lower end "
        f"(assumed minimum {P.CARRIAGE_MIN:.0f})")
    check(carriage_low - zt >= P.CARRIAGE_MIN, "the carriage goes below the stage's lowest position")
    say(f"  carriage top edge at the top of travel: {carriage_high - zt:.0f} mm; the stage body is {P.MAST_BODY:.0f} mm long")
    check(carriage_high - zt <= P.MAST_BODY, "the carriage goes past the stage's top")
    low = min((p for p in robot if p.label.endswith("_down")), key=lambda p: p.bounding_box().min.Z)
    say(f"  lowest moving part with the lift down: {low.label[:-5]}, {low.bounding_box().min.Z - zt:.0f} mm above the deck")
    chain = next(p for p in robot if p.label == "drag_chain_down").bounding_box()
    say(f"  drag chain: {K.chain_length():.0f} mm long on its centreline ({P.CHAIN_OUTER[0]:.0f} x {P.CHAIN_OUTER[1]:.0f} mm outside, "
        f"R{P.CHAIN_R:.0f}); fixed end {K.CHAIN_FIXED_TOP:.0f} mm above the floor beside the stage, moving end under the shelf plate; "
        f"its loop is {chain.min.Z - zt:.0f} mm above the deck with the lift down")

    allbb = Compound(children=robot).bounding_box()
    overhang, wall, grip = K.hub_numbers()
    say()
    down_top = max(p.bounding_box().max.Z for p in robot if not p.label.endswith("_up"))
    say(f"ROBOT ENVELOPE: {allbb.size.X:.0f} long x {allbb.size.Y:.0f} wide ({allbb.size.Y/25.4:.1f} in); "
        f"{down_top:.0f} mm tall with the lift down, {allbb.max.Z:.0f} mm with it fully up")
    say(f"historical flat-disc wheel proxy: {P.WHEEL_X:.0f} mm fore and aft of centre, {P.WHEEL_Y:.0f} mm either side")
    say(f"Nexus 14085 physical hub: tread midplane {overhang:.1f} mm outboard of the bearing's centre; {wall:.1f} mm of plastic between the "
        f"M3 holes and the journal; M3 grip {grip:.1f} mm (head seat to the motor's output disc), which suits M3 x 25 "
        f"into the motor's 5 mm deep holes")
    say(f"brace struts: 2 pieces of 20 x 20 extrusion, each {strut_len:.0f} mm long")
    say(f"lidar scan plane: {lid_base + P.LIDAR_SCAN:.0f} mm above the floor; top of the lidar {lid_base + lz:.0f} mm")
    say(f"overview camera: rides the lift, {P.ARM_BASE_MIN + P.HEAD_CAM_HEIGHT:.0f} to {P.ARM_BASE_MIN + P.STROKE + P.HEAD_CAM_HEIGHT:.0f} mm above the floor, "
        f"{P.CAM_POST_Y + K.CAM_PAD[1]:.0f} mm left of centre, tilted {P.HEAD_CAM_TILT:.0f} deg down, turned {-K.head_cam_yaw():.0f} deg inward; "
        f"camera post {K.camera_post_length():.0f} mm")
    say(f"emergency stop: {P.ESTOP_Z:.0f} mm above the floor on the stage's rear face, {-P.ESTOP_Y:.0f} mm right of centre, facing backwards")
    say(f"rear camera: {zt + K.REAR_CAM[1]:.0f} mm above the floor; AprilTag ({P.TAG:.0f} mm) on the wall behind the dock, "
        f"centre {P.TAG_Z:.0f} mm above the floor")
    say(f"dock baseboard: {board_x1 - board_x0:.0f} x {2 * board_half:.0f} x {board_t:.0f} mm; funnel blocks: 2 pieces of 2x4, "
        f"{math.hypot(K.FUNNEL_DEPTH, P.FUNNEL_MOUTH):.0f} mm long, on edge")
    say(f"ground clearance: {P.AXLE_Z - (P.MOTOR_D/2 + 6):.0f} mm under the wheel pods, {P.DECK_BOTTOM - K.KEEL_DROP:.0f} mm under the dock keel")

    say()
    say("DIMENSIONS STILL ASSUMED (measure the real part before printing)")
    for name, (value, status, note) in P.STATUS.items():
        if status == "assumed":
            say(f"  {name:32s} {value!s:12s} {note}")
    counts = {s: sum(1 for x in P.STATUS.values() if x[1] == s) for s in ("sheet", "listing", "assumed")}
    say(f"vendor dimensions: {counts['sheet']} from drawings or models, {counts['listing']} from listings, {counts['assumed']} assumed")

    finish_report()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference-square", action="store_true", help="Build the historical square enclosed-stage model")
    if parser.parse_args().reference_square:
        build_square_reference()
    else:
        from compact import main
        main()
