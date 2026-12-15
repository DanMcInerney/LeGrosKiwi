"""Draw the DM gripper with its Gemini 305 and ray-test the camera's nominal view of the pinch point."""
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"cad"))
from wrist_camera import ARM, COLORS, camera_meshes_mm, camera_optical_frame_mm, origin

DOC = ROOT / "docs/footprint"
PAPER, INK, LIGHT, TEAL, AMBER = "#faf8f2", "#213438", "#61716d", "#15746b", "#ad582b"


def hand(opening):
    """Meshes in end_link mm; opening is each finger's displacement in mm."""
    path = ARM/"DM/urdf/ReBot_Arm_DM.urdf"
    source = ET.parse(path).getroot()
    link_frames = {"end_link":np.eye(4)}
    for joint in source.findall("joint"):
        if joint.find("parent").get("link")=="end_link":
            tf = origin(joint.find("origin"))
            sign = {"finger_left":1, "finger_right":-1}[joint.get("name")]
            tf[:3,3] += sign*opening/1000 * tf[:3,:3] @ np.fromstring(joint.find("axis").get("xyz"), sep=" ")
            link_frames[joint.find("child").get("link")] = tf
    items = {}
    for name, frame in link_frames.items():
        for vis in source.findall(f"./link[@name='{name}']/visual"):
            geo = vis.find("geometry/mesh")
            mesh = trimesh.load_mesh(path.parent/geo.get("filename"), process=False)
            mesh.apply_scale(np.fromstring(geo.get("scale","1 1 1"),sep=" "))
            mesh.apply_transform(frame @ origin(vis.find("origin")))
            mesh.apply_scale(1000)
            items[vis.get("name")] = mesh
    return items


def first_hit(components, eye, target):
    direction = target-eye
    length = np.linalg.norm(direction)
    direction = direction/length
    hits = []
    for name,mesh in components.items():
        # Intersect the finite segment against both sides of each actual triangle.
        a,b,c = mesh.triangles.transpose(1,0,2)
        e1, e2 = b-a,c-a
        p = np.cross(direction,e2)
        det = np.einsum("ij,ij->i",e1,p)
        inv = np.divide(1,det,out=np.zeros_like(det),where=np.abs(det)>1e-10)
        s = eye-a
        u = inv*np.einsum("ij,ij->i",s,p)
        q = np.cross(s,e1)
        v = inv*(q@direction)
        dist = inv*np.einsum("ij,ij->i",e2,q)
        keep = (abs(det)>1e-10)&(u>=-1e-9)&(v>=-1e-9)&(u+v<=1+1e-9)&(dist>.01)&(dist<length-.01)
        if keep.any():
            hits.append((float(dist[keep].min()),name))
    if hits:
        nearest, name = min(hits)
        return dict(part=name, distance_mm=round(nearest,3))
    return None


def draw(components, eye, forward, results):
    fig = plt.figure(figsize=(12,6.3), facecolor=PAPER)
    fig.text(.055,.91,"Looking between the fingers",fontfamily="DejaVu Serif",size=28,color=INK)
    fig.text(.056,.842,"Orbbec Gemini 305 in Seeed's D405/305 mount on the B601-DM  ·  side view in the gripper frame",size=12,color=LIGHT)
    ax = fig.add_axes([.04,.18,.63,.59])
    tris, colors = [], []
    for name,mesh in components.items():
        color = (COLORS[name.removeprefix("wrist_camera_")] if name.startswith("wrist_camera_") else
                 "#d4b543" if "yellow" in name else "#b2bab7" if ("metal" in name or "grey" in name) else "#39484b")
        normal = mesh.face_normals
        shade = np.clip(.64+.34*(normal@np.array([-.3,-.75,.59])),.38,1.)
        colors.extend(to_rgb(color)*shade[:,None])
        tris.extend(mesh.triangles)
    tris,colors = np.asarray(tris),np.asarray(colors)
    order = np.argsort(-tris[:,:,1].mean(axis=1))
    collection = PolyCollection(tris[order][:,:,[0,2]], facecolors=colors[order], linewidths=0,
                                antialiaseds=False)
    ax.add_collection(collection)
    segment = np.vstack((eye,eye+forward*170))
    ax.plot(segment[:,0],segment[:,2], color=TEAL, lw=1.6, ls="--")
    ax.plot([eye[0],0],[eye[2],0],color=AMBER,lw=1.1)
    ax.scatter(*eye[[0,2]],s=25,c=TEAL)
    ax.scatter(0,0,s=42,marker="+",c=AMBER)
    ax.annotate("Lens", xy=eye[[0,2]], xytext=(-78,109),fontsize=12,color=INK,
                arrowprops=dict(arrowstyle="-",color=LIGHT))
    ax.annotate("Pinch point", xy=(0,0), xytext=(10,-29),fontsize=12,color=INK,
                arrowprops=dict(arrowstyle="-",color=LIGHT))
    ax.set(xlim=(-165,57),ylim=(-38,146),aspect="equal")
    ax.axis("off")
    fig.text(.685,.64,f"{results['lens_to_TCP_mm']:.0f} mm",fontsize=29,color=INK)
    fig.text(.686,.575,"Lens to tool-frame origin",fontsize=12,color=LIGHT)
    fig.text(.685,.415,f"{results['angle_to_TCP_deg']:.1f}°",fontsize=29,color=INK)
    fig.text(.686,.35,"Pinch point off the nominal\noptical axis",fontsize=12,color=LIGHT)
    fig.text(.058,.105,"– –   Nominal lens axis",size=11,color=TEAL)
    fig.text(.34,.105,"―   Sightline to pinch point",size=11,color=AMBER)
    fig.text(.058,.045,"Mount geometry is from Seeed and camera geometry from Orbbec. Calibrate the installed camera.",size=11,color=LIGHT)
    fig.savefig(DOC/"wrist-view.png",dpi=150)
    plt.close(fig)


def main():
    optical = camera_optical_frame_mm()
    eye, forward = optical[:3,3], optical[:3,2]
    results = dict(lens_to_TCP_mm=float(np.linalg.norm(eye)),
                   angle_to_TCP_deg=float(np.degrees(np.arccos(forward@(-eye/np.linalg.norm(eye))))), rays={})
    camera = camera_meshes_mm()
    for opening in (0,10,28.5):
        parts = hand(opening)
        occluders = {**parts, "bracket":camera["wrist_camera_bracket"]}
        results["rays"][str(opening)] = {str(x):first_hit(occluders,eye,np.array([x,0.,0.])) for x in (0,30,75)}
    (DOC/"wrist-sightlines.json").write_text(json.dumps(results, indent=2)+"\n",encoding="utf-8")
    draw({**hand(10), **camera}, eye, forward, results)
    print(json.dumps(results,indent=2))


if __name__ == "__main__":
    main()
