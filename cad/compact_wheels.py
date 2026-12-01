"""Seat the 14085 hub on the selected adapter, and check its nominal contact midplane."""
import math
from copy import deepcopy
import numpy as np
from build123d import CenterOf, GeomType, Pos, Rot

import params as P
import parts as K


def axial_span(shape, radius, center, axis):
    """Read the two end-station coordinates of a round cylindrical face from STEP."""
    positions = []
    for face in shape.faces():
        if face.geom_type == GeomType.CYLINDER and abs(face.radius - radius) < .001:
            if abs(np.dot(tuple(face.axis_of_rotation.direction), axis)) > .99999:
                positions.extend((np.asarray(tuple(v)) - center) @ axis for v in face.vertices())
    if not positions:
        raise ValueError(f"No axial cylinder of radius {radius:g} mm on {shape.label}")
    return np.array([min(positions), max(positions)])


def bolt_centers(shape, diameter, center, axis):
    offsets = []
    for face in shape.faces():
        if face.geom_type == GeomType.CYLINDER and abs(2*face.radius - diameter) < .001:
            bore = face.axis_of_rotation
            if abs(np.dot(tuple(bore.direction), axis)) > .99999:
                offset = np.asarray(tuple(bore.position)) - center
                offsets.append(offset - (offset @ axis)*axis)
    return np.asarray(offsets)


def datums(parts, i):
    bearing = parts[f"bearing_{i}"]
    center = np.array(tuple(bearing.center(CenterOf.MASS)))
    outer = next(f for f in bearing.faces() if f.geom_type == GeomType.CYLINDER and abs(2*f.radius - P.BRG_OD) < .001)
    axis = np.array(tuple(outer.axis_of_rotation.direction))
    if np.dot(center, axis) < 0:
        axis = -axis
    if not np.allclose(np.abs(axis), [2**-.5, 2**-.5, 0], atol=.00001):
        raise ValueError(f"Unexpected pod axle direction on {bearing.label}")
    ends = axial_span(bearing, P.BRG_OD/2, center, axis)
    flange = axial_span(parts[f"hub_adapter_{i}"], K.HUB_FLANGE_OD/2, center, axis)
    seat = flange[1]
    if not np.allclose(ends, [-P.BRG_W/2, P.BRG_W/2], atol=.001) or abs(seat - (P.HUB_FLANGE_X-P.BRG_W/2)) > .001:
        raise ValueError(f"Delivered bearing and adapter do not have the expected axial stack at wheel {i}")
    return center, axis, seat


def wheel_solid():
    # Local X = 0 at the adapter mating face. A continuous annulus conservatively
    # encloses both rotating roller rows; the plates carry the narrower 28 mm grip.
    grip = P.WHEEL_HUB_GRIP
    overhang = (P.WHEEL_W - grip) / 2
    roller_diameter = 19.
    rim = K.cyl_x(P.WHEEL_D, P.WHEEL_W, -overhang) - K.cyl_x(
        P.WHEEL_D - 2*roller_diameter, P.WHEEL_W + 2, -overhang - 1)
    wheel = rim + K.cyl_x(128, 5, 0) + K.cyl_x(128, 5, grip - 5) + K.cyl_x(70, grip, 0)
    wheel -= K.cyl_x(P.HUB_BORE, grip + 2, -1)
    for y, z in K.ring(P.HUB_N, P.HUB_BC, 30):
        wheel -= Pos(0, y, z) * K.cyl_x(5.2, grip + 2, -1)
    if len(wheel.solids()) != 1 or not wheel.is_valid:
        raise ValueError("Invalid connected wheel envelope")
    return wheel


def install(parts):
    result = parts.copy()
    wheel = wheel_solid()
    for i in range(4):
        center, axis, seat = datums(parts, i)
        yaw = math.degrees(math.atan2(axis[1], axis[0]))
        name = f"wheel_{i}"
        # Independent STEP products retain their individual wheel labels on reimport.
        placed = Pos(*(center + seat*axis)) * Rot(0, 0, yaw) * deepcopy(wheel)
        placed.label, placed.color = name, parts[name].color
        result[name] = placed
    return result


def check(parts):
    report = {}
    boxes = {n: (np.asarray(tuple(b.min)), np.asarray(tuple(b.max)))
             for n, shape in parts.items() for b in [shape.bounding_box()]}
    for i in range(4):
        name = f"wheel_{i}"
        wheel = parts[name]
        center, axis, seat = datums(parts, i)
        hub = axial_span(wheel, P.HUB_BORE/2, center, axis)
        tread = axial_span(wheel, P.WHEEL_D/2, center, axis)
        centerline = tread.mean()
        # The cylindrical spigot pilots the bore. Six 5.2 mm clearance bores must pass through the full grip.
        through = bolt_centers(wheel, 5.2, center, axis)
        inserts = bolt_centers(parts[f"hub_adapter_{i}"], P.INSERT_M5, center, axis)
        if (len(through) != P.HUB_N or len(inserts) != P.HUB_N
                or not np.allclose(axial_span(wheel, 2.6, center, axis), hub, atol=.001)
                or not np.allclose(np.linalg.norm(through, axis=1), P.HUB_BC/2, atol=.001)):
            raise ValueError(f"Incorrect wheel bolt circle bores on {name}")
        axis_error = max(np.linalg.norm(inserts - point, axis=1).min() for point in through)
        if axis_error > .001:
            raise ValueError(f"Wheel mounting holes miss the six adapter inserts on {name}")
        if not np.allclose(hub, [seat, seat+P.WHEEL_HUB_GRIP], atol=.001) or not np.allclose(
                [tread[1]-tread[0], centerline], [P.WHEEL_W, hub.mean()], atol=.001):
            raise ValueError(f"Wheel or tread is incorrectly seated on {name}")
        mid = center + centerline*axis
        if not np.allclose(tuple(wheel.center(CenterOf.MASS)), mid, atol=.001):
            raise ValueError(f"Wheel geometry is asymmetric around the nominal contact centre on {name}")
        lo, hi = boxes[name]
        if abs(lo[2]) > .001:
            raise ValueError(f"The lower tread envelope on {name} misses the floor datum")
        for other, (a, b) in boxes.items():
            if other == name or np.any(np.minimum(hi, b) - np.maximum(lo, a) <= .001):
                continue
            common = wheel.intersect(parts[other])
            if common and sum(item.volume for item in common) > .01:
                raise ValueError(f"Wheel envelope intersects {other} at wheel {i}")
        report[name] = dict(bearing_center_xyz_mm=center.round(6).tolist(), outward_axis=axis.round(9).tolist(),
                            adapter_seat_from_bearing_center_mm=round(float(seat), 6),
                            hub_faces_from_bearing_center_mm=hub.round(6).tolist(),
                            roller_faces_from_bearing_center_mm=tread.round(6).tolist(),
                            wheel_midplane_from_bearing_center_mm=round(float(centerline), 6),
                            nominal_contact_xy_mm=mid[:2].round(6).tolist(),
                            wheel_envelope_bounds_xyz_mm=[lo.round(6).tolist(), hi.round(6).tolist()],
                            registered_clearance_bores=len(through), max_bore_to_insert_axis_error_mm=round(float(axis_error), 6),
                            unexpected_component_intersections=0)
    return report
