"""Draw the read-only VLP-16 clearance findings and prepare a viewer page."""
from pathlib import Path
import json, math
import numpy as np
import trimesh
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'measurements/vlp16_collision'
r=json.loads((OUT/'collision_report.json').read_text());d=json.loads((ROOT/'modified/three_piece_lid/design_report.json').read_text())
parts=json.loads((ROOT/'viewer/three-piece.parts.json').read_text())
m=trimesh.load(OUT/'vlp16_envelope.stl',force='mesh')
parts.append({'name':'VLP-16 housing envelope (cable excluded)','source':'measurements/vlp16_collision/vlp16_envelope.stl','positions':m.triangles.round(6).ravel().tolist(),'normals':np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),'indices':list(range(len(m.faces)*3)),'color':0x687580,'explode':[0,0,95]})
(ROOT/'viewer/vlp16-check.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/three-piece.html').read_text().replace('./three-piece.parts.json','./vlp16-check.parts.json').replace('Three-piece lid · Prototype','VLP-16 · Clearance check').replace('<h1>Three-piece lid</h1>','<h1>VLP-16 clearance</h1>').replace('Sensor panel + two handle ends · Prototype 1','Direct mount · Manufacturer housing envelope').replace('Middle panel retains all seven sensor holes. End pieces use the existing handle design. Target payload: 0.5–1 kg; load testing is still required.','Housing clears handles by 28.35 mm, but handles intrude into the optical keep-out zone. Mounting holes need correction. The envelope excludes cable routing; production models are unchanged.')
(ROOT/'viewer/vlp16-check.html').write_text(s)
ink='#233747';purple='#7b69ae';red='#c34c3c';blue='#388bb5'
fig=plt.figure(figsize=(17,10),facecolor='white')
fig.text(.04,.95,'VLP-16  |  DIRECT-MOUNT COLLISION CHECK',fontsize=22,weight='bold',color=ink)
fig.text(.04,.91,'Body centered at A = (87, 100), seated on lid Z=125  ·  Housing envelope Ø103.3 × 72.7 mm  ·  Cable excluded',fontsize=12,color=ink)
a=fig.add_axes([.05,.33,.27,.53]);a.set_aspect('equal')
a.add_patch(Rectangle((0,0),174,200,fc='#edf2f5',ec='#728795',lw=1))
for y in [10,190]:a.add_patch(Rectangle((3,y-10),168,20,fc=purple,alpha=.75));a.text(87,y,'HANDLE',ha='center',va='center',color='white',fontsize=9)
for y in [40,160]:a.axhline(y,color='#b89569',ls='--',lw=.7)
a.add_patch(Circle((87,100),51.65,fc='#b4bec6',ec=ink,alpha=.55,lw=1.2))
for h in d['seven_sensor_holes']:
 x,y=h['x'],h['y'];col=red if h['hole'] in 'BCDE' else blue
 a.add_patch(Circle((x,y),h['through_diameter']/2,fill=False,ec=col,lw=1.5));a.text(x+4,y+3,h['hole'],fontsize=10,color=col,weight='bold')
for ya,yb in [(20,48.35),(151.65,180)]:
 a.annotate('',(87,yb),(87,ya),arrowprops={'arrowstyle':'<->','color':ink});a.text(91,(ya+yb)/2,'28.35',va='center',fontsize=9,color=ink)
a.set(xlim=(-5,179),ylim=(-5,205),xlabel='X (mm)',ylabel='Y (mm)');a.set_title('TOP VIEW · FOUR IMU HOLES COVERED',loc='left',fontsize=11,weight='bold',color=ink);a.spines[['top','right']].set_visible(False)
slope=math.tan(math.radians(14.5))
def side(rect,raise_mm,title):
 ax=fig.add_axes(rect);ax.set_aspect('equal');base=125+raise_mm
 ax.add_patch(Rectangle((-5,120),210,5,fc='#388bb5',ec=ink,lw=.7))
 for y in [0,180]:ax.add_patch(Rectangle((y,125),20,40,fc=purple,ec=ink,lw=.7))
 ax.add_patch(Rectangle((48.35,base),103.3,72.7,fc='#b4bec6',ec=ink,lw=1.1))
 if raise_mm:ax.add_patch(Rectangle((75,125),50,raise_mm,fill=False,ec='#388bb5',ls='--',lw=1.2));ax.text(100,145,'40 mm\nconcept',ha='center',va='center',fontsize=8,color=blue)
 for yy in [np.linspace(-10,48.35,100),np.linspace(151.65,210,100)]:
  dist=abs(yy-100);lo=base+22.5-(dist-51.65)*slope;hi=base+53.1+(dist-51.65)*slope
  ax.fill_between(yy,lo,hi,color=red,alpha=.12);ax.plot(yy,lo,color=red,lw=1);ax.plot(yy,hi,color=red,lw=1)
 ax.text(100,base+37,'VLP-16',ha='center',va='center',fontsize=10,color=ink)
 ax.set(xlim=(-10,210),ylim=(115,245),xlabel='Y (mm)',ylabel='Z (mm)');ax.set_title(title,loc='left',fontsize=11,weight='bold',color=ink);ax.spines[['top','right']].set_visible(False);ax.tick_params(labelsize=8)
side([.38,.57,.26,.29],0,'DIRECT MOUNT · SCAN ZONE BLOCKED')
side([.70,.57,.26,.29],40,'40 mm RAISE · HANDLES CLEAR ZONE')
fig.text(.39,.47,'Red shading: manufacturer optical keep-out zone.\nPurple: handle silhouette; housing and lid do not collide.',fontsize=11,color=ink,linespacing=1.5)
need=max(x['minimum_raise_to_put_entire_handle_below_keepout_mm'] for x in r['optical_keepout']['handle_checks'])
fig.text(.39,.36,f'Entire handle meshes require ≥{need:.2f} mm lift in this model.\nA 40 mm raise gives ≈5.03 mm vertical optical margin.\nThis excludes operator hands and any added bracket/IMU.',fontsize=11,color=ink,linespacing=1.5)
fig.text(.04,.255,'MOUNTING INTERFACE — CORRECTIONS NEEDED',fontsize=13,weight='bold',color=ink)
fig.text(.04,.15,'Center A: Ø6.25 lid hole < Ø6.35 nominal ¼-20 screw\nF/G: current spacing 89.00; sensor locating-pin spacing 88.90\nThe two outer features locate pins; only the center is threaded.',fontsize=12,color=ink,linespacing=1.6)
fig.text(.57,.255,'IMU PLACEMENT',fontsize=13,weight='bold',color=ink)
fig.text(.57,.15,'All four small holes lie beneath the VLP-16 footprint.\nAn IMU mounted above the lid at these holes needs\na different location or a verified raised arrangement.',fontsize=12,color=ink,linespacing=1.6)
fig.text(.04,.065,'Source: Velodyne VLP-16 User Manual, mechanical/optical drawings C-2 and C-4 (pp.104/106), mirrored by Clearpath.\nRead-only assessment: no lid/base CAD changed. Full cable, IMU body, hand clearance and hardware tolerances are not verified.',fontsize=9,color=ink,linespacing=1.5)
fig.savefig(OUT/'collision_overview.png',dpi=180);fig.savefig(OUT/'collision_overview.svg');plt.close(fig)
print(OUT/'collision_overview.png')
