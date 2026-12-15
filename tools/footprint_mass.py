"""Reconcile the side-mast assembly, mobile BOM and articulated arm at the folded datum."""
from __future__ import annotations

import csv
from collections import defaultdict
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import numpy as np
from check_consumer_lift import Machine
import footprint_camera_mass
from footprint_balance import mounting_hardware, nexus_wheel_center, removed_deck_mass, transform, xyz

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/footprint"
CAD = ROOT / "cad/out/consumer-lift"
URDF = ROOT / "vendor/reBotArm_control_py/urdf/DM/urdf/ReBot_Arm_DM.urdf"
XYZ = ["cx_mm", "cy_mm", "cz_mm"]


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (OUT / name).open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


# Patterns match released component labels. Some stock, nut and washer BOM lines feed
# multiple structural parts; their procurement quantities never multiply the part masses.
CAD_BOM = {
    "1": r"wheel_motor_|motor_output_", "12": r"wheel_\d", "13": r"bearing_\d",
    "20": r"wheel_pod_|hub_adapter_|dock_holder|connector_stand|lidar_riser|camera_(socket_down|head_down)|dock_keel",
    "26": r"deck$", "27": r"battery_block_|funnel_block", "33": r"battery$", "44": r"strap_loop",
    "51": r"estop_button", "65": r"lidar$", "67": r"robot_connector_", "68": r"dock_connector_plate",
    "74": r"rear_camera", "75": r"dock_baseboard", "77": r"hgr20_rail|guide_block|rm1605|SFU1605|[BF]K12|BF12|DSG16H",
    "78": r"23HS30|motor_shaft", "81": r"MH2530", "87": r"limit_(switch|actuator|terminals)_",
    "90": r"upright_", "91": r"backstay_", "92": r"rail_tap_strip|clamp_tap_plate", "93": r"shelf_(long_beam|crossbeam)",
    "94": r"stay_foot_|motor_cap_clip_", "95": r"foot_primary_angle|shelf_angle_1_1",
    "96": r"bearing_tie_|positive_stop|foot_backer|stay_backer|service_lock_tang",
    "97": r"shelf_plate|carriage_plate|motor_(lower|face)_plate|block_spacer|arm_(toe_clamp|heel_packer)|chain_travel_clip",
    "98": r"nut_housing_shim|arm_heel_packer", "99": r"screw_rear_shield|coupling_guard", "100": r"drag_chain",
    "101": r"chain_fixed_clip|shelf_angle_(0_[01]|1_0)", "102": r"limit_(bracket_\d|adjust_angle|flag$)|estop_folded_bracket",
    "103": r"motor_standoff_\d|stay_(post|tube)_sleeve|crossing_sleeve",
    "104": r"foot_sleeve|stop_sleeve|tie_spacer|cross_M6_sleeve|shelf_end_sleeve", "110": r"block_CSK_M5",
    "111": r"rail_M5|motor_face_M5|cap_clip_M5|service_tang_M5", "112": r"nut_flange_M5", "113": r"housing_M5",
    "114": r"arm_clamp_M5", "115": r"camera_socket_M5", "116": r"chain_fixed_M5", "117": r"estop_mount_M5",
    "118": r"motor_face_M5|cap_clip_M5|service_tang_M5|camera_socket_M5",
    "120": r"tie_CSK_M6_lower", "121": r"tie_CSK_M6_upper", "122": r"shelf_end_CSK_M6",
    "123": r"post_foot_M6|stop_M6", "124": r"cross_M6_\d", "125": r"motor_standoff_M6",
    "126": r"angle_M6|cap_post_M6", "127": r"bearing_M6", "128": r"tie_CSK_M6|shelf_end_CSK_M6|post_foot_M6|stop_M6|cross_M6_\d|motor_standoff_M6|angle_M6|cap_post_M6",
    "130": r"foot_M8|stay_deck_M8|stay_lower_M8", "131": r"crossing_M8", "132": r"stay_upper_M8",
    "133": r"foot_M8|stay_deck_M8|stay_lower_M8|crossing_M8|stay_upper_M8",
    "135": r"chain_clip_M4", "136": r"limit_bracket_M4", "137": r"chain_clip_M4",
    "139": r"switch_M2", "140": r"limit_flag_M3", "141": r"screw_shield_M3", "142": r"adjust_angle_M3|limit_flag_M3",
    "143": r"adjust_angle_M3", "144": r"switch_M2", "145": r"switch_M2", "146": r"limit_cam", "147": r"adjust_angle_M3",
    "148": r"switch_cam_M3", "149": r"seeed_base_plate", "153": r"camera_post", "154": r"head_camera_down",
}


def assembly(label, group):
    if group == "dock":
        return "Station references"
    if group == "arm":
        return "Articulated arm and wrist"
    if group == "moving":
        return "Shelf, trucks and moving accessories"
    if group == "fixed":
        return "Fixed mast, drive and loom"
    if re.match(r"(wheel|motor_output|hub_|bearing_|pod_|can_daisy)", label):
        return "Wheel modules and links"
    if re.match(r"(battery|strap_|block_screws)", label):
        return "Battery and retention"
    if re.match(r"(dock|robot_connector|connector_stand|rear_cam|te_|receiver|charge_cable)", label):
        return "Rear docking hardware"
    if label == "deck":
        return "Plywood deck"
    if label.startswith("lidar"):
        return "Lidar and mount"
    return "Mobile electrical and installation"


