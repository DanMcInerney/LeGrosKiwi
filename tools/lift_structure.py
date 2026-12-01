"""Screen the consumer lift using the pose, mass and geometry exports. All mechanics use SI."""

import csv
import json
import math
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "lift"
CAD = ROOT / "cad" / "out" / "consumer-lift"
G = 9.80665
E = 69e9  # 6061-T6, Pa
LEAD = 0.005  # m/rev
DECK_Z = 0.130
POST_X, POST_Y = 0.0466, -0.180
GUIDE_X, SCREW_X = 0.086, 0.10335
BK_Z = 1.113
ROW_SPAN, RAIL_SPAN = 0.140, 0.100
BRACE_Z = 0.700
BRACE_DX, BRACE_DZ = 0.0386 + 0.100, BRACE_Z - 0.155
FEET = np.array([(x, y) for xs, ys in [((-38, 3), (-236, -125)),
                                         ((-120, -80), (-240, -198))]
                 for x in xs for y in ys]) / 1000
FOOT_CENTRE = np.r_[FEET.mean(axis=0), DECK_Z]
LOCAL_FEET = FEET - FOOT_CENTRE[:2]
FOOT_MATRIX = np.array([np.ones(len(FEET)), LOCAL_FEET[:, 1], -LOCAL_FEET[:, 0]])
FOOT_INVERSE = np.linalg.pinv(FOOT_MATRIX)


def square_tube(width, wall):
    inner = width - 2 * wall
    return width**2 - inner**2, (width**4 - inner**4) / 12


POST_A, POST_I = square_tube(0.0508, 0.003175)
BRACE_A, BRACE_I = square_tube(0.0254, 0.003175)
_, BRIDGE_I = square_tube(0.0381, 0.003175)
BRACE_LEN = math.hypot(BRACE_DX, BRACE_DZ)
BRACE_K = E * BRACE_A / BRACE_LEN * (BRACE_DX / BRACE_LEN)**2


def guide_loads(force, mass_centre, guide_z):
    """Four truck forces on rails, plus the separate vertical screw thrust."""
    centre = np.array([GUIDE_X, POST_Y, guide_z])
    thrust = np.array([0.0, 0.0, force[2]])
    offset = np.array([SCREW_X - GUIDE_X, 0.0, 0.0])
    moment = np.cross(mass_centre - centre, force) - np.cross(offset, thrust)
    mx, my, mz = moment
    trucks, positions = [], []
    for sy in (-1, 1):
        for sz in (-1, 1):
            trucks.append([force[0]/4 + sz*my/(2*ROW_SPAN) - sy*mz/(2*RAIL_SPAN),
                           force[1]/4 - sz*mx/(2*ROW_SPAN), 0.0])
            positions.append([0, sy*RAIL_SPAN/2, sz*ROW_SPAN/2])
    trucks = np.array(trucks)
    # Independent equilibrium identities also guard handedness and row/rail factors of two.
    if not (np.allclose(trucks.sum(axis=0) + thrust, force) and
            np.allclose(np.cross(positions, trucks).sum(axis=0), moment)):
        raise ValueError("Rail group does not balance the applied wrench")
    return trucks, moment


def cantilever(sections, loads, stations):
    """Transverse flexure from point forces, nodes measured from a clamped deck seat."""
    a = np.asarray(sections)
    p = np.asarray(loads)
    x = np.asarray(stations)[:, None]
    lo, hi = np.minimum(x, a), np.maximum(x, a)
    d = (lo**2 * (3*hi-lo) / (6*E*POST_I)) @ p
    slope = (lo * (2*a-lo) / (2*E*POST_I)) @ p
    m = np.maximum(a-x, 0.0) @ p
    return d, slope, m


