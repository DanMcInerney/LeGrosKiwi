"""Flat pictures for the build manual: wiring benches, plug cards, checks.

Run from the repository root:
    uv run --with cairosvg python tools/guide/diagrams.py            # all
    uv run --with cairosvg python tools/guide/diagrams.py s1_bench_move
Writes an SVG and a PNG copy of each picture under instructions/.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wiring as Wd  # noqa: E402
from wiring import (arm, arrow, badge, cable, circle, cross, laptop, line, motor, note, panel,  # noqa: E402
                    power_strip, psu, rect, splitter, stop_module, svg, text, tick, usbcan, HILITE, INK)

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "instructions")
PICTURES = {}


def picture(path):
    def wrap(fn):
        PICTURES[fn.__name__] = (path, fn)
        return fn
    return wrap


# --- the stage 1 bench ---------------------------------------------------------------------

RED, BLK = "#c62828", "#1c1c1c"


def bench(target="motor", strip_on=False, usb=False, hilite=(), led=None, motor_no=None,
          mains_in=True, show_motor=True, badges=False):
    """The bench for stages 1 to 4, with no splitter board: Seeed's supply, its
    yellow cable, an XT30 lead, two lever connectors, the short cable from a
    motor's box, the USB-CAN board and the laptop. target: where the short
    cable's plug goes ("motor" or "none"). hilite: parts to highlight:
    "mains", "pwr" (yellow cable), "lead" (XT30 lead and lever connectors),
    "short" (the short cable), "sig" (its thin pair), "usb"."""
    s = ""
    strip, sp = power_strip(70, 660, strip_on)
    supply, pp = psu(60, 330)
    can, cp = usbcan(640, 96)
    lap, lp = laptop(1290, 40)
    s += strip + supply + can + lap
    if mains_in:
        s += cable([(pp["mains"][0] + 26, pp["mains"][1], 0), (430, 600, 90), (sp["socket2"][0], sp["socket2"][1] - 10, 180)],
                   "mains", "mains" in hilite, ends=("iec", "mains"))
    else:
        s += cable([(pp["mains"][0] + 26, pp["mains"][1], 0), (470, 560, 90), (430, 700, 180)], "mains", "mains" in hilite,
                   ends=("iec", "mains"))
        s += note(470, 760, "not in the strip yet", 24, "#2e7d32", "middle")
    # the supply's yellow cable: XT60 at the supply, XT30 at the far end
    s += cable([(pp["out"][0] + 30, pp["out"][1], 0), (560, 358, 0)], "xt30", "pwr" in hilite, ends=("xt60", "xt30"))
    # XT30 lead: a plug with two loose wires, each into its own lever connector
    lead = "lead" in hilite
    s += Wd.plug("xt30", 606, 358, 180)
    la, pa = Wd.lever(760, 290)
    lb, pb = Wd.lever(760, 400)
    s += Wd.wire((630, 352), pa["l"], RED, 9, 0, 0, lead) + Wd.wire((630, 364), pb["l"], BLK, 9, 0, 0, lead)
    s += la + lb
    # the short cable from a motor's box: two thick wires, a thin pair, one plug
    short = "short" in hilite
    if target == "motor":
        mot, mp = motor(1400, 380, "Wheel motor", motor_no, led=led)
        s += mot
        plug_at = (mp["left"][0] - 26, mp["left"][1])
    else:
        if show_motor:
            mot, mp = motor(1400, 380, "Wheel motor", motor_no, led=led)
            s += mot
        plug_at = (1180, 520)
    s += Wd.wire(pa["r"], (plug_at[0] - 30, plug_at[1] - 8), RED, 9, 0, 0, short)
    s += Wd.wire(pb["r"], (plug_at[0] - 30, plug_at[1] + 8), BLK, 9, 0, 0, short)
    s += cable([(plug_at[0] - 30, plug_at[1] - 16, 180), (940, 300, -90), (760, 240, 180), (560, 200, -100), (cp["can"][0] - 14, cp["can"][1], 0)],
               "can", "sig" in hilite, plugs=(False, True))
    s += Wd.plug("xt30_22", plug_at[0], plug_at[1], 0)
    if target != "motor":
        s += note(plug_at[0], plug_at[1] + 60, "loose end", 24, "#555", "middle")
    s += text(606, 430, "XT30 lead", 20, "bold") + text(795, 480, "lever connectors", 20, "bold")
    if target == "motor":
        s += text(1040, 480, "short cable from\nthe motor's box", 20, "bold")
    else:
        s += text(930, 640, "short cable from\nthe motor's box", 20, "bold")
    if usb:
        s += cable([(cp["usb"][0] + 20, cp["usb"][1], 0), (lp["usb"][0] - 20, lp["usb"][1], 0)], "usb", "usb" in hilite)
    else:
        s += cable([(cp["usb"][0] + 20, cp["usb"][1], 0), (1100, 215, 50)], "usb", "usb" in hilite)
        s += note(1030, 268, "USB not in yet", 24, "#555")
    if badges:
        s += badge(450, 300, 1) + badge(795, 367, 2, 26) + badge(560, 250, 3) + badge(480, 520, 4)
    return s


@picture("stage-01-one-motor/img/w-kit.svg")
def s1_bench_kit():
    return svg(bench(target="none", mains_in=False, hilite=("pwr", "lead", "short", "sig", "mains"), show_motor=False, badges=True))


@picture("stage-01-one-motor/img/w-move.svg")
def s1_bench_move():
    s = bench(target="motor", mains_in=False, hilite=("short",))
    s += note(1180, 560, "push in until\nit is fully home", 26, HILITE, "middle")
    return svg(s)


@picture("stage-01-one-motor/img/w-usb.svg")
def s1_bench_usb():
    return svg(bench(target="motor", mains_in=False, usb=True, hilite=("usb",)))


@picture("stage-01-one-motor/img/w-on.svg")
def s1_bench_on():
    s = bench(target="motor", strip_on=True, mains_in=True, usb=True, hilite=("mains",), led="red")
    s += note(1180, 580, "red light on the motor\n= powered, not moving", 26, "#c62828", "middle")
    return svg(s)


@picture("stage-01-one-motor/img/w-stop.svg")
def s1_bench_stop():
    s = bench(target="motor", strip_on=False, mains_in=True, usb=True)
    s += circle(115, 715, 62, "none", HILITE, 10)
    s += note(420, 850, "Your stop: this switch. Keep the strip beside the keyboard.", 30, HILITE, "start")
    return svg(s)


@picture("stage-01-one-motor/img/plugs.svg")
def plugs_card():
    """The five plugs in stages 1 to 4, large, with what each carries."""
    s = ""
    cols = [
        (140, "XT60", "24 V power", lambda x, y, k: Wd.face_xt60(x, y, 0.8), "big, yellow,\n2 round pins"),
        (404, "XT30", "24 V power", Wd.face_xt30, "small, yellow,\n2 round pins"),
        (668, "XT30(2+2)", "power + CAN", lambda x, y, k: Wd.face_xt30_22(x, y, 0.9), "2 big pins for power,\n2 small pins for CAN"),
        (932, "JST 2-pin", "CAN signal", lambda x, y, k: Wd.face_jst(x, y, 2, k), "tiny, white,\n2 wires"),
        (1196, "JST 3-pin", "debug (spare)", lambda x, y, k: Wd.face_jst(x, y, 3, k), "tiny, white,\n3 wires"),
        (1460, "USB-C", "to the laptop", Wd.face_usbc, "the usual one"),
    ]
    for x, name, carries, face, looks in cols:
        s += panel(x - 124, 40, 248, 420)
        s += text(x, 96, name, 36, "bold")
        s += face(x, 200, 1.0)
        s += text(x, 310, carries, 24, "bold", "#1565c0")
        s += text(x, 360, looks, 22)
    s += text(800, 540, "Every plug fits only its own socket, and only one way round.", 34, "bold")
    s += text(800, 600, "If it does not slide in with a firm push, it is the wrong socket or upside down. Never force it.", 28)
    s += tick(250, 700) + text(320, 712, "Push straight in until the plug's body meets the socket.", 28, anchor="start")
    s += cross(250, 800, 28) + text(320, 812, "Never plug or unplug anything while the power strip is switched on.", 28, "bold", "#c62828", "start")
    return svg(s)



@picture("stage-02-one-wheel/img/actual-size.svg")
def actual_size():
    """Screws and insert at real size (the SVG's units are millimetres)."""
    def mm(x, y, w, h, fill="#8d96a0"):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#1a1a1a" stroke-width="0.3"/>'
    def label(x, y, s, size=3.4, weight="bold"):
        return f'<text x="{x}" y="{y}" font-family="{Wd.FONT}" font-size="{size}" font-weight="{weight}" fill="#1a1a1a">{s}</text>'
    b = ""
    # M3 x 10 countersunk: 10 mm overall, head 6 mm across
    b += f'<polygon points="6,8 6,14 8,12.5 8,9.5" fill="#8d96a0" stroke="#1a1a1a" stroke-width="0.3"/>' + mm(8, 9.5, 8, 3)
    b += label(6, 20, "M3 × 10 countersunk") + label(6, 24, "2 mm hex key", 3, "normal")
    # M3 x 25 socket head: head 5.5 x 3
    b += mm(52, 8.25, 3, 5.5) + mm(55, 9.5, 25, 3)
    b += label(52, 20, "M3 × 25 socket head") + label(52, 24, "2.5 mm hex key", 3, "normal")
    # M5 x 35 socket head: head 8.5 x 5
    b += mm(100, 6.75, 5, 8.5) + mm(105, 8.5, 35, 5)
    b += label(100, 20, "M5 × 35 socket head") + label(100, 24, "4 mm hex key", 3, "normal")
    # insert 7.1 x 5.8
    b += mm(154, 7.45, 5.8, 7.1, "#d4a017")
    b += label(150, 20, "M5 insert") + label(150, 24, "5.8 mm long", 3, "normal")
    # 50 mm bar
    b += mm(6, 31, 50, 1.2, "#1a1a1a") + mm(6, 29.5, 0.4, 4, "#1a1a1a") + mm(55.6, 29.5, 0.4, 4, "#1a1a1a")
    b += label(60, 33, "50 mm: check with a ruler", 3, "normal")
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="180mm" height="38mm" viewBox="0 0 180 38">'
            f'<rect width="180" height="38" fill="#fff8e1" stroke="#d8b33a" stroke-width="0.6" rx="2"/>{b}</svg>')


