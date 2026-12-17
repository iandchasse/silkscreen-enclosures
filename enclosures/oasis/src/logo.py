"""Silkscreen branding (v4, Ian 2026-12-11: "add branding similar to the 4.26"/3.68" design, and do the same thing with
multi-filament printing setups"): the wordmark and the book icon, engraved into the T cover's spine, and the inlay
bodies that fill the engravings for a second colour.

The SVG reader, the thin-feature filter, `min_stroke` and the inlay rule are the 4.26's (enclosures/case-426/src/logo.py,
copied: that module reads the 4.26's params). The marks are the 4.26's back marks: the wordmark with its 0.12 weight, the
icon with its 0.7 min_stroke (so their two-colour bodies slice whole on a classic-wall profile), 0.4 deep (two layers).
New here: `axes='spine'` lays a mark along the spine. Seen from the back (-Z) in the right hand's portrait hold (the
grip on the left from behind), right is board +Y and up is board +X, so the mark's (right, up) maps to board (y, x): a
reflection in the board's plan, which is what a face seen from behind needs.
"""
import math
import re

import cadquery as cq
import numpy as np
import shapely.affinity as sa
import shapely.geometry as sg
import shapely.ops as so

import hw
import params as P

NUM = re.compile(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')
WHITE = ('#fff', '#ffffff', 'white')


def _tf(s):
    """SVG transform attribute -> 3x3 matrix."""
    m = np.eye(3)
    for name, args in re.findall(r'(\w+)\s*\(([^)]*)\)', s or ''):
        a = [float(x) for x in NUM.findall(args)]
        if name == 'translate':
            t = np.array([[1, 0, a[0]], [0, 1, a[1] if len(a) > 1 else 0], [0, 0, 1]])
        elif name == 'scale':
            t = np.diag([a[0], a[1] if len(a) > 1 else a[0], 1])
        elif name == 'matrix':
            t = np.array([[a[0], a[2], a[4]], [a[1], a[3], a[5]], [0, 0, 1]])
        elif name == 'rotate':
            c, s = math.cos(math.radians(a[0])), math.sin(math.radians(a[0]))
            t = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
            if len(a) == 3:
                t = np.array([[1, 0, a[1]], [0, 1, a[2]], [0, 0, 1]]) @ t @ np.array([[1, 0, -a[1]], [0, 1, -a[2]], [0, 0, 1]])
        else:
            continue
        m = m @ t
    return m


def _flatten(d, seg=14):
    """Path data -> list of closed point lists (SVG units)."""
    toks = re.findall(r'[MmLlHhVvCcSsQqTtZzAa]|' + NUM.pattern, d)
    subs, cur, start = [], [], (0.0, 0.0)
    x = y = 0.0
    cmd, i, last_c = None, 0, None

    def take(n):
        nonlocal i
        vals = [float(v) for v in toks[i:i + n]]
        i += n
        return vals

    def bez(p0, p1, p2, p3):
        for k in range(1, seg + 1):
            t = k / seg
            mt = 1 - t
            cur.append((mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0],
                        mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]))

    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]
            i += 1
            if cmd in 'Zz':
                if cur:
                    subs.append(cur)
                cur, (x, y), last_c = [], start, None
                continue
        rel = cmd.islower()
        c = cmd.upper()
        if c == 'M':
            px, py = take(2)
            x, y = (x + px, y + py) if rel else (px, py)
            if cur:
                subs.append(cur)
            cur, start = [(x, y)], (x, y)
            cmd = 'l' if rel else 'L'
            last_c = None
        elif c == 'L':
            px, py = take(2)
            x, y = (x + px, y + py) if rel else (px, py)
            cur.append((x, y)); last_c = None
        elif c == 'H':
            (px,) = take(1)
            x = x + px if rel else px
            cur.append((x, y)); last_c = None
        elif c == 'V':
            (py,) = take(1)
            y = y + py if rel else py
            cur.append((x, y)); last_c = None
        elif c in 'CS':
            if c == 'C':
                a = take(6)
                p1 = (x + a[0], y + a[1]) if rel else (a[0], a[1])
                p2 = (x + a[2], y + a[3]) if rel else (a[2], a[3])
                p3 = (x + a[4], y + a[5]) if rel else (a[4], a[5])
            else:
                a = take(4)
                p1 = (2 * x - last_c[0], 2 * y - last_c[1]) if last_c else (x, y)
                p2 = (x + a[0], y + a[1]) if rel else (a[0], a[1])
                p3 = (x + a[2], y + a[3]) if rel else (a[2], a[3])
            bez((x, y), p1, p2, p3)
            last_c, (x, y) = p2, p3
        elif c in 'QT':
            if c == 'Q':
                a = take(4)
                q = (x + a[0], y + a[1]) if rel else (a[0], a[1])
                p3 = (x + a[2], y + a[3]) if rel else (a[2], a[3])
            else:
                a = take(2)
                q = (2 * x - last_c[0], 2 * y - last_c[1]) if last_c else (x, y)
                p3 = (x + a[0], y + a[1]) if rel else (a[0], a[1])
            bez((x, y), (x + 2 / 3 * (q[0] - x), y + 2 / 3 * (q[1] - y)),
                (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1])), p3)
            last_c, (x, y) = q, p3
        elif c == 'A':
            a = take(7)                          # arcs: a straight chord is enough for these marks
            x, y = (x + a[5], y + a[6]) if rel else (a[5], a[6])
            cur.append((x, y)); last_c = None
        else:
            raise ValueError('unsupported path command ' + cmd)
    if cur:
        subs.append(cur)
    return [s for s in subs if len(s) >= 3]


