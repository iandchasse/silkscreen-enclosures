"""The T cover (v2): the flat roof of the spine (over the board) and the hump (over the keys' mechanism), printed outside
face down like the old lid. It sits on the back shell's walls, a skirt inside them locates it, and the old lid's latch
arms (their profile moved LATCH_Z_SHIFT nearer the back) hook it to pockets in the walls all along; the three screws in
the hump clamp it, and the back shell under it, to the tub. Inside: the old lid's board posts (H1-H6), the gate cap, the
screws' bosses and counterbores, the battery ribs, and support posts 0.3 under the midplate where the spine's hollow
leaves it unbacked.

v6 (Ian 2026-12-12):
  side keys  each is a tab of this cover at the spine's edge, printed in place (sidekeys.py): two slits, a two-layer
             flexure inboard of the switch, the flank part and the rod with its nose under it
  far edge   "still has some bowing and protruding especially on the perimeter between the two m2x8 screws": the far
             wall now carries latch arms and the skirt like the others (joint.back_walls 'far'); v2-v5 had none there
  USB        "surrounded professionally across its entire opening": no notch; the cover's edge runs on over the port and a
             port box hangs from it inside the wall (usb_box: two fins and a bezel framing J1's mouth)
  H3 / H4    the board screws thread into the H3 / H4 posts (lid.board_screw_cuts); H5's pin is d2.0
"""
import shapely.geometry as sg
from shapely.ops import unary_union

import joint
import lid
import params as P
import shape
from geom import box, rbox, zcyl


def plate():
    """v3: the T region's plan (its inside corners rounded, shape.t_corners), 45 degrees at its bed edge."""
    pts, radii = shape.t_corners()
    t = shape.rounded_prism(pts, radii, P.Z_BACK, P.LID_FLOOR_IN)
    return t.faces('<Z').edges().chamfer(P.COVER_CHAMFER)


def _skirt_plan():
    """The locating skirt inside the walls, with gaps at every latch arm, each side key's notch (its flank and rod), the
    USB port box, the screws' bosses and the far posts. v6: none at the far end any more (v2-v5 left the whole far end
    without it: J6 and the cell stood 0.3 inside its wall; params.FAR_ARM_ROOM)."""
    import sidekeys
    inner = shape.t_inner()
    ring = inner.buffer(-P.COVER_CLR, join_style=2).difference(inner.buffer(-P.COVER_CLR - P.SKIRT['t'], join_style=2))
    gaps = []
    x0, xi0, xi1, x1 = shape.band_x()
    for w, cs in joint.cover_latches().items():
        wall = joint.back_walls()[w]
        for c in cs:
            a, b = c - P.SNAP['w'] / 2 - 1.0, c + P.SNAP['w'] / 2 + 1.0
            f = wall['face']
            gaps.append(sg.box(f - 3, a, f + 3, b) if wall['run'] == 'y' else sg.box(a, f - 3, b, f + 3))
    for ref in P.SIDE_KEYS:
        g = sidekeys.geometry(ref)
        lo, hi = g['slit']
        gaps.append(sg.box(g['x_wi'] - 4, lo - 0.6, g['x_wi'] + 4, hi + 0.6))
    u = shape.usb()
    B = P.USB_BEZEL
    hw_ = B['inside_w'] / 2 + B['fin_t'] + 0.5
    gaps.append(sg.box(xi1 - 4, u['y'] - hw_, xi1 + 3, u['y'] + hw_))
    for x, y in P.SCREWS:
        gaps.append(sg.Point(x, y).buffer(lid.CB_BOSS_D / 2 + 0.3))
    import back
    for x, y in shape.far_screws():                           # v4: the far posts
        gaps.append(back.far_post_plan(x, y).buffer(0.3))
    return ring.difference(unary_union(gaps))


def skirt():
    out = []
    g = _skirt_plan()
    for poly in getattr(g, 'geoms', [g]):
        if poly.area < 1.0:
            continue
        pts = list(poly.exterior.coords)[:-1]
        import cadquery as cq
        w = cq.Workplane('XY').polyline(pts).close().extrude(P.SKIRT['h'] + 0.01).translate((0, 0, P.LID_FLOOR_IN - 0.01))
        out.append(w)
    return out


def latch_arms():
    pts, _ = joint.snap_profile()
    prof = joint.shifted(pts, z_root=P.LID_FLOOR_IN - 0.1)
    out = []
    for w, cs in joint.cover_latches().items():
        for c in cs:
            out.append(joint.bprism(w, c - P.SNAP['w'] / 2, c + P.SNAP['w'] / 2, prof))
    return out


