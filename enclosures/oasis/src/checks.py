"""The checks, run on the exported meshes (out/<size>/stl, board frame) with manifold3d. Each returns a dict with 'ok'.

  static        every printed part against every other part and against each component of the board, the glass, the
                FPC tail and the cell, at home. Designed contacts are taken out by zone: the springs' ridges (pressed
                against the board / their posts)
  corridor      nothing of the tub inside the panel's drop-in path (pocket outline, seam to the glass's back)
  seam_press    round 5: each crush rib on the tub's tongue stands into the back shell's groove wall
  front_keys    v4, Ian's rod keys: each tab turns about its flexure's pivot; on the TS365ZJ (Ian's boards) and the
                MJTP1117 (the board model's), with the board's slack, the print and the TS365's tip tolerance: the rest
                gap (never pre-pressed past the click), the travel and force to the click at the cap's middle, the
                flexure's strain at the switch's stop, where the nose meets the plunger; then each key (its tab, rod and
                cap) swept from rest to the worst stop against everything but its own switch's plunger
  keycaps       v4: the caps' snap (the barbs' interference, the tines' strain) and each cap seated on its tab
  caps_either_way  v6 round 3: each cap goes into its socket both ways round (reversible: the right hand's hold and the
                left's), and either way stays clear of the fixed plate through the key's sweep
  fpc           the tail's path against everything (it may pass the PCB only through the ribbon slot)
  usb           a plug mated in J1 (Rev 1.0 and Rev 1.02 heights), and slid out along the runway: nothing but air
  sidekeys      v6: the side keys (tabs of the T cover): rest, press, travel and strain on both boards, and the sweep
  board_screws  v6: the H3 / H4 screws' thread, tip and clearances, read off the built parts, and the board's play at its
                switch row
  cover_holds   v6: the longest stretch of the T cover's edge between two holds (arms, screws) on every wall, <= 25 mm
                unless no arm fits there
  usb           v6: also the plug's shell in the bezel's hole, and what shows through the port's opening
  far_screws    v4: the far screws' thread, tip and pilot, and their stack (head, boss, pillar) clear of the board
  battery_room  v4: the room behind the midplate in the board's notch, with the case shut (Ian: "the option of using a
                thicker battery")
  print         overhang area steeper than 45 degrees, per part in its print pose, off the bed
"""
import json
import math
from pathlib import Path

import numpy as np
import trimesh
import manifold3d as mf

import params as P
import hw
import joint
import panel
import midplate
import shape
import tub as T

EPS = 0.002              # mm3: below this an overlap is tessellation noise

# the bottom switches' envelopes (the 4.26 spec, before BOARD_DZ): housing ((y0, z0, y1, z1), half-width in x) and the
# plunger ((y0, z0, y1, z1), half-width); face = the plunger's face at rest; TS365ZJ tip tolerance -2.4..-2.0
SWITCH = {
    'M': dict(name='MJTP1117', housing=((-0.68, -4.49, 6.0, -0.19), 4.04), nub=((-1.92, -3.459, -0.68, -1.959), 1.44),
              face=-1.92, tip_tol=0.0, force=P.KEY_FORCE['M']),
    'T': dict(name='TS365ZJ', housing=((-1.65, -3.6, 6.0, 0.0), 3.65), nub=((-2.2, -3.05, -1.45, -1.05), 1.85),
              face=-2.2, tip_tol=0.2, force=P.KEY_FORCE['T']),
}


