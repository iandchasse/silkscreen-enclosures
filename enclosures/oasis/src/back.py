"""The back shell (v2): the thin zones' plates, the spine's and the hump's walls and the coves between them. Printed inner
face down: its bed is the seam (Z_SEAM), so the back's whole outside (the thin zones, the coves, the walls) prints as top
surfaces, and nothing on it overhangs more than 45 degrees but the short ceilings of its slots and pockets.

  plates   THIN_T over the thin zones, from the seam to Z_THIN; the midplate's perimeter springs push on their inner face
           (0.5 behind the midplate: a hard press on the back bottoms on the midplate before it can reach the glass)
  walls    the T region's outline, from the seam to the T cover's inner face: the spine's sides (WALL_T), the hump's chin
           wall (CHIN_WALL_T, outside the tub's inner chin wall), its end walls (END_WALL_T) and its inner walls
  coves    R_COVE from the thin zones up the walls (Ian: the grey's fillet onto the orange); the caps' heads come out of
           them
  ports    the five side keys' slots (open to the seam) and their heads' pockets, the USB-C notch (the wall's full height:
           the T cover's edge is its roof) and its runway through the +X plate, the reset pinhole
  joint    the groove for the tub's tongue in the bed face (a 45-degree gable: inverted, its floor is a roof, and Orca
           bridged a flat one 122 mm along it), and the pockets the T cover's latch arms catch in the walls
"""
import math

import cadquery as cq

import joint
import params as P
import shape
import sidekeys
from geom import box, rbox, xz_prism, yz_prism, zcyl

BIG = 400.0


def bz(z, toward):
    """z on the shell's layer grid (whole layers from its bed, the seam): 'back' rounds away from the bed, 'seam' toward it."""
    k = (P.Z_SEAM - z) / P.LAYER
    k = math.ceil(k - 1e-6) if toward == 'back' else math.floor(k + 1e-6)
    return round(P.Z_SEAM - k * P.LAYER, 4)


def _device(z0, z1):
    return rbox(P.OUT_X0, P.OUT_X1, P.OUT_Y0, P.OUT_Y1, z0, z1, P.CORNER_R)


def _cove_pts(n=12):
    """The cove's profile (u outward from the wall's face, z): the corner, along the plate, the arc up the wall."""
    R, zt = P.R_COVE, P.Z_THIN
    pts = [(0.0, zt + 0.01), (R, zt + 0.01), (R, zt)]
    for i in range(1, n):
        a = math.pi / 2 * i / n                       # from the plate (u R) to the wall (u 0)
        pts.append((R - R * math.sin(a), zt - R + R * math.cos(a)))
    pts.append((0.0, zt - R))
    return pts


def coves():
    """v3: a cove each side, swept along the T region's outline beside the thin zone (down the spine's flank, round its
    R4 inside corner, out along the hump's inner face), and ended square R_THIN_EDGE short of the device's outline, where
    the thin zone's edge round begins (it would hang over the round there: a top surface in the shell's print stays one)."""
    x0, xi0, xi1, x1 = shape.band_x()
    r = P.T_CORNER['inside']
    pts = _cove_pts()
    out = []
    for s, xw, x_end in ((-1, x0, P.OUT_X0 - 2.0), (+1, x1, P.OUT_X1 + 2.0)):
        y_top = P.OUT_Y1 + 2.0
        c = (xw + s * r, P.HUMP_Y + r)
        mid = (c[0] - s * r / math.sqrt(2), c[1] - r / math.sqrt(2))
        path = cq.Wire.assembleEdges([
            cq.Edge.makeLine(cq.Vector(xw, y_top, 0), cq.Vector(xw, P.HUMP_Y + r, 0)),
            cq.Edge.makeThreePointArc(cq.Vector(xw, P.HUMP_Y + r, 0), cq.Vector(*mid, 0), cq.Vector(xw + s * r, P.HUMP_Y, 0)),
            cq.Edge.makeLine(cq.Vector(xw + s * r, P.HUMP_Y, 0), cq.Vector(x_end, P.HUMP_Y, 0))])
        prof = cq.Workplane('XZ', origin=(0, y_top, 0)).polyline([(xw + s * u, z) for u, z in pts]).close()
        out.append(prof.sweep(cq.Workplane('XY').add(path), transition='round'))
    e = P.R_THIN_EDGE
    clip = rbox(P.OUT_X0 + e, P.OUT_X1 - e, P.OUT_Y0 + e, P.OUT_Y1 - e, P.Z_THIN - P.R_COVE - 1, P.Z_THIN + 0.02,
                max(P.CORNER_R - e, 0.2))
    return [c.intersect(clip) for c in out]


