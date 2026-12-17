"""Side keys (v6): a key for each of the board's five edge switches (SW1, SW4, SW10 on its +X edge, SW5, SW7 on its -X
edge), printed in place in the T cover. They are optional (Ian: "nice, not necessary"); the case works without them.

v6 (Ian 2026-12-12: "I'd like if the pressing mechanism was reactive more to force on the edge of the device with a hint of
vertical force, more diagonal if anything, rather than forced horizontal where the fingers can't really press it ...
This could maybe make it so a mechanism can be similar to the 4 buttons on the front where they have a living spring
printed in place. That would also help with the assembly of these buttons and avoid having to use those rails"):

  tab     the spine's edge over the key's w: the T cover between two slits (SIDE_KEY's slit, 0.5), from the flexure out to the
          cover's chamfered edge. A press on the edge, straight down or diagonally in, turns it about its flexure
  flexure the tab's root, the cover thinned to flex_t (two layers on the bed: its outer face is the back's own face, so it
          does not show) over flex_L, the key's full width, hinged along Y inboard of the switch
  flank   under the tab, the wall's top over the key's w: the key's face on the spine's side, down to flank_bottom, over
          the gap G to the notch's floor (the cove's top line), which it never reaches in use
  rod     hanging inside the wall from the tab, its nose (a flat nose_flat tall, 45-degree flanks: an overhang the cover's
          print lays, and the lead-in as the cover goes on) resting on the plunger: the tab's turn swings it in
  ledge   on the back shell's wall under the rod's foot, ledge_gap below it: a hard press anywhere on the key ends there
          (with the switch's own stop), so the two-layer flexure is never over-bent (checks.side_keys)

The key swings in about its flexure: its edge moves mostly toward the front, the nose in onto the plunger. A press straight
in on the flank works too, but needs about 3.5 times the force: the edge is where it is meant to be pressed. v4's sliding
keys, their skis and the midplate's rails are gone (archive/v5-src/sidekeys.py).
"""
import math

import cadquery as cq

import hw
import params as P
import shape
from geom import box

K = P.SIDE_KEY


def per_key(name, ref):
    v = K[name]
    return v.get(ref, v['*']) if isinstance(v, dict) else v


def geometry(ref):
    """Numbers for one key, board frame; s = +1 for a +X switch. x_f1 is the flexure's end (the rigid tab starts there),
    x_f0 its root; the rod hangs from x_rod_in to x_rod_out; the nose's face stands g0 off the plunger's tip (< 0: into
    it) on the board the key is drawn for (Rev 1.0, but Rev 1.03 for SIDE_NOSE_REV103's), x_tip that board's tip."""
    s = P.SIDE_KEYS[ref]
    sw = hw.switch(ref)
    y = sw['face'][1]
    rev = '1.03' if ref in P.SIDE_NOSE_REV103 else '1.0'
    x_tip = sw['face'][0] + (s * P.SIDE_REV103.get(ref, 0.0) if rev == '1.03' else 0.0)
    x0, xi0, xi1, x1 = shape.band_x()
    x_wi, x_wo = (xi1, x1) if s > 0 else (xi0, x0)
    w = per_key('w', ref)
    out = P.SIDE_ROD_OUT.get(ref, 0.0)                          # the rod moved outboard, into the wall's pocket
    x_rod_by_wall = x_wi - s * K['rod_wall_clr']
    x_rod_out = x_rod_by_wall + s * out
    x_rod_in = x_rod_out - s * K['rod_t']
    # the flexure does not move with the rod (and keeps this order of sums: the slide cover's notch ends at x_f0, and its
    # STL must stay byte-identical)
    x_f1 = x_rod_by_wall - s * K['rod_t'] - s * 0.05
    x_f0 = x_f1 - s * K['flex_L']
    g0 = P.SIDE_G0[ref]
    x_nose = x_tip + s * g0
    z_n = sw['face'][2] + P.BOARD_DZ
    L_n = abs(x_rod_in - x_nose)
    # the case stops' heights on the back shell's layer grid (whole layers from its bed, the seam), the key's on the
    # cover's (from Z_BACK): what prints is what the model takes
    import back
    z_floor = back.bz(K['floor'], 'back')
    z_ledge = round(K['rod_foot'] + per_key('ledge_gap', ref), 4)
    for z_, base in ((z_ledge, P.Z_SEAM), (z_floor, P.Z_SEAM), (K['flank_bottom'], P.Z_BACK), (K['rod_foot'], P.Z_BACK)):
        n_ = abs(z_ - base) / P.LAYER
        assert abs(n_ - round(n_)) < 1e-6, (ref, z_, base, 'off the layer grid')
    return dict(ref=ref, side=s, y=y, w=w, board=rev, x_tip=x_tip, x_wi=x_wi, x_wo=x_wo, x_f0=x_f0, x_f1=x_f1,
                x_rod_in=x_rod_in, x_rod_out=x_rod_out, x_nose=x_nose, g0=g0, z_nose=round(z_n, 4), nose_len=round(L_n, 3),
                nose_root=(round(z_n - K['nose_flat'] / 2 - L_n, 3), round(z_n + K['nose_flat'] / 2 + L_n, 3)),
                z_flank=K['flank_bottom'], z_floor=z_floor, gap=round(z_floor - K['flank_bottom'], 3),
                z_foot=K['rod_foot'], ledge_gap=round(z_ledge - K['rod_foot'], 3), z_ledge=z_ledge,
                rod_out=out, rod_room=round(s * (x_rod_in - x_tip), 3),
                slit=(round(y - w / 2 - K['slit'], 3), round(y + w / 2 + K['slit'], 3)))


