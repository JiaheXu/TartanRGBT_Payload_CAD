"""Prototype: three-piece lid, bolted underlaps, sensor ribs, two reused handles."""
from pathlib import Path
import json, math
import numpy as np
import trimesh
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common,BRepAlgoAPI_Cut,BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace,BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox,BRepPrimAPI_MakeCylinder,BRepPrimAPI_MakePrism
from OCP.BRepTools import BRepTools
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID,TopAbs_IN,TopAbs_OUT
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Pnt,gp_Vec,gp_Ax2,gp_Dir,gp_Trsf
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'modified/three_piece_lid';OUT.mkdir(parents=True,exist_ok=True)
def solids(s):
 e=TopExp_Explorer(s,TopAbs_SOLID);out=[]
 while e.More():out.append(e.Current());e.Next()
 return out
def one(s):
 ss=solids(s);assert len(ss)==1,f'Expected one solid, got {len(ss)}';assert BRepCheck_Analyzer(s).IsValid();return ss[0]
def read(path):
 r=STEPControl_Reader();assert r.ReadFile(str(path))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
def compound(parts):
 b=BRep_Builder();c=TopoDS_Compound();b.MakeCompound(c)
 for p in parts:b.Add(c,p)
 return c
def box(x0,y0,z0,x1,y1,z1):return BRepPrimAPI_MakeBox(gp_Pnt(x0,y0,z0),x1-x0,y1-y0,z1-z0).Shape()
def cyl(x,y,z0,z1,r):return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,z0),gp_Dir(0,0,1)),r,z1-z0).Shape()
def op(cls,a,b):
 q=cls(a,b);assert q.IsDone();q.SimplifyResult(True,True);return q.Shape()
def volume(s):
 p=GProp_GProps();assert BRepGProp.VolumePropertiesGK_s(s,p,Eps=1e-8,IsUseSpan=True)>=0;return p.Mass()
def intersect_volume(a,b):return max(0,volume(op(BRepAlgoAPI_Common,a,b)))
def point_state(s,p):
 c=BRepClass3d_SolidClassifier(s);c.Perform(gp_Pnt(*p),1e-7);return c.State()
def shift(s,y):
 t=gp_Trsf();t.SetTranslation(gp_Vec(0,y,0));return BRepBuilderAPI_Transform(s,t,True).Shape()
def export(s,name):
 s=one(s);path=OUT/(name+'.step');w=STEPControl_Writer();assert w.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(path))==IFSelect_RetDone
 one(read(path));BRepTools.Clean_s(s);mesher=BRepMesh_IncrementalMesh(s,.1,False,.3,False);assert mesher.IsDone()
 w=StlAPI_Writer();w.ASCIIMode=False;assert w.Write(s,str(OUT/(name+'.stl')))
 m=trimesh.load_mesh(OUT/(name+'.stl'));v=m.volume;m.update_faces(m.nondegenerate_faces(height=1e-8));m.update_faces(m.unique_faces());m.remove_unreferenced_vertices()
 assert abs(v-m.volume)<1e-5;assert m.is_watertight and m.is_winding_consistent and m.body_count==1,(name,m.is_watertight,m.body_count)
 m.export(OUT/(name+'.stl'));print('Saved',name,flush=True)
 return {'name':name,'bounds':m.bounds.tolist(),'dimensions':m.extents.tolist(),'watertight':True,'solid_count':1,'step_roundtrip_valid':True}
source=one(read(ROOT/'modified/merged_lid_payload_holes_rotated90/merged_lid.step'))
base=one(read(ROOT/'modified/main_base_extra_holes/main_base_extra_holes.step'))
print('Splitting at Y=40/160, with 0.4 mm seams...',flush=True)
low=one(op(BRepAlgoAPI_Common,source,box(-10,-100,-10,184,39.8,180)))
mid=one(op(BRepAlgoAPI_Common,source,box(-10,40.2,-10,184,159.8,180)))
high=one(op(BRepAlgoAPI_Common,source,box(-10,160.2,-10,184,300,180)))
def flange(mirror=False):
 profile=[(33.8,113.5),(53,113.5),(53,120),(39.8,120),(39.8,121),(33.8,121)]
 if mirror:profile=[(200-y,z) for y,z in profile]
 p=BRepBuilderAPI_MakePolygon()
 for y,z in profile:p.Add(gp_Pnt(17,y,z))
 p.Close();f=BRepBuilderAPI_MakeFace(p.Wire()).Face();return BRepPrimAPI_MakePrism(f,gp_Vec(140,0,0)).Shape()
flanges=[flange(),flange(True)]
ribs=[box(17,y-2,114,157,y+2,120.2) for y in [70,130]]
# These additions must not intrude into the unmodified main base.
added_clearances=[]
for name,s in zip(['front flange','rear flange','rib 70','rib 130'],flanges+ribs):
 v=intersect_volume(s,base);added_clearances.append({'feature':name,'base_intersection_mm3':v});assert v<1e-5,(name,v)
low=one(op(BRepAlgoAPI_Fuse,low,flanges[0]));high=one(op(BRepAlgoAPI_Fuse,high,flanges[1]))
for rib in ribs:mid=one(op(BRepAlgoAPI_Fuse,mid,rib))
xs=[32,67,107,142];joint_tools=[];joints=[]
for y in [46.5,153.5]:
 for x in xs:
  # Flush ISO 7380-style button head; a full-depth bore also passes through the flange.
  bore=cyl(x,y,112,125.1,2.25);head=cyl(x,y,122.6,125.1,4.2)
  joint_tools.append(one(op(BRepAlgoAPI_Fuse,bore,head)));joints.append([x,y])
