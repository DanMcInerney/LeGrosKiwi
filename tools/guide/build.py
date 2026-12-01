"""Build the manual's pages from tools/guide/content.py.

    uv run python tools/guide/build.py

Writes instructions/index.html, instructions/style.css and one
instructions/stage-NN-name/index.html per stage. Pictures are made
separately by scenes.py (3D) and diagrams.py (flat).
"""
from __future__ import annotations

import html
import os
import re
import sys
from pathlib import Path

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.dirname(HERE))
import content  # noqa: E402
import make_bom  # noqa: E402

ROOT = Path(HERE).parents[1] / "instructions"

CSS = r"""
:root { --ink:#1a1a1a; --blue:#1f4e9c; --orange:#f08a24; --red:#c62828; --green:#2e7d32;
        --tray:#fff3c4; --tray-edge:#d8b33a; --panel:#f3f7fb; --line:#cfd6de; }
* { box-sizing: border-box; }
body { font-family: "Helvetica Neue", Arial, "DejaVu Sans", sans-serif; color: var(--ink); margin: 0 auto;
       padding: 16px; max-width: 1000px; line-height: 1.45; font-size: 18px; background: #fff; }
a { color: var(--blue); }
h1 { font-size: 2.1rem; margin: .4rem 0 .2rem; display: flex; align-items: center; gap: .6rem; }
h1 .no { background: var(--orange); color: #fff; border-radius: 12px; padding: .1rem .7rem; font-size: 2.4rem; }
h2 { font-size: 1.5rem; margin: 2.2rem 0 .6rem; padding-bottom: .2rem; border-bottom: 4px solid var(--ink); }
.goal { font-size: 1.2rem; margin: .2rem 0 1rem; }
.crumbs { font-size: .95rem; margin: 0; }
figure { margin: .6rem 0; text-align: center; }
figure img { max-width: 100%; height: auto; border-radius: 10px; }
figcaption { font-size: .95rem; color: #444; }
.hero img { max-height: 520px; }

/* a step, laid out like a page of a brick-building manual */
.step { border: 3px solid var(--ink); border-radius: 16px; margin: 1.4rem 0; overflow: hidden; break-inside: avoid; background: #fff; }
.step .head { display: flex; align-items: stretch; gap: 0; border-bottom: 3px solid var(--ink); }
.step .n { background: var(--ink); color: #fff; font-size: 2.4rem; font-weight: 800; min-width: 4.2rem;
           display: flex; align-items: center; justify-content: center; padding: .2rem .6rem; }
.step .do { font-size: 1.3rem; font-weight: 700; margin: 0; padding: .7rem 1rem; flex: 1; align-self: center; }
.step .body { padding: .6rem 1rem 1rem; }
.step .pic { background: var(--panel); border-radius: 12px; padding: .4rem; margin: .5rem 0; }
.step .pic img { display: block; margin: 0 auto; max-width: 100%; max-height: 560px; height: auto; }
.step ul.how { margin: .4rem 0 .4rem 1.1rem; padding: 0; }
.step ul.how li { margin: .25rem 0; }
.check { color: var(--green); font-weight: 700; margin: .5rem 0 0; padding-left: 2rem; position: relative; }
.check::before { content: "\2713"; position: absolute; left: 0; top: -.25rem; font-size: 1.6rem; }
.warn { color: var(--red); font-weight: 700; margin: .5rem 0 0; padding-left: 2rem; position: relative; }
.warn::before { content: "!"; position: absolute; left: .1rem; top: -.15rem; font-size: 1.5rem; background: var(--red); color: #fff;
                border-radius: 50%; width: 1.5rem; height: 1.5rem; line-height: 1.5rem; text-align: center; }
.unsure { color: #8a4b00; margin: .5rem 0 0; padding: .4rem .7rem; background: #fff3e0; border-left: 6px solid #f08a24; border-radius: 6px; }

/* the parts tray: what you pick up for this step */
.tray { display: flex; flex-wrap: wrap; gap: .5rem; background: var(--tray); border: 3px solid var(--tray-edge); border-radius: 12px;
        padding: .5rem; margin: .5rem 0; align-items: flex-end; }
.tray .part { text-align: center; width: 132px; font-size: .85rem; line-height: 1.2; }
.tray .part img { width: 120px; height: 100px; object-fit: contain; display: block; margin: 0 auto; }
.tray .part b { font-size: 1.35rem; display: block; }
.tray .tool { align-self: center; font-size: .95rem; background: #fff; border: 2px solid var(--tray-edge); border-radius: 999px; padding: .2rem .7rem; }
.tray.big .part { width: 150px; }

pre { background: #10151c; color: #e8f1fb; padding: .7rem .9rem; border-radius: 10px; overflow-x: auto; font-size: .9rem; white-space: pre-wrap; word-break: break-word; }
code { font-family: "DejaVu Sans Mono", Consolas, monospace; }
p code, li code { background: #eef1f5; padding: .05rem .3rem; border-radius: 4px; font-size: .92em; }
.os { font-weight: 700; margin: .5rem 0 0; }

.box { border-radius: 12px; padding: .7rem 1rem; margin: 1rem 0; break-inside: avoid; }
.box h3 { margin: 0 0 .3rem; font-size: 1.15rem; }
.box ul { margin: .2rem 0 .2rem 1.1rem; padding: 0; }
.safety { background: #fdecea; border-left: 10px solid var(--red); }
.buy { background: #e8f4ea; border-left: 10px solid var(--green); }
.unconfirmed { background: #fff3e0; border-left: 10px solid var(--orange); }
.yours { background: #eef1f5; border-left: 10px solid #8d96a0; font-size: .95rem; }
table { border-collapse: collapse; width: 100%; margin: .5rem 0; font-size: .95rem; }
th, td { border: 1px solid var(--line); padding: .35rem .5rem; text-align: left; vertical-align: top; }
th { background: #f1f4f8; }
ul.tests { list-style: none; padding: 0; }
ul.tests li { padding: .35rem 0 .35rem 2.2rem; position: relative; border-bottom: 1px solid var(--line); }
ul.tests li::before { content: ""; position: absolute; left: .2rem; top: .45rem; width: 1.2rem; height: 1.2rem; border: 3px solid var(--ink); border-radius: 4px; }
dl.faults dt { font-weight: 700; margin-top: .6rem; }
dl.faults dd { margin: .1rem 0 0 1rem; }
ol.stages { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: .7rem; }
ol.stages li { border: 3px solid var(--ink); border-radius: 14px; padding: .6rem .8rem; }
ol.stages li.later { border-style: dashed; color: #666; }
ol.stages .t { font-weight: 800; font-size: 1.15rem; display: block; }
.nav { display: flex; justify-content: space-between; margin: 2rem 0 1rem; font-weight: 700; }
.actual img { max-width: none; }
@media (max-width: 600px) { body { font-size: 16px; padding: 10px; } .step .n { min-width: 3rem; font-size: 1.8rem; } .tray .part { width: 104px; } .tray .part img { width: 96px; height: 80px; } }
@media print { body { max-width: none; font-size: 12.5pt; padding: 0; } .step, .box, figure, table { break-inside: avoid; }
               .shopping .box { break-inside: auto; } .shopping li { break-inside: avoid; }
               h2 { break-after: avoid; margin-top: .65rem; } .step { margin: .65rem 0; }
               .step .pic img { max-height: 90mm; } .hero img { max-height: 95mm; } .nav, .noprint { display: none; } a { color: inherit; text-decoration: none; } }
@page { size: letter; margin: 12mm; }
"""

