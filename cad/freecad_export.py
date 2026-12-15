"""Convert a named STEP assembly to a same-stem FreeCAD document.

Run with FreeCAD's bundled Python. For example, from cad/out/consumer-lift:
    <FreeCAD>/bin/python.exe ../../freecad_export.py assembly-low.step
    <FreeCAD>/bin/python.exe ../../freecad_export.py assembly-low.step --arm-reference private/arm-low.npz --output robot-folded.FCStd
The second invocation includes the arm's colored reference meshes in the native file.
Change the design dimensions in the Python CAD generator to regenerate named solids.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile


def components(document):
    """Record each component's identity, volume, assembled position, and color."""
    records = []
    for obj in document.Objects:
        if not obj.isDerivedFrom("Part::Feature"):
            continue
        shape = obj.Shape
        if not obj.Label or shape.isNull() or not shape.Solids or not shape.isValid():
            raise ValueError(f"Invalid solid component: {obj.Label!r}")
        local_center = obj.Placement.inverse().multVec(shape.CenterOfMass)
        assembled_center = obj.getGlobalPlacement().multVec(local_center)
        center = tuple(round(value, 4) for value in assembled_center)
        color = tuple(round(channel * 255) for channel in obj.ViewObject.ShapeColor)
        records.append((obj.Label, len(shape.Solids), round(shape.Volume, 3), center, color,
                        obj.ViewObject.Visibility))
    if not records:
        raise ValueError("The assembly contains no solid components")
    return sorted(records)


def arm_meshes(reference, app):
    import Mesh
    if reference.suffix.lower() == ".fcstd":
        source = app.openDocument(str(reference))
        try:
            for obj in source.Objects:
                if obj.isDerivedFrom("Mesh::Feature"):
                    yield obj.Label, obj.Mesh.copy(), tuple(obj.ViewObject.ShapeColor)[:3]
        finally:
            app.closeDocument(source.Name)
    else:
        import numpy as np
        with np.load(reference, allow_pickle=False) as arrays:
            for key in sorted(arrays.files):
                if key.endswith("__vertices"):
                    label = key.removesuffix("__vertices")
                    yield (label, Mesh.Mesh(arrays[key][arrays[label + "__faces"]].tolist()),
                           tuple(float(channel) / 255 for channel in arrays[label + "__color"][:3]))


def add_arm_reference(document, reference, manifest, offset, app, wrist):
    data = json.loads(manifest.read_text(encoding="utf-8"))
    group_by_label = {part["label"]: part["group"] for part in data["parts"]}
    group_titles = {"fixed": "Fixed mast and drive", "moving": "Moving carriage and arm shelf",
                    "retained": "Chassis and electronics", "dock": "Charging dock",
                    "arm": "Arm mounting geometry"}
    roots = [obj for obj in document.RootObjects if obj.TypeId == "App::Part"]
    if len(roots) == 1:
        root = roots[0]
        containers = {}
        for obj in root.Group:
            # FreeCAD suffixes duplicate labels on compound products such as the E-stop.
            category = group_by_label.get(obj.Label) or group_by_label.get(obj.Name)
            if category not in group_titles:
                continue
            if category not in containers:
                container = document.addObject("App::Part", "AssemblySection")
                container.Label = group_titles[category]
                root.addObject(container)
                containers[category] = container
            containers[category].addObject(obj)
    for obj in document.Objects:
        if group_by_label.get(obj.Label) == "arm":
            obj.ViewObject.Visibility = False

    group = document.addObject("App::DocumentObjectGroup", "ArmReference")
    group.Label = "Seeed reBot B601-DM arm (reference meshes)"
    removed = 0
    for label, mesh, color in arm_meshes(reference, app):
        if wrist and label == "arm_wrist_camera_envelope":
            removed += 1
            continue
        mesh.translate(*offset)
        obj = document.addObject("Mesh::Feature", label)
        obj.Label = label
        obj.Mesh = mesh
        obj.ViewObject.ShapeColor = color
        group.addObject(obj)
    if not group.Group:
        raise ValueError(f"No arm mesh data in {reference}")
    if wrist and removed != 1:
        raise ValueError("The source must contain exactly one legacy wrist camera envelope")


