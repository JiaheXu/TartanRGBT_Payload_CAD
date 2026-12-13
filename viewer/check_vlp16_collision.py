"""Read-only VLP-16 direct-mount envelope and optical keep-out assessment."""
from pathlib import Path
import json,math
import numpy as np
import trimesh
from OCP.STEPControl import STEPControl_Reader,STEPControl_Writer,STEPControl_AsIs
from OCP.IFSelect import IFSelect_RetDone
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps
from OCP.gp import gp_Pnt,gp_Dir,gp_Ax2
ROOT=Path(__file__).resolve().parent.parent;OUT=ROOT/'measurements/vlp16_collision';OUT.mkdir(parents=True,exist_ok=True)
D=ROOT/'modified/three_piece_lid';report=json.loads((D/'design_report.json').read_text())
center=np.array([87.,100.]);bottom=125.;radius=103.3/2;height=72.7
sensor=BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(*center,bottom),gp_Dir(0,0,1)),radius,height).Shape()
def read(path):
 r=STEPControl_Reader();assert r.ReadFile(str(path))==IFSelect_RetDone;r.TransferRoots();return r.OneShape()
checks=[]
for name,path in [('front_handle',D/'handle_front.step'),('rear_handle',D/'handle_rear.step'),('middle_panel',D/'middle_sensor_panel.step'),('front_end',D/'front_handle_end.step'),('rear_end',D/'rear_handle_end.step'),('main_base',ROOT/'modified/main_base_extra_holes/main_base_extra_holes.step')]:
 s=read(path);c=BRepAlgoAPI_Common(sensor,s);assert c.IsDone();p=GProp_GProps();BRepGProp.VolumeProperties_s(c.Shape(),p)
 dist=BRepExtrema_DistShapeShape(sensor,s);dist.Perform();assert dist.IsDone()
 row={'part':name,'envelope_overlap_mm3':max(0,p.Mass()),'minimum_distance_mm':dist.Value(),'closest_sensor_point':list(dist.PointOnShape1(1).Coord()),'closest_part_point':list(dist.PointOnShape2(1).Coord())};checks.append(row);print(row,flush=True)
 assert row['envelope_overlap_mm3']<1e-4
# Manufacturer fig C-4: optical keep-out starts 22.5 mm above base, height 30.6 mm,
# and expands above/below at 14.5 degrees outside the radius-51.65 body.
slope=math.tan(math.radians(14.5));optics=[]
for name in ['handle_front','handle_rear']:
 m=trimesh.load(D/(name+'.stl'),force='mesh');v=m.vertices;r=np.linalg.norm(v[:,:2]-center,axis=1)
 lower=bottom+22.5-(r-radius)*slope;upper=bottom+22.5+30.6+(r-radius)*slope
 inzone=(r>=radius)&(v[:,2]>=lower)&(v[:,2]<=upper)
 assert inzone.any()
 # z + tan(angle)*radial_distance is convex over every triangle, so its maximum
 # over each triangular face is attained at a vertex. This bound covers the mesh.
 required=v[:,2]-bottom-22.5+(r-radius)*slope;i=int(np.argmax(required))
 optics.append({'part':name,'vertices_inside_optical_keepout':int(inzone.sum()),'minimum_raise_to_put_entire_handle_below_keepout_mm':float(required[i]),'limiting_point':v[i].tolist(),'keepout_clearance_with_40mm_raise_mm':float(40-required[i])})
imu=[]
for h in report['seven_sensor_holes']:
 if h['hole'] in 'BCDE':
  r=np.linalg.norm(np.array([h['x'],h['y']])-center)
  imu.append({'hole':h['hole'],'distance_to_sensor_axis_mm':float(r),'inside_housing_footprint':bool(r<radius),'distance_inside_footprint_edge_mm':float(radius-r)})
spacing=abs(report['seven_sensor_holes'][-1]['y']-report['seven_sensor_holes'][-2]['y'])
joint_clear=[]
for x,y in report['joint_bolts_xy']:
 joint_clear.append({'xy':[x,y],'radial_clearance_between_head_recess_and_sensor_footprint_mm':float(np.linalg.norm(np.array([x,y])-center)-radius-4.2)})
result={'sensor':'Velodyne VLP-16, standard/Puck envelope','configuration':'Direct mounting on middle lid; axis through A; no added spacer','source_manual':'vlp16_manual_clearpath.pdf, figures C-2/C-4, printed pages 104/106','manufacturer_manual_url':'https://docs.clearpathrobotics.com/assets/files/clearpath_robotics_023729-TDS2-2c7454cf9f317be53ce1938dca7ddcf4.pdf','envelope':{'diameter_mm':103.3,'height_mm':height,'axis_xy':center.tolist(),'bottom_z':bottom,'top_z':bottom+height,'cable_included':False},'physical_body_checks':checks,'optical_keepout':{'radius_mm':radius,'lower_edge_above_base_mm':22.5,'window_height_mm':30.6,'half_angle_degrees':14.5,'handle_checks':optics,'suggested_raise_mm':40,'scope':'Empty-hand enclosure only; excludes fingers, cables, IMU, actual adapter and nearby objects'},'mount_interface':{'center_plate_hole_diameter_mm':6.25,'quarter_inch_nominal_major_diameter_mm':25.4/4,'nominal_diameter_shortfall_mm':25.4/4-6.25,'sensor_pin_spacing_mm':88.9,'plate_pin_spacing_mm':spacing,'spacing_difference_mm':spacing-88.9,'offset_each_pin_mm':(spacing-88.9)/2,'pin_nominal_diameter_mm':25.4*5/32,'plate_pin_hole_diameter_mm':4.,'sensor_thread_depth_mm':7.1,'sensor_pin_depth_mm':5.5,'note':'Outer features are locating-pin holes, not threaded mounting bolts. Fit depends on real pin/hole tolerances. Center hole is smaller than nominal 1/4-20 screw diameter.'},'imu_hole_footprint_checks':imu,'joint_access_checks':joint_clear,'sensor_footprint_clearance_to_split_edges_mm':min(100-radius-40.2,159.8-(100+radius)),'cable_bend_radius_verified':False,'imu_body_geometry_checked':False,'models_modified':False,'limitations':['Conservative cylindrical housing envelope, not a detailed manufacturer CAD model.','Flat underside contact is intentional. Bottom recesses are not modeled.','Optical test uses the manufacturer keep-out zone, not a calibrated per-channel beam simulation.','No cable, connector routing, operator hands, IMU body or hardware threads modeled.']}
(OUT/'collision_report.json').write_text(json.dumps(result,indent=2)+'\n')
m=trimesh.creation.cylinder(radius=radius,height=height,sections=180);m.apply_translation([*center,bottom+height/2]);m.export(OUT/'vlp16_envelope.stl')
print('OPTICAL',json.dumps(optics),flush=True);print('INTERFACE',json.dumps(result['mount_interface']),flush=True);print('IMU',json.dumps(imu),flush=True)
