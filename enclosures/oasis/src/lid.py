"""v1's lid (the back half, from the parting plane to the back face). Since v2 the back shell and the T cover replace it;
v4 keeps only the helpers the T cover uses (counterbore, board_posts, spring_posts, support_points, lid_z, CB_BOSS_D) and
the v1 rim, screws and USB tunnel for reference (the rod keepers, the gate cap, the battery ribs and the build are gone).

  rim          the 4.26's joint: an inner lip and an outer leg make the groove the tub's tongue runs in, broken where the
               wall is cut (USB tunnel, side keys' rods) and at the screws; latch arms (the 4.26's) catch pockets in the
               tub walls' inner faces
  screws       M2 x 8 from the back, in the 4.26's counterbores (a socket head flush, a pan head 0.4 below), each with the
               two-layer stepped bridge so it prints with no supports
  board posts  under H1-H6: H1, H3, H4 on the board's rear face, H2, H5, H6 a layer short (the 4.26's bulge fix), each with
               a bore for the pin that comes through it (the midplate's at H1, H2, H6, the tub's at H3, H4)
  spring posts under the midplate's perimeter springs that do not land on the board; support posts 0.3 under the
               midplate where nothing else backs it
  USB tunnel   its two walls and floor, from the +X face to J1, the last few mm narrowed and the floor raised onto J1's axis
"""
import math
import cadquery as cq
import shapely.geometry as sg
from shapely.ops import unary_union
import hw
import joint
import midplate
import params as P
from geom import box, rbox, zcyl, xz_prism, yz_prism, rrect_x
from tub import outer_body

CB_BOSS_D = 6.2
R = P.ROD_KEY


def lid_z(z):
    """z moved onto the lid's layer grid (whole layers from the back face)."""
    return P.Z_BACK + round((z - P.Z_BACK) / P.LAYER) * P.LAYER


def counterbore(x, y):
    """The 4.26's: the head's counterbore from the back face and the two-layer stepped bridge over its ceiling."""
    z = P.Z_BACK + P.M2_HEAD_CB_DEPTH
    c = P.M2_CLEAR
    slot = box(x - P.M2_HEAD_CB / 2, x + P.M2_HEAD_CB / 2, y - c / 2, y + c / 2, z, z + P.LAYER).intersect(
        zcyl(x, y, z, z + P.LAYER, P.M2_HEAD_CB))
    square = box(x - c / 2, x + c / 2, y - c / 2, y + c / 2, z, z + P.M2_CB_BRIDGE_LAYERS * P.LAYER)
    return [zcyl(x, y, P.Z_BACK - 1, z, P.M2_HEAD_CB), slot, square, zcyl(x, y, z, P.SEAM + 1, P.M2_CLEAR)]


def shell():
    b = outer_body(P.Z_BACK, P.SEAM, front=False)
    x0, x1, y0, y1 = joint.CAV
    hollow = box(x0 + P.JOINT['lip'] + P.JOINT['clr'], x1 - P.JOINT['lip'] - P.JOINT['clr'],
                 y0 + P.JOINT['lip'] + P.JOINT['clr'], y1 - P.JOINT['lip'] - P.JOINT['clr'], P.LID_FLOOR_IN, P.SEAM + 1)
    return b.cut(hollow)


def groove_cuts():
    """The groove along every tongue run: d -clr .. t + clr from the wall's inner face, from 0.15 under the tongue's tip
    to the rim, with the 4.26's lead-in mouths on both edges."""
    J = P.JOINT
    clr, m = J['clr'], J['mouth']
    zf = P.SEAM - J['h'] - 0.15
    prof = [(-clr, zf), (J['t'] + clr, zf), (J['t'] + clr, P.SEAM - m), (J['t'] + clr + m, P.SEAM + 0.01),
            (J['t'] + clr + m, P.SEAM + 1), (-clr - m, P.SEAM + 1), (-clr - m, P.SEAM + 0.01), (-clr, P.SEAM - m)]
    return [joint.prism(w, a0, a1, prof) for w, segs in joint.tongue_runs().items() for a0, a1 in segs]


def latch_arms():
    """(cuts, adds): the lip cleared beside each arm, and the arms."""
    cuts, adds = [], []
    pts, _ = joint.snap_profile()
    for w, cs in joint.latches().items():
        for c in cs:
            a, b = c - P.SNAP['w'] / 2 - 1.0, c + P.SNAP['w'] / 2 + 1.0
            cuts.append(joint.prism(w, a, b, [(-P.JOINT['lip'] - P.JOINT['clr'] - 0.5, P.LID_FLOOR_IN),
                                              (0.0, P.LID_FLOOR_IN), (0.0, P.SEAM + 1), (-P.JOINT['lip'] - P.JOINT['clr'] - 0.5, P.SEAM + 1)]))
            adds.append(joint.prism(w, c - P.SNAP['w'] / 2, c + P.SNAP['w'] / 2, pts))
    return cuts, adds