def post_screen(trucks, moving_force, guide_z, tip, fixed_force, fixed_com):
    """Two independent posts, optional axial backstays. No torsional credit for crossbars."""
    h = guide_z - DECK_Z
    brace_h = BRACE_Z - DECK_Z
    bk_h = BK_Z - DECK_Z
    fixed_h = fixed_com[2] - DECK_Z
    # Bring loads to post centroid lines. A pair spaced by 20 mm represents each point couple.
    nut_pitch = -(SCREW_X-POST_X)*moving_force[2]
    fixed_pitch = -(fixed_com[0]-POST_X)*fixed_force[2]
    fixed_roll = (fixed_com[1]-POST_Y)*fixed_force[2]
    guide_yaw = (GUIDE_X-POST_X)*moving_force[1]
    fixed_yaw = (fixed_com[0]-POST_X)*fixed_force[1] - (fixed_com[1]-POST_Y)*fixed_force[0]
    rail_h = [h-ROW_SPAN/2, h+ROW_SPAN/2]
    sections = rail_h + [bk_h-0.010, bk_h+0.010, fixed_h-0.010, fixed_h+0.010, fixed_h]
    stations = sorted(set([0.0, h, brace_h, brace_h+.00001, *sections]))
    j, k = stations.index(h), stations.index(brace_h)
    unit = cantilever([brace_h], [1.0], stations)
    # A unit fore-aft brace reaction also applies axial compression/tension and a
    # moment at the eccentric upper pin. Use virtual work to obtain its projected
    # flexibility, including axial, biaxial bending and closed-square tube torsion.
    kz = BRACE_DZ/BRACE_DX
    arm_mx, arm_my, arm_mz = np.cross([-.008, -.0381, 0.], [1., 0., kz])
    zz = np.asarray(stations)
    c = np.minimum(zz, brace_h)
    rot = np.array([(zz*c-c*c/2)/(E*POST_I), c/(E*POST_I), (zz<=brace_h).astype(float)])
    ux, uy = np.array(unit)+arm_my*rot, -arm_mx*rot
    torsion_j = 0.003175*(0.0508-0.003175)**3
    gj = E/(2*(1+0.33))*torsion_j
    brace_flex = (ux[0,k] + arm_my*ux[1,k] - arm_mx*uy[1,k] +
                  kz**2*brace_h/(E*POST_A) + arm_mz**2*brace_h/gj)
    uz_free = (moving_force[2]*min(brace_h,bk_h) + fixed_force[2]*min(brace_h,fixed_h))/(2*E*POST_A)
    xdef, ydef, xslope, yslope, bare_xdef = [], [], [], [], []
    max_stress, brace_force = 0.0, 0.0
    rear_loads = []
    for side, pair in zip((-1, 1), trucks.reshape(2, 2, 3), strict=True):
        lx = [*(pair[:, 0] - side*guide_yaw/(2*RAIL_SPAN)), -nut_pitch/0.040, nut_pitch/0.040,
              -fixed_pitch/0.040, fixed_pitch/0.040,
              fixed_force[0]/2 - side*fixed_yaw/RAIL_SPAN]
        ly = [*pair[:, 1], 0, 0, fixed_roll/0.040, -fixed_roll/0.040, fixed_force[1]/2]
        dx, sx, mx = cantilever(sections, lx, stations)
        dy, sy, my = cantilever(sections, ly, stations)
        bare_xdef.append(dx[j])
        pin_def = dx[k] + arm_my*sx[k] - arm_mx*sy[k] + kz*uz_free
        rx = -pin_def/(1/BRACE_K + brace_flex)
        axial = abs(rx)*BRACE_LEN/abs(BRACE_DX)
        brace_force = max(axial, brace_force)
        rear_loads.append(np.array([-rx, 0, -rx*BRACE_DZ/BRACE_DX]))
        dx += rx*ux[0]
        sx += rx*ux[1]
        mx += rx*ux[2]
        dy += rx*uy[0]
        sy += rx*uy[1]
        my += rx*uy[2]
        post_axial = (abs(moving_force[2])+abs(fixed_force[2]))/2 + axial*BRACE_DZ/BRACE_LEN
        stress = post_axial/POST_A + (abs(mx)+abs(my))*(0.0508/2)/POST_I
        max_stress = max(max_stress, stress.max())
        xdef.append(dx[j])
        ydef.append(dy[j] + (GUIDE_X-POST_X)*rx*arm_mz*c[j]/gj)
        xslope.append(sx[j])
        yslope.append(sy[j])
    angles = np.array([-np.mean(yslope), np.mean(xslope), (xdef[0]-xdef[1])/RAIL_SPAN])
    guide_displacement = np.array([np.mean(xdef), np.mean(ydef), 0.0])
    tip_r = tip - [POST_X, POST_Y, guide_z]
    tip_deflection = guide_displacement + np.cross(angles, tip_r)
    # Single-shear sensitivity: take load at the brace mid-plane, first post-wall
    # reaction at half the 3.175 mm wall thickness. No friction/sleeve credit.
    pin_moment = brace_force*(0.0254/2+0.003175/2)
    return rear_loads, dict(post_stress_MPa=max_stress/1e6, brace_axial_N=brace_force,
                brace_pin_bending_MPa=32*pin_moment/(math.pi*.008**3)/1e6,
                post_translation_mm=np.linalg.norm(guide_displacement)*1000,
                post_tilt_mrad=np.linalg.norm(angles[:2])*1000, post_yaw_mrad=abs(angles[2])*1000,
                loose_braces_yaw_mrad=abs(bare_xdef[0]-bare_xdef[1])/RAIL_SPAN*1000,
                mast_only_tip_mm=np.linalg.norm(tip_deflection)*1000)


