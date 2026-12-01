"""Plot external clearance by yaw from the selected mechanical sweeps."""
import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
from matplotlib.ticker import MultipleLocator
import numpy as np

DOC=Path(__file__).resolve().parents[1]/"docs/footprint"


def main():
    d=json.loads((DOC/"motion.json").read_text())
    fig,(ax,bx,cx)=plt.subplots(3,1,figsize=(10.8,10.9),height_ratios=[1,1.3,1.2])
    fig.subplots_adjust(left=.245,right=.97,bottom=.08,top=.92,hspace=.69)
    fig.suptitle("How far can the arm turn?",fontsize=21,weight="bold",x=.07,ha="left",y=.975)
    ax.set_title("From encoder zero  ·  first contact in either direction",loc="left",fontsize=13)
    configs=[("300","stock","Moving camera post"),("300","fixed","Fixed camera, low mount"),
             ("900","fixed","Fixed camera, high mount")]
    for i,(h,k,label) in enumerate(configs):
        left,right=[d["folded_yaw"][h][k][s] for s in ("negative","positive")]
        end0,end1=[v["contact"]["outer"]["yaw_deg"] for v in (left,right)]
        safe0,safe1=[v["reserve_10mm"]["inner"]["yaw_deg"] for v in (left,right)]
        ax.barh(i,end1-end0,left=end0,height=.48,color="#e7a055")
        ax.barh(i,safe1-safe0,left=safe0,height=.48,color="#287971")
        ax.text(end0-2,i,f"{end0:.1f}°",ha="right",va="center",fontsize=9)
        ax.text(end1+2,i,f"+{end1:.1f}°",va="center",fontsize=9)
    ax.set(yticks=range(3),yticklabels=[r[2] for r in configs],xlim=(-110,48),ylim=(2.65,-.65))
    ax.legend(handles=[Patch(color="#287971",label="At least 10 mm to chassis"),
                       Patch(color="#e7a055",label="Under 10 mm before contact")],
              loc="upper center",bbox_to_anchor=(.51,-.14),fontsize=9,frameon=False,ncol=2)
    bx.set_title("Once unfolded into the turning pose  ·  closed, empty gripper",loc="left",fontsize=13)
    for h,color,dash in [(300,"#116567","-"),(450,"#a65a1e","--"),(900,"#3c6fa6","-.")]:
        samples=d["yaw_maps"][str(h)]["ready"]["samples"]
        bx.plot([v[0] for v in samples],[v[1] for v in samples],dash,lw=2,
                color=color,label=f"{h} mm mount")
    bx.axhspan(0,10,color="#ba4640",alpha=.12)
    bx.text(148,4,"10 mm reserve",ha="right",va="center",color="#954644",fontsize=9)
    bx.legend(loc="upper center",bbox_to_anchor=(.49,1.02),ncol=3,frameon=False,fontsize=9)
    bx.set(xlim=(-150,150),ylim=(0,96),ylabel="Smallest external gap (mm)",xlabel="J1 yaw (degrees)    ·    Negative toward robot’s right, positive toward left")
    bx.xaxis.set_major_locator(MultipleLocator(30))
    grid=d["ready_lift_grid_25mm_5deg"]
    angles=np.arange(-150,151,5)
    heights=sorted(map(int,grid))
    cells=np.ones((len(heights),len(angles)))
    for i,h in enumerate(heights):
        for key,level in [("collision_deg",0),("at_least_10mm_deg",2)]:
            for lo,hi in grid[str(h)][key]:
                cells[i,(lo<=angles)&(angles<=hi)]=level
    palette=["#a3413b","#e7a055","#b4d8d2"]
    cx.imshow(cells,origin="lower",extent=[-152.5,152.5,287.5,912.5],interpolation="nearest",
              aspect="auto",cmap=ListedColormap(palette),vmin=0,vmax=2)
    cx.set_title("Keep yaw locked while the lift crosses the motor plate",loc="left",fontsize=13)
    cx.set(xlim=(-150,150),xlabel="J1 yaw (degrees)",ylabel="Mount height (mm)",yticks=[300,400,500,600,750,900])
    cx.xaxis.set_major_locator(MultipleLocator(30))
    cx.legend(handles=[Patch(color=c,label=l) for c,l in zip(palette,["Contact","Under 10 mm","10 mm or more"])],
              loc="lower center",bbox_to_anchor=(.5,-.46),ncol=3,frameon=False,fontsize=9)
    for a in (ax,bx,cx):
        a.set_axisbelow(True)
        a.spines[["right","top","left"]].set_visible(False)
        a.axvline(0,color="#839393",lw=.7,zorder=0)
        a.grid(axis="x",color="#ced6d5",lw=.6)
        a.tick_params(length=0,pad=5)
    fig.savefig(DOC/"motion-yaw.png",dpi=170,bbox_inches="tight",facecolor="white")
    plt.close(fig)


if __name__=="__main__":
    main()