def screws():
    adds, cuts = [], []
    for x, y in P.SCREWS:
        adds.append(zcyl(x, y, P.LID_FLOOR_IN - 0.1, P.SEAM, CB_BOSS_D))
        cuts += counterbore(x, y)
    return adds, cuts


# ---- posts ----------------------------------------------------------------------------------------------
POST_TOP = {r: P.PCB_REAR + P.BOARD_DZ for r in ('H1', 'H2', 'H3', 'H4', 'H5', 'H6')}


def h5_pin():
    """The H5 locating pin (H5_PIN), from the post's end: the core (d, a cone at its tip) and, round 9, its crush ribs
    (rib_w wide out to rib_d at the angles `ribs`, their tips on the same cone's height): they stand past the board's
    hole and hold it."""
    x, y = hw.hole('H5')
    H = P.H5_PIN
    z0, top = POST_TOP['H5'] - 0.01, lid_z(H['top'] + P.BOARD_DZ)

    def coned(d):
        cone = cq.Workplane(obj=cq.Solid.makeCone(d / 2, H['tip_d'] / 2, H['cone'], cq.Vector(x, y, top - H['cone']),
                                                  cq.Vector(0, 0, 1)))
        return zcyl(x, y, z0, top - H['cone'], d).union(cone)

    out = [coned(H['d'])]
    for a in H['ribs']:
        slab = box(x, x + H['rib_d'] / 2 + 0.1, y - H['rib_w'] / 2, y + H['rib_w'] / 2, z0 - 0.1, top + 0.1)
        out.append(coned(H['rib_d']).intersect(slab.rotate((x, y, 0), (x, y, 1), a)))
    return out


def board_posts():
    """(adds, cuts): the posts under H1-H6. v6: H5's post carries the 4.26's locating pin (h5_pin); the H3 / H4 posts take
    the board screws' thread (board_screw_cuts); the midplate's pins' tips go up into bores in the H1 / H2 / H6 posts."""
    adds, cuts = [], []
    pinned = set(P.MID_PIN_HOLES) | set(P.TUB_PIN_HOLES)
    for ref, d in P.LID_POST_D.items():
        x, y = hw.hole(ref)
        # every post one whole layer under the board's rear face (params.BOARD_DZ): the springs push the board onto them
        adds.append(zcyl(x, y, P.LID_FLOOR_IN - 0.1, POST_TOP[ref], d))
        if ref in pinned:
            bd, bf = P.LID_POST_BORE
            cuts.append(zcyl(x, y, lid_z(bf), POST_TOP[ref] + 1, bd))
    adds += h5_pin()
    for ref in P.BOARD_SCREW_HOLES:
        cuts += board_screw_cuts(*hw.hole(ref))
    return adds, cuts


def board_screw_stack():
    """v6: the H3 / H4 screws' heights (board z): the head's seat in the grip (as the grip screws'), the tip, the cover's
    post's pilot (BOARD_SCREW thread long, ending at the post's end on the board), the relief above it, and the tub's
    locating bore (to locate_end_wall under the face)."""
    B = P.BOARD_SCREW
    seat = P.Z_HUMP + P.M2_HEAD_CB_DEPTH
    tip = seat + B['L']
    post_end = POST_TOP['H3']
    pilot_top = lid_z(post_end - B['thread'])
    import tub as T
    bore_end = T.tz(P.Z_FRONT - B['locate_end_wall'])
    return dict(seat=round(seat, 4), tip=round(tip, 4), pilot=(round(pilot_top, 4), round(post_end, 4)),
                thread=round(post_end - pilot_top, 3), bore_start=round(T.tz_up(P.PCB_FRONT + 0.1), 4),
                bore_end=round(bore_end, 4), tip_to_bore_end=round(bore_end - tip, 3), tip_to_face=round(P.Z_FRONT - tip, 3),
                shank_in_bore=round(tip - P.SCREW_TIP - T.tz_up(P.PCB_FRONT + 0.1), 3))


def board_screw_cuts(x, y):
    """The cover's bores at a board screw: the clearance relief from the back down to the pilot, the pilot through the
    post's end (the shank goes on through the board's hole)."""
    st = board_screw_stack()
    a, b = st['pilot']
    return [zcyl(x, y, P.Z_BACK - 1, a, P.M2_CLEAR), zcyl(x, y, a - 0.01, b + 1.0, P.M2_PILOT)]


def spring_posts():
    out = []
    for x, y, ax, lands in midplate.spring_layout():
        if lands == 'post':
            out.append(zcyl(x, y, P.LID_FLOOR_IN - 0.1, lid_z(P.SPRING_TOP), P.SPRING_POST_D))
    return out


