"""Midplate: a flat 1 mm printed plate between the screen and the PCB.

  - backs the whole glass so touches and the battery never load it through a point
  - clicks into the tub (Rev K): four detent strips at its edges snap into pockets in the tub's
    walls, so the display, the midplate and the PCBA can go in as one stack and stay there
  - separates the battery from the glass
  - carries six bridge springs, each a straight strip with a ridge across it that rests on the PCB
    front face, and holds the screen against the bezel lip, taking up the panel's +-0.2 mm thickness
    tolerance (no foam, no tape)
It is opened in rounded bays round every group of through-hole leads that stands proud of the PCB
front, and in arced windows between them (midplate_look.py).
Printed screen side down; the springs are short bridges, so no supports are needed.
"""
import math
import cadquery as cq
import hw
import params as P
import midplate_look
import shapely.geometry as sg
from geom import box, rbox, zcyl, xz_prism, yz_prism
from body import usb

EDGE_CLR = 0.2
Y_BOTTOM = 9.6                   # above the PCB's FPC slot (5.65..7.15). 2.0 higher since 2026-12-04 (was 7.6), for more
                                 # room where the screen's ribbons fold under the glass and drop into the slot
CORNER_R = 2.0                   # the two bottom corners, tangent to the edge the latch notches leave
SPRING_L, SPRING_W, SPRING_T = 14.0, 3.0, 0.4
SPRING_SLOT = 0.5
NUB_H = 0.75                     # the ridge reaches 0.35 past the PCB front face at the nominal stack, which
                                 # centres the 0..0.6 take-up window over the panel's +-0.2 thickness
RIDGE = (2.4, 1.2)               # the ridge along the strip: at the strip, at its tip; it spans the strip's width.
                                 # 2.4 / 1.2 leaves a spring as stiff as the round nub d2.2 it replaces (beam model)
LEAD_CLR = 0.5
# Parts the board marks DNP that are fitted anyway, by hand or in a build run: their leads stand proud like any other
# through-hole lead, so they need holes too. SW6 is the BOOT button (6 x 3.5 x 4.3 mm through-hole tact switch,
# MJTP1243 footprint). Its legs come 1.9 proud of the PCB front, past the display's rear: they must be trimmed to
# P.LEAD_TIP like the other leads.
FITTED_DNP = ('SW6',)

# Spring centres (x, y, the axis the strip runs along). Every strip is straight, whole and on its own (2026-12-04): no
# lead hole bites into one and no two windows meet, so each slices as a plain bridge. Before, the two left springs ran
# into one crooked strip and the two right ones had lead holes cut through their sides, which printed as curves in
# mid-air. They hold the screen against the bezel lip and press the board back onto the lid's posts.
SPRINGS = [(8.0, 13.5, 'x'), (52.0, 13.5, 'x'),          # the bottom pair, under the lip
           (11.0, 61.0, 'y'), (19.0, 61.0, 'y'),          # left, side by side by the side keys
           (50.0, 70.0, 'y'), (44.0, 89.0, 'y')]          # right, by the side keys and toward the top
WINDOW_R = 0.7                                            # the springs' windows' plan corners


def tht_pads():
    """Every drilled pad with something in it (FITTED_DNP included): (x, y, radius) in the CAD frame."""
    out = []
    for f in hw.footprints().values():
        if f['dnp'] and f['ref'] not in FITTED_DNP:
            continue
        fx, fy = f['cad']
        rot = math.radians(f['rot'])
        back = f['layer'] == 'B.Cu'
        for p in f['pads']:
            if not p['drill'] or f['ref'].startswith('H'):
                continue
            try:
                if float(p['drill'][0]) < 0.6:      # thermal vias inside pads: nothing stands proud
                    continue
            except ValueError:
                pass
            lx, ly = p['local']
            # KiCad local coords: y down; footprint rotation is CCW in KiCad's y-down frame.
            kx = lx * math.cos(rot) + ly * math.sin(rot)
            ky = -lx * math.sin(rot) + ly * math.cos(rot)
            if back:
                pass  # pad positions are already in board coordinates after rotation
            x, y = fx + kx, fy - ky
            r = max(p['size'] or [1.0]) / 2
            out.append((x, y, r))
    return out


