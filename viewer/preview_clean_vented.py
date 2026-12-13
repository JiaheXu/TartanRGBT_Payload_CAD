from pathlib import Path
import json
import numpy as np, trimesh, pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/vented_ends_clean_middle'
specs=[('Front vented handle lid','front_handle_end',0xd99a47,[0,-35,25]),('Clean middle sensor lid','middle_sensor_panel',0x388bb5,[0,0,65]),('Rear vented handle lid','rear_handle_end',0x409b83,[0,35,25]),('Main base with integrated side sections','main_base',0x9ba7af,[0,0,0]),('Raised front handle','handle_front',0x7b69ae,[0,-35,25]),('Raised rear handle','handle_rear',0x7b69ae,[0,35,25])]
parts=[];meshes=[]
for name,file,color,explode in specs:
 m=trimesh.load(OUT/(file+'.stl'),force='mesh')
 parts.append(dict(name=name,source=str((OUT/(file+'.stl')).relative_to(ROOT)),positions=m.triangles.round(6).ravel().tolist(),normals=np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),indices=list(range(len(m.faces)*3)),color=color,explode=explode))
 meshes.append(pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean())
(ROOT/'viewer/vented-clean.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/draggable-lid.html').read_text().replace('./draggable-lid.parts.json','./vented-clean.parts.json').replace('Draggable lid assembly','Vented ends and clean middle lid').replace('Move the lid parts','Vented lids + clean middle').replace('Three lid pieces + revised main base','20 ventilation slots · Three side sections moved into the base').replace('<option value="exploded">','<option value="exploded" selected>').replace('<script type="module" src="./viewer.js">','<script type="module" src="./viewer.js?v=vented-clean-1">')
s=s.replace('Movement is for viewing only; saved CAD files remain unchanged. Parts can pass through each other.','Inspect either end lid to see its ten ventilation slots. The middle lid keeps its two ribs; its three former hanging side sections now belong to the base. Reset assembly restores the fitted positions. Dragging changes the view only. Thermal performance and carrying strength are untested.')
(ROOT/'viewer/vented-clean-lid.html').write_text(s)

def render(name,indices,exploded=False,top=False,underside=False,old_middle=False):
 p=pv.Plotter(off_screen=True,window_size=(1050,1000));p.set_background('white');vv=[]
 for i in indices:
  mesh=meshes[i].copy()
  if old_middle:
   m=trimesh.load(ROOT/'modified/three_piece_lid_extra_bosses/middle_sensor_panel.stl',force='mesh');mesh=pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean()
  if exploded:mesh.translate(specs[i][3],inplace=True)
  vv.append(mesh.points)
  p.add_mesh(mesh,color=f'#{specs[i][2]:06x}',smooth_shading=True,split_sharp_edges=True,ambient=.5,diffuse=.5,specular=0)
  p.add_mesh(mesh.extract_feature_edges(feature_angle=35),color='#425564',line_width=.5,lighting=False)
 v=np.vstack(vv);c=(v.min(0)+v.max(0))/2
 direction=np.array([0,0,1] if top else [1,-1.3,-1.3] if underside else [1,-1.5,1.8]);up=(0,1,0) if top else (0,0,1)
 p.camera_position=[c+direction*700,c,up];p.enable_parallel_projection();p.reset_camera();p.camera.zoom(.96)
 im=p.screenshot(str(OUT/(name+'.png')));p.close();return im
exploded=render('exploded_assembly',list(range(6)),True)
top=render('vented_lids_top',[0,1,2],top=True)
ink='#233747';fig=plt.figure(figsize=(16,10),facecolor='white')
fig.text(.035,.95,'VENTED HANDLE LIDS  +  CLEAN MIDDLE PANEL',fontsize=22,weight='bold',color=ink)
fig.text(.035,.91,'Three side sections are now integrated into the base. Middle panel retains two underside ribs and its mounting holes.',fontsize=12,color=ink)
for rect,im,title in [([.01,.21,.55,.65],exploded,'EXPLODED ASSEMBLY'),([.61,.21,.36,.65],top,'TOP / HANDLES HIDDEN')]:
 ax=fig.add_axes(rect);ax.imshow(im);ax.axis('off');ax.set_title(title,fontsize=12,loc='left',weight='bold',color=ink)
fig.text(.035,.15,'VENTILATION',fontsize=12,weight='bold',color=ink)
fig.text(.035,.08,'10 slots per handle-end lid · Original rounded/chamfered profile\n17 × 5 mm entrances · 16 × 4 mm throats · Two rows of five',fontsize=11,color=ink,linespacing=1.6)
fig.text(.61,.15,'MIDDLE / BASE',fontsize=12,weight='bold',color=ink)
fig.text(.61,.08,'Three hanging side sections moved into the base\nFour designated top mounts and eight seam screws retained',fontsize=11,color=ink,linespacing=1.6)
fig.text(.035,.03,'CAD fit and mesh checks passed. Airflow, Orin temperature, electronics clearance, insert hardware and carrying strength require physical validation.',fontsize=10,color=ink)
fig.savefig(OUT/'design_overview.png',dpi=160);fig.savefig(OUT/'design_overview.pdf');plt.close(fig)

before=render('middle_before',[1],underside=True,old_middle=True)
after=render('middle_after',[1],underside=True)
base=render('base_after',[3])
fig,axs=plt.subplots(1,3,figsize=(18,8),facecolor='white');fig.subplots_adjust(top=.84,bottom=.15,left=.015,right=.985,wspace=.03)
for ax,im,title in zip(axs,[before,after,base],['BEFORE / SIDE SECTIONS ON LID','AFTER / RIBS STAY ON LID','AFTER / SIDE SECTIONS ON BASE']):
 ax.imshow(im);ax.axis('off');ax.set_title(title,loc='left',fontsize=11,weight='bold',color=ink)
fig.text(.035,.94,'MIDDLE LID  |  TRANSFER OF THE THREE SIDE SECTIONS',fontsize=23,weight='bold',color=ink)
fig.text(.035,.885,'Same assembled exterior envelope. Base is one fused solid; the middle lid is a separate removable solid.',fontsize=12,color=ink)
fig.text(.035,.07,'The old middle-lid side screw now joins geometry within the base and is no longer a lid-removal fastener. Use the top connections and seam joints.\nSide openings are retained; old post-clearance slits are closed where the parts are now fused.',fontsize=12,color=ink,linespacing=1.6)
fig.savefig(OUT/'middle_transfer.png',dpi=160);fig.savefig(OUT/'middle_transfer.pdf');plt.close(fig)
print('Saved vented-clean-lid.html and design drawings.')
