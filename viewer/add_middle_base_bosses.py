"""Add three original-style base bosses and matching middle-panel connections."""
from pathlib import Path
import json, shutil
import numpy as np, trimesh
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.BRepTools import BRepTools
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_IN, TopAbs_OUT
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Pnt, gp_Vec, gp_Ax2, gp_Dir, gp_Trsf

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'modified/three_piece_lid_raised_handles'
OUT=ROOT/'modified/three_piece_lid_extra_bosses'
OUT.mkdir(parents=True,exist_ok=True)
def solids(s):
 e=TopExp_Explorer(s,TopAbs_SOLID);result=[]
 while e.More():result.append(e.Current());e.Next()
 return result
def one(s):
 ss=solids(s);assert len(ss)==1, f'{len(ss)} solids';assert BRepCheck_Analyzer(s).IsValid();return ss[0]
def read(p):
 r=STEPControl_Reader();assert r.ReadFile(str(p))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
def op(cls,a,b):
 q=cls(a,b);assert q.IsDone();q.SimplifyResult(True,True);return q.Shape()
def volume(s):
 p=GProp_GProps();BRepGProp.VolumePropertiesGK_s(s,p,Eps=1e-8,IsUseSpan=True);return p.Mass()
def overlap(a,b):return max(0,volume(op(BRepAlgoAPI_Common,a,b)))
def box(x0,y0,z0,x1,y1,z1):return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),x1-x0,y1-y0,z1-z0).Shape()
def cyl(x,y,z0,z1,r):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z0),gp_Dir(0,0,1)),r,z1-z0).Shape()
def cone(x,y,z,r0,r1,h):return BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x,y,z),gp_Dir(0,0,1)),r0,r1,h).Shape()
def compound(parts):
 b=BRep_Builder();s=TopoDS_Compound();b.MakeCompound(s)
 for part in parts:b.Add(s,part)
 return s
def move(s,y=0,z=0,mirror=False):
 if mirror:
  t=gp_Trsf();t.SetMirror(gp_Ax2(gp_Pnt(87,0,0),gp_Dir(1,0,0)));s=BRepBuilderAPI_Transform(s,t,True).Shape()
 t=gp_Trsf();t.SetTranslation(gp_Vec(0,y,z));return BRepBuilderAPI_Transform(s,t,True).Shape()
def state(s,p):
 c=BRepClass3d_SolidClassifier(s);c.Perform(gp_Pnt(*p),1e-7);return c.State()
def write_step(s,path):
 w=STEPControl_Writer();assert w.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(path))==IFSelect_RetDone
def save(s,name):
 one(s);write_step(s,OUT/(name+'.step'));one(read(OUT/(name+'.step')))
 BRepTools.Clean_s(s);BRepMesh_IncrementalMesh(s,.07,False,.25,False)
 w=StlAPI_Writer();w.ASCIIMode=False;assert w.Write(s,str(OUT/(name+'.stl')))
 m=trimesh.load(OUT/(name+'.stl'),force='mesh');m.update_faces(m.nondegenerate_faces(height=1e-8));m.update_faces(m.unique_faces());m.remove_unreferenced_vertices()
 assert m.is_watertight and m.is_winding_consistent and m.body_count==1,(name,m.is_watertight,m.body_count)
 m.export(OUT/(name+'.stl'));print('Saved',name,flush=True)
 return dict(name=name,valid_step_solid=True,step_roundtrip_valid=True,watertight=True,bounds_mm=m.bounds.tolist())

original=one(read(SRC/'main_base.step'));mid_source=one(read(SRC/'middle_sensor_panel.step'))
base=original;mid=mid_source
# Copy the actual blended source boss at X10/Y75.825, including its bore and chamfer.
# The 0.5 mm wall strip makes a positive-volume fusion to its receiving wall.
template=one(op(BRepAlgoAPI_Common,original,box(4.5,65.824,99.99,15.001,85.826,120.001)))
centers=[(10,140),(164,75.825),(164,140)]
features=[];reliefs=[]
for x,y in centers:
 boss=one(move(template,y=y-75.825,mirror=x>87))
 if x<87:
  # Retain the complete receiving pocket, but stop above the nearby side port.
  boss=one(op(BRepAlgoAPI_Common,boss,box(4.49,y-10.01,110,15.01,y+10.01,120.01)))
 if x>87:
  # Existing right wall ends at Z80. Extend it into two local support posts.
  web=box(169,y-10,79.5,174,y+10,120)
  boss=one(op(BRepAlgoAPI_Fuse,boss,web))
  # The lid's vertical skirt occupies this space. Side gaps 0.25 mm; roof bears at Z120.
  relief=box(158.75,y-10.25,79,174.5,y+10.25,120)
  mid=one(op(BRepAlgoAPI_Cut,mid,relief));reliefs.append(relief)
 base=one(op(BRepAlgoAPI_Fuse,base,boss));features.append(boss)
 for tool in [cyl(x,y,119.9,125.1,2.25),cone(x,y,120,2.75,2.25,.5),cone(x,y,124.5,2.25,2.75,.5)]:mid=one(op(BRepAlgoAPI_Cut,mid,tool))
 print('Added boss and panel bore',x,y,flush=True)

