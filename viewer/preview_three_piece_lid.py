"""Create interactive-viewer data and review sheets from validated STL exports."""
from pathlib import Path
import json
import numpy as np
import trimesh
import pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Rectangle,Polygon
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/three_piece_lid'
report=json.loads((OUT/'design_report.json').read_text())
assert report['vertical_assembly_gap_mm']==0
specs=[('Front handle end','front_handle_end',0xd99a47,[0,-38,0]),('Middle sensor panel','middle_sensor_panel',0x388bb5,[0,0,55]),('Rear handle end','rear_handle_end',0x409b83,[0,38,0]),('Main Base (+4 holes)','../main_base_extra_holes/main_base_extra_holes',0x9ba7af,[0,0,-45]),('Front handle','handle_front',0x7b69ae,[0,-38,35]),('Rear handle','handle_rear',0x7b69ae,[0,38,35])]
parts=[];meshes=[]
for name,file,color,explode in specs:
 path=(OUT/(file+'.stl')).resolve();m=trimesh.load(path,force='mesh');assert m.is_watertight
 # Preserve STL face normals at sharp CAD edges.
 vertices=m.triangles.reshape(-1,3);normals=np.repeat(m.face_normals,3,axis=0)
 parts.append({'name':name,'source':str(path.relative_to(ROOT)),'positions':vertices.round(6).ravel().tolist(),'normals':normals.round(6).ravel().tolist(),'indices':list(range(len(vertices))),'color':color,'explode':explode})
 faces=np.c_[np.full(len(m.faces),3),m.faces].ravel();meshes.append(pv.PolyData(m.vertices,faces).clean())
(ROOT/'viewer/three-piece.parts.json').write_text(json.dumps(parts,separators=(',',':')))
def render(name,indices,exploded=False,underside=False):
 p=pv.Plotter(off_screen=True,window_size=(1100,1100));p.set_background('white');verts=[]
 for i in indices:
  mesh=meshes[i].copy();offset=specs[i][3] if exploded else [0,0,0];mesh.translate(offset,inplace=True);verts.append(mesh.points)
  color=f'#{specs[i][2]:06x}'
  p.add_mesh(mesh,color=color,smooth_shading=True,split_sharp_edges=True,feature_angle=30,ambient=.5,diffuse=.5,specular=0)
  p.add_mesh(mesh.extract_feature_edges(feature_angle=35),color='#425564',line_width=.55,lighting=False)
 v=np.vstack(verts);c=(v.min(0)+v.max(0))/2
 direction=np.array([1,-1.7,-1.5] if underside else [1,-1.7,1.7])
 p.camera_position=[c+direction*600,c,(0,0,1)];p.enable_parallel_projection();p.reset_camera()
 im=p.screenshot(str(OUT/(name+'.png')));assert im.std()>10;p.close();return im
assembled=render('assembled',list(range(6)))
exploded=render('exploded',list(range(6)),True)
underside=render('underside_three_parts',[0,1,2],True,True)
ink='#233747';fig=plt.figure(figsize=(18,10),facecolor='white')
fig.text(.035,.95,'THREE-PIECE LID  |  PROTOTYPE 1',fontsize=23,weight='bold',color=ink)
fig.text(.035,.912,'0.5–1 kg sensor payload design target  ·  Two reused handles  ·  Current main base retained  ·  Dimensions in mm',fontsize=12,color=ink)
for rect,img,title in [([.015,.24,.32,.62],assembled,'ASSEMBLED'),([.34,.24,.32,.62],exploded,'EXPLODED')]:
 a=fig.add_axes(rect);a.imshow(img);a.axis('off');a.set_title(title,loc='left',weight='bold',fontsize=12,color=ink)
a=fig.add_axes([.71,.23,.25,.64]);a.set_aspect('equal')
for i in [0,1,2]:
 m=trimesh.load(OUT/(specs[i][1]+'.stl'));section=m.section(plane_origin=[0,0,124],plane_normal=[0,0,1])
 for line in section.discrete:a.plot(line[:,0],line[:,1],color=f'#{specs[i][2]:06x}',lw=.8)
