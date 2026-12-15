"""Whole-robot raised-arm footprint comparison. Run from the project environment."""
import argparse
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, differential_evolution
import trimesh

from check_consumer_lift import Machine
from designs import P
from traction_check import Drive, Sweep, G, WHEEL_NAMES


ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "cad/out/consumer-lift"
DOC = ROOT / "docs/footprint"
SIGNS = np.array([[1, 1], [1, -1], [-1, 1], [-1, -1]])
ORIGIN = np.array(json.loads((CAD/"geometry.json").read_text())["arm_origin_mm"], dtype=float)
HEIGHT = 900
GRADE = np.radians(3)
Q_LEVEL = .5/G
Q_GRADE = (.5+G*np.sin(GRADE))/(G*np.cos(GRADE))


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def xyz(row):
    return np.array([float(row[k]) for k in ("cx_mm", "cy_mm", "cz_mm")])


def rotation(deg):
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg))
    return np.array([[c, -s], [s, c]])


def nexus_inset_mm():
    """Inward shift along each chassis coordinate at the four fixed pod flanges."""
    return (P.WHEEL_W - P.WHEEL_HUB_GRIP) / (2 * np.sqrt(2))


def nexus_wheel_center(pos):
    center = pos.copy()
    center[:2] -= np.sign(center[:2])*nexus_inset_mm()
    return center


def transform(case, label, point):
    ts = case["transforms_by_label"]
    if not ts:
        if case["id"] != "24x24":
            raise ValueError("Missing candidate transforms")
        return point.copy()
    t = ts[label]
    pivot = np.array(t["pivot_xy"])
    result = point + [t["dx"], t["dy"], t["dz"]]
    result[:2] += (rotation(t["yaw_deg"])-np.eye(2)) @ (point[:2]-pivot)
    return result


def removed_deck_mass(case):
    # All deck candidates retain the same four corner cuts.
    area_removed = P.LENGTH*P.WIDTH-case["length_mm"]*case["width_mm"]
    return area_removed * P.DECK_T * 680 / 1e9


def mounting_hardware(case):
    """Yield each additional installed piece with mass in kg and folded CG in mm."""
    shifts = case["transforms_by_label"]
    for i, pad in enumerate(case["pack_supports"]):
        mass = np.prod(pad["dimensions_mm"])*680/1e9
        yield f"pack_runner_{i}", mass, np.array([*pad["center_xy_mm"], 135.])
    for i, y in enumerate((-62., 62.)):
        center = [shifts["dock_keel"]["dx"]-227., y, 154.]
        yield f"rear_stop_extension_{i}", 26*6*28*2700/1e9, np.array(center)
    pack = transform(case, "battery", np.array([-156., 60., 135.]))
    yield "runner_and_extension_fixings", .020, pack
    if "stacked" in case["layout"]:
        tray = transform(case, "electronics_zone_left", np.array([5., 181., 202.]))
        tray[2] = 212.
        yield "upper_electronics_tray", 120*230*6*680/1e9, tray
        yield "upper_tray_supports", .060, tray - [0., 0., 40.]


def chain_delta():
    with np.load(CAD/"geometry.npz") as z:
        com = [trimesh.Trimesh(z[n+"__vertices"], z[n+"__faces"], process=False).center_mass
               for n in ("drag_chain", "drag_chain_high")]
    return com[1] - com[0]


def carried(case, ledger, adjustments, chain, folded_tip, nexus=False):
    """Height-adjusted non-articulated first moment (kg m), plus TCP-travelling mass."""
    nonarm_mass, moment = 0., np.zeros(3)
    wrist_mass = 0.
    deck_mass = None
    anchor = {r["label"]: r for r in ledger}
    # Symmetric corner clips stay the same at a fixed 45-degree wheel setback.
    # Remove the difference in blank areas at deck centre. The released drilled
    # deck supplies the remaining hole mass and small nonzero first moment.
    removed_kg = removed_deck_mass(case)
    for r in [*ledger, *adjustments]:
        if r["group"] == "dock":
            continue
        kg = float(r["mass_kg"])
        label = r.get("anchor", r["label"])
        pos = xyz(r)
        if label == "arm_end":
            wrist_mass += kg
            moment += kg*(pos/1000-folded_tip)
            continue
        pos = transform(case, label, pos)
        if nexus and r["label"] in {"wheel_0", "wheel_1", "wheel_2", "wheel_3"}:
            pos = nexus_wheel_center(pos)
        if anchor[label]["group"] == "moving":
            pos[2] += HEIGHT-ORIGIN[2]
        if label == "drag_chain":
            pos += chain
        nonarm_mass += kg
        moment += kg*pos/1000
        if r["label"] == "deck":
            deck_mass = kg - removed_kg
    nonarm_mass -= removed_kg
    moment[2] -= removed_kg*(P.DECK_TOP-P.DECK_T/2)/1000
    return nonarm_mass, moment, wrist_mass, deck_mass


