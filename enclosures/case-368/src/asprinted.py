"""As-printed read-backs of the closed case (2026-10-13, the x3 round): the tub, the lid and the midplate as sliced
(slice_check's slices, the CC2 presets), each layer's lines at their widths turned back into the CAD frame, and put
together where they really meet, which is not where the CAD puts them. slice_check runs them on every build; FAIL on
any makes slice_check exit 1.

  home      where the lid comes to rest pressed onto the tub. The slicer keeps a layer only if its mid-plane is inside
            the part, so the lid's rim and the tub's rim each print a little short of the parting plane, and so do the
            lid's board posts and the tub's bosses: the lid sits forward of CAD by the smaller of the two gaps (the
            3.68: 0.105 both ways, params.LID_HOME_DZ; the 4.26: -0.100, 0.1 behind it). Read at the rims and at the
            H3/H4 posts and bosses with a PCB_T board.
  board     (3.68, 2026-10-20) the room between the board and the tub's H3/H4 bosses with the lid at home: the bosses'
            faces less the lid's posts' tops (both as printed, the lid forward by `dz`) less the board. FAIL if the
            room with a board BOARD_PLUS (0.16, +10 %) thicker is under BOARD_ROOM_MIN (0.20): the board is then
            clamped between the lid and the tub 8.25 above the bottom screws, with no screw through it, and any
            extra thickness levers the lid open along its long sides. (main a55c3b1: 0.000 room, FAIL.)
  screws    every screw in params.SCREWS: in the lid, each head's seat (HEADS: the first layer over the counterbore
            that the head cannot pass, for a socket head cap and for a pan head) and the clearance hole; in the tub,
            the pilot's mouth (where the screw first meets plastic), its end (the solid cap in front of it), its laid
            diameter, and the front face. The parts list's screw (SCREW_L, under the head) on its seat with the lid at
            home: FAIL if a head stands proud of the lid's back as laid (its first layer's bed face), if it has less
            than SCREW_MIN_IN in the hole (at home and with SCREW_STANDOFF of the lid left open; from the shallower
            seat), if its tip is past the hole's end (it would drill the cap) or nearer the face than SCREW_FACE_MIN
            (from the deeper seat), or if the pilot is laid wider than SCREW_PILOT_MAX. (2026-10-13: the 3.68's bottom
            pair at H3/H4 had 2.0 mm in the hole, which no check read; they never bit. The same day Ian's screws
            turned out to be socket heads, which stood 0.2 proud of the 4.26's 1.8 deep counterbores.)
  overlap   the lid at home against the tub, and against the midplate on a nominal panel and on the thickest
            (PANEL_T_TOL: the plate sits that much nearer the lid). Two layers that share more than Z_SHARED of Z may
            not share more than OVERLAP_MM2 of plan: FAIL on any. Also the least Z gap from the lid up to the midplate
            (the backstops and the top rib, which printed 0.065 proud of their CAD top and met the plate first).
  latches   each latch's barb (lid) and pocket (tub) in the plane through its centre and LATCH_OFFSETS either side,
            as printed: the lift from home before a barb step meets a pocket step, its dead band; FAIL above
            LATCH_PLAY_MAX, or if a barb overlaps its pocket's wall at home (it could not drop in).

  usb       (2026-10-22) the USB-C port as printed against a plug in each board's socket: Rev 1.0's through-hole USB4085
            and Rev 1.02's SMD USB4105 (0.14 nearer the board), both 0.085 nearer the board than KiCad seats them, on the
            board's posts. The section is every layer's material from J1's mouth to the floor's face, the lid's at home,
            projected on the Y-Z plane: the hole as laid. A nominal plug shell (8.25 x 2.40, r 1.0) centred in the socket
            must clear the hole's four flats (board side, far side, each side) by USB_FIT_MIN (0.10) for both boards:
            FAIL otherwise. The corners (r 1.0 and a full stadium) are printed, not graded: a real plug's corner lies
            between. (main 7e4544c: the Rev 1.02 plug is 0.07 into the board-side edge in both cases, FAIL.)

  reset     (2026-12-05) the reset pinhole as printed, one hole for both reset switches: the tub's bore and the lid's
            guide (the lid at home) sectioned along the pin's way, and every straight pin of RESET_PINS tried at every
            angle they let through. FAIL if the guide is open over the pin, if a pin has no way in or cannot go in
            level, if at its worst angle less than RESET_MIN_ON of its width lands on the 1.0-1.03 boards' button or
            on the 1.04 board's, or if the lid comes within RESET_LED_MIN of the older boards' LED. (main 658f955:
            the guide is open and a 0.7 pin can miss either button, FAIL.)

The checks take each part as a list of layers [(zc, polygon)] in the CAD frame (slice_check.device_layers), so they
can be fed any slice (the 4.26's too: the screws and the latches need only its frames and its params' numbers). The
4.26 has the same module (case-426/src/asprinted.py, kept identical to this one): its slice_check reads the home and
the screws on every build."""
import math
import numpy as np
from shapely.geometry import Point, LineString

