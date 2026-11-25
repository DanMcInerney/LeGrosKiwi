"""Wiring pictures for the build manual, drawn as SVG.

Every device is a small illustration with its real sockets; every cable is
drawn in its real colour with its real plug at each end. A step picture shows
the whole bench with the cable that step adds highlighted in orange.

The plug types come from Seeed's wiring diagram for the reBot Arm B601-DM
(wiki "B601-DM Quick Start", read 2026-11-25): XT30 from the 24 V supply to
the signal/power splitter board, XT30(2+2) from the board to the first motor,
a 2-pin JST from the board to the USB-CAN board, USB-C to the computer, and
an optional 3-pin JST debug cable. The motor's sockets are from Seeed's
product photos of the DM-J4310-2EC: an XT30(2+2) socket on each side near the
back, and the 3-pin debug socket between them.
"""
from __future__ import annotations

import math

W, H = 1600, 900
INK = "#1a1a1a"
HILITE = "#ff8c00"
FONT = "DejaVu Sans, Arial, Helvetica, sans-serif"

CABLE = {
    #        colour     width  label
    "mains": ("#2b2b2b", 13),
    "xt30": ("#c62828", 11),        # 24 V power pair, drawn red
    "xt30_22": ("#3a3f47", 15),     # power + CAN in one black braided cable
    "can": ("#1565c0", 7),          # thin 2-wire CAN lead
    "debug": ("#8e24aa", 6),
    "usb": ("#6b7785", 9),
}


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=30, weight="normal", fill=INK, anchor="middle", italic=False):
    style = ' font-style="italic"' if italic else ""
    lines = s.split("\n")
    out = []
    for i, line in enumerate(lines):
        out.append(f'<text x="{x:.0f}" y="{y + i * size * 1.2:.0f}" font-family="{FONT}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{style}>{esc(line)}</text>')
    return "".join(out)


def rect(x, y, w, h, fill, stroke=INK, sw=4, r=12, dash=None, opacity=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    o = f' opacity="{opacity}"' if opacity else ""
    return (f'<rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h:.0f}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{d}{o}/>')


def circle(x, y, r, fill, stroke=INK, sw=4):
    return f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def line(x0, y0, x1, y1, stroke=INK, sw=4, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x0:.0f}" y1="{y0:.0f}" x2="{x1:.0f}" y2="{y1:.0f}" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="round"{d}/>')


# --- plugs and sockets, seen from the side (as drawn on a cable end or a device edge) -------

def plug(kind, x, y, angle=0):
    """A plug centred at (x, y), its cable leaving towards `angle` + 180 degrees."""
    if kind == "xt30":
        body = rect(-22, -15, 44, 30, "#f6c744", r=5) + rect(12, -9, 14, 18, "#d6a51e", sw=2, r=2)
    elif kind == "xt60":
        body = rect(-28, -20, 56, 40, "#f6c744", r=6) + rect(16, -12, 16, 24, "#d6a51e", sw=2, r=2)
    elif kind == "iec":
        body = rect(-26, -20, 52, 40, "#2b2b2b", r=5) + rect(18, -14, 12, 28, "#444", sw=2, r=2)
    elif kind == "xt30_22":
        body = (rect(-26, -17, 52, 34, "#2c3036", r=5) + rect(14, -11, 14, 22, "#d6a51e", sw=2, r=2)
                + rect(-26, -17, 10, 34, "#565c66", sw=2, r=2))
    elif kind in ("can", "debug"):
        body = rect(-14, -10, 28, 20, "#f4f1e6", sw=3, r=3)
    elif kind == "usb":
        body = rect(-20, -10, 40, 20, "#c9ced6", sw=3, r=8) + rect(10, -6, 14, 12, "#8d96a0", sw=2, r=5)
    elif kind == "mains":
        body = (rect(-22, -18, 40, 36, "#2b2b2b", r=6) + rect(18, -11, 16, 6, "#b9bec6", sw=2, r=1)
                + rect(18, 5, 16, 6, "#b9bec6", sw=2, r=1))
    else:
        raise ValueError(kind)
    return f'<g transform="translate({x:.0f},{y:.0f}) rotate({angle})">{body}</g>'


def cable(points, kind, hilite=False, dashed=False, plugs=(True, True), faded=False, ends=None):
    """A cable through `points`, each (x, y, direction-in-degrees the cable is
    heading at that point). Smooth curve; a plug at each end."""
    colour, width = CABLE[kind]
    d = f"M {points[0][0]:.0f} {points[0][1]:.0f}"
    for (x0, y0, a0), (x1, y1, a1) in zip(points, points[1:]):
        dist = math.hypot(x1 - x0, y1 - y0) * 0.45
        c0 = (x0 + dist * math.cos(math.radians(a0)), y0 + dist * math.sin(math.radians(a0)))
        c1 = (x1 - dist * math.cos(math.radians(a1)), y1 - dist * math.sin(math.radians(a1)))
        d += f" C {c0[0]:.0f} {c0[1]:.0f}, {c1[0]:.0f} {c1[1]:.0f}, {x1:.0f} {y1:.0f}"
    out = ""
    op = ' opacity="0.3"' if faded else ""
    if hilite:
        out += f'<path d="{d}" fill="none" stroke="{HILITE}" stroke-width="{width + 22}" stroke-linecap="round" opacity="0.55"/>'
    dash = ' stroke-dasharray="6 16"' if dashed else ""
    out += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + 5}" stroke-linecap="round"{dash}{op}/>'
    out += f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"{dash}{op}/>'
    if kind == "xt30":      # show it is a red and black pair
        out += f'<path d="{d}" fill="none" stroke="#1a1a1a" stroke-width="3" stroke-linecap="round"{dash}{op}/>'
    g = f"<g{op}>" if faded else "<g>"
    ends = ends or (kind, kind)
    if plugs[0]:
        x, y, a = points[0]
        g += plug(ends[0], x, y, a + 180)
    if plugs[1]:
        x, y, a = points[-1]
        g += plug(ends[1], x, y, a)
    return out + g + "</g>"