def arm_rows():
    origin = json.loads((CAD / "geometry.json").read_text())["arm_origin_mm"]
    machine = Machine(origin)
    machine.pose(np.zeros(6), origin[2])
    links = {link.get("name"): link for link in ET.parse(URDF).getroot().findall("link")}
    rows = []
    for i in range(machine.model.nbody):
        name = machine.model.body(i).name
        if not name.startswith("dm_"):
            continue
        link = name.removeprefix("dm_")
        mass = float(machine.model.body_mass[i])
        if link == "wrist_camera":
            bom, source, basis = "154", "tools/check_consumer_lift.py", "25 g reference wrist camera on link6"
        else:
            inertial = links[link].find("inertial")
            source = str(URDF.relative_to(ROOT)).replace("\\", "/")
            bom = "149"
            basis = ("URDF inertial mass and link-local CG, transformed to chassis"
                     if inertial is not None else "No URDF inertial; MuJoCo estimates mass and centroid from geometry")
        xyz = dict(zip(XYZ, np.round(1000 * machine.data.xipos[i], 4)))
        rows.append(dict(entry="arm", label=name, group="arm", assembly=assembly(link, "arm"), mass_kg=round(mass, 9),
                         **xyz, anchor=link, bom_rows=bom, basis=basis, source=source))
    return rows


def mesh_mass_crosscheck(cad):
    """Independent signed-tetrahedra volume integral over exported triangle meshes."""
    masses = {}
    with np.load(CAD / "geometry.npz") as geometry:
        for name, row in cad.items():
            match = re.search(r"volume × (\d+)", row["basis"])
            if match:
                vertices = geometry[name+"__vertices"].astype(float)
                triangles = vertices[geometry[name+"__faces"]]
                cross = np.cross(triangles[:, 1], triangles[:, 2])
                volume_mm3 = abs(np.einsum("ij,ij->i", triangles[:, 0], cross).sum()/6)
                masses[name] = round(volume_mm3 * int(match[1]) / 1e9, 7)
    return masses


