"""Tub-to-lid joint, after the 4.26's (enclosures/case-426/src/joint.py): the tub's walls' inner sliver carried
JOINT['h'] below the parting plane as a tongue, into a groove in the lid's rim (the gap between the rim's outer leg and an
inner lip), plus snap latches: arms on the lid whose barbs catch pockets in the tub walls' inner faces. The profiles are
the 4.26's (snap_profile, pocket_profile, the lip); what is new is the layout round a much longer outline.

The cavity's outline at the parting plane is one rectangle: x POCKET[0..1] (the side walls stand at the panel's width
from the pocket to the seam, so the panel goes in from the back past everything), y BOT_IN..TOP_IN.
"""
import math
import params as P
from geom import box, xz_prism, yz_prism

CAV = (P.POCKET[0], P.POCKET[1], P.BOT_IN, P.TOP_IN)

# each wall: the coordinate its inner face sits at, which way is out, the axis it runs along, its thickness
WALLS = {
    'left': dict(run='y', face=CAV[0], out=-1, t=CAV[0] - P.OUT_X0, span=(CAV[2], CAV[3])),
    'right': dict(run='y', face=CAV[1], out=+1, t=P.OUT_X1 - CAV[1], span=(CAV[2], CAV[3])),
    'bottom': dict(run='x', face=CAV[2], out=-1, t=CAV[2] - P.OUT_Y0, span=(CAV[0], CAV[1])),
    'top': dict(run='x', face=CAV[3], out=+1, t=P.OUT_Y1 - CAV[3], span=(CAV[0], CAV[1])),
}


def prism(wall, a0, a1, pts):
    """Prism on a wall: profile [(d, z), ...], d outward from the inner face (negative = into the cavity), extruded
    along the wall from a0 to a1."""
    w = WALLS[wall]
    prof = [(w['face'] + w['out'] * d, z) for d, z in pts]
    if w['run'] == 'y':
        return xz_prism(prof, a0, a1)
    return yz_prism(prof, a0, a1)


def _minus(segs, holes):
    for lo, hi in holes:
        nxt = []
        for a0, a1 in segs:
            if a1 <= lo or a0 >= hi:
                nxt.append((a0, a1))
                continue
            if a0 < lo:
                nxt.append((a0, lo))
            if a1 > hi:
                nxt.append((hi, a1))
        segs = nxt
    return segs


# ---- what interrupts the joint along each wall ---------------------------------------------------------
def openings():
    """{wall: [(lo, hi)]}: where the wall is cut through (the USB tunnel's mouth, the side keys' rods, the reset hole):
    no tongue, no groove, no latch there."""
    import hw
    T = P.USB_TUNNEL
    out = {'left': [], 'right': [], 'bottom': [], 'top': []}
    out['right'].append((P.J1_Y - T['w'] / 2 - T['wall'] - 0.3, P.J1_Y + T['w'] / 2 + T['wall'] + 0.3))
    for ref, side in P.SIDE_KEYS.items():
        y = hw.switch(ref)['face'][1]
        h = P.ROD_KEY['cap_w'] / 2 + 0.6
        out['right' if side > 0 else 'left'].append((y - h, y + h))
    ry = hw.switch(P.RESET['ref'])['face'][1]
    out['right'].append((ry - 1.6, ry + 1.6))
    return out


def screw_zones(r=3.6):
    """{wall: [(lo, hi)]}: the corner and chin screws' bosses (no tongue through them, no latch beside them)."""
    out = {'left': [], 'right': [], 'bottom': [], 'top': []}
    for x, y in P.SCREWS:
        if x - CAV[0] < 8:
            out['left'].append((y - r, y + r))
        if CAV[1] - x < 8:
            out['right'].append((y - r, y + r))
        if y - CAV[2] < 8:
            out['bottom'].append((x - r, x + r))
        if CAV[3] - y < 8:
            out['top'].append((x - r, x + r))
    return out


def keepouts():
    """{wall: [(lo, hi)]}: where a v1 tub latch arm may not stand (it rises 8 mm inside the wall): the keys' zone along
    the chin (v4: their rods; v3: the crank rail and its bulkheads); the cell and J6 along the 5.76's top."""
    out = {'left': [], 'right': [], 'bottom': [], 'top': []}
    out['bottom'].append((P.KEY_X[0] - P.KEY_HALF - 4.0, P.KEY_X[-1] + P.KEY_HALF + 4.0))
    if P.TOP_IN - P.BATT['y'][1] < 2.0:
        out['top'].append((P.BATT['x'][0] - 3.0, P.BATT['x'][1] + 3.0))
    if P.TOP_IN - P.J6_FACE < 2.0:
        out['top'].append((42.88 - 3.0, 58.62 + 3.0))
    return out