@picture("stage-03-four-wheels/img/w-id.svg")
def s3_bench_id():
    s = bench(target="motor", strip_on=True, mains_in=True, usb=True, led="red", motor_no="?")
    s += note(1180, 580, "one new motor,\nalone", 28, HILITE, "middle")
    return svg(s)


@picture("stage-03-four-wheels/img/w-chain.svg")
def s3_chain():
    s = ""
    xs = [520, 800, 1080, 1360]
    ports = []
    for n, x in enumerate(xs):
        m, mp = motor(x, 405, f"Motor {n + 1}", n + 1)
        s += m
        ports.append(mp)
    plug_at = (ports[0]["left"][0] - 26, ports[0]["left"][1])
    s += Wd.wire((120, 390), (plug_at[0] - 30, plug_at[1] - 8), RED, 9) + Wd.wire((120, 420), (plug_at[0] - 30, plug_at[1] + 8), BLK, 9)
    s += cable([(plug_at[0] - 30, plug_at[1] - 16, 180), (300, 330, -120), (120, 300, 180)], "can", plugs=(False, False))
    s += Wd.plug("xt30_22", plug_at[0], plug_at[1], 0)
    s += text(190, 250, "short cable, as in stage 1:\npower and signal come in here", 22, "bold")
    for a, b in zip(ports, ports[1:]):
        s += cable([(a["right"][0] + 26, a["right"][1], 0), (b["left"][0] - 26, b["left"][1], 0)], "xt30_22", True)
    s += note(ports[3]["right"][0] + 40, ports[3]["right"][1] - 40, "empty", 24, "#555", "middle")
    for i, x in enumerate([660, 940, 1220]):
        s += Wd.badge(x, 320, i + 1, 24)
    s += text(800, 120, "One chain: short cable \u2192 1 \u2192 2 \u2192 3 \u2192 4", 40, "bold")
    s += text(800, 180, "Each motor: cable in on one side, cable out on the other. Three cables.", 28)
    s += text(800, 690, "Power supply, lever connectors, USB-CAN board and laptop stay wired as in stage 1.", 28)
    return svg(s)


