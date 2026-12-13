"""Save the revised base and lid in their original shared CAD frame."""
import json
import sys
from pathlib import Path
from OCP.BRep import BRep_Builder
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.TopAbs import TopAbs_SOLID
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Compound

ROOT = Path(__file__).resolve().parent.parent
if len(sys.argv) not in (1, 3):
    raise SystemExit('Usage: save_base_lid_assembly.py [lid.step output_directory]')
OUT = ROOT / (sys.argv[2] if len(sys.argv) == 3 else 'modified/base_lid_assembly')
OUT.mkdir(parents=True, exist_ok=True)
sources = ['modified/main_base_extra_holes/main_base_extra_holes.step',
           sys.argv[1] if len(sys.argv) == 3 else 'modified/merged_lid/merged_lid.step']


def read_solids(path):
    reader = STEPControl_Reader()
    assert reader.ReadFile(str(path)) == IFSelect_RetDone
    reader.TransferRoots()
    shape = reader.OneShape()
    explorer = TopExp_Explorer(shape, TopAbs_SOLID)
    solids = []
    while explorer.More():
        solids.append(explorer.Current())
        explorer.Next()
    assert BRepCheck_Analyzer(shape).IsValid()
    return solids


assembly = TopoDS_Compound()
builder = BRep_Builder()
builder.MakeCompound(assembly)
for source in sources:
    solid, = read_solids(ROOT / source)
    builder.Add(assembly, solid)
writer = STEPControl_Writer()
assert writer.Transfer(assembly, STEPControl_AsIs) == IFSelect_RetDone
path = OUT / 'base_lid_assembly.step'
assert writer.Write(str(path)) == IFSelect_RetDone
assert len(read_solids(path)) == 2
(OUT / 'alignment.json').write_text(json.dumps(dict(
    sources=sources, translation_mm=[0, 0, 0], rotation_degrees=[0, 0, 0],
    reference='Original base_lids_handle.step assembly frame',
    output_valid=True, output_solid_count=2, fused=False,
    interference_check_performed=False, physical_fit_tested=False), indent=2) + '\n')
print(path, flush=True)
