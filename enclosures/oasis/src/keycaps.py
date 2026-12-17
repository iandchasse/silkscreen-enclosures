"""Snap-on key caps for the four front keys (v4, Ian 2026-12-11: "make additional button caps that can snap onto the tabs
to add a mm or so of height to the button while not interfering with the press. Maybe make them have back, ok, left,
right indicators on them").

  plate   KEY_CAP t (1.2) over the tab's rigid part: inset from the tab's edges (it never reaches the slit) and hinge_clr
          short of the flexure (the flexure bends free), its plan corners r; printed face down, so its face's edge is a
          45-degree `edge` chamfer and the icon is icon_d (two layers) into the face. v6 round 3: symmetric about its
          post, so it goes on either way round (the right hand's hold, and turned round the left's)
  icon    Back, OK and two arrows along the row of keys (params.KEY_ICONS; v6 round 3: Ian's up / down in place of left
          / right), strokes `stroke` wide (round 7: 1.1, two lines across; v6's 0.7 printed as one line in filament 2).
          Back and OK read
          upright for the right hand's portrait hold (KEY_ICON_FRAME) and, turned round, for the left's; an arrow points
          up or down by the way it goes on (as drawn, the upper of the two points up in either hand)
  post    v6 (Ian 2026-12-12: the legs were "way too fragile"): one solid post into the socket in the tab's rod
          (tub.socket), 0.1 a side inside it, held by four crush ribs (round 7: 0.15 into the socket's walls, only over
          its last 2.0 at the root, so it slides 2.0 in on its clearance first); nothing flexes. The
          cap sits on the tab's face (the post stops short of the socket's end)
The inlay bodies (inlay()) fill the icons' recesses: a second-colour part in the two-colour projects (plates3mf), as the
T cover's logo. Bare tabs work too: the socket's mouth shows as a 3.6 x 2.4 slot in each.
"""
import math

import cadquery as cq
import shapely.affinity as sa
import shapely.geometry as sg
import shapely.ops as so

import logo
import params as P
import tub as T
from geom import box, xz_prism

C = P.KEY_CAP


def plan(xc):
    """(x0, x1, y0, y1): the cap's plan. v6 round 3: symmetric about its post (tub.cap_axis_y), the largest that keeps
    both ends on the tab's rigid part (inset from the free end, hinge_clr short of the flexure) either way round."""
    y0, y1 = T.rigid_y()
    ya = T.cap_axis_y()
    h = min(ya - (y0 + C['inset']), (y1 - C['hinge_clr']) - ya)
    return (xc - P.KEY_HALF + C['inset'], xc + P.KEY_HALF - C['inset'], ya - h, ya + h)


def plan_pockets(xc):
    """The plan the slide cover's pockets are cut for: round 8's caps (params.SLIDE_CAPS), by plan's own steps on that
    round's hinge and nose. Round 9 shortened the caps inside it, so the slide cover stays as printed."""
    K, S, inset = P.SLIDE_CAPS, C['socket'], C['inset']
    y0, y1 = P.KEY_FREE, K['hinge'] - K['L']
    mid = ((y0 + inset) + (y1 - C['hinge_clr'])) / 2
    ya = min(mid, K['contact_y'] - P.ROD['nose'] - S['wall_y'] - S['t'] / 2)
    h = min(ya - (y0 + inset), (y1 - C['hinge_clr']) - ya)
    return (xc - P.KEY_HALF + inset, xc + P.KEY_HALF - inset, ya - h, ya + h)


def _glyph(name):
    """An icon in glyph space (u right, v up as the user reads it), at most C['icon'] tall, centred on (0, 0). v6 round 3:
    'up' / 'down' (Ian: the left / right caps' arrows along the row of keys) in place of 'left' / 'right'. Round 7 (Ian:
    "too small to print right as the infill layer for multimaterial"): strokes C['stroke'] (1.1, v6 0.7), the arrows an
    arrowhead rounded r 0.5 (no sliver at its tips) on a 1.2 stem, Back's hook leaving 1.1 of filament 1 inside it. Its
    first arrowhead (2.1 long and tall, rounded 0.5) came out a knob; now 2.7 tall, rounded 0.4, and the hook's upper
    stroke stops short (x 0.3, was -0.9) to leave it the room."""
    w = C['stroke'] / 2
    if name == 'ok':
        pts = [(-1.55, 0.1), (-0.45, -1.0), (1.65, 1.1)]
        if P.SIZE == '576':   # round 9: the 5.76's cap is 1.4 shorter: the tick 3.8 wide (was 4.3), its strokes the same
            pts = [(-1.3, 0.1), (-0.35, -0.85), (1.4, 0.9)]
        g = sg.LineString(pts).buffer(w, cap_style=1, join_style=1)
    elif name in ('up', 'down'):
        head = sg.Polygon([(0.0, 2.2), (2.45, 0.0), (-2.45, 0.0)]).buffer(-0.5, join_style=1).buffer(0.5, join_style=1)
        g = head.union(sg.box(-0.6, -1.85, 0.6, 0.3))
        if name == 'down':
            g = sa.scale(g, yfact=-1, origin=(0, 0))
    elif name == 'back':
        r = 1.1
        arc = [(0.35 + r * math.cos(a), r * math.sin(a)) for a in [math.pi / 2 - math.pi * i / 24 for i in range(25)]]
        g = sg.LineString([(0.3, r)] + arc + [(-0.5, -r)]).buffer(w, cap_style=2, join_style=1)
        tip = sg.Polygon([(-2.05, -r), (-0.3, -r + 1.35), (-0.3, -r - 1.35)]).buffer(-0.4, join_style=1).buffer(0.4, join_style=1)
        g = g.union(tip)
    else:
        raise ValueError(name)
    minx, miny, maxx, maxy = g.bounds
    return sa.translate(g, -(minx + maxx) / 2, -(miny + maxy) / 2)


