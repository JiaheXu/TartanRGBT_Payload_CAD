"""Document the saved CAD interfaces; does not alter any manufacturing model."""
from pathlib import Path
import csv, json
import numpy as np
import trimesh, pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'measurements/lid_base_attachment'
SRC = ROOT / 'modified/three_piece_lid_raised_handles'
OUT.mkdir(parents=True, exist_ok=True)
INK = '#233747'
COLORS = {'front':'#d99a47', 'middle':'#388bb5', 'rear':'#409b83', 'base':'#aeb9c1'}
FILES = {'front':'front_handle_end', 'middle':'middle_sensor_panel', 'rear':'rear_handle_end', 'base':'main_base'}
# Point lies at the accessible entrance; coordinate along screw axis is illustrative.
anchors = [
 ('F1','front','Z',[10,30,125],'-Z','base'),
 ('F2','front','Y',[12,-4,105],'+Y','base'),
 ('F3','front','Y',[45,0,12],'+Y','front'),
 ('F4','front','Y',[139,0,12],'+Y','front'),
 ('M1','middle','Z',[10,75.825,125],'-Z','base'),
 ('M2','middle','X',[174,48.5,72],'-X','middle'),
 ('R1','rear','Z',[10,170,125],'-Z','base'),
 ('R2','rear','Y',[12,204,105],'-Y','base'),
 ('R3','rear','X',[174,180,72],'-X','rear'),
 ('R4','rear','Y',[12,200,58],'-Y','rear'),
 ('R5','rear','Y',[162,200,58],'-Y','rear'),
]
cylinders = json.loads((OUT/'cylinders.json').read_text())
rows=[]
for ident,part,axis,point,direction,receiver in anchors:
 i='XYZ'.index(axis); line=np.array(point,dtype=float); line[i]=0
 matches=[]
 for a in cylinders[part]:
  for b in cylinders['base']:
   if not (a['reversed'] and b['reversed']) or a['axis']!=axis or b['axis']!=axis: continue
   if np.linalg.norm(np.array(a['line'])-line)>.01 or np.linalg.norm(np.array(b['line'])-line)>.01: continue
   gap=max(a['bounds'][i],b['bounds'][i])-min(a['bounds'][i+3],b['bounds'][i+3])
   if {a['r'],b['r']}=={2.25,2.85} and 0<=gap<=2: matches.append({'lid':a,'base':b,'axial_gap_mm':round(gap,4)})
 assert matches, ident
 rows.append(dict(id=ident,lid_piece=part,axis=axis,axis_line_mm=line.tolist(),insertion_direction=direction,receiver_part=receiver,clearance_diameter_mm=4.5,receiver_bore_diameter_mm=5.7,cad_matches=matches))