def outer():
    """v3: the thin zones' slab (its outside edge rounded R_THIN_EDGE), the T region's walls on it (their plan's inside
    corners rounded, shape.t_region), the coves between them."""
    slab = _device(P.Z_THIN, P.Z_SEAM).faces('<Z').edges().fillet(P.R_THIN_EDGE)
    pts, radii = shape.t_corners()
    t = shape.rounded_prism(pts, radii, P.LID_FLOOR_IN, P.Z_SEAM)
    o = slab.union(t)
    for c in coves():
        o = o.union(c)
    return o


def hollow():
    """The T region inside its walls, the seam to the T cover's inner face (open both ways)."""
    x0, xi0, xi1, x1 = shape.band_x()
    band = box(xi0, xi1, P.HUMP_Y - P.WALL_T, P.OUT_Y1 - P.WALL_T, P.LID_FLOOR_IN - 1, P.Z_SEAM + 1)
    hump = box(P.OUT_X0 + P.END_WALL_T, P.OUT_X1 - P.END_WALL_T, P.OUT_Y0 + P.CHIN_WALL_T, P.HUMP_Y - P.WALL_T + 0.01,
               P.LID_FLOOR_IN - 1, P.Z_SEAM + 1)
    return band.union(hump)


# ---- ports ------------------------------------------------------------------------------------------------------------
def cap_cuts():
    """v6: each side key's notch in its wall (sidekeys.wall_cuts: the key's flank stands in it, G over its floor)."""
    out = []
    for ref in P.SIDE_KEYS:
        out += sidekeys.wall_cuts(ref, bz)
    return out


def key_ledges():
    """v6: the side keys' case stops, a block on the wall's inner face under each rod's foot (sidekeys.ledge), its top on
    the shell's layer grid."""
    return [sidekeys.ledge(ref) for ref in P.SIDE_KEYS]


def _mouth_round(x_face, s, y0, y1, r, z0, z1):
    """A cutter that rounds (radius r, about Z) the two vertical edges where an opening y0..y1 meets a face at x_face
    whose material lies on the -s side."""
    sq = box(*sorted((x_face - s * r, x_face + s * 0.01)), y0 - r, y1 + r, z0, z1)
    for yc in (y0 - r, y1 + r):
        sq = sq.cut(zcyl(x_face - s * r, yc, z0 - 1, z1 + 1, 2 * r))
    return sq


def _lip_cutter(y0, y1, x_start, x_end, r_end, r_lip, z_face):
    """The lip round (radius r_lip) along a slot's edges on a flat face at z_face (the slot y0..y1 from x_start to
    x_end, its far corners r_end): the corner's sliver, swept along the edge from x_start round the far end and back."""
    n = 10
    prof = [(-0.02, z_face - 0.02), (r_lip, z_face - 0.02), (r_lip, z_face)]
    for i in range(1, n):
        a = math.pi / 2 * i / n
        prof.append((r_lip - r_lip * math.sin(a), z_face + r_lip - r_lip * math.cos(a)))
    prof += [(0.0, z_face + r_lip), (-0.02, z_face + r_lip)]
    k = math.sqrt(0.5)
    xe, re = x_end, r_end
    path = cq.Wire.assembleEdges([
        cq.Edge.makeLine(cq.Vector(x_start, y0, 0), cq.Vector(xe - re, y0, 0)),
        cq.Edge.makeThreePointArc(cq.Vector(xe - re, y0, 0), cq.Vector(xe - re + re * k, y0 + re - re * k, 0),
                                  cq.Vector(xe, y0 + re, 0)),
        cq.Edge.makeLine(cq.Vector(xe, y0 + re, 0), cq.Vector(xe, y1 - re, 0)),
        cq.Edge.makeThreePointArc(cq.Vector(xe, y1 - re, 0), cq.Vector(xe - re + re * k, y1 - re + re * k, 0),
                                  cq.Vector(xe - re, y1, 0)),
        cq.Edge.makeLine(cq.Vector(xe - re, y1, 0), cq.Vector(x_start, y1, 0))])
    # at the start the slot's edge runs +X and the face lies on its -Y side
    sec = cq.Workplane('YZ', origin=(x_start, 0, 0)).polyline([(y0 - u, z) for u, z in prof]).close()
    return sec.sweep(cq.Workplane('XY').add(path), transition='round')