# the M2 heads the case takes, (head diameter, head height), both at their maximum: the first layer a head cannot
# pass is its seat, and its top (seat - height) may not stand proud of the back
HEADS = {'socket': (3.8, 2.0),       # ISO 4762 (DIN 912) socket head cap: dk 3.8, k 2.0 (Ian's screws)
         'pan': (4.0, 1.6)}          # ISO 7045 pan head: dk 4.0, k 1.6
SCREW_MIN_IN = 3.0         # mm of screw in the hole (1.5 d, thread-forming into PLA; the 4.26's H3/H4 have 3.6)
SCREW_STANDOFF = 0.3       # and still that much with the lid left this far open
SCREW_FACE_MIN = 0.8       # tip to the front face (four layers)
SCREW_PILOT_MAX = 1.75     # the pilot as laid (1.7 drawn; a wider one bites less)
PILOT_R = (0.5, 1.0)       # a layer is pilot if the axis is free by this much (0: solid cap; past it: air). 1.0, not 1.2
                           # (2026-10-23): the pilot lays at r 0.85 and an M2_CLEAR bore at r 1.19, so past 1.0 a layer is
                           # clearance, not pilot; at 1.2 the 4.26's top-screw relief read as pilot and failed on its laid 2.388
LAYER = 0.2
BOARD_PLUS = 0.16          # a board this much thicker than nominal (PCB_T +-10 %)
BOARD_ROOM_MIN = 0.20      # the least board-to-boss room at H3/H4 with that board
Z_SHARED = 0.02            # layers that share less Z than this touch, they do not overlap
OVERLAP_MM2 = 0.005
LATCH_PLAY_MAX = 0.05
LATCH_OFFSETS = (-1.0, 0.0, 1.0)      # along the wall from each latch's centre (the barb is 4.5 wide)


def _free_r(poly, x, y):
    """How far the point is from the layer's material (0 inside it)."""
    if poly.is_empty:
        return math.inf
    return poly.distance(Point(x, y))


def _covering(layers, x, y, r=0.0):
    """The layers with material within r of (x, y): [(zc, poly)]."""
    return [(z, g) for z, g in layers if _free_r(g, x, y) <= r]


def home(lid, tub, rim_points, posts=(), pcb_t=1.6):
    """The lid's as-printed home (its shift toward +Z from the CAD position) and how it was read. rim_points: (x, y)
    on the rims, where the lid's top layer meets the tub's last; posts: (x, y) on the lid's board posts and the tub's
    bosses that hold a pcb_t board between them."""
    rims = []
    for x, y in rim_points:
        lz = [z for z, _ in _covering(lid, x, y)]
        tz = [z for z, _ in _covering(tub, x, y)]
        if lz and tz:
            rims.append(round((min(tz) - LAYER / 2) - (max(lz) + LAYER / 2), 3))
    chain = []
    for x, y in posts:
        lz = [z for z, _ in _covering(lid, x, y) if z < 0.5]
        tz = [z for z, _ in _covering(tub, x, y) if z > 0.5]
        if lz and tz:
            chain.append(round((min(tz) - LAYER / 2 - pcb_t) - (max(lz) + LAYER / 2), 3))
    cands = [float(np.median(v)) for v in (rims, chain) if v]
    dz = round(min(cands), 3) if cands else None
    return {'dz': dz, 'rims': rims, 'posts_board': chain,
            'note': 'the lid stops where the first of these closes: rim on rim, or post / board / boss'}


def board_room(lid, tub, dz, posts, pcb_t=1.6, plus=BOARD_PLUS):
    """The room between the board and the tub's H3/H4 bosses at the lid's home (module docstring, `board`). posts: (x,
    y) on each lid post and tub boss with a board between them. The board's back rests on the lid post's top (shifted
    forward by dz at home), its front is pcb_t further, and the boss's face is the lowest tub layer's bottom."""
    rows = []
    for x, y in posts:
        lz = [z for z, _ in _covering(lid, x, y) if z < 0.5]
        tz = [z for z, _ in _covering(tub, x, y) if z > 0.5]
        if not (lz and tz) or dz is None:
            rows.append({'xy': [x, y], 'ok': False, 'fails': ['no post or boss here']})
            continue
        post_top = round(max(lz) + LAYER / 2 + dz, 3)
        face = round(min(tz) - LAYER / 2, 3)
        room = round(face - post_top - pcb_t, 3) + 0.0
        thick = round(room - plus, 3) + 0.0
        rows.append({'xy': [x, y], 'post_top_home': post_top, 'boss_face': face, 'room': room,
                     'room_thick_board': thick, 'ok': thick >= BOARD_ROOM_MIN - 1e-9,
                     'fails': [] if thick >= BOARD_ROOM_MIN - 1e-9 else
                     [f'{room:.3f} of room, {thick:.3f} with a board {plus} thicker (need >= {BOARD_ROOM_MIN})']})
    return {'posts': rows, 'ok': bool(rows) and all(r['ok'] for r in rows), 'plus': plus, 'min': BOARD_ROOM_MIN}


