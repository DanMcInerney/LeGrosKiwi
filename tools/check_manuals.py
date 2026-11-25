"""Check the build manuals in instructions/.

    uv run python tools/check_manuals.py

Fails (exit 1) and lists every problem if:
- a page uses an image that is missing or empty, not PNG/JPEG, wider than
  1600 px, or bigger than 250 KB (the limit has 5% slack: "about 250 KB");
- a local link or stylesheet points at a file that does not exist;
- a stage folder is not linked from instructions/index.html, or index.html
  links a stage folder that does not exist;
- a stage linked from index.html as ready has no picture, step list, check
  lines, test list, fault list or "not yet confirmed" box;
- anything is loaded from outside the folder: http(s) or protocol-relative
  URLs in src/href/url(), @import, <script>, <iframe>, <object>, <embed>,
  or a link that leaves instructions/.
Links to web pages in <a href> are not allowed either: the pages must work
offline, so name the source in the text instead.
"""
from __future__ import annotations

import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import unquote, urlparse

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "instructions")
MAX_WIDTH = 1600
MAX_KB = 250 * 1.05
STAGE_RE = re.compile(r"^stage-\d\d-[a-z0-9-]+$")


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.imgs, self.links, self.styles, self.bad_tags = [], [], [], []
        self.classes = []
        self.stage_items = []          # (href, li classes) for links inside ol.stages
        self._li = []
        self._in_stages = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        self.classes += [(tag, c) for c in cls]
        if tag in ("script", "iframe", "object", "embed", "base"):
            self.bad_tags.append(tag)
        if tag == "img":
            self.imgs.append(a.get("src", ""))
            if not a.get("alt"):
                self.bad_tags.append(f"img without alt: {a.get('src')}")
        if tag in ("a", "link"):
            self.links.append(a.get("href", ""))
        if tag in ("source", "video", "audio") and a.get("src"):
            self.links.append(a["src"])
        if "style" in a:
            self.styles.append(a["style"])
        if tag == "ol" and "stages" in cls:
            self._in_stages += 1
        if tag == "li" and self._in_stages:
            self._li.append(cls)
        if tag == "a" and self._in_stages and self._li:
            self.stage_items.append((a.get("href", ""), self._li[-1]))

    def handle_endtag(self, tag):
        if tag == "li" and self._in_stages and self._li:
            self._li.pop()
        if tag == "ol" and self._in_stages:
            self._in_stages -= 1

    def handle_data(self, data):
        pass


def external(url: str) -> bool:
    u = url.strip()
    return bool(re.match(r"^[a-z][a-z0-9+.-]*:", u, re.I) or u.startswith("//"))


def check_image(path: str, rel: str, problems: list):
    if not os.path.isfile(path):
        problems.append(f"missing image: {rel}")
        return
    size = os.path.getsize(path)
    if size == 0:
        problems.append(f"empty image: {rel}")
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
    if size / 1024 > MAX_KB:
        problems.append(f"{rel}: {size / 1024:.0f} KB, over about 250 KB")


def main() -> int:
    problems: list[str] = []
    pages = []
    for d, _, files in os.walk(MAN):
        if "__pycache__" in d:
            continue
        for f in files:
            if f.endswith(".html"):
                pages.append(os.path.join(d, f))
    images_checked = set()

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
            check_image(path, os.path.relpath(path, MAN), problems)
            images_checked.add(path)
        for href in p.links:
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
            linked = {}
            for href, cls in p.stage_items:
                folder = href.split("/")[0]
                linked[folder] = "coming" in cls
            folders = sorted(f for f in os.listdir(MAN) if STAGE_RE.match(f) and os.path.isdir(os.path.join(MAN, f)))
            for f in folders:
                if f not in linked:
                    problems.append(f"index.html: stage folder {f} is not linked from the stage list")
            for f in linked:
                if f not in folders:
                    problems.append(f"index.html: links stage {f}, which has no folder")
            if len(linked) != 11:
                problems.append(f"index.html: {len(linked)} stages in the list, expected 11")
            ready = [f for f, coming in linked.items() if not coming]
            for f in ready:
                sp = os.path.join(MAN, f, "index.html")
                if not os.path.isfile(sp):
                    continue
                q = Page()
                q.feed(open(sp, encoding="utf-8").read())
                have = set(c for _, c in q.classes)
                for need in ("hero", "steps", "step", "do", "check", "tests", "pass", "faults", "unconfirmed", "safety"):
                    if need not in have:
                        problems.append(f"{f}/index.html: marked ready but has no '{need}'")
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