def tongue_runs():
    """{wall: [(a0, a1)]}: the tongue's segments: the wall minus its openings and screw bosses, each run stopping
    JOINT['t'] + 0.3 short of the cavity's corners (the corner is the two walls' business: one carries it through)."""
    op, sz = openings(), screw_zones()
    out = {}
    for wall, w in WALLS.items():
        a0, a1 = w['span']
        segs = [(a0, a1)] if wall in ('left', 'right') else [(a0 - P.JOINT['t'], a1 + P.JOINT['t'])]
        segs = _minus(segs, sorted(op[wall] + sz[wall]))
        out[wall] = [(a, b) for a, b in segs if b - a >= P.JOINT['min_run']]
    return out


def latches():
    """{wall: [centre, ...]}: latch arms about SNAP_PITCH apart over each free stretch of wall, centred in it."""
    op, sz, ko = openings(), screw_zones(4.5), keepouts()
    out = {}
    half = P.SNAP['w'] / 2 + 1.0
    for wall, w in WALLS.items():
        a0, a1 = w['span']
        segs = _minus([(a0 + 4.0, a1 - 4.0)], sorted(op[wall] + sz[wall] + ko[wall]))
        cs = []
        for s0, s1 in segs:
            s0, s1 = s0 + half, s1 - half
            if s1 < s0:
                continue
            n = max(1, int(round((s1 - s0) / P.SNAP_PITCH)) + 1)
            if n == 1:
                cs.append(round((s0 + s1) / 2, 2))
            else:
                cs += [round(s0 + (s1 - s0) * i / (n - 1), 2) for i in range(n)]
        out[wall] = cs
    return out


# ---- profiles (the 4.26's) --------------------------------------------------------------------------------
def tongue_profile():
    J = P.JOINT
    t, h, ld = J['t'], J['h'], J['lead']
    z0, z1 = P.SEAM, P.SEAM - h
    return [(0.0, z0 + 0.01), (t, z0 + 0.01), (t, z1 + ld), (t - ld, z1), (ld, z1), (0.0, z1 + ld)]


def snap_profile(chamfer=P.SNAP_INNER_CHAMFER):
    """Latch arm (d, z) on the lid, d outward from the wall's inner face; the barb's retaining face is 45 degrees and
    its lead-in SNAP['lead_deg']; the arm's inner top corner chamfered (the 4.26's since 2026-10-12)."""
    S = P.SNAP
    g, b = S['gap'], S['barb']
    z_c = S['catch']
    z_flat = z_c + S['flat']
    z_top = z_flat + b / math.tan(math.radians(S['lead_deg']))
    z_root = P.LID_FLOOR_IN - 0.1
    pts = [(-g, z_root), (-g, z_c - b), (-g + b, z_c), (-g + b, z_flat), (-g, z_top),
           (-g - S['t_tip'], z_top), (-g - S['t_root'], z_root)]
    h = {'z_top': z_top, 'z_flat': z_flat, 'z_c': z_c, 'z_root': P.LID_FLOOR_IN, 'catch_low': z_c - b}
    if chamfer:
        ch, cv = chamfer
        (d5, z5), (d6, z6) = pts[5], pts[6]
        zc = z5 - cv
        dc = d5 + (d6 - d5) * (z5 - zc) / (z5 - z6)
        pts = pts[:5] + [(d5 + ch, z5), (dc, zc)] + pts[6:]
    return pts, h


def pocket_profile():
    """Pocket in the wall's inner face for a latch's barb, SNAP['pocket'] deep, its 45-degree catch face 0.1 below the
    barb's return face with the lid home (a roof in the face-down tub)."""
    S = P.SNAP
    g, b = S['gap'], S['barb']
    _, h = snap_profile()
    tip = S['pocket']
    z0 = h['z_c'] - b + g - 0.1
    return [(-0.4, z0 - 0.4), (tip, z0 + tip), (tip, h['z_top'] + 0.15), (-0.4, h['z_top'] + 0.15)]