def screw(name, x, y, lid, tub, dz, screw_l, z_back):
    """One screw read back (module docstring)."""
    near = lambda layers: [(z, g) for z, g in layers if _free_r(g, x, y) < 4.0]
    L = sorted(near(lid))
    T = sorted(near(tub), reverse=True)                     # from the face (the tub's bed) toward the lid
    row = {'screw': name, 'xy': [x, y], 'L': screw_l}
    # the lid: the counterbore from the bed, then each head's seat
    fr = [(z, _free_r(g, x, y)) for z, g in L]
    if not fr:
        return {**row, 'ok': False, 'fails': ['no lid at the screw'], 'seat': None}
    back = round(fr[0][0] - LAYER / 2, 3)                  # the back as laid: the first layer's bed face
    heads = {}
    for h, (hd, hh) in HEADS.items():
        kh = next((i for i, (_, r) in enumerate(fr) if r < hd / 2), None)
        sh = round(fr[kh][0] - LAYER / 2, 3) if kh is not None else None
        heads[h] = {'d': hd, 'height': hh, 'counterbore_layers': kh, 'seat': sh,
                    'top_below_back': round(sh - hh - back, 3) if sh is not None else None}
    ks = [v['counterbore_layers'] for v in heads.values()]
    if None in ks or min(ks) == 0:
        return {**row, 'ok': False, 'fails': ['no counterbore in the lid' if None not in ks else 'nothing holds a head'],
                'seat': None, 'heads': heads}
    k = min(ks)                                             # the larger head's seat
    seat = round(fr[k][0] - LAYER / 2, 3)
    seat_deep = max(v['seat'] for v in heads.values())     # the smaller head's (the same layer over a stepped bridge)
    m = k + 2                                               # over the stepped bridge: the clearance hole, up the post
    while m < len(fr) and fr[m][1] < 1.6:
        m += 1
    hole = [r for _, r in fr[k + 2:m]] or [math.inf]
    row.update(seat=seat, seat_deepest=seat_deep, back=back, counterbore_depth=round(seat - back, 3),
               counterbore_layers=k, counterbore_d=round(2 * min(r for _, r in fr[:k]), 3), heads=heads,
               hole_d=round(2 * min(hole), 3), lid_top=round(fr[m - 1][0] + LAYER / 2, 3), z_back=z_back)
    # the tub: face, cap, pilot, mouth
    tr = [(z, _free_r(g, x, y)) for z, g in T]
    face = round(tr[0][0] + LAYER / 2, 3)
    i = 0
    while i < len(tr) and tr[i][1] < PILOT_R[0]:            # the cap (solid, or a top-surface layer part over it)
        i += 1
    cap_end = i
    j = i
    while j < len(tr) and PILOT_R[0] <= tr[j][1] <= PILOT_R[1]:
        j += 1
    if cap_end == len(tr) or j == i:
        return {**row, 'ok': False, 'fails': ['no pilot in the tub'], 'face': face}
    pilot_end = round(tr[i][0] + LAYER / 2, 3)
    mouth = round(tr[j - 1][0] - LAYER / 2, 3)
    laid = round(2 * max(r for _, r in tr[i:j]), 3)
    row.update(face=face, cap=round(face - pilot_end, 3), pilot=[mouth, pilot_end], pilot_laid_d=laid,
               pilot_least_d=round(2 * min(r for _, r in tr[i:j]), 3))
    tip = round(seat_deep + dz + screw_l, 3)                # the tip from the deeper seat, the engagement from the
    tip_shallow = round(seat + dz + screw_l, 3)             # shallower
    in_hole = round(max(0.0, min(tip_shallow, pilot_end) - mouth), 3)
    in_open = round(max(0.0, min(tip_shallow - SCREW_STANDOFF, pilot_end) - mouth), 3)
    fails = [f"{h} head ({v['d']:.1f} x {v['height']:.1f}) {-v['top_below_back']:.2f} proud of the back"
             for h, v in heads.items() if v['top_below_back'] < -1e-6]
    if in_hole < SCREW_MIN_IN - 1e-6:
        fails.append(f'{in_hole} in the hole < {SCREW_MIN_IN}')
    if in_open < SCREW_MIN_IN - 1e-6:
        fails.append(f'{in_open} in the hole with the lid {SCREW_STANDOFF} open < {SCREW_MIN_IN}')
    if tip > pilot_end + 1e-6:
        fails.append(f'tip {tip} past the hole\'s end {pilot_end}')
    if face - tip < SCREW_FACE_MIN - 1e-6:
        fails.append(f'tip {round(face - tip, 3)} from the face < {SCREW_FACE_MIN}')
    if laid > SCREW_PILOT_MAX + 1e-6:
        fails.append(f'pilot laid {laid} > {SCREW_PILOT_MAX}')
    row.update(tip=tip, in_hole=in_hole, in_hole_lid_open=in_open, tip_short_of_end=round(pilot_end - tip, 3),
               tip_to_face=round(face - tip, 3), ok=not fails, fails=fails)
    return row