def mf_of(tm):
    m = mf.Manifold(mf.Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
    if str(m.status()).split('.')[-1] != 'NoError':
        raise ValueError(m.status())
    return m


def load(path):
    tm = trimesh.load(str(path), force='mesh', process=True)
    tm.merge_vertices()
    return tm


def cq_mf(wp, tol=0.02, ang=0.15):
    import cadquery as cq
    s = wp.val() if hasattr(wp, 'val') else wp
    vs, ts = s.tessellate(tol, ang)
    tm = trimesh.Trimesh([(v.x, v.y, v.z) for v in vs], ts, process=True)
    tm.merge_vertices()
    return mf_of(tm)


def box_mf(x0, x1, y0, y1, z0, z1):
    return mf.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def cyl_mf(x, y, z0, z1, d, n=48):
    return mf.Manifold.cylinder(z1 - z0, d / 2, d / 2, n).translate([x, y, z0])


def vol(m):
    return 0.0 if m.is_empty() else m.volume()


def bbox(m):
    b = m.bounding_box()
    return [round(v, 2) for v in b]


def board_parts():
    """{ref: Manifold} of every board component that meshes as a closed solid (the rest as their bounding boxes), the
    board where it sits as built: its rear face at BOARD_DZ, pushed onto the lid's posts by the springs."""
    out, boxed = {}, []
    for ref, shp in hw.solids().items():
        try:
            vs, ts = shp.tessellate(0.03, 0.25)
            tm = trimesh.Trimesh([(v.x, v.y, v.z) for v in vs], ts, process=True)
            tm.merge_vertices()
            m = mf_of(tm)
            if m.is_empty() or m.volume() <= 0:
                raise ValueError('empty')
            out[ref] = m.translate([0, 0, P.BOARD_DZ])
        except Exception:
            b = shp.BoundingBox()
            out[ref] = box_mf(b.xmin, b.xmax, b.ymin, b.ymax, b.zmin + P.BOARD_DZ, b.zmax + P.BOARD_DZ)
            boxed.append(ref)
    return out, boxed


def designed_zones():
    """Manifold of the zones where two parts are meant to overlap at home: the springs' ridges; v6: each side key's nose
    on its plunger (it rests SIDE_G0 into it: the flexure gives), each key cap's crush ribs in its socket; round 5: the
    tub's crush ribs in the back shell's groove wall; round 7: each far pillar's end in the T cover's boss's end (the 7.5's
    grids leave it 0.05 past it: the boss bears on it, the cover's far corners stand that proud until the screw draws
    them)."""
    z = []
    S = P.SPRING
    for x, y, ax, lands in midplate.spring_layout():
        hx, hy = (S['ridge_w'][0] / 2 + 0.3, S['w'] / 2 + 0.3) if ax == 'x' else (S['w'] / 2 + 0.3, S['ridge_w'][0] / 2 + 0.3)
        z.append(box_mf(x - hx, x + hx, y - hy, y + hy, P.PCB_FRONT - 0.6, P.MID_REAR + 0.01))
    for ref in P.SIDE_KEYS:
        n = hw.switch(ref)['nub']
        z.append(box_mf(n[0] - 0.4, n[1] + 0.4, n[2] - 0.3, n[3] + 0.3, n[4] + P.BOARD_DZ - 0.3, n[5] + P.BOARD_DZ + 0.3))
    for x in P.KEY_X:
        g = T.socket_geometry(x)
        z.append(box_mf(x - g['w'] / 2 - 0.3, x + g['w'] / 2 + 0.3, g['y'] - g['t'] / 2 - 0.3, g['y'] + g['t'] / 2 + 0.3,
                        g['z_end'] - 0.1, P.Z_FRONT + 0.01))
    z += [seam_rib_zone(w, a0, a1) for w, spans in joint.seam_rib_spans().items() for a0, a1 in spans]
    hx, hy = hw.hole('H5')                                # round 9: the H5 pin's crush ribs in the board's hole
    z.append(cyl_mf(hx, hy, P.BOARD_DZ - 0.05, P.BOARD_DZ + P.H5_PIN['top'] + 0.05, P.H5_PIN['rib_d'] + 0.1))
    st = shape.far_stack()
    if st['boss_overlap'] > 0:
        for x, y in shape.far_screws():
            z.append(cyl_mf(x, y, st['pillar_end'] - 0.01, st['boss_end'] + 0.01, P.FAR_PILLAR['d'] + 0.1))
    out = z[0]
    for q in z[1:]:
        out = out + q
    return out


def static(parts, brd, hwm):
    """Every printed part against every other, the board's components and the held hardware."""
    zones = designed_zones()
    names = list(parts)
    res, worst = [], 0.0
    def test(a, an, b, bn):
        nonlocal worst
        ba, bb_ = a.bounding_box(), b.bounding_box()
        if ba[3] < bb_[0] or bb_[3] < ba[0] or ba[4] < bb_[1] or bb_[4] < ba[1] or ba[5] < bb_[2] or bb_[5] < ba[2]:
            return
        ov = a ^ b
        v = vol(ov)
        if v <= EPS:
            return
        stray = vol(ov - zones)
        rec = dict(a=an, b=bn, overlap=round(v, 4), outside_designed=round(stray, 4), bbox=bbox(ov))
        res.append(rec)
        if stray > EPS:
            worst = max(worst, stray)
    for i, an in enumerate(names):
        for bn in names[i + 1:]:
            test(parts[an], an, parts[bn], bn)
        for ref, m in brd.items():
            test(parts[an], an, m, f'board:{ref}')
        for hn, m in hwm.items():
            test(parts[an], an, m, hn)
    return dict(ok=worst <= EPS, worst_stray_mm3=round(worst, 4), overlaps=res)


def seam_rib_zone(wall, a0, a1, grow=0.3):
    """A crush rib's zone (joint.seam_rib_spans): from the tongue's outer face to past the rib, the tongue's height, a0..a1
    along the wall, grown `grow` along it and up / down."""
    T, R = P.SEAM_TONGUE, P.SEAM_RIB
    w = joint.WALLS[wall]
    d0, d1 = T['t'] - 0.05, T['t'] + T['clr'] + R['proud'] + grow
    c0, c1 = sorted((w['face'] + w['out'] * d0, w['face'] + w['out'] * d1))
    z0, z1 = P.Z_SEAM - T['h'] - grow, P.Z_SEAM + grow
    if w['run'] == 'y':
        return box_mf(c0, c1, a0 - grow, a1 + grow, z0, z1)
    return box_mf(a0 - grow, a1 + grow, c0, c1, z0, z1)


def seam_press(parts):
    """Round 5 (Ian 2026-12-12: "improve its snap fit to the intermediate plate", the back shell): the tub's tongue runs
    clr off the back shell's groove all round (rounds 1-4: nothing held the two together but the screws), so each crush
    rib on its outer face (joint.seam_rib_spans) must stand into the groove's outer wall. Per rib, the tub inside the
    back shell there: its depth square to the wall (at least 0.08) and its height along Z (at least 0.25 over the
    groove's straight side). Round 4's tub has no rib: no overlap, it fails. Round 7's verifier: and at least min_ribs
    of them (round 6's count): trimming the runs at the corners left the 5.76 with 17 of its 21, and every rib it did
    keep still pressed."""
    T, R = P.SEAM_TONGUE, P.SEAM_RIB
    tub, back = parts['tub'], parts['back']
    recs, n_ok, n = [], 0, 0
    for wall, spans in joint.seam_rib_spans().items():
        w = joint.WALLS[wall]
        for a0, a1 in spans:
            n += 1
            ov = tub ^ back ^ seam_rib_zone(wall, a0, a1)
            v = vol(ov)
            if v > EPS:
                b = bbox(ov)
                ax = 0 if w['run'] == 'y' else 1
                depth = b[ax + 3] - b[ax]
                height = b[5] - b[2]
            else:
                depth = height = 0.0
            good = depth >= 0.08 and height >= 0.25
            n_ok += good
            recs.append(dict(wall=wall, at=round((a0 + a1) / 2, 2), overlap_mm3=round(v, 4), depth=round(depth, 3),
                             height=round(height, 3), ok=good))
    return dict(ok=n >= R['min_ribs'] and n_ok == n, ribs=n, min_ribs=R['min_ribs'], ribs_pressing=n_ok,
                designed_proud=R['proud'], tongue_clr=T['clr'],
                least_depth=min((r['depth'] for r in recs), default=0.0), ribs_detail=recs)


def corridor(tub_m):
    x0, x1, y0, y1 = P.POCKET
    path = box_mf(x0 + 0.01, x1 - 0.01, y0 + 0.01, y1 - 0.01, P.SEAM - 2, P.DISP_REAR - 0.05)
    v = vol(tub_m ^ path)
    return dict(ok=v <= EPS, tub_in_panel_path_mm3=round(v, 4))


def _key_pivot():
    """The tab's turn: the flexure (HINGE t over L from the hinge line) loaded at the cap's middle turns the rigid part
    about a point s_p from the flexure's end toward its root (a cantilever with an end load and moment: the point of the
    tab's line that does not move), on the flexure's mid-plane. Returns the numbers the key checks use."""
    import keycaps
    H = P.HINGE
    L = H['L']
    y_e = P.KEY_HINGE - L
    x0, x1, y0, y1 = keycaps.plan(P.KEY_X[0])
    y_press = (y0 + y1) / 2
    a = y_e - y_press
    s_p = L * (L / 3 + a / 2) / (L / 2 + a)
    yp, zp = y_e + s_p, P.Z_FRONT - H['t'] / 2
    _, _, yf = T.rod_y()
    return dict(L=L, y_end=y_e, a=a, yp=yp, zp=zp, y_press=y_press, y_free=P.KEY_FREE,
                arm_nose=zp - P.NOSE_Z, scrub=yp - yf, arm_press=yp - y_press, arm_free=yp - P.KEY_FREE)


def _turn(m, piv, theta):
    """Turn a manifold about the key's pivot axis (along X) by theta (radians, + = pressed: the free end goes -Z)."""
    return m.translate([0, -piv['yp'], -piv['zp']]).rotate([math.degrees(theta), 0, 0]).translate([0, piv['yp'], piv['zp']])


def _housing(x, kind):
    (y0, z0, y1, z1), hx = SWITCH[kind]['housing']
    return box_mf(x - hx, x + hx, y0, y1, z0 + P.BOARD_DZ, z1 + P.BOARD_DZ)


def _flexure_state(piv, theta, N, a_press):
    """The tab turned theta (the nose's push is h theta), the switch pushing back N along -Y with friction FRONT_MU N on
    the nose's slide, the press P at a_press beyond the flexure's end. The flexure (a cantilever from the hinge line,
    HINGE t thick, the tab's width) carries the press as shear F = P - mu N and the end moment M = a P - h N - d mu N
    (d: the nose's distance toward the free end from the flexure's end); its end turns theta = (F L^2/2 + M L) / EI.
    Returns (P, peak strain, the cap's travel at a_press): the peak moment is at one end of the flexure, max |M|,
    |M + F L|."""
    H = P.HINGE
    L, t = piv['L'], H['t']
    E = 3000.0
    EI = E * 2 * T.tab_half() * t ** 3 / 12
    h = piv['arm_nose']
    d = piv['y_end'] - T.rod_y()[2]
    mu = P.FRONT_MU
    Pp = (theta * EI / L + h * N + mu * N * (L / 2 + d)) / (L / 2 + a_press)
    F = Pp - mu * N
    M = a_press * Pp - h * N - d * mu * N
    m_peak = max(abs(M), abs(M + F * L))
    w_end = (F * L ** 3 / 3 + M * L ** 2 / 2) / EI
    return Pp, m_peak * (t / 2) / EI, w_end + theta * a_press


FLEX_LIMIT = dict(click=0.012, stop=0.022)   # PLA: the 4.26's flexure limit was 0.95 %, which this lever cannot meet (README)
# v5: a key resting on its switch (Ian 2026-12-11: "the rod should rest grazing on the buttons"): its load under 0.3 x the
# switch's least operating force (the 3.68's rest rule, its mechanics.preload_window), the plunger short of half its
# least click travel
REST_LIMIT = dict(load=0.3, pretravel=0.5)
REST_GRAZE = 0.10                             # v5: the nominal rest gap on the TS365ZJ, either way (Ian: "grazing");
                                              # round 9: 0.05 -> 0.10, the gap FRONT_GAP now leaves (params)
NOSE_IN_PLUNGER = 0.2                         # round 7: the nose inside the TS365ZJ's plunger a side, the board's slack taken
# round 9 (Ian 2026-12-14: the front keys still stick "when a lot of force is used"): limits set between round 8's keys and
# these; no test shows at what figure a key stops sticking
KEY_DRAG_MAX = 0.5                            # the nose's slide down the plunger per mm it pushes (round 8's 5.76: 0.87)
KEY_BACK_MIN = 0.9                            # N, the flexure's own pull on the nose at the switch's stop (round 8: 0.59, 0.65)


def _rest(piv, g, sw):
    """v5: the key at rest on its switch. g: the nose's gap to the plunger with the tab as printed (< 0: they overlap).
    An overlap is shared by the flexure, which turns the tab out (theta < 0; a pure moment h N, so the nose gives
    EI / (h^2 L) N per mm), and the switch's spring before its click, taken three ways: the softest (its least force at its
    nominal click travel: the most pre-travel), the nominal, and the stiffest (its most force at its least click travel:
    the most load and the most turn). -> {'soft' | 'nom' | 'stiff': (pre-travel mm, load N, theta rad)}."""
    if g >= 0:
        return {k: (0.0, 0.0, 0.0) for k in ('soft', 'nom', 'stiff')}
    h, L = piv['arm_nose'], piv['L']
    kf = 3000.0 * 2 * T.tab_half() * P.HINGE['t'] ** 3 / 12 / (h * h * L)
    f_lo, f_nom, f_hi = sw['force']
    out = {}
    for nm, ks in (('soft', f_lo / P.KEY_TRAVEL[1]), ('nom', f_nom / P.KEY_TRAVEL[1]), ('stiff', f_hi / P.KEY_TRAVEL[0])):
        x = kf * -g / (kf + ks)
        out[nm] = (x, ks * x, -(-g - x) / h)
    return out


def key_return(piv):
    """Round 9: what a front key has against sticking, on the TS365ZJ. drag: how far the nose slides down the plunger per mm
    it pushes (a nose that drags can wedge the plunger). spring_back: the flexure's own pull on the nose, pressed to the
    switch's stop, the switch giving nothing back (a jammed nose): what there is to free it. Round 8's keys fail it."""
    h, L = piv['arm_nose'], piv['L']
    kf = 3000.0 * 2 * T.tab_half() * P.HINGE['t'] ** 3 / 12 / (h * h * L)
    push = max(SWITCH['T']['face'] - T.rod_y()[2], 0.0) + P.KEY_TRAVEL[2]
    drag, back = piv['scrub'] / h, kf * push
    return dict(ok=bool(drag <= KEY_DRAG_MAX and back >= KEY_BACK_MIN), drag_mm_per_mm=round(drag, 3), drag_max=KEY_DRAG_MAX,
                spring_back_N=round(back, 3), spring_back_min=KEY_BACK_MIN, tab_mm=round(P.KEY_HINGE - P.KEY_FREE, 2))


def front_keys(parts, brd, hwm):
    """v4, Ian's rod keys; v5, resting on the switch. Kinematics: the tab turns by theta about _key_pivot; the nose's face
    moves +Y by arm_nose x theta and slides toward the back by scrub x theta. For each switch (TS365ZJ, MJTP1117) the rest
    gap runs from nominal (v5: 0 on the TS365ZJ, the nose on its plunger) less (more) the board's slack (0.15: the H3/H4
    pins), the print (0.10) and the TS365's tip tolerance (0.20). Where they overlap, _rest shares it between the flexure
    and the switch's spring: the rest load and the pre-travel against REST_LIMIT, and the cap's raise at rest reported. The
    flexure (_flexure_state) carries the press as shear as well as turning: the press, the cap's travel from rest and the
    flexure's peak strain at the click (the cap pressed at its middle and at its free end) and at the switch's stop (or
    the nose's landing on the housing, whichever comes first); a hard 10 N press at the stop is reported. Limits (TS365ZJ,
    Ian's boards): the nominal click FLEX_LIMIT['click'], the worst stop FLEX_LIMIT['stop']. The nose's contact: its flat on
    the plunger's face from rest through the press (at least 0.3 of it). Sweep: each key (the tab's rigid part, its rod, its
    cap) turned from its most raised rest to the worst stop in steps, against everything but its own switch, whose housing
    envelopes (both types) it must miss but for the nose."""
    import keycaps
    piv = _key_pivot()
    H, L, a = P.HINGE, piv['L'], piv['a']
    h = piv['arm_nose']
    a_free = piv['y_end'] - P.KEY_FREE
    slack, pr = P.BOARD_SCREW['slack'], 0.10              # v6: the H3 / H4 screws (v5's tub pins: 0.15)
    ze, lo, hi = T.rod_z()
    _, yr_, yf = T.rod_y()
    nose_half = P.ROD['nose_w'] / 2
    rows, ok, th_worst, th_rest = {}, True, 0.0, 0.0
    for kind, sw in SWITCH.items():
        f_lo, f_nom, f_hi = sw['force']
        nub_lo, nub_hi = sw['nub'][0][1] + P.BOARD_DZ, sw['nub'][0][3] + P.BOARD_DZ
        g_nom = sw['face'] - yf
        gaps = dict(least=g_nom - slack - pr - sw['tip_tol'], nominal=g_nom, most=g_nom + slack + pr + sw['tip_tol'])
        rec = dict(switch=sw['name'], rest_gap_mm={k: round(v, 3) for k, v in gaps.items()})
        # round 7: the nose across x against the plunger (the board's slack sideways): inside it, the nose follows the
        # plunger into the housing's opening and only the rod's body (its shoulders, `nose` behind) can reach the housing
        rec['nose_inside_plunger_mm'] = round(sw['nub'][1] - slack - nose_half, 3)
        nose_inside = rec['nose_inside_plunger_mm'] >= 0
        res = {}
        offs = dict(least=-(slack + pr), nominal=0.0, most=slack + pr)
        for case, g in gaps.items():
            r = _rest(piv, g, sw)
            x_r, _, th_r = r['nom']
            th_rest = min(th_rest, r['stiff'][2])
            th_c = th_r if g < 0 else g / h                   # the nose meets the plunger (at rest when they overlap)
            th_click = th_c + (P.KEY_TRAVEL[1] - x_r) / h
            th_hard = (sw['housing'][0][0] + offs[case] - (yr_ - P.ROD['shoulder'])) / h
            if not nose_inside:
                th_hard = min(th_hard, (sw['housing'][0][0] + offs[case] - yf) / h)
            th_stop = min(th_c + (P.KEY_TRAVEL[2] - x_r) / h, th_hard)
            th_worst = max(th_worst, th_stop)
            Pm, em, tm = _flexure_state(piv, th_click, f_nom, a)
            Pf, ef, tf = _flexure_state(piv, th_click, f_nom, a_free)
            Ps, es, _ = _flexure_state(piv, th_stop, f_hi, a)
            # a hard 10 N press at the stop: the switch (or the housing) takes the rest of it
            H10 = (10.0 * (L / 2 + a) - th_stop * 3000.0 * 2 * T.tab_half() * H['t'] ** 3 / 12 / L) / (h + P.FRONT_MU * (L / 2 + piv['y_end'] - yf))
            _, e10, _ = _flexure_state(piv, th_stop, max(H10, f_hi), a)
            patch = []
            for th in (th_c, th_click, th_stop):
                dz = piv['scrub'] * th
                patch.append(round(min(hi - dz, nub_hi) - max(lo - dz, nub_lo), 3))
            rest = dict(gap_mm=round(g, 3), pretravel_mm=round(r['soft'][0], 3), load_N=round(r['stiff'][1], 3),
                        theta_deg=round(math.degrees(r['stiff'][2]), 2),
                        cap_raised_mm=dict(free_end=round(-r['stiff'][2] * (L / 2 + a_free), 3),
                                           middle=round(-r['stiff'][2] * (L / 2 + a), 3)))
            if g < 0:
                ok &= r['stiff'][1] < REST_LIMIT['load'] * f_lo and r['soft'][0] < REST_LIMIT['pretravel'] * P.KEY_TRAVEL[0]
            res[case] = dict(rest=rest,
                             click=dict(press_N_middle=round(Pm, 2), press_N_free_end=round(Pf, 2),
                                        travel_mm_middle=round(tm - th_r * (L / 2 + a), 3),
                                        travel_mm_free_end=round(tf - th_r * (L / 2 + a_free), 3),
                                        strain_pct_middle=round(100 * em, 3), strain_pct_free_end=round(100 * ef, 3)),
                             stop=dict(press_N=round(Ps, 2), strain_pct=round(100 * es, 3), theta_deg=round(math.degrees(th_stop), 2)),
                             hard_10N_strain_pct=round(100 * e10, 3),
                             nose_on_plunger_mm=dict(contact=patch[0], click=patch[1], stop=patch[2]))
            ok &= min(patch) >= 0.3
            if kind == 'T':
                if case == 'nominal':
                    ok &= em <= FLEX_LIMIT['click']
                ok &= es <= FLEX_LIMIT['stop']
        least = res['least']['rest']
        rec['never_clicked_at_rest'] = least['pretravel_mm'] < P.KEY_TRAVEL[0]
        ok &= rec['never_clicked_at_rest']
        if kind == 'T':                                       # v5: on Ian's boards the nose rests on the plunger (grazing)
            rec['rests_on_plunger_at_nominal'] = abs(gaps['nominal']) <= REST_GRAZE + 1e-9
            ok &= rec['rests_on_plunger_at_nominal']
            # round 7: on Ian's boards the nose meets the plunger only (NOSE_IN_PLUNGER a side, the board's slack taken)
            ok &= rec['nose_inside_plunger_mm'] >= NOSE_IN_PLUNGER
        rec['cases'] = res
        rows[kind] = rec
    # the sweep, per switch type: the key (its tab's rigid part, rod and cap) turned from its most raised rest (v5: a nose
    # that overlaps its plunger turns the tab out) to that switch's worst stop: the switch's own stop (0.45), or where the
    # rod's body (round 7: the nose sits inside the TS365ZJ's plunger and follows it; v4-v6's 5.2 nose landed on the
    # housing beside it) lands on the housing's face, the board away (+slack) as in that case. Against everything but its
    # own switch, and against its own housing all but the nose
    caps = {ref: parts[f'keycap-{ref}'] for ref in P.BOTTOM_SWITCHES if f'keycap-{ref}' in parts}
    hits = []
    n = 6
    yb, yr, _ = T.rod_y()
    n_ = P.ROD['nose'] + P.ROD['shoulder']
    sweep_to = {}
    for kind, sw in SWITCH.items():
        g_most = rows[kind]['rest_gap_mm']['most']
        th_stop = (g_most + P.KEY_TRAVEL[2]) / piv['arm_nose']
        th_hard = (sw['housing'][0][0] + slack + pr - (yr - P.ROD['shoulder'])) / piv['arm_nose']
        if rows[kind]['nose_inside_plunger_mm'] < 0:
            th_hard = min(th_hard, (sw['housing'][0][0] + slack + pr - yf) / piv['arm_nose'])
        sweep_to[kind] = min(th_stop, th_hard)
    th_worst = max(sweep_to.values())
    th_, tf_ = T.tab_half(), T.tab_free()
    for x, ref in zip(P.KEY_X, P.BOTTOM_SWITCHES):
        zone = box_mf(x - th_ - 0.01, x + th_ + 0.01, tf_ - 0.01, piv['y_end'], ze - 0.01, P.Z_FRONT + 0.01)
        key = parts['tub'] ^ zone
        if ref in caps:
            key = key + caps[ref]
        nose = box_mf(x - nose_half - 0.01, x + nose_half + 0.01, yr - P.ROD['shoulder'] - 0.02, yf + 0.02, lo - n_ - 0.02, hi + n_ + 0.02)
        rest_of_tub = parts['tub'] - box_mf(x - th_ - 0.02, x + th_ + 0.02, tf_ - 0.02, P.KEY_HINGE + 0.01,
                                            ze - 0.02, P.Z_FRONT + 0.02)
        others = {'tub': rest_of_tub, **{k: v for k, v in parts.items() if k not in ('tub', f'keycap-{ref}')}, **hwm}
        for r, m in brd.items():
            if r != ref:
                others['board:' + r] = m
        for i in range(n + 1):
            th = th_rest + (th_worst - th_rest) * i / n
            moved = _turn(key, piv, th)
            for nm, m in others.items():
                v = vol(moved ^ m)
                if v > EPS:
                    hits.append(dict(key=ref, theta_deg=round(math.degrees(th), 2), against=nm, overlap=round(v, 4),
                                     bbox=bbox(moved ^ m)))
        for kind, th_k in sweep_to.items():
            hous = _housing(x, kind).translate([0, slack, 0])
            body = key - nose
            for i in range(n + 1):
                th = th_rest + (th_k - th_rest) * i / n
                v = vol(_turn(body, piv, th) ^ hous)
                if v > EPS:
                    hits.append(dict(key=ref, theta_deg=round(math.degrees(th), 2), against=f'own housing ({SWITCH[kind]["name"]})',
                                     overlap=round(v, 4), bbox=bbox(_turn(body, piv, th) ^ hous)))
    ok &= not hits
    back = key_return(piv)
    ok &= back['ok']
    return dict(ok=ok, against_sticking=back, pivot=dict(y=round(piv['yp'], 3), z=round(piv['zp'], 3)),
                lever=dict(nose_per_rad=round(piv['arm_nose'], 3), scrub_per_rad=round(piv['scrub'], 3),
                           cap_middle_per_rad=round(piv['arm_press'], 3), ratio_nose_to_cap=round(piv['arm_nose'] / piv['arm_press'], 3)),
                flexure=dict(t=H['t'], L=L, limits_pct={k: 100 * v for k, v in FLEX_LIMIT.items()}),
                rest_limits=dict(load_frac_of_least_force=REST_LIMIT['load'], pretravel_frac_of_least_click=REST_LIMIT['pretravel']),
                switches=rows, sweep_from_deg=round(math.degrees(th_rest), 2),
                sweep_to_deg={SWITCH[k]['name']: round(math.degrees(v), 2) for k, v in sweep_to.items()},
                sweep_hits=hits[:20], sweep_hit_count=len(hits))


def keycaps_fit(parts):
    """v6 (Ian 2026-12-12: "the legs for the button caps are way too fragile"): each cap at home on its tab, its post in
    the socket (the only overlap with the tub is the crush ribs' designed interference: at most their volume), and the
    attachment's strength: the bending stress at the root of what holds the cap (its layers, which run across it: the cap
    prints face down) under a 5 N sideways knock on the cap's edge, against KNOCK_LIMIT (about half of PLA's layer
    strength). v4's two tines (0.95 x 1.1) fail it; the post passes."""
    import keycaps
    rows, ok = {}, True
    fit = keycaps.fit()
    S = P.KEY_CAP['post']
    rib_vol = 2 * len(S['ribs_x']) * fit['rib_interference'] * (S['rib_w'] - S['rib_h']) * (S['rib_len'] - P.KEY_CAP['socket']['mouth'])
    for ref in P.BOTTOM_SWITCHES:
        c = parts.get(f'keycap-{ref}')
        if c is None:
            continue
        v = vol(c ^ parts['tub'])
        rows[ref] = dict(icon=P.KEY_ICONS[ref], overlap_with_tub_mm3=round(v, 4), ribs_designed_mm3=round(rib_vol, 3))
        ok &= v <= rib_vol * 1.3 + EPS
    F, arm = 5.0, P.KEY_CAP['t'] + 0.6
    M_ = F * arm
    stress = dict(v6_post_MPa=round(M_ * (min(S['w'], S['t']) / 2) / fit['post_I_weak_mm4'], 2),
                  v4_tines_MPa=round(M_ * (1.1 / 2) / fit['v4_tines_I_mm4'], 2), limit_MPa=KNOCK_LIMIT)
    stress['ok_v6'] = stress['v6_post_MPa'] <= KNOCK_LIMIT
    stress['ok_v4'] = stress['v4_tines_MPa'] <= KNOCK_LIMIT
    ok &= stress['ok_v6'] and fit['rib_interference'] > 0 and min(fit['socket_walls'].values()) >= 0.5
    return dict(ok=bool(ok), caps=rows, fit=fit, knock_5N=stress)


KNOCK_LIMIT = 15.0              # MPa: about half the bond strength between printed PLA layers


def keycap_icons():
    """Round 7 (Ian 2026-12-13: "the button cap icons are too small to print right as the infill layer for
    multimaterial"): each icon as the face's first layers print it. Its strokes at least KEY_ICON_MIN stroke wide (what an
    opening by half of it takes away is under 0.05 mm2 a piece: the rounding of a corner, not a stroke), the filament-1
    gaps inside and round it at least KEY_ICON_MIN gap (the same test on the face less the icon), and at least
    KEY_ICON_MIN edge of filament 1 between it and the face's first layer (the cap's plan inside its 45-degree edge
    chamfer). v6's 0.7 strokes fail it."""
    import keycaps
    import shapely.geometry as sg
    M = P.KEY_ICON_MIN
    C_ = P.KEY_CAP
    rows, ok = {}, True

    def thin(g, r, near=None):
        rest = g.difference(g.buffer(-r, join_style=1).buffer(r, join_style=1))
        return [round(p.area, 3) for p in getattr(rest, 'geoms', [rest])
                if not p.is_empty and p.area >= 0.1 and (near is None or p.intersects(near))]
    for ref in P.BOTTOM_SWITCHES:
        xc = P.KEY_X[P.BOTTOM_SWITCHES.index(ref)]
        x0, x1, y0, y1 = keycaps.plan(xc)
        face = sg.box(x0, y0, x1, y1).buffer(-C_['r'], join_style=1).buffer(C_['r'], join_style=1).buffer(-C_['edge'], join_style=1)
        ic = keycaps.icon(ref)
        strokes = thin(ic, M['stroke'] / 2)
        gaps = thin(face.difference(ic), M['gap'] / 2, near=ic.buffer(0.05))
        edge = face.exterior.distance(ic)
        bx = ic.bounds
        r = dict(icon=P.KEY_ICONS[ref], area_mm2=round(ic.area, 2), size_mm=[round(bx[2] - bx[0], 2), round(bx[3] - bx[1], 2)],
                 thin_strokes_mm2=strokes, thin_gaps_mm2=gaps, edge_mm=round(edge, 3))
        r['ok'] = not strokes and not gaps and edge >= M['edge'] - 1e-6
        ok &= r['ok']
        rows[ref] = r
    return dict(ok=bool(ok), limits=M, stroke=C_['stroke'], icons=rows)


def thin_walls(out_dir):
    """Round 7 (Ian 2026-12-13: "The corners of the midframe that snap to the front plate are too thin/small and don't
    print right"): thin.scan on the back shell (each layer's mid-plane opened by a 0.8 disc). Gated: no thin feature within
    6 of a device corner's round in the seam's groove (the first 1.6 of the shell's print: round 6 left 0.16 there), and
    none narrower than FAR_WALL_MIN round the far posts (round 6: 0.21 beside J6, 0.34 beside the cell). The rest is
    listed (by design: the edge round's steps, the side keys' ledges, the spine's skin round the boss's bore)."""
    import thin
    f = thin.scan(Path(out_dir) / 'stl' / 'back.stl', 'max')
    corners = {k: thin.near(f, x, y, 6.0, z_max=1.6) for k, (x, y) in thin.corners().items()}
    posts = {f'{x:.2f},{y:.2f}': [q for q in thin.near(f, x, y, 4.5) if q['width'] is not None and q['width'] < FAR_WALL_MIN]
             for x, y in shape.far_screws()}
    used = {id(q) for v in corners.values() for q in v} | {id(q) for v in posts.values() for q in v}
    ok = not any(corners.values()) and not any(posts.values())
    return dict(ok=bool(ok), open_width=2 * thin.R_OPEN, seam_corners=corners, far_posts_under_min=posts,
                far_wall_min=FAR_WALL_MIN, elsewhere=[q for q in sorted(f, key=lambda q: q['width'] or 0) if id(q) not in used])


FAR_WALL_MIN = 0.45             # round 7: the far posts' walls (the spine's skin round the boss's bore is 0.5, as v4-v6)


def _cap_turned(cap, x, y):
    """The cap turned 180 degrees about its post's axis (the socket's centre line)."""
    return cap.translate([-x, -y, 0]).rotate([0, 0, 180]).translate([x, y, 0])


def caps_either_way(parts, sweep_deg, n=8):
    """v6 round 3 (Ian 2026-12-12: "You gotta make em reversible so that someone can hold the device left or right
    handed"). Each cap as drawn and turned 180 degrees about its post: it goes in if no material of the tub stands inside
    the socket's section where the post would be (the crush ribs bite into the socket's walls, outside that section).
    Both ways must go in (reversible), and each must leave the cap at least CAP_PLATE_CLR from the fixed plate (the tub
    but the key) through the key's whole sweep (sweep_deg: front_keys', the most raised rest to the worst stop). Round 1's
    caps went in turned round and sat on the plate (the 5.76's 0.18 past the slit at the chin; the 7.5's past the hinge);
    round 2's keyed caps went in one way only. Both fail it.
    v6 round 4 (Ian: "maybe leave some room so that they don't get stuck when pushed inward"): through the same sweep it
    also records the least gap to the slit's walls (the fixed skin round the key) of each cap and of the bare tab (its
    rigid part and rod: the flexure bends rather than turns), and the bare tab's least gap to the whole plate. Recorded,
    not gated: slice.py's slit_width_laid gates the slit as laid."""
    piv = _key_pivot()
    th0, th1 = (math.radians(v) for v in sweep_deg)
    ze, _, _ = T.rod_z()
    rows, ok = {}, True
    for x, ref in zip(P.KEY_X, P.BOTTOM_SWITCHES):
        cap = parts.get(f'keycap-{ref}')
        if cap is None:
            continue
        g = T.socket_geometry(x)
        pocket = box_mf(x - g['w'] / 2 + 0.005, x + g['w'] / 2 - 0.005, g['y'] - g['t'] / 2 + 0.005, g['y'] + g['t'] / 2 - 0.005,
                        g['z_end'], P.Z_FRONT - g['mouth'])
        in_socket = parts['tub'] ^ pocket                        # what of the tub stands where a post goes (v6 round 2: the key)
        th_, tf_ = T.tab_half(), T.tab_free()
        key = parts['tub'] ^ box_mf(x - th_ - 0.01, x + th_ + 0.01, tf_ - 0.01, piv['y_end'],
                                    ze - 0.01, P.Z_FRONT + 0.01)
        plate = parts['tub'] - box_mf(x - th_ - 0.02, x + th_ + 0.02, tf_ - 0.02, P.KEY_HINGE + 0.01,
                                      ze - 0.02, P.Z_FRONT + 0.02)
        walls = plate ^ box_mf(x - th_ - 3.0, x + th_ + 3.0, tf_ - 3.0, P.KEY_HINGE + 1.0,
                               P.LIP - 0.01, P.Z_FRONT + 0.1)
        rec = {}
        for name, c in (('as_drawn', cap), ('turned_180', _cap_turned(cap, x, g['y']))):
            ov = c ^ in_socket
            v = vol(ov)
            r = dict(goes_in=bool(v <= EPS))
            if v > EPS:
                b = ov.bounding_box()
                r.update(blocked_mm3=round(v, 3), blocked_depth_mm=round(b[3] - b[0], 3))
            else:
                least, least_w = None, None
                for i in range(n + 1):
                    th = th0 + (th1 - th0) * i / n
                    m = _turn(c, piv, th)
                    d = -vol(m ^ plate) if vol(m ^ plate) > EPS else m.min_gap(plate, 2.0)
                    least = d if least is None else min(least, d)
                    dw = m.min_gap(walls, 2.0)
                    least_w = dw if least_w is None else min(least_w, dw)
                r['least_gap_to_plate_mm'] = round(least, 3)
                r['least_gap_to_slit_walls_mm'] = round(least_w, 3)
                r['ok'] = bool(least >= P.CAP_PLATE_CLR)
                ok &= r['ok']
            rec[name] = r
        rec['reversible'] = all(rec[k]['goes_in'] and rec[k].get('ok', False) for k in ('as_drawn', 'turned_180'))
        ok &= rec['reversible']
        tp, tw = 9.0, 9.0
        for i in range(n + 1):
            m = _turn(key, piv, th0 + (th1 - th0) * i / n)
            tp = min(tp, -vol(m ^ plate) if vol(m ^ plate) > EPS else m.min_gap(plate, 2.0))
            tw = min(tw, m.min_gap(walls, 2.0))
        rec['bare_tab'] = dict(least_gap_to_plate_mm=round(tp, 3), least_gap_to_slit_walls_mm=round(tw, 3))
        rows[ref] = rec
    return dict(ok=bool(ok), clr_min_mm=P.CAP_PLATE_CLR, sweep_deg=list(sweep_deg), caps=rows,
                note='least_gap < 0: the cap is that many mm3 into the plate')


def fpc(parts, brd, hwm):
    f = hwm['fpc']
    hits = []
    for n, m in {**{k: v for k, v in parts.items()}, **{k: v for k, v in hwm.items() if k not in ('fpc', 'glass')}}.items():
        v = vol(f ^ m)
        if v > EPS:
            hits.append(dict(against=n, overlap=round(v, 4), bbox=bbox(f ^ m)))
    for r, m in brd.items():
        v = vol(f ^ m)
        if v > EPS:
            ov = f ^ m
            if r == 'J2' and ov.bounding_box()[1] >= P.J2_MOUTH_Y - 0.05:
                continue                                       # the contact end, plugged into J2: designed
            hits.append(dict(against='board:' + r, overlap=round(v, 4), bbox=bbox(ov)))
    reach = panel.reach()
    return dict(ok=not hits and reach['slack_mm'] >= 1.0, reach=reach, hits=hits)


def _plug(z_axis, x_shift=0.0, z_shift=0.0, boot=True, over_len=None):
    """A USB-C plug in J1 (tongue, overmold, and a 4 mm boot: past that the cable bends away from the back), moved x_shift
    out along +X and z_shift (negative: lifted out of the runway toward the back). The boot bends up the runway's ramp,
    so the way out is drawn without it. over_len: the rigid overmold's length (USB_PLUG's by default)."""
    U = P.USB_PLUG
    L = U['over_len'] if over_len is None else over_len
    import cadquery as cq
    from geom import rrect_x
    x_m = P.J1_MOUTH_X
    tongue = rrect_x(x_m - U['len'], x_m + 0.45, P.J1_Y, z_axis, U['w'], U['h'], 0.9)
    over = rrect_x(x_m + 0.45, x_m + 0.45 + L, P.J1_Y, z_axis, U['over_w'], U['over_h'], U['over_r'])
    plug = tongue.union(over)
    if boot:
        plug = plug.union(cq.Workplane('YZ').circle(1.9).extrude(4.0).translate((x_m + 0.45 + L, P.J1_Y, z_axis)))
    mv = (x_shift, 0, z_shift)
    return cq_mf(plug.translate(mv), tol=0.02, ang=0.2), cq_mf(over.translate(mv))


def _overmold_max(case, za):
    """The longest rigid overmold (USB_PLUG's section) that still slides its 7 mm out of J1 in the runway without touching
    the case, by bisection on the real parts (v3: the runway's rounded end counts)."""
    lo, hi = 10.0, 40.0
    for _ in range(14):
        mid = (lo + hi) / 2
        p, _ = _plug(za, 7.0, 0.0, boot=False, over_len=mid)
        if any(vol(p ^ m) > EPS for m in case.values()):
            hi = mid
        else:
            lo = mid
    return round(lo, 2)


def lead_tips(brd, hwm):
    """The board's through-hole leads against the glass's back: as modelled (J5's and J6's stand 1.81 / 1.56 proud and
    reach it), and trimmed to LEAD_TIP (the 4.26's rule: every lead cut to stand at most 0.75 proud)."""
    g = hwm['glass']
    clip = box_mf(-200, 400, -200, 400, -50, P.LEAD_TIP + P.BOARD_DZ)
    raw, trimmed = {}, {}
    for r, m in brd.items():
        v = vol(g ^ m)
        if v > EPS:
            raw[r] = round(v, 4)
        v2 = vol(g ^ (m ^ clip))
        if v2 > EPS:
            trimmed[r] = round(v2, 4)
    gap = round(P.DISP_REAR - (P.LEAD_TIP + P.BOARD_DZ), 3)
    return dict(ok=not trimmed, as_modelled_into_glass=raw, trimmed_into_glass=trimmed, trimmed_tip_to_glass_mm=gap)


def fitted_pads():
    """{ref: [(x, y, drill radius)]} of the DNP parts Ian fits (P.FITTED_DNP), from footprints.json."""
    out = {}
    for ref in P.FITTED_DNP:
        f = hw.footprints()[ref]
        fx, fy = f['cad']
        c, s = math.cos(math.radians(f['rot'])), math.sin(math.radians(f['rot']))
        out[ref] = [(fx + p['local'][0] * c + p['local'][1] * s, fy - (-p['local'][0] * s + p['local'][1] * c),
                     float(p['drill'][0]) / 2) for p in f['pads'] if p['drill']]
    return out


def fitted_dnp(parts):
    """The DNP parts Ian fits, which the board model leaves out: each lead, from the board's front face to its trimmed
    tip, misses the midplate, and the body on the board's back (w along x: SW6 lies so) misses every part."""
    rows, ok = {}, True
    front = P.LEAD_TIP - 0.75 + P.BOARD_DZ                      # the board's front face
    for ref, pads in fitted_pads().items():
        legs = [round(vol(parts['midplate'] ^ mf.Manifold.cylinder(P.LEAD_TIP + P.BOARD_DZ - front, r, r, 48)
                          .translate([x, y, front])), 4) for x, y, r in pads]
        w, h, d = P.FITTED_DNP[ref]
        cx, cy = sum(x for x, _, _ in pads) / len(pads), sum(y for _, y, _ in pads) / len(pads)
        body = box_mf(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, P.BOARD_DZ - d, P.BOARD_DZ - 0.01)
        into = {n: round(vol(body ^ m), 4) for n, m in parts.items() if vol(body ^ m) > EPS}
        good = all(v <= EPS for v in legs) and not into
        rows[ref] = dict(leads_into_midplate_mm3=legs, body_into_mm3=into, ok=good)
        ok &= good
    return dict(ok=bool(ok), parts=rows)


# ---- v6: the side keys, tabs of the T cover (sidekeys.py, sidekey_mech.py) -----------------------------------------------
SIDE_PRESS_MAX = 3.0            # N: a straight-down press on the key's edge clicks under this (Ian: easy to press)
SIDE_NUB_LEN = 1.24             # the MJTP1117's plunger, proud of its housing (the 4.26's keys.SWITCH: -1.92 to -0.68)


def _key_part(cover, ref, grow=0.0):
    """The moving part of a side key cut out of the T cover's mesh (its tab from the flexure's end, flank, rod, nose)."""
    import sidekeys
    return cover ^ box_mf(*sidekeys.zone(ref, grow=0.05 + grow))


def _key_turn(m, ref, theta, w=0.0):
    """The key in the flexure model's state (sidekey_mech: the tab is rigid from the flexure's end, which deflects w along
    +Z and turns theta, + = pressed: its edge toward the front, its nose inboard): turned theta about the flexure's end on
    its mid-plane, then moved w along +Z."""
    import sidekeys
    g = sidekeys.geometry(ref)
    xp = g['x_f1']
    zp = P.Z_BACK + P.SIDE_KEY['flex_t'] / 2
    phi = -g['side'] * math.degrees(theta)
    return m.translate([-xp, 0, -zp]).rotate([0, phi, 0]).translate([xp, 0, zp + w])


def side_key_row(ref):
    """One side key through the flexure model (side_keys, per key): (rec, ok). On the board model's MJTP1117 by every
    rule; and on the TS365ZJ Ian's boards carry (round 8), its plunger SIDE_TS365_PROUD past the model's (short, nominal,
    long): it clicks under SIDE_PRESS_MAX, board and print stacked either way, and at rest is never pressed (under its
    least force and least click travel). Its rod stands SIDE_ROD_ROOM or more from the model's plunger tip. Reported, not
    gated, for the TS365ZJ: the travel left at the stop, the edge's rise at rest and the hinge's strain under 10 N."""
    import sidekey_mech as M
    import sidekeys
    g = sidekeys.geometry(ref)
    G, gl, slack = g['gap'], g['ledge_gap'], P.SIDE_SLACK[ref]
    room = g['rod_room']
    rec = dict(board=g['board'], w=g['w'], gap_G=G, ledge_gap=gl, g0=g['g0'], slack=slack, rod_room=room,
               rod_room_needed=P.SIDE_ROD_ROOM, rod_room_ok=bool(room >= P.SIDE_ROD_ROOM))
    k = M.make_key(ref)
    r = M.evaluate(k, g['g0'], G, gl, slack, 0.0)
    rec['own_board'] = M.summary(r)
    click = r['cases']['typ']['corner_down']['click_N']
    okr = r['ok'] and click is not None and click <= SIDE_PRESS_MAX
    f = M.SW['TS365']
    rows = []
    for d in P.SIDE_TS365_PROUD:
        rt = M.evaluate(k, g['g0'] - d, G, gl, slack, 0.0, sw='TS365')
        t, w = rt['cases']['typ'], rt['cases']['worst']
        rest = M.rest(g['g0'] - d, k, f)
        ct, cw = t['corner_down']['click_N'], w['corner_down']['click_N']
        worst = rt['rest_worst']
        good = (ct is not None and cw is not None and max(ct, cw) <= SIDE_PRESS_MAX and worst['load'] < f[0]
                and worst['pre'] < M.TRAVEL[0])
        rows.append(dict(plunger_past_model=d, click_N=ct, click_N_worst=cw,
                         left_at_stop=(w['left_at_case_stop'], t['left_at_case_stop']), rest_load_N=rest['load'],
                         rest_load_N_worst=worst['load'], rest_pretravel_worst=worst['pre'],
                         edge_raised_mm=rest['raised'], hard_strain_pct=M.summary(rt)['hard10_strain_max'], ok=bool(good)))
        okr = okr and good
    rec['ts365zj'] = rows
    if ref in P.SIDE_REV103:
        other = '1.0' if g['board'] == '1.03' else '1.03'
        k2 = M.make_key(ref, other)
        r2 = M.evaluate(k2, g['g0'] + k2['g_shift'], G, gl, slack, 0.0)
        rec['other_board'] = dict(board=other, **M.summary(r2))
        if ref in P.SIDE_NOSE_REV103:
            okr &= r2['rest_worst']['pre'] < M.TRAVEL[0]               # rests short of its click on the old board
            rec['other_board']['gates'] = 'never clicked at rest'
        else:
            okr &= r2['ok']
    rec['ok'] = bool(okr and rec['rod_room_ok'])
    return rec, rec['ok']


def side_keys(parts, brd, hwm):
    """v6 (Ian 2026-12-12: "reactive more to force on the edge of the device with a hint of vertical force, more diagonal
    if anything ... a living spring printed in place"). Per key, on the board its nose is drawn for and (for SW1 and SW10,
    which Rev 1.03 / 1.04 moved: SIDE_REV103) on the other one, through sidekey_mech's flexure model: the rest (the nose
    into its plunger by up to SIDE_G0 less the board's slack SIDE_SLACK and the print SIDE_PRINT: the load and the
    pre-travel, against REST: 0.3 x the switch's least force, half its least click travel), the press to the click
    pressed straight down on the edge's corner, diagonally on it, diagonally on the flank and straight in on the flank,
    the travel left for the switch when the key first lands on a case stop (the flank on the notch's floor, the rod's
    foot on the ledge: REACH, the 4.26's), the flexure's strain at the click and under a hard 10 N press on each press
    point (the stops take the rest). On the other board (SW10's Rev 1.0) only 'never clicked at rest' gates; the rest is
    reported. Then each key swept from its most raised rest to its switch's stop and on to its case stop, against
    everything but its own switch (whose housing it must miss; its nose meets the plunger). v5's sliding keys moved along
    X only, so a straight-down press could not click them at any force (press_response: the old design fails it).
    Round 8 (side_key_row): every key is also modelled and swept on the TS365ZJ, its plunger SIDE_TS365_PROUD past the
    model's and its housing with it, and its rod stands SIDE_ROD_ROOM or more from the model's plunger tip (round 7's -X
    rods: 0.48, fail)."""
    import sidekey_mech as M
    import sidekeys
    rows, ok = {}, True
    for ref in P.SIDE_KEYS:
        rows[ref], okr = side_key_row(ref)
        ok &= okr
    # the sweep: the key in the model's own states, the most raised rest and every press (0.5 to 10 N on each press point)
    # with the board where the design puts it (g0) and where it lets the key travel furthest (g0 + slack + print); against
    # everything near it. A designed stop may only touch (<= TOUCH thick) where the model says it bears: the flank on the
    # notch's floor and the rod's foot on its ledge (both the back shell's), the nose on its switch's housing at the switch's
    # stop. The board's parts are checked in its g0 states only (the furthest-board states move the board, not the key).
    cover = parts['cover']
    hits, n_states = [], 0
    TOUCH = 0.03
    for ref in P.SIDE_KEYS:
        g = sidekeys.geometry(ref)
        zb = sidekeys.zone(ref, grow=0.05)
        near = box_mf(zb[0] - 3, zb[1] + 3, zb[2] - 3, zb[3] + 3, zb[4] - 3, zb[5] + 3)
        key = _key_part(cover, ref)
        against = {'cover (rest)': (cover - box_mf(*sidekeys.zone(ref, grow=0.25))) ^ near}
        for n, m in parts.items():
            if n != 'cover':
                against[n] = m ^ near
        for n, m in hwm.items():
            if n != 'fpc':
                against[n] = m ^ near
        board = {}
        for r_, m in brd.items():
            if r_ != ref:
                board['board:' + r_] = m ^ near
        sw = hw.switch(ref)
        s = g['side']
        bx = sw['body']
        # the housing's face: the plunger stands NUB_LEN proud of it (mechanical.json's 'nub' is only the 0.3 slice its
        # probe takes behind the tip; the board's STEP widens from 4.3 to 26 mm2 of section 1.27 behind SW1's tip)
        hx = sw['face'][0] - s * SIDE_NUB_LEN
        board['own housing'] = box_mf(*((bx[0], hx) if s > 0 else (hx, bx[1])), bx[2], bx[3], bx[4] + P.BOARD_DZ, bx[5] + P.BOARD_DZ)
        against = {n: m for n, m in against.items() if vol(m) > EPS}
        board = {n: m for n, m in board.items() if vol(m) > EPS}
        k = M.make_key(ref)
        f = M.SW['MJTP']
        G, gl, slack = g['gap'], g['ledge_gap'], P.SIDE_SLACK[ref]
        r0 = M.rest(g['g0'] - slack - P.SIDE_PRINT, k, f)
        states = [('rest, most raised', r0['theta'], r0['w'], [], True)]
        for case, gg in (('g0', g['g0']), ('far board', g['g0'] + slack + P.SIDE_PRINT)):
            for nm, at, dd in (('corner_down', 'c', 'down'), ('corner_diagonal', 'c', 'diagonal'),
                               ('flank_diagonal', 'f', 'diagonal'), ('flank_inward', 'f', 'inward'), ('hinge_down', 'm', 'down')):
                for Pn in (0.5, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0):
                    st_ = M.contact(k, Pn, at, M.DIRS[dd], max(gg, 0.0), G, gl, f)
                    if st_ is not None:
                        states.append((f'{nm} {Pn:g} N ({case})', st_['theta'], st_['w'], st_['stops'], case == 'g0'))
        # the TS365ZJ: at rest and pressed, its plunger d past the model's, its housing (checks.SWITCH 'T': the face
        # 0.55 behind the plunger's, 7.3 wide, z -3.6..0 as the bottom switches') in place of the MJTP1117's
        (y0_, z0_, y1_, z1_), hx_ = SWITCH['T']['housing']
        behind = y0_ - SWITCH['T']['face']
        for d in P.SIDE_TS365_PROUD:
            gg = g['g0'] - d
            face = g['x_tip'] + s * d - s * behind
            body = box_mf(*sorted((face, face - s * 6.0)), sw['face'][1] - hx_, sw['face'][1] + hx_,
                          z0_ + P.BOARD_DZ, z1_ + P.BOARD_DZ)
            fT = M.SW['TS365']
            rp = M.rest(gg, k, fT)
            states.append((f'rest, TS365ZJ {d} past', rp['theta'], rp['w'], [], body))
            for nm, at, dd in (('corner_down', 'c', 'down'), ('corner_diagonal', 'c', 'diagonal'),
                               ('flank_diagonal', 'f', 'diagonal'), ('flank_inward', 'f', 'inward'), ('hinge_down', 'm', 'down')):
                for Pn in (0.5, 1.0, 2.0, 3.0, 5.0, 7.5, 10.0):
                    st_ = M.contact(k, Pn, at, M.DIRS[dd], gg, G, gl, fT)
                    if st_ is not None:
                        states.append((f'{nm} {Pn:g} N (TS365ZJ {d} past)', st_['theta'], st_['w'], st_['stops'], body))
        for label, th, w, stops, with_board in states:
            n_states += 1
            moved = _key_turn(key, ref, th, w)
            mine = list(board.items()) if with_board is True else []
            if not isinstance(with_board, bool):                        # the TS365ZJ's body: with_board holds it
                mine = [(n, with_board if n == 'own housing' else m) for n, m in board.items()]
            for nm, m in list(against.items()) + mine:
                ov = moved ^ m
                v = vol(ov)
                if v <= EPS:
                    continue
                bb = bbox(ov)
                thick = round(min(bb[3] - bb[0], bb[4] - bb[1], bb[5] - bb[2]), 3)
                stop_ok = thick <= TOUCH and ((nm == 'back' and ('flank' in stops or 'ledge' in stops))
                                              or (nm == 'own housing' and 'switch' in stops))
                if not stop_ok:
                    hits.append(dict(key=ref, state=label, theta_deg=round(math.degrees(th), 2), w=round(w, 3), stops=stops,
                                     against=nm, overlap=round(v, 4), thick=thick, bbox=bb))
    ok &= not hits
    return dict(ok=bool(ok), model=dict(flex_t=P.SIDE_KEY['flex_t'], flex_L=P.SIDE_KEY['flex_L'], press_max_N=SIDE_PRESS_MAX,
                                        reach=list(M.REACH), rest=M.REST, hard_strain_limit_pct=2.2, click_strain_limit_pct=1.2),
                keys=rows, press_response=dict(
                    v6=dict(straight_down_on_edge_N=rows['SW4']['own_board']['typ_click_N']['corner_down'],
                            diagonal_on_edge_N=rows['SW4']['own_board']['typ_click_N']['corner_diagonal']),
                    v5=dict(straight_down_on_edge_N=None, note='v4/v5 keys slid along X on rails: a press with no X '
                            'component cannot move them; a 45-degree press needed F cos45 (1 - 0.3) >= 1.57 N: 3.2 N'),
                    ok_v6=rows['SW4']['own_board']['typ_click_N']['corner_down'] <= SIDE_PRESS_MAX, ok_v5=False),
                sweep_states=n_states, sweep_hits=hits[:20], sweep_hit_count=len(hits))


def _free_radius(m_local, x, y, z):
    """In the section of m_local at height z: how far (x, y) is from the material (0 inside it, inf where there is none)."""
    import shapely.geometry as sg
    g = sg.Polygon()
    for c in m_local.slice(z).to_polygons():
        if len(c) >= 3:
            g = g.symmetric_difference(sg.Polygon(c))
    if g.is_empty:
        return math.inf
    p = sg.Point(x, y)
    return 0.0 if g.contains(p) else g.distance(p)


def _axis_edge(m_local, x, y, z0, z1, pred, step=0.05, tol=0.002):
    """The first z from z0 toward z1 where pred(free radius) holds: walked in step, bisected to tol; None if nowhere."""
    n = int(abs(z1 - z0) / step) + 1
    s = 1 if z1 > z0 else -1
    prev = None
    for i in range(n + 1):
        z = z0 + s * min(i * step, abs(z1 - z0))
        if pred(_free_radius(m_local, x, y, z)):
            if prev is None:
                return z
            lo, hi = prev, z
            while abs(hi - lo) > tol:
                mid = (lo + hi) / 2
                if pred(_free_radius(m_local, x, y, mid)):
                    hi = mid
                else:
                    lo = mid
            return hi
        prev = z
    return None


def board_screw_stack_measured(parts, st=None):
    """v6 verifier (B4): the H3 / H4 stack read off the built parts along each screw's axis, not lid.board_screw_stack()'s
    numbers: the head's seat (the grip's counterbore floor: where the free radius drops under the head's 1.9), the tip
    (the seat plus the screw's length), the thread (the length the core's r 1.0 cuts the cover's post, ahead of the
    0.8 taper), the tub's bore end (where the core next meets the tub past the board) and the tub's face over it."""
    st = st or {}
    L = P.BOARD_SCREW['L']
    TAPER = 0.8
    out = {}
    for ref in P.BOARD_SCREW_HOLES:
        x, y = hw.hole(ref)
        loc = {n: parts[n] ^ box_mf(x - 3, x + 3, y - 3, y + 3, P.Z_HUMP - 1, P.Z_FRONT + 1) for n in ('grip', 'cover', 'tub')}
        seat = _axis_edge(loc['grip'], x, y, P.Z_HUMP - 0.5, P.Z_HUMP + 6.0, lambda r: r < 1.9)
        if seat is None:
            out[ref] = dict(seat=None)
            continue
        tip = seat + L
        zs = np.arange(seat, tip - TAPER, 0.02) + 0.01
        fr = [_free_radius(loc['cover'], x, y, z) for z in zs]
        thread = round(0.02 * sum(1 for r in fr if r < 1.0), 2)
        blocked = round(0.02 * sum(1 for r in fr if r == 0.0), 2)        # the axis in plastic: no pilot there
        bore_end = _axis_edge(loc['tub'], x, y, tip - 3.0, P.Z_FRONT + 0.5, lambda r: r < 1.0)
        face = _axis_edge(loc['tub'], x, y, P.Z_FRONT + 0.5, tip, lambda r: r == 0.0)
        out[ref] = dict(seat=round(seat, 3), tip=round(tip, 3), thread=thread, blocked=blocked,
                        bore_end=None if bore_end is None else round(bore_end, 3),
                        tip_to_bore_end=None if bore_end is None else round(bore_end - tip, 3),
                        tip_to_face=None if face is None else round(face - tip, 3),
                        bore_end_to_face=None if face is None or bore_end is None else round(face - bore_end, 3))
    return out


def board_screws(parts, brd):
    """v6 (Ian 2026-12-12: "take advantage of [the two mounting holes beside the 4 buttons] so that positioning can become
    consistent"): the H3 / H4 screws, measured on the built parts (board_screw_stack_measured; lid.board_screw_stack is the
    design): the thread in the cover's post (>= THREAD_MIN), the axis never in plastic (a pilot all the way), the tip
    short of the tub's locating bore's end with FACE_WALL_MIN in front of it, the screw (a d2 core, its head d3.8) clear
    of every board part, and the board's play at its switch row: the screw's 2.0 shank in the board's 2.2 hole (0.10)
    where v5's tub pins (d1.9) left 0.15."""
    import lid
    st = lid.board_screw_stack()
    meas = board_screw_stack_measured(parts)
    hits = []
    for ref in P.BOARD_SCREW_HOLES:
        x, y = hw.hole(ref)
        core = cyl_mf(x, y, st['seat'], st['tip'], 2.0)
        head = cyl_mf(x, y, P.Z_HUMP, st['seat'], 3.8)
        for r, m in brd.items():
            for nm, s in (('core', core), ('head', head)):
                v = vol(s ^ m)
                if v > EPS:
                    hits.append(dict(screw=ref, part=nm, against='board:' + r, overlap=round(v, 4)))
        for n in ('grip', 'cover', 'back', 'midplate'):
            v = vol(head ^ parts[n])
            if v > EPS:
                hits.append(dict(screw=ref, part='head', against=n, overlap=round(v, 4)))
    play_v6 = round((2.2 - 2.0) / 2, 3)
    play_v5 = round((2.2 - P.PIN['d']) / 2, 3)
    stack_ok = all(m.get('seat') is not None and m['thread'] >= P.THREAD_MIN and m['blocked'] == 0
                   and m['tip_to_bore_end'] is not None and m['tip_to_bore_end'] > 0
                   and m['tip_to_face'] is not None and m['tip_to_face'] >= P.FACE_WALL_MIN for m in meas.values())
    ok = stack_ok and not hits and play_v6 <= P.BOARD_SCREW['slack'] + 1e-9
    return dict(ok=bool(ok), screw=f'M2 x {P.BOARD_SCREW["L"]:g} (H3, H4)', stack=st, measured=meas, hits=hits,
                board_play_at_switch_row=dict(v6=play_v6, v5=play_v5, limit=P.BOARD_SCREW['slack'],
                                              ok_v6=play_v6 <= P.BOARD_SCREW['slack'] + 1e-9,
                                              ok_v5=play_v5 <= P.BOARD_SCREW['slack'] + 1e-9))


def board_held(parts):
    """Round 9 (Ian 2026-12-14: pressing a side key at either end "shifts positioning of the board enough to cause problems
    for the other side"): the T cover's H5 pin, read off the built cover, holds the board in its 2.2 hole. Round it, every
    3 degrees, the pin's radius at its mid height: at least three crests past the hole's radius by BITE, no half turn
    without one (so no way the board can slide), and the core between them clear of the hole by CLEAR (it goes in). Round
    8's d2.0 pin has no crest: it left the board 0.1 to slide."""
    import shapely.geometry as sg
    import lid
    BITE, CLEAR = 0.05, 0.10
    H = P.H5_PIN
    x, y = hw.hole('H5')
    z0, z1 = lid.POST_TOP['H5'], lid.lid_z(H['top'] + P.BOARD_DZ) - H['cone']
    z = (z0 + z1) / 2
    loops = [sg.Polygon(p) for p in parts['cover'].slice(z).to_polygons() if len(p) > 2]
    pin = [p for p in loops if p.is_valid and p.distance(sg.Point(x, y)) < 0.01 and p.area < 8.0]
    if not pin:
        return dict(ok=False, why='no pin at H5', z=round(z, 3))
    edge = pin[0].exterior
    radii = []
    for k in range(120):
        a = math.radians(3 * k)
        ray = sg.LineString([(x, y), (x + 3 * math.cos(a), y + 3 * math.sin(a))])
        hit = ray.intersection(edge)
        pts = [hit] if hit.geom_type == 'Point' else list(getattr(hit, 'geoms', []))
        radii.append(max((math.hypot(q.x - x, q.y - y) for q in pts), default=0.0))
    r_hole = H['hole_d'] / 2
    crest = [r >= r_hole + BITE for r in radii]
    n_crests = sum(1 for i in range(120) if crest[i] and not crest[i - 1])
    at = [3 * i for i in range(120) if crest[i]]
    widest = max((b - a for a, b in zip(at, at[1:] + [at[0] + 360])), default=360) if at else 360
    core = min(radii)
    ok = n_crests >= 3 and widest < 180 and core <= r_hole - CLEAR
    return dict(ok=bool(ok), pin_d_across=[round(2 * core, 3), round(2 * max(radii), 3)], hole_d=H['hole_d'], crests=n_crests,
                widest_gap_deg=widest, play_a_side_mm=round(max(r_hole - max(radii), 0.0), 3))


def cover_holds(parts):
    """v6 (Ian 2026-12-12: the T cover "still has some bowing and protruding especially on the perimeter between the two
    m2x8 screws"): along every wall the T cover sits on, the holds (latch arms, screws, far posts) and the longest
    stretch of the cover's edge between two of them. v5 had nothing along the far wall between its two far screws.
    Every wall gates (v6 verifier, B1: only the far wall did): a stretch longer than the limit fails unless no arm fits
    in it, its free runs between the keepouts (joint.cover_latch_keepouts) all shorter than an arm and its margins (the
    +X band over the reset hole and the USB port: the board puts SW11 and J1 1.9 mm apart there)."""
    import joint
    holds = {}
    walls = joint.back_walls()
    la = joint.cover_latches()
    ko = joint.cover_latch_keepouts()
    arm = P.SNAP['w'] + 2.0                            # an arm and its 1.0 margins each side (joint.cover_latches)
    fx = [x for x, y in shape.far_screws()]
    worst, no_room, fails = {}, [], []
    limit = 25.0
    for w, d in walls.items():
        a0, a1 = d['span']
        pts = sorted(la.get(w, []))
        if w == 'far':
            pts = sorted(pts + fx)
            a0, a1 = min(fx), max(fx)
        if w in ('band_l', 'band_r'):
            pts = sorted(pts + [P.FAR_Y])
        ends = [a0] + pts + [a1] if w not in ('far',) else pts
        gaps = [round(b - a, 2) for a, b in zip(ends, ends[1:])]
        holds[w] = dict(holds=pts, span=[round(a0, 2), round(a1, 2)], longest_gap=max(gaps) if gaps else None)
        worst[w] = max(gaps) if gaps else 0.0
        for a, b in zip(ends, ends[1:]):
            if b - a <= limit:
                continue
            # the free runs between the two holds' arms (each SNAP w / 2 from its centre) and the keepouts
            runs = joint._minus([(a + P.SNAP['w'] / 2, b - P.SNAP['w'] / 2)], sorted(ko[w]))
            room = max((r1 - r0 for r0, r1 in runs), default=0.0)
            rec = dict(wall=w, stretch=[round(a, 2), round(b, 2)], length=round(b - a, 2), largest_free_run=round(room, 2),
                       arm_needs=arm, keepouts=[[round(k0, 2), round(k1, 2)] for k0, k1 in sorted(ko[w]) if k1 > a and k0 < b])
            if room >= arm - 1e-9:
                fails.append(rec)
            else:
                no_room.append(rec)
    v5_far = round(max(fx) - min(fx), 2)
    return dict(ok=not fails, limit_mm=limit, walls=holds, far_gap_v6=worst['far'], far_gap_v5=v5_far,
                ok_v5=v5_far <= limit, longer_with_room=fails, longer_no_room=no_room)


def _ray_negx(m, org, win, x_from):
    """For rays along -X from x_from through the (y, z) points org: the x where each first meets the Manifold m (its
    largest x below x_from), -inf where it meets nothing. Only the triangles inside win (y0, y1, z0, z1) are tested: a
    2D point-in-triangle test in (y, z), then the plane's x there."""
    g = m.to_mesh()
    v = np.asarray(g.vert_properties)[:, :3]
    t = v[np.asarray(g.tri_verts)]
    y0, y1, z0, z1 = win
    keep = (t[:, :, 1].max(1) >= y0) & (t[:, :, 1].min(1) <= y1) & (t[:, :, 2].max(1) >= z0) & (t[:, :, 2].min(1) <= z1) \
        & (t[:, :, 0].min(1) < x_from)
    t = t[keep]
    out = np.full(len(org), -np.inf)
    if not len(t):
        return out
    a, b, c = t[:, 0], t[:, 1], t[:, 2]
    e1, e2 = b - a, c - a
    det = e1[:, 1] * e2[:, 2] - e1[:, 2] * e2[:, 1]
    ok = np.abs(det) > 1e-12
    a, e1, e2, det = a[ok], e1[ok], e2[ok], det[ok]
    for i0 in range(0, len(org), 200):
        p = org[i0:i0 + 200]
        dy = p[:, None, 0] - a[None, :, 1]
        dz = p[:, None, 1] - a[None, :, 2]
        u_ = (dy * e2[None, :, 2] - dz * e2[None, :, 1]) / det[None, :]
        w_ = (e1[None, :, 1] * dz - e1[None, :, 2] * dy) / det[None, :]
        inside = (u_ >= 0) & (w_ >= 0) & (u_ + w_ <= 1)
        x = a[None, :, 0] + u_ * e1[None, :, 0] + w_ * e2[None, :, 0]
        x = np.where(inside & (x < x_from), x, -np.inf)
        out[i0:i0 + 200] = x.max(1)
    return out


def usb_visible(parts, brd, step=0.25):
    """v6 (Ian 2026-12-12: "I'd rather the port itself were surrounded professionally across its entire opening"): rays
    along -X from outside, through every point of the port's opening in the wall (its width, the cover to the midplate):
    what each meets first. Only J1 (its mouth) and the case may show: any board part or the board itself showing fails.
    v5's notch showed the board's edge and its parts round J1."""
    u = shape.usb()
    ys = np.arange(u['y'] - u['half'] + 0.1, u['y'] + u['half'] - 0.05, step)
    zs = np.arange(P.LID_FLOOR_IN + 0.1, P.MID_REAR - 0.05, step)
    org = np.array([(y, z) for y in ys for z in zs])
    win = (u['y'] - u['half'] - 1.0, u['y'] + u['half'] + 1.0, P.LID_FLOOR_IN - 1.0, P.MID_REAR + 1.0)
    meshes = {}
    for n in ('cover', 'back', 'tub', 'midplate'):
        meshes['case:' + n] = parts[n]
    for r, m in brd.items():
        bb = m.bounding_box()                               # (x0, y0, z0, x1, y1, z1): only parts that reach the port
        if bb[3] < 50.0 or bb[1] > u['y'] + u['half'] + 2.0 or bb[4] < u['y'] - u['half'] - 2.0:
            continue
        meshes['board:' + r] = m
    best = np.full(len(org), -np.inf)                       # the first hit along -X from x 80: the largest x below it
    what = np.array(['nothing'] * len(org), dtype=object)
    for n, m in meshes.items():
        hx = _ray_negx(m, org, win, 80.0)
        better = hx > best
        best[better], what[better] = hx[better], n
    counts = {}
    for w_ in what:
        counts[w_] = counts.get(w_, 0) + 1
    bad = {k_: v for k_, v in counts.items() if k_.startswith('board:') and k_ != 'board:J1'}
    return dict(ok=not bad, rays=len(org), first_hit=counts, board_showing=bad)


def usb_hole_measured(cover_m):
    """The bezel's hole read off the T cover's mesh (not usb_hole()'s numbers): the cover's section at the bezel's
    mid-thickness (x), and from the hole's drawn centre the first material along +-y (at the centre's z) and +-z (at J1's
    y). An edge with no material within 6 mm is None (the hole is open there)."""
    import cover as C_
    import shapely.geometry as sg
    h = C_.usb_hole()
    xm = (h['bezel_x'][0] + h['bezel_x'][1]) / 2
    sec = cover_m.transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]).slice(xm)      # (x, y, z) -> (y, z, x): a (y, z) section
    g = sg.Polygon()
    for c in sec.to_polygons():
        if len(c) >= 3:
            g = g.symmetric_difference(sg.Polygon(c))
    yc, zm = P.J1_Y, (h['z'][0] + h['z'][1]) / 2

    def first(p0, p1, take):
        hit = g.intersection(sg.LineString([p0, p1]))
        if hit.is_empty:
            return None
        b = hit.bounds
        return round(take(b), 4)
    return dict(x=round(xm, 3),
                y=[first((yc, zm), (yc - 6, zm), lambda b: b[2]), first((yc, zm), (yc + 6, zm), lambda b: b[0])],
                z=[first((yc, zm), (yc, zm - 6), lambda b: b[3]), first((yc, zm), (yc, zm + 6), lambda b: b[1])])