def icon(ref):
    """The icon of the key on ref's switch, in the board's plan (seen from the front), centred on its cap."""
    xc = P.KEY_X[P.BOTTOM_SWITCHES.index(ref)]
    x0, x1, y0, y1 = plan(xc)
    g = _glyph(P.KEY_ICONS[ref])
    if P.KEY_ICON_FRAME == 'portrait':
        g = sa.affine_transform(g, [0, 1, -1, 0, 0, 0])             # (u, v) -> (x = v, y = -u): front view, +X up
    return sa.translate(g, (x0 + x1) / 2, (y0 + y1) / 2)


def _plate(xc):
    x0, x1, y0, y1 = plan(xc)
    z0, z1 = P.Z_FRONT, P.Z_FRONT + C['t']
    s = cq.Sketch().rect(x1 - x0, y1 - y0).vertices().fillet(C['r'])
    p = cq.Workplane('XY', origin=((x0 + x1) / 2, (y0 + y1) / 2, z0)).placeSketch(s).extrude(z1 - z0)
    return p.faces('>Z').edges().chamfer(C['edge'])


def _post(xc):
    """v6: the solid post (KEY_CAP['post']: w x t, len long, its tip chamfered 45 degrees) and its four crush ribs (on its
    long faces, at ribs_x, rib_w wide at the face and rib_h proud, a trapezoid). Nothing on it flexes. Round 7: the ribs
    only over rib_len at the post's root, their lower end a 45-degree lead: the post slides 2.0 into its socket on its
    clearance (lined up with it) before they bite."""
    S = P.KEY_CAP['post']
    g = T.socket_geometry(xc)
    yc = g['y']
    zf = P.Z_FRONT
    z_end = zf - S['len']
    hw_, ht = S['w'] / 2, S['t'] / 2
    ch = S['tip']
    body = (cq.Workplane('XY', origin=(xc, yc, z_end)).rect(S['w'] - 2 * ch, S['t'] - 2 * ch)
            .workplane(offset=ch).rect(S['w'], S['t']).loft()
            .union(box(xc - hw_, xc + hw_, yc - ht, yc + ht, z_end + ch - 0.01, zf + 0.01)))
    h, w0, w1 = S['rib_h'], S['rib_w'] / 2, S['rib_w'] / 2 - S['rib_h']
    z0 = zf - S['rib_len']
    for rx in S['ribs_x']:
        for s in (-1, 1):
            yy = yc + s * ht
            prof = [(xc + rx - w0, yy - s * 0.01), (xc + rx + w0, yy - s * 0.01), (xc + rx + max(w1, 0.05), yy + s * h),
                    (xc + rx - max(w1, 0.05), yy + s * h)]
            rib = cq.Workplane('XY', origin=(0, 0, z0 + h)).polyline(prof).close().extrude(zf + 0.01 - z0 - h)
            taper = cq.Workplane('XY', origin=(0, 0, z0)).polyline([(xc + rx - w0, yy - s * 0.01), (xc + rx + w0, yy - s * 0.01),
                                                                      (xc + rx + w0, yy - s * 0.01 + s * 0.001),
                                                                      (xc + rx - w0, yy - s * 0.01 + s * 0.001)]).close() \
                .workplane(offset=h).polyline(prof).close().loft()
            body = body.union(rib).union(taper)
    return body


def section():
    """The post's section (a shapely polygon, the post's centre at the origin; its ribs left out)."""
    S = P.KEY_CAP['post']
    return sg.box(-S['w'] / 2, -S['t'] / 2, S['w'] / 2, S['t'] / 2)


