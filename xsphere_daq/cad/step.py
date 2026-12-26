"""STEP and BREP in and out, with OCP: every solid of an assembly with its name and placement.

read_step(path) walks the assembly tree (XCAF), applies each instance's location and returns one
record per solid, in the file's order, in the assembly's frame (mm). The order is stable for a
given Fusion export, so the index is used as the part id (the thermal package keys parts by it).
"""
from __future__ import annotations

import re

import numpy as np


def read_step(path: str) -> list[dict]:
    from OCP.IFSelect import IFSelect_RetDone
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.TDataStd import TDataStd_Name
    from OCP.TDF import TDF_Label
    from OCP.TDocStd import TDocStd_Document
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopLoc import TopLoc_Location
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    try:
        from OCP.TDF import TDF_LabelSequence as Seq
    except ImportError:                      # OCP 7.8+: NCollection sequences live in OCP.collections
        from OCP.collections import Sequence_TDF_Label as Seq

    doc = TDocStd_Document(TCollection_ExtendedString("XmlOcaf"))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    if rd.ReadFile(path) != IFSelect_RetDone:
        raise IOError(f"cannot read {path}")
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def name(lab):
        a = TDataStd_Name()
        if lab.FindAttribute(TDataStd_Name.GetID_s(), a):
            return a.Get().ToExtString()
        return "?"

    out = []

    def walk(lab, loc, names):
        nm = name(lab)
        if st.IsReference_s(lab):
            ref = TDF_Label()
            st.GetReferredShape_s(lab, ref)
            loc = loc.Multiplied(st.GetLocation_s(lab))
            lab = ref
        names = names + [nm]
        if st.IsAssembly_s(lab):
            kids = Seq()
            st.GetComponents_s(lab, kids, False)
            for i in range(1, kids.Length() + 1):
                walk(kids.Value(i), loc, names)
            return
        shp = st.GetShape_s(lab).Moved(loc)
        ex = TopExp_Explorer(shp, TopAbs_SOLID)
        k = 0
        while ex.More():
            s = ex.Current()
            ex.Next()
            full = "/".join(names[1:]) if len(names) > 1 else names[0]
            out.append(dict(name=norm_name(full), k=k, shape=s))
            k += 1

    free = Seq()
    st.GetFreeShapes(free)
    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location(), [])
    return out


def norm_name(n: str) -> str:
    """One spelling for a part whatever the export: Fusion's older exports add '.f3d ' before the
    instance number ('qf200-tk.f3d :1'), newer ones do not ('qf200-tk:1')."""
    return re.sub(r"\.f3d :", ":", n)


def thermal_path(name: str) -> str:
    """The spelling the thermal package matches on: instance numbers dropped, spaces as '_',
    unnamed bodies ('=>[0:1:1:15]') as SOLID."""
    parts = []
    for p in name.split("/"):
        p = re.sub(r":\d+$", "", p)
        if p.startswith("=>["):
            p = "SOLID"
        parts.append(p.replace(" ", "_"))
    return "/".join(parts)


def load_brep(fn):
    from OCP.BRep import BRep_Builder
    from OCP.BRepTools import BRepTools
    from OCP.TopoDS import TopoDS_Shape
    s = TopoDS_Shape()
    BRepTools.Read_s(s, fn, BRep_Builder())
    return s


def write_brep(shape, fn):
    from OCP.BRepTools import BRepTools
    BRepTools.Write_s(shape, fn)


def props(shape) -> dict:
    """Volume (mm3), area (mm2), centroid and a tight bounding box (mm)."""
    from OCP.Bnd import Bnd_Box
    from OCP.BRepBndLib import BRepBndLib
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    g = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, g)
    c = g.CentreOfMass()
    a = GProp_GProps()
    BRepGProp.SurfaceProperties_s(shape, a)
    b = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape, b, False, False)
    return dict(vol=g.Mass(), area=a.Mass(), c=[c.X(), c.Y(), c.Z()],
                bbmin=[b.GetXMin(), b.GetYMin(), b.GetZMin()], bbmax=[b.GetXMax(), b.GetYMax(), b.GetZMax()])


def transform(shape, M):
    """Apply a 4x4 rigid transform (numpy, mm) to an OCP shape; returns a new shape."""
    from OCP.BRepBuilderAPI import BRepBuilderAPI_Transform
    from OCP.gp import gp_Trsf
    M = np.asarray(M, float)
    t = gp_Trsf()
    t.SetValues(*M[0, :4], *M[1, :4], *M[2, :4])
    return BRepBuilderAPI_Transform(shape, t, True).Shape()


def planar_faces(shape):
    """(normal outward, offset d = n.p, area) of every planar face."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.BRepGProp import BRepGProp
    from OCP.GeomAbs import GeomAbs_Plane
    from OCP.GProp import GProp_GProps
    from OCP.TopAbs import TopAbs_FACE, TopAbs_REVERSED
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    out = []
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        ex.Next()
        ad = BRepAdaptor_Surface(f)
        if ad.GetType() != GeomAbs_Plane:
            continue
        pl = ad.Plane()
        d = pl.Axis().Direction()
        n = np.array([d.X(), d.Y(), d.Z()]) * (-1 if f.Orientation() == TopAbs_REVERSED else 1)
        p = pl.Location()
        g = GProp_GProps()
        BRepGProp.SurfaceProperties_s(f, g)
        out.append((n, float(n @ np.array([p.X(), p.Y(), p.Z()])), g.Mass()))
    return out


def holes(shape, axis=2, rmin=1.0, rmax=5.0):
    """Centres (the two other coordinates) and radii of cylindrical faces along an axis."""
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    from OCP.TopAbs import TopAbs_FACE
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopoDS import TopoDS
    other = [i for i in range(3) if i != axis]
    out = set()
    ex = TopExp_Explorer(shape, TopAbs_FACE)
    while ex.More():
        f = TopoDS.Face(ex.Current())
        ex.Next()
        ad = BRepAdaptor_Surface(f)
        if ad.GetType() != GeomAbs_Cylinder:
            continue
        cy = ad.Cylinder()
        d = cy.Axis().Direction()
        if abs([d.X(), d.Y(), d.Z()][axis]) < 0.999 or not rmin <= cy.Radius() <= rmax:
            continue
        p = cy.Location()
        q = [p.X(), p.Y(), p.Z()]
        out.add((round(q[other[0]], 3), round(q[other[1]], 3), round(cy.Radius(), 3)))
    return sorted(out)