@picture("stage-03-four-wheels/img/cable-check.svg")
def s3_cable_check():
    s = text(800, 80, "Hold both plugs the same way up, cut corner on the same side.", 34, "bold")
    wires = [("#c62828", "+ 24 V (thick)"), ("#1a1a1a", "− (thick)"), ("#f6c744", "CAN (thin)"), ("#2e7d32", "CAN (thin)")]
    for cx, good in ((420, True), (1180, False)):
        s += panel(cx - 340, 130, 680, 560)
        for k, px in enumerate((-150, 150)):
            s += Wd.face_xt30_22(cx + px, 250, 1.0)
            order = [0, 1, 2, 3] if (good or k == 0) else [0, 1, 3, 2]
            pins = [(52, 0), (-10, 0), (-72, -16), (-72, 16)]
            for j, (dx, dy) in enumerate(pins):
                col = wires[order[j]][0]
                x0, y0 = cx + px + dx, 250 + dy
                s += line(x0, y0 + 44 - dy * 0, x0, 470, col, 12 if j < 2 else 7)
        s += text(cx - 150, 180, "plug A", 24) + text(cx + 150, 180, "plug B", 24)
        if good:
            s += tick(cx - 150, 560, 30) + text(cx - 100, 572, "same order: use it", 30, "bold", "#2e7d32", "start")
        else:
            s += cross(cx - 230, 560, 26) + text(cx - 190, 572, "wires swapped: do not use", 28, "bold", "#c62828", "start")
    y = 760
    for i, (col, name) in enumerate(wires):
        s += line(250 + i * 300, y, 300 + i * 300, y, col, 12 if i < 2 else 7) + text(315 + i * 300, y + 9, name, 24, anchor="start")
    s += text(800, 850, "Wire colours differ between makers. What matters is that A and B match.", 26)
    return svg(s)



