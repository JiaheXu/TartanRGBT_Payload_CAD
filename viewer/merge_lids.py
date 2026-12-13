"""Fuse the original lids at their existing assembly positions."""
import json
from pathlib import Path
import numpy as np
import trimesh
from scipy.spatial import cKDTree

from OCP.Bnd import Bnd_Box
from OCP.BRep import BRep_Tool
from OCP.BRepAlgoAPI import BRepAlgoAPI_Fuse
from OCP.BRepBndLib import BRepBndLib
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_VERTEX
from OCP.TopExp import TopExp_Explorer
from OCP.TopTools import TopTools_ListOfShape
from OCP.TopoDS import TopoDS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'modified/merged_lid'
OUT.mkdir(parents=True, exist_ok=True)


def read_step(path):
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(path)) == IFSelect_RetDone
    reader.TransferRoots()
    return reader.OneShape()


def solids(shape):
    result = []
    explorer = TopExp_Explorer(shape, TopAbs_SOLID)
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
    error = BRepGProp.VolumePropertiesGK_s(shape, props, Eps=1e-8, IsUseSpan=True)
    assert error >= 0
    return props.Mass()


def vertices(shape):
    points = []
    explorer = TopExp_Explorer(shape, TopAbs_VERTEX)
    while explorer.More():
        points.append(BRep_Tool.Pnt_s(TopoDS.Vertex_s(explorer.Current())).Coord())
        explorer.Next()
    return np.unique(points, axis=0)


parts = solids(read_step(ROOT / 'step/base_lids_handle.step'))
left, = [part for part in parts if bounds(part)[1] < -50]
right, = [part for part in parts if bounds(part)[4] > 250]
assert BRepCheck_Analyzer(left).IsValid() and BRepCheck_Analyzer(right).IsValid()
print('Fusing the two original lids without moving either part...', flush=True)
operation = BRepAlgoAPI_Fuse()
arguments, tools = TopTools_ListOfShape(), TopTools_ListOfShape()
arguments.Append(left)
tools.Append(right)
operation.SetArguments(arguments)
operation.SetTools(tools)
operation.SetNonDestructive(True)
operation.Build()
assert operation.IsDone(), 'Lid union failed'
merged = operation.Shape()
merged_solids = solids(merged)
print('Union solid count:', len(merged_solids), flush=True)
assert len(merged_solids) == 1, 'The lids do not form one connected solid'
merged = merged_solids[0]
assert BRepCheck_Analyzer(merged).IsValid(), 'Merged lid failed CAD validation'
left_bounds, right_bounds, merged_bounds = bounds(left), bounds(right), bounds(merged)
expected_bounds = [min(a, b) if i < 3 else max(a, b)
                   for i, (a, b) in enumerate(zip(left_bounds, right_bounds))]
assert all(abs(a - b) < 1e-5 for a, b in zip(expected_bounds, merged_bounds))
left_volume, right_volume, merged_volume = volume(left), volume(right), volume(merged)
# Trimmed-surface volume integrals shift slightly after Boolean reparameterization.
assert max(left_volume, right_volume) < merged_volume <= (left_volume + right_volume) * 1.00002
print('CAD volumes:', left_volume, right_volume, merged_volume, flush=True)

path = OUT / 'merged_lid.step'
writer = STEPControl_Writer()
assert writer.Transfer(merged, STEPControl_AsIs) == IFSelect_RetDone
assert writer.Write(str(path)) == IFSelect_RetDone
reloaded = read_step(path)
assert len(solids(reloaded)) == 1 and BRepCheck_Analyzer(reloaded).IsValid()
assert all(abs(a - b) < 1e-5 for a, b in zip(bounds(reloaded), merged_bounds))
roundtrip_volume = volume(reloaded)
before, after = vertices(merged), vertices(reloaded)
vertex_error = max(cKDTree(before).query(after)[0].max(), cKDTree(after).query(before)[0].max())
assert vertex_error < 1e-5, 'STEP round trip moved CAD vertices'
# A coarse integral check supplements direct vertex, bounds and validity checks.
assert abs(roundtrip_volume - merged_volume) < merged_volume * 1e-4, (roundtrip_volume, merged_volume)

BRepTools.Clean_s(merged)
mesher = BRepMesh_IncrementalMesh(merged, .1, False, .3, False)
assert mesher.IsDone()
writer = StlAPI_Writer()
writer.ASCIIMode = False
assert writer.Write(merged, str(OUT / 'merged_lid.stl'))
mesh = trimesh.load_mesh(OUT / 'merged_lid.stl')
face_count, mesh_volume = len(mesh.faces), mesh.volume
# One source face collapses to a zero-area triangle in the STL tessellation.
mesh.update_faces(mesh.nondegenerate_faces(height=1e-8))
mesh.update_faces(mesh.unique_faces())
mesh.remove_unreferenced_vertices()
assert face_count - len(mesh.faces) <= 1 and abs(mesh.volume - mesh_volume) < 1e-6
assert mesh.is_watertight and mesh.is_winding_consistent and mesh.body_count == 1
mesh.export(OUT / 'merged_lid.stl')
report = dict(source='step/base_lids_handle.step', operation='Boolean union',
              original_assembly_positions_preserved=True, added_bridges=False,
              input_solid_count=2, output_solid_count=1, cad_valid=True,
              step_roundtrip_valid=True, bounds_mm=merged_bounds,
              left_volume_mm3=left_volume, right_volume_mm3=right_volume,
              merged_volume_mm3=merged_volume, step_roundtrip_volume_mm3=roundtrip_volume)
report['step_roundtrip_max_vertex_error_mm'] = float(vertex_error)
report.update(stl_watertight=True, stl_winding_consistent=True, stl_body_count=1,
              stl_triangles=len(mesh.faces), zero_area_faces_removed=face_count - len(mesh.faces))
(OUT / 'validation.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps(report, indent=2), flush=True)
