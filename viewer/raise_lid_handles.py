"""Review variant: extend the existing handle feet by 50 mm to lift the grips."""
from pathlib import Path
import json,numpy as np,trimesh
from OCP.BRep import BRep_Builder
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse,BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism,BRepPrimAPI_MakeCylinder
from OCP.BRepTools import BRepTools
from OCP.GeomAbs import GeomAbs_Plane
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_FACE,TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS,TopoDS_Compound
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2,gp_Vec,gp_Trsf
ROOT=Path(__file__).resolve().parent.parent;SRC=ROOT/'modified/three_piece_lid';OUT=ROOT/'modified/three_piece_lid_raised_handles';OUT.mkdir(parents=True,exist_ok=True)
def read(p):
 r=STEPControl_Reader();assert r.ReadFile(str(p))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
def explore(s,k):
 e=TopExp_Explorer(s,k)
 while e.More():yield e.Current();e.Next()
def one(s):
 ss=list(explore(s,TopAbs_SOLID));assert len(ss)==1 and BRepCheck_Analyzer(s).IsValid();return ss[0]
def save(s,n):
 one(s);w=STEPControl_Writer();assert w.Transfer(s,STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(OUT/(n+'.step')))==IFSelect_RetDone;one(read(OUT/(n+'.step')))
 BRepTools.Clean_s(s);mesh=BRepMesh_IncrementalMesh(s,.05,False,.2,False);assert mesh.IsDone();w=StlAPI_Writer();w.ASCIIMode=False;assert w.Write(s,str(OUT/(n+'.stl')))
 m=trimesh.load(OUT/(n+'.stl'),force='mesh');m.update_faces(m.nondegenerate_faces(height=1e-8));m.update_faces(m.unique_faces());m.remove_unreferenced_vertices();assert m.is_watertight and m.is_winding_consistent and m.body_count==1;m.export(OUT/(n+'.stl'))
 assert np.allclose(m.bounds[:,2],[125,215],atol=1e-5);return m
sensor=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(87,100,125),gp_Dir(0,0,1)),51.65,72.7).Shape()
checks=[];handles=[]
for n in ['handle_front','handle_rear']:
 source=one(read(SRC/(n+'.step')));feet=[]
 for raw in explore(source,TopAbs_FACE):
  face=TopoDS.Face_s(raw);a=BRepAdaptor_Surface(face)
  if a.GetType()==GeomAbs_Plane and abs(a.Plane().Location().Z()-125)<1e-6 and abs(a.Plane().Axis().Direction().Z())>.999:feet.append(face)
 assert len(feet)==2
 t=gp_Trsf();t.SetTranslation(gp_Vec(0,0,50));s=BRepBuilderAPI_Transform(source,t,True).Shape()
 for f in feet:
  extension=BRepPrimAPI_MakePrism(f,gp_Vec(0,0,50)).Shape();q=BRepAlgoAPI_Fuse(s,extension);assert q.IsDone();q.SimplifyResult(True,True);s=one(q.Shape())
 m=save(s,n);handles.append(s)
 q=BRepAlgoAPI_Common(s,sensor);assert q.IsDone();p=GProp_GProps();BRepGProp.VolumeProperties_s(q.Shape(),p);assert abs(p.Mass())<1e-5
 distance=BRepExtrema_DistShapeShape(s,sensor);distance.Perform();assert distance.IsDone()
 # Grip span excludes the upright/curved transition regions.
 v=m.vertices;core=v[(v[:,0]>=33-1e-5)&(v[:,0]<=141+1e-5)];r=np.linalg.norm(core[:,:2]-[87,100],axis=1);upper=125+53.1+(r-51.65)*np.tan(np.deg2rad(14.5));margin=float(np.min(core[:,2]-upper));assert margin>5
 checks.append({'part':n,'valid_solid':True,'watertight':True,'body_overlap_mm3':max(0,p.Mass()),'body_minimum_distance_mm':distance.Value(),'grip_span_x':[33,141],'grip_underside_z':float(core[:,2].min()),'minimum_grip_above_optical_keepout_mm':margin,'uprights_still_obstruct':True})
# Preserve the three-piece lid and base; replace only the two handles in this variant.
b=BRep_Builder();assembly=TopoDS_Compound();b.MakeCompound(assembly)
for path in [SRC/'front_handle_end.step',SRC/'middle_sensor_panel.step',SRC/'rear_handle_end.step',ROOT/'modified/main_base_extra_holes/main_base_extra_holes.step']:b.Add(assembly,read(path))
for h in handles:b.Add(assembly,h)
w=STEPControl_Writer();assert w.Transfer(assembly,STEPControl_AsIs)==IFSelect_RetDone;assert w.Write(str(OUT/'assembly.step'))==IFSelect_RetDone;assert len(list(explore(read(OUT/'assembly.step'),TopAbs_SOLID)))==6
report={'variant':'raised grip +50 mm','raise_mm':50,'handle_total_height_mm':90,'lid_top_z':125,'handle_top_z':215,'sensor_top_z':197.7,'sensor_raised':False,'mounting_footprints_changed':False,'lid_base_changed':False,'handle_bolts':'M5 x 75, preserving the prior 25 mm bolt protrusion after adding 50 mm to the feet','new_parts':checks,'load_tested':False,'hand_clearance_verified':False,'scan_obstruction_eliminated':False}
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
