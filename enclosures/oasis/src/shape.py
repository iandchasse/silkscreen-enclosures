"""The v2 back's zones (board frame), as plan polygons (shapely) and numbers, shared by the back shell, the T cover, the
tub, the midplate and the checks.

  T region    the spine over the board (BAND_X, from the hump to the far edge) and the hump along the chin (the device's
              full height in portrait, from the chin edge to HUMP_Y): the T cover's roof and the walls under its edge
  thin zones  the rest of the outline: the screen only, a THIN_T plate behind the midplate's springs
  walls       the T region's outline, WALL_T thick (END_WALL_T at the hump's ends, CHIN_WALL_T on the chin), from the
              seam (Z_SEAM) to the T cover's inner face (LID_FLOOR_IN)

The spine's walls stand where the side keys' caps need them (caps()): the collar's inner face clears its switch's body by
the cap's stop and 0.3, at rest.
"""
from functools import lru_cache

import shapely.geometry as sg
from shapely.ops import unary_union

import hw
import params as P

SIDE = {'SW1': +1, 'SW4': +1, 'SW10': +1, 'SW5': -1, 'SW7': -1}


@lru_cache(maxsize=1)
def band_x():
    """(x_out0, x_in0, x_in1, x_out1): the spine's walls' outer and inner faces. v6 keeps v4's walls (BAND_IN), which
    v4 placed for its sliding keys (their stop, collar and clearance off each switch's housing face)."""
    x_in0, x_in1 = P.BAND_IN
    return x_in0 - P.WALL_T, x_in0, x_in1, x_in1 + P.WALL_T


def rounded_poly(pts, radii, n=16):
    """A shapely polygon through the corner points `pts` (counter-clockwise), each corner rounded with its radius (convex
    or concave alike: the arc is tangent to both edges)."""
    import math
    out = []
    m = len(pts)
    for i in range(m):
        v, p, q = pts[i], pts[i - 1], pts[(i + 1) % m]
        r = radii[i]
        if r <= 0:
            out.append(v)
            continue
        a = ((p[0] - v[0]), (p[1] - v[1]))
        b = ((q[0] - v[0]), (q[1] - v[1]))
        la, lb = math.hypot(*a), math.hypot(*b)
        a, b = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        phi = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
        d = r / math.tan(phi / 2)
        t1 = (v[0] + a[0] * d, v[1] + a[1] * d)
        t2 = (v[0] + b[0] * d, v[1] + b[1] * d)
        bis = (a[0] + b[0], a[1] + b[1])
        lbis = math.hypot(*bis)
        c = (v[0] + bis[0] / lbis * r / math.sin(phi / 2), v[1] + bis[1] / lbis * r / math.sin(phi / 2))
        a1 = math.atan2(t1[1] - c[1], t1[0] - c[0])
        a2 = math.atan2(t2[1] - c[1], t2[0] - c[0])
        da = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi        # the short way round
        for k in range(n + 1):
            t = a1 + da * k / n
            out.append((c[0] + r * math.cos(t), c[1] + r * math.sin(t)))
    return sg.Polygon(out)


def outline():
    return rounded_poly([(P.OUT_X0, P.OUT_Y0), (P.OUT_X1, P.OUT_Y0), (P.OUT_X1, P.OUT_Y1), (P.OUT_X0, P.OUT_Y1)],
                        [P.CORNER_R] * 4)


def t_corners():
    """The T region's corners (counter-clockwise from the chin's -X end) and their plan radii (v3: T_CORNER)."""
    x0, _, _, x1 = band_x()
    C = P.T_CORNER
    pts = [(P.OUT_X0, P.OUT_Y0), (P.OUT_X1, P.OUT_Y0), (P.OUT_X1, P.HUMP_Y), (x1, P.HUMP_Y), (x1, P.OUT_Y1), (x0, P.OUT_Y1),
           (x0, P.HUMP_Y), (P.OUT_X0, P.HUMP_Y)]
    radii = [P.CORNER_R, P.CORNER_R, C['hump'], C['inside'], C['spine_end'], C['spine_end'], C['inside'], C['hump']]
    return pts, radii


