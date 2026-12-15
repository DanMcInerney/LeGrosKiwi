"""Render the folded-yaw and startup study from the checked path and selected STEP.

Run `uv run --extra motion python tools/render_park.py` after generating the motion report.
Requires FFmpeg (on PATH or in FFMPEG) and the desktop OpenGL context used by
tools/render_story.py. Use --work to reuse a mesh cache and --proof to inspect
the layout at both stops, the ready turn and the end of the return.
"""
import argparse
from collections import ChainMap
from dataclasses import dataclass
from functools import lru_cache
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw

from render_story import PAPER, INK, MUTED, RULE, font
from story_camera import Camera, Studio, on_paper
from story_geometry import LOWERED_STEP, ROOT, build, moved, step_digest, triangles
from render_consumer_lift import arm_links
from footprint_motion_geometry import camera_geometry


SIZE = (1024, 688)
VIEW = (675, 442)
MAIN_XY = (13, 106)
INSET = (710, 159, 992, 405)
FPS = 24
ORANGE = '#b74e21'
TEAL = '#00746d'
ORANGE_RGB = (.96, .48, .23)
TEAL_RGB = (.18, .66, .60)
HEADER = font('serif', 45)
BODY = font('sans', 28)
SUB = font('sans', 24)
BIG = font('bold', 45)
LABEL = font('bold', 23)
SMALL = font('sans', 18)
MONO = font('mono', 18)
NEUTRAL = (0.,) * 6
IDENTITY = np.eye(4, dtype=np.float32)


@dataclass(frozen=True)
class Stop:
    q: tuple
    pair: tuple
    points: tuple
    contact: float
    gap: float
    names: tuple
    eye: tuple


@dataclass(frozen=True)
class Beat:
    start: float
    end: float
    q0: tuple
    q1: tuple
    look: str
    title: str
    caption: str
    stop: Stop | None
    former_post: tuple | None

    def pose(self, t):
        f = np.clip((t - self.start) / (self.end - self.start), 0, 1)
        f = f**3 * (10 - 15*f + 6*f*f)
        return tuple((1-f) * np.asarray(self.q0) + f * np.asarray(self.q1))


