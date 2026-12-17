"""Front tub: Ian's "Top Plate" made into the front half of the case. Printed face down.

Kept from Ian's plate (hardware/plates/top-plate-<size>.step): the outline (the 5.76's top edge grown to hold the board,
see params.TOP_IN; v4: the 7.5's grown FAR_GROW for the far screws), its plan corners (v3: R5) and front edge, the window's
size (centred on the active area), the four key tabs' size and place (on the switches' X), the skin (1.2, his 1.1 rounded
to whole layers) and the walls beside the panel. v4: his keys as he drew them, a tab with a rod.

  keys     each tab is a flexure: the slit round it is 0.5 (0.1/0.2 fuse on the bed), its root is thinned to HINGE['t'] over
           HINGE['L'] so it bends there, and Ian's rod hangs from its rigid part. A press turns the tab about the flexure,
           so the rod's nose swings +Y onto the switch's plunger, which points -Y out of the board's bottom edge (v3's
           crank, filament rod and side gate are gone: archive/v3-crank). A socket from the tab's face into the rod
           takes a press-on key cap's solid post (keycaps.py; v6: v4's barbed tines are gone); round 3: the socket sits
           under the cap's middle (on the 7.5 in a boss beside the rod), so a cap goes on either way round
  inside   bosses at H3/H4 (v6: each with a locating bore for the board screw's tip; v1-v5: a pin), stops for the glass's
           FPC edge, a relief over the COG ledge,
           the inner chin wall the back shell locates on, two ribs between the keys, and (v4) a pillar at each of the
           spine's far corners for the far screws
  joint    the tongue on the walls' inner sliver at the seam (the back shell's groove takes it), the grip screws' bosses;
           round 5: crush ribs on the tongue's outer face, so the back shell presses on tight
Every surface that faces the screen inside is on the bed or a floor in the face-down print.
Round 5: the front's edge is R2.5 (was R1.6) over its 45-degree bed chamfer (params.FRONT_EDGE).
"""
import math

import cadquery as cq

import hw
import joint
import params as P
import shape
from geom import box, zcyl, xcyl, yz_prism, rrect_x


def tz(z):
    """z moved onto the face-down tub's layer grid (whole layers from the face)."""
    return P.Z_FRONT - round((P.Z_FRONT - z) / P.LAYER) * P.LAYER


def tz_up(z):
    """The first height on the face-down tub's layer grid at or above z (toward the face)."""
    k = math.floor((P.Z_FRONT - z) / P.LAYER + 1e-9)
    return P.Z_FRONT - k * P.LAYER


def tz_down(z):
    """The first height on the face-down tub's layer grid at or below z (toward the back)."""
    k = math.ceil((P.Z_FRONT - z) / P.LAYER - 1e-9)
    return P.Z_FRONT - k * P.LAYER


def outer_body(z0, z1, front=True):
    b = box(P.OUT_X0, P.OUT_X1, P.OUT_Y0, P.OUT_Y1, z0, z1).edges('|Z').fillet(P.CORNER_R)
    if front:
        # v3: the front's edge a 45-degree bed chamfer (the tub prints face down) rounded into the side
        F = P.FRONT_EDGE
        b = b.faces('>Z').edges().chamfer(F['chamfer'])
        zc = z1 - F['chamfer']
        b = b.edges(cq.selectors.BoxSelector((P.OUT_X0 - 1, P.OUT_Y0 - 1, zc - 0.01), (P.OUT_X1 + 1, P.OUT_Y1 + 1, zc + 0.01))).fillet(F['r'])
        return b
    return b.faces('<Z').edges().fillet(P.BACK_EDGE_R - 0.001)


def cavity():
    """The inside below the skin: the pocket (at the panel's width from the lip to the seam: it goes in from the back),
    the chin, and above the glass the room for J6 and the cell (5.76) up to TOP_IN, under the glass's level."""
    x0, x1, y0, y1 = P.POCKET
    zb = min(P.SEAM, P.Z_SEAM) - 2.0
    v = box(x0, x1, y0, y1, zb, P.LIP)
    v = v.union(box(x0, x1, P.BOT_IN, y0 + 0.01, zb, P.LIP))
    v = v.union(box(x0, x1, y1 - 0.01, P.TOP_IN, zb, tz(P.DISP_REAR - 0.1)))
    return v


