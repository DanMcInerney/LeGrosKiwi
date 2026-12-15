"""Ray-test overview-camera positions on the rectangular STEP and posed DM visual meshes."""
import hashlib
import json
from itertools import combinations

import mujoco as mj
import numpy as np
from build123d import CenterOf, Pos, import_step

import footprint_fit as F
import parts as K
import compact_camera as mount
from wrist_camera import camera_meshes_mm, camera_optical_frame_mm
from check_consumer_lift import COUNTER, FLOOR, Machine
from footprint_dock import transform


FOV = (102., 68.)  # horizontal published for the family; vertical is an uncalibrated assumption
NARROW = (90., 54.)
# Gemini 305 colour at the recorded 640 x 480 (4:3) mode, and the datasheet's -3 degree tolerance.
WRIST_FOV = (82., 68.)
WRIST_NARROW = (79., 65.)
FRONT = 304.8
INNER_SHIFT = np.array([0.,118.,0.])


def axes(yaw, pitch):
    y, p = np.radians([yaw, pitch])
    forward = np.array([np.cos(y)*np.cos(p), np.sin(y)*np.cos(p), -np.sin(p)])
    right = np.array([np.sin(y), -np.cos(y), 0.])
    return np.stack([forward, right, np.cross(right, forward)])


def shelf_eye():
    row = F.selected_layout()["transforms_by_label"]["head_camera_down"]
    pad = [F.P.CAM_POST_X+K.CAM_PAD[0], F.P.CAM_POST_Y+K.CAM_PAD[1], 300+F.P.HEAD_CAM_HEIGHT]
    direction = axes(K.head_cam_yaw(), F.P.HEAD_CAM_TILT)[0]
    return transform(pad, row) + direction*(K.PAD_STANDOFF+.3+F.P.CAMERA_DEPTH)


def patches():
    work = [[x, y] for x in np.linspace(FRONT+50, FRONT+450, 9) for y in np.linspace(-250, 250, 11)]
    path = [[x, y] for x in np.linspace(FRONT+300, FRONT+1500, 9) for y in np.linspace(-250, 250, 11)]
    park = json.loads((F.OUT/"motion.json").read_text(encoding="utf-8"))["poses"]["transport"]
    return {
        "floor": (FLOOR, 300., np.column_stack([work, np.full(99, 12.)])),
        "counter": (COUNTER, 900., np.column_stack([work, np.full(99, 926.)])),
        "drive": (np.radians(park["q_deg"]), float(park["h_mm"]), np.column_stack([path, np.full(99, 12.)])),
    }


def load_meshes(reference, fixed, production_cap):
    meshes = {}
    caps = {"reference_cap":reference["motor_lower_plate"],
            "overview_cap":production_cap}
    inner_bits = [Pos(*INNER_SHIFT)*s for s in mount.bores()]
    caps["inner_overview_cap"] = reference["motor_lower_plate"].cut(*inner_bits)
    for name,shape in {**reference,**fixed,**caps}.items():
        if name=="motor_lower_plate":
            continue
        v, f = shape.tessellate(.25, .15)
        points = np.array([tuple(p) for p in v])
        meshes[name] = (points, np.array(f, dtype=int))
        if name in fixed:
            meshes["inner_"+name] = (points+INNER_SHIFT, meshes[name][1])
    return meshes


def add_mesh(spec, name, points, triangles, group):
    center = points.mean(axis=0)
    spec.add_mesh(name=name, uservert=((points-center)*.001).astype("f").ravel(),
                  userface=triangles.ravel(), maxhullvert=32)
    spec.worldbody.add_geom(name=name, type=mj.mjtGeom.mjGEOM_MESH, meshname=name,
                            pos=center*.001, group=group, contype=0, conaffinity=0)