def _pairs(A, B, dzA=0.0, dzB=0.0, clip=None):
    hits = []
    for za, ga in A:
        a0, a1 = za + dzA - LAYER / 2, za + dzA + LAYER / 2
        for zb, gb in B:
            b0, b1 = zb + dzB - LAYER / 2, zb + dzB + LAYER / 2
            if min(a1, b1) - max(a0, b0) <= Z_SHARED:
                continue
            if not ga.bounds or not gb.bounds or ga.bounds[2] < gb.bounds[0] or gb.bounds[2] < ga.bounds[0] \
                    or ga.bounds[3] < gb.bounds[1] or gb.bounds[3] < ga.bounds[1]:
                continue
            i = ga.intersection(gb)
            if i.area > OVERLAP_MM2:
                hits.append({'z': [round(max(a0, b0), 3), round(min(a1, b1), 3)], 'mm2': round(i.area, 3),
                             'where': [round(v, 2) for v in i.bounds]})
    return hits


def z_gap(lower, upper, dz_lower=0.0, dz_upper=0.0, clip=None):
    """The least Z gap from the lower part's layers up to the upper part's, over the places they share in plan
    (negative: they overlap by that much). clip: a shapely region; only the lower part within it counts (the
    backstops, which the bay read-backs judge on their own)."""
    best = None
    for zu, gu in upper:
        u0 = zu + dz_upper - LAYER / 2
        for zl, gl in lower:
            l1 = zl + dz_lower + LAYER / 2
            if zl + dz_lower >= zu + dz_upper or (best is not None and u0 - l1 >= best[0]):
                continue
            i = (gl.intersection(clip) if clip is not None else gl).intersection(gu)
            if i.area > OVERLAP_MM2:
                g = round(u0 - l1, 3)
                if best is None or g < best[0]:
                    best = (g, [round(v, 2) for v in i.bounds])
    return {'gap': best[0], 'where': best[1]} if best else None


def overlap(lid, tub, mid, dz, panel_tol):
    """The lid at home against the tub and the midplate (nominal and thickest panel); the tub against the midplate."""
    out = {'lid x tub': _pairs(lid, tub, dzA=dz)}
    for nm, dm in (('nominal panel', 0.0), (f'panel +{panel_tol}', -panel_tol)):
        out[f'lid x midplate, {nm}'] = _pairs(lid, mid, dzA=dz, dzB=dm)
    gaps = {nm: z_gap(lid, mid, dz, dm) for nm, dm in (('nominal panel', 0.0), (f'panel +{panel_tol}', -panel_tol))}
    info = {'tub x midplate, nominal panel': _pairs(tub, mid)}
    return {'dz': dz, 'hits': out, 'ok': not any(out.values()), 'lid_to_midplate_gap': gaps, 'info': info}


def _wall_runs(poly, p0, p1):
    """Material along p0 -> p1 as (t0, t1) runs, t the distance from p0."""
    if poly.is_empty:
        return []
    hit = LineString([p0, p1]).intersection(poly)
    L = math.dist(p0, p1)
    out = []
    for q in getattr(hit, 'geoms', [hit]):
        if q.geom_type == 'LineString' and q.length > 1e-6:
            ts = [math.dist(p0, c) for c in q.coords]
            out.append((min(ts), max(ts)))
    return sorted(out)


def latch_roots(lid, arms, z_base, min_t, min_len):
    """The latch arms' roots as laid (2026-12-14: an arm broke at the sharp corner on its root; now 45-degree gussets
    there). arms: [(name, c, face, out_sign, axis)]. In the first layer above z_base (what the arm stands on), across the
    wall through the arm's centre the material is at least min_t thick, and along the wall it is at least min_len long.
    -> a read-back row."""
    zc, g = min((t for t in lid if t[0] > z_base + 0.05), key=lambda t: t[0])
    rows, ok = {}, True

    def joined(p0, p1, o):
        """The material along p0 -> p1 as runs from o, runs within 0.45 of each other taken as one."""
        out = []
        for a, b in _wall_runs(g, p0, p1):
            if out and o + a - out[-1][1] <= 0.45:     # the walls leave small voids inside a gusseted root
                out[-1][1] = max(out[-1][1], o + b)
            else:
                out.append([o + a, o + b])
        return out
    for name, c, face, out_sign, axis in arms:
        def pt(d, a):
            v = face + out_sign * d
            return (v, a) if axis == 'y' else (a, v)
        across = joined(pt(-2.6, c), pt(0.8, c), -2.6)      # short of the lid's outer leg (d 0.95)
        run = next(((a, b) for a, b in across if a <= -0.5 <= b), None)
        along = joined(pt(-0.5, c - 3.2), pt(-0.5, c + 3.2), c - 3.2)   # short of the lip's ends
        lrun = next(((a, b) for a, b in along if a <= c <= b), None)
        t = 0.0 if run is None else run[1] - run[0]
        n = 0.0 if lrun is None else lrun[1] - lrun[0]
        good = t >= min_t and n >= min_len
        rows[name] = {'thick': round(t, 3), 'long': round(n, 3), 'ok': bool(good)}
        ok &= good
    worst = min(rows.values(), key=lambda r: (r['ok'], r['thick']))
    return {'what': f'latch arm roots as laid (layer at {zc:+.3f}): gusseted, >= {min_t} across and >= {min_len} along '
                    f"(least {min(r['thick'] for r in rows.values())} / {min(r['long'] for r in rows.values())}, "
                    f'{len(rows)} arms)', 'arms': rows, 'ok': bool(ok)}


