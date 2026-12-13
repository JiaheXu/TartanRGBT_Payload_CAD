from pathlib import Path
import json
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
out=Path(__file__).resolve().parent
report=json.loads((out/'central_holes.json').read_text())
m=trimesh.load(out.parents[1]/'Payload_top.stl',force='mesh')
rows=report['holes']; center=report['plate_xy_center']
ink='#233747'; blue='#167aa6'; orange='#cc5d20'; gray='#90a0aa'
fig=plt.figure(figsize=(16,9.5),facecolor='white')
fig.text(.045,.95,'PAYLOAD TOP  |  FIVE CENTRAL HOLES',fontsize=21,weight='bold',color=ink)
fig.text(.045,.915,'Top view (+Z)  ·  Dimensions in mm*  ·  Applies to both identical STL files',fontsize=12,color=ink)
ax=fig.add_axes([.045,.25,.33,.60]); ax.set_aspect('equal')
s=m.section(plane_origin=[0,0,3],plane_normal=[0,0,1])
for p in s.discrete: ax.plot(p[:,0],p[:,1],color=gray,lw=.7)
ax2=fig.add_axes([.42,.34,.30,.51]);ax2.set_aspect('equal');ax2.set(xlim=(49,91),ylim=(41,97))
for a in [ax,ax2]:
 for r in rows:
  c=[r['x'],r['y']]
  a.add_patch(Circle(c,r['through_diameter']/2,fc='#e5f3f8',ec=blue,lw=1.4))
  if r['hole']!='A': a.add_patch(Circle(c,2,fill=False,ec=blue,lw=1.1))
  a.plot(*c,'+',ms=5,color=blue)
  a.annotate(r['hole'],c,xytext=(8,6),textcoords='offset points',color=blue,weight='bold',fontsize=11)
 a.plot(*center,marker='+',color=orange,ms=10,mew=1.5)
 a.axvline(center[0],ls='--',lw=.6,color=orange);a.axhline(center[1],ls='--',lw=.6,color=orange)
ax.set(xlim=(-5,144),ylim=(-5,147),xlabel='X (from left outside edge)',ylabel='Y (from bottom outside edge)')
ax.set_title('FULL PLATE · 139 × 142 × 6',loc='left',fontsize=12,weight='bold',color=ink)
ax.spines[['top','right']].set_visible(False);ax.tick_params(labelsize=9)
ax2.annotate('Plate center\n(69.5, 71)',center,xytext=(70.5,77),fontsize=9,color=orange,arrowprops={'arrowstyle':'-','color':orange})
def dim(a,b,label):
 ax2.annotate('',b,a,arrowprops={'arrowstyle':'<->','color':ink,'lw':.8,'shrinkA':0,'shrinkB':0})
 mid=(np.asarray(a)+b)/2;ax2.text(*mid,label,ha='center',va='center',fontsize=10,color=ink,bbox={'facecolor':'white','edgecolor':'none','pad':1})
for y in [49.5,69.5,89.5]: ax2.plot([51,69.5],[y,y],color=gray,lw=.5,ls=':')
for x in [59.5,79.5]: ax2.plot([x,x],[44,49.5],color=gray,lw=.5)
dim((59.5,44.5),(79.5,44.5),'20');dim((52,49.5),(52,69.5),'20');dim((52,69.5),(52,89.5),'20')
ax2.set_title('CENTRAL PATTERN',loc='left',fontsize=12,weight='bold',color=ink);ax2.axis('off')
ax3=fig.add_axes([.76,.55,.21,.27]);ax3.set_aspect('equal')
ax3.fill([-4,-1,-1,-2,-2,-4],[0,0,4,4,6,6],fc='#dce8ed',ec=ink,lw=1)
ax3.fill([4,1,1,2,2,4],[0,0,4,4,6,6],fc='#dce8ed',ec=ink,lw=1)
ax3.plot([0,0],[-.8,7.8],ls='--',color=gray,lw=.6)
ax3.annotate('',(2,7),(-2,7),arrowprops={'arrowstyle':'<->','color':blue});ax3.text(0,7.4,'Ø4',ha='center',color=blue)
ax3.annotate('',(1,-.6),(-1,-.6),arrowprops={'arrowstyle':'<->','color':blue});ax3.text(0,-1.4,'Ø2 through',ha='center',color=blue)
ax3.annotate('',(4.7,6),(4.7,4),arrowprops={'arrowstyle':'<->','color':ink});ax3.text(5,5,'2 deep',va='center',fontsize=9)
ax3.set(xlim=(-4.5,8),ylim=(-2,9));ax3.axis('off');ax3.set_title('B–E · COUNTERBORE SECTION',loc='left',fontsize=11,weight='bold',color=ink)
fig.text(.76,.41,'A: Ø6.25 through\nB–E: Ø2 through\n        Ø4 counterbore × 2 deep\nPlate thickness: 6',fontsize=12,color=ink,linespacing=1.6)
fig.text(.43,.27,'CENTER OFFSETS FROM PLATE CENTER',fontsize=11,weight='bold',color=ink)
tax=fig.add_axes([.42,.09,.54,.16]);tax.axis('off')
table=tax.table(cellText=[[r['hole'],f"{r['dx_from_plate_center']:+.2f}",f"{r['dy_from_plate_center']:+.2f}",f"{r['distance_from_plate_center']:.2f}"] for r in rows],colLabels=['Hole','ΔX','ΔY','XY distance'],cellLoc='center',loc='center');table.auto_set_font_size(False);table.set_fontsize(10);table.scale(1,1.35)
for (row,col),cell in table.get_celld().items():
 cell.set_edgecolor('#ccd6db');cell.set_linewidth(.5)
 if row==0: cell.set_facecolor('#e5edf1');cell.set_text_props(weight='bold',color=ink)
fig.text(.045,.15,'Origin: bottom-left bounding-box corner.\nOrange cross: bounding-box center.\nAll distances are center-to-center.',fontsize=10,color=ink,linespacing=1.5)
fig.text(.045,.035,'*STL units assumed to be mm. Circle fits agree with nominal dimensions within 0.0001 mm; this does not imply manufacturing accuracy.',fontsize=9,color=ink)
fig.savefig(out/'central_holes_dimensions.png',dpi=180)
fig.savefig(out/'central_holes_dimensions.svg')
print(out/'central_holes_dimensions.png')