def bom_use():
    """Installation quantities in the untethered Stage 11 side-mast configuration."""
    return {
        1:"4 actuators + 1 short inlet lead|The other short motor pigtails are spares.",
        2:"0|Bench AC supply, mains cord and bundled adapter. The mobile source is the battery.",
        3:"1 board|Wheels only.", 4:"0–1 lead|Allowance in motor feed if used. Remainder and bench adapter offboard.",
        5:"0|Backup connector set.", 6:"0–2 of 36|Stage 5 uses two; final splitter choice can displace them.",
        7:"1|Wheel USB data lead.", 8:"0–1|Optional GH signal lead inside motor feed allowance.", 11:"0 additional|Pi counted once at Stage 7.",
        12:"4|One each per corner.", 13:"4 of 10|Six loose spares.", 14:"24 of 160|Six per motor.",
        15:"24 of 60|Six per motor.", 16:"40 of 60 + 6 other joints|24 rim / 16 pod. Four stand and two camera-post bolts specified in BUILD can use surplus.",
        17:"24 of 50|Six per hub.", 18:"Trace|Cured thread-locker within hardware uncertainty; bottle offboard.",
        19:"Selected pieces|16 M5 nut/flat/lock sets at pods plus fasteners for attached retained hardware; bits and balance of kit offboard.",
        20:"Finished prints only|Four pods and hubs each, connector stand, keel, riser, socket, camera head, wrist mount. Station holder is offboard.",
        26:"1 cut deck|Measured thickness and cut mass govern. Saw waste stays offboard.",
        27:"3 small cuts|Released side-mast has three stops and uses connector stand for the rear. Stage 5 lists four. Stands and dock blocks offboard.",
        28:"3 of 4 cables|Three links in series across four pods; one spare.",
        29:"About 24 ties|Cut tails and remaining stock offboard.", 33:"1|Planned, not recorded as bought.",
        34:"1 + sense lead|Original SmartShunt 500A, not IP65 variant.", 35:"1|Built-in six-circuit negative bus.",
        36:"1|Blue Sea m-Series red on/off, matched to 6006.", 37:"1 holder and 40 A fuse|One main protection assembly.",
        38:"5 loose blade fuses|Motor branches 15/15/10 A, logic 5 A, charge 20 A; main 40 A in separate holder.",
        39:"About 2.10 conductor-m|About 1.65 m Stage 5 leads plus about 0.45 m Stage 6; surplus coil offboard.",
        40:"Cut lengths|Wheel feed plus fixed, carrier and shelf fractions of arm pair; final loom may require continuous-flex substitute.",
        41:"8 installed|Two M8, four M10, two #10; take once from kit or individual purchase.",
        42:"2+ ends|Two initial wheel branch rings plus later branch ends in termination allowance.",
        43:"1|One strap and buckle on robot.", 44:"2|Two steel loops in CAD; screws below.",
        45:"Selected screws|Three retained blocks x2, loops x2, power and board fixings. Shorter screws at loops, mounts and riser per BUILD.",
        50:"1|Selected contactor conditional. TE alternative replaces it.",
        51:"1 of 2|Chassis stop on side mast; second switch spare. Stage 11 discharge module has its own button.",
        52:"1|5 A logic fuse is already counted in the fuse assortment.", 53:"Cut lengths|Coil, logic, stop, brake branches and short interconnects.",
        54:"2|Contactor lugs additional to Stage 5.", 55:"Selected components|Contactor suppression and divider; shared stock for Stage 10 counted only once.",
        56:"1 bare kit installation|One cased Pi, microSD, cooler and fan. Leave brick, reader, HDMI and packaging at bench.",
        57:"1|Generic 5 V DC supply pending load test; Pololu alternative replaces it.", 58:"1|Pico and header.",
        59:"2 of 10|Enable and charge-loop relays onboard per final charge schematic. Separate Stage 10 G2R for brake.",
        60:"1|Battery-powered USB hub. Exact model open.", 61:"1 cable|Victron shunt to Pi.",
        62:"1 cable|Pico to Pi.", 63:"Fitted standoffs|Only board mounts populated; balance of 350-piece box offboard.",
        64:"Fitted leads|Pico jumpers included with low-voltage wire.", 65:"1 scanner + interface + lead|Release models 110 g scanner alone.",
        66:"0|Charger stays in charging station.", 67:"1|Robot receptacle, represented by CAD body and flange together.",
        68:"0|Floating connector on station.", 69:"2|Two TE 2390328-1 robot-side sockets.",
        70:"0|Connector crimp tool remains in shop.", 71:"1|Charge diode on robot.",
        72:"1|Holder on robot; blade included in fuse line.", 73:"About 1.2 conductor-m|Robot-side 10 AWG length provisional. Station wiring offboard.",
        74:"1 + fixed USB cable|Rear docking camera on robot stand.", 75:"0|Plywood stock covers dock base. Side-mast uses an aluminum shelf.",
        76:"Selected inserts|Two M5 keel inserts and small camera fixings as built; shop assortment remains offboard.",
        77:"1 fitted set|2 rails, 4 trucks, screw, ball nut, BK/BF; DSG16H modeled but verify included. Kit coupling spare after MH2530 substitution.",
        78:"1 actuator|Includes brake, encoder and shaft; no separate motor-side gearbox. Ball screw and external coupling counted separately.",
        79:"1 driver|RS232 tuning cable offboard.", 80:"1 pair|Both 1.7 m cables on fixed side of lift.",
        81:"1|Replaces kit plum coupling.", 82:"1|Battery-to-brake converter.",
        83:"1|Independent brake relay; generic Stage 7 module does not also serve that role.",
        84:"2|One each for brake and relay coil. Can be sourced from Stage 6.",
        85:"1 IC|On populated board.", 86:"1 capacitor|On populated board.",
        87:"4 switches|Each modeled as body, actuator and terminated lead ends; body fixings separate.",
        88:"1 board|Allowance includes fitted small parts.", 89:"About 1.8 m pair|Fixed driver and brake branch, 7.6 m stock not all onboard.",
        90:"2 x 1000 mm|Uprights. Offcuts offboard.", 91:"2 x ~590 mm|Backstays.",
        92:"2 x 1000 mm + 4 pads|Rail tap strips and heel clamp tap pads.",
        93:"2 x 379 + 2 x ~153 mm|Finished grillage tubes only.", 94:"2 feet + 2 clips|Machined from angle.",
        95:"1 foot + 1 bridge angle|Bridge angle shares blank with foot.",
        96:"2 ties, 2 stops, 4 backers, 1 tang|Machined/welded A36 pieces only.",
        97:"Machined pieces|Shelf, carriage, two motor plates, truck spacers, heel packers, toe clamps and moving chain bracket.",
        98:"Fitted shim layers|Net heel and DSG housing shims, included in finished CAD bodies.",
        99:"1 shield + 1 guard|Cut and form purchased sheet; scrap offboard. Further guards have unspecified mass.",
        100:"~0.955 m + ends|Fixed and U-shaped chain portions. Wires recorded separately after removing combined release estimate.",
        101:"1 fixed bracket + 3 bridge angles|Fourth bridge angle comes from 3-inch angle stock.",
        102:"2 backplates, 4 carriers, flag, stop bracket|Folded 5052 sheet.",
        103:"18 cut sleeves|4 motor spacers and 14 M8 crush sleeves. Count actual cuts only.",
        104:"20 cut sleeves|14 across the uprights and 6 across bridge tubes.",
        105:"0 in operation|Inserted by hand for parked service. If stored onboard add roughly 0.03 kg at storage point.",
        106:"0 in operation|Keeper for parked service pin; included in ~0.03 kg option with pin.",
        107:"About 2.5 m|Fixed limit and logic harness only.", 108:"Fitted resistors|Two pairs of 4.7k plus local bias, spare resistors offboard.",
        109:"1|Fitted logic enable transistor.", 119:"32|Washers at motor/cap/tang/socket and housing/fixed-chain joints; verify actual grip.",
        129:"58 modeled of 64|One each at ten countersunk joints, two each at 24 through joints. Four bearing and two surplus washers depend on fits.",
        135:"7|Three moving-tab screws in CAD, four carrier-end screws added.",
        137:"7|Three tab compounds include nuts; four end nuts added.",
        138:"18|Ten at tab and fixed bracket joints, eight at the four carrier-end screws.",
        143:"26 of 28|16 modeled at slotted carriers, 4 added at moving flag, 6 added at shield, 2 spares.",
        149:"1 arm + bundled boards|Pose-dependent URDF links and gripper, moving splitter and USB-CAN added separately. Bench PSU excluded.",
        150:"1|Onboard arm discharge/stop unit, distinct from main contactor and mast stop.",
        151:"0 fitted|Ordered optional soft gripper. Weigh installed tool/change in rigid fingers if substituted; payload separate.",
        152:"0|Teleoperation leader and its 12 V adapter stay with the operator.",
        153:"1 cut length of 4|One overview post; three 500 mm lengths and cut end offboard.",
        154:"2 sensors + fasteners|Overview in CAD and wrist on link6; rear sensor acquired separately.",
        155:"3 fitted runs|One arm USB-CAN and two camera leads. Allocate carrier, fixed rise, post/shelf and wrist tails by segment.",
        156:"0|First-test bench clamps stay at bench; robot uses toe clamps.",
        157:"0|Two power pins in station plug.",
        158:"1 of 2|One signal housing on each side of mated assembly.",
        159:"4 of 8|Four robot contacts, four station contacts.",
        160:"1|Robot charge-current sensor; loose sensor, terminals and small board mounting allowance.",
        161:"0|Full-seat pilot switch installed on station.",
        162:"1|Proposed DOLD UF6925-22-DC8-36 two-channel monitored reset relay, right bay.",
        163:"1 installation|Provisional manual RESET, separate physical START and fitted control interface/mounting parts; final selection open.",
    }