def lip_profile(clr=P.JOINT['clr'], lip=P.JOINT['lip'], mouth=P.JOINT['mouth']):
    z_root = P.LID_FLOOR_IN - 0.1
    top = P.SEAM
    return [(-clr, z_root), (-clr, top - mouth), (-clr - mouth, top), (-clr - lip, top), (-clr - lip, z_root)]


def leg_profile(wall):
    """The rim's outer leg: from the groove's outer face to past the outer wall, with a lead-in mouth."""
    J = P.JOINT
    d_leg = J['t'] + J['clr']
    z_root = P.LID_FLOOR_IN - 0.1
    t = WALLS[wall]['t']
    return [(d_leg + J['mouth'], P.SEAM), (d_leg, P.SEAM - J['mouth']), (d_leg, z_root), (t + 0.5, z_root), (t + 0.5, P.SEAM)]


def summary():
    r = tongue_runs()
    la = latches()
    return dict(tongue_mm=round(sum(b - a for s in r.values() for a, b in s), 1),
                runs={w: [[round(a, 2), round(b, 2)] for a, b in s] for w, s in r.items()},
                latches=la, latch_count=sum(len(v) for v in la.values()), walls={k: round(v['t'], 3) for k, v in WALLS.items()})


# ======================================================================================================================
# v2 (2026-12-10): the seam is Z_SEAM, the back shell sits on the tub's walls, and the T cover hooks onto the back shell.
# ----------------------------------------------------------------------------------------------------------------------
def seam_tongue_profile():
    """The tub's tongue on its walls' inner sliver, from the seam toward the back, SEAM_TONGUE['h'] tall."""
    T = P.SEAM_TONGUE
    t, h, ld = T['t'], T['h'], 0.2
    z0, z1 = P.Z_SEAM, P.Z_SEAM - h
    return [(0.0, z0 + 0.01), (t, z0 + 0.01), (t, z1 + ld), (t - ld, z1), (ld, z1), (0.0, z1 + ld)]


def seam_groove_profile():
    """Its groove in the back shell's bed face, with the 4.26's lead-in mouths. The back shell prints inverted, so the
    groove's floor is a roof in print: it is a 45-degree gable (Orca bridged a flat one 122 mm along the groove,
    support_read). Its sides stand to the tongue's top (0.8, a layer line from the bed), the apex 0.615 over that; the
    tongue's 0.2 tip chamfers face the gable's slopes 0.35 apart (0.25 square to them)."""
    T = P.SEAM_TONGUE
    clr, m, t = T['clr'], T['mouth'], T['t']
    zs = P.Z_SEAM
    z_side = zs - T['h']
    z_apex = z_side - (t / 2 + clr)
    return [(-clr, z_side), (t / 2, z_apex), (t + clr, z_side), (t + clr, zs - m), (t + clr + m, zs + 0.01), (t + clr + m, zs + 1),
            (-clr - m, zs + 1), (-clr - m, zs + 0.01), (-clr, zs - m)]


def seam_tongue_runs():
    """{wall: [(a0, a1)]} of the tub's walls where the back shell's plate or wall covers the whole tongue: both side walls
    their full length (the thin zones' plates, the hump's END_WALL_T end walls), the top wall outside the spine (the
    spine's end wall is only TOP_WALL thick over J6 and the cell). Not the chin: the tub's inner chin wall stands behind
    the seam just inside the hump's chin wall and locates it. Round 7: each run's ends trimmed at the device's corners
    (_corner_trim)."""
    import shape
    x0, _, _, x1 = shape.band_x()
    out = {}
    for wall in ('left', 'right'):
        a0, a1 = WALLS[wall]['span']
        out[wall] = [(a0, a1)]
    a0, a1 = WALLS['top']['span']
    segs = _minus([(a0 - P.SEAM_TONGUE['t'], a1 + P.SEAM_TONGUE['t'])], [(x0 - 1.0, x1 + 1.0)])
    out['top'] = [(a, b) for a, b in segs if b - a >= P.JOINT['min_run']]
    out['bottom'] = []
    out = {w: [s for s in (_corner_trim(w, a, b, out) for a, b in segs) if s is not None] for w, segs in out.items()}
    return out