def add_wrist_camera(document, path, app):
    """Embed the original mount solid and Orbbec's camera meshes at the DM wrist."""
    import numpy as np
    import Part
    with np.load(path, allow_pickle=False) as arrays:
        data = json.loads(arrays["metadata"].item())
    group = document.addObject("App::DocumentObjectGroup", "WristCamera")
    group.Label = "Gemini 305 wrist camera"
    source = Path(data["bracket_step"])
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != data["bracket_sha256"]:
        raise ValueError("The wrist mount STEP differs from the pinned Seeed file")
    bracket = document.addObject("Part::Feature", "wrist_camera_bracket")
    bracket.Shape = Part.read(str(source))
    bracket.Placement = app.Placement(app.Matrix(*np.asarray(data["bracket_to_world_mm"]).flat))
    bracket.ViewObject.ShapeColor = tuple(data["bracket_color"])
    group.addObject(bracket)
    bb = bracket.Shape.optimalBoundingBox(False)
    bounds = [[bb.XMin, bb.YMin, bb.ZMin], [bb.XMax, bb.YMax, bb.ZMax]]
    if not np.allclose(bounds, data["posed_bracket_mesh_bounds_mm"], atol=.02, rtol=0):
        raise ValueError(f"The original STEP and wrist-mounted bracket mesh disagree: {bounds}")
    labels = set()
    for label, mesh, color in arm_meshes(path, app):
        item = document.addObject("Mesh::Feature", label)
        item.Mesh = mesh
        item.ViewObject.ShapeColor = color
        group.addObject(item)
        labels.add(label)
    if labels != {"wrist_camera_housing", "wrist_camera_rear_cover", "wrist_camera_lens_left", "wrist_camera_lens_right"}:
        raise ValueError("Incomplete wrist camera geometry")
    return {"WristBracketSHA256": digest, "WristBracketSource": data["source_url"], "WristCameraSource": data["camera_source_url"],
            "WristCameraCredit": "Seeed Studio D405/305 mount, CERN-OHL-W-2.0; Orbbec Gemini 305 meshes, Apache-2.0",
            "WristCameraOpticalFrame_mm": json.dumps(data["optical_to_world_mm"])}


def reference_signature(document):
    records = []
    for obj in document.Objects:
        if not obj.isDerivedFrom("Mesh::Feature"):
            continue
        mesh = obj.Mesh
        if not mesh.CountFacets:
            raise ValueError(f"Empty mesh: {obj.Label}")
        bb = mesh.BoundBox
        bounds = tuple(round(v, 3) for v in (bb.XMin, bb.YMin, bb.ZMin, bb.XMax, bb.YMax, bb.ZMax))
        color = tuple(round(channel * 255) for channel in obj.ViewObject.ShapeColor)
        records.append((obj.Label, mesh.CountFacets, bounds, color))
    return sorted(records)


def robot_envelope(document):
    """Measure on-robot geometry in the saved pose, including the arm and wrist optics."""
    import numpy as np
    xy = []
    dock = next(obj for obj in document.Objects if obj.Label == "Charging dock")
    dock_objects = set(dock.OutListRecursive)
    for obj in document.Objects:
        if obj in dock_objects:
            continue
        if obj.isDerivedFrom("Mesh::Feature"):
            vertices = obj.Mesh.Topology[0]
        elif obj.isDerivedFrom("Part::Feature"):
            vertices = obj.Shape.tessellate(.1)[0]
        else:
            continue
        placement = obj.getGlobalPlacement().multiply(obj.Placement.inverse())
        xy.extend((v.x, v.y) for v in (placement.multVec(point) for point in vertices))
    points = np.asarray(xy)
    low, high = points.min(axis=0), points.max(axis=0)
    aperture = {}
    for yaw in (1, 3, 5):
        angle = np.radians(yaw)
        aperture[str(yaw)] = round(float(max(np.ptp(points @ [s*np.sin(angle), np.cos(angle)]) for s in (-1, 1))), 3)
    return dict(xy_bounds_mm=np.concatenate([low, high]).round(3).tolist(),
                length_mm=round(float(high[0]-low[0]), 3), width_mm=round(float(high[1]-low[1]), 3),
                centered_turn_diameter_mm=round(float(2*np.linalg.norm(points, axis=1).max()), 3),
                yaw_aperture_worst_of_both_signs_mm=aperture)


