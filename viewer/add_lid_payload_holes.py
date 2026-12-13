"""Copy the seven payload holes to the filled lid with hole A at roof center."""
import argparse, json, math
from pathlib import Path
import numpy as np
import trimesh
from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Common, BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepTools import BRepTools
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE, TopAbs_IN, TopAbs_OUT
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
ROOT=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser()
parser.add_argument('--rotate90',action='store_true',help='Rotate the pattern 90 degrees CCW about A, viewed from +Z')
rotate90=parser.parse_args().rotate90
OUT=ROOT/('modified/merged_lid_payload_holes_rotated90' if rotate90 else 'modified/merged_lid_payload_holes');OUT.mkdir(parents=True,exist_ok=True)
SOURCE=ROOT/'modified/merged_lid_filled/merged_lid.step'
def explore(shape,kind):
 e=TopExp_Explorer(shape,kind)
 while e.More():
  yield e.Current();e.Next()
def read(path):
 r=STEPControl_Reader();assert r.ReadFile(str(path))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
def bounds(shape):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(shape,b);return np.array(b.Get())
def volume(shape):
 p=GProp_GProps();assert BRepGProp.VolumePropertiesGK_s(shape,p,Eps=1e-9,IsUseSpan=True)>=0;return p.Mass()
source,=list(explore(read(SOURCE),TopAbs_SOLID));assert BRepCheck_Analyzer(source).IsValid()
roof=[]
for raw in explore(source,TopAbs_FACE):
 f=TopoDS.Face_s(raw);s=BRepAdaptor_Surface(f)
 if s.GetType()==GeomAbs_Plane and abs(s.Plane().Location().Z()-125)<1e-6 and abs(s.Plane().Axis().Direction().Z())>.999:
  roof.append(bounds(f))
roof=np.array(roof);assert len(roof)>0
roof_bounds=np.r_[roof[:,:3].min(0),roof[:,3:].max(0)]
center=(roof_bounds[:2]+roof_bounds[3:5])/2
# The top planar face includes symmetric end extensions; its center coincides
# with the 174 x 200 mm central lid panel.
assert np.allclose(center,[87,100],atol=1e-5,rtol=0),center
rows=json.loads((ROOT/'measurements/payload_top/seven_holes.json').read_text())['holes']
a=next(r for r in rows if r['hole']=='A');shift=center-np.array([a['x'],a['y']])
rotation=np.array([[0,-1],[1,0]]) if rotate90 else np.eye(2)
original_pattern=[]
for r in rows:
 r['source_xy']=[r['x'],r['y']]
 unrotated=np.array(r['source_xy'])+shift
 original_pattern.append(unrotated)
 transformed=center+rotation@(unrotated-center)
 assert abs(np.linalg.norm(transformed-center)-np.linalg.norm(unrotated-center))<1e-8
 r['x'],r['y']=transformed.tolist()
 r['offset_from_lid_center']=(np.array([r['x'],r['y']])-center).tolist()
 r.pop('circle_fit_checks');r.pop('dx_from_plate_center');r.pop('dy_from_plate_center');r.pop('distance_from_plate_center')
original_centers=[(10,30),(10,75.825),(10,170),(15.5,100),(15.5,119.99999802),(158.5,100),(158.5,120)]
def state(classifier,x,y,z):
 classifier.Perform(gp_Pnt(x,y,z),1e-7);return classifier.State()
c=BRepClass3d_SolidClassifier(source)
for r in rows:
 for z in [122,124.99]:assert state(c,r['x'],r['y'],z)==TopAbs_IN,(r['hole'],z)
cutters=TopoDS_Compound();builder=BRep_Builder();builder.MakeCompound(cutters)
expected=0
for r in rows:
 x,y=r['x'],r['y'];rad=r['through_diameter']/2
 # Adjacent, non-overlapping cylindrical segments give the exact stepped counterbore.
 segments=[(119.99,125.01,rad)] if not r['counterbore_diameter'] else [(119.99,123,rad),(123,125.01,r['counterbore_diameter']/2)]
 pieces=[BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x,y,low),gp_Dir(0,0,1)),radius,high-low).Shape() for low,high,radius in segments]
 tool=pieces[0]
 if len(pieces)==2:
  fuse=BRepAlgoAPI_Fuse(*pieces);assert fuse.IsDone();fuse.SimplifyResult(True,True);tool=fuse.Shape()
 assert BRepCheck_Analyzer(tool).IsValid()
 builder.Add(cutters,tool)
 expected+=math.pi*rad**2*5
 if r['counterbore_diameter']:expected+=math.pi*((r['counterbore_diameter']/2)**2-rad**2)*r['counterbore_depth']
