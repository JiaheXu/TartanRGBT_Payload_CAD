from pathlib import Path
import json
import numpy as np, trimesh, pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/flat_middle_lid'
parts=json.loads((ROOT/'viewer/vented-clean.parts.json').read_text())
for p in parts:
 file=Path(p['source']).name;p['source']=str((OUT/file).relative_to(ROOT))
 if file!='middle_sensor_panel.stl':continue
 m=trimesh.load(OUT/file,force='mesh')
 p.update(name='Flat middle plate',positions=m.triangles.round(6).ravel().tolist(),normals=np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),indices=list(range(len(m.faces)*3)))
(ROOT/'viewer/flat-middle.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/vented-clean-lid.html').read_text().replace('./vented-clean.parts.json','./flat-middle.parts.json').replace('Vented ends and clean middle lid','Flat middle plate').replace('Vented lids + clean middle','Flat middle lid').replace('20 ventilation slots · Three side sections moved into the base','5 mm plate · All 23 hole locations retained').replace('The middle lid keeps its two ribs; its three former hanging side sections now belong to the base.','The middle lid has a flat underside: its two ribs and remaining block are removed. The previously transferred side sections stay in the base.').replace('viewer.js?v=vented-clean-1','viewer.js?v=flat-middle-1')
(ROOT/'viewer/flat-middle-lid.html').write_text(s)
fig,axes=plt.subplots(1,2,figsize=(14,7),facecolor='white');fig.subplots_adjust(left=.02,right=.98,top=.82,bottom=.16,wspace=.04)
for ax,title,file in zip(axes,['BEFORE / TWO RIBS + BLOCK','AFTER / FLAT 5 mm PLATE'],[ROOT/'modified/vented_ends_clean_middle/middle_sensor_panel.stl',OUT/'middle_sensor_panel.stl']):
 m=trimesh.load(file,force='mesh');mesh=pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean()
 p=pv.Plotter(off_screen=True,window_size=(1000,750));p.set_background('white')
 p.add_mesh(mesh,color='#388bb5',smooth_shading=True,split_sharp_edges=True,ambient=.5,diffuse=.5,specular=0)
 p.add_mesh(mesh.extract_feature_edges(feature_angle=35),color='#425564',line_width=.6,lighting=False)
 c=np.array([87,100,120]);p.camera_position=[c+np.array([1,-1.3,-1.3])*600,c,(0,0,1)];p.enable_parallel_projection();p.reset_camera();im=p.screenshot();p.close()
 ax.imshow(im);ax.axis('off');ax.set_title(title,fontsize=12,weight='bold',loc='left',color='#233747')
fig.text(.035,.94,'MIDDLE LID  |  FLAT PLATE WITH EXISTING HOLES',fontsize=22,weight='bold',color='#233747')
fig.text(.035,.88,'174 × 119.6 × 5 mm · Underside views · Mounting holes and top recesses retained',fontsize=12,color='#233747')
fig.text(.035,.08,'The two ribs and underside block are removed; the old seam relief is filled.\nThe base, ventilated end lids and raised handles remain unchanged. Plate stiffness is reduced; load testing is still required.',fontsize=11,color='#233747',linespacing=1.6)
fig.savefig(OUT/'flat_middle_comparison.png',dpi=160);fig.savefig(OUT/'flat_middle_comparison.pdf');plt.close(fig)
print('Saved flat-middle-lid.html and flat_middle_comparison.png')