def _groove_mouth_pt(wall, a):
    """The groove's outermost line (its mouth's outer edge, SEAM_TONGUE t + clr + mouth out from the wall's inner face) at
    a along the wall, as a plan point."""
    import shapely.geometry as sg
    T = P.SEAM_TONGUE
    w = WALLS[wall]
    d = w['face'] + w['out'] * (T['t'] + T['clr'] + T['mouth'])
    return sg.Point(d, a) if w['run'] == 'y' else sg.Point(a, d)


def _corner_trim(wall, a0, a1, runs):
    """Round 7 (Ian 2026-12-13: "The corners of the midframe that snap to the front plate are too thin/small and don't
    print right"): round 6's top runs reached t into the side walls and the side runs to the top wall's inner face, so at
    the far corners the groove's mouth stood 0.0-0.1 inside the device's R5 corner on the 5.76 and the two grooves left a
    0.16 sliver between them on both sizes (thin.py: the back shell's far corners). A run's end now stops where the
    groove's mouth keeps SEAM_EDGE_WALL of the shell to the device's outline, and SEAM_CORNER_KEEP short of the inner face
    of a wall whose own run comes into that corner: the corner is solid shell. -> (a0, a1), or None if too short."""
    import shape
    inner = shape.outline().buffer(-P.SEAM_EDGE_WALL, 64)
    w = WALLS[wall]
    perp = ('bottom', 'top') if w['run'] == 'y' else ('left', 'right')
    lo_wall, hi_wall = perp
    keep = P.SEAM_CORNER_KEEP + P.SEAM_TONGUE['clr'] + P.SEAM_TONGUE['mouth']
    if runs.get(lo_wall):
        a0 = max(a0, WALLS[lo_wall]['face'] + keep)
    if runs.get(hi_wall):
        a1 = min(a1, WALLS[hi_wall]['face'] - keep)
    step = 0.02
    while a0 < a1 and not inner.contains(_groove_mouth_pt(wall, a0)):
        a0 += step
    while a1 > a0 and not inner.contains(_groove_mouth_pt(wall, a1)):
        a1 -= step
    if a1 - a0 < P.JOINT['min_run']:
        return None
    return (round(a0, 3), round(a1, 3))


def back_walls():
    """The back shell's walls' inner faces, which the T cover's latch arms catch (as joint.WALLS for the tub). v6: and the
    spine's far wall (Ian: the cover bowed between the two far screws, the only hold along it)."""
    import shape
    x0, xi0, xi1, x1 = shape.band_x()
    hy = P.HUMP_Y - P.WALL_T
    return {
        'band_l': dict(run='y', face=xi0, out=-1, span=(P.HUMP_Y, P.OUT_Y1 - P.WALL_T)),
        'band_r': dict(run='y', face=xi1, out=+1, span=(P.HUMP_Y, P.OUT_Y1 - P.WALL_T)),
        'hump_l': dict(run='x', face=hy, out=+1, span=(P.OUT_X0 + P.END_WALL_T, x0)),
        'hump_r': dict(run='x', face=hy, out=+1, span=(x1, P.OUT_X1 - P.END_WALL_T)),
        'far': dict(run='x', face=P.OUT_Y1 - P.WALL_T, out=+1, span=(xi0, xi1)),
    }


def bprism(wall, a0, a1, pts):
    w = back_walls()[wall]
    prof = [(w['face'] + w['out'] * d, z) for d, z in pts]
    if w['run'] == 'y':
        return xz_prism(prof, a0, a1)
    return yz_prism(prof, a0, a1)


def cover_latch_keepouts():
    """{wall: [(lo, hi)]}: no arm in a side key's notch (v6: the key and its slit, sidekeys.notch_span), the USB port
    (its box and the opening), the reset hole or a screw's boss; v6: none beside the far posts on the far wall."""
    import shape
    import sidekeys
    out = {w: [] for w in back_walls()}
    for ref in P.SIDE_KEYS:
        g = sidekeys.geometry(ref)
        out['band_r' if g['side'] > 0 else 'band_l'].append(sidekeys.notch_span(ref))
    u = shape.usb()
    out['band_r'].append((u['y'] - u['half'] - 1.0, u['y'] + u['half'] + 1.0))
    r = shape.reset()
    out['band_r'].append((r['y'] - 2.0, r['y'] + 2.0))
    for x, y in P.SCREWS:
        for w in ('hump_l', 'hump_r'):
            out[w].append((x - P.CB_BOSS_D / 2 - P.SNAP['w'] / 2 - 1.0, x + P.CB_BOSS_D / 2 + P.SNAP['w'] / 2 + 1.0))
    # v4: the far screws' posts in the spine's far corners
    r = P.FAR_PILLAR['boss_d'] / 2 + P.FAR_PILLAR['boss_clr'] + P.FAR_POST_WALL
    for x, y in shape.far_screws():
        for w in ('band_l', 'band_r'):
            out[w].append((y - r - P.SNAP['w'] / 2 - 1.0, y + r + P.SNAP['w'] / 2 + 1.0))
        out['far'].append((x - r, x + r))
    return out


