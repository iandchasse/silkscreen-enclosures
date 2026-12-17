"""The grip (v3, Ian 2026-12-10: "make the holding side hump more pronounced than the section where the board is"): a
block on the T cover's hump, HUMP_RISE behind the spine, so the hump stands proud of the spine as well as of the thin
zones, the whole length of the grip edge (v2's hump was level with the spine: it only gave a hold beside the thin zones).

Its plan is the hump's (shape.grip_corners: the device's R5 corners on the chin, square where it meets the device's sides).
Printed flat face down (its face on the T cover, Z_BACK, on the bed): the top and its R GRIP['r_top'] round are top
surfaces, the only overhang its 45-degree bed chamfer. The screws (M2 x 12) clamp it, the T cover and the back shell to
the tub: each head in a counterbore from its top (flush), the shank through a clearance bore.
"""
import params as P
import shape
from geom import zcyl


def build():
    pts, radii = shape.grip_corners()
    g = shape.rounded_prism(pts, radii, P.Z_HUMP, P.Z_BACK)
    g = g.faces('>Z').edges().chamfer(P.GRIP['chamfer'])
    g = g.faces('<Z').edges().fillet(P.GRIP['r_top'])
    import hw
    # v6: the board screws (H3 / H4) go in through the grip as its own screws do (the same counterbore and length)
    for x, y in list(P.SCREWS) + [hw.hole(r) for r in P.BOARD_SCREW_HOLES]:
        g = g.cut(zcyl(x, y, P.Z_HUMP - 1, P.Z_BACK + 1, P.M2_CLEAR))
        g = g.cut(zcyl(x, y, P.Z_HUMP - 1, P.Z_HUMP + P.M2_HEAD_CB_DEPTH, P.M2_HEAD_CB))
    return g.clean()


def info():
    return dict(z=[P.Z_HUMP, P.Z_BACK], rise_over_spine=P.HUMP_RISE, r_top=P.GRIP['r_top'],
                thickness=dict(grip=round(P.Z_FRONT - P.Z_HUMP, 2), spine=round(P.Z_FRONT - P.Z_BACK, 2),
                               thin=round(P.Z_FRONT - P.Z_THIN, 2)),
                screw=f'M2 x {P.SCREW_L:g}', head_seat=round(P.Z_HUMP + P.M2_HEAD_CB_DEPTH, 3))


if __name__ == '__main__':
    import time
    t0 = time.time()
    m = build()
    v = m.val()
    print(P.SIZE, 'solids', len(m.solids().vals()), 'valid', v.isValid(), 'vol', round(v.Volume(), 1), f'{time.time() - t0:.1f}s')
    print(info())