def scene(meshes):
    spec = mj.MjSpec()
    # Low and high meshes have actual end-state roller/chain shapes. Original camera
    # hardware gets its own ray group so the fixed camera cases can remove it.
    for name, (points, triangles) in meshes.items():
        group = (1 if name in mount.HISTORICAL or name=="reference_cap" else 2 if name.startswith("overview_")
                 else 3 if name.startswith("inner_overview_") else 0)
        add_mesh(spec, name, points, triangles, group)
    m = spec.compile()
    d = mj.MjData(m)
    mj.mj_forward(m, d)
    return m, d


def wrist_scene():
    spec = mj.MjSpec()
    for name,mesh in camera_meshes_mm().items():
        # The optical origin lies inside the camera body, so wrist rays ignore the camera itself.
        group = int(name != "wrist_camera_bracket")
        add_mesh(spec, name, mesh.vertices, mesh.faces, group)
    model = spec.compile()
    data = mj.MjData(model)
    mj.mj_forward(model, data)
    return model, data


def ray_distances(model, data, eye, directions, groups):
    ids = np.empty(len(directions), np.int32)
    distances = np.empty(len(directions))
    mj.mj_multiRay(model, data, eye*.001, directions.ravel(), np.uint8(groups), 1, -1,
                   ids, distances, None, len(ids), 4.)
    return np.where(distances >= 0, distances*1000., np.inf), ids


def sample(points, eye, view, group, scene_pair, arm, wrist, tcp, surface):
    rotation = arm.data.xmat[arm.tip].reshape(3,3)
    on_wrist = group == "wrist"
    groups = [1,int(group=="shelf"),int(group in ("fixed_outer","wrist")),int(group=="fixed_inner"),0,0]
    front = [[tcp[0]-25,tcp[1]+dy,surface+dz] for dy in (-20,0,20) for dz in (10,25,40)]
    top = [[tcp[0]+dx,tcp[1]+dy,surface+50] for dx in (-20,0,20) for dy in (-20,0,20)]
    all_points = np.vstack([points, tcp, front, top])
    # Step 0.1 mm out of the modelled forward face; the wrist optical origin is
    # its published frame. Own front glass/lens is excluded for wrist rays only.
    eye = eye+view[0]*.1
    delta = all_points-eye
    lengths = np.linalg.norm(delta, axis=1)
    directions = delta/lengths[:, None]
    cad, _ = ray_distances(*scene_pair, eye, directions, groups)
    body, which = ray_distances(arm.model, arm.data, eye, directions, [0, 1, 0, 0, 0, 0])
    wrist_dist, _ = ray_distances(*wrist, (eye-tcp)@rotation, directions@rotation,
                                  [1,int(not on_wrist),0,0,0,0])
    i = len(points)
    nearest = arm.model.body(arm.model.geom_bodyid[which[i]]).name if which[i] >= 0 else None
    tcp_line = min(cad[i],wrist_dist[i])>=lengths[i]-.1 and (body[i]>=lengths[i]-.1 or nearest in HAND)
    projection = directions @ view.T
    angles = np.abs(np.degrees(np.arctan2(projection[:,1:], projection[:,[0]])))
    open_line = np.minimum.reduce([body, cad, wrist_dist])>=lengths-.1
    if surface==914:
        # A ray that enters the countertop front fascia below z=914 is blocked,
        # even if its target on the far side rises above the fascia.
        frac = (FRONT-eye[0])/delta[:,0]
        bench_blocks = (frac>0) & (frac<1) & (eye[2]+frac*delta[:,2]<914)
        open_line &= ~bench_blocks
        tcp_line = tcp_line and not bench_blocks[i]
    open_line[i] = tcp_line
    open_line[i+1:i+10] &= eye[0]<tcp[0]-25
    open_line[i+10:] &= eye[2]>surface+50
    return angles, open_line, nearest


HAND = {"dm_link6", "dm_end_link", "dm_finger_left_link", "dm_finger_right_link"}


