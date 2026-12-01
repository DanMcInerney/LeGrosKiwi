"""Stage 5 wiring pictures: battery, main fuse, main switch, battery monitor, fuse block.

Terminal sizes and labels are from the makers' documents, read 2026-11-25:
- Blue Sea 5025 fuse block: #10-32 studs for the positive feed and the negative bus,
  #8-32 screws on the six circuits, 30 A per circuit, 100 A in all, 32 V DC.
- Blue Sea m-Series switch: 3/8 in (M10) studs.
- Victron SmartShunt 500 A: M10 bolts marked BATTERY MINUS and SYSTEM MINUS
  (LOAD MINUS on units made before 2020), plus a fused red lead for battery positive.
- LiTime 24 V 50 Ah battery: M8 terminal bolts (the seller's listing).
The main fuse holder's clamps are not confirmed; see the stage's notes.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diagrams as D  # noqa: E402
import wiring as Wd   # noqa: E402
from wiring import circle, line, rect, text, svg, INK, HILITE  # noqa: E402

RED, BLK, COPPER = "#c62828", "#1c1c1c", "#c98a3b"
Wd.CABLE.update({"red8": (RED, 17), "blk8": (BLK, 17), "red14": (RED, 9), "blk14": (BLK, 9), "sense": ("#e57373", 5)})


def lug(x, y, angle=0, size="M8"):
    """A crimped ring lug at a stud, its barrel pointing towards `angle`."""
    g = f'<g transform="translate({x},{y}) rotate({angle})">'
    g += rect(10, -11, 34, 22, COPPER, sw=3, r=4) + circle(0, 0, 17, COPPER, sw=3) + circle(0, 0, 7, "#e9edf1", sw=2)
    return g + "</g>"


def stud(x, y, label="", colour="#b9bec6", dy=-30):
    s = circle(x, y, 13, colour, sw=3) + circle(x, y, 5, "#6d747c", sw=0)
    if label:
        s += text(x, y + dy, label, 20, "bold")
    return s


def battery(x, y):
    s = rect(x, y, 380, 230, "#2f5fa8") + rect(x + 14, y + 14, 352, 202, "#3a70c0", sw=2, r=8)
    s += text(x + 190, y + 150, "Battery\n24 V 50 Ah", 30, "bold", "#fff")
    s += circle(x + 70, y + 60, 26, RED, sw=4) + text(x + 70, y + 72, "+", 36, "bold", "#fff")
    s += circle(x + 310, y + 60, 26, BLK, sw=4) + text(x + 310, y + 71, "−", 36, "bold", "#fff")
    s += text(x + 190, y + 66, "M8 bolts", 22, "bold", "#dbe7fb")
    return s, {"pos": (x + 70, y + 60), "neg": (x + 310, y + 60)}


def fuse_holder(x, y, fuse=True):
    s = rect(x, y, 170, 70, "#e9edf1", r=14) + rect(x + 45, y + 12, 80, 46, "#f2a33a" if fuse else "#ffffff", sw=3, r=6)
    s += text(x + 85, y + 44, "40 A" if fuse else "empty", 22, "bold")
    s += text(x + 85, y - 16, "Main fuse holder", 24, "bold")
    return s, {"in": (x, y + 35), "out": (x + 170, y + 35)}


def switch(x, y, on=False):
    s = rect(x, y, 170, 170, "#d7302a", r=18) + circle(x + 85, y + 78, 52, "#2b2b2b")
    s += f'<g transform="translate({x + 85},{y + 78}) rotate({0 if on else 90})">' + rect(-12, -46, 24, 92, "#f4f1e6", sw=3, r=8) + "</g>"
    s += stud(x + 30, y + 150, "") + stud(x + 140, y + 150, "")
    s += text(x + 85, y - 44, "Main switch", 24, "bold") + text(x + 85, y - 14, "ON" if on else "OFF", 24, "bold", "#2e7d32" if not on else RED)
    s += text(x - 16, y + 120, "3/8 in\n(M10)\nstuds", 20, anchor="end")
    return s, {"a": (x + 30, y + 150), "b": (x + 140, y + 150)}


def fuse_block(x, y, fuse15=True):
    s = rect(x, y, 360, 250, "#20242a", r=14)
    s += stud(x + 34, y + 56, "") + text(x + 34, y + 24, "+", 26, "bold", "#ff8a80")
    s += stud(x + 34, y + 196, "") + text(x + 34, y + 236, "−", 26, "bold", "#cfd4da")
    for i in range(6):
        cx = x + 96 + i * 44
        s += rect(cx - 14, y + 78, 28, 70, "#4fc3f7" if (i == 5 and fuse15) else "#3a4048", sw=2, r=4)
        s += text(cx, y + 172, str(i + 1), 16, "bold", "#cfd4da")
        s += circle(cx, y + 50, 8, "#b9bec6", sw=2) + circle(cx, y + 196, 8, "#b9bec6", sw=2)
    if fuse15:
        s += text(x + 316, y + 120, "15", 18, "bold")
    s += text(x + 180, y - 20, "Fuse block (Blue Sea 5025)", 24, "bold")
    s += text(x + 20, y + 330, "+ and \u2212 studs: #10     circuit screws: #8", 20, anchor="start")
    return s, {"pos": (x + 34, y + 56), "neg": (x + 34, y + 196), "c1p": (x + 316, y + 50), "c1n": (x + 316, y + 196)}


def shunt(x, y):
    s = rect(x, y + 20, 330, 60, "#c9a24a", r=6) + rect(x + 110, y, 110, 100, "#1f4e9c", r=10)
    s += text(x + 165, y + 58, "Shunt", 24, "bold", "#fff")
    s += stud(x + 44, y + 50, "") + stud(x + 286, y + 50, "")
    s += text(x + 44, y + 122, "BATTERY\nMINUS", 19, "bold") + text(x + 286, y + 122, "SYSTEM\nMINUS", 19, "bold")
    s += rect(x + 150, y - 12, 30, 16, "#2e7d32", sw=2, r=2)
    s += text(x + 400, y + 40, "Battery monitor\n(Victron SmartShunt)\nM10 bolts", 22, "bold", anchor="start")
    return s, {"batt": (x + 44, y + 50), "sys": (x + 286, y + 50), "vbatt": (x + 165, y - 12)}


def wago(x, y, label=""):
    s = rect(x, y, 70, 44, "#f5f5f5", r=6) + rect(x + 6, y - 8, 24, 16, "#f57c00", sw=2, r=3) + rect(x + 40, y - 8, 24, 16, "#f57c00", sw=2, r=3)
    if label:
        s += text(x + 35, y + 78, label, 20, "bold")
    return s, {"l": (x, y + 26), "r": (x + 70, y + 26)}


def run(a, b, kind, hl, via=None, a_dir=0, b_dir=0):
    pts = [(a[0], a[1], a_dir)] + ([via] if via else []) + [(b[0], b[1], b_dir)]
    return Wd.cable(pts, kind, hl, plugs=(False, False))


def board(show=(), hilite=(), sw_on=False, fuse=False, motor=False, note_text=""):
    """The whole power wiring. show: names of the leads present. hilite: the ones this step adds."""
    s = ""
    bat, bp = battery(60, 690)
    fh, fp = fuse_holder(120, 470, fuse)
    swi, sp = switch(470, 250, sw_on)
    fb, bk = fuse_block(860, 150, "f15" in show)
    sh, hp = shunt(560, 700)
    wa, wp = wago(1340, 250, "")
    wb, wq = wago(1340, 400, "")
    s += bat + fh + swi + fb + sh
    def on(n): return n in show
    def hl(n): return n in hilite
    if on("R1"):
        s += run(bp["pos"], fp["in"], "red8", hl("R1"), via=(60, 600, -90), a_dir=180, b_dir=0) + lug(*bp["pos"], 180)
    if on("R2"):
        s += run(fp["out"], sp["a"], "red8", hl("R2"), a_dir=0, b_dir=-60) + lug(*sp["a"], 120)
    if on("R3"):
        s += run(sp["b"], bk["pos"], "red8", hl("R3"), via=(720, 330, -50), a_dir=-30, b_dir=0) + lug(*sp["b"], -30, "M10") + lug(*bk["pos"], 180, "#10")
    if on("K1"):
        s += run(bp["neg"], hp["batt"], "blk8", hl("K1"), a_dir=0, b_dir=0) + lug(*bp["neg"], 0) + lug(*hp["batt"], 180)
    if on("K2"):
        s += run(hp["sys"], bk["neg"], "blk8", hl("K2"), via=(800, 560, -60), a_dir=-70, b_dir=30) + lug(*hp["sys"], -70) + lug(*bk["neg"], 150)
    if on("S"):
        s += run(hp["vbatt"], sp["a"], "sense", hl("S"), a_dir=-90, b_dir=-90)
        s += rect(hp["vbatt"][0] - 46, hp["vbatt"][1] - 150, 40, 18, "#fff", sw=2, r=4) if False else ""
    if on("B"):
        s += run(bk["c1p"], wp["l"], "red14", hl("B"), a_dir=-70, b_dir=20)
        s += run(bk["c1n"], wq["l"], "blk14", hl("B"), a_dir=70, b_dir=-10)
        if on("P"):
            s += wa + wb + text(1375, 335, "lever connectors", 20, "bold")
        else:
            s += rect(wp["l"][0] - 6, wp["l"][1] - 10, 44, 20, "#6fa8dc", sw=2, r=4) + rect(wq["l"][0] - 6, wq["l"][1] - 10, 44, 20, "#6fa8dc", sw=2, r=4)
            s += text(1450, 345, "free ends:\ntaped, kept apart", 20, "bold")
    if on("P"):
        s += run(wp["r"], (1500, 560), "red14", hl("P"), a_dir=0, b_dir=90)
        s += run(wq["r"], (1470, 560), "blk14", hl("P"), a_dir=0, b_dir=90)
        s += Wd.plug("xt30_22", 1485, 590, 90)
        s += text(1485, 650, "the short cable\nalready on motor 1", 20, "bold")
        if motor:
            m, _ = Wd.motor(1440, 800, "Motor 1", 1, r=64)
            s += m
    for name, (bx, by), letter in (("R1", (52, 610), "D"), ("R2", (400, 510), "A"), ("R3", (745, 300), "B"), ("K1", (490, 750), "E"), ("K2", (795, 570), "C")):
        if on(name):
            s += Wd.badge(bx, by, letter, 22)
    if on("S"):
        s += text(330, 610, "thin red lead from the\nshunt's box (it has its own fuse)", 18, anchor="start")
    if note_text:
        s += text(1150, 930, note_text, 28, "bold", HILITE)
    return svg(s, 1600, 1000)


ALL = ("R1", "R2", "R3", "K1", "K2", "S", "B", "P", "f15")


def reg(name, path, **kw):
    def fn():
        return board(**kw)
    fn.__name__ = name
    D.PICTURES[name] = (path, fn)


P5 = "stage-05-battery-power/img/"
reg("p5_all", P5 + "w-all.svg", show=ALL, fuse=True, motor=True)
reg("p5_r2r3", P5 + "w-red.svg", show=("R2", "R3", "f15"), hilite=("R2", "R3"))
reg("p5_k2s", P5 + "w-neg.svg", show=("R2", "R3", "K2", "S", "f15"), hilite=("K2", "S"))
reg("p5_branch", P5 + "w-branch.svg", show=("R2", "R3", "K2", "S", "B", "f15"), hilite=("B",))
reg("p5_batt", P5 + "w-batt.svg", show=("R1", "R2", "R3", "K1", "K2", "S", "B", "f15"), hilite=("R1", "K1"))
reg("p5_fuse", P5 + "w-fuse.svg", show=("R1", "R2", "R3", "K1", "K2", "S", "B", "f15"), fuse=True, sw_on=True)
reg("p5_motor", P5 + "w-motor.svg", show=ALL, hilite=("P",), fuse=True, motor=True)


def cables_chart():
    """The four heavy leads to make, each with its lug sizes."""
    rows = [("A", RED, "red", "main fuse holder", "bare end", "switch, left stud", "3/8 in lug", "350 mm"),
            ("B", RED, "red", "switch, right stud", "3/8 in lug", "fuse block +", "#10 lug", "300 mm"),
            ("C", BLK, "black", "shunt, SYSTEM MINUS", "3/8 in lug", "fuse block −", "#10 lug", "450 mm"),
            ("D", RED, "red", "battery +", "M8 (5/16 in) lug", "main fuse holder", "bare end", "150 mm or less"),
            ("E", BLK, "black", "battery −", "M8 (5/16 in) lug", "shunt, BATTERY MINUS", "3/8 in lug", "400 mm")]
    s = text(800, 60, "Five heavy leads, all 8 AWG. Lay each in place before you cut it.", 34, "bold")
    for i, (n, col, cname, a, la, b, lb, ln) in enumerate(rows):
        y = 150 + i * 150
        s += Wd.badge(70, y, n, 30)
        s += line(330, y, 1270, y, INK, 22) + line(330, y, 1270, y, col, 17)
        for x, lab, where, flip in ((330, la, a, 180), (1270, lb, b, 0)):
            if "lug" in lab:
                s += lug(x + (-30 if flip else 30), y, flip)
            s += text(x, y + 50, where, 22, "bold") + text(x, y + 78, lab, 20)
        s += text(800, y - 26, f"{cname}, about {ln}", 22, "bold")
    s += text(800, 920, "Lengths are estimates from the layout. The real route decides: measure it with a piece of string.", 24)
    return svg(s, 1600, 960)


def how_lug():
    s = text(800, 60, "How to crimp a lug on a heavy lead", 38, "bold")
    steps = ["Slide 30 mm of\nheat-shrink on first", "Strip 12 mm. Do not\nnick the copper", "Push the copper fully\ninto the lug's barrel", "Crimp hard, twice.\nPull-test it with\nboth hands", "Slide the heat-shrink\nover the barrel\nand heat it"]
    for i, t in enumerate(steps):
        x = 170 + i * 315
        s += Wd.panel(x - 145, 110, 290, 400)
        s += Wd.badge(x - 100, 155, i + 1, 26)
        y = 290
        s += line(x - 110, y, x + 10, y, INK, 26) + line(x - 110, y, x + 10, y, RED, 20)
        if i == 0:
            s += rect(x - 70, y - 17, 50, 34, "#444", sw=2, r=4)
        if i >= 1:
            s += line(x + 10, y, x + 44, y, COPPER, 12)
        if i >= 2:
            s += lug(x + 74, y, 180)
        if i == 3:
            s += f'<polygon points="{x + 30},{y - 60} {x + 46},{y - 26} {x + 14},{y - 26}" fill="{INK}"/>' + f'<polygon points="{x + 30},{y + 60} {x + 46},{y + 26} {x + 14},{y + 26}" fill="{INK}"/>'
        if i == 4:
            s += rect(x - 10, y - 17, 62, 34, "#444", sw=2, r=4)
        s += text(x, 420, t, 19, "bold")
    s += text(800, 590, "The hole in the lug must match the stud: 5/16 in (M8), 3/8 in (M10) or #10.", 28, "bold")
    s += text(800, 640, "A lug you can pull off by hand was not crimped. Cut it off and use a new one.", 26, fill=RED)
    return svg(s, 1600, 700)


def how_small():
    s = text(800, 60, "The two small joints", 38, "bold")
    s += Wd.panel(60, 110, 720, 520, "Ring terminal on a 14 AWG wire")
    s += line(140, 300, 420, 300, INK, 14) + line(140, 300, 420, 300, RED, 9) + line(420, 300, 450, 300, COPPER, 6)
    s += rect(445, 284, 70, 32, "#1e88e5", sw=3, r=6) + circle(545, 300, 22, "#b9bec6", sw=3) + circle(545, 300, 9, "#fff8e1", sw=2)
    s += text(420, 400, "Strip 7 mm. Push the wire into the blue sleeve.", 24, anchor="middle")
    s += text(420, 440, "Crimp with the ratchet crimper's blue jaw.", 24, anchor="middle")
    s += text(420, 480, "Blue sleeve = 16 to 14 AWG. Ring hole = #8.", 24, "bold", anchor="middle")
    s += text(420, 540, "Pull-test it.", 24, anchor="middle")
    s += Wd.panel(820, 110, 720, 520, "Lever connector (Wago 221)")
    w, _ = wago(1120, 280)
    s += w
    s += line(900, 306, 1120, 306, INK, 14) + line(900, 306, 1120, 306, RED, 9)
    s += line(1190, 306, 1420, 306, INK, 12) + line(1190, 306, 1420, 306, RED, 7)
    s += text(1180, 400, "Strip 11 mm. Lift an orange lever.", 24, anchor="middle")
    s += text(1180, 440, "Push the wire in to the back. Close the lever.", 24, anchor="middle")
    s += text(1180, 480, "One wire per hole. Takes 24 to 12 AWG.", 24, "bold", anchor="middle")
    s += text(1180, 540, "Pull-test it. No bare copper showing.", 24, anchor="middle")
    return svg(s, 1600, 680)


for _name, _path, _fn in (("p5_cables", P5 + "cables.svg", cables_chart), ("p5_lug", P5 + "how-lug.svg", how_lug), ("p5_small", P5 + "how-small.svg", how_small)):
    D.PICTURES[_name] = (_path, _fn)



def icon(body, box):
    x, y, w, h = box
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} {y} {w} {h}" width="360" height="300">'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>')


def _icons():
    out = {}
    out["battery"] = icon(battery(0, 0)[0], (-20, -40, 420, 310))
    out["fuseholder"] = icon(fuse_holder(0, 0, True)[0] + line(-40, 35, 0, 35, RED, 17) + line(170, 35, 210, 35, RED, 17), (-50, -70, 270, 220))
    out["mainswitch"] = icon(rect(0, 0, 170, 170, "#d7302a", r=18) + circle(85, 78, 52, "#2b2b2b") + rect(73, 32, 24, 92, "#f4f1e6", sw=3, r=8) + stud(30, 150) + stud(140, 150), (-25, -20, 220, 215))
    out["fuseblock"] = icon(fuse_block(0, 0, False)[0], (-20, -60, 400, 420))
    out["shunt"] = icon(rect(0, 20, 330, 60, "#c9a24a", r=6) + rect(110, 0, 110, 100, "#1f4e9c", r=10) + text(165, 58, "Shunt", 24, "bold", "#fff") + stud(44, 50) + stud(286, 50), (-20, -90, 370, 290))
    out["lug"] = icon(lug(0, 0, 0) + line(44, 0, 150, 0, INK, 22) + line(44, 0, 150, 0, RED, 17), (-40, -70, 210, 150))
    out["ring"] = icon(rect(40, -14, 60, 28, "#1e88e5", sw=3, r=6) + circle(14, 0, 20, "#b9bec6", sw=3) + circle(14, 0, 8, "#fff", sw=2), (-30, -60, 160, 120))
    out["wago"] = icon(wago(0, 0)[0], (-25, -45, 120, 110))
    out["fuse15"] = icon(rect(0, 0, 60, 46, "#4fc3f7", r=6) + text(30, 32, "15", 26, "bold") + rect(8, 46, 10, 30, "#b9bec6", sw=2, r=1) + rect(42, 46, 10, 30, "#b9bec6", sw=2, r=1), (-40, -25, 140, 125))
    out["fuse40"] = icon(rect(0, 0, 90, 60, "#f2a33a", r=6) + text(45, 40, "40", 30, "bold") + rect(12, 60, 14, 34, "#b9bec6", sw=2, r=1) + rect(64, 60, 14, 34, "#b9bec6", sw=2, r=1), (-40, -25, 170, 145))
    return out


def write_icons():
    import cairosvg
    root = os.path.join(D.ROOT, "img", "parts")
    for name, data in _icons().items():
        cairosvg.svg2png(bytestring=data.encode(), write_to=os.path.join(root, name + ".png"), output_width=360)

if __name__ == "__main__":
    names = sys.argv[1:] or [n for n in D.PICTURES if n.startswith("p5_")]
    for n in names:
        print(D.write(n))
    write_icons()