# --- devices -----------------------------------------------------------------------------
# Each returns (svg, ports) where ports maps a name to (x, y, direction a cable leaves in).

def power_strip(x, y, on=False):
    s = rect(x, y, 250, 110, "#ece6d8")
    s += rect(x + 18, y + 28, 54, 54, "#d32f2f" if on else "#5d2020", r=6)
    s += text(x + 45, y + 64, "I" if on else "O", 30, "bold", "#fff")
    for i in range(2):
        cx = x + 120 + i * 78
        s += rect(cx - 26, y + 22, 52, 66, "#fbf8f0", sw=3, r=8)
        s += rect(cx - 12, y + 36, 6, 18, INK, sw=0, r=1) + rect(cx + 6, y + 36, 6, 18, INK, sw=0, r=1)
        s += circle(cx, y + 72, 5, INK, sw=0)
    s += text(x + 125, y + 150, "Power strip with a switch", 26, "bold")
    s += text(x + 125, y + 182, "switch is " + ("ON" if on else "OFF"), 26, "bold", "#c62828" if on else "#2e7d32")
    return s, {"socket": (x + 120, y + 55, -90), "socket2": (x + 198, y + 55, -90)}


def psu(x, y, on=True):
    """Seeed's Power Adapter Kit for the B601-DM: a 24 V 14.6 A supply with a
    white end cap carrying an XT60 output, a red rocker switch and a mains inlet."""
    s = rect(x, y, 200, 150, "#cfd4da")
    for i in range(3):
        s += rect(x + 22 + i * 52, y + 20, 34, 12, "#8d96a0", sw=0, r=3) + rect(x + 22 + i * 52, y + 44, 34, 12, "#8d96a0", sw=0, r=3)
    s += rect(x + 60, y + 86, 86, 40, "#f2e24a", sw=2, r=3) + text(x + 103, y + 113, "115V", 24, "bold")
    s += rect(x + 196, y, 84, 150, "#fafafa")
    s += rect(x + 216, y + 12, 50, 32, "#f6c744", r=5)                      # XT60 socket
    s += rect(x + 220, y + 56, 42, 32, "#d32f2f", r=4) + text(x + 241, y + 80, "I" if on else "O", 24, "bold", "#fff")
    s += rect(x + 216, y + 100, 50, 38, "#2b2b2b", r=4)                     # mains inlet
    s += text(x + 140, y - 44, "24 V power supply", 26, "bold")
    s += text(x + 140, y - 14, "check: side switch says 115V", 20, fill="#555")
    return s, {"out": (x + 266, y + 28, 0), "mains": (x + 266, y + 119, 0)}