e = html.escape


def fmt(text: str) -> str:
    """Escape, then allow `code` and **bold**."""
    out, parts = "", e(text).split("`")
    for i, p in enumerate(parts):
        out += f"<code>{p}</code>" if i % 2 else p
    parts = out.split("**")
    out = "".join(f"<b>{p}</b>" if i % 2 else p for i, p in enumerate(parts))
    return re.sub(r"\[(B0[A-Z0-9]{8})\]", r'<a href="https://www.amazon.com/dp/\1">\1</a>', out)


def shop_row(r):
    """One parts-list row as a line of a shopping list."""
    price = f", {make_bom.money(r['usd'])}" + (" each" if r["qty"] > 1 else "") if r["usd"] is not None else ""
    place = f'<a href="{e(r["link"])}">{e(r["where"])}</a>' if r["link"] else e(r["where"])
    place = f" ({place})" if place else ""
    sure = "" if r["sure"] == "exact" else (' <i>No listing picked yet.</i>' if r["sure"] == "spec" else ' <i>Not settled.</i>')
    tool = " <i>(tool)</i>" if r["kind"] == "tool" else ""
    note = f" {e(r['note'])}" if r["note"] else ""
    return f"<li><b>{r['qty']} ×</b> {e(r['part'])}{tool}{price}{place}.{sure}{note}</li>"