def compare(scenes):
    tasks = patches()
    arm = Machine([206, 25.4, 300])
    wrist = wrist_scene()
    setups = {
        "shelf": (shelf_eye(), K.head_cam_yaw(), F.P.HEAD_CAM_TILT, True),
        "fixed_outer": (mount.EYE, mount.YAW, mount.TILT, False),
        "fixed_inner": (mount.EYE+INNER_SHIFT, mount.YAW, mount.TILT, False),
    }
    output = {}
    optical = camera_optical_frame_mm()
    for name in [*setups,"wrist"]:
        result = {}
        for task_name,(q,z,points) in tasks.items():
            _,tcp_m = arm.pose(q,z)
            mj.mj_forward(arm.model,arm.data)
            tcp = tcp_m*1000
            if name=="wrist":
                rot = arm.data.xmat[arm.tip].reshape(3,3)
                eye = tcp+rot@optical[:3,3]
                right, down, forward = (rot@optical[:3,:3]).T
                view = np.stack([forward,right,-down])
            else:
                pos,yaw,pitch,rides = setups[name]
                eye = pos+[0,0,z-300 if rides else 0]
                view = axes(yaw,pitch)
                result.update(yaw_deg=yaw,pitch_down_deg=pitch)
            surface = 914 if task_name=="counter" else 0
            angles,los,first = sample(points,eye,view,name,scenes[z],arm,wrist,tcp,surface)
            scores = {}
            fields = (WRIST_FOV, WRIST_NARROW) if name=="wrist" else (FOV, NARROW)
            for label, field in zip(("nominal","narrow"), fields):
                inside = np.all(angles<=np.array(field)/2, axis=1)
                good = inside & los
                # Grid cells: 0 outside frame, 1 in frame but blocked, 2 visible.
                grid = inside[:99].astype(int)+good[:99]
                scores[label] = dict(inside=int(inside[:99].sum()),clear=int(good[:99].sum()),
                    grid=grid.reshape(9,11).tolist(),tcp_or_hand_visible=bool(good[99]),
                    block_front_out_of_9=int(good[100:109].sum()),block_top_out_of_9=int(good[109:].sum()))
            result[task_name] = dict(eye_mm=eye.round(3).tolist(),forward=view[0].round(6).tolist(),
                tcp_mm=tcp.round(2).tolist(),joints_deg=np.degrees(q).round(3).tolist(),rays=99,
                first_arm_body_toward_TCP=first, **scores)
        output[name] = result
    return output


def bounds(shape):
    b = shape.bounding_box()
    return np.array([tuple(b.min),tuple(b.max)])


def nearest(shape, candidates, candidate_bounds):
    # Sort conservative lower bounds first, then measure exact Open CASCADE shape distances.
    box = bounds(shape)
    def lower(name):
        b = candidate_bounds[name]
        return np.linalg.norm(np.maximum.reduce([b[0]-box[1],box[0]-b[1],np.zeros(3)]))
    best, label = np.inf, None
    for name in sorted(candidates,key=lower):
        if lower(name)>best:
            break
        d = shape.distance_to(candidates[name])
        if d < best:
            best,label=d,name
    return dict(mm=round(float(best),3),part=label)


def common(a,b):
    solid=a.intersect(b)
    return sum(s.volume for s in solid) if solid else 0.