def bridge_screen(force, mass_centre, height, tip):
    """Two overhanging shelf rails on two cantilever crossbeams; rigid moment transfer at clips."""
    origin = np.array([0.205, 0.0, height])
    moment = np.cross(mass_centre-origin, force)
    x_eff = origin[0] - moment[1]/force[2]
    xx, yy = np.array([0.152, 0.258]), np.array([-0.230, -0.130])
    wx = np.array([xx[1]-x_eff, x_eff-xx[0]]) / np.diff(xx)[0]
    p = force[2]*wx
    l, span = -yy[1], yy[1]-yy[0]
    m = moment[0]/2  # two identical shelf rails share the roll couple
    wing_moments = p*l+m
    outer_row = -wing_moments/span
    crossings = np.column_stack((outer_row, p-outer_row))
    xspan = xx-0.1314
    cross_root = abs(xspan @ crossings)
    cross_ei = E*BRIDGE_I
    lo = np.minimum.outer(xspan, xspan)
    hi = np.maximum.outer(xspan, xspan)
    support_d = (lo**2*(3*hi-lo)/(6*cross_ei)) @ crossings
    support_slope = (support_d[:, 1]-support_d[:, 0])/span
    wing_slope_at_support = wing_moments*span/(3*cross_ei) + support_slope
    mount_d = (support_d[:, 1]+wing_slope_at_support*l+
               (p*l**3/3+m*l**2/2)/cross_ei)
    mount_slope = wing_slope_at_support + (p*l*l/2 + m*l)/cross_ei
    rotation = np.array([mount_slope.mean(), -(mount_d[1]-mount_d[0])/(xx[1]-xx[0]), 0.0])
    tip_delta = [0, 0, mount_d.mean()] + np.cross(rotation, tip-origin)
    maximum_moment = max(cross_root.max(), abs(wing_moments).max())
    # Two clips per crossbeam, two M6 bolt rows 21 mm apart. Double the ideal
    # single-bolt tension for local clip prying. This is a demand allowance, not a rating.
    clip_pull = 2*cross_root.max()/(2*0.021)
    # A strip at one bolt row carries the ideal (pre-prying) load from the near
    # tube cheek to its plate bolt. The heel-to-bolt eccentricity is 16-6.35 mm.
    clip_strip_stress = 6*(clip_pull/2)*0.00965 / (0.01905*0.00635**2)
    return dict(bridge_stress_MPa=maximum_moment*(0.0381/2)/BRIDGE_I/1e6,
                bridge_only_tip_mm=np.linalg.norm(tip_delta)*1000,
                crossing_N=abs(crossings).max(), crossbeam_clip_Nm=cross_root.max(),
                clip_bolt_tension_with_pry_N=clip_pull, clip_strip_MPa=clip_strip_stress/1e6)


