"""Build the offline engineering reader. Dependency: Markdown 3."""
from html import escape
from pathlib import Path
import re

import markdown


DOC = Path(__file__).resolve().parents[1] / "docs/footprint"
CHAPTERS = {"README": "Decision", "fit": "CAD layouts", "mass": "Mass ledger",
            "balance": "Wheel loads", "arm": "Arm torques", "chassis": "Chassis wiring",
            "docking": "Charging dock"}


def main():
    articles = []
    for slug in CHAPTERS:
        text = (DOC / (slug + ".md")).read_text(encoding="utf-8")
        body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists"])
        body = re.sub(r'href="(' + "|".join(CHAPTERS) + r')\.md"', r'href="#\1"', body)
        body = body.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
        articles.append(f'<article id="{slug}">{body}</article>')
    nav = " ".join(f'<a href="#{key}">{escape(name)}</a>' for key, name in CHAPTERS.items())
    css = """
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:#faf9f5;color:#1a3035;font:17px/1.58 system-ui,sans-serif}
header{border-bottom:1px solid #bfcbc7}nav,main{max-width:1140px;margin:auto;padding:18px clamp(18px,4vw,54px)}
nav{display:flex;flex-wrap:wrap;gap:6px 20px;align-items:center}nav strong{margin-right:auto}a{color:#006563;text-underline-offset:.17em}
article{padding:16px 0 34px;border-bottom:1px solid #bfcbc7}h1,h2,h3{line-height:1.15;letter-spacing:-.02em}
h1,h2{font-family:Georgia,serif;font-weight:500}h1{font-size:clamp(36px,5vw,65px);margin:.52em 0}
h2{font-size:clamp(26px,3.4vw,37px);margin-top:1.5em}p,li{max-width:88ch}p:has(img){max-width:100%}
img{width:auto;max-width:100%;height:auto;display:block}table{border-collapse:collapse;width:100%;font-size:.9em}
.scroll,pre{overflow-x:auto}td,th{text-align:left;vertical-align:top;padding:.58em .68em;border-bottom:1px solid #ced6d0}th{background:#e6ece6}
pre{background:#e9eeea;padding:1em}li+li{margin-top:.5em}a:focus-visible{outline:2px solid #006563}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}"""
    (DOC / "index.html").write_text(
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" '
        'content="width=device-width,initial-scale=1"><title>LeGrosKiwi · Chassis footprint study</title>'
        f'<style>{css}</style></head><body><header><nav aria-label="Engineering chapters">'
        f'<strong>LeGrosKiwi</strong>{nav}</nav></header><main>{"".join(articles)}</main></body></html>\n',
        encoding="utf-8")


if __name__ == "__main__":
    main()
