"""Render README.md as a local article with native MP4 controls. Needs Markdown 3."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re

import markdown


ROOT = Path(__file__).resolve().parents[1]
CHAPTER_IMAGE = re.compile(
    r'<p><a href="(docs/story/[a-z]+)\.mp4"><img alt="([^"]*)" src="\1\.gif"\s*/></a></p>'
)


def chapter_video(match):
    path, description = match.groups()
    width, height = (1024, 688) if path.endswith("/park") else (1120, 630)
    return (f'<figure><video width="{width}" height="{height}" controls playsinline preload="none" poster="{path}.jpg" '
            f'aria-label="{description}"><source src="{path}.mp4" type="video/mp4">'
            f'<a href="{path}.mp4">Play the film</a>.</video></figure>')


class LocalReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src", "poster"} and value and not value.startswith(("https:", "#")):
                self.paths.add(value.split("#", 1)[0])


STYLE = """
*{box-sizing:border-box}
:root{color-scheme:light;--ink:#213438;--paper:#faf8f2;--line:#ccd4cd;--link:#046b69}
body{background:var(--paper);color:var(--ink);margin:0;font:18px/1.62 system-ui,sans-serif}
main{max-width:990px;margin:auto;padding:42px clamp(18px,4vw,50px) 64px}
h1,h2{font-family:Georgia,serif;font-weight:normal;line-height:1.1;letter-spacing:-.036em}
h1{font-size:clamp(46px,8.5vw,92px);margin:4px 0 18px}
h2{font-size:clamp(32px,5.5vw,54px);margin:1.1em 0 .48em;padding-top:.5em;border-top:1px solid var(--line)}
p{max-width:76ch;margin:.95em 0}
h1+p{font:clamp(21px,3vw,29px)/1.42 Georgia,serif;max-width:56ch}
a{color:var(--link);text-underline-offset:.16em;text-decoration-thickness:1px}
a:focus-visible,video:focus-visible{outline:3px solid var(--link);outline-offset:3px}
figure,p:has(>img){max-width:none;margin:1.15em 0}
img,video{display:block;width:100%;height:auto}
video{background:#263236;object-fit:contain}
p:has(>em:only-child){font-size:.92em;color:#4d5a58}
@media(max-width:560px){body{font-size:16px}main{padding-top:22px}}
@media print{body{background:white;color:black;font-size:10pt}main{padding:0}h2{break-after:avoid}figure,img{break-inside:avoid}}
"""


def main():
    source = (ROOT / "README.md").read_text(encoding="utf-8")
    article = markdown.markdown(source, extensions=["tables", "sane_lists"])
    article, count = CHAPTER_IMAGE.subn(chapter_video, article)
    if count != 5:
        raise ValueError(f"Expected five linked chapter animations in README.md, found {count}")
    # The engineering reader embeds each original Markdown chapter with a stable ID.
    for chapter in ("fit", "mass", "balance", "arm", "chassis", "docking", "motion", "cameras"):
        article = article.replace(f'href="docs/footprint/{chapter}.md"',
                                  f'href="docs/footprint/index.html#{chapter}"')
    article = article.replace('href="BOM.md"', 'href="instructions/shopping-list.html"')
    article = article.replace('<a href="README.html">Offline article and films</a> · ', '')
    title = escape(source.splitlines()[0].removeprefix("# "))
    document = (f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
                '<meta name="viewport" content="width=device-width, initial-scale=1">'
                f'<title>{title} · Build log</title><style>{STYLE}</style></head>'
                f'<body><main>{article}</main></body></html>\n')
    references = LocalReferences()
    references.feed(document)
    missing = sorted(p for p in references.paths if not (ROOT / p).is_file())
    if missing:
        raise FileNotFoundError("Missing README assets: " + ", ".join(missing))
    (ROOT / "README.html").write_text(document, encoding="utf-8")


if __name__ == "__main__":
    main()