def arm_clamps(force, com, height):
    # Toe contact centroids at x=160/250 and y=±96 mm. The heel contact is
    # nominally y=±118.25 and the bolts y=±105.5. Four equal stiffness contacts.
    xy = np.array([(x, y) for x in (-.045, .045) for y in (-.096, .096)])
    mx, my, mz = np.cross(com-[.205, 0, height], force)
    normal = force[2]/4 + mx*xy[:, 1]/sum(xy[:, 1]**2) - my*xy[:, 0]/sum(xy[:, 0]**2)
    shear = force[:2]/4 + mz*np.column_stack([-xy[:, 1], xy[:, 0]])/np.sum(xy**2)
    toe_needed = 1.5*(np.maximum(normal, 0) + np.linalg.norm(shear, axis=1)/.20)
    return dict(toe_clamp_min_bolt_preload_N=toe_needed.max()*.02225/.01275)


def feet_screen(force, com, fixed_force, fixed_com, rear_loads):
    total = force + fixed_force
    moment = np.cross(com-FOOT_CENTRE, force) + np.cross(fixed_com-FOOT_CENTRE, fixed_force)
    normal = FOOT_INVERSE @ [total[2], moment[0], moment[1]]
    shear = total[:2]/len(FEET) + moment[2]*np.column_stack(
        [-LOCAL_FEET[:, 1], LOCAL_FEET[:, 0]]) / np.sum(LOCAL_FEET**2)
    if not np.allclose(FOOT_MATRIX @ normal, [total[2], *moment[:2]]):
        raise ValueError("Deck contact group cannot balance moments")
    shear_max = np.linalg.norm(shear, axis=1).max()
    # In a second load path the diagonal force is delivered at each rear pin.
    # Resolve the remaining moment at the four upright shoe bolts and their deck contacts.
    main_xy = FEET[:4]
    main_c = np.r_[main_xy.mean(axis=0), DECK_Z]
    main_moment = np.cross(com-main_c, force) + np.cross(fixed_com-main_c, fixed_force)
    main_force = total.copy()
    for pin_y, rear in zip((-0.2681, -0.1681), rear_loads, strict=True):
        main_force -= rear
        main_moment -= np.cross(np.array([-0.100, pin_y, 0.155])-main_c, rear)
    local_xy = main_xy-main_c[:2]
    main_normal = (main_force[2]/4 + main_moment[0]*local_xy[:, 1]/sum(local_xy[:, 1]**2)
                   - main_moment[1]*local_xy[:, 0]/sum(local_xy[:, 0]**2))
    main_shear = main_force[:2]/4 + main_moment[2]*np.column_stack(
        [-local_xy[:, 1], local_xy[:, 0]])/np.sum(local_xy**2)
    shear_max = max(shear_max, np.linalg.norm(main_shear, axis=1).max(),
                    max(abs(f[0])/2 for f in rear_loads))
    # Rear angle toe must develop compressive contact beyond its bolt line.
    rear_pull = max(abs(f[2])*(1 + offset/0.012)/2 + abs(f[0])*0.025/0.040
                    for offset, f in zip((0.0281, 0.0299), rear_loads, strict=True))
    pry_tension = max(2*max(normal.max(), main_normal.max(), 0.0), rear_pull)
    # Smaller rear backer is 62×22 mm, two holes. Per-bolt tributary area
    # assumes full contact; half-contact doubles face pressure.
    tributary = 0.062*0.022/2 - math.pi*.0086**2/4
    return dict(deck_roll_Nm=abs(moment[0]), deck_pitch_Nm=abs(moment[1]),
                deck_yaw_Nm=abs(moment[2]), foot_uplift_N=max(normal.max(), 0.0),
                foot_compression_N=-normal.min(), foot_shear_N=shear_max,
                main_foot_uplift_N=max(0.0, main_normal.max()),
                rear_bolt_with_pry_N=rear_pull, foot_bolt_tension_with_pry_N=pry_tension,
                deck_hole_bearing_MPa=shear_max/(0.008*0.018)/1e6,
                backer_face_pressure_MPa=pry_tension/tributary/1e6)


