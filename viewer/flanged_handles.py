"""Raised bridge handles with exposed outward feet at the existing hole centers."""
from cad_model_utils import *
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakePolygon,BRepBuilderAPI_MakeFace
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepFilletAPI import BRepFilletAPI_MakeFillet
from OCP.BRepAdaptor import BRepAdaptor_Curve
from OCP.GeomAbs import GeomAbs_Line
from OCP.TopAbs import TopAbs_EDGE
from OCP.TopoDS import TopoDS
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepExtrema import BRepExtrema_DistShapeShape

ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'modified/symmetric_mounts_short_bolts'
OUT=ROOT/'modified/flanged_handles';OUT.mkdir(parents=True,exist_ok=True)
def prism_xy(points,z,height):
 p=BRepBuilderAPI_MakePolygon()
 for x,y in points:p.Add(gp_Pnt(x,y,z))
 p.Close();return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(0,0,height)).Shape()
def prism_xz(points,y,depth):
 p=BRepBuilderAPI_MakePolygon()
 for x,z in points:p.Add(gp_Pnt(x,y,z))
 p.Close();return BRepPrimAPI_MakePrism(BRepBuilderAPI_MakeFace(p.Wire()).Face(),gp_Vec(0,depth,0)).Shape()
def bounds(s):
 b=Bnd_Box();BRepBndLib.AddOptimal_s(s,b);return b.Get()
def fillet_selected(s,predicate,radius):
 fillet=BRepFilletAPI_MakeFillet(s);e=TopExp_Explorer(s,TopAbs_EDGE);count=0
 while e.More():
  edge=TopoDS.Edge_s(e.Current());e.Next();a=BRepAdaptor_Curve(edge)
  if a.GetType()!=GeomAbs_Line:continue
  p=np.array(a.Value(a.FirstParameter()).Coord());q=np.array(a.Value(a.LastParameter()).Coord())
  if predicate(p,q):fillet.Add(radius,edge);count+=1
 assert count>0;fillet.Build();assert fillet.IsDone();return one(fillet.Shape())

base=one(read(SRC/'main_base.step'));mid=one(read(SRC/'middle_sensor_panel.step'))
ends={n:one(read(SRC/(n+'.step'))) for n in ['front_handle_end','rear_handle_end']}
# Keep the grip above the previously checked LiDAR scan zone. Move the frame
# outward in Y to avoid the vents, while the mounting pads remain at Y10/190.
frame=one(op(BRepAlgoAPI_Fuse,box(29,-14,125,41,4,215),box(29,-14,203,145,4,215)))
frame=one(op(BRepAlgoAPI_Fuse,frame,box(133,-14,125,145,4,215)))
frame=fillet_selected(frame,lambda p,q: abs(p[1]-q[1])>17.9 and any(abs(p[0]-x)<1e-5 and abs(p[2]-z)<1e-5 for x,z in [(29,215),(145,215),(41,203),(133,203)]),5)
frame=fillet_selected(frame,lambda p,q: abs(p[0]-q[0])>70 and min(p[2],q[2])>=202.99,2)
foot_outline=[(3,0),(3,20),(28,20),(28,6.5),(41,6.5),(41,-14),(29,-14)]
front=frame
for points in [foot_outline,[(174-x,y) for x,y in foot_outline]]:
 front=one(op(BRepAlgoAPI_Fuse,front,prism_xy(points,125,8)))
# Small external gussets reinforce the foot-to-upright transition without
# entering either the driver-access cylinder or the ventilation openings.
for pts in [[(25,133),(29,133),(29,137)],[(145,133),(149,133),(145,137)]]:
 front=one(op(BRepAlgoAPI_Fuse,front,prism_xz(pts,-10,14)))
for x in [15.5,158.5]:
 for tool in [cyl(x,10,124.9,133.1,2.75),cone(x,10,125,3.25,2.75,.5),cone(x,10,132.5,2.75,3.25,.5)]:front=one(op(BRepAlgoAPI_Cut,front,tool))