def installed_loads(ledger, height, chain_displacement):
    """The current ledger is already in compact coordinates, including its mounts."""
    mass, moment = 0., np.zeros(3)
    for r in ledger:
        if r["group"] == "arm":
            continue  # The registered camera, bracket and arm are all in InstalledArm.
        pos = xyz(r)
        if r["group"] == "moving":
            pos[2] += height-ORIGIN[2]
        if r["anchor"] == "drag_chain":
            pos += chain_displacement
        kg = float(r["mass_kg"])
        mass += kg
        moment += kg*pos/1000
    deck = next(float(r["mass_kg"]) for r in ledger if r["label"] == "deck")
    return mass, moment, 0., deck


def search(machine, wrist_mass):
    zero = np.zeros(6)
    _, folded = machine.pose(zero, ORIGIN[2])
    machine.pose(zero, HEIGHT)
    j1 = machine.data.xanchor[machine.joints[0].id].copy()
    j2 = machine.data.xanchor[machine.joints[1].id].copy()
    stationary = machine.model.body_mass[machine.base] * (machine.data.xipos[machine.base]-j1)
    bounds = machine.limits[1:]

    def maximize(fn, seed):
        opt = differential_evolution(lambda v: -fn(*machine.pose([0, *v], HEIGHT)),
                                     bounds, seed=seed, tol=1.e-9, polish=True)
        if not opt.success:
            raise RuntimeError(opt.message)
        return np.r_[0., opt.x]

    radius = lambda a,t: np.linalg.norm(t[:2]-j1[:2])
    full = maximize(radius, 933)
    second = maximize(radius, 161)
    if abs(radius(*machine.pose(full, HEIGHT))-radius(*machine.pose(second, HEIGHT))) > 1e-5:
        raise ValueError("Horizontal reach searches disagree")
    # TCP roll is free for this reach objective. Take the neutral roll of the
    # 25 g camera, then seek greater overturning moments separately below.
    full[5] = 0.
    poses = {"full_reach": full, "released_reach": np.r_[0., bounds[:2, 0], 0., 0., 0.]}
    for tag, slope in (("max_moment", 0.), ("max_moment_level_stop", Q_LEVEL),
                       ("max_moment_grade_stop", Q_GRADE)):
        def exposure(a, t):
            moment = machine.arm_mass*(a-j1) + (1.5+wrist_mass)*(t-j1) - stationary
            return np.linalg.norm(moment[:2])+slope*moment[2]
        poses[tag] = maximize(exposure, 728)
    data = {}
    for tag, q in poses.items():
        a, t = machine.pose(q, HEIGHT)
        data[tag] = dict(q_deg=np.degrees(q), tip_from_mount_mm=t*1000-[*ORIGIN[:2], HEIGHT],
                         tip_radius_j1_mm=1000*radius(a, t), tip_radius_j2_mm=1000*np.linalg.norm(t[:2]-j2[:2]),
                         arm_cg_from_mount_mm=a*1000-[*ORIGIN[:2], HEIGHT])
    return poses, data, folded


def orbit(machine, q, payload, case, loads):
    fixed_mass, moment, wrist, _deck = loads
    mount_shift = (transform(case, "shelf_plate", ORIGIN)-ORIGIN)/1000
    effective_load = payload+wrist
    mass = fixed_mass+machine.arm_mass+effective_load

    def center(yaw):
        arm, tip = machine.pose([yaw, *q[1:]], HEIGHT)
        return (moment + machine.arm_mass*(arm+mount_shift) + effective_load*(tip+mount_shift))/mass

    a, b = center(0), center(np.pi)
    center_xy = (a[:2]+b[:2])/2
    radial = a[:2]-center_xy
    # Check the exact yaw-circle assumption against a third FK pose.
    probe = center(np.pi/2)
    np.testing.assert_allclose(probe, [*(center_xy+rotation(90)@radial), a[2]], atol=1.e-9)
    return mass, center_xy, radial, a[2]