(OUT/'anchor_schedule.json').write_text(json.dumps({'units':'mm','source':str(SRC),'anchors':rows,'note':'Original receiving bores are unthreaded CAD geometry. Insert/thread specification and screw lengths are unconfirmed.'},indent=2)+'\n')
with (OUT/'anchor_schedule.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['ID','Lid piece','Axis','Fixed perpendicular coordinates (mm)','Screw insertion','Receiving pocket in','Clearance diameter','Receiver diameter'])
 for r in rows:w.writerow([r['id'],r['lid_piece'],r['axis'],', '.join(f'{a}={r["axis_line_mm"][i]:g}' for i,a in enumerate('XYZ') if a!=r['axis']),r['insertion_direction'],r['receiver_part'],4.5,5.7])

meshes={}
for key,file in FILES.items():
 m=trimesh.load(SRC/(file+'.stl'),force='mesh')
 meshes[key]=pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean()

def render(name,direction,up,exploded=False):
 p=pv.Plotter(off_screen=True,window_size=(1000,800));p.set_background('white')
 offsets={'base':[0,0,0],'front':[0,-45,35],'middle':[0,0,85],'rear':[0,45,35]}
 for key in ['base','front','middle','rear']:
  mesh=meshes[key].copy()
  if exploded:mesh.translate(offsets[key],inplace=True)
  p.add_mesh(mesh,color=COLORS[key],smooth_shading=True,split_sharp_edges=True,ambient=.55,diffuse=.45,specular=0)
  p.add_mesh(mesh.extract_feature_edges(feature_angle=35),color='#50616c',line_width=.5,lighting=False)
 center=np.array([87,100,95 if exploded else 60])
 p.camera_position=[center+np.array(direction)*700,center,up];p.enable_parallel_projection();p.reset_camera();p.camera.zoom(1.5 if name in ['front','rear'] else 1.1 if name=='right' else .88)
 im=p.screenshot(str(OUT/(name+'.png')))
 def project(pt):
  p.renderer.SetWorldPoint(*pt,1);p.renderer.WorldToDisplay();x,y,_=p.renderer.GetDisplayPoint();return x,800-y
 locations={a[0]:project(a[3]) for a in anchors}
 locations.update({f'J{k+1}':project([x,y,125]) for k,(x,y) in enumerate(( (x,y) for y in [46.5,153.5] for x in [32,67,107,142]))})
 p.close();return im,locations

views=[
 ('top',[0,0,1],[0,1,0],'TOP  |  3 direct anchors + 8 seam screws',{'F1':(-50,12),'M1':(-50,0),'R1':(-50,0)}),
 ('front',[0,-1,0],[0,0,1],'FRONT  |  look along +Y',{'F2':(-50,35),'F3':(-35,-40),'F4':(35,-40)}),
 ('rear',[0,1,0],[0,0,1],'REAR  |  look along -Y',{'R2':(45,35),'R4':(50,-30),'R5':(-50,-30)}),
 ('right',[1,0,0],[0,0,1],'RIGHT SIDE  |  look along -X',{'M2':(-25,45),'R3':(25,45)})]
fig,axs=plt.subplots(2,2,figsize=(16,12),facecolor='white')
fig.subplots_adjust(left=.025,right=.975,top=.88,bottom=.1,hspace=.15,wspace=.08)
for ax,(name,direction,up,title,labels) in zip(axs.ravel(),views):
 im,loc=render(name,direction,up);ax.imshow(im);ax.axis('off');ax.set_title(title,loc='left',fontsize=13,weight='bold',color=INK)
 for ident,offset in labels.items():
  part=next(a[1] for a in anchors if a[0]==ident);xy=loc[ident]
  ax.plot(*xy,'o',ms=11,mfc='none',mec='#c3333c',mew=1.7)
  ax.annotate(ident,xy,xytext=offset,textcoords='offset points',fontsize=12,weight='bold',ha='center',color=INK,bbox=dict(boxstyle='round,pad=.25',fc='white',ec=COLORS[part],lw=2),arrowprops=dict(arrowstyle='-',color=INK))
 if name=='top':
  for k in range(8):
   xy=loc[f'J{k+1}'];ax.plot(*xy,marker='s',ms=7,mfc='none',mec='#952e87',mew=1.5)
  ax.text(.66,.08,'Purple squares:\n4 screws per seam',transform=ax.transAxes,fontsize=10,color='#952e87')
fig.text(.035,.958,'HOW THE THREE LID PIECES ATTACH TO THE BASE',fontsize=21,weight='bold',color=INK)
fig.text(.035,.922,'Orange: front end (F)     Blue: middle panel (M)     Green: rear end (R)     Gray: revised main base',fontsize=12,color=INK)
fig.text(.035,.06,'11 direct base attachment axes: F1-F4, M1-M2, R1-R5.  Red rings locate the screw axes; some entrances sit inside recessed features.',fontsize=11,color=INK)
fig.text(.035,.027,'Actual saved CAD, handles and sensor hidden. Original holes: Ø4.5 clearance / Ø5.7 receiving bore; insert type and bolt lengths are not specified in CAD.',fontsize=10,color=INK)
fig.savefig(OUT/'attachment_map.png',dpi=160);fig.savefig(OUT/'attachment_map.pdf');plt.close(fig)

im,_=render('exploded',[1,-1.7,1.5],[0,0,1],True)
fig=plt.figure(figsize=(16,10),facecolor='white')
fig.text(.035,.95,'THREE-PIECE LID  |  ATTACHMENT AND ASSEMBLY',fontsize=22,weight='bold',color=INK)
fig.text(.035,.908,'Existing base interfaces retained. Eight added M4 joints connect the middle panel to the two end pieces.',fontsize=12,color=INK)
ax=fig.add_axes([.005,.18,.55,.66]);ax.imshow(im);ax.axis('off');ax.set_title('EXPLODED CAD  /  SEPARATION FOR CLARITY',fontsize=11,loc='left',color=INK,weight='bold')
ax=fig.add_axes([.6,.44,.36,.34]);ax.set_aspect('equal')
# Nominal section at X=32 through front seam, with CAD-derived profiles.
from shapely.geometry import Polygon as Poly, box
end=Poly([(30,120),(33.8,120),(33.8,113.5),(53,113.5),(53,120),(39.8,120),(39.8,125),(30,125)])
end=end.difference(box(44.25,112,48.75,126)).difference(box(42.1,114.2,53.1,117.8))
mid=box(40.2,120,63,125).difference(box(44.25,112,48.75,126)).difference(box(42.3,122.6,50.7,126))
for geom,color in [(end,COLORS['front']),(mid,COLORS['middle'])]:
 for g in (geom.geoms if hasattr(geom,'geoms') else [geom]):
  ax.add_patch(Polygon(np.array(g.exterior.coords),fc=color,ec=INK,lw=1))
  for h in g.interiors:ax.add_patch(Polygon(np.array(h.coords),fc='white',ec=INK))
ax.add_patch(Rectangle((44.5,112.6),4,10,fc='#818d96',ec=INK,lw=.6))
ax.add_patch(Rectangle((42.7,122.6),7.6,2.2,fc='#818d96',ec=INK,lw=.6))
for x in [42.46,48.5]:ax.add_patch(Rectangle((x,114.6),2.04,3.2,fc='#a4adb5',ec=INK,lw=.6))
ax.annotate('M4 × 10 button-head screw',(46.5,124),xytext=(30,130),fontsize=10,arrowprops={'arrowstyle':'-','color':INK})
ax.annotate('M4 nut in side-loading slot',(50,116),xytext=(31,108),fontsize=10,arrowprops={'arrowstyle':'-','color':INK})
ax.annotate('Middle panel',(58,123),xytext=(53,128),fontsize=10,arrowprops={'arrowstyle':'-','color':INK})
ax.set(xlim=(28,65),ylim=(106,133),xlabel='Y (mm)',ylabel='Z (mm)');ax.spines[['top','right']].set_visible(False)
ax.set_title('SECTION THROUGH ONE OF 8 SEAM JOINTS',loc='left',fontsize=11,weight='bold',color=INK)
fig.text(.6,.335,'The middle panel rests on the end-piece ledges.\nFour M4 screws at each seam clamp it onto the ledges.\nThe end pieces transfer this load into the base.',fontsize=12,color=INK,linespacing=1.6)
fig.text(.035,.18,'ASSEMBLY ORDER',fontsize=12,weight='bold',color=INK)
fig.text(.035,.105,'1  Attach handles to the end pieces; preload the eight M4 nuts.\n2  Secure front and rear pieces at F1-F4 and R1-R5.\n3  Seat the middle panel; fit M1-M2 and the eight seam screws.',fontsize=12,color=INK,linespacing=1.6)
fig.text(.6,.15,'Handle bolts attach to the end pieces only.\nThey do not pass into the main base.\nThe original receiving-bore hardware still needs specification.',fontsize=11,color=INK,linespacing=1.5)
fig.text(.035,.035,'No CAD changes in this documentation. Aligned hole geometry verified; thread engagement, driver access and physical carrying strength are not validated.',fontsize=10,color=INK)
fig.savefig(OUT/'attachment_overview.png',dpi=160);fig.savefig(OUT/'attachment_overview.pdf');plt.close(fig)
print('Verified 11 interface axes; saved attachment maps, overview, and JSON/CSV schedule to',OUT)