def stop_module(x, y):
    s = rect(x - 24, y - 64, 228, 262, "none", "#888", 3, 14, dash="10 8")
    s += rect(x, y, 180, 110, "#fafafa")
    s += circle(x + 120, y + 42, 30, "#e53935") + circle(x + 120, y + 42, 14, "#b71c1c", sw=2)
    for i in range(4):
        s += line(x + 20 + i * 14, y + 30, x + 20 + i * 14, y + 80, "#bbb", 4)
    s += text(x + 90, y - 26, "Stop module", 24, "bold", "#555")
    s += text(x + 90, y + 146, "only if yours is\nalready wired in", 21, fill="#555")
    return s, {"in": (x, y + 78, 180), "out": (x + 180, y + 78, 0)}


def splitter(x, y):
    """Seeed signal/power splitter board: XT30 in, XT30(2+2) out, 2-pin JST for CAN."""
    s = rect(x, y, 210, 150, "#22262b")
    s += rect(x - 12, y + 52, 46, 46, "#f6c744", r=5)                      # XT30 socket, power in
    s += rect(x + 176, y + 48, 48, 54, "#2c3036", r=5) + rect(x + 184, y + 58, 32, 34, "#d6a51e", sw=2, r=3)   # XT30(2+2)
    s += rect(x + 84, y - 10, 42, 30, "#f4f1e6", sw=3, r=3)                # JST 2-pin
    s += text(x + 105, y + 86, "Splitter\nboard", 26, "bold", "#fff")
    s += text(x - 20, y + 132, "24 V IN", 20, "bold", "#f6c744", "end")
    s += text(x + 232, y + 36, "TO MOTOR", 20, "bold", "#d6a51e", "start")
    s += text(x + 140, y - 2, "CAN", 20, "bold", "#1565c0", "start")
    s += text(x + 105, y + 186, "Splitter board", 26, "bold")
    return s, {"pwr": (x - 12, y + 75, 180), "motor": (x + 224, y + 75, 0), "can": (x + 105, y - 10, -90)}


def usbcan(x, y):
    s = rect(x, y, 240, 90, "#dfe6ec", r=16) + rect(x + 16, y + 14, 208, 62, "#2f6b3a", sw=2, r=6)
    s += rect(x - 10, y + 14, 34, 26, "#f4f1e6", sw=3, r=3)        # 2-pin CAN
    s += rect(x - 10, y + 52, 40, 24, "#f4f1e6", sw=3, r=3)        # 3-pin debug
    s += rect(x + 216, y + 30, 34, 30, "#c9ced6", sw=3, r=8)       # USB-C
    s += text(x + 120, y + 54, "USB-CAN", 26, "bold", "#fff")
    s += text(x + 120, y - 22, "USB-CAN board", 26, "bold")
    return s, {"can": (x - 10, y + 27, 180), "debug": (x - 10, y + 64, 180), "usb": (x + 250, y + 45, 0)}


def laptop(x, y):
    s = rect(x + 20, y, 220, 140, "#3a4250") + rect(x + 34, y + 14, 192, 112, "#e8f1fb", sw=2, r=4)
    s += f'<path d="M {x} {y + 150} L {x + 260} {y + 150} L {x + 236} {y + 176} L {x + 24} {y + 176} Z" fill="#aab2bd" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    s += text(x + 130, y + 80, "Laptop", 30, "bold", "#3a4250")
    return s, {"usb": (x + 10, y + 162, 180)}