def outline():
    x0 = P.POCKET_X0 + EDGE_CLR
    x1 = P.POCKET_X1 - EDGE_CLR
    y1 = P.POCKET_Y1 - EDGE_CLR
    plate = rbox(x0, x1, Y_BOTTOM, y1, P.MID_REAR, P.DISP_REAR, 0.8)
    n = P.SNAP['notch']                  # the bottom corners, rounded from the bottom edge into the notched side edge
    for xe, s in ((x0, 1), (x1, -1)):
        cx, cy = xe + s * (n + CORNER_R), Y_BOTTOM + CORNER_R
        corner = box(min(xe - s, cx), max(xe - s, cx), Y_BOTTOM - 1, cy, P.MID_REAR - 1, P.DISP_REAR + 1)
        plate = plate.cut(corner.cut(zcyl(cx, cy, P.MID_REAR - 2, P.DISP_REAR + 2, 2 * CORNER_R)))
    u = usb()
    # the wall above the USB port is kept solid higher up (tub.usb_features' block); step the plate edge in there
    ow = P.OVERMOLD[0] + 2 * P.OVERMOLD_CLR
    plate = plate.cut(box(60.35, x1 + 1, u['yc'] - ow / 2 - 1.0, u['yc'] + ow / 2 + 1.0, P.MID_REAR - 1, P.DISP_REAR + 1))
    return plate


def spring(cx, cy, axis):
    """Window through the plate with a bridge strip across it and a ridge on the PCB side."""
    L, W = SPRING_L, SPRING_W
    wx, wy = (L, W + 2 * SPRING_SLOT) if axis == 'x' else (W + 2 * SPRING_SLOT, L)
    window = rbox(cx - wx / 2, cx + wx / 2, cy - wy / 2, cy + wy / 2, P.MID_REAR - 1, P.DISP_REAR + 1, WINDOW_R)
    sx, sy = (L + 1.0, W) if axis == 'x' else (W, L + 1.0)      # ends overlap the plate 0.5 mm
    strip = box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, P.MID_REAR, P.MID_REAR + SPRING_T)
    c = cx if axis == 'x' else cy                              # the ridge: a trapezoid along the strip, as wide as it
    b, a = RIDGE[0] / 2, RIDGE[1] / 2
    z0, z1 = P.MID_REAR - NUB_H, P.MID_REAR
    side = [(c - b, z1 + 0.01), (c + b, z1 + 0.01), (c + b, z1), (c + a, z0), (c - a, z0), (c - b, z1)]
    ridge = xz_prism(side, cy - W / 2, cy + W / 2) if axis == 'x' else yz_prism(side, cx - W / 2, cx + W / 2)
    return window, strip.union(ridge)


def plan_outline():
    """The plate's plan (shapely), as midplate_look lays its openings out in it."""
    x0, x1 = P.POCKET_X0 + EDGE_CLR, P.POCKET_X1 - EDGE_CLR
    y1 = P.POCKET_Y1 - EDGE_CLR
    r = 2.5
    plan = sg.box(x0, Y_BOTTOM, x1, y1).buffer(-r, quad_segs=24).buffer(r, quad_segs=24)
    ow = P.OVERMOLD[0] + 2 * P.OVERMOLD_CLR
    yc = usb()['yc']
    return plan.difference(sg.box(60.35, yc - ow / 2 - 1.0, x1 + 1, yc + ow / 2 + 1.0))


def look_openings():
    """[shapely Polygon]: the bays over the leads and the arced windows (midplate_look.openings) for this plate."""
    fps = hw.footprints()
    wins = [sg.box(a, c, b, d).buffer(-WINDOW_R, quad_segs=24).buffer(WINDOW_R, quad_segs=24)
            for a, b, c, d in spring_windows()]
    return midplate_look.openings(plan_outline(), SPRINGS, wins, SPRING_L,
                                  [tuple(fps[r]['cad']) for r in P.SNAP_POSTS], tuple(fps['H6']['cad']))


def plan_prism(poly, z0, z1):
    """A shapely polygon (its holes too) extruded from z0 to z1."""
    def wire(ring):
        return cq.Wire.makePolygon([cq.Vector(x, y, z0) for x, y in list(ring.coords)[:-1]], close=True)
    face = cq.Face.makeFromWires(wire(poly.exterior), [wire(r) for r in poly.interiors])
    return cq.Workplane('XY').add(cq.Solid.extrudeLinear(face, cq.Vector(0, 0, z1 - z0)))