def t_region():
    """The T region's plan (outer faces of its walls), its corners rounded (v3)."""
    pts, radii = t_corners()
    return rounded_poly(pts, radii)


def grip_region():
    """v3: the grip's plan, the hump's: the chin's corners the device's, its ends' inner corners T_CORNER['hump']."""
    C = P.T_CORNER
    return rounded_poly([(P.OUT_X0, P.OUT_Y0), (P.OUT_X1, P.OUT_Y0), (P.OUT_X1, P.HUMP_Y), (P.OUT_X0, P.HUMP_Y)],
                        [P.CORNER_R, P.CORNER_R, C['hump'], C['hump']])


def grip_corners():
    C = P.T_CORNER
    return ([(P.OUT_X0, P.OUT_Y0), (P.OUT_X1, P.OUT_Y0), (P.OUT_X1, P.HUMP_Y), (P.OUT_X0, P.HUMP_Y)],
            [P.CORNER_R, P.CORNER_R, C['hump'], C['hump']])


def rounded_prism(pts, radii, z0, z1):
    """A CadQuery prism z0..z1 on the rounded polygon (true arcs, as rounded_poly)."""
    import math
    import cadquery as cq
    segs = []
    m = len(pts)
    for i in range(m):
        v, p, q = pts[i], pts[i - 1], pts[(i + 1) % m]
        r = radii[i]
        if r <= 0:
            segs.append((v, v, None))
            continue
        a = ((p[0] - v[0]), (p[1] - v[1]))
        b = ((q[0] - v[0]), (q[1] - v[1]))
        la, lb = math.hypot(*a), math.hypot(*b)
        a, b = (a[0] / la, a[1] / la), (b[0] / lb, b[1] / lb)
        phi = math.acos(max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1])))
        d = r / math.tan(phi / 2)
        t1 = (v[0] + a[0] * d, v[1] + a[1] * d)
        t2 = (v[0] + b[0] * d, v[1] + b[1] * d)
        bis = (a[0] + b[0], a[1] + b[1])
        lbis = math.hypot(*bis)
        c = (v[0] + bis[0] / lbis * r / math.sin(phi / 2), v[1] + bis[1] / lbis * r / math.sin(phi / 2))
        mv = (v[0] - c[0], v[1] - c[1])
        lm = math.hypot(*mv)
        mid = (c[0] + mv[0] / lm * r, c[1] + mv[1] / lm * r)
        segs.append((t1, t2, mid))
    w = cq.Workplane('XY').workplane(offset=z0).moveTo(*segs[-1][1])
    for t1, t2, mid in segs:
        w = w.lineTo(*t1)
        if mid is not None:
            w = w.threePointArc(mid, t2)
    return w.close().extrude(z1 - z0)


def t_inner():
    """The T region inside its walls (the T cover's skirt and the hollow under it)."""
    x0, xi0, xi1, x1 = band_x()
    band = sg.box(xi0, P.HUMP_Y - P.WALL_T, xi1, P.OUT_Y1 - P.WALL_T)
    hump = sg.box(P.OUT_X0 + P.END_WALL_T, P.OUT_Y0 + P.CHIN_WALL_T, P.OUT_X1 - P.END_WALL_T, P.HUMP_Y - P.WALL_T)
    return unary_union([band, hump])


def thin_zones():
    return outline().difference(t_region())


def caps():
    """{ref: dict(side, y, z, face)}: each side key's cap, centred on its plunger as the board sits (BOARD_DZ)."""
    out = {}
    for ref, s in SIDE.items():
        sw = hw.switch(ref)
        out[ref] = dict(side=s, y=sw['face'][1], z=sw['face'][2] + P.BOARD_DZ, face=sw['face'][0])
    return out


def usb():
    """The plug's opening in the +X wall and its runway: centre (y, z), the opening's half-width (v3: the runway's), and
    the runway's x span."""
    _, _, _, x1 = band_x()
    w = P.RUNWAY['w']
    return dict(y=P.J1_Y, z=P.J1_Z + 0.07 + P.BOARD_DZ, half=w / 2, x0=x1, x1=x1 + P.RUNWAY['len'])