def shopping_html(n):
    """The three shopping boxes for stage n, written from bom.csv."""
    buy, wait, inventory = make_bom.stage_lists(n)
    h = ""
    if buy:
        total = sum(make_bom.line_total(r) for r in buy)
        h += f'<div class="box buy"><h3>Buy before this stage ({make_bom.money(total)} for the rows with a price)</h3><ul>' + "".join(shop_row(r) for r in buy) + "</ul></div>"
    if wait:
        h += '<div class="box unconfirmed"><h3>Do not buy yet</h3><ul>' + "".join(shop_row(r) for r in wait) + "</ul></div>"
    if inventory:
        h += '<div class="box yours"><h3>Prototype inventory and orders</h3><ul>' + "".join(
            f"<li><b>{r['qty']} ×</b> {e(r['part'])} <i>({make_bom.STATUS[r['status']].lower()})</i></li>" for r in inventory) + "</ul></div>"
    return h


def shopping_page():
    rs = make_bom.rows()
    b = '<p class="crumbs"><a href="index.html">LeGrosKiwi build manual</a> / Shopping list</p><h1>Shopping list</h1>'
    b += '<p class="goal">Every part, wire, connector and tool, stage by stage, from <code>bom.csv</code>. Purchase status and totals describe the prototype build. For your own build, compare the quantities with what you already have.</p>'
    b += "<table><tr><th></th><th>Total</th></tr>" + "".join(
        f"<tr><td>{e(label)}</td><td>{make_bom.money(sum(make_bom.line_total(r) for r in rs if r['status'] == k))}</td></tr>" for k, label in make_bom.STATUS.items() if k != "have" and any(r["status"] == k for r in rs)) + "</table>"
    b += f"<p>Stages 1 to {make_bom.WRITTEN[-1]} have written instructions. Stage 4 uses a fresh 24 × 22 in deck. Stage 5 requires fitting the delivered equipment and choosing its mount and retention hardware. Later stages have preliminary parts lists. Defer their purchases until the relevant fit and bench checks pass.</p>"
    for n, name in make_bom.STAGES.items():
        if any(r["stage"] == n for r in rs):
            b += f"<h2>Stage {n}: {e(name)}</h2>" + shopping_html(n)
    return page("Shopping list - LeGrosKiwi", f'<div class="shopping">{b}</div>')


def tray_html(tray, tools, up, big=False):
    if not tray and not tools:
        return ""
    cells = ""
    for key, qty in tray:
        name, thumb = content.PARTS[key]
        cells += (f'<div class="part"><img src="{up}{thumb}" alt="{e(name)}"><b>{qty}×</b>{e(name)}</div>')
    for t in tools:
        cells += f'<span class="tool">{e(t)}</span>'
    return f'<div class="tray{" big" if big else ""}">{cells}</div>'


def step_html(n, s, up):
    h = f'<section class="step" id="step-{n}"><div class="head"><div class="n">{n}</div><p class="do">{fmt(s["do"])}</p></div><div class="body">'
    h += tray_html(s.get("tray", ()), s.get("tools", ()), up)
    for pic in s.get("pics", ()):
        src, alt = pic if isinstance(pic, tuple) else (pic, s["do"])
        h += f'<div class="pic"><img src="{src}" alt="{e(alt)}"></div>'
    if s.get("how"):
        h += '<ul class="how">' + "".join(f"<li>{fmt(x)}</li>" for x in s["how"]) + "</ul>"
    for label, cmd in s.get("code", ()):
        if label:
            h += f'<p class="os">{e(label)}</p>'
        h += f"<pre><code>{e(cmd)}</code></pre>"
    if s.get("after"):
        h += '<ul class="how">' + "".join(f"<li>{fmt(x)}</li>" for x in s["after"]) + "</ul>"
    if s.get("warn"):
        h += f'<p class="warn">{fmt(s["warn"])}</p>'
    if s.get("unsure"):
        h += f'<p class="unsure">{fmt(s["unsure"])}</p>'
    if s.get("check"):
        h += f'<p class="check">{fmt(s["check"])}</p>'
    return h + "</div></section>"


def box(kind, title, lines):
    return (f'<div class="box {kind}"><h3>{e(title)}</h3><ul>' + "".join(f"<li>{fmt(x)}</li>" for x in lines) + "</ul></div>")