def usb_cuts():
    """v3: the plug's way out: the notch through the +X wall (its full height: v6, the T cover's intact edge is its roof,
    its port box frames J1 inside), its mouth's edges rounded; the runway through the thin plate, a slot RUNWAY w wide
    (v6: the port's width) and len long with R r far corners and round lips (R lip, top surfaces in the shell's print),
    where the plug lies while it slides out of J1 and lifts away."""
    u = shape.usb()
    x0, xi0, xi1, x1 = shape.band_x()
    y, h = u['y'], u['half']
    R = P.RUNWAY
    notch = box(xi1 - 1.0, x1 + P.R_COVE + 1, y - h, y + h, P.LID_FLOOR_IN - 1, P.Z_SEAM + 1)
    mouth = _mouth_round(x1, +1, y - h, y + h, P.USB_PORT['r'], P.LID_FLOOR_IN - 1, P.Z_SEAM + 1)
    xe = u['x1']
    run = shape.rounded_prism([(x1 - 6.0, y - R['w'] / 2), (xe, y - R['w'] / 2), (xe, y + R['w'] / 2),
                               (x1 - 6.0, y + R['w'] / 2)], [0, R['r'], R['r'], 0], P.Z_THIN - 1, P.Z_SEAM + 1)
    lip = _lip_cutter(y - R['w'] / 2, y + R['w'] / 2, x1 + P.R_COVE, xe, R['r'], R['lip'], P.Z_THIN)
    return [notch, mouth, run, lip]


def reset_cuts():
    """A d1.3 pinhole through the +X wall onto SW11, a teardrop (its point toward the back: up in the shell's print), and a
    countersink in the cove."""
    r = shape.reset()
    x0, xi0, xi1, x1 = shape.band_x()
    d = P.RESET['d']
    y, z = r['y'], bz(r['z'], 'seam') if False else r['z']
    k = d / 2 / math.sqrt(2)
    prof = [(y - k, z - k), (y, z - d / 2 * math.sqrt(2)), (y + k, z - k)]
    hole = cq.Workplane('YZ').circle(d / 2).extrude(x1 + P.R_COVE + 1 - (xi1 - 0.5)).translate((xi1 - 0.5, y, z))
    tip = yz_prism(prof, xi1 - 0.5, x1 + P.R_COVE + 1)
    cs = cq.Workplane(obj=cq.Solid.makeCone(d / 2, d / 2 + 1.0, 1.0, cq.Vector(x1 - 0.6, y, z), cq.Vector(1, 0, 0)))
    cs2 = cq.Workplane('YZ').circle(d / 2 + 1.0).extrude(P.R_COVE + 1).translate((x1 + 0.4, y, z))
    return [hole, tip, cs, cs2]


# ---- joint ----------------------------------------------------------------------------------------------------------------
def groove_cuts():
    prof = joint.seam_groove_profile()
    return [joint.prism(w, a0, a1, prof) for w, segs in joint.seam_tongue_runs().items() for a0, a1 in segs]


def latch_pockets():
    """The T cover's arms' pockets in the walls' inner faces (the old tub pockets' profile, moved with the arms); v4:
    LATCH_PLAY a side (v3: 0.3), so the arms locate the cover along the walls too."""
    prof = joint.shifted(joint.pocket_profile())
    out = []
    pl = P.LATCH_PLAY
    for w, cs in joint.cover_latches().items():
        for c in cs:
            out.append(joint.bprism(w, c - P.SNAP['w'] / 2 - pl, c + P.SNAP['w'] / 2 + pl, prof))
    return out


# ---- v4: the far screws' posts ----------------------------------------------------------------------------------
def far_post_plan(x, y):
    """A far post's plan: a disc round the screw inside the T region, clear of the board, the 503035 cell's room and J6
    by BATT_CLR (the 5.76's corners are tight: the cell's left edge, the board's top-right corner)."""
    import shapely.geometry as sg
    import midplate
    F = P.FAR_PILLAR
    d = F['boss_d'] + 2 * F['boss_clr'] + 2 * P.FAR_POST_WALL
    g = sg.Point(x, y).buffer(d / 2, 64).intersection(shape.t_region())
    keep = [midplate.board_plan().buffer(P.BATT_CLR, join_style=2),
            sg.box(P.BATT['x'][0], 80.75, 40.0, P.TOP_IN).buffer(P.BATT_CLR, join_style=2),   # v4: the cell's whole room
            sg.box(42.88, 100.31, 58.62, 113.15).buffer(P.BATT_CLR, join_style=2)]
    for k in keep:
        g = g.difference(k)
    return g


