"""Round 7 (Ian 2026-12-13: "The corners of the midframe that snap to the front plate are too thin/small and don't print
right"): the thin-wall scan. Each printed part is cut on the mid-plane of every layer it prints in (its own layer grid,
from its bed: the parts that print turned over have their bed at their highest board z, the T cover at its lowest), and
each section is opened by a disc of radius r (shapely: buffer(-r).buffer(r)). What the opening removes, past the
rounding of convex corners (pieces under MIN_AREA), is material narrower than 2 r: a wall the slicer lays as one line or
drops. Each piece is reported with its board x, y, the print height it sits at, and its width (twice the largest circle
inside it); pieces on consecutive layers within 1.5 mm are one feature.

    thin.scan(stl, bed)      -> [feature]  (bed: 'max' or 'min', the board z the part's print stands on)
    thin.run(out_dir)        -> {part: [feature]}, and thin.json
    thin.near(features, x, y, r, z_max=None) -> the features within r of (x, y), up to a print height

checks.thin_walls gates the zones round 7 fixed (the seam's corners, the far posts); everything else is listed for the
record (most of it is by design: a chamfer's edge, a slit's lip, a lead-in).
"""
import json
import math
from pathlib import Path

import numpy as np
import shapely.geometry as sg
import shapely.ops as so
import trimesh

import params as P

R_OPEN = 0.4             # features under 0.8 mm (two 0.4 lines)
MIN_AREA = 0.10          # mm2: a 90-degree corner's rounding is 0.034, a 0.5 x 0.3 sliver 0.15
BEDS = {'tub': 'max', 'tub-ls': 'max', 'back': 'max', 'midplate': 'max', 'grip': 'max', 'cover': 'min'}


def _bed(name):
    return 'max' if name.startswith('keycap-') else BEDS[name]


def _polys(mesh, z):
    """The filled section at board z (each closed loop's even-odd XOR, as slice._section_poly: no rtree)."""
    s = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None:
        return None
    flat, _ = s.to_2D(to_2D=np.eye(4), check=False)
    xor = None
    for q in flat.polygons_closed:
        if q is None:
            continue
        q = q if q.is_valid else q.buffer(0)
        xor = q if xor is None else xor.symmetric_difference(q)
    return xor


def scan(stl, bed, r=R_OPEN, layers=None):
    mesh = trimesh.load(str(stl), force='mesh')
    z0, z1 = mesh.bounds[0][2], mesh.bounds[1][2]
    h = z1 - z0
    n = int(math.floor(h / P.LAYER + 1e-6)) if layers is None else layers
    raw = []
    for k in range(n):
        zp = (k + 0.5) * P.LAYER
        z = z1 - zp if bed == 'max' else z0 + zp
        g = _polys(mesh, z)
        if g is None:
            continue
        opened = g.buffer(-r, join_style=1).buffer(r, join_style=1)
        rest = g.difference(opened)
        for piece in getattr(rest, 'geoms', [rest]):
            if piece.is_empty or piece.area < MIN_AREA:
                continue
            c = so.polylabel(piece, tolerance=0.005) if piece.geom_type == 'Polygon' else piece.centroid
            w = 2 * piece.boundary.distance(c) if piece.geom_type == 'Polygon' else None
            raw.append(dict(z_print=round(zp, 2), x=round(piece.centroid.x, 2), y=round(piece.centroid.y, 2),
                            area=round(piece.area, 3), width=None if w is None else round(w, 3),
                            span=round(max(piece.bounds[2] - piece.bounds[0], piece.bounds[3] - piece.bounds[1]), 2)))
    feats = []
    for p in raw:
        for f in feats:
            if math.hypot(f['x'] - p['x'], f['y'] - p['y']) < 1.5 and p['z_print'] - f['z_print'][1] <= P.LAYER + 1e-6:
                f['z_print'][1] = p['z_print']
                f['layers'] += 1
                f['width'] = min(f['width'], p['width']) if None not in (f['width'], p['width']) else f['width'] or p['width']
                f['area'] = max(f['area'], p['area'])
                f['span'] = max(f['span'], p['span'])
                break
        else:
            feats.append(dict(x=p['x'], y=p['y'], z_print=[p['z_print'], p['z_print']], layers=1, width=p['width'],
                              area=p['area'], span=p['span']))
    return feats


def near(feats, x, y, r, z_max=None):
    return [f for f in feats if math.hypot(f['x'] - x, f['y'] - y) <= r and (z_max is None or f['z_print'][0] <= z_max)]


def corners():
    """The device's four plan corners: the centres of their CORNER_R rounds."""
    R = P.CORNER_R
    return {'chin_left': (P.OUT_X0 + R, P.OUT_Y0 + R), 'chin_right': (P.OUT_X1 - R, P.OUT_Y0 + R),
            'far_left': (P.OUT_X0 + R, P.OUT_Y1 - R), 'far_right': (P.OUT_X1 - R, P.OUT_Y1 - R)}


def run(out_dir, parts=('back', 'tub', 'cover', 'grip', 'midplate')):
    out_dir = Path(out_dir)
    res = {}
    for name in parts:
        f = out_dir / 'stl' / f'{name}.stl'
        if f.exists():
            res[name] = scan(f, _bed(name))
    (out_dir / 'thin.json').write_text(json.dumps(res, indent=1))
    return res


if __name__ == '__main__':
    import sys
    out = Path(__file__).resolve().parents[1] / 'out' / P.SIZE
    names = sys.argv[1:] or ['back', 'tub', 'cover', 'grip']
    r = run(out, names)
    for k, v in r.items():
        print(k, len(v), 'thin features')
        for f in sorted(v, key=lambda q: (q['width'] or 0)):
            print('   ', f)
