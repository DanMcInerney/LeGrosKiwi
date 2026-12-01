"""Create the side-lift blank list and nest the main aluminum plate stock in millimetres."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAD = ROOT / "cad/out/consumer-lift"
DOC = ROOT / "docs/lift"
KERF = 3.0
EDGE = 3.0
# Minimum supplied dimensions from Grainger 2ARH9 (width -0.084 in, length -3 in).
SHEET_WIDTH = (12 - .084) * 25.4
SHEET_LENGTH = 33 * 25.4


def nest(blanks):
    """Place rectangular blanks with kerf using maximal free rectangles. Rotation is allowed."""
    free = [(EDGE, EDGE, SHEET_WIDTH - 2*EDGE, SHEET_LENGTH - 2*EDGE)]
    placed = []
    for name, width, height in sorted(blanks, key=lambda b: -b[1]*b[2]):
        options = []
        for x, y, fw, fh in free:
            for w, h in [(width,height), (height,width)]:
                if w + KERF <= fw and h + KERF <= fh:
                    options.append(((y+h, x+w, y, x), x, y, w, h))
        if not options:
            raise ValueError(f"Stock sheet does not fit {name}")
        _, x, y, w, h = min(options)
        placed.append((name, x, y, w, h))
        right, top = x+w+KERF, y+h+KERF
        remaining = []
        for a, b, fw, fh in free:
            if x >= a+fw or right <= a or y >= b+fh or top <= b:
                remaining.append((a,b,fw,fh))
                continue
            if a < x: remaining.append((a,b,x-a,fh))
            if a+fw > right: remaining.append((right,b,a+fw-right,fh))
            if b < y: remaining.append((a,b,fw,y-b))
            if b+fh > top: remaining.append((a,top,fw,b+fh-top))
        free = [r for r in set(remaining) if not any(
            r != s and r[0]>=s[0] and r[1]>=s[1] and r[0]+r[2]<=s[0]+s[2] and r[1]+r[3]<=s[1]+s[3]
            for s in remaining)]
    return placed


def main():
    items = [p for p in json.loads((CAD/'geometry.json').read_text())['parts'] if p['custom']]
    blanks, lines = [], []
    for item in items:
        name = item['label']
        if name == 'deck':
            continue  # Deck geometry and its hole schedule belong to the selected chassis export.
        size = [round(b-a, 2) for a,b in zip(item['min_mm'], item['max_mm'])]
        if name in ('shelf_plate','carriage_plate','motor_lower_plate','motor_face_plate','chain_travel_clip') or name.startswith('arm_toe_clamp_'):
            w,h = sorted(size)[1:]
            blanks.append((name,w,h))
        elif name.startswith('block_spacer_'):
            for i in range(3):
                blanks.append((f'{name} layer {i+1}',size[1],size[2]))
        elif name.startswith('arm_heel_packer_'):
            for i in range(2):
                blanks.append((f'{name} layer {i+1}',size[0],size[1]))
        elif name == 'nut_housing_shim':
            # Reserve plate stock if this part is faced down on a mill.
            blanks.append((name,size[1],size[2]))
        dims = ' × '.join(f'{v:g}' for v in size)
        folder = '24x22' if name == 'motor_lower_plate' else 'consumer-lift/parts'
        lines.append(f'| [{name}](../../cad/out/{folder}/{name}.step) | {dims} |')
    placements = nest(blanks)
    for i, (_,x,y,w,h) in enumerate(placements):
        assert x >= EDGE and y >= EDGE and x+w <= SHEET_WIDTH-EDGE and y+h <= SHEET_LENGTH-EDGE
        for _,a,b,v,t in placements[:i]:
            assert x+w+KERF<=a+1e-6 or a+v+KERF<=x+1e-6 or y+h+KERF<=b+1e-6 or b+t+KERF<=y+1e-6
    cut = [f'| {i} | {n} | {x:g}, {y:g} | {w:g} × {h:g} |' for i,(n,x,y,w,h) in enumerate(placements,1)]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="870" height="338" viewBox="0 0 870 338" role="img" aria-labelledby="title desc">',
           '<title id="title">Plate cutting layout</title><desc id="desc">Numbered blanks on the minimum supplied 6061 aluminum sheet. Numbers match the blank table.</desc>',
           '<rect width="870" height="338" fill="#f8f9f7"/>',
           f'<g transform="translate(15,16)"><rect width="{SHEET_LENGTH:g}" height="{SHEET_WIDTH:g}" fill="#d7dedb" stroke="#496266"/>']
    for i,(name,x,y,w,h) in enumerate(placements,1):
        color = '#d6e9df' if 'spacer' in name else '#b2d1d2' if i < 7 else '#e9d8b9'
        height = min(10, .75*min(w,h))
        svg.extend([f'<rect x="{y:g}" y="{x:g}" width="{h:g}" height="{w:g}" fill="{color}" stroke="#344e50" stroke-width=".65"/>',
                    f'<text x="{y+h/2:g}" y="{x+w/2:g}" text-anchor="middle" dominant-baseline="central" font-family="sans-serif" font-size="{height:g}" fill="#203a3d">{i}</text>'])
    svg += ['</g></svg>']
    (DOC/'images/plate-stock.svg').write_text('\n'.join(svg)+'\n',encoding='utf-8')
    document = ['# Stock and fabrication references', '',
        'Stage 10 is a preliminary stock estimate. Fit the delivered hardware before drilling, tapping or ordering finished machining. '
        '[Current rectangular deck, hole schedule and assemblies](../../BUILD.md#layout)', '',
        'The ¼ in aluminum plate blank is 304.8 × 914.4 mm. The arrangement below fits the major flat plates, '
        'the moving chain anchor, twelve truck spacer layers, four heel-packer layers, both arm clamps and a blank for the nut-housing shim. '
        'Grainger specifies ±0.084 in width and ±3 in length. The layout fits the minimum 302.67 × 838.2 mm blank, '
        'using rectangular bounding stock, 3 mm between cuts and a 3 mm edge reserve. Check the actual '
        'saw kerf, workholding and edge finishing allowances. The nut-housing shim is faced to fit. Measure the arm '
        'plate and truck stack before sizing the shims. Other thin folded tabs, the structural angles, the sleeves '
        'and the steel parts need their own stock. [Supplier dimensions and tolerances](https://www.grainger.com/product/Aluminum-Plate-6061-2ARH9)', '',
        'The fixed overview camera mounts on the 6.35 mm motor support plate. Its two new Ø5.5 mm through-holes are at (112, −215) and (138, −215) mm in chassis x-forward, y-left coordinates. Transfer from the selected plate solid when marking the local blank. '
        'Print the ribbed bracket and check the delivered camera and cable before fastening it to the cap. The moving post and its socket are omitted. '
        '[Print the camera bracket (STL)](../../cad/out/24x22/overview_fixed_bracket.stl) · [Bracket STEP](../../cad/out/24x22/overview_fixed_bracket.step) · [Cap plate STEP](../../cad/out/24x22/motor_lower_plate.step)', '',
        '## Plate layout', '', '![Numbered rectangular blanks on the minimum-size ordered sheet](images/plate-stock.svg)', '',
        'Coordinates in millimetres from the top-left of the drawing. The table gives x across the short side (down in the picture), then y along the long side (to the right).', '',
        '| Drawing | Blank | x, y | Width × length |','|---:|---|---:|---:|', *cut, '',
        '## Individual part files', '', 'The three dimensions below are the installed chassis-axis extents x × y × z. '
        'These extents describe the finished solids and include any flanges or inclination. For a diagonal stay, '
        'measure the axis length in the STEP before sawing. For a bent or welded part, lay out its flat pattern or '
        'blanks from the profile and the chosen process. These local lift shapes carry over from the earlier assembly. '
        'For absolute placements and the fresh rectangular deck use the [selected mechanical STEP](../../cad/out/24x22/assembly-lowered.step). '
        '[Materials and purchase quantities](../../BOM.md#stage-10-lift-instructions-not-written-yet) · [Load checks](structure.md)', '',
        '| STEP file | Installed extents (mm) |','|---|---:|', *lines, '']
    (DOC/'fabrication.md').write_text('\n'.join(document),encoding='utf-8')


if __name__ == '__main__':
    main()