def window():
    x0, x1, y0, y1 = P.WINDOW
    return box(x0, x1, y0, y1, P.LIP - 0.2, P.Z_FRONT + 0.2)


def ledge_relief():
    """The skin's underside over the glass's bare ledge (COG driver and the FPC's bond: never touch it) and the tail's
    first bend, across the glass's width."""
    y0, y1 = P.LEDGE_RELIEF['y']
    return box(P.POCKET[0], P.POCKET[1], y0, y1, P.LIP - 0.01, tz(P.LIP + P.LEDGE_RELIEF['depth']))


# ---- the keys -------------------------------------------------------------------------------------------
def _key_outline(xc, grow, y_hinge_ext=0.0):
    """Plan of the tab grown by `grow`, free-end corners R KEY_R + grow, square at the hinge."""
    w = 2 * (P.KEY_HALF + grow)
    y0 = P.KEY_FREE - grow
    y1 = P.KEY_HINGE + y_hinge_ext
    s = cq.Sketch().rect(w, y1 - y0).vertices('<Y').fillet(P.KEY_R + grow)
    return s, (xc, (y0 + y1) / 2)


def tab_half():
    """Round 7: the tab's half-width (Ian's KEY_HALF grown KEY_TAB_GROW into the slit)."""
    return P.KEY_HALF + P.KEY_TAB_GROW


def tab_free():
    """Round 7: the tab's free end (Ian's KEY_FREE grown KEY_TAB_GROW toward the chin)."""
    return P.KEY_FREE - P.KEY_TAB_GROW


def key_slit(xc):
    """The U-shaped slit round a tab, through the skin: the tab stays joined at its hinge line. Round 7: the opening is
    Ian's cap outline grown KEY_GAP (as round 4), the tab his outline grown KEY_TAB_GROW: a KEY_SLIT slit."""
    so, co = _key_outline(xc, P.KEY_GAP)
    si, ci = _key_outline(xc, P.KEY_TAB_GROW, y_hinge_ext=0.5)
    z0, z1 = P.LIP - 0.2, P.Z_FRONT + 0.2
    outer = cq.Workplane('XY', origin=(co[0], co[1], z0)).placeSketch(so).extrude(z1 - z0)
    inner = cq.Workplane('XY', origin=(ci[0], ci[1], z0 - 0.1)).placeSketch(si).extrude(z1 - z0 + 0.2)
    return outer.cut(inner)


def key_hinge_cut(xc):
    """The tab's root thinned from inside to HINGE['t'] over HINGE['L'] from the hinge line."""
    H = P.HINGE
    return box(xc - tab_half() - 0.01, xc + tab_half() + 0.01, P.KEY_HINGE - H['L'], P.KEY_HINGE,
               P.LIP - 0.5, P.Z_FRONT - H['t'])


def rigid_y():
    """(y0, y1): the tab's rigid part, from its free end to the flexure."""
    return P.KEY_FREE, P.KEY_HINGE - P.HINGE['L']


def rod_y():
    """(y_back, y_body, y_face): the rod's -Y face, its +Y face, and its nose's face (at rest)."""
    R = P.ROD
    yf = P.FRONT_CONTACT_Y
    return yf - R['t'], yf - R['nose'], yf


def rod_z():
    """(z_end, nose_lo, nose_hi): the rod's lower end (whole layers, toward the back) and its nose's flat."""
    R = P.ROD
    lo, hi = P.NOSE_Z - R['nose_flat'] / 2, P.NOSE_Z + R['nose_flat'] / 2
    return tz_down(lo - R['nose'] - R['below']), lo, hi