def motor(x, y, label="Wheel motor", number=None, r=78, led=None):
    """Motor seen from its back cover: an XT30(2+2) socket on the left and
    right, the 3-pin debug socket at the bottom (as on the DM-J4310-2EC)."""
    s = circle(x, y, r, "#2c3036")
    s += circle(x, y, r - 12, "#3d434b", sw=2)
    for a in (45, 135, 225, 315):
        s += circle(x + (r - 26) * math.cos(math.radians(a)), y + (r - 26) * math.sin(math.radians(a)), 5, "#111", sw=0)
    s += rect(x - r - 8, y - 16, 30, 32, "#d6a51e", sw=3, r=3)      # left socket
    s += rect(x + r - 22, y - 16, 30, 32, "#d6a51e", sw=3, r=3)     # right socket
    s += rect(x - 15, y + r - 20, 30, 20, "#f4f1e6", sw=3, r=3)     # debug
    if led:
        s += circle(x, y - r + 30, 9, {"red": "#ff1744", "green": "#00e676"}[led], sw=2)
    if number is not None:
        s += circle(x, y, 30, "#fff", sw=3) + text(x, y + 13, str(number), 38, "bold")
    else:
        s += text(x, y + 9, "DM-J4310", 20, "bold", "#cfd4da")
    s += text(x, y + r + 44, label, 26, "bold")
    return s, {"left": (x - r - 8, y, 180), "right": (x + r + 8, y, 0), "debug": (x, y + r, 90)}


def arm(x, y, faded=False):
    """A very simple arm outline, to show where its cable goes."""
    o = ' opacity="0.45"' if faded else ""
    s = f"<g{o}>"
    s += rect(x, y + 150, 150, 34, "#55606e", r=6)
    s += rect(x + 46, y + 96, 58, 58, "#2c3036", r=8)
    s += f'<path d="M {x + 75} {y + 100} L {x + 40} {y + 20} L {x + 140} {y - 20}" fill="none" stroke="#c9d24a" stroke-width="26" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<path d="M {x + 75} {y + 100} L {x + 40} {y + 20} L {x + 140} {y - 20}" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" opacity="0.5"/>'
    s += circle(x + 40, y + 20, 18, "#2c3036") + circle(x + 140, y - 20, 14, "#2c3036")
    s += rect(x + 36, y + 112, 22, 26, "#d6a51e", sw=3, r=3)
    s += text(x + 75, y + 222, "The arm", 26, "bold")
    s += "</g>"
    return s, {"base": (x + 36, y + 125, 180)}


# --- annotations ----------------------------------------------------------------------------

def badge(x, y, n, r=30):
    return circle(x, y, r, HILITE, "#fff", 5) + text(x, y + r * 0.36, str(n), int(r * 1.1), "bold", "#fff")


def note(x, y, s, size=28, fill=INK, anchor="start", weight="bold"):
    return text(x, y, s, size, weight, fill, anchor)


def arrow(x0, y0, x1, y1, colour=HILITE, sw=10):
    a = math.atan2(y1 - y0, x1 - x0)
    hx, hy = x1 - 34 * math.cos(a), y1 - 34 * math.sin(a)
    left = (hx + 18 * math.sin(a), hy - 18 * math.cos(a))
    right = (hx - 18 * math.sin(a), hy + 18 * math.cos(a))
    return (line(x0, y0, hx, hy, colour, sw)
            + f'<polygon points="{x1:.0f},{y1:.0f} {left[0]:.0f},{left[1]:.0f} {right[0]:.0f},{right[1]:.0f}" fill="{colour}"/>')


def cross(x, y, r=34):
    return line(x - r, y - r, x + r, y + r, "#d32f2f", 12) + line(x - r, y + r, x + r, y - r, "#d32f2f", 12)


def tick(x, y, r=34):
    return (f'<path d="M {x - r} {y} L {x - r * 0.3} {y + r * 0.7} L {x + r} {y - r * 0.7}" fill="none" '
            f'stroke="#2e7d32" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/>')


def panel(x, y, w, h, title=""):
    s = rect(x, y, w, h, "#fff8e1", "#c8a84b", 3, 16)
    if title:
        s += text(x + 20, y + 40, title, 26, "bold", anchor="start")
    return s


def svg(body, w=W, h=H):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>')


# --- plug faces, large, for the "know your plugs" card -----------------------------------------

