"""Tessellate the production STEP, the manual wheel assembly and the vendor DM visuals.

Meshes stay in millimetres in the lowered assembly's coordinate system.
The wheel's separate components retain axle-local meshes for the exploded view.
"""
import json
import re
from hashlib import file_digest

import numpy as np
import trimesh
from build123d import import_step

from render_consumer_lift import DATA, ROOT, arm_meshes, models, scenes
from render_footprint_compact import strap_at_eyes

LOWERED_STEP = ROOT / 'cad/out/24x22/assembly-lowered.step'


def step_digest(source):
    with source.open('rb') as stream:
        return file_digest(stream,'sha256').hexdigest()


def triangles(vertices, faces):
    return np.ascontiguousarray(np.asarray(vertices, dtype=np.float32)[np.asarray(faces)])


def tessellate(shape):
    vertices, faces = shape.tessellate(.30, .18)
    return triangles([tuple(v) for v in vertices], faces)


def moved(mesh, matrix):
    return np.asarray(mesh @ matrix[:3, :3].T + matrix[:3, 3], dtype=np.float32)


def cad_color(name, source):
    if name in ('deck', 'dock_baseboard'):
        return '#d9b579'
    if 'funnel' in name or 'battery_block' in name or 'battery_runner' in name:
        return '#cca268'
    if name == 'battery':
        return '#416174'
    if 'electronics_zone' in name:
        return '#90b8b3'
    if name.startswith(('upper_tray', 'shelf_')):
        return '#a7bec0'
    if name.startswith(('guide_block', 'dock_keel', 'connector_stand', 'dock_holder')):
        return '#b96537'
    if name.startswith(('hgr20_rail', 'rm1605')):
        return '#ccd9dd'
    return source.get('color', '#b1bdbe')


def build(work, source=LOWERED_STEP):
    digest = step_digest(source)
    base = json.loads((DATA / 'geometry.json').read_text())
    original = {p['label']: p for p in base['parts']}
    catalog = json.loads((ROOT / 'docs/footprint/fit.json').read_text())
    study = next(c for c in catalog['candidates'] if c['id'] == '24x22')
    positions = study['transforms_by_label']
    rows, arrays, bounds = [], {}, {}

    def add(name, group, color, mesh):
        key = str(len(rows))
        bounds = mesh.reshape(-1, 3)
        arrays[key] = mesh
        rows.append(dict(key=key, name=name, group=group, color=color,
                         lo=bounds.min(0).tolist(), hi=bounds.max(0).tolist()))

    print(f'Tessellating {source.name}', flush=True)
    compact = import_step(source)
    for part in compact.children:
        label = 'deck' if part.label == 'concept_deck' else part.label
        bb = part.bounding_box()
        bounds[label] = (np.array(tuple(bb.min)), np.array(tuple(bb.max)))
        if re.fullmatch(r'(wheel|wheel_pod|wheel_motor|motor_output|bearing|hub_adapter)_[0-3]', label):
            continue  # Use the identically placed manual wheel assembly below.
        row = original.get(label, {})
        color = cad_color(label,row)
        if label.startswith('overview_') and part.color is not None:
            color = '#' + ''.join(f'{round(255*c):02x}' for c in tuple(part.color)[:3])
        add(label, row.get('group', 'retained'), color, tessellate(part))

    print('Tessellating wheel, motor and bearing details', flush=True)
    # Build each named piece once in the axle frame. scenes.module supplies fastener positions.
    model = models
    pieces = {
        'pod': model.pod(), 'motor': model.motor(), 'bearing': model.bearing(), 'hub': model.hub(),
        'wheel': model.wheel(),
        'm5': scenes.screws_at(model.WHEEL_RING, model.m5x35(), model.WHEEL_IN + model.HUB_LEN),
        'm3': scenes.screws_at(model.OUT_RING, model.m3x25(), model.M3_SEAT),
        'inserts': scenes.screws_at(model.WHEEL_RING, model.insert_m5(), model.HUB_FACE, model.C['insert']),
        'csk': scenes.screws_at(model.MOUNT_RING, model.csk_m3(), -(model.K.CSK_POCKET[1] - .6)),
    }
    local = [(kind, color, tessellate(shape)) for kind, pieces_of_kind in pieces.items() for shape, color in pieces_of_kind]
    wheel_colors = {model.C['printed']: '#b96d43', model.C['printed2']: '#dca14f', model.C['roller']: '#3c494d'}
    for index in range(4):
        # Take the absolute axle line directly from the STEP used in this film.
        # In the local wheel CAD its origin is the inboard face of the bearing.
        bearing_center = np.mean(bounds[f'bearing_{index}'], axis=0)
        wheel_center = np.mean(bounds[f'wheel_{index}'], axis=0)
        axis = wheel_center - bearing_center
        axis /= np.linalg.norm(axis)
        c, s = axis[:2]
        point = bearing_center - axis * model.P.BRG_W/2
        transform = np.eye(4)
        transform[:3, :3] = [[c, -s, 0], [s, c, 0], [0, 0, 1]]
        transform[:3, 3] = point
        for kind, color, mesh in local:
            color = wheel_colors.get(color, color)
            add(kind, f'corner{index}', color, moved(mesh, transform))
            if index == 0:
                add(kind, 'axle', color, mesh)

    # Cell terminals, caps and strap are detailed guide geometry, located on the compact pack.
    battery = next(r for r in rows if r['name'] == 'battery')
    midpoint = (np.array(battery['lo']) + battery['hi']) / 2
    placement = np.array([midpoint[0] - model.P.BATT_CX, midpoint[1], battery['lo'][2] - model.P.DECK_TOP + model.P.AXLE_Z])
    battery_details = scenes.battery_box()[1:]
    battery_details += strap_at_eyes(bounds)
    for shape, color in battery_details:
        add('battery_detail', 'retained', color, tessellate(shape) + placement)

    print('Reading the Seeed arm and wrist-camera visuals', flush=True)
    mount = positions['seeed_base_plate']
    origin = np.array(base['arm_origin_mm']) + [mount['dx'], mount['dy'], mount['dz']]
    for visual in arm_meshes(include_wrist=True):
        raw = trimesh.load_mesh(visual['file'], process=False)
        low = np.asarray(visual['low'])
        mesh = moved(triangles(raw.vertices, raw.faces), low) * 1000 + origin
        add(visual['name'], 'vendor', visual['colour'], mesh)
        rows[-1]['link'] = visual['link']
    if digest != step_digest(source):
        raise RuntimeError(f'{source.name} changed during tessellation. Rerun with the completed export.')
    np.savez(work / 'story-meshes-new.npz', **arrays)
    (work / 'story-meshes-new.npz').replace(work / 'story-meshes.npz')
    metadata = dict(source=source.name, source_sha256=digest, parts=rows,
                    origin=origin.tolist(), envelope=study['envelopes']['folded'])
    temporary = work / 'story-scene-new.json'
    temporary.write_text(json.dumps(metadata))
    temporary.replace(work / 'story-scene.json')
    print(f'Prepared {len(rows)} mesh batches', flush=True)