def rod(xc):
    """Ian's rod under the tab's rigid part (his 4.8 x 3.05), from the skin to rod_z's end, and its nose: a flat
    nose_flat tall with 45-degree flanks (the upper one an overhang the face-down print lays). The lower flank runs on
    to the rod's end: the rod's end, which swings toward the switch more than the nose does, stays behind it (it would
    meet the TS365ZJ's housing at the press's end). Round 7: the nose is ROD nose_w wide on the plunger's middle (the
    rod's body, `nose` behind it, the rod's width), so only the nose meets the switch, and only on its plunger."""
    R = P.ROD
    yb, yr, yf = rod_y()
    ze, lo, hi = rod_z()
    n, sh = R['nose'], R['shoulder']
    y_end = max(yf - (lo - ze), yb + 1.5)
    ys = yr - sh                                          # the body's face below the socket's floor
    z_cross = lo - (n + sh) * (lo - ze) / (yf - y_end)    # where the lower flank crosses it
    zs = socket_geometry(xc)['z_end'] - 0.2               # the step back starts under the socket's floor
    body = [(yb, P.LIP + 0.05), (yr, P.LIP + 0.05), (yr, zs), (ys, zs - sh), (ys, z_cross), (y_end, ze), (yb, ze)]
    nose = [(ys - 0.01, hi + n + sh + 0.01), (ys, hi + n + sh), (yf, hi), (yf, lo), (ys, z_cross), (ys - 0.01, z_cross - 0.01)]
    return (yz_prism(body, xc - R['w'] / 2, xc + R['w'] / 2)
            .union(yz_prism(nose, xc - R['nose_w'] / 2, xc + R['nose_w'] / 2)))


def cap_axis_y():
    """v6 round 3: the y of the key cap's post and socket: the middle of the largest plan the cap can have on the tab's
    rigid part (KEY_CAP inset from its free end, hinge_clr short of the flexure), or as near it as the rod lets the
    socket go toward the hinge (its +Y wall wall_y inside the rod's +Y face: the switch's side). The cap is symmetric
    about it (keycaps.plan), so it lies the same either way round."""
    C = P.KEY_CAP
    S = C['socket']
    y0, y1 = rigid_y()
    mid = ((y0 + C['inset']) + (y1 - C['hinge_clr'])) / 2
    _, yr, _ = rod_y()
    return min(mid, yr - S['wall_y'] - S['t'] / 2)


def socket_geometry(xc):
    """The key cap's socket (v6): a plain w x t pocket from the tab's face through the skin into the rod, `depth` deep
    (whole layers), its mouth chamfered `mouth` at 45 degrees (the first layers on the bed step out: no overhang). v6
    round 3: at cap_axis_y; where that is past the rod's -Y face (the 7.5), a boss under the tab holds it (boss: its
    -Y face, wall_y behind the socket, and its bottom, boss_floor below the socket's end, on the layer grid)."""
    S = P.KEY_CAP['socket']
    yb, yr, _ = rod_y()
    yc = cap_axis_y()
    z_end = tz(P.Z_FRONT - S['depth'])
    y_back = min(yb, yc - S['t'] / 2 - S['wall_y'])
    boss = None if y_back >= yb - 1e-9 else dict(y=[round(y_back, 3), round(yb, 3)], z_bot=round(tz_down(z_end - S['boss_floor']), 3))
    return dict(x=xc, y=yc, w=S['w'], t=S['t'], z_end=z_end, mouth=S['mouth'], boss=boss,
                walls=dict(x=round((P.ROD['w'] - S['w']) / 2, 3), y=round(min(yc - S['t'] / 2 - y_back, yr - yc - S['t'] / 2), 3)))


def socket_boss(xc):
    """v6 round 3: the boss that holds a socket the rod can't (socket_geometry boss), the rod's width, from the skin down
    to its bottom, joined to the rod's -Y face; None where the rod holds it."""
    g = socket_geometry(xc)
    if g['boss'] is None:
        return None
    (y0, y1), zb = g['boss']['y'], g['boss']['z_bot']
    return box(xc - P.ROD['w'] / 2, xc + P.ROD['w'] / 2, y0, y1 + 0.01, zb, P.LIP + 0.05)


