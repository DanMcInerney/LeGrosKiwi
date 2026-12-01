"""Draw the 22-inch-wide reference layout from the fit.json placement transforms."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Polygon as Patch, Rectangle
from shapely.affinity import rotate, translate
import numpy as np

import footprint_fit as F


def draw():
    data=json.loads((F.OUT/"fit.json").read_text())
    r=next(r for r in data["candidates"] if r["id"]=="24x22")
    L,W=r["length_mm"],r["width_mm"]
    model=F.Layout(True)
    T=r["transforms_by_label"]
    colors=dict(deck="#e9e3d9",wheel="#344a54",pod="#86969d",pack="#c58139",
                stops="#845420",mast="#916267",bay="#51847d",sensor="#326a94",dock="#71766f",arm="#965d37")
    fig,axes=plt.subplots(1,2,figsize=(13,7),gridspec_kw={"width_ratios":[1.5,1]})
    fig.patch.set_facecolor("white")
    def patch(ax,g,color,**kwargs):
        ax.add_patch(Patch(np.array(g.exterior.coords),closed=True,facecolor=color,**kwargs))
    def placed(n):
        t=T[n];g=model.base_geometry[n]
        return translate(rotate(g,t["yaw_deg"],origin=tuple(t["pivot_xy"])),t["dx"],t["dy"])
    ax=axes[0]
    deck=F.deck_shape(L,W)
    patch(ax,deck,colors["deck"],edgecolor="#7f756a",lw=1.5)
    for i in range(4):
        patch(ax,placed(f"wheel_pod_{i}"),colors["pod"],edgecolor="none")
        patch(ax,placed(f"wheel_{i}"),colors["wheel"],edgecolor="none")
        sx,sy=F.CORNERS[i]
        ax.plot(sx*(L/2-F.P.WHEEL_REACH),sy*(W/2-F.P.WHEEL_REACH),"+",color="white",mew=1.6,ms=9)
    for n,k in [("connector_stand","dock"),("battery","pack"),
                ("battery_block_0","stops"),("battery_block_1","stops"),("battery_block_2","stops"),
                ("strap_loop_0","stops"),("strap_loop_1","stops"),("foot_primary_angle","mast"),
                ("stay_foot_0","mast"),("stay_foot_1","mast"),("upright_0","mast"),("upright_1","mast"),
                ("electronics_zone_left","bay"),("lidar_riser","sensor")]:
        patch(ax,placed(n),colors[k],alpha=.93,edgecolor="white",lw=.6)
    patch(ax,placed("chain_travel_clip"),"none",edgecolor=colors["mast"],lw=1.2,ls="--")
    t=T["seeed_base_plate"]
    folded=F.MultiPoint([p for g in model.folded.values() for p in g.exterior.coords]).convex_hull
    patch(ax,translate(folded,t["dx"],t["dy"]),"none",edgecolor=colors["arm"],lw=1.7,ls="--")
    ax.text(-129,64,"Battery",ha="center",va="center",color="white",size=12,weight="bold")
    ax.text(69,105,"Stacked\nbays",ha="center",va="center",color="white",size=11,weight="bold")
    ax.annotate("Folded fingers",xy=(466,25),xytext=(400,165),ha="center",arrowprops=dict(arrowstyle="-",color=colors["arm"]),color=colors["arm"])
    ax.set_title("24 × 22 in  ·  complete folded plan",loc="left",fontsize=15,pad=12,weight="bold")
    ax.set_aspect("equal");ax.set_xlim(-345,505);ax.set_ylim(-335,335)
    ax.set_xlabel("Forward x (mm)");ax.set_ylabel("Left y (mm)")
    ax.set_xticks([-300,-150,0,150,300,450]);ax.set_yticks([-250,-125,0,125,250])
    ax.grid(alpha=.13);ax.set_axisbelow(True)
    ax=axes[1]
    ax.set_title("Rear-left pod at the dock",loc="left",fontsize=15,pad=12,weight="bold")
    for n in ("dock_baseboard","funnel_block_left"):
        patch(ax,placed(n),"#e4e3df" if n=="dock_baseboard" else "#a4a39c",edgecolor="#74766e",lw=.7)
    base=np.array([-312.8,49.]);u=np.array([110.,40.])/np.hypot(110,40);v=np.array([-40.,110.])/np.hypot(110,40)
    tip=base+u*np.hypot(110,40)
    pts=np.array([base,tip,tip+8*v,tip-45*u+19*v,base+19*v])
    ax.add_patch(Patch(pts,closed=True,facecolor="#76826c",alpha=.95,edgecolor="#424c3f",lw=1))
    p=model.dock_sections["wheel_pod_1","guide"];p=translate(p,T["wheel_pod_1"]["dx"],T["wheel_pod_1"]["dy"])
    patch(ax,p,"none",edgecolor=colors["wheel"],lw=1.4,ls="--")
    p=translate(rotate(p,1,origin=(0,0)),0,-4)
    patch(ax,p,colors["pod"],edgecolor=colors["wheel"],lw=1)
    ax.annotate("Outer tip, 8 mm",xy=tip+8*v*.7,xytext=(-277,128),ha="center",arrowprops=dict(arrowstyle="-",color="#4d594d"),color="#414e41")
    ax.annotate("Rear pod",xy=(-202,143),xytext=(-164,188),ha="center",arrowprops=dict(arrowstyle="-",color=colors["wheel"]),color=colors["wheel"])
    ax.text(-322,35,"Inner guide face preserved",fontsize=9,color="#414e41")
    ax.set_aspect("equal");ax.set_xlim(-330,-112);ax.set_ylim(20,226);ax.set_xlabel("Forward x (mm)");ax.set_ylabel("Left y (mm)")
    ax.grid(alpha=.13);ax.set_axisbelow(True)
    for a in axes:
        a.spines[["top","right"]].set_visible(False)
        a.tick_params(labelsize=9,color="#9b9b93")
    fig.suptitle("Where the narrower chassis gains clearance",x=.065,ha="left",y=.965,size=21,weight="bold")
    fig.text(.065,.895,"Same four wheel modules and side lift. The gripper remains forward of the plywood.",size=11,color="#495452")
    fig.text(.065,.065,"Left  ·  crosses are wheel contacts. Dashed outlines show the folded arm and chain clip.",size=9,color="#495452")
    fig.text(.065,.035,"Right  ·  gray is the untapered 19 mm guide. Solid pod is offset 4 mm at 1° yaw; dashed is centered.",size=9,color="#495452")
    fig.subplots_adjust(left=.075,right=.975,bottom=.17,top=.82,wspace=.24)
    fig.savefig(F.OUT/"fit-plan.png",dpi=160)
    plt.close(fig)


if __name__=="__main__":draw()
