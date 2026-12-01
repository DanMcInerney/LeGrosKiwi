"""Dimensioned orthographic views from the side-lift solids and Seeed visual meshes."""
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'cad'))
from consumer_lift_export import arm_visuals


def projections():
    folder=ROOT/'cad/out/consumer-lift'
    layout=json.loads((folder/'geometry.json').read_text())
    bodies=[]
    with np.load(folder/'geometry.npz') as meshes:
        for p in layout['parts']:
            if p['group'] in ('dock','arm') or 'electronics_zone' in p['label']:
                continue
            n=p['mesh']
            bodies.append((meshes[n+'__vertices'][meshes[n+'__faces']],p['color']))
    bodies.extend((m.triangles,color) for _,m,color in arm_visuals(False))
    return bodies


def paint(ax,bodies,axes,signs):
    polygons=[]
    colors=[]
    depths=[]
    for tri,color in bodies:
        tri=tri[:,:,axes]*signs
        u=tri[:,1]-tri[:,0]
        v=tri[:,2]-tri[:,0]
        normal=np.cross(u,v)
        # Both views may reverse handedness. Retain every face with nonzero
        # projected area; depth sorting hides the back walls of opaque objects.
        mask=np.abs(normal[:,2])>1.e-6
        normal=normal[mask]
        normal/=np.maximum(1.e-12,np.linalg.norm(normal,axis=1)[:,None])
        light=.69+.27*abs(normal@np.array([-.32,.45,.83]))
        colors.append(np.minimum(1.,np.array(to_rgb(color))[None,:]*light[:,None]+.035))
        polygons.append(tri[mask,:,:2])
        depths.append(tri[mask,:,2].mean(axis=1))
    order=np.argsort(np.concatenate(depths),kind='stable')
    poly=PolyCollection(np.concatenate(polygons)[order],facecolors=np.concatenate(colors)[order],
                        edgecolors='none',antialiased=False,rasterized=True)
    ax.add_collection(poly)
    ax.set_aspect('equal')
    ax.set_axis_off()


def dim(ax,p1,p2,text,side=1,vertical=False):
    x1,y1=p1
    x2,y2=p2
    stroke='#135e69'
    ax.annotate('',p2,p1,arrowprops=dict(arrowstyle='<->',mutation_scale=9,lw=1,color=stroke,shrinkA=0,shrinkB=0))
    if vertical:
        for y in (y1,y2): ax.plot([x1-8,x1+8],[y,y],color=stroke,lw=1)
        ax.text(x1+side*8,(y1+y2)/2,text,rotation=90,ha='left' if side>0 else 'right',va='center',fontsize=8.4,color=stroke)
    else:
        for x in (x1,x2): ax.plot([x,x],[y1-8,y1+8],color=stroke,lw=1)
        ax.text((x1+x2)/2,y1+side*9,text,ha='center',va='bottom' if side>0 else 'top',fontsize=8.4,color=stroke)


def main():
    bodies=projections()
    fig,axs=plt.subplots(1,2,figsize=(12,7.2),gridspec_kw={'width_ratios':[1.06,1]})
    fig.subplots_adjust(left=.025,right=.985,bottom=.12,top=.805,wspace=.04)
    fig.text(.052,.918,'Where the lift fits',fontsize=25,weight='bold',color='#16343d')
    fig.text(.052,.864,'LeGrosKiwi   /   B601-DM folded forward   /   millimetres',fontsize=11,color='#42575f')
    a,b=axs
    paint(a,bodies,[0,2,1],np.array([1,1,-1]))
    a.set(xlim=(-410,550),ylim=(-80,1400))
    a.set_title('Right elevation',fontsize=13,loc='left',x=.07,color='#263d44',weight='bold')
    a.plot([-350,500],[0,0],color='#586e6d',lw=.8)
    for h in (300,900):
        a.plot([205,507],[h,h],color='#318289',lw=.65,ls='--')
    dim(a,(500,300),(500,900),'600 travel',vertical=True)
    dim(a,(435,0),(435,300),'300 to mount',vertical=True)
    paint(b,bodies,[1,0,2],np.array([-1,1,1]))
    b.set(xlim=(-397,397),ylim=(-440,550))
    b.set_title('Plan · front at top',fontsize=13,loc='left',x=.05,color='#263d44',weight='bold')
    b.scatter([0],[205],s=65,marker='+',c='#0b5360',zorder=5)
    b.annotate('Arm axis',(0,205),(-180,381),fontsize=9,color='#174c58',
               arrowprops=dict(arrowstyle='-',lw=1,color='#45777a'))
    for h in (-67.5,205):
        b.plot([-347,-36],[h,h],color='#318289',lw=.65,ls='--')
    dim(b,(-347,-67.5),(-347,205),'272.5 behind axis',side=-1,vertical=True)
    for h in (304.8,465.3):
        b.plot([2,346],[h,h],color='#318289',lw=.65,ls='--')
    dim(b,(345,304.8),(345,465.3),'160 overhang',vertical=True)
    dim(b,(-304.8,-370),(304.8,-370),'609.6 chassis width',side=-1)
    fig.text(.052,.048,'Nominal geometry. The rear dock is omitted from both views. Overhang is measured at the calibrated forward zero pose.',fontsize=9,color='#51686d')
    out=ROOT/'docs/lift/images/layout.png'
    out.parent.mkdir(parents=True,exist_ok=True)
    fig.savefig(out,dpi=170,facecolor='white')
    plt.close(fig)


if __name__=='__main__':
    main()