checks={}
checks['source_base_material_removed_mm3']=overlap(original,op(BRepAlgoAPI_Cut,original,base))
assert checks['source_base_material_removed_mm3']<1e-5
# Left-side connector openings remain unobstructed across the original wall thickness.
left_wall=box(-.01,40,0,5,160,120)
new_wall_material=op(BRepAlgoAPI_Cut,op(BRepAlgoAPI_Common,base,left_wall),original)
checks['left_wall_openings_filled_mm3']=max(0,volume(new_wall_material));assert checks['left_wall_openings_filled_mm3']<1e-5
# Right-side original base wall and its ports below Z80 are unchanged.
right_wall=box(169,40,0,174.01,160,80)
checks['right_lower_wall_openings_filled_mm3']=max(0,volume(op(BRepAlgoAPI_Cut,op(BRepAlgoAPI_Common,base,right_wall),original)))
assert checks['right_lower_wall_openings_filled_mm3']<1e-5
checks['base_middle_intersection_mm3']=overlap(base,mid)
print('Base/middle overlap:',checks['base_middle_intersection_mm3'],'original:',overlap(original,mid_source),flush=True)
if checks['base_middle_intersection_mm3']>=1e-4:
 from OCP.Bnd import Bnd_Box
 from OCP.BRepBndLib import BRepBndLib
 for s in solids(op(BRepAlgoAPI_Common,base,mid)):
  b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b);print('Overlap region',volume(s),b.Get(),flush=True)
assert checks['base_middle_intersection_mm3']<1e-4
others={name:one(read(SRC/(name+'.step'))) for name in ['front_handle_end','rear_handle_end','handle_front','handle_rear']}
for name,s in others.items():
 for changed_name,changed in [('base',base),('middle',mid)]:
  value=overlap(changed,s);checks[f'{changed_name}_{name}_intersection_mm3']=value;assert value<1e-4,(name,value)
# Added features stay outside the actual existing stiffening ribs and joint ledges.
for i,boss in enumerate(features):
 checks[f'new_boss_{i+1}_original_middle_intersection_mm3']=overlap(boss,mid_source)
 assert overlap(boss,mid)<1e-4
for x,y in centers:
 for z in [120.25,122,124.75]:assert state(mid,(x,y,z))==TopAbs_OUT
 for z in [112,116,119]:
  assert state(base,(x,y,z))==TopAbs_OUT
  assert state(base,(x+3.5,y,z))==TopAbs_IN
 assert state(base,(x+2.6,y,110.5))==TopAbs_IN
 assert state(base,(x,y,110.5))==TopAbs_OUT
for z in [.5,2,5,10,20,40,65]:
 v=overlap(move(mid,z=z),base);assert v<1e-4,('vertical removal',z,v)
checks['sampled_vertical_removal_mm']=[.5,2,5,10,20,40,65]
# Existing seven sensor holes retained; no mount-pattern corrections made here.
holes=json.loads((ROOT/'modified/merged_lid_payload_holes_rotated90/validation.json').read_text())['holes']
for h in holes:
 for z in [120.01,122,124.99]:assert state(mid,(h['x'],h['y'],z))==TopAbs_OUT
sensor=cyl(87,100,125,197.7,51.65)
for x,y in centers:
 head=cyl(x,y,125,130,4.5)
 assert overlap(head,sensor)<1e-5
 for s in others.values():assert overlap(head,s)<1e-5
exports=[save(base,'main_base'),save(mid,'middle_sensor_panel')]
for name in others:
 for ext in ['step','stl']:shutil.copy2(SRC/(name+'.'+ext),OUT/(name+'.'+ext))
assembly=compound([base,mid,*others.values()]);write_step(assembly,OUT/'assembly.step');assert len(solids(read(OUT/'assembly.step')))==6
report=dict(revision='three-piece lid with three extra middle/base bosses',source=str(SRC.relative_to(ROOT)),new_boss_centers_xy_mm=centers,existing_top_boss_xy_mm=[10,75.825],middle_top_attachments_total=4,middle_side_attachments_total=1,seam_screws_retained=8,base_boss_top_z_mm=120,left_new_boss_bottom_z_mm=110,receiver_diameter_mm=5.7,receiver_cylindrical_z_mm=[111.8,119.5],pilot_diameter_mm=4.5,right_pilot_z_mm=[102.75,111.8],left_new_pilot_z_mm=[110,111.8],lid_clearance_diameter_mm=4.5,lid_entry_chamfers_mm=.5,right_post_wall_x_mm=[169,174],right_post_bottom_z_mm=79.5,right_post_width_y_mm=20,lid_skirt_side_clearance_mm=.25,new_receiver_hardware='Matches original geometry; insert/thread specification and screw lengths unconfirmed',checks=checks,exports=exports,assembly_solids=6,load_tested=False,electronics_clearance_verified=False,sensor_holes_unchanged=True)
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('COMPLETE',OUT,flush=True)
