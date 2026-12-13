"""Duplicate the four blind base holes 20 mm along -X, retaining originals."""
import json
import math
import tempfile
from pathlib import Path

from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Builder
from OCP.BRepAdaptor import BRepAdaptor_Surface
from OCP.BRepAlgoAPI import BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse, BRepAlgoAPI_Common
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.GeomAbs import GeomAbs_Cylinder
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_FACE, TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS, TopoDS_Compound
from OCP.gp import gp_Ax2, gp_Dir, gp_Lin, gp_Pnt

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'modified' / 'main_base_extra_holes'
OUT.mkdir(parents=True, exist_ok=True)


def read_step(path):
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(path)) == IFSelect_RetDone
    reader.TransferRoots()
    return reader.OneShape()


def solids(shape):
    explorer = TopExp_Explorer(shape, TopAbs_SOLID)
    result = []
    while explorer.More():
        result.append(explorer.Current())
        explorer.Next()
    return result


def bounds(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, box)
    return box.Get()


def volume(shape):
    props = GProp_GProps()
    error = BRepGProp.VolumePropertiesGK_s(shape, props, Eps=1e-9, IsUseSpan=True)
    assert error >= 0, 'Volume integration failed'
    return props.Mass()


assembly = read_step(ROOT / 'step' / 'base_lids_handle.step')
base, = [s for s in solids(assembly) if abs(bounds(s)[2] + 7) < 1e-4]
assert BRepCheck_Analyzer(base).IsValid(), 'Original base is invalid'
original_centers = [(x, y) for x in (36.5, 131.5) for y in (34., 166.)]
new_centers = [(x - 20, y) for x, y in original_centers]

# Confirm the original bore radius and its exact cylindrical depth in the CAD.
found = set()
explorer = TopExp_Explorer(base, TopAbs_FACE)
while explorer.More():
    face = TopoDS.Face_s(explorer.Current())
    surface = BRepAdaptor_Surface(face)
    if surface.GetType() == GeomAbs_Cylinder:
        cylinder = surface.Cylinder()
        center = cylinder.Location()
        xy = (round(center.X(), 5), round(center.Y(), 5))
        if xy in original_centers and abs(cylinder.Axis().Direction().Z()) > .9999:
            assert abs(cylinder.Radius() - 3.35) < 1e-6
            box = bounds(face)
            assert abs(box[2] + 6) < 1e-4 and abs(box[5] + .5) < 1e-4
            found.add(xy)
    explorer.Next()
assert found == set(original_centers)

tools = TopoDS_Compound()
builder = BRep_Builder()
builder.MakeCompound(tools)
for x, y in new_centers:
    bore = BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, -6), gp_Dir(0, 0, 1)), 3.35, 5.5).Shape()
    chamfer = BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, y, -.5), gp_Dir(0, 0, 1)), 3.35, 3.85, .5).Shape()
    fuse = BRepAlgoAPI_Fuse(bore, chamfer)
    assert fuse.IsDone()
    builder.Add(tools, fuse.Shape())

cut = BRepAlgoAPI_Cut(base, tools)
assert cut.IsDone(), 'Hole cut failed'
modified = cut.Shape()
assert BRepCheck_Analyzer(modified).IsValid(), 'Modified solid is invalid'
assert len(solids(modified)) == 1, 'The base must remain one solid'
assert all(abs(a - b) < 1e-5 for a, b in zip(bounds(base), bounds(modified)))
expected_removed = 4 * math.pi * (3.35**2 * 5.5 + .5 / 3 * (3.35**2 + 3.35 * 3.85 + 3.85**2))
removed = volume(base) - volume(modified)
intersection = BRepAlgoAPI_Common(base, tools)
assert intersection.IsDone()
cut_volume = volume(intersection.Shape())
assert abs(cut_volume - expected_removed) < 1e-5, 'New holes overlap existing voids'
# Whole-solid integration differs slightly when large trimmed faces are re-cut.
assert abs(removed - expected_removed) < .1, (removed, expected_removed)

# Each original and new center must retain a 1 mm floor, at Z=-7 to -6.
for x, y in original_centers + new_centers:
    ray = IntCurvesFace_ShapeIntersector()
    ray.Load(modified, 1e-7)
    ray.Perform(gp_Lin(gp_Pnt(x, y, -10), gp_Dir(0, 0, 1)), 0, 12)
    z = sorted(ray.Pnt(i).Z() for i in range(1, ray.NbPnt() + 1))
    assert len(z) == 2 and abs(z[0] + 7) < 1e-6 and abs(z[1] + 6) < 1e-6, (x, y, z)

step_path = OUT / 'main_base_extra_holes.step'
writer = STEPControl_Writer()
assert writer.Transfer(modified, STEPControl_AsIs) == IFSelect_RetDone
assert writer.Write(str(step_path)) == IFSelect_RetDone
reloaded = read_step(step_path)
assert BRepCheck_Analyzer(reloaded).IsValid() and len(solids(reloaded)) == 1
assert all(abs(a - b) < 1e-5 for a, b in zip(bounds(modified), bounds(reloaded)))
# This source also shifts its integrated volume on an unedited STEP round trip.
# Compare against that baseline rather than attributing its drift to the holes.
with tempfile.TemporaryDirectory(prefix='tartan-step-check-') as folder:
    baseline_path = Path(folder) / 'original_base.step'
    baseline_writer = STEPControl_Writer()
    assert baseline_writer.Transfer(base, STEPControl_AsIs) == IFSelect_RetDone
    assert baseline_writer.Write(str(baseline_path)) == IFSelect_RetDone
    baseline_drift = volume(read_step(baseline_path)) - volume(base)
roundtrip_drift = volume(reloaded) - volume(modified)
assert abs(roundtrip_drift - baseline_drift) < .02, (roundtrip_drift, baseline_drift)
for x, y in original_centers + new_centers:
    ray = IntCurvesFace_ShapeIntersector()
    ray.Load(reloaded, 1e-7)
    ray.Perform(gp_Lin(gp_Pnt(x, y, -10), gp_Dir(0, 0, 1)), 0, 12)
    z = sorted(ray.Pnt(i).Z() for i in range(1, ray.NbPnt() + 1))
    assert len(z) == 2 and abs(z[0] + 7) < 1e-6 and abs(z[1] + 6) < 1e-6

mesher = BRepMesh_IncrementalMesh(modified, .05, False, .2, False)
assert mesher.IsDone()
stl = StlAPI_Writer()
stl.ASCIIMode = False
assert stl.Write(modified, str(OUT / 'main_base_extra_holes.stl'))
report = dict(source='step/base_lids_handle.step', shift_mm=[-20, 0, 0],
              original_centers_xy_mm=original_centers, new_centers_xy_mm=new_centers,
              bore_diameter_mm=6.7, blind_depth_mm=6, entrance_chamfer_mm=.5,
              entrance_diameter_mm=7.7, remaining_floor_mm=1,
              removed_volume_mm3=cut_volume, whole_solid_volume_difference_mm3=removed,
              expected_removed_volume_mm3=expected_removed,
              source_roundtrip_volume_drift_mm3=baseline_drift,
              revised_roundtrip_volume_drift_mm3=roundtrip_drift,
              valid_solid=True, solid_count=1, step_roundtrip_valid=True,
              original_and_new_hole_floor_checks_passed=True)
(OUT / 'validation.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2))