def support_posts():
    """The old lid's supports, kept where they stand in the spine's hollow (the back shell's plates back the thin zones)."""
    inner = shape.t_inner().buffer(-3.0)
    return [zcyl(x, y, P.LID_FLOOR_IN - 0.1, lid.lid_z(P.MID_REAR - 0.3), P.SPRING_POST_D) for x, y in lid.support_points()
            if inner.contains(sg.Point(x, y))]


def usb_box():
    """v6: the port box, hanging from the cover's inner face inside the spine's +X wall: a bezel BEZEL gap in front of
    J1's mouth, t thick, its hole the plug's shell (USB_PLUG w x h) plus the board's slack and USB_FIT_MIN a flat (its top
    in print, the +z flat over air, USB_ROOF_ALLOW more), the two
    J1 heights between its edges (Rev 1.0 and Rev 1.02, each seated J1_SEAT_DZ nearer the board than KiCad draws it, the
    board on its posts, the cover at its home as printed: COVER_HOME_DZ), its z edges on the cover's layer grid; two fins (inside_w apart, fin_t thick) from the bezel to
    the wall's inner face, in line with the wall's notch; quarter-round fillets (corner_r) where the fins and the notch's
    sides meet the cover, from the bezel out to the wall's outer face. A mated plug's overmold rides between the fins and
    stops on the bezel, a plug seats to within about 0.17 of full depth (the 4.26's divot floor)."""
    import cadquery as cq
    import math
    import lid as L_
    B, U = P.USB_BEZEL, P.USB_PLUG
    x0, xi0, xi1, x1 = shape.band_x()
    yc = P.J1_Y
    xb0 = P.J1_MOUTH_X + B['gap']
    xb1 = xb0 + B['t']
    z_top = L_.lid_z(P.LID_FLOOR_IN + 0.05) - 0.01
    zc = P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ
    lo_req = zc - U['h'] / 2 - P.USB_FIT_MIN - P.USB_EDGE_MARGIN - P.COVER_HOME_DZ         # the hole must reach at least
    hi_req = zc + P.J1_REV102_DZ + U['h'] / 2 + P.USB_FIT_MIN + P.USB_EDGE_MARGIN + P.USB_ROOF_ALLOW - P.COVER_HOME_DZ  # these,
    z_lo = P.Z_BACK + math.floor((lo_req - P.Z_BACK) / P.LAYER + 1e-6) * P.LAYER     # the cover at its home as printed; the
    z_hi = P.Z_BACK + math.ceil((hi_req - P.Z_BACK) / P.LAYER - 1e-6) * P.LAYER       # top (+z) bridged; outward onto the grid
    z_bot = L_.lid_z(zc + U['over_h'] / 2 + P.J1_REV102_DZ + 0.3)
    hw_hole = U['w'] / 2 + B_slack() + P.USB_FIT_MIN + P.USB_EDGE_MARGIN
    yi = B['inside_w'] / 2
    bezel = box(xb0, xb1, yc - yi - B['fin_t'], yc + yi + B['fin_t'], z_top, z_bot)
    r = min(1.2, (z_hi - z_lo) / 2 - 0.01)
    hole = (cq.Workplane('YZ', origin=(xb0 - 1, 0, 0)).center(yc, (z_lo + z_hi) / 2)
            .rect(2 * hw_hole, z_hi - z_lo).extrude(B['t'] + 2).edges('|X').fillet(r))
    bezel = bezel.cut(hole)
    x_fin1 = xi1 - B['fin_clr']
    fins = [box(xb0, x_fin1, yc - yi - B['fin_t'], yc - yi, z_top, z_bot),
            box(xb0, x_fin1, yc + yi, yc + yi + B['fin_t'], z_top, z_bot)]
    rc = B['corner_r']
    fill = []
    # the fillets: fused to the fins inside the spine, 0.1 off the back shell's notch faces in the wall (another part)
    x_wall = xi1 - B['fin_clr']
    for s in (-1, 1):
        for xa, xb, off in ((xb1 - 0.01, x_wall, -0.01), (x_wall, x1, 0.1)):
            ys = yc + s * yi - s * off
            prof = [(ys, P.LID_FLOOR_IN - 0.01), (ys - s * rc, P.LID_FLOOR_IN - 0.01)]
            n = 8
            for i in range(1, n):
                a = math.pi / 2 * i / n
                prof.append((ys - s * rc + s * rc * math.sin(a), P.LID_FLOOR_IN + rc - rc * math.cos(a)))
            prof.append((ys, P.LID_FLOOR_IN + rc))
            fill.append(cq.Workplane('YZ', origin=(xa, 0, 0)).polyline(prof).close().extrude(xb - xa))
    out = bezel
    for p in fins + fill:
        out = out.union(p)
    return out


def B_slack():
    """The board against the cover at J1, along y: the H3 / H4 screws' and H5's pin's play (params.BOARD_SCREW)."""
    return P.BOARD_SCREW['slack']


