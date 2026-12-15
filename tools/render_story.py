"""Render four silent CAD chapters, their looping GIFs and selected-frame posters.

From the project root with FFmpeg (libx264) on PATH:
    bash tools/fetch_vendor.sh --pinned
    uv sync --frozen
    uv run python tools/render_story.py
    uv run python tools/render_story.py --chapters wheel dock --work /path/to/cache

Requires the CAD dependencies in pyproject.toml, GLFW and PyOpenGL (installed
with MuJoCo), an OpenGL 2.1+ desktop, Pillow, and FFmpeg. Set FFMPEG to select
an executable. Exports go to docs/story. Each MP4 has a 1120 × 630 picture at
24 fps. The GIFs use 704 × 396 at 10 fps, and each JPEG is an encoded film frame.
The default temporary mesh cache is rebuilt on every invocation.

All four chapters use the final lowered STEP and the manual's dimensioned
wheel assemblies. The lift
carries Seeed's 34 URDF visuals on its separate base plate and the Gemini 305
wrist camera and its printed mount registered to the gripper. The dock cutaway uses the TE
reference envelope. The arrows mark available directions of float. Shot timing,
explode displacements and labels are defined below. Wheel reactions and the
contact-center spacing are read from the selected balance-24x22.json.
"""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import textwrap

import matplotlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from story_camera import Camera, Studio, on_paper
from story_geometry import LOWERED_STEP, ROOT, build, step_digest

SIZE = (1120, 630)
VIEW = (756, 475)
ORIGIN = (334, 79)
PAPER, INK, MUTED, ACCENT, RULE = '#f7f5ef', '#1e3536', '#455a59', '#9b4c2b', '#c8cbc1'
CHAPTERS = ('wheel', 'packing', 'lift', 'dock')
DURATION = {'wheel': 11., 'packing': 13., 'lift': 15., 'dock': 15.}
POSTER = {'wheel': 6.1, 'packing': 5., 'lift': 9., 'dock': 7.7}
FPS = 24
FONTS = Path(matplotlib.get_data_path()) / 'fonts/ttf'
ZERO = (0., 0., 0.)


def font(family, size):
    name = {'serif': 'DejaVuSerif', 'sans': 'DejaVuSans', 'bold': 'DejaVuSans-Bold', 'mono': 'DejaVuSansMono'}[family]
    return ImageFont.truetype(str(FONTS / (name + '.ttf')), size)


HEAD, BODY, META, TAG, SMALL = font('serif', 43), font('sans', 19), font('mono', 15), font('bold', 15), font('sans', 16)
WORDMARK = font('serif', 26)
LABEL = font('bold', 16)


def ease(t, start, end):
    q = np.clip((t - start) / (end - start), 0., 1.)
    return float(q * q * (3 - 2 * q))


def rgb(row):
    return row['rgb']


def zero(row):
    return ZERO


def is_base(row):
    return (row['group'] == 'retained' and not row['name'].startswith('overview_')) or row['group'].startswith('corner')


def bridge(name):
    return name.startswith(('shelf_long_beam_', 'shelf_crossbeam_', 'shelf_angle_', 'shelf_plate', 'shelf_end', 'crossing_', 'arm_toe', 'arm_heel', 'clamp_tap_'))


def lifting(row):
    return row['group'] in ('moving', 'arm', 'vendor')


def system(row):
    name = row['name']
    return (is_base(row) or row['group'] in ('arm', 'vendor') or name.startswith('overview_') or
            name.startswith(('upright_', 'hgr20_', 'backstay_', 'stay_foot_', 'guide_block', 'bearing_tie', '23HS30', 'motor_face', 'motor_lower'))
            or name in ('carriage_plate', 'rm1605_screw', 'DSG16H_housing', 'SFU1605_flanged_ballnut') or bridge(name))


def legend(draw, anchor, text, dx, dy, align='left'):
    """A short lead with a paper-backed label and a dot precisely on the geometry."""
    x, y = np.array(anchor) + ORIGIN
    end = (x + dx, y + dy)
    sign = 1 if align == 'right' else -1
    elbow = (end[0]+16*sign,end[1])
    line_end = (end[0]+6*sign,end[1])
    draw.line([(x, y), elbow, line_end], fill=INK, width=2)
    draw.ellipse([x-3, y-3, x+3, y+3], fill=ACCENT, outline=PAPER, width=1)
    box = draw.textbbox(end, text, font=LABEL, anchor='rm' if align == 'right' else 'lm')
    draw.rounded_rectangle((box[0]-4, box[1]-4, box[2]+4, box[3]+4), radius=3, fill=PAPER)
    draw.text(end, text, font=LABEL, fill=INK, anchor='rm' if align == 'right' else 'lm')


