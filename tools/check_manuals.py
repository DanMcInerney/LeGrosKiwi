"""Check the build manuals in instructions/.

    uv run python tools/check_manuals.py

Fails (exit 1) and lists every problem if:
- a page uses an image that is missing or empty, exceeds the renderer's size
  budget, or is neither PNG/JPEG nor a self-contained SVG drawing;
- a local link or stylesheet points at a file that does not exist;
- a stage folder is not linked from instructions/index.html, or index.html
  links a stage folder that does not exist;
- a stage linked from index.html as ready has no picture, step list, check
  lines, test list, fault list or "not yet confirmed" box;
- a page loads resources from outside instructions/ or embeds active content.
The guide's optional HTTPS shopping links can be followed while online.
"""
from __future__ import annotations

import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse
from xml.etree import ElementTree

from PIL import Image

import make_bom
from guide.content import LATER, STAGES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "instructions")
# Match manual_render's output limits without loading its CAD dependencies.
MAX_WIDTH = 1600
MAX_KB = 480
STAGE_RE = re.compile(r"^stage-\d\d-[a-z0-9-]+$")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.imgs, self.links, self.styles, self.bad_tags = [], [], [], []
        self.classes = set()
        self.stage_items = []
        self._in_stages = False
        self._in_tests = False
        self.has_test_item = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        self.classes.update((tag, c) for c in cls)
        if tag in ("script", "iframe", "object", "embed", "base"):
            self.bad_tags.append(tag)
        if tag == "img":
            self.imgs.append(a.get("src", ""))
            if not a.get("alt"):
                self.bad_tags.append(f"img without alt: {a.get('src')}")
        if tag in ("a", "link"):
            self.links.append((tag, a.get("href", "")))
        if tag in ("source", "video", "audio") and a.get("src"):
            self.links.append((tag, a["src"]))
        if "style" in a:
            self.styles.append(a["style"])
        if tag == "ol" and "stages" in cls:
            self._in_stages = True
        if tag == "li" and self._in_stages:
            self.stage_items.append(("later" in cls, []))
        if tag == "a" and self._in_stages and self.stage_items:
            self.stage_items[-1][1].append(a.get("href", ""))
        if tag == "ul" and "tests" in cls:
            self._in_tests = True
        if tag == "li" and self._in_tests:
            self.has_test_item = True

    def handle_endtag(self, tag):
        if tag == "ol":
            self._in_stages = False
        if tag == "ul":
            self._in_tests = False


def external(url: str) -> bool:
    u = url.strip()
    return bool(re.match(r"^[a-z][a-z0-9+.-]*:", u, re.I) or u.startswith("//"))


def check_svg(path: str, rel: str, problems: list):
    try:
        with open(path, encoding="utf-8-sig") as svg:
            data = svg.read()
        root = ElementTree.fromstring(data)
    except (OSError, UnicodeError, ElementTree.ParseError) as e:
        problems.append(f"unreadable SVG {rel}: {e}")
        return
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        problems.append(f"{rel}: expected an SVG drawing")
        return
    if re.search(r"<\?xml-stylesheet|<!DOCTYPE", data, re.I):
        problems.append(f"{rel}: keep the SVG drawing self-contained")
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1].lower()
        if tag.startswith("animate") or tag in ("script", "foreignobject", "set", "iframe", "object", "embed"):
            problems.append(f"{rel}: not a static SVG drawing element: {tag}")
        for attr, value in element.attrib.items():
            name = attr.rsplit("}", 1)[-1].lower()
            if name.startswith("on") or (name in ("href", "src", "base") and not value.startswith("#")):
                problems.append(f"{rel}: not allowed in a static SVG drawing: {attr}")
        for value in (*element.attrib.values(), element.text or ""):
            urls = re.findall(r"url\s*\(([^)]*)\)", value, re.I)
            if "@import" in value.lower() or any(not u.strip().strip("\"'").startswith("#") for u in urls):
                problems.append(f"{rel}: external CSS reference in SVG")


def check_image(path: str, rel: str, problems: list):
    if not os.path.isfile(path):
        problems.append(f"missing image: {rel}")
        return
    size = os.path.getsize(path)
    if size == 0:
        problems.append(f"empty image: {rel}")
        return
    if size > MAX_KB * 1024:
        problems.append(f"{rel}: {size / 1024:.0f} KiB, over {MAX_KB} KiB")
    if path.lower().endswith(".svg"):
        check_svg(path, rel, problems)
        return
    try:
        with Image.open(path) as im:
            fmt, w = im.format, im.size[0]
    except Exception as e:
        problems.append(f"unreadable image {rel}: {e}")
        return
    if fmt not in ("PNG", "JPEG"):
        problems.append(f"{rel}: {fmt}, not PNG or JPEG")
    if w > MAX_WIDTH:
        problems.append(f"{rel}: {w} px wide, over {MAX_WIDTH}")