def attachments(reference,fixed):
    cap=mount.drill_cap(reference["motor_lower_plate"])
    foot=fixed[mount.MOUNT]
    obstacles={n:s for n,s in reference.items() if n not in mount.HISTORICAL|{"motor_lower_plate"}}
    boxes={n:bounds(s) for n,s in obstacles.items()}
    result={}
    for name,offset in (("fixed_outer",np.zeros(3)),("fixed_inner",INNER_SHIFT)):
        parts = {n:Pos(*offset)*s for n,s in fixed.items()}
        nearby = {n:nearest(s,obstacles,boxes) for n,s in parts.items()}
        bits = [Pos(x+offset[0],y+offset[1],0)*K.cyl_z(5.5,20,1125) for x,y in mount.HOLE_XY]
        plate=reference["motor_lower_plate"].cut(*bits)
        cut=reference["motor_lower_plate"].volume-plate.volume
        seat=common(Pos(0,0,-.05)*parts[mount.MOUNT],plate)/.05
        xyz=np.vstack([np.array([tuple(v) for v in s.vertices()]) for s in parts.values()])
        diagonal=F.selected_layout()["length_mm"]/2+F.selected_layout()["width_mm"]/2-F.LEG
        result[name] = dict(holes_xy_mm=(np.array(mount.HOLE_XY)+offset[:2]).tolist(),
            complete_drill_volume_mm3=round(cut,3),foot_seated_area_mm2=round(seat,2),
            closest_to_reference_by_part=nearby,
            bounds_mm=[xyz.min(axis=0).round(3).tolist(),xyz.max(axis=0).round(3).tolist()],
            side_plane_margin_mm=round(279.4-np.abs(xyz[:,1]).max(),3),
            forward_right_chamfer_overhang_mm=round(max(0.,(np.max(xyz[:,0]-xyz[:,1])-diagonal)/np.sqrt(2)),3))
    own_collisions=[]
    for (a,one),(b,two) in combinations({**fixed,"motor_lower_plate":cap}.items(),2):
        v=common(one,two)
        if v>.001:
            own_collisions.append([a,b,round(v,3)])
    if own_collisions or min(d["mm"] for d in result["fixed_outer"]["closest_to_reference_by_part"].values())<2:
        raise ValueError(("Camera hardware collides or has under 2 mm nominal surrounding clearance",own_collisions))
    gauges={}
    new={k:s for k,s in fixed.items() if k in (mount.CAMERA,mount.MOUNT)}
    new_boxes={n:bounds(s) for n,s in new.items()}
    for x,y in mount.HOLE_XY:
        driver = Pos(x,y,0)*K.cyl_z(10,75,1147.35)
        lower = Pos(x,y,0)*K.cyl_z(14,25,1104)
        gauges[f"overview_driver_{x:g}"] = nearest(driver,new,new_boxes)
        gauges[f"overview_underside_socket_{x:g}"] = nearest(lower,obstacles,boxes)
    for x in (99.35,140.35):
        for y in (-190.6,-118.6):
            socket = Pos(x,y,0)*K.cyl_z(14,75,1172)
            gauges[f"existing_standoff_socket_{x:g}_{y:g}"] = nearest(socket,new,new_boxes)
    if min(p["mm"] for p in gauges.values())<2:
        raise ValueError(("Fastener service gauge loses 2 mm clearance",gauges))
    result["fixed_outer"].update(tool_clearances=gauges,new_hardware_overlap_mm3=0,
        bracket_volume_mm3=round(foot.volume,3),bracket_centroid_mm=np.array(tuple(foot.center(CenterOf.MASS))).round(3).tolist())
    trunk=Pos(65,-173,0)*K.cyl_z(6,935,180)
    result["fixed_outer"]["fixed_USB_vertical_run"]=dict(axis_xy_mm=[65,-173],z_mm=[180,1115],diameter_mm=6,
        down_pose_nearest=nearest(trunk,obstacles,boxes))
    return result


