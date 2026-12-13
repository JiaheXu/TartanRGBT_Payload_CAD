"""Measure and draw the seven holes selected in the user's top-view crop."""
from pathlib import Path
import csv, hashlib, json
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
out=Path(__file__).resolve().parent
source=out.parents[1]/'Payload_top.stl'
report=json.loads((out/'central_holes.json').read_text())
assert hashlib.sha256(source.read_bytes()).hexdigest()==report['sha256']
m=trimesh.load(source,force='mesh');center=np.array(report['plate_xy_center'])
for label,c in [('F',[25.,89.5]),('G',[114.,89.5])]:
 c=np.array(c);checks=[]
 for z in [0,6]:
  v=m.vertices;mask=(abs(v[:,2]-z)<1e-5)&(abs(np.linalg.norm(v[:,:2]-c,axis=1)-2)<.01)
  pts=v[mask,:2];assert len(pts)>=100
  q=pts-c;fit=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q*q).sum(1),rcond=None)[0]
  fc=c+fit[:2];fr=np.sqrt(fit[2]+sum(fit[:2]**2));err=max(abs(np.linalg.norm(pts-fc,axis=1)-fr))
  assert np.linalg.norm(fc-c)<1e-4 and abs(fr-2)<1e-4 and err<1e-4
  checks.append({'z':z,'radius':float(fr),'center':fc.tolist(),'max_radial_residual':float(err)})
 # The hole wall has only its bottom and top rings: no intermediate counterbore step.
 near=v[np.linalg.norm(v[:,:2]-c,axis=1)<3]
 assert set(np.round(near[:,2],5))=={0,6}
 dx,dy=c-center
 report['holes'].append({'hole':label,'x':float(c[0]),'y':float(c[1]),'dx_from_plate_center':float(dx),'dy_from_plate_center':float(dy),'distance_from_plate_center':float(np.linalg.norm(c-center)),'through_diameter':4,'counterbore_diameter':None,'counterbore_depth':None,'circle_fit_checks':checks})
rows=report['holes'];pairs=[]
for i,a in enumerate(rows):
 for b in rows[i+1:]:
  d=np.array([b['x']-a['x'],b['y']-a['y']])
  pairs.append({'holes':a['hole']+'-'+b['hole'],'abs_dx':float(abs(d[0])),'abs_dy':float(abs(d[1])),'center_distance':float(np.linalg.norm(d))})
report['pairwise_center_distances']=pairs
(out/'seven_holes.json').write_text(json.dumps(report,indent=2)+'\n')
for name,data in [('seven_holes',rows),('seven_holes_spacing',pairs)]:
 fields=[k for k in data[0] if k!='circle_fit_checks']
 with (out/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows([{k:r[k] for k in fields} for r in data])
ink='#233747';blue='#167aa6';orange='#cc5d20';gray='#90a0aa'
fig=plt.figure(figsize=(16,10),facecolor='white')
fig.text(.045,.95,'PAYLOAD TOP  |  SEVEN HOLES',fontsize=22,weight='bold',color=ink)
fig.text(.045,.913,'Top view (+Z)  ·  F = left outer hole, G = right outer hole  ·  Dimensions in mm*',fontsize=12,color=ink)
ax=fig.add_axes([.045,.36,.68,.50]);ax.set_aspect('equal');ax.set(xlim=(15,124),ylim=(39,110))
for r in rows:
 c=[r['x'],r['y']]
 ax.add_patch(Circle(c,r['through_diameter']/2,fc='#e5f3f8',ec=blue,lw=1.5))
 if r['counterbore_diameter']:ax.add_patch(Circle(c,r['counterbore_diameter']/2,fill=False,ec=blue,lw=1.2))
 ax.plot(*c,'+',color=blue,ms=5)
 ax.annotate(r['hole'],c,xytext=(11,8),textcoords='offset points',color=blue,weight='bold',fontsize=13)
ax.axvline(center[0],ls='--',lw=.8,color=orange);ax.axhline(center[1],ls='--',lw=.8,color=orange)
ax.plot(*center,'+',color=orange,ms=12,mew=2)
ax.annotate('Plate center\n(69.5, 71)',center,xytext=(82,77),fontsize=10,color=orange,arrowprops={'arrowstyle':'-','color':orange})
def dim(a,b,label):
 ax.annotate('',b,a,arrowprops={'arrowstyle':'<->','color':ink,'lw':.8,'shrinkA':0,'shrinkB':0})
 ax.text(*((np.array(a)+b)/2),label,ha='center',va='center',fontsize=11,color=ink,bbox={'facecolor':'white','edgecolor':'none','pad':2})
for x in [25,69.5,114]:ax.plot([x,x],[91.5,107],color=gray,lw=.6)
dim((25,98),(69.5,98),'44.5');dim((69.5,98),(114,98),'44.5');dim((25,106),(114,106),'89')
for y in [49.5,69.5,89.5]:ax.plot([49,59.5],[y,y],color=gray,lw=.6,ls=':')
dim((50,49.5),(50,69.5),'20');dim((50,69.5),(50,89.5),'20')
for x in [59.5,79.5]:ax.plot([x,x],[43,49.5],color=gray,lw=.6)
dim((59.5,44),(79.5,44),'20')
ax.axis('off')
fig.text(.755,.79,'HOLE SIZES',fontsize=13,weight='bold',color=ink)
fig.text(.755,.65,'A: Ø6.25 through\nF, G: Ø4 through\nB–E: Ø2 through',fontsize=13,color=ink,linespacing=1.8)
fig.text(.755,.55,'B–E top counterbores:\nØ4 × 2 deep\nPlate thickness: 6',fontsize=12,color=ink,linespacing=1.6)
fig.text(.755,.41,'+X right · +Y up\nOrigin at lower-left\nbounding-box corner.\nOrange cross marks the\nplate bounding-box center.',fontsize=10,color=ink,linespacing=1.5)
fig.text(.045,.32,'HOLE CENTERS AND OFFSETS',fontsize=12,weight='bold',color=ink)
tax=fig.add_axes([.045,.095,.91,.20]);tax.axis('off')
cellrows=[[r['hole'],f"{r['through_diameter']:.2f}",f"{r['x']:.2f}",f"{r['y']:.2f}",f"{r['dx_from_plate_center']:+.2f}",f"{r['dy_from_plate_center']:+.2f}",f"{r['distance_from_plate_center']:.2f}"] for r in rows]
table=tax.table(cellText=cellrows,colLabels=['Hole','Through Ø','X','Y','ΔX from center','ΔY from center','XY distance to center'],cellLoc='center',colWidths=[.07,.13,.11,.11,.17,.17,.24],loc='center');table.auto_set_font_size(False);table.set_fontsize(11);table.scale(1,1.45)
for (row,col),cell in table.get_celld().items():
 cell.set_edgecolor('#ccd6db');cell.set_linewidth(.5)
 if row==0:cell.set_facecolor('#e5edf1');cell.set_text_props(weight='bold',color=ink)
fig.text(.045,.04,'*STL units assumed to be mm. Dimensions measured from the mesh; physical manufacturing accuracy is not verified. All spacings are center-to-center.',fontsize=9,color=ink)
fig.savefig(out/'seven_holes_dimensions.png',dpi=180);fig.savefig(out/'seven_holes_dimensions.svg')
print(json.dumps({'new_holes':rows[-2:],'pairwise_center_distances':pairs},indent=2))