def contact_geometry(wheels, circle, bias_fraction=0.):
    mass, center, radial, height = circle
    radius = np.linalg.norm(radial)
    perimeter = wheels[[0, 2, 3, 1]]
    edges = np.roll(perimeter, -1, axis=0)-perimeter
    normals = np.column_stack((-edges[:, 1], edges[:, 0]))/np.linalg.norm(edges, axis=1)[:, None]
    # Min over all arm headings of perpendicular distance to each side.
    gap = np.min(np.sum((center-perimeter)*normals, axis=1)-radius)
    support = np.vstack((np.ones(4), wheels.T))
    affine = np.linalg.pinv(support)
    saddle = np.linalg.svd(support)[2][-1]
    # Express the preload amplitude as a fraction of total weight per most
    # affected corner; its signs and other coefficients preserve equilibrium.
    saddle /= np.max(abs(saddle))
    nominal = affine @ [1., *center]
    rate = np.linalg.norm(affine[:, 1:], axis=1)
    rest = nominal - radius*rate - bias_fraction*abs(saddle)
    unload = np.min(rest/(rate*height))*G
    angle = np.arctan2(radial[1], radial[0])
    weakest = (rest-Q_LEVEL*height*rate).argmin()
    direction = -affine[weakest, 1:] / rate[weakest]
    phi = np.arctan2(direction[1], direction[0])
    witness_cg = np.r_[center+radius*direction, height]
    least = lambda q: float(np.min(rest-q*height*rate))
    return dict(static_edge_mm=1000*gap, tip_level_m_s2=G*gap/height,
                tip_deg=np.degrees(np.arctan2(gap, height)), first_unload_m_s2=max(0., unload),
                signed_first_unload_m_s2=unload,
                rest_lightest_N=max(0., least(0.))*mass*G,
                parked_3deg_lightest_N=max(0., least(np.tan(GRADE)))*mass*G*np.cos(GRADE),
                parked_3deg_edge_mm=1000*(gap-np.tan(GRADE)*height),
                level_stop_edge_mm=1000*(gap-Q_LEVEL*height),
                level_stop_lightest_N=max(0., least(Q_LEVEL))*mass*G,
                grade_stop_lightest_N=max(0., least(Q_GRADE))*mass*G*np.cos(GRADE),
                grade_stop_edge_mm=1000*(gap-Q_GRADE*height),
                hard_stop_0_30g_edge_mm=1000*(gap-.30*height),
                witness_level_wheel=WHEEL_NAMES[weakest], witness_j1_deg=(np.degrees(phi-angle)+180)%360-180,
                witness_cg_mm=witness_cg*1000)


def grip(wheels, circle):
    mass, center, radial, height = circle
    drive = Drive(wheels, P.WHEEL_D/2000)
    result = {}
    for grade in (0., 3.):
        gn = G*np.cos(np.radians(grade))
        hill = G*np.sin(np.radians(grade))
        def sample(yaw, headings):
            cg = np.r_[center+rotation(yaw)@radial, height]
            sweep = Sweep(drive, mass, cg, headings)
            cap = gn*sweep.capacity(.30, gn, 3.)-hill
            i = cap.argmin()
            return cap[i], yaw % 360, headings[i] % 360
        cap, yaw, heading = min(sample(a, np.arange(0., 360., 2.)) for a in np.arange(0., 360., 3.))
        fine = np.arange(heading-4, heading+4.01, .25)
        cap, yaw, heading = min(sample(a, fine) for a in np.arange(yaw-5, yaw+5.01, .25))
        result[f"{grade:g}deg"] = dict(accel_m_s2=cap, j1_deg=(yaw+180)%360-180,
                                       force_deg=(heading+180)%360-180, margin_to_0_5=cap-.5)
    return result