def latch(lid, tub, dz, wall, c, face, out_sign, axis, barb_z, pocket_z):
    """One latch (module docstring). wall frame: d outward from the wall's inner face (face, out_sign), along `axis`
    ('y': a side wall, 'x': the top wall); barb_z / pocket_z: the CAD Z windows of the barb and the pocket."""
    res = []
    for s in LATCH_OFFSETS:
        def pts(d):
            v = face + out_sign * d
            return (v, c + s) if axis == 'y' else (c + s, v)
        d0, d1 = -1.5, 1.3
        p0, p1 = pts(d0), pts(d1)
        barb, pocket = [], []
        for z, g in lid:
            if barb_z[0] <= z <= barb_z[1]:
                rs = [(d0 + a, d0 + b) for a, b in _wall_runs(g, p0, p1)]
                rs = [r for r in rs if r[0] < 0.75]
                if rs:
                    barb.append((round(z + dz - LAYER / 2, 3), round(z + dz + LAYER / 2, 3), round(max(b for _, b in rs), 3)))
        for z, g in tub:
            if pocket_z[0] <= z <= pocket_z[1]:
                rs = [(d0 + a, d0 + b) for a, b in _wall_runs(g, p0, p1)]
                rs = [r for r in rs if r[1] > -0.6]
                if rs:
                    pocket.append((round(z - LAYER / 2, 3), round(z + LAYER / 2, 3), round(max(-0.6, min(a for a, _ in rs)), 3)))
        lifts, clash = [], []
        for a, b, dl in barb:
            for ta, tb, dt in pocket:
                if dl <= dt + 1e-6:
                    continue
                if a >= tb - 1e-6:
                    lifts.append(round(a - tb, 3))
                elif min(b, tb) - max(a, ta) > 1e-6:
                    clash.append([a, b, dl, ta, tb, dt])
        res.append({'offset': s, 'dead_band': min(lifts) if lifts else None, 'clash_at_home': clash[:3],
                    'barb': barb, 'pocket': pocket})
    worst = [r['dead_band'] for r in res if r['dead_band'] is not None]
    db = max(worst) if len(worst) == len(res) else None
    clash = [r['clash_at_home'] for r in res if r['clash_at_home']]
    fails = []
    if db is None or db > LATCH_PLAY_MAX + 1e-6:
        fails.append(f'dead band {db} > {LATCH_PLAY_MAX}')
    if clash:
        fails.append('the barb overlaps its pocket\'s wall at home (it cannot drop in)')
    return {'latch': f"{wall} {'X' if axis == 'x' else 'Y'}{c:g}", 'dead_band': db, 'ok': not fails, 'fails': fails,
            'sections': res}


USB_FIT_MIN = 0.10         # the plug's least clearance to each of the hole's flats, for both boards
USB_PLUG_DEFAULT = (8.25, 2.40, 1.0)


def post_top(lid, posts, dz):
    """Where the board's rear face rests at home: the lid's board posts' tops (the median over posts, each the highest
    layer's top below z 0.5, shifted forward by dz). None if no post is found."""
    tops = []
    for x, y in posts:
        lz = [z for z, _ in _covering(lid, x, y) if z < 0.5]
        if lz:
            tops.append(round(max(lz) + LAYER / 2 + dz, 3))
    return float(np.median(tops)) if tops and dz is not None else None


def _material_yz(lid, tub, dz, x0, x1, yc, zc, span=(7.0, 4.0)):
    """The USB floor's section: every layer's material between x0 and x1 (J1's mouth to the floor's face) projected on
    Y-Z, as one shape. Each layer is a slab of its thickness (the lid's shifted by dz); a connected piece of the
    layer's cut projects to the interval of its Y bounds."""
    from shapely.geometry import box as sbox
    from shapely.ops import unary_union
    win = sbox(x0, yc - span[0], x1, yc + span[0])
    slabs = []
    for layers, shift in ((tub, 0.0), (lid, dz)):
        for z, g in layers:
            zz = z + shift
            if abs(zz - zc) > span[1] or g.is_empty:
                continue
            cut = g.intersection(win)
            if cut.is_empty:
                continue
            for q in getattr(cut, 'geoms', [cut]):
                if q.is_empty or q.area < 1e-9:
                    continue
                b = q.bounds
                slabs.append(sbox(b[1], zz - LAYER / 2, b[3], zz + LAYER / 2))
    return unary_union(slabs)


def _rrect(yc, zc, w, h, r):
    from shapely.geometry import box as sbox
    return sbox(yc - w / 2 + r, zc - h / 2 + r, yc + w / 2 - r, zc + h / 2 - r).buffer(r, resolution=32)