def dimension(draw, camera, left, right, label):
    a, b = [np.array(camera.project(p, *VIEW))+ORIGIN for p in (left, right)]
    draw.line([tuple(a), tuple(b)], fill=ACCENT, width=2)
    for x, y in (a, b):
        draw.line((x,y-6,x,y+6), fill=ACCENT, width=2)
    x, y = (a+b)/2
    draw.text((x,y-7), label, font=LABEL, fill=ACCENT, anchor='mb', stroke_width=2, stroke_fill=PAPER)


def load_scores():
    case = json.loads((ROOT/'docs/footprint/balance-24x22.json').read_text())['cases']['24x22']
    result = case['full_reach']
    return dict(parked=result['parked_scale_witness']['loads_N'], parked_min=result['nominal']['rest_lightest_N'],
                selected_stop=result['nominal']['level_stop_lightest_N'], halfspans=case['wheel_halfspans_mm'])


def scene(chapter, shot, t, scores):
    """Return camera, selection, displacements, caption and projected callouts."""
    transform, tint, annot, note = zero, rgb, None, None
    if chapter == 'wheel' and shot == 0:
        cam = Camera((0, 0, 95), (1.02, -1.36, .97), 920)
        select = lambda r: r['name'] == 'deck' or r['group'].startswith('corner')
        title, body = 'One drive at\neach corner', 'The 152 mm omni wheels mount in the deck’s 45° corner cuts.'
        distance = ease(t, .45, 2.45) * 48
        def transform(r):
            if r['group'] == 'corner3':
                return (distance, -distance, -distance*.26)
            return ZERO
    elif chapter == 'wheel':
        x = ease(t, 2.75, 5.2) * (1 - ease(t, 8.75, 10.6))
        cam = Camera((14, 0, 2), (.66, -1.48, .59), 505)
        select = lambda r: r['group'] == 'axle'
        offsets = {'motor': -143, 'pod': -57, 'bearing': 6, 'hub': 66, 'wheel': 150,
                   'csk': -64, 'm3': 75, 'inserts': 66, 'm5': 184}
        transform = lambda r: (offsets[r['name']]*x, 0, 0)
        title, body = 'Inside one\nwheel', 'The printed hub runs through a support bearing. The wheel’s midplane sits 28 mm outboard of the bearing’s center.'
        def annot(d):
            if x < .88:
                return
            labels = [('Motor', -27-143*x, 25, -18, -66), ('Pod', -30-57*x, -28, -16, 60),
                      ('Bearing', 3+6*x, 24, -42, -95), ('Hub', 8+66*x, -24, -15, 82),
                      ('Rollers', 42+150*x, 64, -40, -42)]
            for label, ax, az, dx, dy in labels:
                legend(d, cam.project((ax, 0, az), *VIEW), label, dx, dy)
    elif chapter == 'packing' and shot == 0:
        select = is_base
        a = ease(t, .55, 2.85) * (1-ease(t, 5.45, 6.8))
        b = ease(t, 1.4, 3.6) * (1-ease(t, 5.1, 6.65))
        cam = Camera((16-13*a,20-16*a,157+50*a), (.87, 1.23, .84), 965+253*a)
        def transform(r):
            name = r['name']
            if name in ('battery', 'battery_detail'):
                return (-23*a, 7*a, 122*a)
            if name == 'electronics_zone_left':
                return (25*b, 0, 63*b)
            if name in ('electronics_zone_right', 'upper_tray_reservation'):
                return (40*b, 0, 142*b)
            return ZERO
        title, body = 'A narrower\ndeck', 'The battery sits 60 mm left of center on two runners. Stacking the electronics frees up 2 inches of deck width.'
        note = ('Tray envelopes', '230 × 120 × 60 mm each')
        def annot(d):
            if b > .91:
                legend(d, cam.project((-151, 125, 469), *VIEW), 'Battery', -20, -44)
                legend(d, cam.project((146, 105, 417), *VIEW), 'Upper tray space', 12, -47)
                legend(d, cam.project((130, 115, 263), *VIEW), 'Lower tray space', 10, 37)
    elif chapter == 'packing':
        cam = Camera((0, 0, 138), (0, -.001, 1), 1020)
        select = is_base
        title, body = 'Which wheel\ngoes light?', 'With the arm mount at 900 mm and a 1.5 kg load at full reach to the front-right, the rear-left wheel carries the least weight.'
        note = ('Lightest wheel · nominal level model', f"Parked   {scores['parked_min']:.2f} N\nBraking at 0.5 m/s²   {scores['selected_stop']:.2f} N")
        def annot(d):
            x, y = scores['halfspans']
            for ax, ay, key in [(-x, y, 'RL'), (x, y, 'FL'), (-x, -y, 'RR'), (x, -y, 'FR')]:
                side = 1 if ax>0 else -1
                legend(d, cam.project((ax, ay, 0), *VIEW), f"{scores['parked'][key]:.0f} N",
                       70*side, -12 if ay>0 else 12, 'left' if side>0 else 'right')
            d.text((ORIGIN[0]+VIEW[0]/2, ORIGIN[1]+10), 'PARKED  /  NOMINAL WHEEL LOADS', font=META, fill=MUTED, anchor='mt')
            d.text((ORIGIN[0]+VIEW[0]-9, ORIGIN[1]+VIEW[1]/2), 'FRONT →', font=TAG, fill=MUTED, anchor='rm')
    elif chapter == 'lift' and shot == 0:
        cam = Camera((38, -15, 637), (.81, 1.95, .38), 2390)
        select = system
        travel = 600 * ease(t, .5, 3.55)
        transform = lambda r: (0,0,travel) if lifting(r) else ZERO
        title, body = 'The shoulder\nrides up', 'The B601-DM stays on its bridge as the carriage travels on the right side of the chassis.'
        note = ('Arm mounting height', '300 to 900 mm')
        def annot(d):
            legend(d,cam.project((206,25,300+travel),*VIEW),f'{round(300+travel)} mm',100,-13)
    elif chapter == 'lift' and shot == 1:
        cam = Camera((172, -94, 316), (.88, 1.6, .52), 965)
        def select(r):
            n=r['name']
            return n.startswith(('hgr20_rail', 'upright_', 'guide_block_', 'block_spacer_')) or n in ('carriage_plate','rm1605_screw','DSG16H_housing','SFU1605_flanged_ballnut') or bridge(n)
        x = ease(t, 5.05, 7.15)
        def transform(r):
            n = r['name']
            if n.startswith(('upright_', 'hgr20_rail')):
                return (-155*x, 0, 0)
            if n in ('rm1605_screw','DSG16H_housing','SFU1605_flanged_ballnut'):
                return (-74*x, -29*x, 0)
            if bridge(n):
                return (221*x, 28*x, 0)
            if n == 'carriage_plate':
                return (78*x, 0, 0)
            return ZERO
        title, body = 'Behind the\ncarriage', 'Four guide blocks ride on two rails. A ball screw drives the plate carrying the arm bridge.'
        def annot(d):
            if x < .92:
                return
            legend(d, cam.project((80-155, -105, 468), *VIEW), 'Rail', 54, -34)
            legend(d, cam.project((101-74, -155-29, 505), *VIEW), 'Screw', -14, -46, 'right')
            legend(d, cam.project((106, -107, 375), *VIEW), 'Block', -25, -49, 'right')
            legend(d, cam.project((248+221, 75+28, 298), *VIEW), 'Bridge', -33, -60)
    elif chapter == 'lift':
        cam = Camera((195, 23, 449), (.02, -1, .17), 709)
        select = lambda r: r['group'] in ('vendor', 'arm')
        title, body = 'The elbow\nfolds back', 'The folded upper arm reaches 273 mm behind its base. Putting the mast to one side keeps this space clear.'
        def annot(d):
            dimension(d, cam, (-67,25,603), (206,25,603), '273 mm behind base')
            for x,z in [(-67,443),(206,389)]:
                a,b = [np.array(cam.project((x,25,h), *VIEW))+ORIGIN for h in (z,603)]
                for f in np.arange(.05, .98, .12):
                    d.line([tuple(a+(b-a)*f),tuple(a+(b-a)*min(f+.065,.98))], fill=ACCENT,width=1)
    elif chapter == 'dock' and shot == 0:
        cam = Camera((-27, -29, 170), (-.72, -1.38, .72), 1090)
        select = lambda r: r['group']=='dock' or is_base(r)
        approach = 140 - 72*ease(t,.45,3.2)
        transform = lambda r: (approach,0,0) if r['group']!='dock' else ZERO
        title, body = 'Reverse into\nthe guides', 'A fixed station catches the keel under the rear deck. The two wooden guides narrow toward the connector.'
    elif chapter == 'dock' and shot == 1:
        cam = Camera((-294, -20, 116), (.68, -1.19, .74), 622)
        select = lambda r: r['group']=='dock' or r['name'] in ('robot_connector_flange','robot_connector_body','dock_keel')
        approach = 68 * (1-ease(t,4.2,8.1))
        transform = lambda r: (approach,0,0) if r['group']!='dock' else ZERO
        title, body = 'The final\napproach', 'The keel follows the inner guide faces. Tapering their outer tips gives the rear wheel pods room to pass.'
        note = ('Distance to modeled seat', f'{round(approach)} mm')
        def annot(d):
            legend(d, cam.project((-278+approach, -13, 111), *VIEW), 'Keel', 85, -30)
            legend(d, cam.project((-242, -77, 98), *VIEW), 'Guide', 89, 46)
            legend(d, cam.project((-330, -41, 221), *VIEW), 'Station plate', -22, -62, 'right')
    else:
        cam = Camera((-325, 0, 124), (1,-.21,.18), 525)
        select = lambda r: r['group']=='dock'
        title, body = 'At the\ndock face', 'The plug needs room to float sideways and vertically. A separate seat switch would confirm docking before charging.'
        note = ('Connector shown', 'TE reference geometry')
        def annot(d):
            def pixel(pt):
                return np.array(cam.project(pt,*VIEW))+ORIGIN
            center = pixel((-325,0,190))
            for vector,dist in [(np.array((0,1,0)),39),(np.array((0,0,1)),35)]:
                for sign in (-1,1):
                    end = pixel(np.array((-325,0,190))+sign*dist*vector)
                    axis = (end-center) / np.linalg.norm(end-center)
                    perp = np.array([-axis[1],axis[0]])
                    d.line([tuple(center),tuple(end)],fill=PAPER,width=4)
                    d.polygon([tuple(end),tuple(end-10*axis+5*perp),tuple(end-10*axis-5*perp)],fill=PAPER)
            legend(d,cam.project((-325,40,190),*VIEW),'Plug float',41,-32)
    return cam, select, transform, tint, title, body, note, annot