class Film:
    def __init__(self, studio, rows, origin):
        self.studio = studio
        self.origin = np.array(origin)
        self.folded = self.link_frames(NEUTRAL)
        self.inverse = {name: np.linalg.inv(tf) for name, tf in self.folded.items()}
        glass = next(r for r in rows if r['name'] == 'wrist_camera_lens_left')
        self.glass = np.r_[(np.asarray(glass['lo']) + glass['hi']) / 2, 1.]
        hand = next(r for r in rows if r['name'] == 'gripper_base_metal')
        self.hand = np.r_[(np.asarray(hand['lo']) + hand['hi']) / 2, 1.]
        overview = next(r for r in rows if r['name'] == 'overview_camera')
        self.overview = (np.asarray(overview['lo']) + overview['hi']) / 2

    def link_frames(self, q):
        _, links = arm_links(pose=np.radians(q), grip=0)
        for tf in links.values():
            tf[:3, 3] = self.origin + 1000 * tf[:3, 3]
        return links

    @lru_cache(maxsize=32)
    def transforms(self, q):
        return {name: (tf @ self.inverse[name]).astype(np.float32)
                for name, tf in self.link_frames(q).items()}

    def render(self, camera, q, select, tint):
        transforms = self.transforms(q)
        return on_paper(self.studio.render(camera, select,
            lambda r: transforms.get(r.get('link'), IDENTITY), tint), PAPER)

    @lru_cache(maxsize=2)
    def stop_inset(self, stop):
        aim = np.mean(stop.points, axis=0)
        camera = Camera(aim, stop.eye, 245)
        def only_pair(r):
            return collision_link(r, stop.pair[0]) or r['name'] == stop.pair[1]
        plate = self.render(camera, stop.q, only_pair,
                            lambda r: ORANGE_RGB if r.get('link') == stop.pair[0] else TEAL_RGB)
        mark(ImageDraw.Draw(plate), camera.project(aim, *VIEW), 20)
        return detail_crop(plate)

    def hand_inset(self, q):
        end = self.transforms(q)['end_link']
        glass, hand = (end @ self.glass)[:3], (end @ self.hand)[:3]
        # View in the end-link frame so the magnifier always sees the camera face.
        # The main view alongside retains the chassis frame throughout the move.
        camera = Camera((glass + hand)/2, end[:3, :3] @ np.array([1.2, -1.15, .65]), 305)
        def select(r):
            return r.get('link') in ('end_link', 'link6', 'finger_right_link', 'finger_left_link')
        plate = self.render(camera, q, select, lambda r: r['rgb'])
        point = np.array(camera.project(glass, *VIEW))
        d = ImageDraw.Draw(plate)
        mark(d, point, 15)
        return detail_crop(plate)

    def frame(self, t, beat):
        q = beat.pose(t)
        above = beat.look in ('plan', 'park_plan')
        if above:
            camera = Camera((75, 0, 350), (0, -.001, 1.), 1080)
        elif beat.look == 'turn':
            camera = Camera((66, -10, 586), (0, -.24, 1.), 1220)
        else:
            camera = Camera((60, -15, 620), (1.58, -.68, .54), 2070)
        stop = beat.stop
        def select(r):
            # The plan sections the tower above the folded arm to expose the
            # sweep. Keep both actual potential obstacles at their STEP XY.
            if r['group'] in ('axle', 'dock'):
                return False
            if not above:
                return True
            if above and r['lo'][2] > 640:
                return False
            if r['group'] == 'vendor' or r['name'] in ('deck', 'battery', 'shelf_plate', 'carriage_plate',
                'seeed_base_plate', 'rm1605_screw', 'drag_chain', 'overview_camera', 'overview_fixed_bracket'):
                return True
            return r['name'].startswith(('upright_', 'hgr20_rail', 'backstay_', 'guide_block', 'bearing_tie',
                'shelf_crossbeam_', 'shelf_long_beam_', 'motor_lower_plate')) or r['group'].startswith('corner')
        def tint(r):
            if stop:
                if collision_link(r, stop.pair[0]):
                    return ORANGE_RGB
                if r['name'] == stop.pair[1]:
                    return TEAL_RGB
            c = np.asarray(r['rgb'])
            if r['group'] == 'vendor' or r['group'] == 'arm':
                return c
            return .53 * c + .47 * np.array([.88, .89, .86])
        plate = self.render(camera, q, select, tint)
        if above:
            lens = (self.transforms(q)['end_link'] @ self.glass)[:3]
            callout(plate, camera.project(lens, *VIEW), 'Wrist camera', (45,35))
        if beat.former_post:
            callout(plate, camera.project(beat.former_post, *VIEW), 'Former camera post', (-220,-38))
        if beat.look == 'unfold':
            callout(plate, camera.project(self.overview, *VIEW), 'Fixed overview camera', (46,6))
        at_stop = stop and np.max(np.abs(np.subtract(q, stop.q))) < .05
        if at_stop:
            mark(ImageDraw.Draw(plate), camera.project(np.mean(stop.points, axis=0), *VIEW), 14)
        frame = Image.new('RGB', SIZE, PAPER)
        frame.paste(plate, MAIN_XY)
        draw = ImageDraw.Draw(frame)
        draw.text((28, 19), beat.title, font=HEADER, fill=INK)
        draw.text((32, 78), 'B601-DM CAD study   /   300 mm mount   /   Empty, closed gripper', font=SUB, fill=MUTED)
        draw.line((30, 111, 994, 111), fill=RULE, width=1)
        draw.line((692, 135, 692, 523), fill=RULE, width=1)
        if stop:
            frame.paste(self.stop_inset(stop), INSET[:2])
            draw.text((710, 125), f'Contact near {angle(stop.contact, 1)}', font=LABEL, fill=INK)
            draw.rectangle((710, 423, 726, 439), fill=ORANGE)
            draw.text((738, 417), stop.names[0], font=SUB, fill=INK)
            draw.rectangle((710, 462, 726, 478), fill=TEAL)
            draw.text((738, 456), stop.names[1], font=SUB, fill=INK)
            draw.text((710, 501), f'Shown at {angle(stop.q[0])} · {stop.gap:.1f} mm gap', font=SMALL, fill=MUTED)
        else:
            frame.paste(self.hand_inset(q), INSET[:2])
            draw.text((710, 125), 'On the wrist', font=LABEL, fill=INK)
            draw.text((710, 422), 'Gemini 305 camera', font=SUB, fill=INK)
            draw.text((710, 460), 'Fixed to the gripper', font=SMALL, fill=MUTED)
        draw.line((30, 548, 994, 548), fill=RULE, width=1)
        end = self.transforms(q)['end_link'] @ self.folded['end_link']
        reading = (f'Gripper tip  {end[2,3]:,.0f} mm high' if beat.look == 'unfold' else f'Base yaw  {angle(q[0], 1)}')
        draw.text((31, 560), reading, font=BIG, fill=INK)
        source = 'TOP VIEW · FRONT →' if above else 'ABOVE · FRONT →' if beat.look == 'turn' else 'CAD · TIME COMPRESSED'
        draw.text((992, 584), source,
                  font=MONO, anchor='rm', fill=MUTED)
        draw.text((32, 630), beat.caption, font=BODY, fill=INK)
        return frame


