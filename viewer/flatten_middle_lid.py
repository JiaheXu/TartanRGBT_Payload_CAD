"""Remove the middle lid's two ribs and underside block; retain all holes."""
from cad_model_utils import *
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'modified/vented_ends_clean_middle'
OUT=ROOT/'modified/flat_middle_lid'
OUT.mkdir(parents=True,exist_ok=True)
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b);return b.Get()

source=one(read(SRC/'middle_sensor_panel.step'))
removed=op(BRepAlgoAPI_Common,source,box(-1,39,0,175,161,120))
assert len(solids(removed))==3
plate=one(op(BRepAlgoAPI_Common,source,box(-1,39,120,175,161,126)))
# Fill the inherited 1 mm underside seam relief for a flat bottom surface.
# Preserve the central sensor bore through this strip.
patch=op(BRepAlgoAPI_Cut,box(24,98.5,120,150,100.5,121.1),cyl(87,100,119.9,121.2,3.125))
plate=one(op(BRepAlgoAPI_Fuse,plate,patch))
assert np.allclose(bounds(plate),[0,40.2,120,174,159.8,125],atol=1e-5)
upper=box(-1,39,121.11,175,161,126)
old_upper=op(BRepAlgoAPI_Common,source,upper);new_upper=op(BRepAlgoAPI_Common,plate,upper)
assert max(0,volume(op(BRepAlgoAPI_Cut,old_upper,new_upper)))<1e-5
assert max(0,volume(op(BRepAlgoAPI_Cut,new_upper,old_upper)))<1e-5
for x in np.arange(26,149,2):
 if abs(x-87)<3.5:continue
 for y in [99.25,99.75,100.25]:assert state(plate,(x,y,120.001))==TopAbs_IN
sensor=json.loads((ROOT/'modified/merged_lid_payload_holes_rotated90/validation.json').read_text())['holes']
centers=[(h['x'],h['y']) for h in sensor]
centers += [(x,y) for x in [15.5,158.5] for y in [100,120]]
centers += [(x,y) for x in [10,164] for y in [75.825,140]]
centers += [(x,y) for x in [32,67,107,142] for y in [46.5,153.5]]
assert len(centers)==23
for x,y in centers:
 for z in [120.01,120.5,122,124.5,124.99]:assert state(plate,(x,y,z))==TopAbs_OUT,(x,y,z)
others={name:one(read(SRC/(name+'.step'))) for name in ['main_base','front_handle_end','rear_handle_end','handle_front','handle_rear']}
checks={}
for name,s in others.items():
 v=overlap(plate,s);assert v<1e-5,(name,v);checks[name+'_overlap_mm3']=v
for dz in [.5,5,20,65]:
 for name in ['main_base','front_handle_end','rear_handle_end']:assert overlap(move(plate,z=dz),others[name])<1e-5
export=save(plate,'middle_sensor_panel',OUT)
for name in others:
 for ext in ['step','stl']:shutil.copy2(SRC/(name+'.'+ext),OUT/(name+'.'+ext))
write_step(compound([plate,*others.values()]),OUT/'assembly.step')
assert len(solids(read(OUT/'assembly.step')))==6
report=dict(revision='flat middle plate with existing holes',source=str(SRC.relative_to(ROOT)),removed_underside_features=3,removed_feature_bounds_mm=[bounds(s) for s in solids(removed)],underside_seam_relief_filled=True,plate_dimensions_mm=[174,119.6,5],plate_z_mm=[120,125],hole_centers_xy_mm=centers,hole_count=23,upper_geometry_unchanged_above_z_mm=121.11,other_five_parts_unchanged=True,checks=checks,removal_samples_mm=[.5,5,20,65],export=export,assembly_solids=6,load_tested=False)
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('COMPLETE',OUT,flush=True)