@picture("stage-04-deck-and-first-drive/img/wheel-directions.svg")
def s4_wheel_dirs():
    import layout
    sys.path.insert(0, os.path.join(ROOT, "scripts"))
    import kinematics as kin
    s = text(800, 60, "Which way each wheel turns", 40, "bold")
    s += text(800, 108, "Stand beside each wheel and look at it from OUTSIDE the robot.", 28)
    cases = [("w  forward", {1: "ccw", 2: "ccw", 3: "cw", 4: "cw"}, "up"),
             ("a  sideways left", {1: "cw", 2: "ccw", 3: "ccw", 4: "cw"}, "left"),
             ("q  turn left", {1: "cw", 2: "cw", 3: "cw", 4: "cw"}, "turn")]
    col = {"ccw": "#1565c0", "cw": "#c62828"}
    sym = {"ccw": "↺", "cw": "↻"}
    for k, (title, dirs, kind) in enumerate(cases):
        cx, cy, scale = 270 + k * 530, 500, .44
        pts = " ".join(f"{cx-y*scale:.1f},{cy-x*scale:.1f}" for x,y in layout.outline())
        s += f'<polygon points="{pts}" fill="#d9b77e" stroke="{INK}" stroke-width="4"/>'
        s += text(cx, 190, title, 34, "bold")
        s += text(cx, cy-layout.LENGTH/2*scale-16, "FRONT", 22, "bold", "#555")
        corners = {1: (-1, -1, -45), 2: (-1, 1, 45), 3: (1, 1, -45), 4: (1, -1, 45)}
        for n, (sx, sy, rot) in corners.items():
            wx = cx + sx * kin.HALF_WIDTH_M * 1000 * scale
            wy = cy + sy * kin.HALF_LENGTH_M * 1000 * scale
            s += f'<g transform="translate({wx},{wy}) rotate({rot})">' + rect(-33.4, -8.45, 66.8, 16.9, "#4a5058", r=4) + "</g>"
            lx, ly = cx + sx * 178, cy + sy * 190
            s += circle(lx - sx * 0 , ly - 34, 22, "#fff", INK, 3) + text(lx, ly - 24, str(n), 28, "bold")
            s += text(lx, ly + 22, f"{sym[dirs[n]]} {dirs[n]}", 34, "bold", col[dirs[n]])
        if kind == "up":
            s += arrow(cx, cy + 70, cx, cy - 80, INK, 9)
        elif kind == "left":
            s += arrow(cx + 75, cy, cx - 85, cy, INK, 9)
        else:
            s += f'<path d="M {cx + 60} {cy + 30} A 65 65 0 1 0 {cx - 30} {cy + 58}" fill="none" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
            s += f'<polygon points="{cx - 2},{cy + 66} {cx - 40},{cy + 38} {cx - 44},{cy + 82}" fill="{INK}"/>'
    s += text(800, 790, "↺ ccw = counter-clockwise        ↻ cw = clockwise", 30, "bold")
    s += text(800, 840, "s, d and e give the opposite of w, a and q.   Upside down or right way up: the same.", 26)
    return svg(s)


# --- output ------------------------------------------------------------------------------------

def write(name):
    path, fn = PICTURES[name]
    out = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    data = fn()
    with open(out, "w", encoding="utf-8") as f:
        f.write(data)
    try:
        import cairosvg
        cairosvg.svg2png(bytestring=data.encode(), write_to=out[:-4] + ".png", output_width=1600)
    except ImportError:
        pass
    return out


if __name__ == "__main__":
    names = sys.argv[1:] or list(PICTURES)
    for n in names:
        print(write(n))