def angle(value, precision=0):
    value = round(float(value), precision)
    return (f'{value:+.{precision}f}' if value else f'{0:.{precision}f}').replace('-', '−') + '°'


def collision_link(row, link):
    # The wrist camera and cable have their own collision bodies on this link.
    return row.get('link') == link and not row['name'].startswith('wrist_')


def mark(draw, xy, radius):
    x, y = map(float, xy)
    box = (x-radius, y-radius, x+radius, y+radius)
    draw.ellipse(box, outline='#ffffff', width=5)
    draw.ellipse(box, outline='#243e3e', width=2)


def callout(plate, point, text, offset):
    x, y = point
    w = SMALL.getlength(text)+10
    tx = max(5,min(x+offset[0], plate.width-w-4))
    ty = max(6,min(y+offset[1], plate.height-28))
    d = ImageDraw.Draw(plate)
    line_end = tx if offset[0] > 0 else tx+w
    d.line((x,y,line_end,ty+9), fill='#ffffff', width=4)
    d.line((x,y,line_end,ty+9), fill=INK, width=2)
    d.ellipse((x-3,y-3,x+3,y+3), fill=INK, outline=PAPER)
    d.rounded_rectangle((tx-2,ty-3,tx+w,ty+23), radius=4, fill=PAPER)
    d.text((tx+3,ty), text, font=SMALL, fill=INK)


def detail_crop(plate):
    w, h = INSET[2]-INSET[0], INSET[3]-INSET[1]
    box_w = int(VIEW[1]*w/h)
    left = (VIEW[0]-box_w)//2
    return plate.crop((left, 0, left+box_w, VIEW[1])).resize((w,h), Image.Resampling.LANCZOS)


def prepare(work, checked_digest):
    manifest = work/'story-scene.json'
    digest = step_digest(LOWERED_STEP)
    if digest != checked_digest:
        raise ValueError('Regenerate the motion report for the selected lowered STEP before rendering')
    if not manifest.exists() or json.loads(manifest.read_text()).get('source_sha256') != digest:
        build(work, LOWERED_STEP)
    scene = json.loads(manifest.read_text())
    rows = scene['parts']
    # The working USB clearance is the same wrist-fixed allowance used by FCL.
    tether = dict(camera_geometry())['wrist_USB_allowance']
    tf = arm_links(pose=NEUTRAL, grip=0)[1]['end_link']
    tf[:3, 3] = 1000 * tf[:3, 3] + np.array(scene['origin'])
    extra = moved(triangles(tether.vertices, tether.faces), tf)
    rows.append(dict(key='usb', name='wrist_USB_allowance', group='vendor', link='end_link',
                     color='#465948', lo=extra.min(axis=(0,1)).tolist(), hi=extra.max(axis=(0,1)).tolist()))
    with np.load(work/'story-meshes.npz') as arrays:
        studio = Studio(rows, ChainMap({'usb':extra}, arrays), VIEW)
    return Film(studio, rows, scene['origin'])


