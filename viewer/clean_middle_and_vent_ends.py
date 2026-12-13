"""Move three middle-lid side sections to the base; vent both handle-end lids."""
from pathlib import Path
import json, shutil, math
from cad_model_utils import *
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.gp import gp_Ax1

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'modified/three_piece_lid_extra_bosses'
OUT=ROOT/'modified/vented_ends_clean_middle'
OUT.mkdir(parents=True,exist_ok=True)
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b);return b.Get()
def distance(a,b):
 q=BRepExtrema_DistShapeShape(a,b);q.Perform();assert q.IsDone();return q.Value()
def translate(s,x,y,z=0):
 t=gp_Trsf();t.SetTranslation(gp_Vec(x,y,z));return BRepBuilderAPI_Transform(s,t,True).Shape()

base_source=one(read(SRC/'main_base.step'))
mid_source=one(read(SRC/'middle_sensor_panel.step'))
base=base_source;mid=mid_source
below=op(BRepAlgoAPI_Common,mid,box(-1,39,-10,175,161,120))
# These connected components include the full side lugs and their receiving pockets.
# The two transverse ribs and left-side underside features stay on the lid.
transferred=[s for s in solids(below) if bounds(s)[0]>140 and bounds(s)[3]>173]
assert len(transferred)==3
for s in transferred:
 mid=one(op(BRepAlgoAPI_Cut,mid,s))
 # Fuse all supports together below, then validate a single base solid.
 base=op(BRepAlgoAPI_Fuse,base,s)
# Close old print-clearance slits now that these features are one base part.
bridges=[box(169,40.2,79.5,174,159.8,80.5)]
for edge in [65.575,85.825,129.75,150]:
 bridges.append(box(169,edge-.1,79.5,174,edge+.35,120))
for b in bridges:base=op(BRepAlgoAPI_Fuse,base,b)
base=one(base)
assert overlap(base,mid)<1e-4
removed=op(BRepAlgoAPI_Cut,mid_source,mid)
expected=compound(transferred)
assert max(0,volume(op(BRepAlgoAPI_Cut,removed,expected)))<1e-4
assert max(0,volume(op(BRepAlgoAPI_Cut,expected,removed)))<1e-4
assert overlap(op(BRepAlgoAPI_Cut,mid,box(-1,-100,120,175,300,130)),box(140,40,-10,175,160,113))<1e-5
print('Moved three hanging side sections into one valid base solid.',flush=True)

# Copy one actual chamfered original slot as negative geometry.
original_lid=one(read(ROOT/'modified/merged_lid/merged_lid.step'))
print('Read original vented lid.',flush=True)
vent=one(op(BRepAlgoAPI_Cut,box(33.5,11.5,120,50.331,25.382,125),original_lid))
print('Extracted original vent cutter.',flush=True)
original_center=(41.915391523114,18.44077406618)
t=gp_Trsf();t.SetRotation(gp_Ax1(gp_Pnt(*original_center,0),gp_Dir(0,0,1)),-math.radians(35))
vent=one(BRepBuilderAPI_Transform(vent,t,True).Shape())
vent=one(translate(vent,-original_center[0],-original_center[1]))
vb=bounds(vent);assert np.allclose([vb[0],vb[1],vb[3],vb[4]],[-8.5,-2.5,8.5,2.5],atol=.002),vb
sample_areas=[volume(op(BRepAlgoAPI_Common,vent,box(-10,-5,z,10,5,z+.1)))/.1 for z in [120.05,120.5,122,124.4,124.85]]
print('Measured original vent cross sections.',sample_areas,flush=True)
throat_area=min(sample_areas)
ends={};vent_rows=[];checks={}
handles={n:one(read(SRC/(n+'.step'))) for n in ['handle_front','handle_rear']}
handle_feet={n:op(BRepAlgoAPI_Common,s,box(-1,-100,124.9,175,300,135.1)) for n,s in handles.items()}
print('Prepared handle-foot clearance geometry.',flush=True)
for name,ys,handle_name in [('front_handle_end',[12,26],'handle_front'),('rear_handle_end',[174,188],'handle_rear')]:
 source=one(read(SRC/(name+'.step')));part=source;cutters=[]
 for y in ys:
  for x in [42,65,88,111,134]:
   cutter=one(translate(vent,x,y));cutters.append(cutter)
   expected=volume(cutter);actual=overlap(cutter,source)
   assert abs(actual-expected)<.01,(name,x,y,actual,expected)
   part=one(op(BRepAlgoAPI_Cut,part,cutter))
   for z in [120.01,120.5,122.5,124.5,124.99]:assert state(part,(x,y,z))==TopAbs_OUT
   # Include underside airflow path and the full entrance bounding rectangle.
   column=box(x-8.5,y-2.5,110,x+8.5,y+2.5,135)
   for obstacle in [base,mid,*handle_feet.values()]:assert overlap(column,obstacle)<1e-5
   vent_rows.append(dict(part=name,center_xy_mm=[x,y]))
   print('Checked vent',name,x,y,flush=True)
 checks[name+'_handle_clearance_mm']=min(distance(c,handle_feet[handle_name]) for c in cutters)
 assert checks[name+'_handle_clearance_mm']>5
 # No cut reaches the underlap or changes any material below the roof.
 below_box=box(-1,-100,-20,175,300,119.99)
 below_original=op(BRepAlgoAPI_Common,source,below_box)
 below_new=op(BRepAlgoAPI_Common,part,below_box)
 missing_below=op(BRepAlgoAPI_Cut,below_original,below_new)
 missing_volume=max(0,volume(missing_below))
 print('Underside preservation',name,missing_volume,[(bounds(s),volume(s)) for s in solids(missing_below)],flush=True)
 assert missing_volume<1e-5
 ends[name]=part
 print('Added ten original-profile vent slots to',name,flush=True)

