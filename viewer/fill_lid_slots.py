"""Fill the 40 non-circular top slots without altering circular mounts."""
import json
from pathlib import Path
import numpy as np
import trimesh
from OCP.Bnd import Bnd_Box
from OCP.BRepAdaptor import BRepAdaptor_Surface, BRepAdaptor_Curve
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepBuilderAPI import BRepBuilderAPI_MakeFace
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakePrism
from OCP.BRepTools import BRepTools
from OCP.GeomAbs import GeomAbs_Plane, GeomAbs_Circle
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_FACE, TopAbs_WIRE, TopAbs_EDGE, TopAbs_SOLID, TopAbs_IN, TopAbs_OUT
from OCP.TopExp import TopExp_Explorer
from OCP.TopTools import TopTools_ListOfShape
from OCP.TopoDS import TopoDS
from OCP.gp import gp_Pln, gp_Pnt, gp_Dir, gp_Vec

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'modified/merged_lid_filled'
OUT.mkdir(parents=True, exist_ok=True)
SOURCE = ROOT / 'modified/merged_lid/merged_lid.step'


def explore(shape, kind):
    explorer = TopExp_Explorer(shape, kind)
    while explorer.More():
        yield explorer.Current()
        explorer.Next()


def read_step(path):
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(path)) == IFSelect_RetDone
    reader.TransferRoots()
    return reader.OneShape()


def bounds(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box)
    return box.Get()


def top_openings(shape):
    slots, circles = [], []
    classifier = BRepClass3d_SolidClassifier(shape)
    for raw in explore(shape, TopAbs_FACE):
        face = TopoDS.Face_s(raw)
        surface = BRepAdaptor_Surface(face)
        if surface.GetType() != GeomAbs_Plane:
            continue
        plane = surface.Plane()
        if abs(plane.Location().Z() - 125) > 1e-6 or abs(plane.Axis().Direction().Z()) < .999:
            continue
        outer = BRepTools.OuterWire_s(face)
        for raw_wire in explore(face, TopAbs_WIRE):
            wire = TopoDS.Wire_s(raw_wire)
            curves = [BRepAdaptor_Curve(TopoDS.Edge_s(edge)) for edge in explore(wire, TopAbs_EDGE)]
            if wire.IsSame(outer):
                # Two round mounts straddle the original lid seam as half-circles.
                for curve in curves:
                    if curve.GetType() == GeomAbs_Circle:
                        circle = curve.Circle()
                        x, y, z = circle.Location().Coord()
                        if 0 < x < 174 and 0 < y < 200 and circle.Radius() < 5:
                            classifier.Perform(gp_Pnt(x, y, z - .25), 1e-7)
                            if classifier.State() == TopAbs_OUT:
                                circles.append((x, y, z, circle.Radius()))
                continue
            if all(curve.GetType() == GeomAbs_Circle for curve in curves):
                circle = curves[0].Circle()
                assert all(curve.Circle().Location().Distance(circle.Location()) < 1e-6 for curve in curves)
                circles.append((*circle.Location().Coord(), circle.Radius()))
            else:
                slots.append(wire)
    return slots, sorted(set(tuple(round(value, 8) for value in circle) for circle in circles))


source, = list(explore(read_step(SOURCE), TopAbs_SOLID))
assert BRepCheck_Analyzer(source).IsValid()
slots, original_circles = top_openings(source)
assert len(slots) == 40 and len(original_circles) == 7
tools, arguments = TopTools_ListOfShape(), TopTools_ListOfShape()
arguments.Append(source)
centers = []
for wire in slots:
    box = bounds(wire)
    assert abs(box[2] - 125) < 1e-5 and abs(box[5] - 125) < 1e-5
    centers.append([(box[0] + box[3]) / 2, (box[1] + box[4]) / 2])
    # The entrance outline also encompasses the matching underside chamfer.
    face = BRepBuilderAPI_MakeFace(gp_Pln(gp_Pnt(0, 0, 125), gp_Dir(0, 0, 1)), wire, True).Face()
    plug = BRepPrimAPI_MakePrism(face, gp_Vec(0, 0, -5)).Shape()
    assert BRepCheck_Analyzer(plug).IsValid()
    tools.Append(plug)
print('Filling 40 slots from Z=120 to Z=125 mm...', flush=True)
operation = BRepAlgoAPI_Fuse()
operation.SetArguments(arguments)
operation.SetTools(tools)
operation.SetNonDestructive(True)
operation.Build()
assert operation.IsDone()
operation.SimplifyResult(True, True)
result, = list(explore(operation.Shape(), TopAbs_SOLID))
assert BRepCheck_Analyzer(result).IsValid()
assert np.allclose(bounds(source), bounds(result), atol=1e-5, rtol=0)
remaining, circles = top_openings(result)
assert not remaining, f'{len(remaining)} non-circular top openings remain'
for original in original_circles:
    assert any(np.allclose(original, circle, atol=1e-6, rtol=0) for circle in circles)


def check_points(shape):
    classifier = BRepClass3d_SolidClassifier(shape)
    for x, y in centers:
        for z in (120.01, 120.5, 122.5, 124.5, 124.99):
            classifier.Perform(gp_Pnt(x, y, z), 1e-7)
            assert classifier.State() == TopAbs_IN, (x, y, z)
    for x, y, z, radius in original_circles:
        classifier.Perform(gp_Pnt(x, y, z - .25), 1e-7)
        assert classifier.State() == TopAbs_OUT, 'A circular mounting hole was blocked'


check_points(result)
path = OUT / 'merged_lid.step'
writer = STEPControl_Writer()
assert writer.Transfer(result, STEPControl_AsIs) == IFSelect_RetDone
assert writer.Write(str(path)) == IFSelect_RetDone
reloaded, = list(explore(read_step(path), TopAbs_SOLID))
assert BRepCheck_Analyzer(reloaded).IsValid()
assert np.allclose(bounds(result), bounds(reloaded), atol=1e-5, rtol=0)
assert not top_openings(reloaded)[0]
check_points(reloaded)

BRepTools.Clean_s(result)
mesher = BRepMesh_IncrementalMesh(result, .1, False, .3, False)
assert mesher.IsDone()
writer = StlAPI_Writer()
writer.ASCIIMode = False
assert writer.Write(result, str(OUT / 'merged_lid.stl'))
mesh = trimesh.load_mesh(OUT / 'merged_lid.stl')
count, volume = len(mesh.faces), mesh.volume
mesh.update_faces(mesh.nondegenerate_faces(height=1e-8))
mesh.update_faces(mesh.unique_faces())
mesh.remove_unreferenced_vertices()
assert abs(volume - mesh.volume) < 1e-6
assert mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count == 1
mesh.export(OUT / 'merged_lid.stl')
report = dict(source=str(SOURCE.relative_to(ROOT)), filled_top_slots=len(slots),
              fill_z_range_mm=[120, 125], original_round_top_holes_preserved=len(original_circles),
              remaining_non_circular_top_openings=0, solid_count=1, cad_valid=True,
              step_roundtrip_valid=True, original_bounds_preserved=True,
              fill_depth_samples_passed=True, stl_watertight=True,
              stl_winding_consistent=True, stl_body_count=1,
              zero_area_triangles_removed=count - len(mesh.faces),
              thermal_performance_tested=False)
(OUT / 'validation.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2), flush=True)