def outline(path, painter=False):
    """A mark as a shapely geometry in SVG units (y down), and the viewBox. painter=True composites the shapes in document
    order (black adds, white cuts away) instead of unioning them."""
    src = (hw.ROOT / path).read_text(encoding='utf-8')
    vb = [float(v) for v in NUM.findall(re.search(r'viewBox="([^"]+)"', src).group(1))]
    shapes, ink = [], None
    stack = [(np.eye(3), '#000')]
    for m in re.finditer(r'<(/?)(g|path|circle|rect)\b([^>]*?)(/?)>', src):
        closing, tag, attrs, selfclose = m.groups()
        fa = re.search(r'\bfill="([^"]+)"', attrs)
        if tag == 'g':
            if closing:
                stack.pop()
            elif not selfclose:
                t = re.search(r'transform="([^"]+)"', attrs)
                stack.append((stack[-1][0] @ _tf(t.group(1) if t else ''), fa.group(1) if fa else stack[-1][1]))
            continue
        tm = stack[-1][0] @ _tf((re.search(r'transform="([^"]+)"', attrs) or [None, ''])[1])
        fill = (fa.group(1) if fa else stack[-1][1]).lower()
        if tag == 'circle':
            cx, cy, r = (float(re.search(fr'\b{k}="([^"]+)"', attrs).group(1)) for k in ('cx', 'cy', 'r'))
            rings = [[(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 64, endpoint=False)]]
        elif tag == 'rect':
            x, y, w, h = (float(re.search(fr'\b{k}="([^"]+)"', attrs).group(1)) for k in ('x', 'y', 'width', 'height'))
            rings = [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]
        else:
            rings = _flatten(re.search(r'\bd="([^"]+)"', attrs).group(1))
        geom = None
        for ring in rings:
            pts = np.array(ring)
            pts = (tm @ np.column_stack([pts, np.ones(len(pts))]).T).T[:, :2]
            p = sg.Polygon(pts).buffer(0)
            if p.is_empty:
                continue
            geom = p if geom is None else geom.symmetric_difference(p)
        if geom is None or geom.is_empty:
            continue
        if not painter:
            shapes.append(geom)
        elif fill in WHITE:
            ink = ink.difference(geom) if ink is not None else None
        elif fill != 'none':
            ink = geom if ink is None else ink.union(geom)
    return (ink if painter else so.unary_union(shapes)), vb