def face_xt30(x, y, k=1.0):
    s = f'<g transform="translate({x},{y}) scale({k})">'
    s += f'<path d="M -70 -44 L 46 -44 L 70 -20 L 70 44 L -70 44 Z" fill="#f6c744" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    s += circle(-30, 0, 20, "#fff3c4", sw=3) + circle(-30, 0, 10, "#b8860b", sw=2)
    s += circle(32, 0, 20, "#fff3c4", sw=3) + circle(32, 0, 10, "#b8860b", sw=2)
    return s + "</g>"


def face_xt30_22(x, y, k=1.0):
    s = f'<g transform="translate({x},{y}) scale({k})">'
    s += f'<path d="M -104 -44 L 80 -44 L 104 -20 L 104 44 L -104 44 Z" fill="#2c3036" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    s += circle(-10, 0, 20, "#555b64", sw=3) + circle(-10, 0, 10, "#d6a51e", sw=2)
    s += circle(52, 0, 20, "#555b64", sw=3) + circle(52, 0, 10, "#d6a51e", sw=2)
    s += circle(-72, -16, 9, "#555b64", sw=2) + circle(-72, -16, 4, "#d6a51e", sw=1)
    s += circle(-72, 16, 9, "#555b64", sw=2) + circle(-72, 16, 4, "#d6a51e", sw=1)
    return s + "</g>"


def face_jst(x, y, pins=2, k=1.0):
    w = 34 * pins + 20
    s = f'<g transform="translate({x},{y}) scale({k})">'
    s += rect(-w / 2, -26, w, 52, "#f4f1e6", r=5)
    for i in range(pins):
        s += rect(-w / 2 + 16 + i * 34, -10, 22, 20, "#8d8774", sw=2, r=2)
    return s + "</g>"


def face_usbc(x, y, k=1.0):
    s = f'<g transform="translate({x},{y}) scale({k})">'
    s += rect(-62, -22, 124, 44, "#c9ced6", r=22) + rect(-44, -6, 88, 12, "#2c3036", sw=0, r=6)
    return s + "</g>"


def face_xt60(x, y, k=1.0):
    s = f'<g transform="translate({x},{y}) scale({k})">'
    s += f'<path d="M -92 -56 L 62 -56 L 92 -26 L 92 56 L -92 56 Z" fill="#f6c744" stroke="{INK}" stroke-width="5" stroke-linejoin="round"/>'
    s += circle(-40, 0, 26, "#fff3c4", sw=3) + circle(-40, 0, 14, "#b8860b", sw=2)
    s += circle(42, 0, 26, "#fff3c4", sw=3) + circle(42, 0, 14, "#b8860b", sw=2)
    return s + "</g>"


def lever(x, y):
    """A two-way lever connector (Wago 221). Returns (svg, ports)."""
    s = rect(x, y, 70, 44, "#f5f5f5", r=6) + rect(x + 6, y - 8, 24, 16, "#f57c00", sw=2, r=3) + rect(x + 40, y - 8, 24, 16, "#f57c00", sw=2, r=3)
    return s, {"l": (x, y + 26), "r": (x + 70, y + 26)}


def wire(a, b, colour, width=9, a_dir=0, b_dir=0, hilite=False):
    """A single plain wire between two points."""
    dist = math.hypot(b[0] - a[0], b[1] - a[1]) * 0.45
    c0 = (a[0] + dist * math.cos(math.radians(a_dir)), a[1] + dist * math.sin(math.radians(a_dir)))
    c1 = (b[0] - dist * math.cos(math.radians(b_dir)), b[1] - dist * math.sin(math.radians(b_dir)))
    d = f"M {a[0]:.0f} {a[1]:.0f} C {c0[0]:.0f} {c0[1]:.0f}, {c1[0]:.0f} {c1[1]:.0f}, {b[0]:.0f} {b[1]:.0f}"
    out = ""
    if hilite:
        out += f'<path d="{d}" fill="none" stroke="{HILITE}" stroke-width="{width + 20}" stroke-linecap="round" opacity="0.55"/>'
    out += f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="{width + 5}" stroke-linecap="round"/>'
    return out + f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>'