def _gap(M, P):
    """Least distance from the shape P to M; negative by the depth P reaches into M if they overlap."""
    if M.is_empty:
        return math.inf
    if not M.intersects(P):
        return M.distance(P)
    lo, hi = 0.0, 3.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if P.buffer(-mid).is_empty or not P.buffer(-mid).intersects(M):
            hi = mid
        else:
            lo = mid
    return -round((lo + hi) / 2, 4)


def usb_fit(lid, tub, dz, board_dz, yc, mouth_x, x_face, sockets, plug=USB_PLUG_DEFAULT, fit_min=USB_FIT_MIN):
    """The USB-C port as printed against a plug in each socket (module docstring, `usb`). lid / tub: device_layers
    (CAD frame, ends 'round'); dz: the lid's home; board_dz: the board's rear face above its CAD place (post_top);
    yc, mouth_x: J1's centre line and mouth; x_face: the floor's outer face; sockets: {name: the socket opening's
    centre z in the CAD frame, with the seat offset already in}. plug: (w, h, r) of the shell, centred in the
    socket (board_dz added). Returns {'rows': [...], 'ok'} with, per socket: the four flats' clearances
    (board side = +Z, far side = -Z, -Y, +Y; negative: the plug is in the material), the least clearance with the
    corners for the plug's r and for a full stadium, and the hole's printed edges."""
    from shapely.geometry import box as sbox
    w, h, r = plug
    rows, fails = [], []
    for name, zs in sockets.items():
        zp = zs + board_dz
        M = _material_yz(lid, tub, dz, mouth_x, x_face, yc, zp)
        fy0, fy1 = yc - (w / 2 - r), yc + (w / 2 - r)              # the flats' spans
        fz0, fz1 = zp - (h / 2 - r), zp + (h / 2 - r)
        up = M.intersection(sbox(fy0, zp, fy1, zp + 6.0))
        dn = M.intersection(sbox(fy0, zp - 6.0, fy1, zp))
        lf = M.intersection(sbox(yc - 6.0, fz0, yc, fz1))
        rt = M.intersection(sbox(yc, fz0, yc + 6.0, fz1))
        flats = {'board side': round(up.bounds[1] - (zp + h / 2), 3) if not up.is_empty else None,
                 'far side': round((zp - h / 2) - dn.bounds[3], 3) if not dn.is_empty else None,
                 '-Y': round((yc - w / 2) - lf.bounds[2], 3) if not lf.is_empty else None,
                 '+Y': round(rt.bounds[0] - (yc + w / 2), 3) if not rt.is_empty else None}
        corners = {'r %g' % r: round(_gap(M, _rrect(yc, zp, w, h, r)), 3),
                   'stadium': round(_gap(M, _rrect(yc, zp, w, h, h / 2)), 3)}
        row = {'socket': name, 'plug_zc': round(zp, 3), 'flats': flats, 'corners': corners}
        bad = [f'{k} {v}' for k, v in flats.items() if v is None or v < fit_min - 1e-9]
        row.update(ok=not bad, fails=bad)
        rows.append(row)
        fails += [f'{name}: {b}' for b in bad]
    return {'rows': rows, 'ok': bool(rows) and not fails, 'min': fit_min, 'fails': fails,
            'plug': list(plug), 'board_dz': board_dz, 'lid_dz': dz}


RESET_TUB_X = (61.6, 62.2, 62.8, 63.4)             # sections through the wall's bore, short of the countersink
RESET_LID_X = (57.15, 58.0, 59.0, 60.0, 61.15)      # sections through the lid's pin guide


def _open_half(layers, shift, x, y, zz):
    """At each height in zz: how far the section at X = x is open to both sides of y in these layers, shifted up by
    shift (0 where there is material at y; 3.0 where there is none within 3)."""
    out = np.full(len(zz), 3.0)
    for z, g in layers:
        m = (zz >= z + shift - LAYER / 2) & (zz < z + shift + LAYER / 2)
        if not m.any() or g.is_empty:
            continue
        half = 3.0
        for a, b in _wall_runs(g, (x, y - 3.0), (x, y + 3.0)):
            if a <= 3.0 <= b:
                half = 0.0
                break
            half = min(half, a - 3.0 if a > 3.0 else 3.0 - b)
        out[m] = np.minimum(out[m], half)
    return out