def main() -> int:
    problems: list[str] = []
    shopping_links = {row["link"] for row in make_bom.rows() if row["link"].startswith("https://")}
    pages = []
    for d, _, files in os.walk(MAN):
        if "__pycache__" in d:
            continue
        for f in files:
            if f.endswith(".html"):
                pages.append(os.path.join(d, f))
    images_checked = set()
    if os.path.join(MAN, "index.html") not in pages:
        problems.append("missing stage index: index.html")

    for page in sorted(pages):
        rel_page = os.path.relpath(page, MAN)
        text = open(page, encoding="utf-8").read()
        p = Page()
        p.feed(text)
        for t in p.bad_tags:
            problems.append(f"{rel_page}: not allowed: {t}")
        for m in re.finditer(r"@import|url\(\s*['\"]?\s*(https?:|//)", text, re.I):
            problems.append(f"{rel_page}: external CSS reference near '{m.group(0)}'")
        for s in p.styles:
            if re.search(r"url\(", s):
                problems.append(f"{rel_page}: url() in a style attribute")
        for src in p.imgs:
            if external(src):
                problems.append(f"{rel_page}: external image {src}")
                continue
            path = os.path.normpath(os.path.join(os.path.dirname(page), unquote(src)))
            if not path.startswith(MAN + os.sep):
                problems.append(f"{rel_page}: image outside instructions/: {src}")
                continue
            if path not in images_checked:
                check_image(path, os.path.relpath(path, MAN), problems)
                images_checked.add(path)
        for tag, href in p.links:
            if tag == "a" and href in shopping_links:
                continue
            if not href or href.startswith("#"):
                continue
            if external(href):
                problems.append(f"{rel_page}: external link {href}")
                continue
            target = os.path.normpath(os.path.join(os.path.dirname(page), unquote(urlparse(href).path)))
            if not target.startswith(MAN + os.sep):
                problems.append(f"{rel_page}: link leaves instructions/: {href}")
            elif not os.path.exists(target):
                problems.append(f"{rel_page}: broken link {href}")

        if rel_page == "index.html":
            ready = [st["dir"] for st in STAGES]
            written_links = [links for later, links in p.stage_items if not later]
            if written_links != [[f"{f}/index.html"] for f in ready]:
                problems.append("index.html: written stage links do not match the guide's stage list")
            later_links = [links for later, links in p.stage_items if later]
            if len(later_links) != len(LATER) or any(later_links):
                problems.append(f"index.html: expected {len(LATER)} unlinked later stages")
            folders = {f for f in os.listdir(MAN) if STAGE_RE.fullmatch(f) and os.path.isdir(os.path.join(MAN, f))}
            for f in sorted(folders.difference(ready)):
                problems.append(f"index.html: stage folder {f} is missing from the guide's stage list")
            for f in ready:
                sp = os.path.join(MAN, f, "index.html")
                if not os.path.isfile(sp):
                    problems.append(f"missing written stage: {f}/index.html")
                    continue
                q = Page()
                q.feed(open(sp, encoding="utf-8").read())
                for tag, cls in (("figure", "hero"), ("section", "step"), ("p", "do"), ("p", "check"),
                                 ("ul", "tests"), ("dl", "faults"), ("div", "unconfirmed"), ("div", "safety")):
                    if (tag, cls) not in q.classes:
                        problems.append(f"{f}/index.html: marked ready but has no {tag}.{cls}")
                if not q.has_test_item:
                    problems.append(f"{f}/index.html: marked ready but has no test list items")
                if not q.imgs:
                    problems.append(f"{f}/index.html: marked ready but has no pictures")

    # stylesheet
    css = open(os.path.join(MAN, "style.css"), encoding="utf-8").read()
    if re.search(r"@import|url\(", css):
        problems.append("style.css: @import or url() found; keep the stylesheet self-contained")
    if "break-inside: avoid" not in css:
        problems.append("style.css: no print rule keeping steps together")

    # every image file in the folder, used or not
    for d, _, files in os.walk(MAN):
        for f in files:
            if f.lower().endswith((".png", ".jpg", ".jpeg")):
                path = os.path.join(d, f)
                if path not in images_checked:
                    check_image(path, os.path.relpath(path, MAN), problems)
                    print(f"note: {os.path.relpath(path, MAN)} is not used by any page")

    print(f"{len(pages)} pages, {len(images_checked)} images used")
    if problems:
        print(f"{len(problems)} problem(s):")
        for x in problems:
            print("  " + x)
        return 1
    print("manuals: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