def adjustments(cad, bom, tip):
    rows = []
    left, right = "electronics_zone_left", "electronics_zone_right"

    def add(label, anchor, m, ids, basis, pos=None, source="", group=None):
        ref = cad.get(anchor)
        if ref is None and anchor != "arm_end":
            raise ValueError(anchor)
        p = (tip if anchor == "arm_end" else [float(ref[k]) for k in XYZ]) if pos is None else pos
        g = group or ("arm" if anchor == "arm_end" else ref["group"])
        if not source and ids:
            sources = [bom[i]["link"] for i in ids if bom[i]["link"]]
            source = sources[0] if sources else "bom.csv"
        rows.append(dict(label=label, anchor=anchor, group=g, mass_kg=round(m, 7), **dict(zip(XYZ, p)),
                         bom_rows=" ".join(map(str, ids)), basis=basis, source=source or "WIRING.md"))

    def cancel(label):
        add("remove_" + label, label, -float(cad[label]["mass_kg"]), [], "Remove superseded release allowance", source="cad/out/consumer-lift/mass.csv")

    for name in [left, right, "drag_chain", "motor_shaft_8"]:
        cancel(name)
    for i in range(4):
        cancel(f"motor_output_{i}")
        add(f"bearing_delta_{i}", f"bearing_{i}", .080-.039, [13], "SKF equivalent 35 x 55 x 10 mm sealed bearing 80 g vs CAD 39 g; weigh purchased brand", source="https://cdn.skfmediahub.skf.com/api/public/0901d19680416953/pdf_preview_medium/0901d19680416953_pdf_preview_medium.pdf#page=276")
        add(f"wheel_face_screws_{i}", f"wheel_motor_{i}", 6*.0006, [14], "Six M3x10 CSK at 0.6 g each, estimated")
        add(f"wheel_hub_screws_{i}", f"hub_adapter_{i}", 6*.0016, [15], "Six M3x25 cap screws at 1.6 g each, estimated")
        add(f"wheel_rim_screws_{i}", f"wheel_{i}", 6*.0066, [16], "Six M5x35 at 6.6 g each, estimated")
        add(f"wheel_insert_{i}", f"hub_adapter_{i}", 6*.0010, [17], "Six short brass inserts at 1 g each, estimated")
        add(f"pod_hardware_{i}", f"wheel_pod_{i}", 4*(.0066+.0011+.00045+.00033), [16,19], "Four M5x35 and four each nuts, flat and lock washers; estimated")
        add(f"can_daisy_share_{i}", f"wheel_motor_{i}", .0175*(.5 if i in (0,3) else 1), [28], "Three 0.5 m cables, 35 g per pair, route 0-1-2-3; split each segment between end anchors", source="https://docs.m5stack.com/en/products/sku/A146")

    def estimate(label, anchor, weight, ids, desc, xyz=None, url=""):
        add(label, anchor, weight, ids, desc, xyz, url)

    estimate("battery_webbing", "battery", .065, [43], "One cut polyester strap and buckle, assumed 65 g (35–120 g)", (-186,60,260))
    for n in range(3):
        estimate(f"block_screws_{n}", f"battery_block_{n}", .008, [27,45], "Two wood screws at 4 g each; three side-mast stops")
    for n in range(2):
        estimate(f"strap_loop_screws_{n}", f"strap_loop_{n}", .002, [44,45], "Two small screws per loop at 1 g each")
    estimate("main_switch", "battery", .29, [36], "Blue Sea 6006 catalog weight; position proposed beside battery", (-145,-103,171), "https://www.bluesea.com/products/6006")
    estimate("shunt", "battery", .32, [34], "Approx. 0.32 kg shunt and short sense lead; verify original SHU050150050 loose", (-126,-111,157), "https://www.bimblesolar.com/index.php?route=catalog%2Fvictron%2Fproduct&sku=SHU050150050")
    estimate("main_fuse_and_holder", "battery", .070, [37], "Scosche 40 A fuse and holder, estimated", (-197,-80,152))
    estimate("branch_fuses", right, .010, [38], "Five blade fuses assumed 2 g each; includes two separately located inline branches")
    estimate("distribution_block", right, .25, [35], "Blue Sea 5025 including cover and negative bus", url="https://www.bluesea.com/products/5025")
    estimate("contactor", right, .18, [50], "Proposed part family HCZ02-100, 180 g; exact stage 6 choice pending", url="https://www.hiitio.com/wp-content/uploads/2023/10/HCZ02-100-Specification-V2.pdf")
    estimate("monitored_stop_relay", right, .140, [162], "DOLD UF6925-22-DC8-36 manufacturer net mass 140 g", url="https://cdn.automationdirect.com/static/manuals/safetyrelays/uf6925.pdf#page=17")
    estimate("manual_reset_start_interface", right, .100, [163], "One RESET, separate physical START, contactor feedback wiring, interface and mounting hardware; provisional 100 g. Final contactors/energy sinks open", url="WIRING.md")
    estimate("main_copper", "battery", .165, [39], "1.65 m 8 AWG x 0.10 kg/m insulated, estimated; five stage 5 heavy leads", (-90,0,165))
    estimate("extra_main_copper", "battery", .045, [39], "Additional 0.45 m switched feed at 0.10 kg/m", (-30,-30,160))
    estimate("termination_lugs", "battery", .061, [41,42,54], "8 main + 2 contactor lugs ~5.5 g each and branch ring ends ~6 g", (-90,-30,158))
    estimate("motor_feed", right, .045, [1,4,6,8,40], "One 14 AWG wheel feed pair, short motor/signal plug, 2 lever joins if retained; excludes full sets")
    estimate("logic_fuse_holder", left, .023, [52], "One pigtailed holder, fuse counted separately")
    estimate("low_voltage_wire", left, .053, [53,64], "2.5 conductor-metres 18 AWG plus short jumpers, estimated")
    estimate("pi5_kit_installed", left, .150, [56], "Pi, microSD, Turbine case, fan and heat sink; assumed 100–240 g fitted. AC PSU, reader, HDMI cables offboard", url="https://www.canakit.com/canakit-raspberry-pi-5-starter-kit-turbine-black.html")
    estimate("pi_converter", left, .08, [57], "Installed 5 V converter allowance 35–150 g, variant open")
    estimate("pico", left, .006, [58], "One Pico with headers, estimated")
    estimate("onboard_relays", left, .030, [59], "Two compact modules (enable and charge-loop) at 15 g each; WIRING places charge loop on robot")
    estimate("usb_hub", left, .095, [60], "Powered hub and DC connection, exact SKU open, 40–200 g; excludes mains brick")
    estimate("ve_direct", left, .060, [61], "One VE.Direct-to-USB with lead, estimated")
    estimate("pico_usb", left, .025, [62], "One short Pico USB data lead")
    estimate("board_mounts", left, .042, [45,63], "Fitted standoffs, spacers, small screws and electrical mounting tabs, estimated")
    estimate("wheel_can_board", right, .020, [3], "Wheel USB-CAN board, estimated")
    estimate("wheel_splitter", right, .025, [], "One wheel separation board if final WIRING layout used; omitted from BOM, first-stage loom can replace it")
    estimate("wheel_can_usb", right, .030, [7], "One wheel USB data cable")
    estimate("cable_ties", right, .018, [29], "About 24 small ties and labels, selected stock fraction")
    estimate("charge_diode", "battery", .070, [71], "One proposed ideal diode board and terminal cover, 30–150 g", (-200,-94,153))
    estimate("charge_fuse_holder", "battery", .025, [72], "One 20 A charge holder, fuse counted separately", (-203,-105,153))
    estimate("charge_cable", "robot_connector_body", .080, [73], "About 1.2 conductor-metres 10 AWG at 60 g/m and light dock-sense leads", (-217,-44,158))
    estimate("te_contacts", "robot_connector_body", .014, [69,158,159], "Two power sockets, one signal housing and four signal sockets wired; provisional")
    estimate("te_charge_current_sensor", "robot_connector_body", .006, [160], "Pololu 5230, small board, terminals and mounting provision; 6 g estimate")
    estimate("receiver_fixings", "connector_stand", .036, [19,76], "Four M5x35 and mating hardware fitted to stand, estimated")
    estimate("dock_keel_fixings", "dock_keel", .014, [19,76], "Two M5x30 and brass inserts, estimated")
    estimate("rear_camera_lead", "rear_camera", .035, [74], "Fixed camera USB lead and four board screws, estimated", (-140,20,180))
    estimate("lidar_usb", "lidar", .044, [65], "C1 110 g head already modeled; add adapter, USB lead and riser/head screws", (105,165,166))
    estimate("lift_driver", right, .280, [79], "CL57T-V41 manual 280 g; tuning lead offboard", url="https://www.omc-stepperonline.com/download/CL57T-V41_user_manual.pdf")
    estimate("brake_converter", right, .180, [82], "SD-15B-24 datasheet lists 0.18 kg per unit under packing", url="https://www.meanwell.com/Upload/PDF/SD-15/SD-15-SPEC.PDF")
    estimate("brake_relay", right, .020, [83], "One G2R-1-E DC24 PCB relay and support allowance")
    estimate("lift_logic", left, .023, [55,84,85,86,88,108,109], "One populated prototype PCB with buffer, diodes, bias network and transistor, estimated")
    estimate("lift_chassis_power", right, .053, [89], "About 1.8 m of 16 AWG zip pair at 29 g/m")
    estimate("motor_encoder_leads", "upright_0", .210, [80], "Two stationary 1.7 m extensions with connectors, estimated 130–320 g; includes separately dressed brake pair", (70,-203,600))
    estimate("stationary_limit_and_stop", "upright_1", .105, [53,107], "About 2.5 m cut shielded cable plus stop wires; excludes CAD 2 g per switch joint", (42,-145,510))
    estimate("lift_coupler_delta", "MH2530_8_to_10", .030-float(cad["MH2530_8_to_10"]["mass_kg"]), [81], "Supplier 30 g vs CAD volume")
    estimate("chain_links", "drag_chain", .296, [100], "0.955 m of 1 m 0.31 kg carrier with end fittings; proportional estimate", url="https://makerstore.cc/product/us-hard-dragchain-1530/")
    estimate("chain_usb_portions", "drag_chain", .100, [155], "Carrier portion of three USB leads: 3 x 0.955 m x 35 g/m")
    estimate("chain_power_portion", "drag_chain", .055, [40], "0.955 m flexible 14 AWG pair, about 58 g/m")
    estimate("fixed_arm_looms", "upright_0", .172, [40,155], "Fixed rise/run beyond carrier: 1.05 m each x (3 USB x 35 + 58) g/m", (115,-200,600))
    estimate("shelf_usb_tails", "shelf_plate", .080, [155], "Shelf-side tails of three runs incl overview post lead and plug ends", (145,30,430))
    estimate("shelf_power_tails", "shelf_plate", .034, [40,149], "About 0.4 m power pair plus connectors", (160,-70,320))
    estimate("shelf_can_and_split", "shelf_plate", .048, [149], "One arm kit USB-CAN and one separation board, including standoffs; at proposed shelf location", (155,-70,323))
    estimate("overview_post_fixings", "camera_post_2020_down", .018, [19,76,154], "Two M5 post cross-bolts and nuts plus camera screws")
    estimate("wrist_bracket_tail", "arm_end", .042, [20,76,154,155], "Reference wrist bracket, board screws and distal lead; 25 g reference camera already in arm model", tip)
    estimate("arm_discharge_module", right, .250, [150], "One purchased Seeed stop/discharge assembly, estimated 0.12–0.45 kg; chassis safety E-stop separate")
    estimate("arm_dc_supply_allowance", right, .600, [], "Unselected mobile 24 V/15 A regulated arm branch if needed (0–1.6 kg screening); provisional. 0.6 kg mass analog only", url="https://www.victronenergy.com/upload/documents/Manual-Buck-Boost-DC-DC-converter-EN-ES-IT-PT-TR.pdf#page=13")
    estimate("additional_electrical_mounts", "deck", .150, [], "Unplaced mounting plates, cable glands, insulating covers and small fixings, 0–0.35 kg", (0,0,170))
    estimate("negative_bus_option", "battery", .07, [], "Optional separate return bar per WIRING if 5025 integrated bus insufficient; 70 g analog", (-160,-100,154), "https://www.bluesea.com/products/2304/Common_100A_Mini_BusBar_-_5_Gang")
    # CAD fastener primitives implement a smooth grip, head and most nuts. The specialized
    # M2 switch and M3 slotted-carrier compounds also model their washers explicitly.
    washer = {3:.00012, 4:.00030, 5:.00048, 6:.00104, 8:.00187}
    patterns = [(3,143,r"limit_flag_M3",2),(3,143,r"screw_shield_M3",1),
                (4,138,r"chain_clip_M4",2),(4,138,r"limit_bracket_M4",1),
                (5,119,r"motor_face_M5|cap_clip_M5|service_tang_M5|camera_socket_M5",2),
                (5,119,r"housing_M5|chain_fixed_M5",1),
                (6,129,r"tie_CSK_M6|shelf_end_CSK_M6",1),
                (6,129,r"post_foot_M6|stop_M6|cross_M6_\d|motor_standoff_M6|angle_M6|cap_post_M6",2),
                (8,134,r"foot_M8|stay_deck_M8|stay_lower_M8|stay_upper_M8|crossing_M8",2)]
    for size, rid, pat, n in patterns:
        for name in cad:
            if re.match(pat, name):
                estimate("washers_"+name, name, washer[size]*n, [rid], f"{n} M{size} washer(s) omitted from simplified fastener; nominal steel washer allowance")
    for ref, z in [("chain_fixed_clip", 1075), ("chain_travel_clip", 300)]:
        x = 198 if ref == "chain_fixed_clip" else 274
        estimate("chain_end_bolts_"+ref, ref, 2*(.0024+.0007+2*washer[4]), [135,137,138], "Two M4x20, two nuts, four washers at chain end, estimated", (x,-285,z))
    return rows