def summary(circle, wheels, row_shift, want_grip):
    mass, center, radial, height = circle
    nominal = contact_geometry(wheels, circle)
    # Enumerate every independent inboard/outboard row choice, assuming a
    # horizontal floor, identical vertical springs and a rigid deck.
    phases = [contact_geometry(wheels+SIGNS*np.array(signs)[:,None]*row_shift, circle, .02)
              for signs in itertools.product((-1., 1.), repeat=4)]
    keys = ("static_edge_mm", "rest_lightest_N", "level_stop_lightest_N",
            "first_unload_m_s2", "grade_stop_edge_mm", "hard_stop_0_30g_edge_mm")
    result = dict(mass_kg=mass, cg_circle_centre_mm=1000*center,
                  cg_circle_radius_mm=1000*np.linalg.norm(radial), cg_height_mm=1000*height,
                  nominal=nominal, roller_rows_and_preload={k:min(s[k] for s in phases) for k in keys})
    if want_grip:
        # With rectangular contacts the rates have identical magnitudes at all
        # four corners. The worst nominal wheel is the same parked and stopping.
        yaw = nominal["witness_j1_deg"]
        parked_cg = center+rotation(yaw)@radial
        shares = Drive(wheels, P.WHEEL_D/2000).wheel_shares(parked_cg[None,:])[0]
        np.testing.assert_allclose(shares@wheels, parked_cg, atol=1e-10)
        np.testing.assert_allclose(shares.sum(), 1., atol=1e-10)
        np.testing.assert_allclose(min(shares)*mass*G, nominal["rest_lightest_N"], atol=1e-7)
        result["parked_scale_witness"] = dict(j1_deg=yaw, cg_xy_mm=1000*parked_cg,
            loads_N=dict(zip(WHEEL_NAMES, shares*mass*G)), readings_kg=dict(zip(WHEEL_NAMES, shares*mass)))
        result["grip"] = grip(wheels, circle)
        triangles = {}
        for name in WHEEL_NAMES:
            triangle = Drive(wheels, P.WHEEL_D/2000, missing=name)
            edge = np.sum((center-triangle.corners)*triangle.inward, axis=1)-np.linalg.norm(radial)
            triangles[name] = 1000*min(edge)
        result["parked_edge_with_one_missing_mm"] = triangles
    return result


def serial(v):
    if isinstance(v, dict): return {k:serial(x) for k,x in v.items()}
    if isinstance(v, (list, tuple, np.ndarray)): return [serial(x) for x in v]
    if isinstance(v, (float, np.floating)): return round(float(v), 7)
    return v