def screw_screen(mass, az):
    # A solid 16 mm cylinder bounds screw inertia; allowance covers coupling and brake rotor.
    screw_j = 7850*math.pi*(0.016/2)**4*1.0/2
    rotating_j = screw_j + 480e-7 + 3e-5
    thrust = mass*(G+az) + 20.0  # assumed worst drag along travel (seals, chain, misalignment)
    torque = thrust*LEAD/(2*math.pi*0.80) + 0.06 + rotating_j*az*2*math.pi/LEAD
    return dict(thrust_with_drag_N=thrust, drive_Nm=torque, required_running_Nm=2*torque,
                static_backdrive_Nm=mass*G*LEAD/(2*math.pi))


def hardware_totals(rows):
    if not rows:
        raise ValueError("Expected lift components in CAD mass.csv")
    masses = [float(r["mass_kg"]) for r in rows]
    centres = [[float(r[f"c{axis}_mm"])/1000 for axis in "xyz"] for r in rows]
    return sum(masses), np.average(centres, weights=masses, axis=0)


def check_geometry():
    layout = json.loads((CAD / "geometry.json").read_text(encoding="utf-8-sig"))
    parts = {p["label"]: p for p in layout["parts"]}
    def centre(label):
        p = parts[label]
        return (np.array(p["min_mm"])+p["max_mm"])/2000
    # Load-path constants should fail visibly if someone edits the CAD but not this screen.
    checks = [(centre("rm1605_screw")[:2], [SCREW_X, POST_Y]),
              (centre("BK12_fixed")[2], BK_Z), (centre("upright_0")[:2], [POST_X, -0.230]),
              (centre("upright_1")[:2], [POST_X, -0.130]),
              (centre("guide_block_0_1")[2]-centre("guide_block_0_0")[2], ROW_SPAN),
              (centre("guide_block_1_0")[1]-centre("guide_block_0_0")[1], RAIL_SPAN),
              (centre("shelf_long_beam_0")[0], 0.152), (centre("shelf_long_beam_1")[0], 0.258),
              (parts["shelf_crossbeam_0"]["min_mm"][0]/1000, 0.1314)]
    # The foot bolts remain installed in both postures. Their head and nut envelopes
    # are centered on the drilling axes, so this comparison follows the solid assembly.
    bolts = [centre(name)[:2] for name in parts if name.startswith(("foot_M8_", "stay_deck_M8_"))]
    checks.append((sorted(map(tuple, bolts)), sorted(map(tuple, FEET))))
    for actual, expected in checks:
        if not np.allclose(actual, expected, atol=0.0001):
            raise ValueError(f"CAD and structural section geometry differ: {actual} vs {expected}")


def deck_ligaments():
    with (ROOT / "cad/out/deck_holes.csv").open(newline="") as stream:
        holes = list(csv.reader(stream))[1:]
    for xy in FEET*1000:
        nearest = min((math.dist(xy, (float(x), float(y))) - (8.6+float(d))/2, name)
                      for x, y, d, name in holes)
        print(f"Deck ({xy[0]:g},{xy[1]:g}) mm: {nearest[0]:.1f} mm to {nearest[1]} hole edge")