parts={'main_base':base,'middle_sensor_panel':mid,**ends,**handles}
names=list(parts)
for i,a in enumerate(names):
 for b in names[i+1:]:
  v=overlap(parts[a],parts[b]);assert v<1e-4,(a,b,v);checks[f'{a}/{b}_overlap_mm3']=v
# Structural joint and handle bores remain unchanged at their working levels.
for name,y,joint_y in [('front_handle_end',10,46.5),('rear_handle_end',190,153.5)]:
 for x in [15.5,158.5]:
  assert state(ends[name],(x,y,122))==TopAbs_OUT
  assert state(ends[name],(x+4,y,122))==TopAbs_IN
 for x in [32,67,107,142]:
  assert state(ends[name],(x,joint_y,119))==TopAbs_OUT
  assert state(ends[name],(x+3,joint_y,119))==TopAbs_IN
for x,y in [(10,75.825),(10,140),(164,75.825),(164,140)]:
 assert state(mid,(x,y,122))==TopAbs_OUT
 assert state(base,(x,y,116))==TopAbs_OUT
 assert state(base,(x+3.5,y,116))==TopAbs_IN
for z in [.5,2,5,10,20,40,65]:
 shifted=move(mid,z=z)
 for obstacle in [base,*ends.values()]:assert overlap(shifted,obstacle)<1e-4,('removal',z)
checks['middle_removal_samples_mm']=[.5,2,5,10,20,40,65]
assert max(0,volume(op(BRepAlgoAPI_Cut,base_source,base)))<1e-4
# Ports away from the removed assembly seams retain their previous through-openings.
for z0,z1 in [(0,79.4),(81,119.9)]:
 slab=box(169,40.2,z0,174,159.8,z1)
 old_wall=op(BRepAlgoAPI_Common,compound([base_source,mid_source]),slab)
 new_wall=op(BRepAlgoAPI_Common,base,slab)
 # New material may only close the four old skirt clearance slits.
 added=op(BRepAlgoAPI_Cut,new_wall,old_wall)
 unexpected=op(BRepAlgoAPI_Cut,added,compound(bridges))
 assert max(0,volume(unexpected))<1e-4
exports=[save(parts[n],n,OUT) for n in ['main_base','middle_sensor_panel','front_handle_end','rear_handle_end']]
for name in handles:
 for ext in ['step','stl']:shutil.copy2(SRC/(name+'.'+ext),OUT/(name+'.'+ext))
write_step(compound(parts.values()),OUT/'assembly.step');assert len(solids(read(OUT/'assembly.step')))==6
report=dict(revision='vented handle ends and clean middle lid',source=str(SRC.relative_to(ROOT)),transferred_side_sections=[dict(bounds_mm=bounds(s),volume_mm3=volume(s)) for s in transferred],transferred_sections_count=3,middle_underside_ribs_retained=2,designated_top_base_mounts_xy_mm=[[10,75.825],[10,140],[164,75.825],[164,140]],old_side_fastener_now_internal_to_base=True,old_right_roof_receiving_pockets_now_in_base=True,vent_source='Original chamfered slot, rotated 35 degrees to lie along X',vent_count_total=20,vent_count_per_end=10,vent_entrance_size_mm=[17,5],vent_throat_size_mm=[16,4],vent_centerline_length_mm=12,vent_throat_area_each_mm2=throat_area,total_vent_throat_area_mm2=20*throat_area,vent_centers=vent_rows,checks=checks,exports=exports,assembly_solids=6,thermal_performance_tested=False,load_tested=False,electronics_clearance_verified=False,receiver_hardware_specified=False)
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
print('COMPLETE',OUT,'Vent throat area mm2:',20*throat_area,flush=True)
