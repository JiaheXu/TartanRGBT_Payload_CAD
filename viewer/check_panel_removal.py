from pathlib import Path
import json
from OCP.STEPControl import STEPControl_Reader
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Trsf,gp_Vec
R=Path(__file__).resolve().parent.parent;O=R/'modified/three_piece_lid'
def read(path):
 r=STEPControl_Reader();r.ReadFile(str(path));r.TransferRoots();return r.OneShape()
def vol(a,b):
 q=BRepAlgoAPI_Common(a,b);assert q.IsDone();p=GProp_GProps();BRepGProp.VolumeProperties_s(q.Shape(),p);return max(0,p.Mass())
m=read(O/'middle_sensor_panel.step');fixed=[read(R/'modified/main_base_extra_holes/main_base_extra_holes.step'),read(O/'front_handle_end.step'),read(O/'rear_handle_end.step')]
results=[]
for dz in [0,.5,2,5,10,20,40,65]:
 t=gp_Trsf();t.SetTranslation(gp_Vec(0,0,dz));s=BRepBuilderAPI_Transform(m,t,True).Shape();v=[vol(s,p) for p in fixed];print(dz,v,flush=True);results.append({'dz_mm':dz,'intersection_volumes_mm3':v})
(O/'removal_check.json').write_text(json.dumps({'method':'Discrete vertical translation checks; remove joint and original middle-panel fasteners first','obstacles':['base','front end','rear end'],'samples':results,'continuous_sweep_proven':False},indent=2)+'\n')
