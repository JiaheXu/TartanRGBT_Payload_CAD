from pathlib import Path
import json
import numpy as np,trimesh,pyvista as pv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'modified/flanged_handles';INK='#233747'
parts=json.loads((ROOT/'viewer/symmetric-short-bolts.parts.json').read_text())
for p in parts:
 file=Path(p['source']).name;p['source']=str((OUT/file).relative_to(ROOT))
 if not file.startswith('handle_'):continue
 m=trimesh.load(OUT/file,force='mesh')
 p.update(name=('Front' if file=='handle_front.stl' else 'Rear')+' flanged handle',positions=m.triangles.round(6).ravel().tolist(),normals=np.repeat(m.face_normals,3,axis=0).round(6).ravel().tolist(),indices=list(range(len(m.faces)*3)))
(ROOT/'viewer/flanged-handles.parts.json').write_text(json.dumps(parts,separators=(',',':')))
s=(ROOT/'viewer/symmetric-short-bolts.html').read_text().replace('./symmetric-short-bolts.parts.json','./flanged-handles.parts.json').replace('<title>Symmetric mounts and short handle bolts</title>','<title>Flanged handles with exposed feet</title>').replace('<h1>Symmetric mounts + short bolts</h1>','<h1>Handles with mounting feet</h1>').replace('5 mm plate · Four unused holes removed · M5 × 20/25 handle screws','Exposed mounting feet · Original Ø5.5 holes · M5 × 20 screws').replace('viewer.js?v=symmetric-short-1','viewer.js?v=flanged-handles-1')
start=s.index('<p>The four main fixing');end=s.index('</p>',start)+4
s=s[:start]+'<p>Uprights sit inward of the exposed mounting holes. Fit screws downward from above, with plain nuts beneath the end lids. The 90 mm handle height is retained; frames sit 15 mm farther outward to clear the vents. Inspect a handle for a close view. Reset assembly restores the fitted positions.</p>'+s[end:]
(ROOT/'viewer/flanged-handles.html').write_text(s)

def mesh(path):
 m=trimesh.load(path,force='mesh');return pv.PolyData(m.vertices,np.c_[np.full(len(m.faces),3),m.faces].ravel()).clean()
def render(path,front=False,assembly=False):
 p=pv.Plotter(off_screen=True,window_size=(1200,1000));p.set_background('white');vv=[]
 items=[(mesh(path),'#7b69ae')]
 if assembly:items=[(mesh(ROOT/part['source']),f"#{part['color']:06x}") for part in parts]
 for m,color in items:
  p.add_mesh(m,color=color,smooth_shading=True,split_sharp_edges=True,ambient=.5,diffuse=.5,specular=0)
  p.add_mesh(m.extract_feature_edges(feature_angle=35),color='#485769',line_width=.5,lighting=False);vv.append(m.points)
 v=np.vstack(vv);c=(v.min(0)+v.max(0))/2;direction=np.array([0,-1,.03] if front else [1,-1.8,1.2] if not assembly else [1,-1.6,1.5])
 p.camera_position=[c+direction*650,c,(0,0,1)];p.enable_parallel_projection();p.reset_camera();p.camera.zoom(.94)
 im=p.screenshot();p.close();del p;return im
before=render(ROOT/'modified/symmetric_mounts_short_bolts/handle_front.stl')
after=render(OUT/'handle_front.stl')
fig,axes=plt.subplots(1,2,figsize=(16,9),facecolor='white');fig.subplots_adjust(left=.02,right=.98,top=.84,bottom=.2,wspace=.04)
for ax,im,title in zip(axes,[before,after],['BEFORE / HOLES THROUGH THE UPRIGHTS','AFTER / EXPOSED OUTWARD MOUNTING FEET']):
 ax.imshow(im);ax.axis('off');ax.set_title(title,fontsize=12,weight='bold',loc='left',color=INK)
fig.text(.035,.95,'HANDLE SHAPE  |  EASIER ACCESS TO THE SCREWS',fontsize=23,weight='bold',color=INK)
fig.text(.035,.9,'Both handles updated. Mounting centers and Ø5.5 hole diameter retained; overall height remains 90 mm.',fontsize=12,color=INK)
fig.text(.035,.13,'Mounting feet: 8 mm thick · Hole spacing: 143 mm · Clear opening between uprights: 92 mm\nThe frame shifts outward by 15 mm so the feet and uprights clear the ventilation slots.',fontsize=12,color=INK,linespacing=1.7)
fig.text(.035,.045,'Fit M5 × 20 screws from above with top washers and plain nuts underneath. CAD fit checked; print fit and carrying strength are untested.',fontsize=10,color=INK)
fig.savefig(OUT/'handle_comparison.png',dpi=160);fig.savefig(OUT/'handle_comparison.pdf');plt.close(fig)
im=render(OUT/'handle_front.stl',assembly=True)
fig=plt.figure(figsize=(12,11),facecolor='white');ax=fig.add_axes([.02,.13,.96,.76]);ax.imshow(im);ax.axis('off')
fig.text(.04,.95,'ASSEMBLY WITH FLANGED HANDLES',fontsize=22,weight='bold',color=INK)
fig.text(.04,.91,'Exposed screw heads on outer feet · Rounded grip corners · Original lid mounting-hole positions',fontsize=11,color=INK)
fig.text(.04,.07,'Each handle uses two M5 × 20 screws, two top washers and two plain hex nuts.\nInstall handles on the end lids before attaching the end lids to the base.',fontsize=12,color=INK,linespacing=1.6)
fig.savefig(OUT/'assembly_preview.png',dpi=160);plt.close(fig)
print('Saved flanged-handles.html and handle comparison / assembly previews.')
