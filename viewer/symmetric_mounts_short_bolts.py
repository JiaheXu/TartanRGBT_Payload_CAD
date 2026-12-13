"""Symmetric middle-panel fixing pattern and short-bolt raised handles."""
from cad_model_utils import *
import math
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'modified/flat_middle_lid'
OUT=ROOT/'modified/symmetric_mounts_short_bolts'
OUT.mkdir(parents=True,exist_ok=True)
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b);return b.Get()
def cylinder_x(x0,x1,y,z,r):
 return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x0,y,z),gp_Dir(1,0,0)),r,x1-x0).Shape()

base=one(read(SRC/'main_base.step'));mid=one(read(SRC/'middle_sensor_panel.step'))
base_source=base;mid_source=mid
unused=[(x,y) for x in [15.5,158.5] for y in [100,120]]
for x,y in unused:
 # Overlap the complete entrance chamfer while keeping both plate faces flush.
 mid=one(op(BRepAlgoAPI_Fuse,mid,cyl(x,y,120,125,3.35 if y==100 else 2.85)))
for x in [10,164]:mid=one(op(BRepAlgoAPI_Fuse,mid,cyl(x,140,120,125,2.85)))
target_y=124.175
for x in [10,164]:
 for tool in [cyl(x,target_y,119.9,125.1,2.25),cone(x,target_y,120,2.75,2.25,.5),cone(x,target_y,124.5,2.25,2.75,.5)]:mid=one(op(BRepAlgoAPI_Cut,mid,tool))

# Remove the exact inherited protrusion previously transferred with the central
# side section, keeping the exterior wall. This does not cut neighboring bosses.
old_mid=one(read(ROOT/'modified/three_piece_lid_extra_bosses/middle_sensor_panel.step'))
below=op(BRepAlgoAPI_Common,old_mid,box(-1,39,-10,175,161,120))
central=[s for s in solids(below) if 140<bounds(s)[0]<150 and bounds(s)[3]>173]
assert len(central)==1
red_block=op(BRepAlgoAPI_Common,central[0],box(140,80,79,169,135,120.01))
base=one(op(BRepAlgoAPI_Cut,base,red_block))
# This former internal mounting-block side screw is no longer used.
base=one(op(BRepAlgoAPI_Fuse,base,cylinder_x(169,174,108,94,2.9)))
# Remove the old Y140 noses, leaving the wall itself continuous.
for region in [box(5,129.9,109.9,15.01,150.1,120.01),box(158.5,129.9,99.9,169,150.1,120.01)]:
 base=one(op(BRepAlgoAPI_Cut,base,region))
original_base=one(read(ROOT/'modified/main_base_extra_holes/main_base_extra_holes.step'))
template=one(op(BRepAlgoAPI_Common,original_base,box(4.5,65.824,99.99,15.001,85.826,120.001)))
for x in [10,164]:
 boss=one(move(template,y=target_y-75.825,mirror=x>87))
 base=one(op(BRepAlgoAPI_Fuse,base,boss))
print('Removed spare holes/block and centered the four base mounts.',flush=True)

def nut_pocket(x,y):
 poly=BRepBuilderAPI_MakePolygon();radius=8.4/math.sqrt(3)
 for deg in [30,90,150,210,270,330]:
  a=math.radians(deg);poly.Add(gp_Pnt(x+radius*math.cos(a),y+radius*math.sin(a),130.2))
 poly.Close();face=BRepBuilderAPI_MakeFace(poly.Wire()).Face()
 hexagon=BRepPrimAPI_MakePrism(face,gp_Vec(0,0,4.4)).Shape()
 channel=box(x-4.2,-.5,130.2,x+4.2,y,134.6) if y<100 else box(x-4.2,y,130.2,x+4.2,200.5,134.6)
 return one(op(BRepAlgoAPI_Fuse,hexagon,channel))
handles={};pockets=[]
for name,y in [('handle_front',10),('handle_rear',190)]:
 s=one(read(SRC/(name+'.step')));original=s
 for x in [15.5,158.5]:
  pocket=nut_pocket(x,y);s=one(op(BRepAlgoAPI_Cut,s,pocket));pockets.append([x,y])
  for z in [126,129.9,135,145]:
   assert state(s,(x+2.7,y,z))==TopAbs_OUT
   assert state(s,(x+2.9,y,z))==TopAbs_IN
  assert state(s,(x+3.9,y,132))==TopAbs_OUT
  assert state(s,(x+3.9,y,130.1))==TopAbs_IN
  assert state(s,(x+3.9,y,134.7))==TopAbs_IN
  # M5 x 20/25 screw: underside washer at Z119..120; shaft starts at Z119.
  for length in [20,25]:assert overlap(cyl(x,y,125,119+length,2.5),s)<1e-5
 assert np.allclose(bounds(s),bounds(original),atol=1e-5)
 handles[name]=s;print('Added outward-loading M5 nut pockets:',name,flush=True)

