"""Bundle the build manuals for sharing.

Writes, from the pages under instructions/:

  instructions/all-stages.html   every ready stage on one page (pictures stay
                                 separate files, referenced by relative path)
  instructions/pdf/*.pdf         one printable PDF per ready stage, plus the
                                 overview (needs WeasyPrint)

Run from the repository root:

  uv run python tools/manual_bundle.py            # the one-page version
  uv run --with weasyprint python tools/manual_bundle.py --pdf

A stage counts as ready when its page has a step list.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "instructions"

EXTRA_CSS = """
nav.jump { position: sticky; top: 0; z-index: 5; background: #fff;
  border-bottom: 1px solid #ccc; padding: .4rem 0; margin: 0 0 1rem;
  display: flex; flex-wrap: wrap; gap: .3rem; font-size: .9rem; }
nav.jump a { padding: .15rem .5rem; border: 1px solid #bbb; border-radius: 1rem;
  text-decoration: none; white-space: nowrap; }
section.stage { border-top: 4px solid #222; margin-top: 3rem; padding-top: 1rem;
  scroll-margin-top: 3.5rem; }
.file-note { font-size: .9em; color: #555; }
@media print { nav.jump { display: none; } section.stage { break-before: page; } }
"""


def body_of(page: Path) -> str:
    text = page.read_text(encoding="utf-8")
    return text[text.index("<body>") + 6:text.index("</body>")]


def stage_dirs():
    return sorted(p for p in ROOT.glob("stage-*") if (p / "index.html").exists())


def ready(stage: Path) -> bool:
    return 'class="step"' in (stage / "index.html").read_text(encoding="utf-8")


def rewrite(html: str, here: str) -> str:
    """Make one page's links work from the top of instructions/, on one page.
    `here` is the page's folder ('' for the overview)."""
    prefix = here + "/" if here else ""
    # Pictures open in place: drop the link that wraps each one.
    html = re.sub(r'<a href="[^"#]*\.(?:png|jpe?g)">\s*(<img[^>]*>)\s*</a>', r"\1", html)
    html = html.replace("<img ", '<img loading="lazy" ')

    def fix(match):
        attr, url = match.group(1), match.group(2)
        if url.startswith(("#", "data:", "https://", "http://")):
            return match.group(0)
        path = (Path(prefix) / url).as_posix()
        parts = []
        for piece in path.split("/"):       # resolve ../ by hand
            if piece == "..":
                parts.pop()
            elif piece != ".":
                parts.append(piece)
        path = "/".join(parts)
        if attr == "href":
            if path == "index.html":
                return 'href="#top"'
            if path == "shopping-list.html":
                return 'href="#shopping"'
            stage = re.fullmatch(r"(stage-\d\d)[^/]*/index\.html", path)
            if stage:
                return f'href="#{stage.group(1)}"'
            if path.endswith("/corner-template.pdf"):
                return f'href="{path}"'
            return f'data-file="{path}"'
        return f'{attr}="{path}"'

    html = re.sub(r'\b(href|src)="([^"]*)"', fix, html)
    # Links to other files cannot open from the one-page version: name the file.
    html = re.sub(r'<a data-file="([^"]*)"[^>]*>(.*?)</a>',
                  r'\2 <span class="file-note">(file: <code>instructions/\1</code>)</span>',
                  html, flags=re.S)
    return html


def one_page() -> Path:
    stages = [s for s in stage_dirs() if ready(s)]
    nav = ['<a href="#top">Overview</a>', '<a href="#shopping">Shopping list</a>']
    sections = [f'<section class="stage" id="shopping">\n{rewrite(body_of(ROOT / "shopping-list.html"), "")}\n</section>']
    for stage in stages:
        key = stage.name[:8]                                   # stage-NN
        nav.append(f'<a href="#{key}">Stage {int(key[-2:])}</a>')
        sections.append(f'<section class="stage" id="{key}">\n'
                        f'{rewrite(body_of(stage / "index.html"), stage.name)}\n</section>')
    css = (ROOT / "style.css").read_text(encoding="utf-8") + EXTRA_CSS
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LeGrosKiwi build manual</title>
<style>
{css}
</style>
</head>
<body id="top">
<nav class="jump">{''.join(nav)}</nav>
{rewrite(body_of(ROOT / "index.html"), "")}
{chr(10).join(sections)}
</body>
</html>
"""
    out = ROOT / "all-stages.html"
    out.write_text(page, encoding="utf-8")
    return out


def pdfs():
    from weasyprint import HTML
    out = ROOT / "pdf"
    out.mkdir(exist_ok=True)
    made = []
    pages = [(ROOT / "index.html", "00-overview"), (ROOT / "shopping-list.html", "00-shopping-list")]
    pages += [(s / "index.html", s.name[6:]) for s in stage_dirs() if ready(s)]
    pdf_names = {page.as_uri(): f"{name}.pdf" for page, name in pages}
    corner = ROOT / "stage-04-deck-and-first-drive" / "corner-template.pdf"
    pdf_names[corner.as_uri()] = "04-corner-template-print-at-100-percent.pdf"
    for page, name in pages:
        target = out / f"{name}.pdf"
        document = HTML(filename=str(page)).render()
        for sheet in document.pages:
            for index, (kind, url, *area) in enumerate(sheet.links):
                if kind == "external" and url.startswith("file:"):
                    # WeasyPrint resolves manual links against the build machine.
                    # The PDF copies of these pages all live beside one another.
                    sheet.links[index] = (kind, pdf_names[url], *area)
        document.write_pdf(str(target))
        made.append(target)
    return made


if __name__ == "__main__":
    page = one_page()
    used = sorted(set(re.findall(r'src="([^"]+)"', page.read_text(encoding="utf-8"))))
    missing = [u for u in used if not (ROOT / u).exists()]
    print(f"{page.relative_to(ROOT.parent)}: {len(used)} pictures, {len(missing)} missing")
    for m in missing:
        print("  missing:", m)
    if "--pdf" in sys.argv:
        for target in pdfs():
            print(f"{target.relative_to(ROOT.parent)}: {target.stat().st_size // 1024} KB")
    sys.exit(1 if missing else 0)