def reset_pin(lid, tub, dz, yc, hole_z, buttons, led, board_dz, pins, min_on, led_min):
    """The reset pinhole as printed (module docstring, `reset`). lid / tub: device_layers (CAD frame, ends 'round');
    dz: the lid's home; yc: the pin's Y (the switch's); hole_z: the hole's drawn axis; buttons: {name: {face, z}} in
    the CAD frame; led: (x0, x1, y0, y1, face toward the lid) of the older boards' D2; board_dz: where the board's rear
    face may rest, from CAD; pins: diameters; min_on: the least share of a pin's width on a button; led_min: the lid's
    least gap to D2."""
    if dz is None:
        return {'ok': False, 'fails': ['no lid home'], 'rows': []}
    zz = np.arange(hole_z - 1.8, hole_z + 1.8, 0.005) + 0.0025
    sections = {}
    for x in RESET_TUB_X + RESET_LID_X:
        sections[x] = np.minimum(_open_half(lid, dz, x, yc, zz), _open_half(tub, 0.0, x, yc, zz))

    def channel(x):
        """The open run round the hole's axis at X = x: (floor, ceiling, half width at the axis)."""
        h = sections[x]
        i = int(np.argmin(np.abs(zz - hole_z)))
        if h[i] <= 0.05:
            return None
        a = b = i
        while a > 0 and h[a - 1] > 0.05:
            a -= 1
        while b < len(zz) - 1 and h[b + 1] > 0.05:
            b += 1
        return (round(float(zz[a]) - 0.0025, 2), round(float(zz[b]) + 0.0025, 2), round(float(h[i]), 3))

    laid = {f'x {x:g}': channel(x) for x in (62.2, 59.0, 60.0)}
    fails = []
    for x in (59.0, 60.0):
        c = channel(x)
        if c is None or c[1] > hole_z + 1.0:
            fails.append(f'the lid\'s guide is not closed over the pin at x {x:g} ({c})')
    centres = np.arange(hole_z - 1.0, hole_z + 1.0 + 1e-9, 0.01)
    za, zb = np.meshgrid(centres, centres, indexing='ij')           # the axis at the bore's outer end and the guide's inner
    x_a, x_b = RESET_TUB_X[-1], RESET_LID_X[0]
    rows = []
    for d in pins:
        r = d / 2
        ok = np.ones(za.shape, bool)
        for x, half in sections.items():
            fits = np.zeros(len(centres), bool)
            for k, c in enumerate(centres):
                m = (zz > c - r) & (zz < c + r)
                fits[k] = bool(np.all(half[m] >= np.sqrt(np.maximum(r * r - (zz[m] - c) ** 2, 0.0)) - 0.005))
            z = zb + (za - zb) * (x - x_b) / (x_a - x_b)
            k = np.clip(np.rint((z - centres[0]) / 0.01).astype(int), 0, len(centres) - 1)
            ok &= fits[k] & (z >= centres[0] - 0.005) & (z <= centres[-1] + 0.005)
        row = {'pin': d, 'paths': int(ok.sum()), 'level': bool(np.any(ok & (np.abs(za - zb) < 0.005))), 'on': {}}
        if not ok.any():
            fails.append(f'a {d} pin has no way through')
            rows.append(row)
            continue
        for name, bt in buttons.items():
            zf = (zb + (za - zb) * (bt['face'] - x_b) / (x_a - x_b))[ok]
            worst = 1.0
            for bd in board_dz:
                lo, hi = bt['z'][0] + bd, bt['z'][1] + bd
                for c in (float(zf.min()), float(zf.max())):
                    worst = min(worst, max(0.0, min(c + r, hi) - max(c - r, lo)) / d)
            row['on'][name] = round(worst, 3)
            if worst < min_on - 1e-9:
                fails.append(f'a {d} pin can put only {100 * worst:.0f} % of its width on the {name} button '
                             f'(need {100 * min_on:.0f} %)')
        if not row['level']:
            fails.append(f'a {d} pin cannot go in level')
        rows.append(row)
    # the lid's material under the older boards' LED, as printed, against the board at its lowest
    from shapely.geometry import box as sbox
    foot = sbox(led[0], led[2], led[1], led[3])
    low = led[4] + min(board_dz)
    tops = [z + dz + LAYER / 2 for z, g in lid if z + dz - LAYER / 2 < -0.5 and g.intersection(foot).area > OVERLAP_MM2]
    gap = round(low - max(tops), 3) if tops else None
    if gap is None or gap < led_min - 1e-9:
        fails.append(f'the lid comes {gap} under the older boards\' LED (need {led_min})')
    return {'rows': rows, 'led_gap': gap, 'laid': laid, 'min_on': min_on, 'hole_z': hole_z, 'ok': not fails, 'fails': fails}


def show_reset(q):
    """The reset pinhole read-back (reset_pin) in slice_check's style."""
    if not q.get('rows'):
        print(f"  reset pinhole as printed: FAIL {q.get('fails')}")
        return
    print('  reset pinhole as printed: open channel (floor, ceiling, half width) ' +
          ', '.join(f'{k} {v}' for k, v in q['laid'].items()) + f"; lid to the older boards' LED {q['led_gap']}")
    for row in q['rows']:
        on = ', '.join(f'{k} {100 * v:.0f} %' for k, v in row['on'].items()) or '-'
        print(f"    pin {row['pin']:g}: {'goes in level' if row['level'] else 'cannot go in level'}; least of its width on "
              f"a button at its worst angle: {on}")
    print(f"  as printed, a reset pin lands on both boards' buttons (>= {100 * q['min_on']:.0f} %) and stays off the LED: "
          f"{'PASS' if q['ok'] else 'FAIL ' + '; '.join(q['fails'][:6])}")