def main():
    check_geometry()
    analysis = json.loads((OUT / "analysis.json").read_text())
    cases = analysis["cases"]
    with (CAD / "mass.csv").open(newline="", encoding="utf-8-sig") as stream:
        hardware = list(csv.DictReader(stream))
    for group, mass in analysis["cad_mass_kg"].items():
        latest = sum(float(r["mass_kg"]) for r in hardware if r["group"] == group)
        if not math.isclose(latest, mass, abs_tol=1e-5):
            raise ValueError(f"Regenerate analysis.json for the current CAD. {group}: {latest} vs {mass} kg")
    fixed_mass, fixed_com = hardware_totals([r for r in hardware if r["group"] == "fixed"])
    # Only outboard material sits on the bridge. Blocks and the ball nut attach directly
    # to the carriage. Include the two crossbeams themselves as equivalent shelf loads.
    bridge_parts = ("shelf_", "crossing_", "cross_M6", "camera_", "head_camera_",
                    "arm_", "clamp_sleeve", "angle_M6")
    bridge_mass, bridge_com_low = hardware_totals([
        r for r in hardware if r["group"] == "moving" and r["label"].startswith(bridge_parts)])
    results = []
    # Resultant horizontal pseudo-acceleration rotates through 360 degrees; upward lift
    # acceleration acts only on the moving group. A horizontal stop is a fault envelope.
    scenarios = [("parked", 0, 0), ("base_stop", 0.50/G, 0),
                 ("operating", 0.10, 0.20), ("hard_stop", 0.30, 0.50)]
    for case in cases:
        moving_mass = case["supported_mass_kg"]
        com, tip = np.array(case["supported_com_m"]), np.array(case["tip_m"])
        height = case["height_mm"]/1000
        guide_z = height-0.008
        shelf_mass = bridge_mass + case["arm_mass_kg"] + case["payload_kg"]
        arm_load_mass = case["arm_mass_kg"] + case["payload_kg"]
        arm_load_com = (case["arm_mass_kg"]*np.array(case["arm_com_m"])+case["payload_kg"]*tip)/arm_load_mass
        shelf_com = (bridge_mass*(bridge_com_low+[0, 0, height-0.3]) +
                     case["arm_mass_kg"]*np.array(case["arm_com_m"]) +
                     case["payload_kg"]*tip)/shelf_mass
        for regime, lateral_g, lift_accel in scenarios:
            peaks = {}
            for angle in range(0, 360, 5) if lateral_g else [0]:
                a = math.radians(angle)
                acceleration = np.array([G*lateral_g*math.cos(a), G*lateral_g*math.sin(a), -G])
                body_force = fixed_mass*acceleration
                force = moving_mass*(acceleration - [0.0, 0.0, lift_accel])
                trucks, moment = guide_loads(force, com, guide_z)
                values = dict(block_N=np.max(np.linalg.norm(trucks[:, :2], axis=1)),
                              guide_roll_Nm=abs(moment[0]), guide_pitch_Nm=abs(moment[1]),
                              guide_yaw_Nm=abs(moment[2]))
                rear, post = post_screen(trucks, force, guide_z, tip, body_force, fixed_com)
                values.update(post)
                values.update(bridge_screen(force*shelf_mass/moving_mass, shelf_com, height, tip))
                values.update(arm_clamps(force*arm_load_mass/moving_mass, arm_load_com, height))
                values.update(feet_screen(force, com, body_force, fixed_com, rear))
                for field, value in values.items():
                    peaks[field] = max(value, peaks.get(field, -math.inf))
            peaks.update(screw_screen(moving_mass, lift_accel))
            results.append(dict(case=case["name"], payload_kg=case["payload_kg"],
                                height_mm=case["height_mm"], supported_kg=moving_mass,
                                regime=regime, **peaks))
    path = OUT / "structure.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=results[0])
        writer.writeheader()
        for row in results:
            writer.writerow({k: f"{v:.5g}" if isinstance(v, float) else v for k, v in row.items()})
    print(f"{len(cases)} poses, {len(results)} envelopes; {path.relative_to(ROOT)}")
    for regime, _, _ in scenarios:
        rows = [r for r in results if r["regime"] == regime]
        print(regime, {k: round(float(max(r[k] for r in rows)), 2) for k in
                       ("block_N", "brace_axial_N", "mast_only_tip_mm", "bridge_stress_MPa",
                        "foot_bolt_tension_with_pry_N", "required_running_Nm")})
    # Assumed root diameter and full-length span. Supported/supported and fixed/free sensitivities.
    root_mm, length_mm = 12.0, 1000.0
    base_rpm = 4.76e6*(root_mm/25.4)/(length_mm/25.4)**2
    print("80% critical rpm", {k: round(0.8*v*base_rpm) for k, v in
                              {"fixed-supported": 1.47, "supported-supported": 1.0,
                               "fixed-free": 0.36}.items()})
    pinned_euler = math.pi**2*200e9*math.pi*(root_mm/1000)**4/64/(length_mm/1000)**2
    print(f"Pinned Euler {pinned_euler:.0f} N; fixed-free {pinned_euler/4:.0f} N")
    deck_ligaments()


if __name__ == "__main__":
    main()