def usb(parts, brd):
    """v2: the plug mated in J1 (Rev 1.0 and Rev 1.02 heights) clears the case. v6: the plug seated against the bezel (its
    overmold stops on it, bezel_short of full depth); drawn out along X until its shell clears the T cover's band (d_clear:
    the cover frames the port now, so a plug can't lift away as soon as its tongue leaves J1, v2-v5's 7 mm), then lifted out
    of the runway toward the back, it meets nothing; the shell to the bezel's hole on each flat (>= USB_FIT_MIN) at both J1
    heights with the board anywhere in its play, the cover at its home as printed (COVER_HOME_DZ), and the hole's top in
    print (+z, its first layer laid over air) >= USB_FIT_MIN + USB_ROOF_ALLOW; what shows through the opening (usb_visible)."""
    import cover as C_
    case = {'tub': parts['tub'], 'back': parts['back'], 'cover': parts['cover'], 'midplate': parts['midplate']}
    out = {}
    ok = True
    h = C_.usb_hole()
    hm = usb_hole_measured(parts['cover'])
    short = round(h['bezel_x'][1] - (P.J1_MOUTH_X + 0.45), 3)
    U = P.USB_PLUG
    slack = P.BOARD_SCREW['slack']
    d_clear = round(shape.band_x()[3] + 0.2 - (P.J1_MOUTH_X - U['len'] + short), 2)
    for rev, za in (('rev1.0', P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ), ('rev1.02', P.J1_Z + P.J1_REV102_DZ + P.J1_SEAT_DZ + P.BOARD_DZ)):
        plug, over = _plug(za, x_shift=short)
        hits = {}
        for n, m in case.items():
            v = vol(plug ^ m)
            if v > EPS:
                hits[n] = round(v, 4)
        for r, m in brd.items():
            if r == 'J1':
                continue
            v = vol(plug ^ m)
            if v > EPS:
                hits['board:' + r] = round(v, 4)
        home = P.COVER_HOME_DZ                     # the hole with the cover at its home as printed (the 7.5's: 0.05 back)
        if None in hm['y'] + hm['z']:
            flats = dict(y_minus=None, y_plus=None, z_minus=None, z_plus=None)
        else:
            flats = dict(y_minus=round((P.J1_Y - U['w'] / 2 - slack) - hm['y'][0], 3), y_plus=round(hm['y'][1] - (P.J1_Y + U['w'] / 2 + slack), 3),
                         z_minus=round((za - U['h'] / 2) - (hm['z'][0] + home), 3), z_plus=round(hm['z'][1] + home - (za + U['h'] / 2), 3))
        path = []
        for dx, dz in ((2.0, 0.0), (4.0, 0.0), (7.0, 0.0), (d_clear, 0.0), (d_clear, -3.0), (d_clear, -7.0), (d_clear, -12.0)):
            p2, _ = _plug(za, dx + short, dz, boot=False)
            hv = {n: round(vol(p2 ^ m), 4) for n, m in case.items() if vol(p2 ^ m) > EPS}
            path.append(dict(out_mm=dx, lift_mm=-dz, hits=hv))
        rec = dict(mated_hits=hits, shell_to_hole_mm=flats, path=path)
        rec['ok'] = not hits and all(not p_['hits'] for p_ in path) and None not in flats.values() \
            and min(flats.values()) >= P.USB_FIT_MIN - 1e-9 and flats['z_plus'] >= P.USB_FIT_MIN + P.USB_ROOF_ALLOW - 1e-9
        ok &= rec['ok']
        out[rev] = rec
    vis = usb_visible(parts, brd)
    out['visible'] = vis
    ok &= vis['ok']
    out['seats_short_of_full_depth_mm'] = short
    out['out_before_lift_mm'] = d_clear
    out['hole'] = h
    out['hole_measured'] = hm
    out['roof_min_mm'] = round(P.USB_FIT_MIN + P.USB_ROOF_ALLOW, 3)
    out['ok'] = bool(ok)
    return out


