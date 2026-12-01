"""Mass allocations for the registered wrist and the fixed overview camera on the selected chassis."""
import math

import numpy as np
from build123d import CenterOf
from check_consumer_lift import Machine
import compact_camera as camera
from wrist_camera import camera_meshes_mm


XYZ = ("cx_mm", "cy_mm", "cz_mm")


def wrist_centers():
    """Geometric centers in the DM end_link frame, millimetres."""
    meshes = camera_meshes_mm()
    result = []
    for role in ("board", "bracket"):
        mesh = meshes[f"wrist_camera_{role}"]
        mesh.merge_vertices()
        if not mesh.is_volume:
            raise ValueError(f"Invalid signed volume for wrist {role}")
        result.append(mesh.center_mass)
    return np.array(result)


class InstalledArm(Machine):
    """Apply two measured-position estimates to the arm moment at every FK pose."""
    def __init__(self, origin, board_mass, bracket_mass):
        super().__init__(origin)
        self.reference_mass = self.arm_mass
        self.reference_camera = self.model.body("dm_wrist_camera").id
        self.reference_camera_mass = self.model.body_mass[self.reference_camera]
        self.camera_weights = np.array([board_mass, bracket_mass])
        self.camera_local_m = wrist_centers()/1000
        self.arm_mass += self.camera_weights.sum() - self.reference_camera_mass

    def camera_world_m(self):
        return self.data.xpos[self.tip] + self.camera_local_m @ self.data.xmat[self.tip].reshape(3, 3).T

    def pose(self, q, h):
        original_cg, tip = super().pose(q, h)
        moment = (self.reference_mass*original_cg
                  - self.reference_camera_mass*self.data.xipos[self.reference_camera]
                  + self.camera_weights @ self.camera_world_m())
        return moment/self.arm_mass, tip


    def gravity_comparison(self, q, height, payload):
        """Static joint demands from the potential-energy gradient (N m)."""
        def energies(angles):
            installed, tip = self.pose(angles, height)
            original = self.data.subtree_com[self.base]
            moment = [self.arm_mass*installed[2] + payload*tip[2],
                      self.reference_mass*original[2] + (payload+self.camera_weights[1])*tip[2]]
            return -self.model.opt.gravity[2] * np.array(moment)
        step = 1.e-5
        fitted, proxy = np.array([(energies(q+d)-energies(q-d))/(2*step) for d in step*np.eye(6)]).T
        self.pose(q, height)
        return dict(registered_Nm=fitted, proxy_and_tcp_Nm=proxy, change_Nm=fitted-proxy)


def install(ledger, mount_xyz):
    """Replace the old moving camera hardware and cable portions in the selected ledger."""
    rows = {r["label"]:r for r in ledger if r["anchor"] not in camera.HISTORICAL}
    board, bracket = rows["dm_wrist_camera"], rows["wrist_bracket_tail"]
    machine = InstalledArm(mount_xyz, board["mass_kg"], bracket["mass_kg"])
    machine.pose(np.zeros(6), mount_xyz[2])
    for row, pos, basis in zip((board, bracket), machine.camera_world_m()*1000, (
            "25 g complete camera allowance at the generic UVC32 board centroid. Actual lens and board mass distribution unknown.",
            "42 g total for Seeed UVC32 clamp, fitted hardware and distal lead at the bracket centroid. Weigh the printed assembly and dressed wrist loop.")):
        row.update(zip(XYZ, np.round(pos, 5)))
        row.update(basis=basis, source="cad/wrist_camera.py")
    bracket["bom_rows"] = "19 20 29 81 159 160"

    def add(label, mass, pos, ids, basis, anchor=None):
        rows[label] = dict(entry="selected camera", label=label, group="fixed", assembly="Fixed mast, drive and loom",
                           mass_kg=round(float(mass), 9), **dict(zip(XYZ, np.round(pos, 5))), anchor=anchor or label,
                           bom_rows=ids, basis=basis, source="cad/compact_camera.py")

    shapes = camera.camera_shapes()
    for name, shape in shapes.items():
        center = tuple(shape.center(CenterOf.MASS))
        if name == camera.MOUNT:
            add(name, shape.volume*1270/1e9, center, "20", "Print at 1270 kg/m3 solid PETG equivalent. Replace with actual sliced or measured mass.")
        elif name == camera.CAMERA:
            add(name, board["mass_kg"], center, "159", "One installed overview board and lens, 25 g allowance at camera body centroid.")
        else:
            role = name.split("_")[2]
            add(name, shape.volume*7850/1e9, center, {"screw":"116", "nut":"123", "washer":"124"}[role],
                "Smooth screw, nut or washer geometry at steel density 7850 kg/m3.")
    camera_pos = np.array(tuple(shapes[camera.CAMERA].center(CenterOf.MASS)))
    add("overview_M2_fixings", .002, camera_pos, "19 81", "Allowance for four M2 board screws and fitted insert/standoff hardware.", camera.CAMERA)
    removed = len(camera.HOLE_XY)*math.pi*2.75**2*6.35*2700/1e9
    holes = np.r_[np.mean(camera.HOLE_XY, axis=0), camera.BASE_TOP-6.35/2]
    add("overview_plate_bores", -removed, holes, "102", "Two 5.5 mm bores through the 6.35 mm 6061 motor support plate.", "motor_lower_plate")

    for name, reduction, basis in (
            ("fixed_arm_looms", 1.05*.035, "Fixed rise for two moving USB leads plus arm supply pair."),
            ("chain_usb_portions", rows["chain_usb_portions"]["mass_kg"]/3, "Two USB leads share the carrier with the arm power pair."),
            ("shelf_usb_tails", rows["shelf_usb_tails"]["mass_kg"]/3, "Retain two of the three original USB tail allowances for wrist and arm CAN.")):
        rows[name]["mass_kg"] -= reduction
        rows[name]["basis"] = basis
    hub = np.array([rows["usb_hub"][k] for k in XYZ])
    via = np.array([camera.HOLE_XY[1][0], camera.HOLE_XY[1][1], hub[2]])
    points = np.stack([hub, via, camera_pos])
    segments = np.linalg.norm(np.diff(points,axis=0),axis=1)/1000
    lead_length = 1.10*segments.sum()
    cg = np.average((points[:-1]+points[1:])/2,axis=0,weights=segments)
    add("overview_fixed_usb", lead_length*.035+.008, cg, "29 160",
        f"Stationary hub-to-upright-to-camera route {lead_length:.2f} m with 10% slack at 35 g/m and 8 g for plugs/strain relief. Verify dressed path.")
    return list(rows.values())