def sequence(report):
    flows = report['trajectories']['300']
    folded = report['folded_yaw']['300']
    stops = folded['fixed']
    old = folded['stock']['negative']['contact']['inner']
    if old['pair'][1] != 'camera_post_2020_down':
        raise ValueError('Historical right-turn obstacle changed')
    old_point = tuple(old['points_mm'][1])
    tuck = flows['home_to_transport']
    rise = flows['transport_to_ready']
    if any(row['min_external']['mm'] <= 0 or row['min_self']['mm'] <= 0 for row in flows.values()):
        raise ValueError('The supplied low-mount trajectory includes a contact')
    home, park = tuple(tuck['start_q_deg']), tuple(tuck['end_q_deg'])
    ready = tuple(rise['end_q_deg'])
    if rise['start_q_deg'] != list(park) or home != NEUTRAL:
        raise ValueError('The checked initial and return waypoints no longer join')
    def folded_stop(side, names, eye):
        study = stops[side]
        clear = study['last_clear']
        if clear['mm'] <= 0 or clear['pair'] != study['contact']['outer']['pair']:
            raise ValueError('Expected a separated pose with the same limiting pair')
        q = (clear['yaw_deg'], *home[1:])
        return Stop(q, tuple(clear['pair']), tuple(map(tuple,clear['points_mm'])),
                    study['contact']['outer']['yaw_deg'], clear['mm'], names, eye)
    left = folded_stop('positive', ('Forearm', 'Inner mast upright'), (-1.2,-.2,.4))
    right = folded_stop('negative', ('Gripper body', 'Lift ball screw'), (-.2,-1.45,.45))
    if left.pair != ('link3','upright_1') or right.pair != ('end_link','rm1605_screw'):
        raise ValueError('Folded limiting parts changed; update the inset labels and cameras')
    turn = []
    tested = report['tested_catalog_ready_yaw_deg']
    proposed = report['proposed_ready_command_yaw_deg']
    for checked, command in zip(tested, proposed, strict=True):
        row = flows[f'ready_yaw_{checked:g}']
        extreme = row['end_q_deg']
        if (tuple(row['start_q_deg']) != ready or tuple(extreme[1:]) != ready[1:]
                or np.sign(command) != np.sign(extreme[0]) or abs(command) > abs(extreme[0])):
            raise ValueError('Expected a checked base-only sweep from the ready pose')
        turn.append((command, *extreme[1:]))
    beats = []
    def add(seconds, goal, look, title, caption, stop=None, former_post=None):
        start, q = (beats[-1].end, beats[-1].q1) if beats else (0., home)
        beats.append(Beat(start, start + seconds, q, goal, look, title, caption, stop, former_post))

    head = 'Turning from calibration home'
    left_caption = 'Turning left brings the folded elbow close to the inner upright.'
    add(1.7, home, 'plan', head, 'All six joints start at zero in the calibration fold.', left)
    add(1.6, left.q, 'plan', head, left_caption, left)
    add(1.8, left.q, 'plan', head, left_caption, left)
    right_head = 'Why it turns farther to the right'
    comparison = f'The former camera post touched the arm at {angle(old["yaw_deg"], 1)}.'
    right_caption = 'With the camera on the mast, the lift screw sets the limit.'
    add(1.0, home, 'plan', right_head, comparison, right, old_point)
    add(2.0, right.q, 'plan', right_head, comparison, right, old_point)
    add(1.8, right.q, 'plan', right_head, right_caption, right)
    add(1.7, home, 'plan', 'Return to zero', 'Bring base yaw back to zero to change the fold.', right)
    add(.5, home, 'unfold', 'Tuck the gripper for travel', 'The base joint stays centered as the gripper folds inside the deck.')
    add(2.4, park, 'unfold', 'Tuck the gripper for travel', 'The base joint stays centered as the gripper folds inside the deck.')
    add(1.1, park, 'unfold', 'Tuck the gripper for travel', 'The base joint stays centered as the gripper folds inside the deck.')
    add(3.1, ready, 'unfold', 'Raise the elbow before turning', 'Lift the gripper with the base joint still at zero.')
    add(.9, ready, 'unfold', 'Raise the elbow before turning', 'Lift the gripper with the base joint still at zero.')
    turn_head = 'Turn from the upright pose'
    def yaw_range(bounds):
        if bounds[0] == -bounds[1]:
            return f'±{bounds[1]:g}°'
        return f'{angle(bounds[0])} to {angle(bounds[1])}'
    turn_caption = f'Checked empty to {yaw_range(tested)}. Proposed first turns stop at {yaw_range(proposed)}.'
    add(2.1, turn[0], 'turn', turn_head, turn_caption)
    add(1., turn[0], 'turn', turn_head, turn_caption)
    add(1.8, ready, 'turn', turn_head, turn_caption)
    pickup = 'Off-axis pickups need their own reach and load checks.'
    add(1.8, turn[1], 'turn', turn_head, pickup)
    add(1.5, turn[1], 'turn', turn_head, pickup)
    add(1.9, ready, 'turn', 'Unwind, then fold for travel', 'Center the base joint before bringing the elbow down.')
    add(2.9, park, 'unfold', 'Unwind, then fold for travel', 'Reverse the checked path to the transport fold.')
    add(2.0, park, 'park_plan', 'Back over the deck', 'The transport fold keeps the arm inside the deck outline.')
    return beats


