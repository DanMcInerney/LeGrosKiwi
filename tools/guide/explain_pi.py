"""One picture: everything between a Raspberry Pi, a 24 V supply and four wheel
motors, without a splitter board. Writes instructions/img/pi-wheels.svg/.png."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import diagrams as D   # noqa: E402
import power as Pw     # noqa: E402
import wiring as Wd    # noqa: E402
from wiring import badge, cable, circle, line, rect, text, svg, INK, HILITE  # noqa: E402


def picture():
    s = text(800, 50, "Four wheel motors on a Raspberry Pi, with no splitter board", 36, "bold")
    sup, pp = Wd.psu(40, 380)
    s += sup
    # the supply's own yellow cable: XT60 at the supply, XT30 at the far end
    s += cable([(pp["out"][0] + 30, pp["out"][1], 0), (520, 408, 0)], "xt30", ends=("xt60", "xt30"))
    s += text(430, 370, "the supply's own\nyellow cable", 20, "bold")
    # XT30 lead: plug + two loose wires into lever connectors
    s += Wd.plug("xt30", 566, 408, 180)
    wa, wp = Pw.wago(700, 350)
    wb, wq = Pw.wago(700, 450)
    s += Pw.run((590, 402), wp["l"], "red14", False, a_dir=0, b_dir=0) + Pw.run((590, 414), wq["l"], "blk14", False, a_dir=0, b_dir=0)
    s += wa + wb
    # the motor's short cable: thick pair from the lever connectors, thin pair to the USB-CAN board
    plug_at = (920, 420)
    s += Pw.run(wp["r"], (plug_at[0] - 30, plug_at[1] - 8), "red14", False, a_dir=0, b_dir=0)
    s += Pw.run(wq["r"], (plug_at[0] - 30, plug_at[1] + 8), "blk14", False, a_dir=0, b_dir=0)
    can, cp = Wd.usbcan(560, 150)
    s += can
    s += cable([(plug_at[0] - 30, plug_at[1] - 16, 180), (850, 330, -90), (640, 290, 180), (470, 240, -100), (cp["can"][0] - 14, cp["can"][1], 0)], "can", plugs=(False, True))
    s += Wd.plug("xt30_22", plug_at[0], plug_at[1], 0)
    s += rect(600, 510, 280, 62, "#fff8e1", "#c8a84b", 3, 10) + text(740, 536, "short cable from", 20, "bold") + text(740, 560, "a motor's box", 20, "bold")
    # four motors and three cables
    xs = [1010, 1180, 1350, 1520]
    ports = []
    for n, x in enumerate(xs):
        m, mp = Wd.motor(x, 420, f"Motor {n + 1}", n + 1, r=50)
        s += m
        ports.append(mp)
    for a, b in zip(ports, ports[1:]):
        s += cable([(a["right"][0] + 18, a["right"][1], 0), (b["left"][0] - 18, b["left"][1], 0)], "xt30_22", plugs=(False, False))
    s += text(1535, 330, "empty\nsocket", 18, fill="#555")
    # Raspberry Pi and USB cable
    s += rect(1020, 110, 300, 170, "#2e7d32", r=10) + rect(1036, 126, 60, 60, "#111", sw=2, r=4)
    s += rect(1290, 130, 40, 34, "#c9ced6", sw=3, r=3) + rect(1290, 178, 40, 34, "#c9ced6", sw=3, r=3)
    s += text(1170, 240, "Raspberry Pi 5", 28, "bold", "#fff")
    s += cable([(cp["usb"][0] + 20, cp["usb"][1], 0), (1010, 195, 0)], "usb")
    s += text(1170, 90, "any of the Pi's USB sockets", 20)
    # numbered things to buy
    s += badge(566, 470, 1, 24) + badge(735, 318, 2, 24) + badge(1265, 350, 3, 24) + badge(900, 150, 4, 24)
    s += badge(560, 300, "?", 24)
    y0 = 640
    rows = [("1", "XT30 lead (plug with two loose wires). It plugs into the supply's yellow cable."),
            ("2", "2 lever connectors (Wago 221). Red to red, black to black."),
            ("3", "3 cables, XT30(2+2) with a plug on BOTH ends, 400 to 500 mm each. Motor to motor."),
            ("4", "USB-C data cable with a normal USB-A plug for the Pi."),
            ("?", "The short cable's thin signal pair. If it ends in a tiny white 2-pin plug it fits the board as it is.")]
    for i, (n, t) in enumerate(rows):
        s += badge(70, y0 + i * 52, n, 20) + text(110, y0 + 9 + i * 52, t, 24, anchor="start")
    return svg(s, 1600, 900)


if __name__ == "__main__":
    out = os.path.join(D.ROOT, "img", "pi-wheels.svg")
    data = picture()
    open(out, "w").write(data)
    import cairosvg
    cairosvg.svg2png(bytestring=data.encode(), write_to=out[:-4] + ".png", output_width=1600)
    print(out)