mid=one(op(BRepAlgoAPI_Cut,mid,compound(joint_tools)))
ends=[];handle_centers=[]
for s,y,seamy in [(low,10,46.5),(high,190,153.5)]:
 tools=[]
 for x in xs:
  tools.append(cyl(x,seamy,112,120.1,2.25))
  # Side-loaded M4 nuts: flat-to-flat slot width 7.4, height 3.6; floor retains nuts.
  ya,yb=(seamy-4.4,53.1) if y==10 else (146.9,seamy+4.4)
  tools.append(box(x-3.7,ya,114.2,x+3.7,yb,117.8))
 for x in [15.5,158.5]:
  tools.append(cyl(x,y,119.9,125.1,2.75));handle_centers.append([x,y])
 # Cut sequentially because nut slots and bores overlap.
 for tool in tools:s=one(op(BRepAlgoAPI_Cut,s,tool))
 ends.append(s)
low,high=ends
print('Checking joints, seven sensor holes, and base clearance...',flush=True)
sensor_report=json.loads((ROOT/'modified/merged_lid_payload_holes_rotated90/validation.json').read_text())
for h in sensor_report['holes']:
 x,y=h['x'],h['y']
 for z in [120.01,122,124.99]:assert point_state(mid,(x,y,z))==TopAbs_OUT,(h['hole'],z)
 if h['counterbore_diameter']:
  assert point_state(mid,(x+1.5,y,122.9))==TopAbs_IN
  assert point_state(mid,(x+1.5,y,123.1))==TopAbs_OUT
for x,y in joints:
 end=low if y<100 else high
 assert point_state(mid,(x,y,121))==TopAbs_OUT
 assert point_state(mid,(x+3,y,123))==TopAbs_OUT
 assert point_state(mid,(x+3,y,122))==TopAbs_IN
 assert point_state(end,(x,y,119))==TopAbs_OUT
 assert point_state(end,(x+3,y,116))==TopAbs_OUT
 assert point_state(end,(x+3,y,113.8))==TopAbs_IN
 assert point_state(end,(x+3,y,119))==TopAbs_IN
# No material overlap between the three final lid pieces.
pair_checks=[]
for an,a,bn,b in [('front',low,'middle',mid),('middle',mid,'rear',high),('front',low,'rear',high)]:
 v=intersect_volume(a,b);assert v<1e-5,(an,bn,v);pair_checks.append({'pair':[an,bn],'intersection_mm3':v})
# The handle's existing 5.5 mm bores accept M5 hardware; relocate rather than redesign it.
assembly=read(ROOT/'step/base_lids_handle.step');handle=None
for s in solids(assembly):
 if point_state(s,(7,100,128))==TopAbs_IN:handle=s;break
assert handle is not None
handles=[shift(handle,-90),shift(handle,90)]
for s in handles:one(s)
for end,handle in zip([low,high],handles):assert intersect_volume(end,handle)<1e-5
# Underside washer/nut and screw-tip keep-out envelopes must clear the base.
for x,y in handle_centers:
 keepout=cyl(x,y,110,120,5)
 overlap=intersect_volume(keepout,base);assert overlap<1e-5,('handle fastener/base collision',x,y,overlap)
for x,y in joints:assert intersect_volume(cyl(x,y,112.5,120,4.3),base)<1e-5
specs=[('front_handle_end',low),('middle_sensor_panel',mid),('rear_handle_end',high),('handle_front',handles[0]),('handle_rear',handles[1])]
exports=[export(s,n) for n,s in specs]
combined=compound([low,mid,high,base,*handles]);w=STEPControl_Writer();assert w.Transfer(combined,STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(OUT/'assembly.step'))==IFSelect_RetDone
assert len(solids(read(OUT/'assembly.step')))==6
report={'revision':'three-piece prototype 1','source_lid':'modified/merged_lid_payload_holes_rotated90/merged_lid.step','base':'modified/main_base_extra_holes/main_base_extra_holes.step','base_modified':False,'payload_design_target_kg':[.5,1],'load_tested':False,'fea_performed':False,'split_planes_y':[40,160],'seam_gap_mm':.4,'middle_y_bounds':[40.2,159.8],'joint_underlap_end_y':[53,147],'underlap_top_z':120,'underlap_bottom_z':113.5,'vertical_assembly_gap_mm':0,'underlap_contact':'Direct bearing against panel underside at Z=120; no clamping gap','joint_bolts_xy':joints,'joint_hole_diameter':4.5,'joint_counterbore_diameter':8.4,'joint_counterbore_depth':2.4,'nut_slot_width':7.4,'nut_slot_height':3.6,'nut_slot_z':[114.2,117.8],'ribs':{'x_range':[17,157],'y_centers':[70,130],'width':4,'height_below_roof':6},'handles_y':[10,190],'handle_holes_xy':handle_centers,'handle_hole_diameter':5.5,'seven_sensor_holes':sensor_report['holes'],'added_feature_base_clearances':added_clearances,'lid_pair_intersections':pair_checks,'new_fastener_envelopes_clear_base':True,'exports':exports,'assembly_solid_count':6,'internal_electronics_clearance_verified':False,'original_lid_base_fit_changed':False}
(OUT/'design_report.json').write_text(json.dumps(report,indent=2)+'\n')
print('COMPLETE',OUT,flush=True)