def page(title, body, up=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<link rel="stylesheet" href="{up}style.css">
</head>
<body>
{body}
</body>
</html>
"""


def stage_page(i, st):
    up = "../"
    no = st["no"]
    b = f'<p class="crumbs"><a href="../index.html">LeGrosKiwi build manual</a> / Stage {no}</p>'
    b += f'<h1><span class="no">{no}</span>{e(st["title"])}</h1><p class="goal">{fmt(st["goal"])}</p>'
    b += f'<figure class="hero"><img src="{st["hero"][0]}" alt="{e(st["hero"][1])}"><figcaption>{fmt(st["hero"][1])}</figcaption></figure>'
    b += shopping_html(int(no))
    b += box("safety", "Safety", st["safety"])
    b += "<h2>What you need</h2>" + tray_html(st["parts"], (), up, big=True)
    if st.get("also"):
        b += "<p><b>Also:</b> " + fmt(st["also"]) + "</p>"
    b += "<p><b>Tools:</b> " + fmt(st["tools"]) + "</p>"
    for extra in st.get("extras", ()):
        b += extra
    n = 0
    for group in st["groups"]:
        b += f'<h2>{e(group["title"])}</h2>'
        if group.get("intro"):
            b += f"<p>{fmt(group['intro'])}</p>"
        for s in group["steps"]:
            n += 1
            b += step_html(n, s, up)
    b += "<h2>Test before you go on</h2><ul class=\"tests\">" + "".join(f"<li>{fmt(t)}</li>" for t in st["tests"]) + "</ul>"
    b += "<h2>If it doesn't work</h2><dl class=\"faults\">" + "".join(f"<dt>{fmt(k)}</dt><dd>{fmt(v)}</dd>" for k, v in st["faults"]) + "</dl>"
    b += box("unconfirmed", "Not yet proven on real parts", st["unconfirmed"])
    prev_ = content.STAGES[i - 1] if i else None
    next_ = content.STAGES[i + 1] if i + 1 < len(content.STAGES) else None
    b += '<div class="nav">'
    b += f'<a href="../{prev_["dir"]}/index.html">&larr; Stage {prev_["no"]}</a>' if prev_ else "<span></span>"
    b += '<a href="../index.html">All stages</a>'
    b += f'<a href="../{next_["dir"]}/index.html">Stage {next_["no"]} &rarr;</a>' if next_ else "<span></span>"
    b += "</div>"
    return page(f'Stage {no}: {st["title"]} - LeGrosKiwi', b, up)


def index_page():
    o = content.OVERVIEW
    b = f'<h1>{e(o["title"])}</h1><p class="goal">{fmt(o["goal"])}</p>'
    b += f'<figure class="hero"><img src="{o["hero"][0]}" alt="{e(o["hero"][1])}"><figcaption>{fmt(o["hero"][1])}</figcaption></figure>'
    b += "<h2>The stages</h2><ol class=\"stages\">"
    for st in content.STAGES:
        b += f'<li><a class="t" href="{st["dir"]}/index.html">{st["no"]} {e(st["title"])}</a>{fmt(st["proves"])}</li>'
    for no, title, what in content.LATER:
        b += f'<li class="later"><span class="t">{no} {e(title)}</span>{fmt(what)} <i>Not written yet.</i></li>'
    b += "</ol>"
    b += "<h2>How to read a step</h2>" + "".join(f"<p>{fmt(x)}</p>" for x in o["how"])
    b += box("safety", "Safety, for the whole build", o["safety"])
    b += '<div class="box buy"><h3>Shopping</h3><ul><li>Each stage lists what the prototype builder still needs, what can wait, and which parts are on hand or ordered. Check the quantities against your own inventory.</li><li>The <a href="shopping-list.html">full shopping list</a> has every stage on one page.</li></ul></div>'
    b += "<h2>Tools for stages 1 to 4</h2><ul>" + "".join(f"<li>{fmt(x)}</li>" for x in o["tools"]) + "</ul>"
    return page(o["title"], b)


def main():
    (ROOT / "style.css").write_text(CSS, encoding="utf-8")
    (ROOT / "index.html").write_text(index_page(), encoding="utf-8")
    (ROOT / "shopping-list.html").write_text(shopping_page(), encoding="utf-8")
    for i, st in enumerate(content.STAGES):
        d = ROOT / st["dir"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(stage_page(i, st), encoding="utf-8")
        print(st["dir"], sum(len(g["steps"]) for g in st["groups"]), "steps")


if __name__ == "__main__":
    main()