def compact_ledger(reference, case):
    """Transplant the folded common ledger, then account for this deck and its mounts."""
    out = []
    dock_proxy = "Historical TE mass and centroid carried for the Anderson mock-up. Weigh the assembled robot face and replace this allowance."
    for original in reference:
        if original["group"] == "dock":
            continue  # The station stays behind, including its new tapered guides.
        row = original.copy()
        name = row["label"]
        anchor = "seeed_base_plate" if row["group"] == "arm" else row["anchor"]
        pos = transform(case, anchor, xyz(row))
        if re.fullmatch(r"wheel_\d", name):
            pos = nexus_wheel_center(pos)
            row["basis"] = "Nexus 14085 net mass; wheel midplane 14 mm from the inboard hub face at the pod adapter flange."
        elif name.startswith("wheel_rim_screws_"):
            row["basis"] += "; hardware retains the reference axial allowance with the adapter flange fixed."
        elif name == "deck":
            removed = removed_deck_mass(case)
            prior_mass = row["mass_kg"]
            row["mass_kg"] -= removed
            pos = (prior_mass*pos - removed*np.array([0., 0., pos[2]]))/row["mass_kg"]
            row["basis"] = "24 x 22 in cut panel. Remove the difference in blank area at deck center from the drilled reference at 680 kg/m3."
            row["source"] = "tools/footprint_balance.py"
        elif name in {"robot_connector_body", "robot_connector_flange", "te_contacts", "charge_cable", "connector_stand"}:
            row["bom_rows"] = {
                "robot_connector_body":"168 169", "robot_connector_flange":"168 173",
                "te_contacts":"170 172 173", "charge_cable":"170 173", "connector_stand":"20 173",
            }[name]
            row["basis"] = dock_proxy + " Reference basis: " + row["basis"]
            row["source"] = "docs/footprint/docking.md"
            if name == "te_contacts":
                row["label"] = "power_and_pilot_contact_allowance"
        elif name == "te_charge_current_sensor":
            row["label"] = "charge_branch_current_sensor"
        elif name == "receiver_fixings":
            row["bom_rows"] = "16 19 173"
        elif name.startswith("strap_loop_screws_"):
            row["bom_rows"] = "44 164"
        elif name == "board_mounts":
            row["bom_rows"] = "63 165"
        elif name == "wheel_splitter":
            row["basis"] = "25 g allowance carried from the reference wheel interface. The compact harness uses the motor breakout, with no second splitter ordered. Replace with as-built harness mass."
            row["bom_rows"] = "1"
        elif name == "arm_dc_supply_allowance":
            row["bom_rows"] = "174"
        row.update(zip(XYZ, np.round(pos, 5)))
        out.append(row)

    for label, mass, pos in mounting_hardware(case):
        if label.startswith("pack_runner_"):
            ids, basis, group = "26", "130 x 20 x 10 mm birch runner at 680 kg/m3, cut from panel rip or scrap.", "Battery and retention"
        elif label.startswith("rear_stop_extension_"):
            ids, basis, group = "166", "26 x 6 x 28 mm aluminum insert at 2700 kg/m3.", "Battery and retention"
        elif label == "runner_and_extension_fixings":
            ids, basis, group = "164 166", "20 g combined allowance for both runners and rear inserts. Strap-eye fixings already have a separate allowance.", "Battery and retention"
        elif label == "upper_electronics_tray":
            ids, basis, group = "165", "230 x 120 x 6 mm plywood allowance at 680 kg/m3.", "Mobile electrical and installation"
        elif label == "upper_tray_supports":
            ids, basis, group = "165", "60 g for support feet and hardware. Final grip, supports and panels depend on the actual devices.", "Mobile electrical and installation"
        else:
            raise ValueError(f"Unmapped installed hardware: {label}")
        out.append(dict(entry="compact mount", label=label, group="retained", assembly=group,
                        mass_kg=mass, **dict(zip(XYZ, np.round(pos, 5))), anchor=label, bom_rows=ids,
                        basis=basis, source="tools/footprint_balance.py"))
    return out