def snap_posts():
    """The midplate's posts through the board's holes (params.SNAP_POSTS, style params.BOARD_SNAP['style']).

    'pole' (since 2026-10-23): a plain pin, d BOARD_SNAP['d'], from the tip (BOARD_SNAP['tip'], under the board's rear
    face) up through the plate, its tip edge rounded. It locates the board in X and Y; nothing holds it in Z until the
    lid is on, and with the lid on the lid's posts set Z as before.

    'barb' (Rev G-K): a two-finger snap with a barb that catches the rear face, so the PCBA clips onto the midplate
    before the lid goes on. It captures rather than clamps: the retaining face sits BOARD_SNAP['catch'] just under the
    board's rear face, so with the lid on the board still rests on the lid's posts and the barbs go slack. The midplate
    prints screen side down, so the retaining face is the overhang: 45 degrees, which is why the board comes off again
    with a firm pull.
    """
    B = P.BOARD_SNAP
    pole = B.get('style', 'barb') == 'pole'
    if not pole:
        rise = (B['crest'] - B['d']) / 2
        z_crest = B['catch'] - rise / math.tan(math.radians(B['face_deg']))       # widest point of the barb
        z_lead = z_crest - rise / math.tan(math.radians(B['lead_deg']))           # bottom of the lead-in cone
        assert z_lead > B['tip'] + 0.02, (z_lead, B['tip'])
    fps = hw.footprints()
    out = []
    for ref in P.SNAP_POSTS:
        cx, cy = fps[ref]['cad']
        p = zcyl(cx, cy, B['tip'], P.DISP_REAR, B['d'])      # through the plate (a barb finger roots at its front face)
        if pole:                                             # fillet the tip's edge (-Z end)
            p = p.faces('<Z').edges().fillet(B['tip_r'])
        else:
            p = p.union(cq.Workplane('XY', origin=(cx, cy, z_lead))               # lead-in cone
                        .circle(B['d'] / 2).workplane(offset=z_crest - z_lead).circle(B['crest'] / 2).loft())
            p = p.union(cq.Workplane('XY', origin=(cx, cy, z_crest))              # 45-degree retaining face
                        .circle(B['crest'] / 2).workplane(offset=B['catch'] - z_crest).circle(B['d'] / 2).loft())
            # one slot through post and plate, so the two halves can squeeze together on the way in
            r = B['crest'] / 2 + 0.1
            p = p.cut(box(cx - r, cx + r, cy - B['slot'] / 2, cy + B['slot'] / 2, B['tip'] - 0.1, P.DISP_REAR + 0.01))
        out.append(p)
    return out


def detents():
    """Rev K: the plate's four click-in strips (params.MID_DETENT). Each is the plate's edge, cut free
    by a slot behind it and across its tip, so it bends in the plate's plane; near its tip a bump stands
    `bump` past the edge, with a 45-degree lead on its front (bed-side) edge. Returns (cuts, adds, rows)."""
    D = P.MID_DETENT
    x0, x1 = P.POCKET_X0 + EDGE_CLR, P.POCKET_X1 - EDGE_CLR
    z0, z1 = P.MID_REAR - 1, P.DISP_REAR + 1
    cuts, adds, rows = [], [], []
    for wall, roots in D['spans'].items():
        s = 1 if wall == 'right' else -1
        xe = x1 if s > 0 else x0                                   # the plate's edge
        for ya in roots:
            yb = ya + D['len']
            xs = sorted((xe - s * D['w'], xe - s * (D['w'] + D['slot'])))
            cuts.append(box(xs[0], xs[1], ya, yb + D['tip_slot'], z0, z1))          # behind the strip
            xt = sorted((xe - s * (D['w'] + D['slot']), xe + s * 1.0))
            cuts.append(box(xt[0], xt[1], yb, yb + D['tip_slot'], z0, z1))          # across its tip
            b, L, ld = D['bump'], D['bump_len'], D['lead']
            yc = yb - L / 2 - 0.3
            plan = [(xe - s * 0.05, yc - L / 2), (xe + s * b, yc - L / 2 + b), (xe + s * b, yc + L / 2 - b), (xe - s * 0.05, yc + L / 2)]
            bump = cq.Workplane('XY').polyline(plan).close().extrude(P.MID_T).translate((0, 0, P.MID_REAR))
            lead = xz_prism([(xe + s * (b - ld), P.DISP_REAR + 0.01), (xe + s * (b + 0.01), P.DISP_REAR + 0.01),
                             (xe + s * (b + 0.01), P.DISP_REAR - ld - 0.01)], yc - L, yc + L)
            adds.append(bump.cut(lead))
            rows.append({'wall': wall, 'strip_y': [round(ya, 2), round(yb, 2)], 'bump_y': [round(yc - L / 2, 2), round(yc + L / 2, 2)],
                         'bump_x': round(xe + s * b, 3), 'edge_x': round(xe, 3), 'arm': round(yc - ya, 2)})
    return cuts, adds, rows


def spring_windows():
    """(x0, x1, y0, y1) of each spring's window through the plate (spring())."""
    out = []
    for cx, cy, axis in SPRINGS:
        wx, wy = (SPRING_L, SPRING_W + 2 * SPRING_SLOT) if axis == 'x' else (SPRING_W + 2 * SPRING_SLOT, SPRING_L)
        out.append((cx - wx / 2, cx + wx / 2, cy - wy / 2, cy + wy / 2))
    return out


