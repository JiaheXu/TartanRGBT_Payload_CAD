from pathlib import Path
import json
import numpy as np, trimesh, pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/three_piece_lid_extra_bosses'
specs=[('Front handle end','front_handle_end',0xd99a47,[0,0,0]),('Middle panel (+3 mounting holes)','middle_sensor_panel',0x388bb5,[0,0,65]),('Rear handle end','rear_handle_end',0x409b83,[0,0,0]),('Main Base (+3 supports)','main_base',0x9ba7af,[0,0,0])]
parts=[];meshes={}
for name,file,color,explode in specs:
 m=trimesh.load(OUT/(file+'.stl'),force='mesh')
 parts.append(dict(name=name,source=str((OUT/(file+'.stl')).relative_to(ROOT)),positions=m.triangles.round(6).ravel().tolist(),normals=np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),indices=list(range(len(m.faces)*3)),color=color,explode=explode))
 meshes[file]=pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean()
(ROOT/'viewer/extra-bosses.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/draggable-lid.html').read_text().replace('./draggable-lid.parts.json','./extra-bosses.parts.json').replace('Draggable lid assembly','Extra middle-panel supports').replace('Move the lid parts','Extra lid supports').replace('Three lid pieces + revised main base','Three added bosses · Four top mounting points for the middle panel').replace('<option value="exploded">','<option value="exploded" selected>').replace('<script type="module" src="./viewer.js">','<script type="module" src="./viewer.js?v=extra-bosses-1">')
s=s.replace('Movement is for viewing only; saved CAD files remain unchanged. Parts can pass through each other.','The lid starts lifted to expose the supports. Reset assembly restores the fitted positions. Dragging changes the view only; parts can pass through each other. Receiving-pocket hardware and load capacity still need validation.')
(ROOT/'viewer/extra-bosses.html').write_text(s)
points={'Existing':[10,75.825,120],'New 1':[10,140,120],'New 2':[164,75.825,120],'New 3':[164,140,120]}
def render(file,top=False):
 p=pv.Plotter(off_screen=True,window_size=(1000,850));p.set_background('white');m=meshes[file]
 p.add_mesh(m,color='#9ba7af' if file=='main_base' else '#388bb5',smooth_shading=True,split_sharp_edges=True,ambient=.5,diffuse=.5,specular=0)
 p.add_mesh(m.extract_feature_edges(feature_angle=35),color='#425564',line_width=.6,lighting=False)
 c=np.array([87,100,60 if file=='main_base' else 110]);direction=np.array([0,0,1] if top else [1,-1.4,1.9]);up=(0,1,0) if top else (0,0,1)
 p.camera_position=[c+direction*600,c,up];p.enable_parallel_projection();p.reset_camera();p.camera.zoom(.9)
 im=p.screenshot(str(OUT/(file+'_preview.png')));pos={}
 for name,point in points.items():
  point=point.copy()
  if top:point[2]=125
  p.renderer.SetWorldPoint(*point,1);p.renderer.WorldToDisplay();x,y,z=p.renderer.GetDisplayPoint();pos[name]=(x,850-y)
 p.close();return im,pos
fig,axes=plt.subplots(1,2,figsize=(16,9),facecolor='white');fig.subplots_adjust(left=.02,right=.98,top=.84,bottom=.2,wspace=.04)
for ax,file,title in zip(axes,['main_base','middle_sensor_panel'],['BASE / THREE ADDED SUPPORTS','MIDDLE LID / MATCHING HOLES']):
 im,pos=render(file,file=='middle_sensor_panel');ax.imshow(im);ax.axis('off');ax.set_title(title,loc='left',fontsize=12,weight='bold',color='#233747')
 offsets={'Existing':(-45,-25),'New 1':(-45,25),'New 2':(45,-30),'New 3':(45,30)} if file=='middle_sensor_panel' else {'Existing':(-50,0),'New 1':(-40,35),'New 2':(45,-25),'New 3':(45,25)}
 for name,xy in pos.items():
  color='#37806c' if name=='Existing' else '#c34c3c';ax.plot(*xy,'o',ms=11,mfc='none',mec=color,mew=1.8)
  ax.annotate(name,xy,xytext=offsets[name],textcoords='offset points',ha='center',fontsize=10,color=color,weight='bold',bbox=dict(fc='white',ec='none',pad=2),arrowprops=dict(arrowstyle='-',color=color))
fig.text(.035,.95,'MIDDLE PANEL  |  FOUR TOP CONNECTIONS TO THE BASE',fontsize=21,weight='bold',color='#233747')
fig.text(.035,.905,'Three new supports + one existing boss · Existing side attachment and eight seam screws retained',fontsize=12,color='#233747')
fig.text(.035,.14,'NEW BASE FEATURES',fontsize=12,weight='bold',color='#233747')
fig.text(.035,.075,'One boss on the tall wall; two posts extend the low wall to the lid.\nOriginal Ø5.7 receiving pockets retained; top bearing plane Z=120 mm.',fontsize=11,color='#233747',linespacing=1.6)
fig.text(.53,.14,'MATCHING LID CHANGES',fontsize=12,weight='bold',color='#233747')
fig.text(.53,.075,'Three Ø4.5 clearance holes; two skirt reliefs with 0.25 mm side gaps.\nTop mounting coordinates: X=10 / 164, Y=75.825 / 140 mm.',fontsize=11,color='#233747',linespacing=1.6)
fig.text(.035,.025,'CAD fit and mesh validity checked. Insert type, screw engagement, electronics clearance and physical strength remain unverified.',fontsize=10,color='#233747')
fig.savefig(OUT/'added_supports.png',dpi=160);fig.savefig(OUT/'added_supports.pdf');plt.close(fig)
print('Saved extra-bosses.html and added_supports.png')