for y in [40,160]:a.axhline(y,color='#b46534',ls='--',lw=.8);a.text(178,y,f'{y}',va='center',fontsize=9,color=ink)
for y in [10,190]:a.add_patch(Rectangle((3,y-10),168,20,fc='#7b69ae',ec='none',alpha=.15));a.text(87,y,'HANDLE',ha='center',va='center',fontsize=8,color='#5d4b8e')
for h in report['seven_sensor_holes']:a.text(h['x']+4,h['y']+3,h['hole'],fontsize=8,color='#167aa6')
for x,y in report['joint_bolts_xy']:a.add_patch(Circle((x,y),4.2,fill=False,color='#b46534',lw=1))
a.set(xlim=(-8,197),ylim=(-60,260),xlabel='X',ylabel='Y');a.set_title('TOP / SPLIT LOCATIONS',loc='left',fontsize=12,weight='bold',color=ink)
a.spines[['top','right']].set_visible(False);a.tick_params(labelsize=8)
fig.text(.035,.18,'ORANGE + GREEN  /  HANDLE ENDS',fontsize=12,weight='bold',color=ink)
fig.text(.035,.105,'Reused handles at Y=10 / 190\nUnderlap flanges support the middle panel\n4 M5 bolts secure the handles',fontsize=11,color=ink,linespacing=1.5)
fig.text(.37,.18,'BLUE  /  SENSOR PANEL',fontsize=12,weight='bold',color=ink)
fig.text(.37,.105,'119.6 mm between seams · 5 mm roof\nAll seven holes retained at current positions\nTwo 6 mm underside ribs · 8 recessed M4 joints',fontsize=11,color=ink,linespacing=1.5)
fig.text(.71,.18,'JOINTS / FIT',fontsize=12,weight='bold',color=ink)
fig.text(.71,.105,'0.4 mm seam gaps\nDirect bearing on underlap ledges\nSide-loading M4 nuts',fontsize=11,color=ink,linespacing=1.5)
fig.text(.035,.04,'Geometry and added-feature/base clearances checked. Load capacity, print tolerances, electronics clearance and sensor field of view require physical verification.',fontsize=10,color=ink)
fig.savefig(OUT/'design_overview.png',dpi=180);fig.savefig(OUT/'design_overview.svg');plt.close(fig)
# Joint section through an M4 screw. Hardware is a nominal illustrative section.
fig=plt.figure(figsize=(15,9),facecolor='white');fig.text(.04,.95,'THREE-PIECE LID  |  UNDERSIDE AND JOINT',fontsize=21,weight='bold',color=ink)
a=fig.add_axes([.02,.22,.52,.65]);a.imshow(underside);a.axis('off');a.set_title('UNDERSIDE · TWO RIBS + END-PIECE LEDGES',loc='left',fontsize=11,weight='bold',color=ink)
b=fig.add_axes([.59,.30,.37,.49]);b.set_aspect('equal')
from shapely.geometry import Polygon as Poly,box as B
end=Poly([(30,120),(33.8,120),(33.8,113.5),(53,113.5),(53,120),(39.8,120),(39.8,125),(30,125)])
end=end.difference(B(44.25,112,48.75,125)).difference(B(42.1,114.2,53.1,117.8))
mid=B(40.2,120,63,125).difference(B(44.25,112,48.75,125.1)).difference(B(42.3,122.6,50.7,125.1))
for geom,color in [(end,'#d99a47'),(mid,'#388bb5')]:
 for g in (geom.geoms if hasattr(geom,'geoms') else [geom]):
  b.add_patch(Polygon(np.array(g.exterior.coords),fc=color,ec=ink,lw=1))
  for hole in g.interiors:b.add_patch(Polygon(np.array(hole.coords),fc='white',ec=ink,lw=.8))
b.add_patch(Rectangle((44.5,112.6),4,10,fc='#7d858b',ec=ink,lw=.7))
b.add_patch(Rectangle((42.7,122.6),7.6,2.2,fc='#7d858b',ec=ink,lw=.7))
for x in [42.46,48.5]:b.add_patch(Rectangle((x,114.6),2.04,3.2,fc='#9ba5ab',ec=ink,lw=.7))
b.annotate('Flush M4 button head',(46.5,124),xytext=(33,131),fontsize=10,arrowprops={'arrowstyle':'-','color':ink})
b.annotate('M4 nut slides in from this edge',(52,116),xytext=(54,108.5),ha='center',fontsize=9,arrowprops={'arrowstyle':'->','color':ink})
b.annotate('0.4 seam',(40,124),xytext=(29,128),fontsize=9,arrowprops={'arrowstyle':'-','color':ink})
b.set(xlim=(28,65),ylim=(107,133),xlabel='Y (mm)',ylabel='Z (mm)');b.set_title('SECTION THROUGH FRONT JOINT AT X=32',loc='left',fontsize=11,weight='bold',color=ink)
b.spines[['top','right']].set_visible(False)
fig.text(.04,.15,'8 × M4 × 10 button-head screws + 8 × M4 hex nuts\n4 × M5 × 25 socket-head screws + 4 × M5 nuts + 4 × underside washers',fontsize=12,color=ink,linespacing=1.6)
fig.text(.59,.15,'Joint bore Ø4.5 · Head recess Ø8.4 × 2.4 deep\nNut slot 7.4 wide × 3.6 high · Rib web 4 wide × 6 deep',fontsize=11,color=ink,linespacing=1.6)
fig.text(.04,.055,'Assembly: fit the handles and load the nuts, secure end pieces to the base, then lower and bolt the middle panel. Retain original base fasteners.\nAllow up to 10 mm below the original roof for new handle hardware; check internal components before printing.',fontsize=10,color=ink,linespacing=1.5)
fig.savefig(OUT/'joint_details.png',dpi=180);fig.savefig(OUT/'joint_details.svg');plt.close(fig)
print('Saved viewer data, design_overview.png and joint_details.png')
