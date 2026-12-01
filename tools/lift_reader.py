# /// script
# requires-python = ">=3.10"
# dependencies = ["Markdown>=3.7,<4"]
# ///
"""Build the offline companion to docs/lift/index.html. Run with uv run --script."""
import make_bom
from html import escape
from pathlib import Path
import re

import markdown


ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "lift"


def article(file):
    source = (DOC / file).read_text(encoding="utf-8")
    content = markdown.markdown(source, extensions=["tables", "fenced_code"])
    for path, anchor in (("structure.md", "structure"), ("traction.md", "traction"),
                         ("../../BOM.md#stage-10-lift-instructions-not-written-yet", "parts"),
                         ("../../WIRING.md#lift", "wiring"), ("fabrication.md", "fabrication")):
        content = content.replace(f'href="{path}"', f'href="#{anchor}"')
    for chapter in ("balance", "cameras", "motion", "mass", "fit", "arm"):
        content = content.replace(f'href="../footprint/{chapter}.md"', f'href="../footprint/index.html#{chapter}"')
    return content


def basket():
    rows = [r for r in make_bom.rows() if r["stage"] == 10]
    total = sum(make_bom.line_total(r) for r in rows)
    body = []
    for row in rows:
        price = make_bom.money(make_bom.line_total(row)) if row["usd"] is not None else "Unpriced"
        body.append(f'<tr><td>{escape(row["part"])}</td><td>{row["qty"]}</td>'
                    f'<td>{price}</td><td><a href="{escape(row["link"], quote=True)}">'
                    f'{escape(row["where"])}</a></td><td>{escape(row["note"])}</td></tr>')
    return (f'<h1>Stage 10 lift estimate</h1><p><strong>${total:,.2f} in listed merchandise.</strong> '
            'Planned, deferred Stage 10 purchases for one robot, including supplier pack sizes. USD, December 1, 2026. '
            'Tax, freight, machining, common base equipment and full mobile guarding are additional.</p>'
            '<table><thead><tr><th>Part or stock</th><th>Qty</th><th>Extended</th><th>Product link</th>'
            '<th>Fit and ordering notes</th></tr></thead><tbody>' + "".join(body) + '</tbody></table>')


def main():
    wiring = (ROOT / "WIRING.md").read_text(encoding="utf-8")
    lift = re.search(r"^## Lift\n(.*?)^## ", wiring, re.M | re.S).group(1)
    lift = markdown.markdown(lift, extensions=["tables"]).replace('href="docs/lift/structure.md"', 'href="#structure"')
    lift = lift.replace('href="docs/lift/README.md"', 'href="#design"')
    lift = lift.replace('src="docs/lift/images/', 'src="images/')
    lift = lift.replace('href="cad/', 'href="../../cad/')
    sections = [("design", article("README.md")), ("parts", basket()), ("fabrication", article("fabrication.md")), ("traction", article("traction.md")),
                ("structure", article("structure.md")), ("wiring", "<h1>Lift wiring</h1>" + lift)]
    content = "".join(f'<section id="{key}">{body}</section>' for key, body in sections)
    content = content.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
    style = """*{box-sizing:border-box}body{margin:0;background:#f8f8f4;color:#213735;font:17px/1.6 system-ui,sans-serif}
nav,main{max-width:1180px;margin:auto;padding:16px clamp(18px,4vw,58px)}nav{display:flex;gap:.4em 1.3em;flex-wrap:wrap;border-bottom:1px solid #bdc9c2}
h1,h2{font-family:Georgia,serif;line-height:1.13;font-weight:500;letter-spacing:-.02em}h1{font-size:clamp(32px,4.5vw,64px)}
h2{font-size:clamp(25px,3vw,36px);margin-top:1.2em}section{border-bottom:1px solid #bdc9c2;padding:.8rem 0 2rem}
p,li{max-width:85ch}a{color:#135e62;text-underline-offset:.2em}a:focus-visible{outline:2px solid #135e62}
p:has(>img){max-width:100%}img{display:block;max-width:100%;height:auto}table{border-collapse:collapse;font-size:.88rem;width:100%}
.scroll,pre{overflow:auto}th,td{padding:.6em .7em;vertical-align:top;text-align:left;border-bottom:1px solid #c4ceca}th{background:#e4ebe5}
pre{background:#e8eeea;padding:1em}code{font-size:.85em}"""
    links = [("index.html", "Gallery"), ("#design", "Design"), ("#parts", "Parts estimate"), ("#fabrication", "Blanks"), ("../footprint/index.html#balance", "Wheel loads"), ("#traction", "Earlier square study"),
             ("#structure", "Structure"), ("#wiring", "Wiring")]
    nav = "".join(f'<a href="{url}">{label}</a>' for url, label in links)
    html = ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" '
            'content="width=device-width,initial-scale=1"><title>LeGrosKiwi — engineering and procurement</title>'
            f'<style>{style}</style><nav aria-label="Chapters">{nav}</nav><main>{content}</main></html>\n')
    (DOC / "engineering.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
