from pathlib import Path
import json
import numpy as np, trimesh, pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Polygon,Circle
from shapely.geometry import box as rect

ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/symmetric_mounts_short_bolts';INK='#233747'
parts=json.loads((ROOT/'viewer/flat-middle.parts.json').read_text());meshes={}
for p in parts:
 file=Path(p['source']).name;p['source']=str((OUT/file).relative_to(ROOT));m=trimesh.load(OUT/file,force='mesh')
 if file=='middle_sensor_panel.stl':p['name']='Middle plate / symmetric fixings'
 if file=='main_base.stl':p['name']='Base / symmetric screw bosses'
 if file.startswith('handle_'):p['name']=('Front' if file=='handle_front.stl' else 'Rear')+' handle / short M5 bolts'
 p.update(positions=m.triangles.round(6).ravel().tolist(),normals=np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),indices=list(range(len(m.faces)*3)))
 meshes[file]=pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean()
(ROOT/'viewer/symmetric-short-bolts.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/flat-middle-lid.html').read_text().replace('./flat-middle.parts.json','./symmetric-short-bolts.parts.json').replace('<title>Flat middle plate</title>','<title>Symmetric mounts and short handle bolts</title>').replace('<h1>Flat middle lid</h1>','<h1>Symmetric mounts + short bolts</h1>').replace('5 mm plate · All 23 hole locations retained','5 mm plate · Four unused holes removed · M5 × 20/25 handle screws').replace('viewer.js?v=flat-middle-1','viewer.js?v=symmetric-short-1')
start=s.index('<p>Inspect either end lid');end=s.index('</p>',start)+4
s=s[:start]+'<p>The four main fixing points are symmetric about the central hole. Sensor holes stay in place. Handles keep Ø5.5 bores and use nuts inserted into pockets near their feet; screws enter from underneath the end lids. Inspect a handle to see the pockets. Reset assembly restores fitted positions.</p>'+s[end:]
(ROOT/'viewer/symmetric-short-bolts.html').write_text(s)
def render(file,top=False):
 p=pv.Plotter(off_screen=True,window_size=(1100,950));p.set_background('white');mesh=meshes[file]
 p.add_mesh(mesh,color='#388bb5' if file.startswith('middle') else '#9ba7af',smooth_shading=True,split_sharp_edges=True,ambient=.5,diffuse=.5,specular=0)
 p.add_mesh(mesh.extract_feature_edges(feature_angle=35),color='#425564',line_width=.55,lighting=False)
 c=(mesh.points.min(0)+mesh.points.max(0))/2;direction=np.array([0,0,1] if top else [1,-1.4,1.8]);up=(0,1,0) if top else (0,0,1)
 p.camera_position=[c+direction*650,c,up];p.enable_parallel_projection();p.reset_camera();p.camera.zoom(.93)
 im=p.screenshot();positions={}
 for x,y in [(10,75.825),(10,124.175),(164,75.825),(164,124.175),(87,100)]:
  p.renderer.SetWorldPoint(x,y,125 if top else 120,1);p.renderer.WorldToDisplay();a,b,_=p.renderer.GetDisplayPoint();positions[x,y]=(a,950-b)
 p.close();del p;return im,positions
fig,axes=plt.subplots(1,2,figsize=(16,9),facecolor='white');fig.subplots_adjust(top=.84,bottom=.19,left=.02,right=.98,wspace=.03)
for ax,file,title in zip(axes,['middle_sensor_panel.stl','main_base.stl'],['MIDDLE PLATE / TOP','BASE / OLD MOUNTING BLOCK REMOVED']):
 im,positions=render(file,file.startswith('middle'));ax.imshow(im);ax.axis('off');ax.set_title(title,loc='left',fontsize=12,weight='bold',color=INK)
 for key,xy in positions.items():ax.plot(*xy,marker='+' if key==(87,100) else 'o',ms=13,mfc='none',mec='#b43e35' if key==(87,100) else '#27816b',mew=1.8)
 if file.startswith('middle'):
  c=positions[87,100];ax.axvline(c[0],color='#b43e35',ls='--',lw=.8);ax.axhline(c[1],color='#b43e35',ls='--',lw=.8)