def frame(studio, chapter, shot, t, scores):
    cam, select, shift, tint, headline, copy, note, annot = scene(chapter, shot, t, scores)
    im = Image.new('RGB', SIZE, PAPER)
    im.paste(on_paper(studio.render(cam,select,shift,tint),PAPER), ORIGIN)
    draw = ImageDraw.Draw(im)
    draw.text((38, 23), 'LeGrosKiwi', font=WORDMARK, fill=INK)
    draw.text((1082, 41), 'MECHANICAL STUDY', fill=MUTED, font=META, anchor='rm')
    draw.line((38,69,1082,69), fill=RULE)
    sections = dict(wheel='Wheel module', packing='Chassis layout', lift='Side-mounted lift', dock='Passive dock')
    draw.text((39,111), sections[chapter].upper(), font=TAG, fill=ACCENT)
    draw.multiline_text((36,150), headline, font=HEAD, fill=INK, spacing=-1)
    draw.multiline_text((39,277), '\n'.join(textwrap.wrap(copy, 26)), font=BODY, fill=INK, spacing=8)
    if note:
        draw.line((39,455,77,455),fill=ACCENT,width=2)
        draw.text((39,469), note[0], font=SMALL, fill=MUTED)
        draw.multiline_text((39,493), note[1], font=LABEL, fill=INK, spacing=5)
    if annot:
        annot(draw)
    if chapter == 'lift' and shot in (0,2):
        name,label,dx,dy,align = ('overview_camera','Fixed overview camera',-59,-21,'right') if shot==0 else ('wrist_camera_lens_left','Wrist camera',31,-33,'left')
        part = next(r for r in studio.rows if r['name']==name)
        center = np.mean([part['lo'],part['hi']],axis=0)
        legend(draw,cam.project(center,*VIEW),label,dx,dy,align)
    # The line below the viewport also masks intentionally sectioned long rails.
    draw.line((38,563,1082,563),fill=RULE)
    draw.text((39,585), '24 × 22 in chassis', font=SMALL, fill=MUTED)
    feet = {'wheel':('Deck and wheel pods','Axle assembly'), 'packing':('Battery and tray reservations','Nominal roller contacts'),
            'lift':('600 mm modeled travel','Lower carriage detail','Factory zero-joint fold'), 'dock':('Rear approach','Guide and connector cutaway','Station face view')}
    footer = feet[chapter][shot]
    if chapter=='packing' and shot==1:
        x, y = scores['halfspans']
        footer = f'{2*x:.1f} × {2*y:.1f} mm between nominal wheel contacts'
    draw.text((1082,585), footer, font=SMALL, fill=MUTED, anchor='ra')
    return im


