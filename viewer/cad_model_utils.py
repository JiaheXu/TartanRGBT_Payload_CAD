"""Shared CAD read, boolean, validation and export helpers; import has no file writes."""
from pathlib import Path
import json, shutil
import numpy as np, trimesh
from OCP.BRep import BRep_Builder
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common, BRepAlgoAPI_Cut, BRepAlgoAPI_Fuse
from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.BRepGProp import BRepGProp
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder, BRepPrimAPI_MakeCone
from OCP.BRepTools import BRepTools
from OCP.GProp import GProp_GProps
from OCP.IFSelect import IFSelect_RetDone
from OCP.STEPControl import STEPControl_Reader, STEPControl_Writer, STEPControl_AsIs
from OCP.StlAPI import StlAPI_Writer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_IN, TopAbs_OUT
from OCP.TopExp import TopExp_Explorer
from OCP.TopoDS import TopoDS_Compound
from OCP.gp import gp_Pnt, gp_Vec, gp_Ax2, gp_Dir, gp_Trsf

def solids(s):
    e = TopExp_Explorer(s, TopAbs_SOLID)
    result = []
    while e.More():
        result.append(e.Current())
        e.Next()
    return result

def one(s):
    ss = solids(s)
    assert len(ss) == 1, f'{len(ss)} solids'
    assert BRepCheck_Analyzer(s).IsValid()
    return ss[0]

def read(p):
    r = STEPControl_Reader()
    assert r.ReadFile(str(p)) == IFSelect_RetDone
    r.TransferRoots()
    return r.OneShape()

def op(cls, a, b):
    q = cls(a, b)
    assert q.IsDone()
    q.SimplifyResult(True, True)
    return q.Shape()

def volume(s):
    p = GProp_GProps()
    # Standard surface integration avoids pathological adaptive convergence on
    # the original slot's tiny trimmed spline patches after rotation.
    BRepGProp.VolumeProperties_s(s, p, True)
    return p.Mass()

def overlap(a, b):
    return max(0, volume(op(BRepAlgoAPI_Common, a, b)))

def box(x0, y0, z0, x1, y1, z1):
    return BRepPrimAPI_MakeBox(gp_Pnt(x0, y0, z0), x1 - x0, y1 - y0, z1 - z0).Shape()

def cyl(x, y, z0, z1, r):
    return BRepPrimAPI_MakeCylinder(gp_Ax2(gp_Pnt(x, y, z0), gp_Dir(0, 0, 1)), r, z1 - z0).Shape()

def cone(x, y, z, r0, r1, h):
    return BRepPrimAPI_MakeCone(gp_Ax2(gp_Pnt(x, y, z), gp_Dir(0, 0, 1)), r0, r1, h).Shape()

def compound(parts):
    b = BRep_Builder()
    s = TopoDS_Compound()
    b.MakeCompound(s)
    for part in parts:
        b.Add(s, part)
    return s

def move(s, y=0, z=0, mirror=False):
    if mirror:
        t = gp_Trsf()
        t.SetMirror(gp_Ax2(gp_Pnt(87, 0, 0), gp_Dir(1, 0, 0)))
        s = BRepBuilderAPI_Transform(s, t, True).Shape()
    t = gp_Trsf()
    t.SetTranslation(gp_Vec(0, y, z))
    return BRepBuilderAPI_Transform(s, t, True).Shape()

def state(s, p):
    c = BRepClass3d_SolidClassifier(s)
    c.Perform(gp_Pnt(*p), 1e-07)
    return c.State()

def write_step(s, path):
    w = STEPControl_Writer()
    assert w.Transfer(s, STEPControl_AsIs) == IFSelect_RetDone
    assert w.Write(str(path)) == IFSelect_RetDone

def save(s, name, out):
    one(s)
    write_step(s, out / (name + '.step'))
    # Mesh the reloaded STEP to discard transient boolean triangulations.
    s = one(read(out / (name + '.step')))
    BRepTools.Clean_s(s)
    mesher = BRepMesh_IncrementalMesh(s, 0.1, False, 0.3, False)
    assert mesher.IsDone()
    w = StlAPI_Writer()
    w.ASCIIMode = False
    assert w.Write(s, str(out / (name + '.stl')))
    m = trimesh.load(out / (name + '.stl'), force='mesh')
    m.update_faces(m.nondegenerate_faces(height=1e-08))
    m.update_faces(m.unique_faces())
    m.remove_unreferenced_vertices()
    assert m.is_watertight and m.is_winding_consistent and (m.body_count == 1), (name, m.is_watertight, m.body_count)
    m.export(out / (name + '.stl'))
    print('Saved', name, flush=True)
    return dict(name=name, valid_step_solid=True, step_roundtrip_valid=True, watertight=True, bounds_mm=m.bounds.tolist())