def encode(film, beats, out, ffmpeg):
    path = out/'park.mp4'
    with subprocess.Popen([ffmpeg, '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24',
            '-s', f'{SIZE[0]}x{SIZE[1]}', '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264',
            '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(path)],
            stdin=subprocess.PIPE) as writer:
        for i in range(round(beats[-1].end*FPS)):
            t = i/FPS
            beat = next(b for b in beats if t < b.end)
            writer.stdin.write(film.frame(t, beat).tobytes())
        writer.stdin.close()
        if writer.wait():
            raise RuntimeError('H.264 encoding failed')
    poster = next((b.start+b.end)/2 for b in beats if b.stop and b.q0 == b.q1 == b.stop.q)
    subprocess.run([ffmpeg, '-v', 'error', '-y', '-ss', str(poster), '-i', str(path), '-frames:v', '1',
                    '-q:v', '2', str(out/'park.jpg')], check=True)
    palette = ('fps=10,scale=720:-2:flags=lanczos,split[a][b];[a]palettegen=max_colors=160[p];'
               '[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle')
    subprocess.run([ffmpeg, '-v', 'error', '-y', '-i', str(path), '-filter_complex', palette, '-loop', '0',
                    str(out/'park.gif')], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, help='Reuse a selected-STEP geometry cache')
    parser.add_argument('--out', type=Path, default=ROOT/'docs/story')
    parser.add_argument('--proof', action='store_true', help='Write proof JPEGs instead of encoding the film')
    args = parser.parse_args()
    ffmpeg = os.environ.get('FFMPEG') or shutil.which('ffmpeg')
    if not ffmpeg and not args.proof:
        parser.error('Set FFMPEG or put FFmpeg on PATH')
    report = json.loads((ROOT/'docs/footprint/motion.json').read_text())
    beats = sequence(report)
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as scratch:
        work = args.work or Path(scratch)
        work.mkdir(parents=True, exist_ok=True)
        film = prepare(work, report['step_sha256'][LOWERED_STEP.name])
        try:
            if args.proof:
                for i, beat in enumerate(beats):
                    film.frame(beat.end, beat).save(args.out/f'park-proof-{i:02d}.jpg', quality=90)
                return
            with tempfile.TemporaryDirectory(prefix='.park-', dir=args.out) as staging:
                stage = Path(staging)
                encode(film, beats, stage, ffmpeg)
                for ext in ('.jpg', '.gif', '.mp4'):
                    (stage/('park'+ext)).replace(args.out/('park'+ext))
        finally:
            film.studio.close()


if __name__ == '__main__':
    main()
