"""Render the revised lid and its centered seven-hole layout."""
from pathlib import Path
import json, sys
import numpy as np
import trimesh
import pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/(sys.argv[1] if len(sys.argv)>1 else 'modified/merged_lid_payload_holes')
report=json.loads((OUT/'validation.json').read_text())
mesh=pv.read(OUT/'merged_lid.stl').clean();c=np.array(mesh.center)
p=pv.Plotter(off_screen=True,window_size=(1200,1100));p.set_background('white')
p.add_mesh(mesh,color='#b7cbd7',smooth_shading=True,split_sharp_edges=True,feature_angle=30,ambient=.5,diffuse=.5,specular=0)
p.add_mesh(mesh.extract_feature_edges(feature_angle=35,boundary_edges=True,non_manifold_edges=True,manifold_edges=False),color='#425564',line_width=.8,lighting=False)
p.camera_position=[c+np.array([1,-1.5,1.8])*500,c,(0,0,1)];p.enable_parallel_projection();p.reset_camera()
img=p.screenshot(str(OUT/'merged_lid_isometric.png'));assert img.std()>10;p.close()
fig=plt.figure(figsize=(15,9),facecolor='white');ink='#233747';blue='#167aa6'
fig.text(.04,.95,'MERGED LID  |  CENTERED PAYLOAD HOLES',fontsize=20,weight='bold',color=ink)
rotation=report.get('rotation_degrees_ccw_about_A',0)
fig.text(.04,.905,f'Hole A fixed at (87, 100) mm  ·  Pattern rotation: {rotation}° counterclockwise viewed from +Z  ·  Existing mounts retained',fontsize=11,color=ink)
a=fig.add_axes([.015,.13,.49,.72]);a.imshow(img);a.axis('off');a.set_title('ISOMETRIC VIEW',loc='left',fontsize=11,weight='bold',color=ink)
b=fig.add_axes([.54,.16,.41,.69]);b.set_aspect('equal')
t=trimesh.load(OUT/'merged_lid.stl',force='mesh');section=t.section(plane_origin=[0,0,124],plane_normal=[0,0,1])
for loop in section.discrete:b.plot(loop[:,0],loop[:,1],color='#94a5af',lw=.8)
b.axvline(87,color='#cc5d20',ls='--',lw=.7);b.axhline(100,color='#cc5d20',ls='--',lw=.7)
for r in report['holes']:
 x,y=r['x'],r['y'];b.plot(x,y,'+',color=blue,ms=5)
 b.annotate(r['hole'],(x,y),xytext=(6,7),textcoords='offset points',fontsize=11,weight='bold',color=blue)
b.annotate('A = lid center',(87,100),xytext=(92,132),color='#cc5d20',fontsize=10,arrowprops={'arrowstyle':'-','color':'#cc5d20'})
b.set(xlim=(-5,179),ylim=(-5,205),xlabel='X (mm)',ylabel='Y (mm)');b.set_title('CENTRAL PANEL · 174 × 200 mm',loc='left',fontsize=11,weight='bold',color=ink)
b.spines[['top','right']].set_visible(False)
fig.text(.04,.07,'A: Ø6.25 through   |   F/G: Ø4 through   |   B–E: Ø2 through + Ø4 counterbore × 2 deep from the top',fontsize=11,color=ink)
coordinates='   '.join(f"{r['hole']} ({r['x']:g},{r['y']:g})" for r in report['holes'])
fig.text(.04,.035,coordinates+'   ·   All coordinates in mm',fontsize=10,color=ink)
fig.savefig(OUT/'merged_lid_dimensions.png',dpi=180);fig.savefig(OUT/'merged_lid_dimensions.svg')
print(OUT/'merged_lid_dimensions.png')