def notch_span(ref):
    """(lo, hi) along Y: the wall's notch at the key (the key and its slit each side)."""
    g = geometry(ref)
    return g['slit']


def _span(a, b):
    return (min(a, b), max(a, b))


def slits(ref):
    """The cover's two slits beside the key (through it, its rounded ends at the flexure's root), and the flexure's
    groove (the cover's inside cut away over flex_L, leaving flex_t on the bed)."""
    g = geometry(ref)
    s, y, w = g['side'], g['y'], g['w']
    sl = K['slit']
    out = []
    xa, xb = _span(g['x_f0'], g['x_wo'] + s * 2.0)
    for yc in (y - w / 2 - sl / 2, y + w / 2 + sl / 2):
        cut = box(xa, xb, yc - sl / 2, yc + sl / 2, P.Z_BACK - 1, P.LID_FLOOR_IN + 0.5)
        cut = cut.edges('|Z').edges('<X' if s > 0 else '>X').fillet(sl / 2 - 0.01)
        out.append(cut)
    fa, fb = _span(g['x_f0'], g['x_f1'])
    out.append(box(fa, fb, y - w / 2 - 0.01, y + w / 2 + 0.01, P.Z_BACK + K['flex_t'], P.LID_FLOOR_IN + 0.5))
    return out


def key_body(ref):
    """What the key adds under the cover's tab: the flank part (in the wall's notch, down to flank_bottom), the rod and
    its nose. Board frame, in the cover."""
    g = geometry(ref)
    s, y, w = g['side'], g['y'], g['w']
    ze = P.LID_FLOOR_IN + 0.01
    xa, xb = _span(g['x_rod_in'], g['x_wo'])
    flank = box(xa, xb, y - w / 2, y + w / 2, ze - 0.02, g['z_flank'])
    # its outer bottom edge, a 0.3 chamfer (the top of the key's flank in the cover's print)
    ch = cq.Workplane('XZ', origin=(0, y + w / 2 + 1, 0)).polyline(
        [(g['x_wo'] + s * 0.01, g['z_flank'] + 0.01), (g['x_wo'] - s * 0.3, g['z_flank'] + 0.01),
         (g['x_wo'] + s * 0.01, g['z_flank'] - 0.3)]).close().extrude(w + 2)
    flank = flank.cut(ch)
    ra, rb = _span(g['x_rod_in'], g['x_rod_out'])
    rod = box(ra, rb, y - K['rod_w'] / 2, y + K['rod_w'] / 2, g['z_flank'] - 0.01, g['z_foot'])
    # the nose: its flat face at x_nose, nose_flat tall about z_nose, 45-degree flanks back to the rod's inner face
    zn, fh, L = g['z_nose'], K['nose_flat'] / 2, g['nose_len']
    xr = g['x_rod_in'] + s * 0.01
    pts = [(xr, zn - fh - L - 0.01), (g['x_nose'], zn - fh), (g['x_nose'], zn + fh), (xr, zn + fh + L + 0.01)]
    nose = cq.Workplane('XZ', origin=(0, y + K['nose_w'] / 2, 0)).polyline(pts).close().extrude(K['nose_w'])
    return flank.union(rod).union(nose).clean()