CUTS = {'wheel':(2.45,), 'packing':(6.9,), 'lift':(4.55,10.15), 'dock':(3.7,10.)}


def film_frame(studio, chapter, t, scores):
    shot = 0
    for cut in CUTS[chapter]:
        if t < cut:
            break
        if t < cut+.38:
            before = frame(studio,chapter,shot,t,scores)
            after = frame(studio,chapter,shot+1,t,scores)
            blend = ease(t,cut,cut+.38)
            # Only the camera plate dissolves. Cut typography cleanly so a
            # paused frame still has a single readable caption.
            panel = (ORIGIN[0],ORIGIN[1],ORIGIN[0]+VIEW[0],ORIGIN[1]+VIEW[1])
            page = (before if blend < .5 else after).copy()
            page.paste(Image.blend(before.crop(panel),after.crop(panel),blend),ORIGIN)
            return page
        shot += 1
    return frame(studio,chapter,shot,t,scores)


def render(chapter, out, studio, ffmpeg, scores, preview=False):
    if preview:
        times = {'wheel':[0,3.7,6.1,10.9], 'packing':[0,5,8,12], 'lift':[0,4,9,13], 'dock':[0,5,7.7,11]}
        for t in times[chapter]:
            film_frame(studio,chapter,t,scores).save(out/f'{chapter}-{t}.jpg', quality=90)
        return
    path = out / (chapter + '.mp4')
    cmd = [ffmpeg,'-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{SIZE[0]}x{SIZE[1]}',
           '-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(path)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as encoder:
        for i in range(round(DURATION[chapter]*FPS)):
            im = film_frame(studio,chapter,i/FPS,scores)
            encoder.stdin.write(im.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('The H.264 encoder failed.')
    # Extract posters from the exact encoded chapter.
    subprocess.run([ffmpeg,'-v','error','-y','-ss',str(POSTER[chapter]),'-i',str(path),'-frames:v','1',
                    '-q:v','3',str(out/(chapter+'.jpg'))],check=True)
    filters = 'fps=10,scale=704:396:flags=lanczos,split[a][b];[a]palettegen=max_colors=128:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle'
    subprocess.run([ffmpeg,'-v','error','-y','-i',str(path),'-filter_complex',filters,'-loop','0',str(out/(chapter+'.gif'))],check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chapters',nargs='+',choices=CHAPTERS,default=CHAPTERS)
    parser.add_argument('--out',type=Path,default=ROOT/'docs/story')
    parser.add_argument('--work',type=Path,help='Reuse prepared geometry; delete the two story cache files after changing a source mesh.')
    parser.add_argument('--preview',action='store_true',help='Write four proof frames per chapter to --out.')
    args = parser.parse_args()
    ffmpeg = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not ffmpeg and not args.preview:
        parser.error('Set FFMPEG or put ffmpeg on PATH.')
    args.out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = args.work or Path(tmp)
        scores = load_scores() if 'packing' in args.chapters else {}
        cache = work/LOWERED_STEP.stem
        cache.mkdir(parents=True,exist_ok=True)
        manifest = cache/'story-scene.json'
        stored = json.loads(manifest.read_text()) if manifest.is_file() else {}
        if stored.get('source_sha256') != step_digest(LOWERED_STEP) or not (cache/'story-meshes.npz').is_file():
            build(cache,LOWERED_STEP)
            stored = json.loads(manifest.read_text())
        with np.load(cache/'story-meshes.npz') as data:
            studio = Studio(stored['parts'],data,VIEW)
        try:
            for chapter in args.chapters:
                print('Rendering',chapter,flush=True)
                if args.preview:
                    render(chapter,args.out,studio,ffmpeg,scores,True)
                    continue
                with tempfile.TemporaryDirectory(prefix='.film-',dir=args.out) as staging:
                    destination = Path(staging)
                    render(chapter,destination,studio,ffmpeg,scores)
                    for ext in ('.jpg','.gif','.mp4'):
                        name = chapter + ext
                        (destination/name).replace(args.out/name)
        finally:
            studio.close()


if __name__ == '__main__':
    main()