def socket(xc):
    g = socket_geometry(xc)
    m = g['mouth']
    pocket = box(xc - g['w'] / 2, xc + g['w'] / 2, g['y'] - g['t'] / 2, g['y'] + g['t'] / 2, g['z_end'], P.Z_FRONT + 0.2)
    zf = P.Z_FRONT
    mouth = (cq.Workplane('XY', origin=(xc, g['y'], zf - m)).rect(g['w'], g['t'])
             .workplane(offset=m + 0.01).rect(g['w'] + 2 * m + 0.02, g['t'] + 2 * m + 0.02).loft())
    return [pocket, mouth]


def chin_ribs():
    """v4: a rib between SW9's and SW8's tabs and between SW3's and SW2's (the middle gap holds a screw's boss), from the
    inner chin wall to 0.5 off the board's edge, the skin to the inner chin wall's bottom: they stiffen the chin's skin,
    which v3's crank rail did."""
    out = []
    z0 = tz(P.Z_SEAM - 1.0)
    for i in (0, 2):
        x = (P.KEY_X[i] + P.KEY_X[i + 1]) / 2
        out.append(box(x - P.CHIN_RIB_T / 2, x + P.CHIN_RIB_T / 2, P.BOT_IN - 0.01, -0.5, z0, P.LIP + 0.01))
    return out


# ---- board location: bosses at H3 / H4 (v6: the board screws' tips locate in them) ------------------------------------
def board_pins():
    """A boss from the skin down to just over the board's front face at H3 and H4 (whole layers, at least 0.1 over it:
    the board floats there and the springs push it back onto the T cover's posts). v6: no pin; the board screw's shank
    comes through the board's hole into the boss's locating bore (board_screw_bores), which ties the tub to the board at
    its switch row."""
    out = []
    face = tz_up(P.PCB_FRONT + 0.1)
    for ref in P.BOARD_SCREW_HOLES + P.TUB_PIN_HOLES:
        x, y = hw.hole(ref)
        out.append(zcyl(x, y, face, P.LIP + 0.01, P.TUB_PIN_BOSS_D))
    return out


def board_screw_bores():
    """v6: the locating bore for each board screw's tip, from the boss's end to locate_end_wall under the face."""
    B = P.BOARD_SCREW
    face = tz_up(P.PCB_FRONT + 0.1)
    end = tz(P.Z_FRONT - B['locate_end_wall'])
    return [zcyl(*hw.hole(r), face - 1.0, end, B['locate_d']) for r in P.BOARD_SCREW_HOLES]


def glass_stops():
    """The glass's FPC edge rests against these (y), hanging from the skin to under the glass's back: everywhere along
    the edge but the tail's flare, the keys' tabs and the H3/H4 bosses."""
    import panel
    y1 = P.POCKET[2]
    y0 = y1 - 0.8
    z0 = tz(P.DISP_REAR - 0.45)
    fx0, fx1 = panel._flare_x(0.0)
    holes = [(fx0 - 0.6, fx1 + 0.6)]
    holes += [(x - P.KEY_HALF - P.KEY_GAP - 0.4, x + P.KEY_HALF + P.KEY_GAP + 0.4) for x in P.KEY_X]
    holes += [(hw.hole(r)[0] - 2.6, hw.hole(r)[0] + 2.6) for r in P.BOARD_SCREW_HOLES + P.TUB_PIN_HOLES]
    segs = joint._minus([(P.POCKET[0], P.POCKET[1])], sorted(holes))
    return [box(a, b, y0, y1, z0, P.LIP + 0.01) for a, b in segs if b - a > 2.0]