def wall_cuts(ref, bz):
    """The back shell's notch at the key: the wall's whole thickness over the key and its slits, from its top down to the
    floor (the cove's top line), so the flank part stands in it G over the floor. bz puts a height on the shell's grid."""
    g = geometry(ref)
    s = g['side']
    lo, hi = g['slit']
    xa, xb = _span(g['x_wi'] - s * 0.6, g['x_wo'] + s * 2.0)
    out = [box(xa, xb, lo, hi, P.LID_FLOOR_IN - 1.0, bz(g['z_floor'], 'back'))]
    # the pocket the rod swings out into: into the wall's inner face, from the notch's floor to the ledge's top (open
    # toward the notch, so it prints with no overhang from the seam)
    pa, pb = _span(g['x_wi'] - s * 0.01, g['x_wi'] + s * P.SIDE_POCKET[ref])
    half = K['rod_w'] / 2 + 0.4
    out.append(box(pa, pb, g['y'] - half, g['y'] + half, bz(g['z_floor'], 'back') - 0.01, g['z_ledge']))
    return out


def ledge(ref):
    """The back shell's stop under the rod's foot: a block on the wall's inner face, standing on the shell's bed (the
    seam) up to ledge_gap under the foot, reaching in to ledge_clr off the plunger's tip so the foot lands on it all
    through its swing (it moves in as the key turns). No overhang: the shell prints from the seam."""
    g = geometry(ref)
    s, y = g['side'], g['y']
    xa, xb = _span(g['x_tip'] + s * K['ledge_clr'], g['x_wi'] + s * 0.3)
    return box(xa, xb, y - K['ledge_w'] / 2, y + K['ledge_w'] / 2, g['z_ledge'], P.Z_SEAM - 0.01)


def zone(ref, grow=0.05):
    """(x0, x1, y0, y1, z0, z1): a box round the key's moving part (the tab from the flexure's end, the flank, the rod),
    for the checks to take it out of the cover's mesh."""
    g = geometry(ref)
    s, y, w = g['side'], g['y'], g['w']
    xa, xb = _span(g['x_f1'], g['x_wo'] + s * 0.01)
    xa, xb = (min(xa, g['x_nose']), xb) if s > 0 else (xa, max(xb, g['x_nose']))
    return (xa - grow, xb + grow, y - w / 2 - grow, y + w / 2 + grow, P.Z_BACK - grow, g['z_foot'] + grow)


def kinematics(ref):
    """The numbers checks.side_keys' flexure model needs, in the key's own frame: u outward from the flexure's end, h
    below the flexure's mid-plane."""
    g = geometry(ref)
    s = g['side']
    t = K['flex_t']
    z_fm = P.Z_BACK + t / 2
    u = lambda x: s * (x - g['x_f1'])
    return dict(L=K['flex_L'], t=t, b=g['w'], u_n=u(g['x_tip']), h_n=g['z_nose'] - z_fm, u_c=u(g['x_wo'] - s * 0.4),
                h_c=0.0, u_b=u(g['x_wo']), h_b=g['z_flank'] - z_fm, u_f=u(g['x_wo']), h_f=-4.9 - z_fm,
                u_r=u(g['x_rod_out']), h_r=g['z_foot'] - z_fm, u_m=u(g['x_f1'] + s * 1.0), h_m=-0.3,
                z_fm=z_fm)


def info():
    keep = ('side', 'y', 'w', 'board', 'x_f0', 'x_f1', 'x_nose', 'g0', 'z_nose', 'nose_len', 'z_flank', 'z_floor', 'gap',
            'z_foot', 'ledge_gap', 'z_ledge', 'slit', 'rod_out', 'rod_room')
    return {ref: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in geometry(ref).items() if k in keep}
            for ref in P.SIDE_KEYS}


if __name__ == '__main__':
    import json
    print(P.SIZE, json.dumps(info(), indent=1))
    for ref in P.SIDE_KEYS:
        b = key_body(ref)
        print(ref, len(b.solids().vals()), b.val().isValid(), round(b.val().Volume(), 2))