def far_post_ring(x, y, bore):
    """A far post's ring round a bore of this diameter, as (kept, scraps) in plan: the plan less its bore, opened by
    FAR_POST_MIN_WALL; kept pieces reach the T region's edge, where the shell's walls are. A scrap the keep-outs cut free
    of them would print as a loose pillar (round 8, Ian's print: 1.3 mm2 beside the 5.76's right screw)."""
    import shapely.geometry as sg
    r = P.FAR_POST_MIN_WALL / 2
    g = far_post_plan(x, y).difference(sg.Point(x, y).buffer(bore / 2, 64))
    g = g.buffer(-r, join_style=1).buffer(r, join_style=1)      # round: a mitre would regrow a wedge's tip
    polys = [p for p in getattr(g, 'geoms', [g]) if p.geom_type == 'Polygon' and p.area >= 0.5]
    edge = shape.t_region().boundary
    return [p for p in polys if p.distance(edge) < 0.05], [p for p in polys if p.distance(edge) >= 0.05]


def far_posts():
    """(adds, cuts): the posts at the spine's far corners, the seam to the walls' top; the bore round the tub's pillar
    (open to the seam: the pillar comes in from there) and over it the wider bore round the T cover's boss (a floor in
    the shell's print, no bridge), which runs FAR_PILLAR bore_past beyond the boss's end: round 7's boss bears on the
    pillar's end there, not on the shell. Round 7: each zone's plan less its bore, opened by FAR_POST_MIN_WALL, so no
    sliver of the post stands beside the cell or J6 (round 6 left 0.21 and 0.34 there): the bore opens into the room.
    Round 8: only the ring's pieces that reach the shell's wall are built (far_post_ring)."""
    import cadquery as cq
    F = P.FAR_PILLAR
    st = shape.far_stack()
    adds, cuts = [], []
    z_step = bz(st['boss_end'] + F['bore_past'], 'seam')
    db, dboss = F['d'] + 2 * F['clr'], F['boss_d'] + 2 * F['boss_clr']

    def prism(polys, z0, z1):
        out = []
        for poly in polys:
            body = cq.Workplane('XY').polyline(list(poly.exterior.coords)[:-1]).close().extrude(z1 - z0)
            for h in poly.interiors:
                body = body.cut(cq.Workplane('XY').polyline(list(h.coords)[:-1]).close().extrude(z1 - z0))
            out.append(body.translate((0, 0, z0)))
        return out
    for x, y in shape.far_screws():
        adds += prism(far_post_ring(x, y, db)[0], z_step, P.Z_SEAM - 0.01)
        adds += prism(far_post_ring(x, y, dboss)[0], P.LID_FLOOR_IN + 0.01, z_step)
        cuts.append(zcyl(x, y, z_step - 0.01, P.Z_SEAM + 1, db))
        cuts.append(zcyl(x, y, P.LID_FLOOR_IN - 1, z_step, dboss))
    return adds, cuts


def build():
    b = outer().cut(hollow())
    f_adds, f_cuts = far_posts()
    for a in f_adds + key_ledges():
        b = b.union(a)
    for c in cap_cuts() + usb_cuts() + reset_cuts() + groove_cuts() + latch_pockets() + f_cuts:
        b = b.cut(c)
    return b.clean()


def info():
    x0, xi0, xi1, x1 = shape.band_x()
    return dict(shape=shape.summary(), side_keys={r: dict(notch=sidekeys.notch_span(r), floor=bz(sidekeys.geometry(r)['z_floor'], 'back'),
                                                         ledge_top=sidekeys.geometry(r)['z_ledge'])
                                                  for r in P.SIDE_KEYS},
                usb=shape.usb(), reset=shape.reset(), runway=P.RUNWAY,
                far_posts={f'{x:.2f},{y:.2f}': round(far_post_plan(x, y).area, 1) for x, y in shape.far_screws()})


if __name__ == '__main__':
    import time, json
    t0 = time.time()
    m = build()
    v = m.val()
    print(P.SIZE, 'solids', len(m.solids().vals()), 'valid', v.isValid(), 'vol', round(v.Volume(), 1), f'{time.time() - t0:.1f}s')
    bb = v.BoundingBox()
    print('bbox', [round(q, 2) for q in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