def _second_moments(poly):
    """(area, I about the centroid's x axis, I about its y axis) of a shapely polygon without holes."""
    c = list(poly.exterior.coords)
    if not sg.LinearRing(c).is_ccw:
        c = c[::-1]
    cx, cy = poly.centroid.x, poly.centroid.y
    ix = iy = 0.0
    for (x0, y0), (x1, y1) in zip(c, c[1:]):
        x0, y0, x1, y1 = x0 - cx, y0 - cy, x1 - cx, y1 - cy
        k = x0 * y1 - x1 * y0
        ix += k * (y0 * y0 + y0 * y1 + y1 * y1)
        iy += k * (x0 * x0 + x0 * x1 + x1 * x1)
    return poly.area, ix / 12, iy / 12


def cap(ref, pose='installed'):
    """The cap for ref's key, installed (board frame) or in its print pose (face down on the bed)."""
    xc = P.KEY_X[P.BOTTOM_SWITCHES.index(ref)]
    c = _plate(xc).union(_post(xc))
    zt = P.Z_FRONT + C['t']
    c = c.cut(logo.prism(icon(ref), zt - C['icon_d'], zt + 0.1)).clean()
    if pose == 'print':
        c = c.rotate((0, 0, 0), (1, 0, 0), 180)
        bb = c.val().BoundingBox()
        c = c.translate((-bb.xmin, -bb.ymin, -bb.zmin))
    return c


def inlay(ref, pose='installed'):
    """The body that fills ref's icon (two whole layers: the second colour), installed or as it prints with its cap."""
    zt = P.Z_FRONT + C['t']
    assert abs(C['icon_d'] / P.LAYER - round(C['icon_d'] / P.LAYER)) < 1e-9
    b = logo.prism(icon(ref), zt - C['icon_d'], zt)
    if pose == 'print':
        c = cap(ref).rotate((0, 0, 0), (1, 0, 0), 180)
        bb = c.val().BoundingBox()
        b = b.rotate((0, 0, 0), (1, 0, 0), 180).translate((-bb.xmin, -bb.ymin, -bb.zmin))
    return b


def fit():
    """v6: the post in its socket, as drawn: the clearance a side, the ribs' interference, the post's section against v4's
    two tines (their weakest axis: the bending a sideways knock or a pry puts on them, layers across them). v6 round 3:
    the cap's plan about its post (symmetric: it lies the same either way round)."""
    S, k = P.KEY_CAP['post'], P.KEY_CAP['socket']
    cl_w, cl_t = (k['w'] - S['w']) / 2, (k['t'] - S['t']) / 2
    rib_in = S['rib_h'] - cl_t
    area, i_x, i_y = _second_moments(section())
    I_post = min(i_x, i_y)
    I_tines = 2 * 0.95 * 1.1 ** 3 / 12                       # v4: two tines 0.95 x 1.1 (bending across their 1.1)
    x0, x1, y0, y1 = plan(P.KEY_X[0])
    ya = T.cap_axis_y()
    return dict(clearance_a_side=dict(w=round(cl_w, 3), t=round(cl_t, 3)), rib_interference=round(rib_in, 3),
                ribs=2 * len(S['ribs_x']), post_I_weak_mm4=round(I_post, 3), v4_tines_I_mm4=round(I_tines, 3),
                ratio_vs_v4=round(I_post / I_tines, 1), post_area_mm2=round(area, 2),
                v4_tines_area_mm2=round(2 * 0.95 * 1.1, 2), seat_gap=round(k['depth'] - S['len'], 3),
                socket_walls=T.socket_geometry(P.KEY_X[0])['walls'],
                guided_before_ribs_mm=round(S['len'] - S['rib_len'], 3),
                ribs_bite_mm=round(S['rib_len'] - k['mouth'] - S['rib_h'], 3),
                reach_from_post=dict(toward_chin=round(ya - y0, 3), toward_hinge=round(y1 - ya, 3)))


def info():
    x0, x1, y0, y1 = plan(P.KEY_X[0])
    return dict(plan_mm=[round(x1 - x0, 2), round(y1 - y0, 2)], t=C['t'], icons=P.KEY_ICONS, frame=P.KEY_ICON_FRAME, fit=fit())


if __name__ == '__main__':
    import json, time
    t0 = time.time()
    for ref in P.BOTTOM_SWITCHES:
        c = cap(ref)
        v = c.val()
        bb = cap(ref, 'print').val().BoundingBox()
        print(P.SIZE, ref, P.KEY_ICONS[ref], 'solids', len(c.solids().vals()), 'valid', v.isValid(), 'vol', round(v.Volume(), 1),
              'print bbox', [round(q, 2) for q in (bb.xlen, bb.ylen, bb.zlen)], 'icon area', round(icon(ref).area, 2))
    print(json.dumps(info(), indent=1), f'{time.time() - t0:.1f}s')