def study(release_only, current=False, nexus_comparison=False):
    ledger = rows(CAD/"mass.csv")
    blank = dict(id="24x24", length_mm=P.LENGTH, width_mm=P.WIDTH, transforms_by_label={})
    if release_only:
        cases = [blank]
    else:
        fit = json.loads((DOC/"fit.json").read_text(encoding="utf-8-sig"))
        cases = [*fit["candidates"], fit["serviced_reference"]]
        if current:
            cases = [next(c for c in cases if c["id"] == "24x22")]
    adjustments = [] if release_only else rows(DOC/"mass-adjustments.csv")
    wrist = sum(float(r["mass_kg"]) for r in adjustments if r["anchor"] == "arm_end")
    if current:
        from footprint_camera_mass import InstalledArm
        selected = rows(DOC/"mass-24x22.csv")
        weights = {r["label"]:float(r["mass_kg"]) for r in selected}
        machine = InstalledArm(ORIGIN, weights["dm_wrist_camera"], weights["wrist_bracket_tail"])
        wrist = 0.  # Both accessory masses already travel with end_link.
    else:
        machine = Machine(ORIGIN)
    poses, pose_data, folded = search(machine, wrist)
    delta = chain_delta()
    row_shift = json.loads((DOC/"roller.json").read_text())["max_single_chassis_axis_shift_mm"]/1000
    # The historical sweeps registered the inner roller-envelope face at the
    # adapter. The two narrower hub faces actually clamp around the wheel midplane.
    wheel_setback = (P.WHEEL_W/2 + P.WHEEL_D/2) / np.sqrt(2)
    if current or nexus_comparison:
        wheel_setback += nexus_inset_mm()
    out = dict(poses=pose_data, arm_kg=machine.arm_mass, wrist_correction_kg=wrist, payload_stress_kg=1.5,
               height_mm=HEIGHT, roller_row_xy_mm=1000*row_shift, chain_delta_mm=delta, cases={})
    if current or nexus_comparison:
        out["wheel_datum"] = dict(mounting="Nexus 14085 hub clamped to the existing adapter flange",
                                  grip_mm=P.WHEEL_HUB_GRIP, roller_envelope_mm=P.WHEEL_W,
                                  inward_shift_along_axle_mm=(P.WHEEL_W-P.WHEEL_HUB_GRIP)/2,
                                  inward_shift_per_chassis_axis_mm=nexus_inset_mm(),
                                  contact_to_deck_edge_mm=wheel_setback)
    if nexus_comparison:
        out["configuration"] = "Original layout comparison replayed with the Nexus hub mounting geometry, moving shelf overview and reference wrist mass locations."
    for case in cases:
        loads = installed_loads(selected, HEIGHT, delta) if current else carried(case, ledger, adjustments, delta, folded, nexus_comparison)
        halfspan = np.array([case["length_mm"], case["width_mm"]])/2000-wheel_setback/1000
        wheels = halfspan*SIGNS
        if current:
            installed_centers = {r["label"]: xyz(r)[:2] for r in selected if r["label"].startswith("wheel_")}
            ledger_xy = [installed_centers[f"wheel_{index}"] for index in (0, 3, 1, 2)]
            np.testing.assert_allclose(ledger_xy, 1000*wheels, atol=.001, rtol=0)
        common = orbit(machine, poses["full_reach"], 1.5, case, loads)
        records = {"full_reach":summary(common, wheels, row_shift, True)}
        fitted = records["full_reach"]
        if case.get("pack_supports") and not current:
            # Differential mounting hardware for a new deck. Keep the original
            # ledger case above so changes due to moving components are traceable.
            extras = list(mounting_hardware(case))
            kg = sum(m for _, m, _ in extras)
            first_moment = sum(m*p/1000 for _, m, p in extras)
            trial = (loads[0]+kg, loads[1]+first_moment, *loads[2:])
            with_hardware = orbit(machine, poses["full_reach"], 1.5, case, trial)
            guide_pos = transform(case, "upright_0", np.array([90., -180., 630.]))/1000
            heavy_trial = (trial[0]+2.6, trial[1]+2.6*guide_pos, *trial[2:])
            heavy_circle = orbit(machine, poses["full_reach"], 1.5, case, heavy_trial)
            records["with_candidate_mounting_hardware"] = dict(
                added_mass_kg=kg, added_cg_mm=1000*first_moment/kg,
                with_heavier_guides_min_parked_N=summary(heavy_circle, wheels, row_shift, False)
                ["roller_rows_and_preload"]["rest_lightest_N"],
                **summary(with_hardware, wheels, row_shift, True))
            loads = trial
            fitted = records["with_candidate_mounting_hardware"]
        # Every other pose, sensitivity, and force threshold uses the fitted
        # chassis, including the runners, stop extensions and tray where fitted.
        cg = lambda tag, payload: orbit(machine, poses[tag], payload, case, loads)
        for tag in ("max_moment", "max_moment_level_stop", "max_moment_grade_stop"):
            records[tag] = summary(cg(tag, 1.5), wheels, row_shift, False)
        records["working_0_5kg"] = summary(cg("full_reach", .5), wheels, row_shift, True)
        # Initial pickup, stationary chassis. Apply a little extra downward force
        # at the TCP without assigning that acceleration to the chassis.
        pickup = {}
        for vertical_accel in (0., .5, 1.):
            equivalent = 1.5 * (1 + vertical_accel/G)
            reactions = contact_geometry(wheels, cg("full_reach", equivalent))
            pickup[f"{vertical_accel:g}"] = dict(lightest_N=reactions["rest_lightest_N"],
                                                  edge_margin_mm=reactions["static_edge_mm"])
        records["payload_only_upward_accel_m_s2"] = pickup
        stress = fitted
        z_tcp = (HEIGHT+pose_data["full_reach"]["tip_from_mount_mm"][2])/1000
        moment_scale = stress["mass_kg"] * stress["cg_height_mm"]/1000/z_tcp
        records["horizontal_force_at_TCP_N"] = {
            "first_unload_nominal": moment_scale * stress["nominal"]["first_unload_m_s2"],
            "tip_nominal": moment_scale * stress["nominal"]["tip_level_m_s2"],
        }
        # Bound the commercially supplied guide kit's uncertain mass in the mast.
        mast_pos = transform(case, "upright_0", np.array([90.,-180.,630.]))/1000
        heavy = (loads[0]+2.6, loads[1]+2.6*mast_pos, *loads[2:])
        records["extra_2_6kg_guide_kit"] = summary(orbit(machine, poses["full_reach"], 1.5, case, heavy),
                                                   wheels, row_shift, False)
        if adjustments:
            supply = next(r for r in adjustments if r["label"] == "arm_dc_supply_allowance")
            bay = transform(case, supply["anchor"], xyz(supply))/1000
            # Shift just the explicitly provisional converter in the finished bay.
            for installed in (0., 1.6):
                delta_kg = installed - float(supply["mass_kg"])
                trial = (loads[0]+delta_kg, loads[1]+delta_kg*bay, *loads[2:])
                records[f"arm_supply_{installed:g}kg"] = summary(
                    orbit(machine, poses["full_reach"], 1.5, case, trial), wheels, row_shift, False)
            # The wheel supply and energy sink have no selected mobile parts.
            # Use an additional front-bay kilogram without displacing the arm supply.
            wheel_supply = (loads[0]+1., loads[1]+bay, *loads[2:])
            records["extra_1kg_wheel_supply"] = summary(
                orbit(machine, poses["full_reach"], 1.5, case, wheel_supply), wheels, row_shift, False)
        records["deck_kg"] = loads[3]
        records["wheel_halfspans_mm"] = 1000*halfspan
        records["dimensions_mm"] = [case["length_mm"], case["width_mm"]]
        # Frozen mass and geometry except support abscissae. Each value is a
        # zero-margin equality; physical wheel span + two outer allowances.
        mass, ctr, radial, h = cg("full_reach", 1.5)
        r = np.linalg.norm(radial)
        frozen = {}
        for tag,q in (("parked",0.),("level_stop",Q_LEVEL),("grade_stop",Q_GRADE)):
            def preload_headroom(side_mm):
                span = side_mm/2000-wheel_setback/1000
                options = (SIGNS*(span + np.array(signs)[:,None]*row_shift)
                           for signs in itertools.product((-1.,1.), repeat=4))
                return min(contact_geometry(w, (mass,ctr,radial,h), .02)["signed_first_unload_m_s2"]
                           for w in options) - G*q
            frozen[tag] = dict(ideal_tip_square_mm=2*(np.max(abs(ctr))+r+h*q)*1000+2*wheel_setback,
                               first_unload_square_mm=2*(sum(abs(ctr))+np.sqrt(2)*(r+h*q))*1000+2*wheel_setback,
                               first_unload_square_rows_and_preload_mm=brentq(preload_headroom, 250., 1200.))
        records["fixed_mass_square_thresholds"] = frozen
        out["cases"][case["id"]] = records
    if current:
        out["configuration"] = "Fixed upper overview, registered Gemini 305 wrist camera and printed mount. Empty gripper in reference stow; raised full-reach case carries the specified surrogate."
        out["wrist_at_camera_and_mount_kg"] = machine.camera_weights
        low_mass, low_moment, _, _ = installed_loads(selected, ORIGIN[2], np.zeros(3))
        mount_shift = (transform(case, "seeed_base_plate", ORIGIN)-ORIGIN)/1000
        def lowered(q):
            arm, tip = machine.pose(np.radians(q), ORIGIN[2])
            mass = low_mass+machine.arm_mass
            cg = (low_moment+machine.arm_mass*(arm+mount_shift))/mass
            scales = np.linalg.pinv(np.vstack((np.ones(4), wheels.T))) @ [1., *cg[:2]]
            proxy = np.array([machine.data.xipos[machine.reference_camera], tip])
            registered = machine.camera_world_m()
            return dict(q_deg=q, height_mm=ORIGIN[2], mass_kg=mass, cg_mm=cg*1000,
                        level_wheel_loads_N=dict(zip(WHEEL_NAMES, scales*mass*G)),
                        camera_and_mount_mm=1000*(registered+mount_shift),
                        proxy_and_tcp_mm=1000*(proxy+mount_shift),
                        wrist_relocation_cg_change_mm=1000*(machine.camera_weights @ (registered-proxy))/mass,
                        gravity=machine.gravity_comparison(np.radians(q), ORIGIN[2], 0.))
        out["zero_joint_reference"] = lowered([0.]*6)
        transport = json.loads((DOC/"motion.json").read_text())["poses"]["transport"]
        if transport["h_mm"] != ORIGIN[2]:
            raise ValueError("Travel pose requires a new lift-height distribution.")
        out["travel_park"] = lowered(transport["q_deg"])
        out["full_reach_gravity_1_5kg"] = machine.gravity_comparison(poses["full_reach"], HEIGHT, 1.5)
    return serial(out)