print('Cutting seven holes with A at',center.tolist(),flush=True)
common=BRepAlgoAPI_Common(source,cutters);assert common.IsDone()
removed=volume(common.Shape())
# The pre-existing underside seam relief reduces the material intersected by A/F/G.
assert expected*.95 < removed <= expected+1e-4,(removed,expected)
print('Nominal removed volume:',expected,'; actual with existing seam relief:',removed,flush=True)
cut=BRepAlgoAPI_Cut(source,cutters);assert cut.IsDone();cut.SimplifyResult(True,True)
result,=list(explore(cut.Shape(),TopAbs_SOLID))
def verify(shape):
 assert BRepCheck_Analyzer(shape).IsValid()
 assert np.allclose(bounds(source),bounds(shape),atol=1e-5,rtol=0)
 cl=BRepClass3d_SolidClassifier(shape)
 for r in rows:
  x,y=r['x'],r['y'];rad=r['through_diameter']/2
  for z in [120.01,121.5,122.99,123.01,124.99]:
   assert state(cl,x,y,z)==TopAbs_OUT,(r['hole'],z)
   assert state(cl,x+rad*.7,y,z)==TopAbs_OUT
   outer=(r['counterbore_diameter']/2 if r['counterbore_diameter'] else rad)+.25
   for dx,dy in [(outer,0),(-outer,0),(0,outer),(0,-outer)]:assert state(cl,x+dx,y+dy,z)==state(c,x+dx,y+dy,z),(r['hole'],'surround',z)
  if r['counterbore_diameter']:
   assert state(cl,x+1.5,y,122.99)==TopAbs_IN
   assert state(cl,x+1.5,y,123.01)==TopAbs_OUT
  # Exact CAD cylinder radius and axial range, including the counterbore step.
  cylinders=[]
  for raw in explore(shape,TopAbs_FACE):
   f=TopoDS.Face_s(raw);s=BRepAdaptor_Surface(f)
   if s.GetType()==GeomAbs_Cylinder:
    cyl=s.Cylinder();p=cyl.Location()
    if abs(p.X()-x)<1e-5 and abs(p.Y()-y)<1e-5 and abs(cyl.Axis().Direction().Z())>.999:
     bb=bounds(f);cylinders.append((cyl.Radius(),bb[2],bb[5]))
  targets=[(rad,120,125)] if not r['counterbore_diameter'] else [(rad,120,123),(2,123,125)]
  for target in targets:
   matching=[q for q in cylinders if abs(q[0]-target[0])<1e-5]
   assert matching and abs(min(q[1] for q in matching)-target[1])<1e-5 and abs(max(q[2] for q in matching)-target[2])<1e-5,(r['hole'],target,cylinders)
 for x,y in original_centers:assert state(cl,x,y,124.75)==TopAbs_OUT
 if rotate90:
  # Rebuild from the filled revision: the old six off-center holes must be gone.
  for x,y in original_pattern[1:]:
   for z in [120.01,122,124.99]:assert state(cl,x,y,z)==state(c,x,y,z),('old position still cut',x,y,z)
verify(result)
writer=STEPControl_Writer();assert writer.Transfer(result,STEPControl_AsIs)==IFSelect_RetDone
assert writer.Write(str(OUT/'merged_lid.step'))==IFSelect_RetDone
reloaded,=list(explore(read(OUT/'merged_lid.step'),TopAbs_SOLID));verify(reloaded)
BRepTools.Clean_s(result);mesher=BRepMesh_IncrementalMesh(result,.1,False,.3,False);assert mesher.IsDone()
sw=StlAPI_Writer();sw.ASCIIMode=False;assert sw.Write(result,str(OUT/'merged_lid.stl'))
mesh=trimesh.load_mesh(OUT/'merged_lid.stl');n=len(mesh.faces);vol=mesh.volume
mesh.update_faces(mesh.nondegenerate_faces(height=1e-8));mesh.update_faces(mesh.unique_faces());mesh.remove_unreferenced_vertices()
assert abs(vol-mesh.volume)<1e-6
assert mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count==1
mesh.export(OUT/'merged_lid.stl')
report={'source':str(SOURCE.relative_to(ROOT)),'roof_bounds':roof_bounds.tolist(),'roof_center_xy':center.tolist(),'alignment':'Hole A centered on the 174 x 200 mm central lid panel; pattern rotated 90 degrees CCW viewed from +Z' if rotate90 else 'Hole A centered on the 174 x 200 mm central lid panel; source +X/+Y directions retained','pattern_translation_xy':shift.tolist(),'rotation_degrees_ccw_about_A':90 if rotate90 else 0,'rotation_matrix_xy':rotation.tolist(),'holes':rows,'roof_thickness_mm':5,'counterbore_depth_mm':2,'material_below_counterbore_mm':3,'existing_round_holes_preserved':7,'new_holes':7,'nominal_removed_volume_without_seam_relief_mm3':expected,'existing_underside_seam_relief_preserved':True,'verified_removed_volume_mm3':removed,'cad_valid':True,'step_roundtrip_valid':True,'original_bounds_preserved':True,'stl_watertight':True,'stl_body_count':1,'degenerate_faces_removed':n-len(mesh.faces),'physical_fit_tested':False}
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2),flush=True)