def show(r):
    """Print the read-backs (slice_check's report style); r may hold only some of them (the 4.26 reads the home and
    the screws)."""
    h = r['home']
    print(f"  as printed: lid home {h['dz']:+.3f} from CAD (rims {h['rims']}, posts / board / bosses {h['posts_board']})")
    for s in r['screws']:
        if 'tip' not in s:
            print(f"    screw {s['screw']:12s} FAIL {s['fails']}")
            continue
        hd = ', '.join(f"{n} {v['d']:.1f} x {v['height']:.1f} {v['top_below_back']:+.2f}" for n, v in s['heads'].items())
        print(f"    screw {s['screw']:12s} M2x{s['L']:g}: seat {s['seat']:+.3f} ({s['counterbore_layers']} layers, "
              f"{s['counterbore_depth']:.2f} deep), head tops below the back: {hd}; "
              f"hole {s['hole_d']:.2f} | pilot {s['pilot'][0]:+.2f}..{s['pilot'][1]:+.2f} laid {s['pilot_laid_d']:.2f}, "
              f"face {s['face']:+.2f} | tip {s['tip']:+.3f}: {s['in_hole']:.2f} in the hole ({s['in_hole_lid_open']:.2f} "
              f"{SCREW_STANDOFF} open), {s['tip_short_of_end']:+.2f} short of its end, {s['tip_to_face']:.2f} to the face"
              f"  {'PASS' if s['ok'] else 'FAIL ' + '; '.join(s['fails'])}")
    if 'board' in r:
        b = r['board']
        for p in b['posts']:
            if 'room' not in p:
                print(f"    board at H3/H4 {p['xy']}: FAIL {p['fails']}")
                continue
            print(f"    board at H3/H4 ({p['xy'][0]:.1f}, {p['xy'][1]:.1f}): lid post top at home {p['post_top_home']:+.3f}, "
                  f"boss face {p['boss_face']:+.3f}: room {p['room']:.3f}, {p['room_thick_board']:.3f} with a board {b['plus']} thicker"
                  f"  {'PASS' if p['ok'] else 'FAIL ' + '; '.join(p['fails'])}")
        print(f"  as printed, board-to-boss room at H3/H4 >= {b['min']} with a +{b['plus']} board: {'PASS' if b['ok'] else 'FAIL'}")
    if 'overlap' in r:
        o = r['overlap']
        for k, v in o['hits'].items():
            print(f"    {k:34s} {'clear' if not v else f'{len(v)} overlaps, e.g. ' + str(v[:3])}")
        for k, v in o['lid_to_midplate_gap'].items():
            print(f"    lid up to the midplate, {k:15s} least gap {v['gap'] if v else None} at {v['where'] if v else '-'}")
        for k, v in o['info'].items():
            print(f"    ({k}: {'clear' if not v else f'{len(v)} overlaps, e.g. ' + str(v[:2])})")
        print(f"  as printed, lid at home vs tub and midplate: {'PASS' if o['ok'] else 'FAIL'}")
    if 'latches' in r:
        bad = [l for l in r['latches'] if not l['ok']]
        print(f"    latch dead bands from home: " + ', '.join(f"{l['latch']} {l['dead_band']}" for l in r['latches']))
        print(f"  as printed, latch dead band <= {LATCH_PLAY_MAX}: {'PASS' if not bad else 'FAIL'}"
              + ('' if not bad else '  ' + '; '.join(f"{l['latch']}: {', '.join(l['fails'])}" for l in bad)))
    print(f"  as printed, screws (an M2x{r['screws'][0]['L']:g} socket head cap or pan head): "
          f"{'PASS' if all(s['ok'] for s in r['screws']) else 'FAIL'}")
    if 'top_relief' in r:
        t = r['top_relief']
        print(f"  as printed, {t['what']}: pilot {t['pilot']}  {'PASS' if t['ok'] else 'FAIL'}")
    for c in r.get('community', []):
        print(f"  as printed, {c['what']}: {'PASS' if c['ok'] else 'FAIL'}")
    if 'usb' in r:
        show_usb(r['usb'])
    if 'reset' in r:
        show_reset(r['reset'])


def show_usb(u):
    """The USB port read-back (usb_fit) in slice_check's style."""
    w, h, rr = u['plug']
    print(f"  USB port as printed: a {w:g} x {h:g} plug (r {rr:g}) centred in J1's socket, lid at home {u['lid_dz']:+.3f}, "
          f"board on its posts {u['board_dz']:+.3f}")
    for row in u['rows']:
        fl = row['flats']
        print(f"    {row['socket']:36s} plug z {row['plug_zc']:+.3f}: board side {fl['board side']:+.3f}, far side {fl['far side']:+.3f}, "
              f"-Y {fl['-Y']:+.3f}, +Y {fl['+Y']:+.3f} | corners " + ', '.join(f'{k} {v:+.3f}' for k, v in row['corners'].items())
              + f"  {'PASS' if row['ok'] else 'FAIL ' + '; '.join(row['fails'])}")
    print(f"  as printed, the plug clears the port hole's four flats by >= {u['min']} for both boards: "
          f"{'PASS' if u['ok'] else 'FAIL'}")
