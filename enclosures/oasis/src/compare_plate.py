"""Ian's plate against the new tub, face to face: both sectioned through the skin (plate frame z 0.55, the middle of his
1.1 skin) and compared as 2D outlines. Every difference should be one this project made on purpose (README, "What
changed from the plates"): writes out/<size>/plate_compare.json and plate_compare.png (his outline in black, ours red).
"""
import json
from pathlib import Path

import cadquery as cq
import shapely.geometry as sg
from shapely.ops import unary_union
import trimesh

import params as P

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / P.SIZE


def section(shape, z):
    """Plan section (shapely, holes kept) of a CadQuery shape or a trimesh mesh at height z."""
    if isinstance(shape, trimesh.Trimesh):
        m = shape
    else:
        s = shape.val() if hasattr(shape, 'val') else shape
        vs, ts = s.tessellate(0.01, 0.1)
        m = trimesh.Trimesh([(v.x, v.y, v.z) for v in vs], ts, process=True)
    sec = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    g = sg.Polygon()
    for loop in sec.discrete:
        if len(loop) >= 3:
            g = g.symmetric_difference(sg.Polygon(loop[:, :2]).buffer(0))
    return g


def holes(g):
    out = []
    for p in getattr(g, 'geoms', [g]):
        out += [sg.Polygon(r) for r in p.interiors]
    return out


def run():
    ian = cq.importers.importStep(str(ROOT / P.PLATE['step']))
    gi = section(ian, 0.55)
    tub = trimesh.load(str(OUT / 'stl' / 'tub.stl'))
    tub.apply_translation([P.X0B, P.Y0B, -P.LIP])                    # board -> plate frame
    go = section(tub, 0.6)                                             # the middle of our 1.2 skin
    bi, bo = gi.bounds, go.bounds
    res = {'outline_ian': [round(v, 3) for v in bi], 'outline_new': [round(v, 3) for v in bo],
           'outline_delta': [round(b - a, 3) for a, b in zip(bi, bo)]}
    hi = sorted(holes(gi), key=lambda h: -h.area)
    ho = sorted(holes(go), key=lambda h: -h.area)
    wi, wo = hi[0], ho[0]
    res['window_ian'] = [round(v, 3) for v in wi.bounds]
    res['window_new'] = [round(v, 3) for v in wo.bounds]
    res['window_size_ian'] = [round(wi.bounds[2] - wi.bounds[0], 3), round(wi.bounds[3] - wi.bounds[1], 3)]
    res['window_size_new'] = [round(wo.bounds[2] - wo.bounds[0], 3), round(wo.bounds[3] - wo.bounds[1], 3)]
    res['window_shift'] = [round((wo.bounds[0] + wo.bounds[2] - wi.bounds[0] - wi.bounds[2]) / 2, 3),
                           round((wo.bounds[1] + wo.bounds[3] - wi.bounds[1] - wi.bounds[3]) / 2, 3)]
    # the keys: compared by their slits, the U-shaped holes round the caps (the caps stay joined at the hinge), sectioned
    # through the face's layer (plate z 0.9, inside both skins)
    gi9, go9 = section(ian, 0.9), section(tub, 0.9)
    si = sorted([h for h in holes(gi9) if h.area < 200], key=lambda h: h.centroid.x)
    so = sorted([h for h in holes(go9) if h.area < 200], key=lambda h: h.centroid.x)
    res['key_slits_ian'] = [[round(v, 3) for v in h.bounds] for h in si]
    res['key_slits_new'] = [[round(v, 3) for v in h.bounds] for h in so]
    res['key_centre_shift_x'] = [round((b.bounds[0] + b.bounds[2] - a.bounds[0] - a.bounds[2]) / 2, 3) for a, b in zip(si, so)]
    res['key_root_y'] = [[round(a.bounds[3], 3), round(b.bounds[3], 3)] for a, b in zip(si, so)]
    res['key_free_end_slit_y'] = [[round(a.bounds[1], 3), round(b.bounds[1], 3)] for a, b in zip(si, so)]
    res['slit_area_ian'] = round(sum(h.area for h in si), 2)
    res['slit_area_new'] = round(sum(h.area for h in so), 2)
    (OUT / 'plate_compare.json').write_text(json.dumps(res, indent=1))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(12, 11))
    for g, c, lw in ((gi, 'k', 1.4), (go, 'r', 0.8)):
        for p in getattr(g, 'geoms', [g]):
            ax.plot(*p.exterior.xy, c, lw=lw)
            for r in p.interiors:
                ax.plot(*r.xy, c, lw=lw)
    ax.set_aspect('equal')
    ax.set_title(f'{P.SIZE}: Ian\'s top plate (black) and the new tub (red), sectioned through the skin, plate frame')
    fig.savefig(OUT / 'plate_compare.png', dpi=130, bbox_inches='tight')
    return res


if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