def far_screws(parts, brd):
    """v4: the far screws (shape.far_stack): at least THREAD_MIN of thread with the cover home and 0.3 open, the tip
    short of the pilot's end with FACE_WALL_MIN in front of it; the screw itself (a d2 core, its head d3.8) clear of the
    board, the glass and the cell, and inside plastic only where it should be (the cover's boss, the pillar).
    Round 7 (Ian: the screws "break off the posts"): a compression column. With the parts as drawn the T cover's boss's
    end meets the pillar's end (its overlap 0 to 0.1: the boss bears on it) and nothing of the back shell stands within
    bore_past of the boss's end or within the pillar's and the boss's clearances round them (the clamp goes boss ->
    pillar, not through the shell); the clearances at least FAR_CLR_MIN a side (Ian: "too tight for a gentle fit")."""
    st = shape.far_stack()
    F = P.FAR_PILLAR
    ok = st['thread'] >= P.THREAD_MIN and st['thread'] - 0.3 >= P.THREAD_MIN and st['tip_to_pilot_end'] > 0 \
        and st['tip_to_face'] - (P.Z_FRONT - st['pilot_end']) >= -1e-9
    column = {}
    hits = []
    for x, y in shape.far_screws():
        core = cyl_mf(x, y, st['seat'], st['tip'], 2.0)
        head = cyl_mf(x, y, P.Z_BACK, st['seat'], 3.8)
        for r, m in brd.items():
            for nm, s in (('core', core), ('head', head)):
                v = vol(s ^ m)
                if v > EPS:
                    hits.append(dict(screw=[x, y], part=nm, against='board:' + r, overlap=round(v, 4)))
        v = vol(head ^ parts['cover'])
        if v > EPS:
            hits.append(dict(screw=[x, y], part='head', against='cover (its counterbore)', overlap=round(v, 4)))
        # round 7, measured on the parts: the pillar's end (the tub's lowest material in a ring round the screw) against
        # the boss's end (the cover's highest), and each one's least gap to the shell beside it (radially: a slab of it)
        ring = cyl_mf(x, y, -20, 20, 3.6) - cyl_mf(x, y, -21, 21, 2.6)
        pe = (parts['tub'] ^ ring).bounding_box()[2]
        be = (parts['cover'] ^ ring).bounding_box()[5]
        slab_p = box_mf(x - 5, x + 5, y - 5, y + 5, pe + 0.3, P.Z_SEAM - 0.1)
        slab_b = box_mf(x - 5, x + 5, y - 5, y + 5, P.LID_FLOOR_IN + 0.1, be - 0.1)
        g_p = (parts['tub'] ^ cyl_mf(x, y, -20, 20, F['d'] + 0.4) ^ slab_p).min_gap(parts['back'] ^ slab_p, 1.0)
        g_b = (parts['cover'] ^ cyl_mf(x, y, -20, 20, F['boss_d'] + 0.4) ^ slab_b).min_gap(parts['back'] ^ slab_b, 1.0)
        row = dict(pillar_end=round(pe, 3), boss_end=round(be, 3), boss_overlap_mm=round(be - pe, 3),
                   pillar_clr_mm=round(g_p, 3), boss_clr_mm=round(g_b, 3))
        row['ok'] = -0.01 <= be - pe <= 0.11 and min(g_p, g_b) >= FAR_CLR_MIN - 0.01
        ok &= row['ok']
        column[f'{x:.2f},{y:.2f}'] = row
    ok &= not hits
    return dict(ok=ok, screw=f'M2 x {P.FAR_SCREW_L:g}', axes=shape.far_screws(), stack=st, column=column, hits=hits,
                grip_screws=dict(count=len(P.SCREWS), screw=f'M2 x {P.SCREW_L:g}', axes=[list(map(lambda v: round(v, 2), s)) for s in P.SCREWS]))