def support_points():
    """Posts 0.3 under the midplate where neither the board, a spring, nor anything else backs it: a grid over the glass,
    each kept only if clear of every other feature by 2."""
    gx0, gx1, gy0, gy1 = P.GLASS
    busy = [midplate.board_plan().buffer(2.0), midplate.keepouts_plan().buffer(1.5)]
    for x, y, ax, lands in midplate.spring_layout():
        L, W = P.SPRING['L'], P.SPRING['w'] + 2 * P.SPRING['window_clr']
        wx, wy = (L, W) if ax == 'x' else (W, L)
        busy.append(sg.box(x - wx / 2 - 2, y - wy / 2 - 2, x + wx / 2 + 2, y + wy / 2 + 2))
    for x, y in P.SCREWS:
        busy.append(sg.Point(x, y).buffer(6.0))
    import shape
    for x, y in shape.far_screws():
        busy.append(sg.Point(x, y).buffer(6.0))
    busy = unary_union(busy)
    inner = sg.box(gx0 + 8, gy0 + 8, gx1 - 8, gy1 - 8)
    pts = []
    step = 6.0
    nx = int((gx1 - gx0 - 16) / step) + 1
    ny = int((gy1 - gy0 - 16) / step) + 1
    for j in range(ny):
        for i in range(nx):
            x = gx0 + 8 + step * i
            y = gy0 + 8 + step * j
            p = sg.Point(x, y)
            if not inner.contains(p) or p.buffer(P.SPRING_POST_D / 2).intersects(busy):
                continue
            if all(math.dist((x, y), q) >= 22.0 for q in pts):
                pts.append((round(x, 2), round(y, 2)))
    return pts


def support_posts():
    return [zcyl(x, y, P.LID_FLOOR_IN - 0.1, lid_z(P.MID_REAR - 0.3), P.SPRING_POST_D) for x, y in support_points()]


# ---- USB tunnel -----------------------------------------------------------------------------------------
def usb_tunnel():
    """(adds, cuts): the tunnel's walls on the lid floor from 0.3 off J1's mouth to the tub wall's inside, 0.3 under the
    midplate; near J1 a guide the size of the 4.26's divot (11.5 x 6.16 overmold + 0.15 a side) centred on J1's axis
    (between Rev 1.0's and Rev 1.02's), the floor raised to it; the mouth through the lid's wall."""
    T, U = P.USB_TUNNEL, P.USB_PLUG
    y0, y1 = P.J1_Y - T['w'] / 2, P.J1_Y + T['w'] / 2
    xa = P.J1_MOUTH_X + T['end_gap']
    xb = joint.CAV[1] - 0.05
    top = lid_z(P.MID_REAR - 0.3)
    adds = [box(xa, xb, y0 - T['wall'], y0, P.LID_FLOOR_IN - 0.1, top),
            box(xa, xb, y1, y1 + T['wall'], P.LID_FLOOR_IN - 0.1, top)]
    za = P.J1_Z + 0.07 + P.BOARD_DZ                         # between Rev 1.0 (-1.955) and Rev 1.02 (-1.815), board as built
    gw, gh = U['over_w'] + 0.3, U['over_h'] + 0.3
    guide_len, taper = 4.0, 3.0
    floor_top = za - gh / 2
    side = (T['w'] - gw) / 2
    gl = [(xa, y0, xa + guide_len, y0 + side), (xa, y1 - side, xa + guide_len, y1)]
    for a, b, c, d in gl:
        adds.append(box(a, c, b, d, P.LID_FLOOR_IN - 0.1, top))
    adds.append(box(xa, xa + guide_len, y0, y1, P.LID_FLOOR_IN - 0.1, floor_top))
    # the 45-degree taper from the guide out to the full tunnel, on both walls and the floor
    for yy, yw in ((y0 + side, y0), (y1 - side, y1)):
        adds.append(cq.Workplane('XY').polyline([(xa + guide_len, yy), (xa + guide_len + side, yw),
                                                 (xa + guide_len, yw)]).close()
                    .extrude(top - P.LID_FLOOR_IN + 0.1).translate((0, 0, P.LID_FLOOR_IN - 0.1)))
    rise = floor_top - P.LID_FLOOR_IN
    adds.append(xz_prism([(xa + guide_len, P.LID_FLOOR_IN - 0.1), (xa + guide_len + rise, P.LID_FLOOR_IN - 0.1),
                          (xa + guide_len, floor_top)], y0, y1))
    mouth = box(joint.CAV[1] - P.JOINT['lip'] - P.JOINT['clr'] - 0.5, P.OUT_X1 + 1, y0, y1, P.LID_FLOOR_IN, P.SEAM + 1)
    L = T['lead']
    lead = rrect_x(P.OUT_X1 - L, P.OUT_X1 + 1, P.J1_Y, T['z0'] + T['h'] / 2, T['w'] + 2 * L, T['h'] + 2 * L, T['r'] + L)
    lead = lead.intersect(box(P.OUT_X1 - L - 1, P.OUT_X1 + 1, y0 - L - 1, y1 + L + 1, P.LID_FLOOR_IN - 0.3, P.SEAM + 1))
    return adds, [mouth, lead], dict(guide=[round(xa, 3), round(xa + guide_len, 3)], guide_w=gw, guide_h=gh, axis_z=round(za, 3),
                                     floor_raised_to=round(floor_top, 3), tunnel_len=round(P.OUT_X1 - xa, 2))