# ---- screws ------------------------------------------------------------------------------------------------
def screw_geometry():
    """(adds, cuts, numbers): the grip's screws (v4: five): a boss from SEAM to the skin round each, its pilot to
    FACE_WALL_MIN under the face, and a clearance bore up from the boss's end so the screw forms only about THREAD_TARGET
    of thread (the 4.26's relief)."""
    head = P.Z_HUMP + P.M2_HEAD_CB_DEPTH                     # v3: the heads sit in the grip
    tip = head + P.SCREW_L
    clear_top = tz(tip - P.SCREW_TIP - P.THREAD_TARGET)
    adds, cuts = [], []
    for x, y in P.SCREWS:
        adds.append(zcyl(x, y, P.SEAM, P.LIP + 0.01, P.SCREW_BOSS_D))
        cuts.append(zcyl(x, y, P.SEAM - 0.5, tz(P.Z_FRONT - P.FACE_WALL_MIN), P.M2_PILOT))
        cuts.append(zcyl(x, y, P.SEAM - 0.5, clear_top, P.M2_CLEAR))
    return adds, cuts, dict(head_seat=round(head, 3), tip=round(tip, 3), clear_top=round(clear_top, 3),
                            pilot_end=round(tz(P.Z_FRONT - P.FACE_WALL_MIN), 3),
                            thread=round(tip - P.SCREW_TIP - clear_top, 3),
                            thread_open_0p3=round(tip - 0.3 - P.SCREW_TIP - clear_top, 3),
                            tip_to_pilot_end=round(tz(P.Z_FRONT - P.FACE_WALL_MIN) - tip, 3),
                            tip_to_face=round(P.Z_FRONT - tip, 3))


def far_pillars():
    """(adds, cuts): v4, a pillar at each of the spine's far corners (shape.far_screws), from the tub's material (the
    5.76's ceiling over J6 and the cell, the 7.5's top wall) back to shape.far_stack's pillar_end, inside a bore in the
    back shell; its pilot, and the clearance relief at its end that leaves THREAD_TARGET of thread. Round 7: d 4.2, its
    end meets the T cover's boss (a compression column), and it is cut flat where it would reach over the glass's pocket
    (the 7.5: its axis stays where v4's d3.7 put it, tangent to the pocket)."""
    F = P.FAR_PILLAR
    st = shape.far_stack()
    adds, cuts = [], []
    r = F['d'] / 2
    for x, y in shape.far_screws():
        p = zcyl(x, y, st['pillar_end'], P.Z_FRONT - 1.0, F['d'])
        if y - r < P.POCKET[3]:
            p = p.intersect(box(x - r - 1, x + r + 1, P.POCKET[3], y + r + 1, st['pillar_end'] - 1, P.Z_FRONT))
        adds.append(p)
        cuts.append(zcyl(x, y, st['pillar_end'] - 1, st['pilot_end'], P.M2_PILOT))
        cuts.append(zcyl(x, y, st['pillar_end'] - 1, st['relief_top'], P.M2_CLEAR))
    return adds, cuts


# ---- the joint ------------------------------------------------------------------------------------------------
def seam_tongue():
    """v2: the tongue on the walls' inner sliver at the seam, into the back shell's groove (joint.seam_tongue_runs)."""
    prof = joint.seam_tongue_profile()
    return [joint.prism(w, a0, a1, prof) for w, segs in joint.seam_tongue_runs().items() for a0, a1 in segs]


def seam_ribs():
    """Round 5: the crush ribs on the tongue's outer face (joint.seam_rib_spans), pressed into the groove's outer side."""
    prof = joint.seam_rib_profile()
    return [joint.prism(w, a0, a1, prof) for w, segs in joint.seam_rib_spans().items() for a0, a1 in segs]


def inner_chin_wall():
    """v2: the chin wall's inner INNER_CHIN_T carried 1.0 behind the seam, just inside the back shell's chin wall, which
    it locates."""
    x0 = P.OUT_X0 + P.END_WALL_T + 0.25
    x1 = P.OUT_X1 - P.END_WALL_T - 0.25
    return [box(x0, x1, P.BOT_IN - P.INNER_CHIN_T, P.BOT_IN + 0.01, tz(P.Z_SEAM - 1.0), P.Z_SEAM + 0.01)]


