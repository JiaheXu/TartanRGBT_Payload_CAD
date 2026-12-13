"""Measure new holes against the flat floor perimeter in the revised STEP."""
import json
from pathlib import Path

from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeVertex
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.BRepTools import BRepTools
from OCP.Bnd import Bnd_Box
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Line, GeomAbs_Circle
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader
from OCP.TopAbs import TopAbs_FACE, TopAbs_EDGE
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pnt

OUT = Path(__file__).resolve().parent.parent / 'modified/main_base_extra_holes'
reader = STEPControl_Reader()
assert reader.ReadFile(str(OUT / 'main_base_extra_holes.step')) == IFSelect_RetDone
reader.TransferRoots()
shape = reader.OneShape()
floors = []
explorer = TopExp_Explorer(shape, TopAbs_FACE)
while explorer.More():
    face = TopoDS.Face_s(explorer.Current())
    surface = BRepAdaptor_Surface(face)
    if surface.GetType() == GeomAbs_Plane:
        plane = surface.Plane()
        if abs(plane.Location().Z()) < 1e-7 and abs(plane.Axis().Direction().Z()) > .999:
            props = GProp_GProps()
            BRepGProp.SurfaceProperties_s(face, props)
            if props.Mass() > 20000:
                floors.append(face)
    explorer.Next()
floor, = floors
perimeter = BRepTools.OuterWire_s(floor)
box = Bnd_Box()
BRepBndLib.AddOptimal_s(perimeter, box)
xmin, ymin, zmin, xmax, ymax, zmax = box.Get()
assert all(abs(a - b) < 1e-5 for a, b in zip(box.Get(), [6, 6, 0, 168, 194, 0]))
edges = []
explorer = TopExp_Explorer(perimeter, TopAbs_EDGE)
while explorer.More():
    edge = TopoDS.Edge_s(explorer.Current())
    assert BRepAdaptor_Curve(edge).GetType() == GeomAbs_Line
    edges.append(edge)
    explorer.Next()
assert len(edges) == 4

holes = []
for label, x, y in [('A', 16.5, 166), ('B', 111.5, 166), ('C', 16.5, 34), ('D', 111.5, 34)]:
    # Find the real chamfer entrance edge, not an assumed bore radius.
    rims = []
    explorer = TopExp_Explorer(floor, TopAbs_EDGE)
    while explorer.More():
        edge = TopoDS.Edge_s(explorer.Current())
        curve = BRepAdaptor_Curve(edge)
        if curve.GetType() == GeomAbs_Circle:
            circle = curve.Circle()
            if circle.Location().Distance(gp_Pnt(x, y, 0)) < 1e-6:
                rims.append((edge, circle.Radius()))
        explorer.Next()
    assert rims and all(abs(radius - 3.85) < 1e-6 for _, radius in rims)
    center_distance = BRepExtrema_DistShapeShape(BRepBuilderAPI_MakeVertex(gp_Pnt(x, y, 0)).Vertex(), perimeter)
    assert center_distance.IsDone()
    distances = [BRepExtrema_DistShapeShape(rim, perimeter) for rim, _ in rims]
    assert all(distance.IsDone() for distance in distances)
    nearest_rim = min(distance.Value() for distance in distances)
    dx, dy = min(x - xmin, xmax - x), min(y - ymin, ymax - y)
    assert abs(center_distance.Value() - min(dx, dy)) < 1e-6
    assert abs(nearest_rim - (min(dx, dy) - 3.85)) < 1e-6
    holes.append(dict(label=label, center_xy_mm=[x, y],
                      nearest_x_side='left' if x - xmin < xmax - x else 'right',
                      nearest_y_side='top' if ymax - y < y - ymin else 'bottom',
                      x_center_to_edge_mm=round(dx, 5), y_center_to_edge_mm=round(dy, 5),
                      x_chamfer_rim_to_edge_mm=round(dx - 3.85, 5),
                      y_chamfer_rim_to_edge_mm=round(dy - 3.85, 5),
                      minimum_chamfer_rim_clearance_mm=round(nearest_rim, 5)))
report = dict(reference='Flat floor perimeter at Z=0; start of the 1 mm wall-floor fillet',
              floor_bounds_xy_mm=[xmin, ymin, xmax, ymax], entrance_radius_mm=3.85,
              bore_radius_mm=3.35, holes=holes)
(OUT / 'hole_clearances.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