def cover_latches():
    """{wall: [centre, ...]}: the T cover's arms, about SNAP_PITCH apart over each free stretch of the back shell's walls
    (an arm's edge 1.0 or more from a keepout: v6's keys leave exactly one arm between SW1 and SW4, SW5 and SW7)."""
    ko = cover_latch_keepouts()
    half = P.SNAP['w'] / 2 + 1.0
    out = {}
    for wall, w in back_walls().items():
        a0, a1 = w['span']
        segs = _minus([(a0 + 3.0, a1 - 3.0)], sorted(ko[wall]))
        cs = []
        for s0, s1 in segs:
            s0, s1 = s0 + half, s1 - half
            if s1 < s0 - 1e-6:
                continue
            n = max(1, int(round((s1 - s0) / P.SNAP_PITCH)) + 1)
            cs += [round((s0 + s1) / 2, 2)] if n == 1 else [round(s0 + (s1 - s0) * i / (n - 1), 2) for i in range(n)]
        out[wall] = cs
    return out


def shifted(pts, dz=P.LATCH_Z_SHIFT, z_root=None):
    """A latch profile moved dz along Z (the T cover's arms catch nearer the back than the old lid's); the arm's root
    stays on the T cover's floor."""
    out = []
    for d, z in pts:
        out.append((d, z if (z_root is not None and abs(z - z_root) < 1e-9) else z + dz))
    return out


def seam_rib_profile():
    """Round 5: a crush rib on the tongue's outer face (d = t), SEAM_RIB['proud'] past the groove's outer side (t + clr),
    from the seam to the tongue's tip, its tip end chamfered `lead`. It stands on the wall's top (the seam face) and
    widens toward it: in the tub's face-down print it is a top surface, no overhang."""
    T, R = P.SEAM_TONGUE, P.SEAM_RIB
    t, d_r, ld = T['t'], T['t'] + T['clr'] + R['proud'], R['lead']
    z0, z1 = P.Z_SEAM, P.Z_SEAM - T['h']
    return [(t - 0.01, z0 + 0.01), (d_r, z0 + 0.01), (d_r, z1 + ld), (d_r - ld, z1), (t - 0.01, z1)]


def seam_rib_spans():
    """{wall: [(a0, a1)]}: the crush ribs along each tongue run, SEAM_RIB['pitch'] apart and centred on the run, none
    within j1_keep of the USB port's middle (J1_Y, the right wall) or end_keep of a run's end."""
    R = P.SEAM_RIB
    out = {}
    for wall, segs in seam_tongue_runs().items():
        spans = []
        for a0, a1 in segs:
            lo, hi = a0 + R['end_keep'], a1 - R['end_keep']
            if hi - lo < R['len']:
                continue
            n = int((hi - lo - R['len']) // R['pitch']) + 1
            c0 = (lo + hi) / 2 - (n - 1) * R['pitch'] / 2
            for i in range(n):
                c = c0 + i * R['pitch']
                if wall == 'right' and abs(c - P.J1_Y) < R['j1_keep']:
                    continue
                spans.append((c - R['len'] / 2, c + R['len'] / 2))
        out[wall] = spans
    return out


def summary_v2():
    r = seam_tongue_runs()
    la = cover_latches()
    ribs = seam_rib_spans()
    return dict(tongue_mm=round(sum(b - a for s in r.values() for a, b in s), 1),
                runs={w: [[round(a, 2), round(b, 2)] for a, b in s] for w, s in r.items()},
                ribs={w: [round((a + b) / 2, 2) for a, b in s] for w, s in ribs.items()},
                rib_count=sum(len(s) for s in ribs.values()),
                cover_latches=la, cover_latch_count=sum(len(v) for v in la.values()))


if __name__ == '__main__':
    import json
    print(P.SIZE, json.dumps(summary_v2(), indent=1))