fig.text(.035,.95,'SYMMETRIC MIDDLE-LID FIXINGS',fontsize=23,weight='bold',color=INK)
fig.text(.035,.9,'Four unused plate holes removed; matching base protrusion removed. Seven LiDAR / IMU holes remain unchanged.',fontsize=12,color=INK)
fig.text(.035,.13,'Green circles: four main mounts at X=10 / 164, Y=75.825 / 124.175 mm.\nThey form a 154 × 48.35 mm rectangle centered on (87,100). The eight seam fixings are also symmetric.',fontsize=12,color=INK,linespacing=1.6)
fig.text(.035,.045,'Middle plate: 5 mm thick, 19 holes total. CAD fit and watertight exports checked; fastener fit and physical load capacity remain untested.',fontsize=10,color=INK)
fig.savefig(OUT/'symmetric_mounts.png',dpi=160);fig.savefig(OUT/'symmetric_mounts.pdf');plt.close(fig)

fig=plt.figure(figsize=(13,9),facecolor='white');fig.text(.04,.95,'RAISED HANDLE  |  SHORT SCREW CONNECTION',fontsize=22,weight='bold',color=INK)
fig.text(.04,.9,'Existing Ø5.5 holes and 90 mm handle height retained. Front-foot section shown; rear slots open in the opposite direction.',fontsize=11,color=INK)
ax=fig.add_axes([.06,.21,.57,.61]);ax.set_aspect('equal')
handle=rect(0,125,20,145).difference(rect(7.25,124,12.75,146)).difference(rect(-1,130.2,14.849742,134.6))
lid=rect(0,120,20,125).difference(rect(7.25,119,12.75,126))
for shape,color in [(handle,'#7b69ae'),(lid,'#d99a47')]:
 for g in (shape.geoms if hasattr(shape,'geoms') else [shape]):ax.add_patch(Polygon(np.array(g.exterior.coords),fc=color,ec=INK,lw=1))
# Illustrative nominal M5 head, shaft, nut and washer in section (no threads).
ax.add_patch(Rectangle((7.5,119),5,20,fc='#8d9aa4',ec=INK,lw=.8))
ax.add_patch(Rectangle((5.75,114),8.5,5,fc='#8d9aa4',ec=INK,lw=.8))
for ya,yb in [(5,7.25),(12.75,15)]:ax.add_patch(Rectangle((ya,119),yb-ya,1,fc='#a9b3bb',ec=INK,lw=.6))
for ya,yb in [(5.3812,7.5),(12.5,14.6188)]:ax.add_patch(Rectangle((ya,130.2),yb-ya,4,fc='#a9b3bb',ec=INK,lw=.8))
ax.annotate('Nut slides in here',(3,132.4),xytext=(-8,132.4),ha='center',fontsize=10,arrowprops={'arrowstyle':'->','color':INK})
ax.annotate('M5 screw from below',(10,114),xytext=(10,108),ha='center',fontsize=10,arrowprops={'arrowstyle':'->','color':INK})
ax.annotate('20 mm shaft',(12.5,138),xytext=(23,140),fontsize=10,arrowprops={'arrowstyle':'-','color':INK})
ax.annotate('5 mm lid',(17,122.5),xytext=(24,122.5),fontsize=10,arrowprops={'arrowstyle':'-','color':INK})
ax.set(xlim=(-12,37),ylim=(106,147),xlabel='Y (mm)',ylabel='Z (mm)');ax.spines[['top','right']].set_visible(False)
fig.text(.67,.77,'PER TWO HANDLES',fontsize=13,weight='bold',color=INK)
fig.text(.67,.65,'4 × M5 × 20 screws\n(or M5 × 25)\n4 × M5 hex nuts\n4 × washers',fontsize=13,color=INK,linespacing=1.8)
fig.text(.67,.48,'NUT POCKETS',fontsize=13,weight='bold',color=INK)
fig.text(.67,.36,'8.4 mm across flats\n4.4 mm high\nSized for 8 mm AF × 4 mm nuts\n5.2 mm plastic below the nut',fontsize=11,color=INK,linespacing=1.7)
fig.text(.04,.12,'Assembly: insert nuts through the side pockets; fit screws upward through the end lids and into the handles.\nUse a 1 mm washer, maximum Ø10 mm. Attach the handles before installing the end lids on the base.',fontsize=12,color=INK,linespacing=1.6)
fig.text(.04,.035,'Nominal hardware section, threads omitted. Check actual hardware and printed nut-pocket fit. Handle strength is not load-tested.',fontsize=10,color=INK)
fig.savefig(OUT/'short_handle_bolts.png',dpi=160);fig.savefig(OUT/'short_handle_bolts.pdf');plt.close(fig)
print('Saved symmetric-short-bolts.html and both design sheets.')
