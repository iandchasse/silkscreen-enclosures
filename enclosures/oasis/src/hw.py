"""The Silkscreen board in the board frame (see params.py), from the 4.26 cases' frozen copy of Ian's 2026-09-21
revision: hardware/board/board.step, cached per reference designator in hardware/board/cache (the 4.26's hw.py).

Components sit on the rear (-Z) side. J7 (microSD) has only a VRML model, so it is a box here, as in the 4.26.
"""
import json
from functools import lru_cache
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
HW = ROOT / 'hardware' / 'board'
CACHE = HW / 'cache'

PCB_T = 1.6
WRL_ONLY = {'J7': [(12.34, 28.49, 63.44, 78.64, -2.05, 0.0)]}
BOTTOM_SWITCHES = ['SW9', 'SW8', 'SW3', 'SW2']
LEFT_SWITCHES = ['SW5', 'SW7']
RIGHT_SWITCHES = ['SW1', 'SW4', 'SW10']
RESET = 'SW11'


def footprints():
    return {f['ref']: f for f in json.loads((HW / 'footprints.json').read_text())['footprints']}


def outline():
    return json.loads((HW / 'outline.json').read_text())


def mechanical():
    return json.loads((HW / 'mechanical.json').read_text())


@lru_cache(maxsize=1)
def solids():
    """{ref: cq.Shape} of every part on the board, from the brep cache (built from board.step when missing or older)."""
    index = CACHE / 'index.json'
    if not index.exists() or index.stat().st_mtime < (HW / 'board.step').stat().st_mtime:
        CACHE.mkdir(exist_ok=True)
        comps = _read_step()
        for ref, sols in comps.items():
            cq.Compound.makeCompound(sols).exportBrep(str(CACHE / f'{ref}.brep'))
        index.write_text(json.dumps(sorted(comps)))
    out = {ref: cq.Shape.importBrep(str(CACHE / f'{ref}.brep')) for ref in json.loads(index.read_text())}
    for ref, boxes in WRL_ONLY.items():
        if ref not in out:
            out[ref] = cq.Compound.makeCompound([cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, cq.Vector(x0, y0, z0))
                                                 for x0, x1, y0, y1, z0, z1 in boxes])
    return out


def _read_step():
    """{ref: [cq.Solid]} for every component, plus 'PCB' for the board body (the 4.26's hw._read_step)."""
    from OCP.STEPCAFControl import STEPCAFControl_Reader
    from OCP.TDocStd import TDocStd_Document
    from OCP.TCollection import TCollection_ExtendedString
    from OCP.XCAFDoc import XCAFDoc_DocumentTool
    from OCP.TDF import TDF_LabelSequence, TDF_Label
    from OCP.TDataStd import TDataStd_Name
    from OCP.TopLoc import TopLoc_Location
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SOLID

    doc = TDocStd_Document(TCollection_ExtendedString('XmlOcaf'))
    rd = STEPCAFControl_Reader()
    rd.SetNameMode(True)
    rd.ReadFile(str(HW / 'board.step'))
    rd.Transfer(doc)
    st = XCAFDoc_DocumentTool.ShapeTool_s(doc.Main())

    def name_of(label):
        n = TDataStd_Name()
        return n.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(), n) else ''

    out = {}

    def walk(label, loc, owner):
        nm = name_of(label)
        if st.IsReference_s(label):
            ref = TDF_Label()
            st.GetReferredShape_s(label, ref)
            inst = nm if nm and not nm.startswith('=>') else name_of(ref)
            walk(ref, loc.Multiplied(st.GetLocation_s(label)), owner or inst)
            return
        if st.IsAssembly_s(label):
            kids = TDF_LabelSequence()
            st.GetComponents_s(label, kids)
            for i in range(1, kids.Length() + 1):
                walk(kids.Value(i), loc, owner)
            return
        shp = st.GetShape_s(label).Moved(loc)
        exp = TopExp_Explorer(shp, TopAbs_SOLID)
        while exp.More():
            key = 'PCB' if (not owner or owner.endswith('_PCB')) else ''.join(c for c in owner if c.isalnum() or c in '-_')
            out.setdefault(key, []).append(cq.Solid(exp.Current()))
            exp.Next()

    free = TDF_LabelSequence()
    st.GetFreeShapes(free)
    for i in range(1, free.Length() + 1):
        walk(free.Value(i), TopLoc_Location(), None)
    return out


def bounds(ref):
    b = solids()[ref].BoundingBox()
    return (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


def switch(ref):
    """Plunger face (x, y, z), outward axis and nub / body boxes, as the 4.26's mechanical.json has them."""
    return mechanical()['switches'][ref]


def hole(ref):
    return tuple(footprints()[ref]['cad'])


def all_hardware(skip=()):
    return cq.Compound.makeCompound([v for k, v in solids().items() if k not in skip])
