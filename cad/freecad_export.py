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


def add_arm_reference(document, reference, manifest, offset):
    import Mesh
    import numpy as np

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
    with np.load(reference, allow_pickle=False) as arrays:
        for key in sorted(arrays.files):
            if not key.endswith("__vertices"):
                continue
            label = key.removesuffix("__vertices")
            vertices = arrays[key] + np.asarray(offset, dtype=float)
            faces = arrays[label + "__faces"]
            color = arrays[label + "__color"]
            obj = document.addObject("Mesh::Feature", label)
            obj.Label = label
            obj.Mesh = Mesh.Mesh(vertices[faces].tolist())
            obj.ViewObject.ShapeColor = tuple(float(channel) / 255 for channel in color[:3])
            group.addObject(obj)
    if not group.Group:
        raise ValueError(f"No arm mesh data in {reference}")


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


def convert(source, reference, output, app, gui, importer, manifest=None, offset=(0, 0, 0)):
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
            metadata = {"MechanicalSource": source.name,
                        "MechanicalSourceSHA256": hashlib.sha256(source.read_bytes()).hexdigest()}
            if reference:
                add_arm_reference(document, reference, manifest or source.with_name("geometry.json"), offset)
                metadata["ArmReferenceSHA256"] = hashlib.sha256(reference.read_bytes()).hexdigest()
                metadata["ArmCredit"] = "Seeed Studio reBot-DevArm B601-DM, CERN-OHL-W-2.0"
                metadata["ArmSource"] = "https://github.com/Seeed-Projects/reBot-DevArm"
                if any(offset):
                    metadata["ArmReferenceOffset_mm"] = ", ".join(map(str, offset))
            document.Meta = metadata
            document.recompute()
            expected = components(document)
            expected_meshes = reference_signature(document)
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
        finally:
            app.closeDocument(reopened.Name)
        candidate.replace(target)
    solids = sum(record[1] for record in expected)
    print(f"{target}: verified {len(expected)} named components, {solids} solids, "
          f"{len(expected_meshes)} arm reference meshes", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", type=Path)
    parser.add_argument("--arm-reference", type=Path, help="Private arm mesh array for this pose")
    parser.add_argument("--output", type=Path, help="Named destination FCStd document")
    parser.add_argument("--manifest", type=Path, help="Component classifications from a shared parent assembly")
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
        convert(args.step.resolve(), reference, output, app, gui, importer, args.manifest, args.arm_offset_mm)


if __name__ == "__main__":
    main()