def far_latch_reliefs():
    """v6: over each of the T cover's arms on the spine's far wall, a relief in the tub's top wall, which sits on that wall:
    the arm's lead-in tip stands 0.29 past the seam (the band and hump walls have no tub over them). It clears the arm's
    whole section (its inner face is 0.95 inside the wall's face; the 7.5's top wall runs 3 mm further in than the back
    shell's) and its barb's pocket, 0.25 round, from the seam to 0.15 past the arm's top. A recess in the tub's back face,
    a top surface in its face-down print."""
    pts = joint.shifted(joint.snap_profile()[0], z_root=P.LID_FLOOR_IN - 0.1)
    d_in = min(d for d, z in pts) - 0.25
    d_out = max(p[0] for p in joint.pocket_profile())
    z_top = max(z for d, z in pts) + 0.15
    prof = [(d_in, P.Z_SEAM - 0.5), (d_out, P.Z_SEAM - 0.5), (d_out, z_top), (d_in, z_top)]
    pl = P.LATCH_PLAY
    return [joint.bprism('far', c - P.SNAP['w'] / 2 - pl, c + P.SNAP['w'] / 2 + pl, prof)
            for c in joint.cover_latches().get('far', [])]


# ---- build -------------------------------------------------------------------------------------------------
def build():
    """The walls stop at the seam (Z_SEAM); the back shell carries the outside from there. The keys' rods, the screws'
    bosses and the far pillars stand behind it."""
    t = outer_body(P.Z_SEAM, P.Z_FRONT, front=True)
    t = t.cut(cavity())
    t = t.cut(window())
    t = t.cut(ledge_relief())
    s_adds, s_cuts, _ = screw_geometry()
    f_adds, f_cuts = far_pillars()
    adds = board_pins() + glass_stops() + s_adds + f_adds + seam_tongue() + seam_ribs() + inner_chin_wall() + chin_ribs()
    adds += [rod(x) for x in P.KEY_X]
    adds += [b for b in (socket_boss(x) for x in P.KEY_X) if b is not None]
    for a in adds:
        t = t.union(a)
    cuts = [key_slit(x) for x in P.KEY_X] + [key_hinge_cut(x) for x in P.KEY_X]
    cuts += [c for x in P.KEY_X for c in socket(x)] + s_cuts + f_cuts + board_screw_bores() + far_latch_reliefs()
    for c in cuts:
        t = t.cut(c)
    return t.clean()


def info():
    _, _, sc = screw_geometry()
    yb, yr, yf = rod_y()
    ze, lo, hi = rod_z()
    g = socket_geometry(P.KEY_X[0])
    return dict(screws=sc, far_screws=shape.far_screws(), far=shape.far_stack(),
                key=dict(free=round(P.KEY_FREE, 3), hinge=round(P.KEY_HINGE, 3), half=P.KEY_HALF, gap=P.KEY_GAP,
                         tab_grow=P.KEY_TAB_GROW, slit=P.KEY_SLIT, tab_half=round(tab_half(), 3), tab_free=round(tab_free(), 3),
                         hinge_t=P.HINGE['t'], hinge_L=P.HINGE['L'], rigid=[round(v, 3) for v in rigid_y()]),
                rod=dict(y=[round(yb, 3), round(yr, 3)], nose_face=round(yf, 3), z_end=round(ze, 3), nose=[round(lo, 3), round(hi, 3)],
                         nose_w=P.ROD['nose_w']),
                socket=dict(y=round(g['y'], 3), w=g['w'], t=g['t'], z_end=round(g['z_end'], 3), walls=g['walls'], boss=g['boss']))


if __name__ == '__main__':
    import time, json
    t0 = time.time()
    tub = build()
    v = tub.val()
    print(P.SIZE, 'solids', len(tub.solids().vals()), 'valid', v.isValid(), 'vol', round(v.Volume(), 1), f'{time.time() - t0:.1f}s')
    print(json.dumps(info(), indent=1))