def usb_hole():
    """The bezel's hole as drawn: its y and z edges, and the bezel's x span (usb_box)."""
    import math
    B, U = P.USB_BEZEL, P.USB_PLUG
    zc = P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ
    lo_req = zc - U['h'] / 2 - P.USB_FIT_MIN - P.USB_EDGE_MARGIN - P.COVER_HOME_DZ
    hi_req = zc + P.J1_REV102_DZ + U['h'] / 2 + P.USB_FIT_MIN + P.USB_EDGE_MARGIN + P.USB_ROOF_ALLOW - P.COVER_HOME_DZ
    z_lo = P.Z_BACK + math.floor((lo_req - P.Z_BACK) / P.LAYER + 1e-6) * P.LAYER
    z_hi = P.Z_BACK + math.ceil((hi_req - P.Z_BACK) / P.LAYER - 1e-6) * P.LAYER
    hw_ = U['w'] / 2 + B_slack() + P.USB_FIT_MIN + P.USB_EDGE_MARGIN
    xb0 = P.J1_MOUTH_X + B['gap']
    return dict(y=[round(P.J1_Y - hw_, 3), round(P.J1_Y + hw_, 3)], z=[round(z_lo, 3), round(z_hi, 3)],
                bezel_x=[round(xb0, 3), round(xb0 + B['t'], 3)])


def usb_info():
    import lid as L_
    B, U = P.USB_BEZEL, P.USB_PLUG
    zc = P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ
    bb = usb_box().val().BoundingBox()
    return dict(bezel_x=[round(P.J1_MOUTH_X + B['gap'], 3), round(P.J1_MOUTH_X + B['gap'] + B['t'], 3)],
                j1_axis_z=dict(rev10=round(zc, 3), rev102=round(zc + P.J1_REV102_DZ, 3)),
                box_bbox=[round(v, 2) for v in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])


def screws():
    """v3: the grip screws' heads sit in the grip; the cover keeps the old lid's boss on the tub's (lid.screws) with only
    the clearance bore through it. v4: the far screws' heads sit in the cover, in a boss that stands into the back
    shell's post, the 4.26's counterbore (its two-layer stepped bridge: the cover prints face down)."""
    adds, cuts = [], []
    for x, y in P.SCREWS:
        adds.append(zcyl(x, y, P.LID_FLOOR_IN - 0.1, P.SEAM, lid.CB_BOSS_D))
        cuts.append(zcyl(x, y, P.Z_BACK - 1, P.SEAM + 1, P.M2_CLEAR))
    st = shape.far_stack()
    for x, y in shape.far_screws():
        adds.append(zcyl(x, y, P.LID_FLOOR_IN - 0.1, st['boss_end'], P.FAR_PILLAR['boss_d']))
        cuts += [c for c in lid.counterbore(x, y)]
    return adds, cuts


def side_keys():
    """v6: (cuts, adds): each key's slits and flexure groove, and its flank, rod and nose (sidekeys.py)."""
    import sidekeys
    cuts, adds = [], []
    for ref in P.SIDE_KEYS:
        cuts += sidekeys.slits(ref)
        adds.append(sidekeys.key_body(ref))
    return cuts, adds


def logo_cuts():
    """v4: the wordmark and the icon, LOGO depth into the back over the spine (logo.marks)."""
    import logo
    return logo.cutters()


def build():
    c = plate()
    s_adds, s_cuts = screws()
    b_adds, b_cuts = lid.board_posts()
    # v4: no gate cap (the crank's gate is gone) and no battery ribs (Ian: room for a thicker cell)
    k_cuts, k_adds = side_keys()
    adds = skirt() + latch_arms() + s_adds + b_adds + lid.spring_posts() + support_posts() + [usb_box()]
    for a in adds:
        c = c.union(a)
    for cut in s_cuts + b_cuts + logo_cuts() + k_cuts:
        c = c.cut(cut)
    for a in k_adds:                                          # after the slits (the keys' bodies stand in them)
        c = c.union(a)
    return c.clean()


def info():
    la = joint.cover_latches()
    return dict(latch_count=sum(len(v) for v in la.values()), latches=la, usb=usb_info(),
                support_posts=[(x, y) for x, y in lid.support_points() if shape.t_inner().buffer(-3.0).contains(sg.Point(x, y))])


if __name__ == '__main__':
    import time, json
    t0 = time.time()
    m = build()
    v = m.val()
    print(P.SIZE, 'solids', len(m.solids().vals()), 'valid', v.isValid(), 'vol', round(v.Volume(), 1), f'{time.time() - t0:.1f}s')
    bb = v.BoundingBox()
    print('bbox', [round(q, 2) for q in (bb.xmin, bb.xmax, bb.ymin, bb.ymax, bb.zmin, bb.zmax)])
    print(json.dumps(info(), indent=1)[:800])