def headlines(report, original, current, nexus):
    """One row per mass/geometry variant; as-fitted rows include their own mounts."""
    variants = [("24x24", "released CAD masses and positions", original["cases"]["24x24"]["full_reach"])]
    for name, record in report["cases"].items():
        variants.append((name, "corrected common ledger", record["full_reach"]))
        if "with_candidate_mounting_hardware" in record:
            variants.append((name, "as fitted", record["with_candidate_mounting_hardware"]))
    archive = [(name, basis, "historical roller-envelope face", data) for name, basis, data in variants]
    corrected = []
    for name, record in nexus["cases"].items():
        fitted = record.get("with_candidate_mounting_hardware", record["full_reach"])
        corrected.append((name, "reference camera as fitted", "Nexus hub grip", fitted))
    corrected.append(("24x22", "selected fixed overview and registered wrist", "Nexus hub grip", current["cases"]["24x22"]["full_reach"]))
    for name, basis, datum, data in [*archive, *corrected]:
        nom, adverse = data["nominal"], data["roller_rows_and_preload"]
        grip_data = data["grip"]
        scale = data["parked_scale_witness"]
        yield dict(layout=name, basis=basis, wheel_datum=datum, loaded_kg=data["mass_kg"], z_cg_mm=data["cg_height_mm"],
                   static_edge_mm=nom["static_edge_mm"], tip_deg=nom["tip_deg"], tip_level_m_s2=nom["tip_level_m_s2"],
                   rest_min_N=nom["rest_lightest_N"], adverse_rest_min_N=adverse["rest_lightest_N"],
                   first_unload_m_s2=nom["first_unload_m_s2"], adverse_first_unload_m_s2=adverse["first_unload_m_s2"],
                   stop_0_5_level_min_N=nom["level_stop_lightest_N"], adverse_stop_0_5_level_min_N=adverse["level_stop_lightest_N"],
                   parked_3deg_min_N=nom["parked_3deg_lightest_N"], stop_0_5_3deg_edge_mm=nom["grade_stop_edge_mm"],
                   brake_level_m_s2=grip_data["0deg"]["accel_m_s2"], brake_3deg_m_s2=grip_data["3deg"]["accel_m_s2"],
                   parked_j1_deg=scale["j1_deg"], **{f"parked_{n}_N":v for n,v in scale["loads_N"].items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    variant = parser.add_mutually_exclusive_group()
    variant.add_argument("--release-only", action="store_true", help="use released CAD masses in the existing footprint")
    variant.add_argument("--current", action="store_true", help="evaluate the selected camera-equipped chassis from mass-24x22.csv")
    variant.add_argument("--nexus-comparison", action="store_true", help="replay the reference camera layouts at the Nexus hub mounting datum")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    name = "balance.json"
    if args.current:
        name = "balance-24x22.json"
    elif args.nexus_comparison:
        name = "balance-nexus.json"
    elif args.release_only:
        name = "balance-released.json"
    out = args.out or DOC/name
    report = study(args.release_only, args.current, args.nexus_comparison)
    out.write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")
    sources = [DOC/filename for filename in ("balance.json", "balance-released.json", "balance-24x22.json", "balance-nexus.json")]
    if args.out is None and all(path.is_file() for path in sources):
        comparison, archive, current, nexus = (json.loads(path.read_text()) for path in sources)
        lines = list(headlines(comparison, archive, current, nexus))
        with (DOC/"balance-headlines.csv").open("w", newline="", encoding="utf-8") as dest:
            writer = csv.DictWriter(dest, fieldnames=list(lines[0]))
            writer.writeheader()
            writer.writerows(lines)
    print(out)
