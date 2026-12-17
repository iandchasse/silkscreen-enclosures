"""The panel (glass) and its FPC tail, in the board frame.

The tail leaves the glass's bottom (FPC) edge on the TFT's front face, bends down 1.0 past the edge, drops through the
board's ribbon slot (board y 5.75-7.05) at its centre line, bends again under the board and runs along its back into J2,
whose contacts end at board y 24.0. The last PANEL['stiff'] of the tail is the PI stiffener and stays straight.

path() gives the centre line as (y, z) points and its length; fpc_solid() sweeps the tail's width over it (the flare's
full width where the flare is, the 12.5 tail after it) for the interference checks; reach() is the slack left.
"""
import math
import cadquery as cq
import params as P
from geom import box

PNL = P.PANEL
Z_FPC = P.DISP_REAR + PNL['tft'] + PNL['flex_t'] / 2     # the flex's centre line where it lies on the TFT's front face
Z_BACK_RUN = -0.60 + P.BOARD_DZ                           # its centre line along the board's back: J2's slot (z -1.085..-0.085)
SLOT_C = sum(P.SLOT_Y) / 2


def glass():
    x0, x1, y0, y1 = P.GLASS
    return box(x0, x1, y0, y1, P.DISP_REAR, P.LIP)


def path(n_arc=24):
    """(points, length): the tail's centre line from the glass edge to its end in J2, as (y, z)."""
    R1 = R2 = P.FPC_BEND_R
    pts = [(P.G, Z_FPC), (SLOT_C + R1, Z_FPC)]
    c1 = (SLOT_C + R1, Z_FPC - R1)
    for i in range(1, n_arc + 1):
        a = math.pi / 2 + (math.pi / 2) * i / n_arc
        pts.append((c1[0] + R1 * math.cos(a), c1[1] + R1 * math.sin(a)))
    c2 = (SLOT_C + R2, Z_BACK_RUN + R2)
    pts.append((SLOT_C, c2[1]))
    for i in range(1, n_arc + 1):
        a = math.pi + (math.pi / 2) * i / n_arc
        pts.append((c2[0] + R2 * math.cos(a), c2[1] + R2 * math.sin(a)))
    pts.append((P.J2_END_Y, Z_BACK_RUN))
    length = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    return pts, length


def reach():
    pts, L = path()
    stiff_start = P.J2_END_Y - PNL['stiff']
    return dict(path_mm=round(L, 3), tail_mm=PNL['tail'], slack_mm=round(PNL['tail'] - L, 3),
                stiffener_straight=bool(SLOT_C + P.FPC_BEND_R <= stiff_start), stiffener_from_y=round(stiff_start, 2),
                glass_edge_y=P.G, slot_centre_y=SLOT_C, z_on_glass=round(Z_FPC, 3), z_on_back=Z_BACK_RUN)


def _flare_x(s):
    """x span of the tail at arc length s from the glass edge (board frame)."""
    gx = P.GLASS[0]
    f0, f1 = PNL['flare']
    t0, t1 = PNL['fpc']
    wide_to = 1.736                                        # the bond end stays full width to here past the edge
    if s <= wide_to:
        return gx + f0, gx + f1
    k = min(1.0, (s - wide_to) / (PNL['flare_len'] - wide_to))
    return gx + f0 + (t0 - f0) * k, gx + f1 + (t1 - f1) * k


def fpc_solid(step=0.5):
    """The tail as a thin solid (flex_t thick) swept over path(), in segments, each as wide as the tail is there."""
    pts, _ = path()
    t = PNL['flex_t']
    out = None
    s = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = math.dist(a, b)
        if seg < 1e-6:
            continue
        x0, x1 = _flare_x(s + seg / 2)
        s += seg
        (y0, z0), (y1, z1) = a, b
        dy, dz = (y1 - y0) / seg, (z1 - z0) / seg
        ny, nz = -dz * t / 2, dy * t / 2
        quad = [(y0 + ny, z0 + nz), (y1 + ny, z1 + nz), (y1 - ny, z1 - nz), (y0 - ny, z0 - nz)]
        w = cq.Workplane('YZ').polyline(quad).close().extrude(x1 - x0).translate((x0, 0, 0))
        out = w if out is None else out.union(w)
    # the bonded part on the glass: from the edge 1.32 onto the TFT
    gx = P.GLASS[0]
    f0, f1 = PNL['flare']
    out = out.union(box(gx + f0, gx + f1, P.G, P.G + 1.32, Z_FPC - t / 2, Z_FPC + t / 2))
    return out


if __name__ == '__main__':
    import json
    print(P.SIZE, json.dumps(reach(), indent=1))