def totals(ledger, *, reference):
    result = []
    for group in ["WHOLE ROBOT", *sorted({r["assembly"] for r in ledger})]:
        part = [r for r in ledger if group == "WHOLE ROBOT" or r["assembly"] == group]
        total = sum(r["mass_kg"] for r in part)
        summary = dict(assembly=group)
        if reference:
            released = sum(r["mass_kg"] for r in part if r["entry"] != "adjustment")
            summary.update(released_kg=round(released, 6), signed_adjustment_kg=round(total-released, 6))
        summary["estimated_kg"] = round(total, 6)
        for axis in XYZ:
            summary[axis] = round(sum(r["mass_kg"]*r[axis] for r in part)/total, 3) if total > 0 else ""
        result.append(summary)
    return result


def by_bom_row(ledger):
    links = defaultdict(list)
    for row in ledger:
        for key in row["bom_rows"].split():
            links[int(key)].append(row["label"])
    return links


def export():
    from hashlib import sha256

    raw = read(CAD / "mass.csv")
    cad = {r["label"]: r for r in raw}
    layout = json.loads((CAD / "geometry.json").read_text())
    if len(cad) != len(raw) or set(cad) != {r["label"] for r in layout["parts"]}:
        raise ValueError("Component lists differ between release geometry and mass")
    current = read(ROOT / "bom.csv")
    identity = sha256("\n".join(r["part"] for r in current).encode()).hexdigest()
    if identity != "2177c7faeba2eaf5090a8c7f96f04b5ff200cfed50ddafdd284c26b898675645":
        raise ValueError("BOM lines or order changed; review item-number mapping before rebuilding")
    # The dock revision itemized five additional lines between pre-existing entries.
    # Keep the installation decisions stable; export actual current 1-based BOM rows.
    keys = [*range(1,70),157,158,159,70,160,161,*range(71,157),*range(162,178)]
    bom = dict(zip(keys, current, strict=True))
    line_number = {key:n for n,key in enumerate(keys,1)}
    out = []
    for name, r in cad.items():
        ids = [k for k, p in CAD_BOM.items() if re.match(p, name)]
        if not ids and not name.startswith("electronics_zone_"):
            raise ValueError(f"Missing CAD-to-BOM mapping: {name}")
        source = "cad/out/consumer-lift/mass.csv"
        basis = r["basis"]
        if re.fullmatch(r"wheel_\d", name):
            source = bom[12]["link"]
            basis = "RB-Nex-10 identified by seller as Nexus 14085, net mass 630 g; CAD centroid"
        elif name.startswith("wheel_motor_"):
            source = "https://wiki.seeedstudio.com/damiao_series/"
            basis = "Seeed J4310-2EC v1.1, about 300 g including drive and gearing; CAD centroid"
        elif name == "battery":
            source = "https://www.litime.com/products/litime-24v-50ah-tm-bluetooth-lifepo4-battery"
            basis = "LiTime 24 V 50 Ah Group 24 Bluetooth, 21.15 lb (~9.6 kg); geometric center estimate"
        elif name == "lidar":
            source = "https://www.slamtec.ai/wp-content/uploads/2023/11/SLAMTEC_rplidar_datasheet_C1_v1.0_en.pdf#page=15"
            basis = "Slamtec C1 scanner 110 g typical; centroid from CAD"
        elif name == "23HS30_braked_NEMA23":
            source = bom[78]["link"]
        out.append(dict(entry="release", label=name, group=r["group"], assembly=assembly(name,r["group"]),
                        mass_kg=float(r["mass_kg"]), **{k:float(r[k]) for k in XYZ}, anchor=name,
                        bom_rows=" ".join(ids), basis=basis, source=source))
    arm = arm_rows()
    ref = json.loads((ROOT / "docs/lift/analysis.json").read_text())["cases"][0]
    if ref["height_mm"] != layout["arm_origin_mm"][2] or any(ref["q_deg"]):
        raise ValueError("Release folded reference moved")
    tip = [round(float(x)*1000, 4) for x in ref["tip_m"]]
    out.extend(arm)
    om = sum(r["mass_kg"] for r in out)
    first = sum(r["mass_kg"]*np.array([r[k] for k in XYZ]) for r in out)
    if abs(om-ref["mass_kg"]) > .00002 or max(abs(first/om - np.array(ref["com_m"])*1000)) > .0003:
        raise ValueError("Per-component baseline does not reproduce release folded mass and CG")
    changes = adjustments(cad, bom, tip)
    for r in changes:
        name = r["label"].removeprefix("remove_")
        block = assembly(name, r["group"])
        out.append(dict(entry="adjustment", label=r["label"], group=r["group"], assembly=block,
                        mass_kg=r["mass_kg"], **{k:r[k] for k in XYZ}, anchor=r["anchor"], bom_rows=r["bom_rows"],
                        basis=r["basis"], source=r["source"]))
    if len({r["label"] for r in out}) != len(out):
        raise ValueError("Duplicate component names in ledger")
    OUT.mkdir(parents=True, exist_ok=True)
    for table in (changes, out):
        for r in table:
            r["bom_rows"] = " ".join(str(line_number[int(key)]) for key in r["bom_rows"].split())
    fit = json.loads((OUT / "fit.json").read_text(encoding="utf-8-sig"))
    case = next(c for c in fit["candidates"] if c["id"] == "24x22")
    mount = transform(case, "seeed_base_plate", np.array(layout["arm_origin_mm"], dtype=float))
    selected = footprint_camera_mass.install(compact_ledger(out, case), mount)
    reference_links = by_bom_row(out)
    compact_links = by_bom_row(selected)
    compact_use = {
        20: ("Finished prints only", "Pods, hubs, keel and camera parts. The TE stand mass holds the place for an adapted rear stand."),
        16: ("40 of 60 + 4 stand bolts", "Four wheels, 16 pod-deck bolts and four dock stand bolts. The fixed overview uses two shorter M5 bolts."),
        26: ("1 cut deck and 2 runners", "Machine two runners from the panel rip or suitable shop offcut."),
        27: ("3 stops", "Two side stops and the front stop stay onboard. The temporary fourth is removed at dock installation. Tapered guides and test stands stay offboard."),
        45: ("Selected stop screws", "Six permanent wood stop screws. Count runner, stand and strap-eye fixings at their own installed locations."),
        116: ("46", "44 rail/motor/service screws and two fixed overview bracket screws."),
        123: ("12", "Ten motor/clip/tang nuts and two fixed overview mounting nuts."),
        124: ("28", "Remove six shelf-socket washers, add two below the fixed overview bracket."),
        159: ("1 sensor and fitted board hardware", "Fixed upper overview. The wrist camera is a separate line. Rear docking board already covered at Stage 9."),
        160: ("2 USB runs", "A stationary overview lead and the moving arm USB-CAN run. The wrist camera lead is a separate line."),
        164: ("1 fitted set", "Runner fixings share one 20 g allowance with the rear insert fixings. The two strap-eye screw pairs already appear separately."),
        165: ("1 tray plus supports", "6 mm upper tray and its feet, with device mounts in the board-fixing allowance. The component packaging volumes have no additional installed mass."),
        166: ("2 inserts + fixings", "Two aluminum inserts and a share of the runner/extension hardware allowance. Temporary rear stop removed."),
        167: ("0", "Floating plug, springs and retaining pins on station."),
        168: ("1 kit", "Fixed rear receptacle on robot. Modeled with the historical shell allowance pending a weigh-in."),
        169: ("6 of 12", "Six spacers on robot and six in station plug. Included in shell proxy."),
        170: ("1 of 2 tails", "One two-pole lead on robot, the other at the station. Charge harness mass remains a proxy."),
        171: ("0", "Four probes on station, six spares."),
        172: ("4 pads", "Four signal targets on robot. Included in contact allowance."),
        173: ("Robot-side fittings only", "Replace the reference stand, connector, contact and cable allowances with the weighed finished installation. Station fixtures, hard stop and anchors stay behind."),
        174: ("1 provisional arm supply; wheel hardware open", "0.6 kg arm supply provision. Further wheel conditioning and braking hardware is a separate balance sensitivity. Weigh shared equipment once."),
        175: ("1 planned", "The arm rest and its fixings have no mass or position in the current model. Add the fitted assembly at its measured center before recalculating wheel loads."),
        176: ("1", "Gemini 305 at the datasheet envelope center in Seeed's D405/305 mount on the gripper."),
        177: ("1 moving run", "Wrist USB 3 lead. The plug and wrist portion travel with the mount. The fixed rise, carrier and shelf portions use the existing cable allowances."),
    }
    use = bom_use()
    reconciled = []
    for i, item in bom.items():
        if i in use:
            qty, note = use[i].split("|")
        elif i in (111, 118):
            qty = {111:"44", 118:"13"}[i]
            note = "Historical shelf-camera count; fasteners allocated per square CAD."
        elif item["kind"] == "tool":
            qty, note = "0", "Shop or test equipment."
        elif 110 <= i <= 148:
            qty, note = item["qty"], "BOM installed count. CAD uses simplified fastener geometry or integrated head/nut. See exact joint allocation in procurement note."
        elif i >= 164:
            qty, note = "0", "New compact purchase line, outside the historical square ledger."
        else:
            raise ValueError(f"Unclassified BOM line {i}")
        n = line_number[i]
        if item["basket"] == "te-reference":
            selected_use = ("0", "Alternative TE comparison. The Anderson installation carries a provisional proxy for its onboard mass.")
        elif item["basket"] == "shelf-camera-reference":
            selected_use = ("0", "Earlier moving shelf overview. The selected upper camera uses a fixed printed bracket and two M5 x 20 bolts.")
        else:
            selected_use = compact_use.get(n, (qty, note))
        reconciled.append(dict(bom_row=n, stage=item["stage"], part=item["part"], status=item["status"],
                               basket=item["basket"], purchase_qty=item["qty"], installed_qty=selected_use[0],
                               disposition=selected_use[1], cross_references=" ".join(compact_links[n]),
                               square_reference_qty=qty, square_reference_disposition=note,
                               square_reference_links=" ".join(reference_links[n]), procurement_note=item["note"], source=item["link"]))
    write("mass-bom.csv", reconciled)
    write("mass-24x22.csv", selected)
    compact_totals = totals(selected, reference=False)
    write("mass-24x22-groups.csv", compact_totals)
    write("mass-adjustments.csv", changes)
    mesh_masses = mesh_mass_crosscheck(cad)
    for r in out:
        r["mesh_density_crosscheck_kg"] = mesh_masses.get(r["label"], "")
    write("mass-ledger.csv", out)
    summaries = totals(out, reference=True)
    write("mass-groups.csv", summaries)
    print(f"{len(raw)} release rows, {len(arm)} articulated rows, {len(changes)} corrections, {len(bom)} BOM decisions")
    print(summaries[0])
    print("24 x 22 in:", compact_totals[0])


if __name__ == "__main__":
    export()
