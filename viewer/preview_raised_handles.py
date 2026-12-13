from pathlib import Path
import json
import numpy as np,trimesh,pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle,Polygon,Wedge
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/three_piece_lid_raised_handles'
report=json.loads((OUT/'validation.json').read_text());shadow=json.loads((OUT/'horizontal_occlusion.json').read_text())
parts=json.loads((ROOT/'viewer/vlp16-check.parts.json').read_text())
for p in parts:
 if p['name'] not in ['Front handle','Rear handle']:continue
 name='handle_front' if p['name']=='Front handle' else 'handle_rear';path=OUT/(name+'.stl');m=trimesh.load(path,force='mesh')
 p.update(source=str(path.relative_to(ROOT)),positions=m.triangles.round(6).ravel().tolist(),normals=np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),indices=list(range(len(m.faces)*3)))
(ROOT/'viewer/raised-handles.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/vlp16-check.html').read_text().replace('./vlp16-check.parts.json','./raised-handles.parts.json').replace('VLP-16 · Clearance check','Raised handles · Review option').replace('<h1>VLP-16 clearance</h1>','<h1>Raised handles</h1>').replace('Direct mount · Manufacturer housing envelope','Grips raised 50 mm · LiDAR remains on lid').replace('Housing clears handles by 28.35 mm, but handles intrude into the optical keep-out zone. Mounting holes need correction. The envelope excludes cable routing; production models are unchanged.','90 mm overall handle height. Straight grips clear the optical keep-out zone; four uprights still cause shadows. Mounting holes still need correction. Hand clearance and carrying loads are untested.')
(ROOT/'viewer/raised-handles.html').write_text(s)
p=pv.Plotter(off_screen=True,window_size=(1300,1200));p.set_background('white');vv=[]
for part in parts:
 v=np.array(part['positions']).reshape(-1,3);f=np.array(part['indices']).reshape(-1,3);mesh=pv.PolyData(v,np.c_[np.full(len(f),3),f].ravel()).clean();vv.append(v)
 p.add_mesh(mesh,color=f"#{part['color']:06x}",smooth_shading=True,split_sharp_edges=True,feature_angle=30,ambient=.5,diffuse=.5,specular=0)
 p.add_mesh(mesh.extract_feature_edges(feature_angle=35),color='#425564',line_width=.55,lighting=False)
v=np.vstack(vv);c=(v.min(0)+v.max(0))/2;p.camera_position=[c+np.array([1,-1.7,1.5])*600,c,(0,0,1)];p.enable_parallel_projection();p.reset_camera();im=p.screenshot(str(OUT/'assembled_preview.png'));p.close()
fig=plt.figure(figsize=(17,10),facecolor='white');ink='#233747';purple='#7b69ae'
fig.text(.04,.95,'RAISED HANDLES  |  GRIPS ABOVE THE SCAN ZONE',fontsize=22,weight='bold',color=ink)
fig.text(.04,.912,'Review option: +50 mm leg extension · Handle height 90 mm · VLP-16 remains directly on the lid',fontsize=12,color=ink)
a=fig.add_axes([.01,.18,.50,.68]);a.imshow(im);a.axis('off');a.set_title('CAD ASSEMBLY + SENSOR ENVELOPE',loc='left',fontsize=11,weight='bold',color=ink)
for k,(label,folder) in enumerate([('original',ROOT/'modified/three_piece_lid'),('raised',OUT)]):
 ax=fig.add_axes([.54+.23*k,.39,.21,.43]);ax.set_aspect('equal');ax.add_patch(Circle((87,100),51.65,fc='#d4dce1',ec=ink,lw=1))
 for low,high in shadow['results'][label]['intervals_degrees_from_positive_x']:
  ax.add_patch(Wedge((87,100),145,low,high,width=93.35,fc='#c34c3c',alpha=.16,ec='none'))
 for name in ['handle_front','handle_rear']:
  m=trimesh.load(folder/(name+'.stl'),force='mesh');section=m.section(plane_origin=[0,0,162.7],plane_normal=[0,0,1])
  for ring in section.discrete:ax.plot(ring[:,0],ring[:,1],color=purple,lw=1.2)
 ax.plot(87,100,'+',color=ink);ax.set(xlim=(-15,189),ylim=(-15,215));ax.axis('off')
 ax.set_title(('ORIGINAL: 40 mm' if label=='original' else 'RAISED: 90 mm')+f"\n{shadow['results'][label]['blocked_azimuth_degrees']:.1f}° blocked in this slice",fontsize=11,color=ink,weight='bold')
fig.text(.54,.31,'Horizontal slice through optical-center height (Z=162.7).\nRed sectors show geometric line-of-sight obstruction.\nThis is not a calibrated full 16-channel scan simulation.',fontsize=11,color=ink,linespacing=1.5)
fig.text(.04,.14,'STRAIGHT GRIPS',fontsize=12,weight='bold',color=ink)
fig.text(.04,.08,'Underside Z=203 · Top Z=215\nAbout 9.7 mm above the optical keep-out zone',fontsize=11,color=ink,linespacing=1.5)
fig.text(.54,.14,'REMAINING LIMITS',fontsize=12,weight='bold',color=ink)
fig.text(.54,.08,'Four upright shadows remain. Fingers may enter the scan field.\nLonger M5 × 75 bolts; taller-handle strength is not verified.',fontsize=11,color=ink,linespacing=1.5)
fig.text(.04,.035,'Lid/base and mounting footprints retained. Earlier versions preserved. Center screw clearance and locating-pin spacing still need correction before assembly.',fontsize=9,color=ink)
fig.savefig(OUT/'design_comparison.png',dpi=180);fig.savefig(OUT/'design_comparison.svg');plt.close(fig)
print(OUT/'design_comparison.png')