def min_stroke(g, w, grow=0.15):
    """The 4.26's (logo.min_stroke there): strokes of g narrower than w widened toward w, each edge by at most grow, the
    rest untouched."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as ndi
    import contourpy
    px, r, m = 0.01, w / 2, grow + 0.1
    x0, y0, x1, y1 = g.bounds
    x0, y0 = x0 - m, y0 - m
    nx, ny = int((x1 - x0 + m) / px) + 1, int((y1 - y0 + m) / px) + 1
    im = Image.new('1', (nx, ny), 0)
    dr = ImageDraw.Draw(im)
    for p in getattr(g, 'geoms', [g]):
        dr.polygon([((x - x0) / px, (y - y0) / px) for x, y in p.exterior.coords], fill=1)
        for h in p.interiors:
            dr.polygon([((x - x0) / px, (y - y0) / px) for x, y in h.coords], fill=0)
    ink = np.array(im, dtype=bool)
    d = ndi.distance_transform_edt(ink) * px
    h = np.full(d.shape, r - grow)
    for lv in np.arange(r - grow + px, r + px / 2, px):
        h[ndi.distance_transform_edt(d < lv) * px <= r] = lv
    amt = np.clip(r - h, 0.0, grow)
    t, idx = ndi.distance_transform_edt(~ink, return_indices=True)
    paint = ink | ((t > 0) & (t * px <= amt[idx[0], idx[1]]))
    pts, offs = contourpy.contour_generator(z=np.pad(paint.astype(float), 1),
                                            fill_type=contourpy.FillType.OuterOffset).filled(0.5, 1.5)
    add = []
    for q, o in zip(pts, offs):
        rings = [(q[o[i]:o[i + 1]] - 1) * px + (x0, y0) for i in range(len(o) - 1)]
        add.append(sg.Polygon(rings[0], rings[1:]).buffer(0))
    return so.unary_union([g, *add])


def placed(cfg):
    """A mark in the board's XY (mm), sized (`width` along its reading direction) and centred on (x, y), its thin features
    filtered as the 4.26's. axes 'spine': the mark's right runs board +Y and its up board +X (seen from the back)."""
    g, vb = outline(cfg['svg'], painter=cfg.get('painter', False))
    if cfg.get('part') == 'wordmark':
        g = so.unary_union([p for p in getattr(g, 'geoms', [g]) if p.bounds[2] < 2990])
    s = cfg['width'] / (g.bounds[2] - g.bounds[0])
    g = sa.scale(g, xfact=s, yfact=-s, origin=(0, 0))                 # SVG y runs down: now (right, up)
    if cfg.get('axes') == 'spine':
        g = sa.affine_transform(g, [0, 1, 1, 0, 0, 0])               # (right, up) -> (board y, board x)
    minx, miny, maxx, maxy = g.bounds
    g = sa.translate(g, cfg['x'] - (minx + maxx) / 2, cfg['y'] - (miny + maxy) / 2)
    r = cfg['min_feature'] / 2
    if cfg.get('bold'):
        g = g.buffer(cfg['bold'], join_style=1)
    g = g.buffer(-r, join_style=2).buffer(r, join_style=2).buffer(0)
    if cfg.get('bold'):
        g = g.buffer(r, join_style=1).buffer(-r, join_style=1).buffer(0)
    if cfg.get('weight'):
        g = g.buffer(cfg['weight'], join_style=1).buffer(0)
    if cfg.get('min_stroke'):
        g = min_stroke(g, cfg['min_stroke'])
    return g.simplify(0.01)


def prism(g, z0, z1):
    """A prism of a shapely geometry between z0 and z1 (CadQuery)."""
    faces = []
    for p in getattr(g, 'geoms', [g]):
        if p.area < 0.02:
            continue
        outer = cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in p.exterior.coords[:-1]], close=True)
        inner = [cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in r.coords[:-1]], close=True) for r in p.interiors]
        faces.append(cq.Face.makeFromWires(outer, inner))
    return cq.Workplane(obj=cq.Compound.makeCompound([cq.Solid.extrudeLinear(f, cq.Vector(0, 0, z1 - z0)) for f in faces]))


def marks():
    """{name: cfg} of the T cover's marks, laid along the spine's centre line as the brand's lockup (the wordmark, then
    the icon on its right, seen from behind)."""
    import shape
    x0, _, _, x1 = shape.band_x()
    xc = (x0 + x1) / 2 + P.LOGO_SHIFT[0]
    yc = (P.HUMP_Y + P.OUT_Y1) / 2 + P.LOGO_SHIFT[1]
    span = P.LOGO_WORDMARK['width'] + P.LOGO_GAP + P.LOGO_ICON['width']
    return {'wordmark': dict(P.LOGO_WORDMARK, x=xc, y=yc - span / 2 + P.LOGO_WORDMARK['width'] / 2),
            'icon': dict(P.LOGO_ICON, x=xc, y=yc + span / 2 - P.LOGO_ICON['width'] / 2)}


_PLACED = {}


def placed_marks():
    """{name: shapely geometry} of marks(), cached (min_stroke rasterises at 0.01 mm)."""
    if not _PLACED:
        for name, cfg in marks().items():
            _PLACED[name] = placed(cfg)
    return _PLACED


def cutters():
    """The engravings' cutters in the T cover's back face (from outside it to its floor, whole layers)."""
    return [prism(g, P.Z_BACK - 0.2, P.Z_BACK + marks()[name]['depth']) for name, g in placed_marks().items()]


def inlays():
    """{name: Workplane}: the bodies that fill the engravings exactly, from the back face to the floor (whole layers, so
    the second colour is whole layers too)."""
    out = {}
    for name, g in placed_marks().items():
        cfg = marks()[name]
        assert abs(cfg['depth'] / P.LAYER - round(cfg['depth'] / P.LAYER)) < 1e-9, ('inlay depth not whole layers', cfg)
        out[name] = prism(g, P.Z_BACK, P.Z_BACK + cfg['depth'])
    return out


if __name__ == '__main__':
    for name, g in placed_marks().items():
        print(P.SIZE, name, 'polygons', len(getattr(g, 'geoms', [g])), 'bounds', [round(v, 2) for v in g.bounds],
              'area', round(g.area, 1))