FAR_CLR_MIN = 0.3               # round 7: the far pillar's and boss's clearance in the back shell, a side


def battery_room(parts):
    """v4 (Ian: "remove the springs and slots for the battery ... I want the option of using a thicker battery as long as
    it fits with the case shut"): behind the midplate over (a) the 503035's footprint and (b) the board's whole notch
    (x 0..40 from the board's notch edge to the spine's end wall, BATT_CLR in from each), the nearest part toward the
    back: the room's thickness from the midplate's back is that less BATT_CLR. The stock cell is 5.18 thick."""
    out = {}
    y_end = P.TOP_IN                                           # the tub's inner face at the top (past it, its wall)
    regions = {'503035_footprint': (P.BATT['x'][0], P.BATT['x'][1], P.BATT['y'][0], P.BATT['y'][1]),
               'notch': (P.BATT['x'][0], 40.0 - P.BATT_CLR, 80.75 + P.BATT_CLR, y_end - P.BATT_CLR)}
    for name, (a, b, c, d) in regions.items():
        col = box_mf(a, b, c, d, -30.0, P.MID_REAR - 0.01)
        front = -30.0
        what = None
        for pn, m in parts.items():
            if pn.startswith('keycap') or pn.startswith('sidekey'):
                continue
            ov = col ^ m
            if vol(ov) > EPS:
                z = ov.bounding_box()[5]
                if z > front:
                    front, what = z, pn
        t = round(P.MID_REAR - front - P.BATT_CLR, 3)
        out[name] = dict(xy=[round(a, 2), round(b, 2), round(c, 2), round(d, 2)], footprint_mm=[round(b - a, 1), round(d - c, 1)],
                         thickness_mm=t, limited_by=what)
    stock = P.BATT['z'][1] - P.BATT['z'][0]
    return dict(ok=out['503035_footprint']['thickness_mm'] >= stock, stock_cell_mm=round(stock, 2), clr=P.BATT_CLR, rooms=out)