ends={n:one(read(SRC/(n+'.step'))) for n in ['front_handle_end','rear_handle_end']}
parts={'main_base':base,'middle_sensor_panel':mid,**ends,**handles}
mounts=[(x,y) for x in [10,164] for y in [75.825,target_y]]
seams=[(x,y) for x in [32,67,107,142] for y in [46.5,153.5]]
fixings=mounts+seams
for x,y in fixings:
 assert any(abs(a-(174-x))<1e-6 and abs(b-y)<1e-6 for a,b in fixings)
 assert any(abs(a-x)<1e-6 and abs(b-(200-y))<1e-6 for a,b in fixings)
sensor=json.loads((ROOT/'modified/merged_lid_payload_holes_rotated90/validation.json').read_text())['holes']
for x,y in fixings+[(h['x'],h['y']) for h in sensor]:
 for z in [120.01,122,124.99]:assert state(mid,(x,y,z))==TopAbs_OUT
for x,y in unused+[(10,140),(164,140)]:
 for z in [120.01,122,124.99]:assert state(mid,(x,y,z))==TopAbs_IN
for x,y in mounts:
 assert state(base,(x,y,116))==TopAbs_OUT
 assert state(base,(x+3.5,y,116))==TopAbs_IN
assert np.allclose(bounds(mid),bounds(mid_source),atol=1e-5)
assert np.allclose(bounds(base),bounds(base_source),atol=1e-5)
checks={}
names=list(parts)
for i,a in enumerate(names):
 for b in names[i+1:]:
  v=overlap(parts[a],parts[b]);assert v<1e-4,(a,b,v);checks[a+'/'+b+'_overlap_mm3']=v
# New head/washer envelopes match the previous underside hardware space.
for x,y in pockets:
 for tool in [cyl(x,y,114,119,4.25),cyl(x,y,119,120,5)]:assert overlap(tool,base)<1e-5
for z in [.5,5,20,65]:
 for s in [base,*ends.values()]:assert overlap(move(mid,z=z),s)<1e-4
# Walls and connector openings are unchanged except for the obsolete side screw.
leftwall=box(-.01,40,0,5,160,120)
assert max(0,volume(op(BRepAlgoAPI_Cut,op(BRepAlgoAPI_Common,base,leftwall),base_source)))<1e-5
exports=[save(parts[n],n,OUT) for n in ['main_base','middle_sensor_panel','handle_front','handle_rear']]
for name in ends:
 for ext in ['step','stl']:shutil.copy2(SRC/(name+'.'+ext),OUT/(name+'.'+ext))
write_step(compound(parts.values()),OUT/'assembly.step');assert len(solids(read(OUT/'assembly.step')))==6
report=dict(revision='symmetric lid mounts and short-bolt handles',source=str(SRC.relative_to(ROOT)),removed_spare_lid_holes_xy_mm=unused,removed_base_protrusion_bounds_mm=bounds(red_block),obsolete_base_side_screw_filled={'axis':'X','y':108,'z':94},mount_centers_xy_mm=mounts,symmetry_center_xy_mm=[87,100],seam_centers_xy_mm=seams,fixing_pattern_symmetric_about_both_axes=True,sensor_holes_unchanged=True,middle_thickness_mm=5,middle_hole_count=19,handle_hole_diameter_mm=5.5,handle_hole_positions_unchanged=True,handle_height_mm=90,nut_pocket_across_flats_mm=8.4,nut_pocket_z_mm=[130.2,134.6],nominal_nut_dimensions_mm={'across_flats':8,'height':4},plastic_below_nut_mm=5.2,screw_direction='upward from underside of handle-end lid',screw_size='M5',designed_screw_lengths_mm=[20,25],washer_thickness_mm=1,maximum_washer_diameter_mm=10,minimum_tip_above_nut_top_mm_at_length20=4.4,handle_nut_centers_xy_mm=pockets,checks=checks,middle_removal_samples_mm=[.5,5,20,65],exports=exports,assembly_solids=6,load_tested=False)
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('COMPLETE',OUT,flush=True)