def convert(source, reference, output, app, gui, importer, manifest=None, offset=(0, 0, 0), wrist=None, report=None):
    if not source.is_file() or source.suffix.lower() not in (".step", ".stp"):
        raise ValueError(f"Expected a STEP file: {source}")
    target_dir = reference.parent if reference else source.parent
    target = output or target_dir / source.with_suffix(".FCStd").name
    if target.suffix.lower() != ".fcstd":
        raise ValueError(f"Expected a FreeCAD output filename: {target}")
    document = app.newDocument("Assembly")
    with tempfile.TemporaryDirectory(dir=target.parent) as directory:
        candidate = Path(directory) / target.name
        try:
            importer.insert(str(source), document.Name)
            metadata = {"MechanicalSource": Path(os.path.relpath(source, target.parent)).as_posix(),
                        "MechanicalSourceSHA256": hashlib.sha256(source.read_bytes()).hexdigest()}
            if reference:
                add_arm_reference(document, reference, manifest or source.with_name("geometry.json"), offset, app, wrist)
                metadata["ArmReferenceSHA256"] = hashlib.sha256(reference.read_bytes()).hexdigest()
                metadata["ArmCredit"] = "Seeed Studio reBot-DevArm B601-DM, CERN-OHL-W-2.0"
                metadata["ArmSource"] = "https://github.com/Seeed-Projects/reBot-DevArm"
                if any(offset):
                    metadata["ArmReferenceOffset_mm"] = ", ".join(map(str, offset))
            if wrist:
                metadata.update(add_wrist_camera(document, wrist, app))
            document.Meta = metadata
            document.recompute()
            expected = components(document)
            expected_meshes = reference_signature(document)
            app.setActiveDocument(document.Name)
            view = gui.activeDocument().activeView()
            view.setAnimationEnabled(False)
            view.viewAxonometric()
            view.fitAll()
            document.saveAs(str(candidate))
        finally:
            app.closeDocument(document.Name)
        reopened = app.openDocument(str(candidate))
        try:
            if components(reopened) != expected or reference_signature(reopened) != expected_meshes:
                raise ValueError(f"Components changed during the native save: {candidate}")
            if report:
                checked = dict(solid_components=len(expected), solids=sum(r[1] for r in expected),
                               mesh_components=len(expected_meshes), envelope=robot_envelope(reopened))
                report.write_text(json.dumps(checked, indent=2) + "\n", encoding="utf-8")
        finally:
            app.closeDocument(reopened.Name)
        candidate.replace(target)
    solids = sum(record[1] for record in expected)
    print(f"{target}: verified {len(expected)} named components, {solids} solids, "
          f"{len(expected_meshes)} arm reference meshes", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path)
    parser.add_argument("--arm-reference", type=Path, help="Arm meshes for this pose from a native FCStd or NPZ")
    parser.add_argument("--output", type=Path, help="Named destination FCStd document")
    parser.add_argument("--manifest", type=Path, help="Component classifications from a shared parent assembly")
    parser.add_argument("--wrist-camera", type=Path, help="Posed Gemini 305 mount metadata and camera meshes from compact_native.py")
    parser.add_argument("--report", type=Path, help="Record checked robot plan extents and native component counts")
    parser.add_argument("--arm-offset-mm", nargs=3, type=float, default=(0, 0, 0),
                        metavar=("X", "Y", "Z"), help="Translate the arm to a repacked mount")
    args = parser.parse_args()
    os.environ["QT_QPA_PLATFORM"] = "offscreen"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        os.environ["FREECAD_USER_HOME"] = profile
        os.environ["FREECAD_USER_DATA"] = profile
        import FreeCAD as app
        import FreeCADGui as gui

        gui.showMainWindow()
        import ImportGui as importer

        reference = args.arm_reference.resolve() if args.arm_reference else None
        output = args.output.resolve() if args.output else None
        convert(args.step.resolve(), reference, output, app, gui, importer, args.manifest, args.arm_offset_mm,
                args.wrist_camera, args.report)


if __name__ == "__main__":
    main()