def figure(output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    fig,axes_grid=plt.subplots(3,3,figsize=(10.8,8.5))
    titles=["Floor pick","914 mm counter pick","Driving, arm in transport pose"]
    palette=np.array(["#d5d8d9","#c56b47","#197a69"])
    rows=[("shelf","Shelf post"),("fixed_outer","Fixed outer"),("wrist","Wrist")]
    for row,(key,label) in enumerate(rows):
        for col,(name,(_,_,p)) in enumerate(patches().items()):
            ax=axes_grid[row,col]
            score=output[key][name]["nominal"]
            grid=np.asarray(score["grid"]).ravel()
            # Fore-aft and cross-track positions in multiples of the sampled spacing.
            xx=(p[:,0]-FRONT).reshape(9,11)[:,0]
            yy=p[:,1].reshape(9,11)[0]
            ax.scatter(p[:,1],p[:,0]-FRONT,c=palette[grid],s=22,linewidths=0)
            ax.set_xlim(-280,280)
            ax.set_ylim(xx[0]-(xx[-1]-xx[0])*.055, xx[-1]+(xx[-1]-xx[0])*.055)
            ax.set_xticks([yy[0],0,yy[-1]],labels=["−250","0","+250"])
            ax.set_yticks([xx[0],xx[4],xx[-1]])
            if row!=2: ax.tick_params(labelbottom=False)
            if col==0: ax.set_ylabel(label+"\n\nDistance ahead (mm)",fontsize=10)
            if row==2: ax.set_xlabel("Across robot (mm, +left)",fontsize=9)
            ax.set_title((titles[col]+"  ·  " if row==0 else "")+f"{score['clear']} / 99",fontsize=11)
            ax.spines[["top","right"]].set_visible(False)
            ax.tick_params(labelsize=8)
    handles=[Line2D([],[],marker="o",linestyle="",color=c,label=t) for c,t in
             zip(palette,["Outside assumed field","Hidden by hardware","Visible surface"])]
    fig.legend(handles=handles,loc="lower center",ncol=3,frameon=False,bbox_to_anchor=(.5,.005))
    fig.suptitle("What the cameras see ahead of the 24 × 22 chassis",x=.08,ha="left",fontsize=18)
    fig.text(.08,.927,"Same 99 points per scene  ·  Overview 102° × 68° assumed, wrist 82° × 68° at 640 × 480  ·  Distances from front deck edge",
             fontsize=10,color="#344747")
    fig.subplots_adjust(top=.86,bottom=.113,hspace=.39,wspace=.26,left=.11,right=.97)
    fig.savefig(F.OUT/"camera-coverage.png",dpi=160,facecolor="white")
    plt.close(fig)


def mount_figure(reference,fixed):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.spatial import ConvexHull
    fig,(plan,side)=plt.subplots(1,2,figsize=(11,4.6),gridspec_kw={"width_ratios":[1,1.35]})
    colours={"motor_lower_plate":"#dfe6e5","23HS30_braked_NEMA23":"#849797",
             mount.MOUNT:"#d9a874",mount.CAMERA:"#648d86"}
    for n,colour in colours.items():
        shape=(reference|fixed)[n]
        points=np.array([tuple(v)[:2] for v in shape.vertices()])
        polygon=points[ConvexHull(points).vertices]
        plan.fill(polygon[:,0],polygon[:,1],color=colour,ec="#425250",lw=.8,
                  alpha=.86 if n==mount.CAMERA else 1.)
    p=np.array(mount.HOLE_XY)
    plan.scatter(p[:,0],p[:,1],s=42,fc="white",ec="#633c21",zorder=6)
    forward=axes(mount.YAW,mount.TILT)[0]
    plan.annotate("",xy=mount.EYE[:2]+37*forward[:2],xytext=mount.EYE[:2],
                  arrowprops=dict(arrowstyle="-|>",color="#103f39",lw=2))
    plan.text(7,-105,"Fixed support plate",fontsize=8)
    plan.text(82,-156,"Motor",fontsize=9,color="white")
    plan.annotate("Two M5 holes",xy=(112,-215),xytext=(27,-243),fontsize=8,
                  arrowprops=dict(arrowstyle="->",lw=.75))
    plan.text(164,-246,"Camera and bracket",fontsize=8,ha="center")
    plan.set(xlim=(-5,218),ylim=(-251,-76),aspect="equal",xlabel="X forward (mm)",ylabel="Y left (mm)")
    plan.set_title("Fixed upper support  ·  plan",loc="left",fontsize=12)
    r=np.linspace(0,1.8,301)
    z=mount.EYE[2]/1000
    for a,sty in ((mount.TILT-FOV[1]/2,"-"),(mount.TILT+FOV[1]/2,"-"),(mount.TILT,"--")):
        zray=z-r*np.tan(np.radians(a))
        side.plot(r[zray>=0],zray[zray>=0],sty,color="#26756a",lw=1.5)
    upper=z-r*np.tan(np.radians(mount.TILT-FOV[1]/2))
    lower=np.maximum(0,z-r*np.tan(np.radians(mount.TILT+FOV[1]/2)))
    side.fill_between(r,lower,upper,color="#c8e4db",alpha=.42)
    xfront=(FRONT-mount.EYE[0])/1000/np.cos(np.radians(mount.YAW))
    side.plot([xfront,1.8],[.914,.914],color="#916a45",lw=2)
    side.plot([0,1.8],[0,0],color="#354848",lw=2)
    side.scatter([0],[z],s=42,color="#103f39",clip_on=False,zorder=5)
    side.text(.03,1.21,"Lens 1.180 m",fontsize=9)
    side.text(1.05,.946,"Counter 0.914 m",fontsize=9,color="#755439")
    side.text(.9,.04,"Floor",fontsize=9)
    side.set(xlim=(-.02,1.8),ylim=(-.02,1.27),xlabel="Distance along camera heading (m)",
             ylabel="Height above floor (m)")
    side.set_title("Vertical field  ·  through optical axis",loc="left",fontsize=12)
    for ax in (plan,side):
        ax.tick_params(labelsize=8)
        ax.spines[["top","right"]].set_visible(False)
    fig.text(.055,.07,"The green sector shows the assumed 68° field at 49° down. The dashed line is the optical axis.",
             fontsize=9,color="#344747")
    fig.subplots_adjust(left=.07,right=.98,top=.91,bottom=.22,wspace=.28)
    fig.savefig(F.OUT/"camera-mount.png",dpi=160,facecolor="white")
    plt.close(fig)


def main():
    historical_path = F.OUT/"concept-24x22.step"
    historical = {s.label:s for s in import_step(historical_path).children
                  if s.label in mount.HISTORICAL|{"motor_lower_plate"}}
    sources = {}
    scenes = {}
    for height,pose in [(300,"lowered"),(900,"raised")]:
        path = F.SELECTED/f"assembly-{pose}.step"
        sources[path.relative_to(F.ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
        selected = {s.label:s for s in import_step(path).children}
        fixed = {n:s for n,s in selected.items() if n.startswith("overview_")}
        if not {mount.MOUNT,mount.CAMERA} <= fixed.keys() or (selected.keys() & mount.HISTORICAL):
            raise ValueError(f"Missing production fixed overview or unexpected historical parts in {path}")
        # Both alternate mounts use this same production chassis in its actual STEP pose.
        # Only reintroduce the old undrilled cap and the lifted shelf camera for the A/B test.
        reference = {n:s for n,s in selected.items() if n not in fixed}
        reference.update({n:Pos(0,0,height-300)*historical[n] for n in mount.HISTORICAL})
        reference["motor_lower_plate"] = historical["motor_lower_plate"]
        scenes[height] = scene(load_meshes(reference,fixed,selected["motor_lower_plate"]))
        if height==300:
            fits=attachments(reference,fixed)
            mount_figure(reference,fixed)
    output = compare(scenes)
    dest = F.OUT/"cameras.json"
    metadata=dict(units="mm, degrees",axes="+X forward, +Y left, +Z up",field_degrees=FOV,
        narrow_field_degrees=NARROW,wrist_field_degrees=WRIST_FOV,wrist_narrow_field_degrees=WRIST_NARROW,grid_codes={"0":"outside field","1":"occluded","2":"visible"},
        grid_order="9 ascending forward distances from front edge, 11 ascending Y values per distance",
        horizontal_task_points_mm_from_front=[50,450],horizontal_drive_points_mm_from_front=[300,1500],
        lateral_points_mm=[-250,250],production_STEP_sha256=sources,
        alternative_mount_source=dict(path=historical_path.relative_to(F.ROOT).as_posix(),
            sha256=hashlib.sha256(historical_path.read_bytes()).hexdigest(),
            components=sorted(historical)),fits=fits,placements=output)
    dest.write_text(json.dumps(metadata, indent=1)+"\n", encoding="utf-8")
    figure(output)
    for name,row in output.items():
        print(name, [(k, row[k]["nominal"]["clear"], row[k]["nominal"]["tcp_or_hand_visible"]) for k in patches()])


if __name__=="__main__":
    main()