t=gp_Trsf();t.SetMirror(gp_Ax2(gp_Pnt(0,100,0),gp_Dir(0,1,0)))
rear=one(BRepBuilderAPI_Transform(front,t,True).Shape())
handles={'handle_front':front,'handle_rear':rear};checks={}
sensor=cyl(87,100,125,197.7,51.65)
for name,y,end_name in [('handle_front',10,'front_handle_end'),('handle_rear',190,'rear_handle_end')]:
 s=handles[name]
 assert np.allclose([bounds(s)[2],bounds(s)[5]],[125,215],atol=1e-5)
 for x in [15.5,158.5]:
  for z in [125.6,129,132.4]:
   assert state(s,(x+2.7,y,z))==TopAbs_OUT
   assert state(s,(x+2.8,y,z))==TopAbs_IN
  assert overlap(cyl(x,y,133,245,6),s)<1e-5
  # Top washer at Z133..134; a plain hex nut bears directly beneath the lid.
  # Align the nut's flat sides with the end edge to clear its existing fillet.
  nr=8/np.sqrt(3)
  nut=prism_xy([(x+nr*np.cos(a),y+nr*np.sin(a)) for a in np.arange(6)*np.pi/3],116,4)
  hardware=[cyl(x,y,133,134,5),nut]
  for length in [20,25]:hardware.append(cyl(x,y,134-length,134,2.5))
  for tool in hardware:
   assert overlap(tool,s)<1e-5
   assert overlap(tool,base)<1e-5
   v=overlap(tool,ends[end_name])
   if v>=1e-5:print('Hardware/end interference',name,x,y,bounds(tool),v,flush=True)
   assert v<1e-5
 # A thin slice of the contact footprint must lie entirely on the end-lid roof.
 footprint=op(BRepAlgoAPI_Common,s,box(-1,-100,125,175,300,125.1))
 probe=move(footprint,z=-.2)
 unsupported=max(0,volume(op(BRepAlgoAPI_Cut,probe,ends[end_name])))
 print('Unsupported foot probe',name,unsupported,flush=True)
 assert unsupported<1e-4
 checks[name+'_unsupported_foot_probe_mm3']=unsupported
 for yy in ([12,26] if y==10 else [174,188]):
  for xx in [42,65,88,111,134]:assert overlap(box(xx-8.51,yy-2.51,120,xx+8.51,yy+2.51,145),s)<1e-5
 assert overlap(s,sensor)<1e-5
 d=BRepExtrema_DistShapeShape(s,sensor);d.Perform();assert d.IsDone();checks[name+'_lidar_body_clearance_mm']=d.Value()
 # Conservative upper optical boundary evaluated over the complete grip slab.
 grip=op(BRepAlgoAPI_Common,s,box(20,-20 if y==10 else 190,203,154,10 if y==10 else 220,216))
 b=bounds(grip);rmax=max(np.hypot(x-87,yy-100) for x in [b[0],b[3]] for yy in [b[1],b[4]])
 clearance=203-(125+53.1+(rmax-51.65)*np.tan(np.deg2rad(14.5)))
 assert clearance>0;checks[name+'_conservative_grip_optical_clearance_mm']=clearance
 print('Checked accessible flange holes and vent clearance:',name,flush=True)
parts={'main_base':base,'middle_sensor_panel':mid,**ends,**handles}
for name,h in handles.items():
 for other,s in parts.items():
  if other==name:continue
  v=overlap(h,s);assert v<1e-4,(name,other,v);checks[name+'/'+other+'_overlap_mm3']=v
exports=[save(s,n,OUT) for n,s in handles.items()]
for name in ['main_base','middle_sensor_panel','front_handle_end','rear_handle_end']:
 for ext in ['step','stl']:shutil.copy2(SRC/(name+'.'+ext),OUT/(name+'.'+ext))
write_step(compound(parts.values()),OUT/'assembly.step');assert len(solids(read(OUT/'assembly.step')))==6
report=dict(revision='flanged bridge handles with exposed mounting holes',source=str(SRC.relative_to(ROOT)),mounting_holes_xy_mm=[[x,y] for y in [10,190] for x in [15.5,158.5]],mounting_hole_diameter_mm=5.5,hole_positions_unchanged=True,overall_height_mm=90,foot_thickness_mm=8,upright_x_ranges_mm=[[29,41],[133,145]],upright_depth_mm=18,front_frame_y_mm=[-14,4],rear_frame_y_mm=[196,214],frame_shift_outward_mm=15,clear_grip_width_mm=92,grip_z_mm=[203,215],grip_outer_corner_radius_mm=5,grip_edge_radius_mm=2,vertical_driver_access_diameter_mm=12,screw_direction='downward through exposed feet and end lids',screw_lengths_mm=[20,25],hardware_for_two_handles={'M5_screws':4,'M5_plain_hex_nuts':4,'top_washers':4},top_washer_thickness_mm=1,maximum_top_washer_diameter_mm=10,bottom_washer=False,nominal_nut_height_mm=4,nominal_screw_tip_protrusion_below_nut_mm={'M5x20':2,'M5x25':7},old_side_loading_nut_pockets_removed=True,base_and_lids_unchanged=True,checks=checks,exports=exports,assembly_solids=6,load_tested=False,full_optical_scan_verified=False)
(OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n');print('COMPLETE',OUT,flush=True)