def reset():
    sw = hw.switch(P.RESET['ref'])
    return dict(y=sw['face'][1], z=sw['face'][2] + P.BOARD_DZ, face=sw['face'][0])


def far_screws():
    """v4: the far screws' axes, FAR_INSET in from the spine's far corners (outside the 5.76's cell and beside the board's
    top-right corner and J6; past the 7.5's glass)."""
    x0, _, _, x1 = band_x()
    return [(round(x0 + P.FAR_INSET, 4), P.FAR_Y), (round(x1 - P.FAR_INSET, 4), P.FAR_Y)]


def far_stack():
    """The far screws' heights (board z), each on its part's layer grid: the head's seat in the T cover's boss (a socket
    head flush with the back), the boss's end (0.6 of plastic under the head), the tub's pillar's end (round 7: AT the
    boss's end, on the tub's grid at or just past it, so the boss bears on it: a compression column; v4-v6 stopped it
    short and the screw pulled it), the screw's tip, the top of the pilot's relief (THREAD_TARGET of thread, the 4.26's
    rule) and the pilot's end (FACE_WALL_MIN under the face). boss_overlap: how far the pillar's end stands past the
    boss's end with the cover home (0 on the 5.76, whose grids meet there; 0.05 on the 7.5: its cover's far corners stand
    that proud until the screw draws them)."""
    import math
    L = P.LAYER
    seat = P.Z_BACK + P.M2_HEAD_CB_DEPTH                               # T cover grid (from Z_BACK)
    boss_end = seat + 3 * L
    k = math.ceil((P.Z_FRONT - boss_end) / L - 1e-9)                   # tub grid, at or just past the boss's end
    pillar_end = round(P.Z_FRONT - k * L, 4)
    tip = seat + P.FAR_SCREW_L
    relief_top = round(P.Z_FRONT - round((P.Z_FRONT - (tip - P.SCREW_TIP - P.THREAD_TARGET)) / L) * L, 4)
    relief_top = max(relief_top, pillar_end)
    pilot_end = round(P.Z_FRONT - round(P.FACE_WALL_MIN / L + 0.4999) * L, 4)
    return dict(seat=round(seat, 4), boss_end=round(boss_end, 4), pillar_end=pillar_end,
                boss_overlap=round(boss_end - pillar_end, 3), tip=round(tip, 4),
                relief_top=relief_top, pilot_end=pilot_end, thread=round(tip - P.SCREW_TIP - relief_top, 3),
                tip_to_pilot_end=round(pilot_end - tip, 3), tip_to_face=round(P.Z_FRONT - tip, 3))


def summary():
    x0, xi0, xi1, x1 = band_x()
    tz = thin_zones()
    return dict(band_outer=[x0, x1], band_inner=[xi0, xi1], band_width=round(x1 - x0, 2), hump_y=P.HUMP_Y,
                thin_zone_widths=[round(xi0 - P.WALL_T - P.OUT_X0, 2), round(P.OUT_X1 - x1, 2)],
                thin_zone_area_cm2=round(tz.area / 100, 1), t_region_area_cm2=round(t_region().area / 100, 1),
                z=dict(front=P.Z_FRONT, seam=P.Z_SEAM, thin_back=round(P.Z_THIN, 3), cover_in=P.LID_FLOOR_IN, back=P.Z_BACK,
                       grip=P.Z_HUMP),
                thickness=dict(thin=round(P.Z_FRONT - P.Z_THIN, 2), spine=round(P.Z_FRONT - P.Z_BACK, 2),
                               grip=round(P.Z_FRONT - P.Z_HUMP, 2)),
                corners=dict(plan=P.CORNER_R, t_region=P.T_CORNER, thin_edge=P.R_THIN_EDGE, cove=P.R_COVE,
                             grip_top=P.GRIP['r_top'], front_edge=P.FRONT_EDGE))


if __name__ == '__main__':
    import json
    print(P.SIZE, json.dumps(summary(), indent=1))