def print_overhangs(out_dir):
    res = {}
    for f in sorted((out_dir / 'print').glob('*.stl')):
        tm = load(f)
        n = tm.face_normals
        a = tm.area_faces
        z = tm.triangles_center[:, 2]
        down = n[:, 2] < -math.cos(math.radians(45)) - 1e-3
        off_bed = z > 0.5                                      # the first layers of an edge round step out by design
        flat = n[:, 2] < -0.999
        res[f.stem] = dict(overhang_mm2=round(float(a[down & off_bed].sum()), 1),
                           of_which_flat_bridges_mm2=round(float(a[flat & off_bed].sum()), 1),
                           height_mm=round(float(tm.bounds[1][2]), 2), volume_mm3=round(float(tm.volume), 1),
                           grams_pla=round(float(tm.volume) * 1.24e-3, 1))
    return res


def one_piece(parts):
    """Every printed part is one body (round 8: the far post's ring left a 1.3 mm2 scrap standing loose beside the 5.76's
    right screw, and nothing counted)."""
    rows = {n: len(m.decompose()) for n, m in parts.items()}
    return dict(ok=all(v == 1 for v in rows.values()), bodies=rows)


def run(out_dir):
    out_dir = Path(out_dir)
    stl = out_dir / 'stl'
    names = ['tub', 'back', 'cover', 'grip', 'midplate'] + [f'keycap-{r}' for r in P.BOTTOM_SWITCHES]
    parts = {n: mf_of(load(stl / f'{n}.stl')) for n in names}
    hwm = {'glass': mf_of(load(stl / 'glass.stl')), 'fpc': mf_of(load(stl / 'fpc.stl'))}
    try:
        hwm['battery'] = mf_of(load(stl / 'battery.stl'))
    except Exception:
        x0, x1 = P.BATT['x']; y0, y1 = P.BATT['y']; z0, z1 = P.BATT['z']
        hwm['battery'] = box_mf(x0, x1, y0, y1, z0, z1)
    brd, boxed = board_parts()
    res = {'board_parts_as_boxes': boxed}
    res['static'] = static(parts, brd, hwm)
    res['one_piece'] = one_piece(parts)
    res['corridor'] = corridor(parts['tub'])
    res['seam_press'] = seam_press(parts)
    res['front_keys'] = front_keys(parts, brd, hwm)
    res['keycaps'] = keycaps_fit(parts)
    res['keycap_icons'] = keycap_icons()
    fk = res['front_keys']
    res['caps_either_way'] = caps_either_way(parts, (fk['sweep_from_deg'], max(fk['sweep_to_deg'].values())))
    res['fpc'] = fpc(parts, brd, hwm)
    res['usb'] = usb(parts, brd)
    res['sidekeys'] = side_keys(parts, brd, hwm)
    res['board_screws'] = board_screws(parts, brd)
    res['board_held'] = board_held(parts)
    res['cover_holds'] = cover_holds(parts)
    res['far_screws'] = far_screws(parts, brd)
    res['thin_walls'] = thin_walls(out_dir)
    res['battery_room'] = battery_room(parts)
    res['lead_tips'] = lead_tips(brd, hwm)
    res['fitted_dnp'] = fitted_dnp(parts)
    res['print'] = print_overhangs(out_dir)
    (out_dir / 'checks.json').write_text(json.dumps(res, indent=1))
    return res