# The plate left between a latch notch and an opening behind it. OrcaSlicer's classic walls (the stock CC2 process)
# drop a strip narrower than one line (0.42): read back, a 0.36 or 0.41 web printed in none of the plate's three lower
# layers. Where a notch would leave less, it runs on into the opening instead (2026-10-12).
MIN_WEB = 0.5
# A notch that ends less than MIN_WEB short of a detent strip's root on its wall (both Y-12 notches, 0.35 short of the
# Y-14.9 strips; left Y 83 and right Y 82.3, 0.45 short of theirs) is held at the strip's width (MID_DETENT w, 0.7,
# flush with the strip's inner edge, as every notch was before) over its last DETENT_HOLD. At the full 0.85 it left a
# 0.15 x 0.35 neck at the Y-14.9 strips' roots, and OrcaSlicer printed both strips as loops of their own, 0.155 from
# the plate's, in every layer (2026-10-12). Held, their lines touch the plate's (0.006) in layers 2-5 as on main
# (slice_check.latch_readback). The arm ends 0.3 short of its notch's end, so the step stands EDGE_CLR (the plate's
# play) past it and the arm meets only the 0.85 (lid_close's case with the plate shifted along the wall).
DETENT_HOLD = 0.1


def detent_holds(wall, y0, y1):
    """[(h0, h1, strip root y)]: the end of the notch (wall, y0, y1) held at MID_DETENT w (DETENT_HOLD above)."""
    return [(y1 - DETENT_HOLD, y1, ya) for ya in P.MID_DETENT['spans'].get(wall, []) if 0.0 <= ya - y1 < MIN_WEB]


def latch_notches():
    """The plate's edge steps back SNAP['notch'] where each latch arm's tip, which stands above the
    plate's rear face since Rev I, passes it. 0.85 since 2026-10-12 (was 0.7): the arms, bent inward by the tub's
    tongue on the way in, landed on the plate (params.SNAP, lid_close.py). Where a spring's window stands less than
    MIN_WEB behind a notch (the Y-102 spring's, 0.36 behind the right Y-100.3 notch), the notch runs on into the
    window over their common span. build() cuts the notches again after the adds, so no spring strip stands in one.
    Where a notch ends near a detent strip, its last DETENT_HOLD is held at the strip's width (detent_holds)."""
    import joint
    n = P.SNAP['notch']
    nh = min(n, P.MID_DETENT['w'])
    x0, x1 = P.POCKET_X0 + EDGE_CLR, P.POCKET_X1 - EDGE_CLR
    z0, z1 = P.MID_REAR - 1, P.DISP_REAR + 1
    out = []
    for wall, y0, y1 in joint.midplate_notches():
        xs = (x1 - n, x1 + 1) if wall == 'right' else (x0 - 1, x0 + n)
        yb = y1
        for h0, h1, _ in detent_holds(wall, y0, y1):
            yb = h0
            xh = (x1 - nh, x1 + 1) if wall == 'right' else (x0 - 1, x0 + nh)
            out.append(box(xh[0], xh[1], h0, h1, z0, z1))
        out.append(box(xs[0], xs[1], y0, yb, z0, z1))
        for wx0, wx1, wy0, wy1 in spring_windows():
            a, b = max(y0, wy0), min(y1, wy1)
            web = (x1 - n) - wx1 if wall == 'right' else wx0 - (x0 + n)
            if b > a and 0.0 <= web < MIN_WEB:
                xr = (wx1 - 0.1, x1 + 1) if wall == 'right' else (x0 - 1, wx0 + 0.1)
                out.append(box(xr[0], xr[1], a, b, z0, z1))
    return out


def build():
    plate = outline()
    dc, da, _ = detents()
    for c in latch_notches() + dc:
        plate = plate.cut(c)
    for poly in look_openings():                # the bays over the leads and the arced windows
        plate = plate.cut(plan_prism(poly, P.MID_REAR - 1, P.DISP_REAR + 1))
    adds = list(da)
    for cx, cy, ax in SPRINGS:
        w, s = spring(cx, cy, ax)
        plate = plate.cut(w)
        adds.append(s)
    adds += snap_posts()
    for s in adds:
        plate = plate.union(s)
    for c in latch_notches():                   # again: the Y-102 spring's strip ran on into its notch (2026-10-12)
        plate = plate.cut(c)
    for x, y, r in tht_pads():
        if P.POCKET_X0 < x < P.POCKET_X1 and Y_BOTTOM - 2 < y < P.POCKET_Y1:
            plate = plate.cut(zcyl(x, y, P.MID_REAR - 1, P.DISP_REAR + 1, 2 * (r + LEAD_CLR)))
    return plate.clean()


if __name__ == '__main__':
    m = build()
    print('midplate solids', len(m.solids().vals()), 'vol', round(m.val().Volume(), 1))
    cq.exporters.export(m, str(P.OUT / 'midplate.stl'), tolerance=0.03, angularTolerance=0.15)
