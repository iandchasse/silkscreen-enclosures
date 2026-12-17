"""The slide cover, round 3 (v6, Ian 2026-12-12: "the slide cover is so huge and the 'kickstand' just popped off. Let's
drop the reversible requirement and maybe just make it be one of those old otterbox tablet cases where it had a simple
propping kickstand mechanism inside the cover", with a picture of Seidio's Dilex shield stand). Round 2 (v5: reversible,
its leg on two cones) is archive/v5-src/slidecover_v5_final.py.

It goes on the front only, as v5's front pose did: the plate gp off the front face, lip A hooking the thin zones' back
rounds, the prongs' ridges snapped into the chin corners; it slides on from the far end, prong end first, and stops on
the far end's U wall. With no back pose its walls stop at lip A (v5's ran on past the grip's back plane, the closed box
that made it huge).

The stand, the OtterBox / Seidio shield stand: the cover lies outer face down as a tray and the device stands in its
open (prong) end on its chin edge, the screen toward the open end and the keys in a row along the table, leaning back
theta onto a prop that flips up out of the plate:
  seat     the grip's chin-back round (R GRIP r_top) rests in a groove across the tray's floor, wall to wall; the groove
           takes the prop's push. Nothing stands in front of the keys
  prop     a panel of the plate behind the device, hinged across the cover, its free end toward the seat. It opens toward
           the inner face (up, in the stand) to alpha, where a heel on each of its knuckles lands on the plate's stop wall
           (v5's heel and wall, mirrored to the inner face). The device leans on its free end, low on the spine's back,
           and pushes it further open, onto the stop. The free end's face is cut back alpha - theta, so it lies flat there
  hinge    captive: v5's leg hung on two 0.8 cones that entered their sockets 0.3 mm, and it popped off. Here five prop
           knuckles alternate with the plate's on one continuous pin, fused to the plate's knuckles and to the plate past
           the slot's ends; the prop's knuckles turn on it in teardrop bores (their points toward the inner face, up in
           print), pin_clr round it. The prop comes off only if the pin or a knuckle breaks
  detents  v5's fingers hold it shut when the cover is carried; the nail notch at its free end
Everything prints in place, outer face down; the pin bridges between the plate's knuckles over the prop's.

The logo: the brand's lockup on the outer face behind the prop's stop wall, reading right in the carry pose; its two
inlay bodies give the two-colour version (plates3mf: modifier parts with no settings).

    python -B src/slidecover.py      (OASIS_SIZE=576 or 750): export, check, stand, pictures -> out/<size>/slidecover.json
"""
import json
import math
from pathlib import Path

import cadquery as cq
import shapely.affinity as sa
import shapely.geometry as sg

import logo
import params as P
import shape
from geom import box

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / P.SIZE

# lip_from_cove: lip A starts this far past the hump's cove (v5: at HUMP_Y + 0.3), so the device's hump, standing in the
# open end, clears it. pr_t: 1.0 (v5 0.8): the walls stop at lip A now, so the prongs are about half as tall; 1.0 gives
# back v5's snap (about 1 N a prong, 4.6 N to pull the cover off)
S = dict(cy=0.20, end_clr=0.20, gp=0.25, gn=0.33, tw=1.6, tp=3.6, tl=1.2, lip_deg=47.0,
         pr_t=1.0, pr_L=20.0, d_eng=0.9, d_pre=0.22, lead_deg=23.0, rem_deg=50.0, ridge_top=0.4,
         ridge_z=(-2.6, 2.2), key_clr=0.25, key_raise=0.8, pocket_x=0.6, bed_chamfer=0.6, lip_from_cove=0.3)
# The stand. theta: the device's recline from vertical; alpha: the prop's stop, from the floor (alpha > theta, so the
# device's lean pushes the prop onto its stop). front_margin: the chin's front edge at least this far in from the open
# end (the prongs' ridges stand in the first 4 mm); above_cove: the prop's contact this far up the spine's back past the
# cove (HUMP_Y + R_COVE). It is high (about 40 up the device), as an easel's: the seat must push the device back at
# atan(N cos theta / (W - N sin theta)) from vertical, N the prop's push, and the grip's round offers it only up to theta;
# a contact 26 up the device (the first try) needed 37 degrees, held by friction alone (stand(): seat_angle). phi: where
# that push puts the round in its groove (from vertical).
# groove: the seat, clr round the grip's round, depth into the plate, across the plate's whole width (the round is: the
# groove beside the prop only left it on the plate's strip ahead of the prop and by the walls, stand()'s seat overlap);
# its front side a ramp at theta, tangent to it, on which the chin face lies (the circle's own edge stood 0.36 into the
# chin face, which leaves the round at theta)
ST = dict(theta=22.0, alpha=40.0, front_margin=3.0, above_cove=28.0, phi=20.0,
          groove=dict(clr=0.3, depth=1.2, end=0.05, ramp_off=0.08, seat_gap=0.01))
# The prop: w across (inside the spine's back, clear of the side keys' tabs); n knuckles lp long between the plate's lP
# ones, gap apart; the pin pin_d, end_in into the plate past each end of the slot, pin_clr round it in the prop's bores
# (teardrops, their flats bore_top from the axis); slot round the prop; edge_gap from the knuckles to the stop wall; the
# heels' end faces (heel_face from the axis to the inner face, drafted heel_draft, 45-degree undersides).
PROP = dict(w=46.7, n=5, lp=5.5, lP=4.0, gap=0.4, end_in=3.0, pin_d=1.4, pin_clr=0.3, bore_top=1.3, slot=0.5,
            edge_gap=0.45, heel_face=0.8, heel_draft=0.2, corner_r=2.0, nail=dict(half_w=7.0, slot=1.5, chamfer=0.5))
DET = dict(len=12.0, w=0.9, slit=0.6, p_in=0.35, clr=0.3, bump_len=4.0, from_end=3.5)
LOGO_COVER = {'576': dict(wordmark=50.0, icon=30.0, gap=8.0), '750': dict(wordmark=62.0, icon=37.0, gap=10.0)}[P.SIZE]
E = 3000.0                                   # PLA, MPa (the detent's finger, the prongs)
MU = (0.3, 0.5)                              # the cover's outer face on a table


def frame():
    """The numbers in the board frame, the cover on the front (carry). Lip A: its 47-degree face tangent to the thin zone's
    back round, gn off it (round 1); the walls stop at its bottom."""
    s = S
    x_in1, x_in0 = P.OUT_X1 + s['cy'], P.OUT_X0 - s['cy']
    z_pi = P.Z_FRONT + s['gp']
    z_po = z_pi + s['tp']
    a = math.radians(s['lip_deg'])
    R = P.R_THIN_EDGE
    qt = -R + R * math.cos(a) + s['gn'] * math.cos(a)
    zt = P.Z_THIN + R - R * math.sin(a) - s['gn'] * math.sin(a)
    zA_wall = zt + (s['cy'] - qt) * math.tan(a)
    zA_tip = zt - (qt + R) * math.tan(a)
    zA_bot = zA_tip - s['tl']
    return dict(x_in=(x_in0, x_in1), x_out=(x_in0 - s['tw'], x_in1 + s['tw']), z_pi=z_pi, z_po=z_po, za=(z_pi + z_po) / 2,
                zA=(zA_wall, zA_tip, zA_bot), qA=-R, z_wb=zA_bot,
                lip_y0=P.HUMP_Y + P.R_COVE + s['lip_from_cove'], lip_y1=P.OUT_Y1 - P.CORNER_R,
                y_lead=P.OUT_Y0, y_far=P.OUT_Y1 + s['end_clr'] + s['tw'],
                ridge_y=P.OUT_Y0 + P.CORNER_R - math.sqrt(P.CORNER_R ** 2 - (P.CORNER_R - (s['d_eng'] - s['d_pre'])) ** 2),
                play_front=s['gp'] + s['gn'] / math.sin(a), lift_front=s['gn'] / math.sin(a))


# ---- the stand's numbers -----------------------------------------------------------------------------------------------

def _pocket_boxes():
    """[(x0, x1, y0, y1, z0, z1)]: the key caps' pockets in the plate's inner face (cover frame), open at the leading edge,
    deep enough for a cap that rests raised (checks._rest)."""
    import keycaps
    f = frame()
    s = S
    zc = P.Z_FRONT + P.KEY_CAP['t'] + s['key_raise'] + s['key_clr']
    out = []
    for x in P.KEY_X:
        x0, x1, y0, y1 = keycaps.plan(x)
        out.append((x0 - s['pocket_x'], x1 + s['pocket_x'], f['y_lead'] - 1, y1 + 0.6, f['z_pi'] - 1, zc))
    return out


def stand_design():
    """The stand as designed, in the cover frame: y along the cover, h up from the tray's floor (the plate's inner face;
    h = z_pi - z). The device's grip round's centre C (device frame yd_c, zd_c) sits at (y_C, h_C), pushed toward the open
    end against its groove (centre y_s, h_s) at phi; theta tilts it back toward the far end. The prop's free end lies on
    the spine's back (device z Z_BACK) t up the device from C, at (y_B, h_B); the prop, hinged on the plate's mid-plane at
    y_h, opened alpha, reaches it: L along its mid-plane. y_C is the larger of: the chin's front edge front_margin in from
    the open end, and the prop's free end (shut) clear of the key caps' pockets by its slot, the nail notch and 0.5."""
    th, al = math.radians(ST['theta']), math.radians(ST['alpha'])
    Rg = P.GRIP['r_top']
    yd_c, zd_c = P.OUT_Y0 + Rg, P.Z_HUMP + Rg
    u_f = Rg * math.sin(th) + (P.Z_FRONT - zd_c) * math.cos(th)
    G = ST['groove']
    Rs = Rg + G['clr']
    ph = math.radians(ST['phi'])
    h_s = Rs - G['depth']
    h_C = h_s - (Rs - Rg - G['seat_gap']) * math.cos(ph)
    t = P.HUMP_Y + P.R_COVE + ST['above_cove'] - yd_c
    s_b = P.Z_BACK - zd_c
    R = S['tp'] / 2
    h_B = h_C + t * math.cos(th) + s_b * math.sin(th)
    L = (h_B + R) / math.sin(al)
    dy_B = t * math.sin(th) - s_b * math.cos(th)
    dy_f = dy_B - L * (1 - math.cos(al))
    pocket_end = max(b[3] for b in _pocket_boxes())
    y_C = max(P.OUT_Y0 + ST['front_margin'] + u_f, pocket_end + 0.5 + PROP['nail']['slot'] + PROP['slot'] - dy_f)
    y_B = y_C + dy_B
    y_h = y_B + L * math.cos(al)
    y_s = y_C + (Rs - Rg - G['seat_gap']) * math.sin(ph)
    # the groove's profile: its circle (centre y_s, h_s) from its back edge round the bottom to theta forward, then the
    # ramp at theta (parallel to the chin face, ramp_off under it: tangent to a circle that much larger) up to the floor
    Rr = Rs + G['ramp_off']
    T = (y_s - Rr * math.sin(th), h_s - Rr * math.cos(th))
    F = (T[0] + T[1] / math.sin(th) * math.cos(th), 0.0)
    Bk = (y_s + math.sqrt(Rs ** 2 - h_s ** 2), 0.0)
    return dict(theta=ST['theta'], alpha=ST['alpha'], Rg=Rg, Rs=Rs, yd_c=yd_c, zd_c=zd_c, y_C=y_C, h_C=h_C,
                y_s=y_s, h_s=h_s, groove_T=T, groove_front=F[0], groove_back=Bk[0], t=t, s_b=s_b, y_B=y_B, h_B=h_B, L=L,
                y_h=y_h, y_f=y_h - L, front_edge_y=y_C - u_f,
                front_edge_h=h_C - Rg * math.cos(th) + (P.Z_FRONT - zd_c) * math.sin(th))


def prop_layout():
    """([(y0, y1)] the prop's knuckles, [(y0, y1)] the plate's between them): along the hinge, in the prop's local Y
    (centred on the cover), the prop's knuckles at both ends of its width."""
    w, n, lp, lP, g = PROP['w'], PROP['n'], PROP['lp'], PROP['lP'], PROP['gap']
    span = n * lp + (n - 1) * (lP + 2 * g)
    assert abs(span - w) < 1e-6, (span, w)
    y = -w / 2
    pk, Pk = [], []
    for i in range(n):
        pk.append((y, y + lp))
        y += lp
        if i < n - 1:
            Pk.append((y + g, y + g + lP))
            y += 2 * g + lP
    return pk, Pk


def prop_geom():
    """The prop's numbers. Local frame (as v5's leg): X along the prop from the hinge's axis toward its free end, Y across
    it (centred), Z the cover's z; _place turns it into the cover: local (X, Y) -> (x_c + Y, y_h - X). Z' = za - Z runs
    toward the inner face (the way it opens).
      R, e      the knuckles' radius (half the plate) and the stop wall's distance from the axis (R + edge_gap)
      L         the prop along its mid-plane (stand_design), x_inner_end its free end on the inner face (the face is cut
                back alpha - theta toward the outer face: delta)
      back      how far the plate's cutout runs past the axis (to the stop wall's plane on the inner face, + 0.2)
      xf        the detents' fingers' span along the prop"""
    f = frame()
    sd = stand_design()
    R = S['tp'] / 2
    e = R + PROP['edge_gap']
    al = math.radians(ST['alpha'])
    dl = math.radians(ST['alpha'] - ST['theta'])
    L = sd['L']
    w = PROP['w']
    x_c = (f['x_in'][0] + f['x_in'][1]) / 2
    xf1 = L - DET['from_end']
    back = (e + R * math.sin(al)) / math.cos(al) + 0.2
    return dict(R=R, e=e, za=f['za'], L=L, y0=-w / 2, y1=w / 2, alpha=al, delta=dl, x_inner_end=L + R * math.tan(dl),
                r_bore=PROP['pin_d'] / 2 + PROP['pin_clr'], back=back, xf=(xf1 - DET['len'], xf1), x_c=x_c,
                y_h=sd['y_h'], y_free=sd['y_f'], y_back=sd['y_h'] + back, xs=(x_c - w / 2, x_c + w / 2))


def _place(wp):
    """A Workplane from the prop's local frame into the cover frame: turned -90 degrees about z, then moved so that local
    (X, Y) lands on (x_c + Y, y_h - X)."""
    k = prop_geom()
    return wp.rotate((0, 0, 0), (0, 0, 1), -90).translate((k['x_c'], k['y_h'], 0))


def _place_box(x0, x1, y0, y1):
    """A plan box in the prop's local frame -> (x0, x1, y0, y1) in the cover frame."""
    k = prop_geom()
    return k['x_c'] + y0, k['x_c'] + y1, k['y_h'] - x1, k['y_h'] - x0


# ---- small builders ----------------------------------------------------------------------------------------------------

def _xz_prism(pts, y0, y1):
    """A prism along Y (y0..y1) of a polygon in (X, Z)."""
    return cq.Workplane('XZ', origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)


def _ycyl(r, y0, y1, za):
    """A cylinder of radius r about the hinge's axis (along Y at X 0, Z za), y0..y1."""
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, y1 - y0, cq.Vector(0, y0, za), cq.Vector(0, 1, 0)))


def _tri_x(x0, x1, pts_yz):
    """A prism along x of a (y, z) polygon."""
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts_yz).close().extrude(x1 - x0)


def _wall_prism(side, qz, y0, y1):
    """A prism along y of a profile in (q outward from the device's edge, z) on the wall at `side` (+1: +x)."""
    e = P.OUT_X1 if side > 0 else P.OUT_X0
    pts = [(e + side * q, z) for q, z in qz]
    return cq.Workplane('XZ', origin=(0, y1, 0)).polyline(pts).close().extrude(y1 - y0)


def _lip_A():
    """Lip A's profile (q, z), 0.4 into its wall (an overlap, not a shared face)."""
    f = frame()
    s = S
    qw, qi = s['cy'] + 0.4, s['cy']
    zw, zt, zb = f['zA']
    return [(qw, zw), (qi, zw), (f['qA'], zt), (f['qA'], zb), (qw, zb)]


def _ridge(side):
    """The snap ridge on the prong's inner face (round 1's): its plan profile extruded over ridge_z."""
    f = frame()
    s = S
    xo = f['x_out'][1] if side > 0 else f['x_out'][0]
    xpi = xo - side * s['pr_t']
    gap = abs(xpi - (P.OUT_X1 if side > 0 else P.OUT_X0))
    top = gap + s['d_eng']
    yr = f['ridge_y']
    y0 = f['y_lead'] + 0.1
    y_ld = yr - s['ridge_top'] / 2 - s['d_eng'] / math.tan(math.radians(s['lead_deg']))
    y_tr = yr + s['ridge_top'] / 2 + top / math.tan(math.radians(s['rem_deg']))
    pr = [(y0, 0.0), (max(y0, y_ld), gap), (yr - s['ridge_top'] / 2, top), (yr + s['ridge_top'] / 2, top), (y_tr, 0.0)]
    pts = [(xpi - side * p, y) for y, p in pr]
    poly = sg.Polygon([(xpi + side * 0.3, y0)] + pts + [(xpi + side * 0.3, y_tr)])
    z0, z1 = s['ridge_z']
    return logo.prism(poly, z0, z1)


def ridge_boxes():
    """[(x0, x1, y0, y1, z0, z1)]: where the ridges (and so their designed preload) are, cover frame."""
    f = frame()
    zr0, zr1 = S['ridge_z']
    out = []
    for side in (-1, 1):
        xo = f['x_out'][1] if side > 0 else f['x_out'][0]
        xa, xb = sorted((xo - side * 4.0, xo))
        out.append((xa, xb, f['y_lead'] - 0.5, f['ridge_y'] + 3.0, zr0 - 0.3, zr1 + 0.3))
    return out


# ---- the prop ----------------------------------------------------------------------------------------------------------

def _bumps():
    """[(side, x0, x1)]: the detents' bumps (on the plate's fingers) along the prop (local X)."""
    k = prop_geom()
    xf0, xf1 = k['xf']
    return [(side, xf1 - 0.5 - DET['bump_len'], xf1 - 0.5) for side in (-1, 1)]


def _heel_pts(k):
    """A prop knuckle's heel in (X, Z): past the axis on the inner face's side, its end face e from the axis from the inner
    face to heel_face from the axis, drafted heel_draft (it lands on the stop by its inner-face edge, v5's lesson), then a
    45-degree underside down to the knuckle (an overhang the print lays: the inner face is up)."""
    R, za, e = k['R'], k['za'], k['e']
    x1, z1 = -e + PROP['heel_draft'], PROP['heel_face']
    B = 2 * (x1 - z1)
    Cq = x1 ** 2 + z1 ** 2 - R ** 2
    s = (-B - math.sqrt(B * B - 8 * Cq)) / 4
    xb, zb = x1 + s, z1 - s
    pts = [(0.01, R), (-e, R), (x1, z1), (xb, zb), (0.01, zb)]
    return [(x, za - zp) for x, zp in pts]


def _teardrop_pts(k):
    """The bore's teardrop in (X, Z): 45-degree flanks off the circle toward the inner face (up in print), flat at
    bore_top from the axis."""
    rb, bt, za = k['r_bore'], PROP['bore_top'], k['za']
    c = rb / math.sqrt(2)
    hw = max(math.sqrt(2) * rb - bt, 0.02)
    pts = [(-c, c), (-hw, bt), (hw, bt), (c, c), (0.0, 0.0)]
    return [(x, za - zp) for x, zp in pts]


def prop():
    """The prop, shut, in the cover frame: its panel (the free end's corners rounded, its face cut back alpha - theta
    toward the outer face), its knuckles with their heels and bores, the notches round the plate's knuckles, the detents'
    grooves in its sides, the nail chamfer on its free end's inner edge."""
    f = frame()
    k = prop_geom()
    R, za, e = k['R'], k['za'], k['e']
    L, y0, y1 = k['L'], k['y0'], k['y1']
    td = math.tan(k['delta'])
    xi = k['x_inner_end']
    r = PROP['corner_r']
    g = shape.rounded_prism([(0.0, y0), (xi, y0), (xi, y1), (0.0, y1)], [0.0, r, r, 0.0], f['z_pi'], f['z_po'])
    m = 0.3
    g = g.cut(_xz_prism([(L + (R + m) * td, f['z_pi'] - m), (xi + 3.0, f['z_pi'] - m), (xi + 3.0, f['z_po'] + m),
                         (L - (R + m) * td, f['z_po'] + m)], y0 - 1.0, y1 + 1.0))
    pk, Pk = prop_layout()
    for a, b in pk:
        g = g.union(_ycyl(R, a, b, za)).union(_xz_prism(_heel_pts(k), a, b))
    for a, b in Pk:
        g = g.cut(_ycyl(e, a - PROP['gap'], b + PROP['gap'], za))
    for a, b in pk:
        g = g.cut(_ycyl(k['r_bore'], a - 0.05, b + 0.05, za)).cut(_xz_prism(_teardrop_pts(k), a - 0.05, b + 0.05))
    # the detents' grooves: the bump grown clr normal (clr * sqrt 2 along y and z)
    tip = DET['p_in'] + DET['clr'] * math.sqrt(2)
    for side, x0, x1 in _bumps():
        ys = y1 if side > 0 else y0
        b = tip + 1.0
        g = g.cut(_tri_x(x0 - 0.5, x1 + 0.5, [(ys + side * 1.0, za - b), (ys + side * 1.0, za + b), (ys - side * tip, za)]))
    # the nail chamfer: the free end's inner-face edge, over the nail notch's width
    n = PROP['nail']
    ch = n['chamfer']
    wedge = [(xi - ch, f['z_pi'] - 0.05), (xi + 0.3, f['z_pi'] - 0.05), (xi + 0.3, f['z_pi'] + ch + 0.3)]
    g = g.cut(_xz_prism(wedge, -n['half_w'], n['half_w']))
    g = _place(g)
    for bx in _pocket_boxes():
        g = g.cut(box(*bx))
    return g.clean()


def prop_cuts_and_adds():
    """(cuts, adds) on the plate for the prop: its cutout (the slot all round, past the axis to the stop wall's plane), the
    nail notch, the fingers' slits; the stop wall (the plate given back beyond the heels' end-face plane turned by alpha:
    -X cos(alpha) - Z' sin(alpha) = e), the plate's knuckles (each a cylinder on the axis and a web back to the plate), the
    pin through them all and into the plate past the slot's ends, the detents' bumps."""
    f = frame()
    k = prop_geom()
    sl = PROP['slot']
    R, za, e, al = k['R'], k['za'], k['e'], k['alpha']
    y0, y1, xi, back = k['y0'], k['y1'], k['x_inner_end'], k['back']
    r = PROP['corner_r'] + sl
    z0, z1 = f['z_pi'] - 0.5, f['z_po'] + 0.5
    cuts = [shape.rounded_prism([(-back, y0 - sl), (xi + sl, y0 - sl), (xi + sl, y1 + sl), (-back, y1 + sl)],
                                [0.0, r, r, 0.0], z0, z1)]
    n = PROP['nail']
    cuts.append(box(xi + sl - 0.5, xi + sl + n['slot'], -n['half_w'], n['half_w'], z0, z1))
    xf0, xf1 = k['xf']
    w, sl2 = DET['w'], DET['slit']
    for side in (-1, 1):
        ys = (y1 + sl) if side > 0 else (y0 - sl)                        # the finger's face toward the prop
        yo = ys + side * w                                                # its outer face
        cuts.append(box(xf0, xf1 + sl2, *sorted((yo, yo + side * sl2)), z0, z1))
        cuts.append(box(xf1, xf1 + sl2, *sorted((ys - side * 0.01, yo + side * sl2)), z0, z1))
    adds = []
    xw = lambda zp: -(e + zp * math.sin(al)) / math.cos(al)
    adds.append(_xz_prism([(-back - 0.01, f['z_pi']), (xw(R), f['z_pi']), (xw(-R), f['z_po']), (-back - 0.01, f['z_po'])],
                          y0 - sl, y1 + sl))
    pk, Pk = prop_layout()
    for a, b in Pk:
        adds.append(_ycyl(R, a, b, za))
        adds.append(box(-back - 0.01, 0.0, a, b, f['z_pi'], f['z_po']))
    adds.append(_ycyl(PROP['pin_d'] / 2, y0 - sl - PROP['end_in'], y1 + sl + PROP['end_in'], za))
    b = DET['p_in'] + sl
    for side, x0, x1 in _bumps():
        ys = (y1 + sl) if side > 0 else (y0 - sl)
        adds.append(_tri_x(x0, x1, [(ys + side * 0.3, za - b - 0.3), (ys + side * 0.3, za + b + 0.3), (ys - side * b, za)]))
    return [_place(c) for c in cuts], [_place(a) for a in adds]


def groove_runs():
    """[(x0, x1)]: the seat's groove, wall to wall (cut from the plate only: the prop's free end, shut, keeps its section;
    in the stand it is up on the spine)."""
    f = frame()
    G = ST['groove']
    return [(f['x_in'][0] + G['end'], f['x_in'][1] - G['end'])]


def groove_cuts():
    """The seat: its profile (stand_design: the circle, Rs round the grip's round, depth into the plate's inner face, and
    the front ramp at theta) along x over each run, cut 1 above the floor too."""
    f = frame()
    sd = stand_design()
    th = math.radians(ST['theta'])
    Rs, ys, hs = sd['Rs'], sd['y_s'], sd['h_s']
    b0 = -math.acos(hs / Rs)
    pts = [(sd['groove_front'], 0.0), sd['groove_T']]
    n = 24
    for i in range(0, n):
        b = th + (b0 - th) * i / n
        pts.append((ys - Rs * math.sin(b), hs - Rs * math.cos(b)))
    pts += [(sd['groove_back'], 0.0), (sd['groove_back'] + 0.5, 1.0), (sd['groove_front'] - 0.5, 1.0)]
    yz = [(y, f['z_pi'] - h) for y, h in pts]
    return [cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(yz).close().extrude(x1 - x0) for x0, x1 in groove_runs()]


def detent():
    """The detent's numbers: the finger's in-plane stiffness, the overlap it must give way by, the forces."""
    I = S['tp'] * DET['w'] ** 3 / 12
    k = 3 * E * I / DET['len'] ** 3
    d = DET['p_in']
    F = k * d
    phi = math.atan(0.3)
    return dict(finger_N_per_mm=round(k, 3), overlap_mm=d, finger_strain_pct=round(100 * 1.5 * DET['w'] * d / DET['len'] ** 2, 3),
                open_N_both=round(2 * F * math.tan(math.radians(45) + phi), 2))


# ---- the logo -----------------------------------------------------------------------------------------------------------

_LOGO = {}


def placed_logo():
    """{'wordmark' | 'icon': shapely geometry} on the outer face, reading right with the chin down (right = +x, up = +y) in
    the carry pose: the lockup centred across the plate, between the prop's stop wall and the far wall."""
    if _LOGO:
        return _LOGO
    k = prop_geom()
    L = LOGO_COVER
    span = L['wordmark'] + L['gap'] + L['icon']
    out = {}
    for name, cfg, along in (('wordmark', dict(P.LOGO_WORDMARK, axes=None, width=L['wordmark'], x=0.0, y=0.0), -span / 2 + L['wordmark'] / 2),
                             ('icon', dict(P.LOGO_ICON, axes=None, width=L['icon'], x=0.0, y=0.0), span / 2 - L['icon'] / 2)):
        g = logo.placed(cfg)
        b = g.bounds
        out[name] = sa.translate(g, along - (b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    y0 = k['y_back'] + 4.0
    y1 = P.OUT_Y1 + S['end_clr'] - 4.0
    for name in out:
        out[name] = sa.translate(out[name], k['x_c'], (y0 + y1) / 2)
    _LOGO.update(out)
    return _LOGO


def inlays():
    """{name: Workplane}: the bodies that fill the logo's engraving (the outer face's two layers)."""
    f = frame()
    d = P.LOGO_WORDMARK['depth']
    return {n: logo.prism(g, f['z_po'] - d, f['z_po']) for n, g in placed_logo().items()}


# ---- the cover -----------------------------------------------------------------------------------------------------------

def body():
    """The cover without its prop: plate, walls to lip A, lip A, prongs and ridges, the key caps' pockets, the seat's
    groove, the prop's cutout, stop wall, knuckles, pin, fingers and bumps, the logo's engraving."""
    f = frame()
    s = S
    x0o, x1o = f['x_out']
    x0i, x1i = f['x_in']
    g_in, g_out = s['end_clr'], s['end_clr'] + s['tw']
    R = P.CORNER_R
    y_far = f['y_far']
    plate = shape.rounded_prism([(x0o, f['y_lead']), (x1o, f['y_lead']), (x1o, y_far), (x0o, y_far)],
                                [0.0, 0.0, R + g_out, R + g_out], f['z_pi'], f['z_po'])
    plate = plate.faces('>Z').edges().chamfer(s['bed_chamfer'])
    y_fi = P.OUT_Y1 + g_in
    u = shape.rounded_prism([(x1i, f['y_lead']), (x1o, f['y_lead']), (x1o, y_far), (x0o, y_far), (x0o, f['y_lead']),
                             (x0i, f['y_lead']), (x0i, y_fi), (x1i, y_fi)],
                            [0.0, 0.0, R + g_out, R + g_out, 0.0, 0.0, R + g_in, R + g_in], f['z_wb'], f['z_pi'] + 0.3)
    c = plate.union(u)
    for side in (-1, 1):
        c = c.union(_wall_prism(side, _lip_A(), f['lip_y0'], f['lip_y1']))
    for side in (-1, 1):
        xo = x1o if side > 0 else x0o
        xin = x1i if side > 0 else x0i
        c = c.cut(box(*sorted((xin, xo - side * s['pr_t'])), f['y_lead'] - 1, f['y_lead'] + s['pr_L'], f['z_wb'] - 1, f['z_po'] + 1))
        # the prong's strip of plate keeps a square outer edge at the bed (v5: with the bed chamfer Orca dropped its first
        # layer, support_read 2026-12-11)
        ch, y0, y1 = s['bed_chamfer'], f['y_lead'], f['y_lead'] + s['pr_L']
        c = c.union(_tri_x(*sorted((xo - side * s['pr_t'], xo)),
                           [(y0, f['z_pi']), (y0, f['z_po'] - ch), (y0 + ch, f['z_po']), (y1, f['z_po']), (y1, f['z_pi'])]))
        c = c.union(_ridge(side))
    for b in _pocket_boxes():
        c = c.cut(box(*b))
    for g_ in groove_cuts():
        c = c.cut(g_)
    cuts, adds = prop_cuts_and_adds()
    for k_ in cuts:
        c = c.cut(k_)
    for a_ in adds:
        c = c.union(a_)
    d = P.LOGO_WORDMARK['depth']
    for g in placed_logo().values():
        c = c.cut(logo.prism(g, f['z_po'] - d, f['z_po'] + 0.2))
    return c.clean()


def build():
    """(body, prop) Workplanes, the cover on the front, the prop shut."""
    return body(), prop()


def prong():
    """The prongs' snap (round 1's numbers; v6: their height is now the plate and the walls to lip A)."""
    f = frame()
    s = S
    h = f['z_po'] - f['z_wb']
    I = h * s['pr_t'] ** 3 / 12
    kp = 3 * E * I / s['pr_L'] ** 3
    F = kp * s['d_eng']
    phi = math.atan(0.3)
    return dict(height=round(h, 2), k_N_per_mm=round(kp, 3), force_N=round(F, 2),
                strain_pct=round(100 * 1.5 * s['pr_t'] * s['d_eng'] / s['pr_L'] ** 2, 2),
                push_on_N=round(2 * F * math.tan(math.radians(s['lead_deg']) + phi), 2),
                pull_off_N=round(2 * F * math.tan(math.radians(s['rem_deg']) + phi), 2), slide_drag_N=round(2 * 0.3 * F, 2))


def info():
    f = frame()
    k = prop_geom()
    sd = stand_design()
    pk, Pk = prop_layout()
    return dict(z=dict(plate_in=round(f['z_pi'], 3), plate_out=round(f['z_po'], 3), walls_bottom=round(f['z_wb'], 3)),
                z_play_front=round(f['play_front'], 3), lip_A_y=[round(f['lip_y0'], 2), round(f['lip_y1'], 2)], prong=prong(),
                stand=dict(theta_deg=ST['theta'], alpha_deg=ST['alpha'], seat_y=round(sd['y_s'], 2),
                           round_centre=[round(sd['y_C'], 2), round(sd['h_C'], 3)],
                           chin_front_edge=[round(sd['front_edge_y'], 2), round(sd['front_edge_h'], 2)],
                           contact_up_device_from_round=round(sd['t'], 2), contact=[round(sd['y_B'], 2), round(sd['h_B'], 2)],
                           groove=dict(runs=[[round(a, 2), round(b, 2)] for a, b in groove_runs()], r=round(sd['Rs'], 2),
                                       depth=ST['groove']['depth'])),
                prop=dict(hinge_y=round(k['y_h'], 2), free_end_y=round(k['y_free'], 2), L=round(k['L'], 2), w=PROP['w'],
                          x=[round(v, 2) for v in k['xs']], knuckles=dict(prop=len(pk), plate=len(Pk), lp=PROP['lp'], lP=PROP['lP'],
                          gap=PROP['gap']), pin_d=PROP['pin_d'], bore_r=round(k['r_bore'], 3), stop_wall_e=round(k['e'], 3),
                          face_cut_deg=round(math.degrees(k['delta']), 1), detent=detent()),
                size_mm=[round(f['x_out'][1] - f['x_out'][0], 1), round(f['y_far'] - P.OUT_Y0, 1), round(f['z_po'] - f['z_wb'], 1)])


# ---- export -------------------------------------------------------------------------------------------------------------

def export(out_dir=OUT):
    """The board frame (out/<size>/stl: slidecover.stl, -body, -prop, -inlay-<name>) and the print pose, outer face down,
    with its inlays in the same frame (out/<size>/print: slidecover.stl, slidecover-inlay-<name>.stl): the plate files'
    slide-cover plate."""
    import build as B
    from geom import tight_box
    out_dir = Path(out_dir)
    b, l = build()
    both = cq.Workplane(obj=cq.Compound.makeCompound([b.val(), l.val()]))
    st = out_dir / 'stl'
    B._export_stl(both, st / 'slidecover.stl')
    B._export_stl(b, st / 'slidecover-body.stl', tol=0.01, ang=0.1)
    B._export_stl(l, st / 'slidecover-prop.stl', tol=0.01, ang=0.1)
    for old in ('slidecover-leg.stl',):
        if (st / old).exists():
            (st / old).unlink()
    inl = inlays()
    for n, g in inl.items():
        B._export_stl(g, st / f'slidecover-inlay-{n}.stl', tol=0.01, ang=0.1)
    flip = both.rotate((0, 0, 0), (1, 0, 0), 180)
    bb = tight_box(flip)
    mv = (-bb.xmin, -bb.ymin, -bb.zmin)
    pr = out_dir / 'print'
    B._export_stl(flip.translate(mv), pr / 'slidecover.stl')
    for n, g in inl.items():
        B._export_stl(g.rotate((0, 0, 0), (1, 0, 0), 180).translate(mv), pr / f'slidecover-inlay-{n}.stl', tol=0.01, ang=0.1)
    return b, l


# ---- poses --------------------------------------------------------------------------------------------------------------

def _rot_prop(m, alpha):
    """The prop (a Manifold, cover frame) opened alpha degrees about its hinge: its free end toward the inner face."""
    k = prop_geom()
    return m.translate([0, -k['y_h'], -k['za']]).rotate([alpha, 0, 0]).translate([0, k['y_h'], k['za']])


def stand_matrix(theta):
    """4x4: the device's frame -> the cover's, standing in it reclined theta degrees: its x reversed along the cover, its
    up (+y) leaning back toward the far end, its front (+z) toward the open end; its grip round's centre on
    stand_design's (y_C, h_C)."""
    import numpy as np
    f = frame()
    sd = stand_design()
    th = math.radians(theta)
    Rm = np.column_stack([(-1.0, 0.0, 0.0), (0.0, math.sin(th), -math.cos(th)), (0.0, -math.cos(th), -math.sin(th))])
    c_dev = np.array([(P.OUT_X0 + P.OUT_X1) / 2, sd['yd_c'], sd['zd_c']])
    c_cov = np.array([(f['x_in'][0] + f['x_in'][1]) / 2, sd['y_C'], f['z_pi'] - sd['h_C']])
    M = np.eye(4)
    M[:3, :3] = Rm
    M[:3, 3] = c_cov - Rm @ c_dev
    return M


def world_matrix():
    """4x4: the cover's frame -> the table's: the cover outer face down (turned about y), the table at z 0, the open end
    toward -y (the reader)."""
    import numpy as np
    f = frame()
    M = np.eye(4)
    M[0, 0], M[2, 2], M[2, 3] = -1.0, -1.0, f['z_po']
    return M


def _mf_xf(m, M):
    return m.transform(M[:3, :])


def _device(out_dir, raised=False):
    """The device (a Manifold), front frame: the printed parts and the key caps; raised: the caps and their tabs turned out
    by the most a cap rests raised (checks._rest, the stiffest switch, the tight corner)."""
    import checks as C
    import tub as T
    dev = None
    for n in ['tub', 'back', 'cover', 'grip']:
        m = C.mf_of(C.load(out_dir / 'stl' / f'{n}.stl'))
        dev = m if dev is None else dev + m
    piv = C._key_pivot()
    th = 0.0
    if raised:
        sw = C.SWITCH['T']
        g_least = sw['face'] - T.rod_y()[2] - 0.15 - 0.10 - sw['tip_tol']
        th = C._rest(piv, g_least, sw)['stiff'][2]
    for r in P.BOTTOM_SWITCHES:
        cap = C.mf_of(C.load(out_dir / 'stl' / f'keycap-{r}.stl'))
        dev = dev + (C._turn(cap, piv, th) if raised else cap)
    return dev, math.degrees(th)


def _cyl_mf(p0, p1, d):
    """A d cylinder (Manifold) from p0 to p1."""
    import numpy as np
    import trimesh
    import checks as C
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    v = p1 - p0
    c = trimesh.creation.cylinder(radius=d / 2, segment=[p0, p1], sections=32) if np.linalg.norm(v) > 0 else None
    return C.mf_of(c)


# ---- checks -------------------------------------------------------------------------------------------------------------

def check(out_dir=OUT, step=1.0):
    """The cover against the built device (out/<size>/stl) and its prop:
      front        at home nothing but the ridges' designed preload in the chin corners; along the slide (fully off to
                   home, step mm) nothing but the ridges riding the side faces; lifted past its play lip A catches it,
                   within it free
      caps_raised  the key caps resting raised (the tight corner, checks._rest) clear the cover's pockets
      usb          the cover on: a plug in J1 and its cable leaving the runway toward the back clear it
      prop_clear   the prop and the cover printed in place: their least gap (manifold min_gap) at least pin_clr
      prop_sweep   the prop opened in 1-degree steps: free of the cover (the detents' bumps aside: they give way) until the
                   stop, touching it at alpha (+-0.5)
      prop_captive the pin runs inside every prop knuckle's bore (the prop comes off only by breaking it), and moved 0.5
                   any way from half open the prop meets the cover; v5's leg came free after 0.3 (its cones' engagement)
      stand        the device standing in the cover on the open prop (stand())"""
    import checks as C
    out_dir = Path(out_dir)
    f = frame()
    k = prop_geom()
    st = out_dir / 'stl'
    bod = C.mf_of(C.load(st / 'slidecover-body.stl'))
    pr = C.mf_of(C.load(st / 'slidecover-prop.stl'))
    cov = bod + pr
    dev, _ = _device(out_dir)
    ridges = None
    for bx in ridge_boxes():
        r_ = C.box_mf(*bx)
        ridges = r_ if ridges is None else ridges + r_
    res, ok = {}, True

    def moved(dz):
        return C.vol((cov.translate([0, 0, dz]) ^ dev) - ridges.translate([0, 0, dz]))
    home = C.vol(cov ^ dev)
    stray = C.vol((cov ^ dev) - ridges)
    hits = []
    n = int((P.OUT_Y1 - P.OUT_Y0 + 2.0) / step) + 1
    for i in range(n):
        d = i * step
        v = C.vol((cov.translate([0, d, 0]) ^ dev) - ridges.translate([0, d, 0]))
        if v > C.EPS:
            hits.append(dict(off_home_mm=round(d, 2), overlap_mm3=round(v, 4)))
    lf = f['lift_front']
    r = dict(home_overlap_mm3=round(home, 4), home_outside_ridges_mm3=round(stray, 4), slide_steps=n, slide_hits=hits[:8],
             lifted_past_play_caught_mm3=round(moved(lf + 0.1), 4), lifted_within_play_mm3=round(moved(lf - 0.1), 4))
    o = stray <= C.EPS and not hits and r['lifted_past_play_caught_mm3'] > C.EPS and r['lifted_within_play_mm3'] <= C.EPS
    res['front'] = dict(ok=o, **r)
    ok &= o
    devr, th = _device(out_dir, raised=True)
    v = C.vol((cov ^ devr) - ridges)
    res['caps_raised'] = dict(ok=v <= C.EPS, cap_turn_deg=round(th, 2), overlap_mm3=round(v, 4))
    ok &= res['caps_raised']['ok']
    # USB with the cover on: the plug mated, its cable off the overmold's end along the runway to its ramp, then toward
    # the back
    plug, _ = C._plug(P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ)
    za = P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ
    x_end = P.J1_MOUTH_X + 0.45 + P.USB_PLUG['over_len']
    xr = shape.usb()['x1'] - 4.0
    cable = _cyl_mf((x_end - 0.5, P.J1_Y, za), (xr, P.J1_Y, za), 4.0) + _cyl_mf((xr, P.J1_Y, za), (xr, P.J1_Y, za - 14.0), 4.0)
    vp, vc = C.vol(plug ^ cov), C.vol(cable ^ cov)
    res['usb'] = dict(ok=vp <= C.EPS and vc <= C.EPS, plug_overlap_mm3=round(vp, 4), cable_overlap_mm3=round(vc, 4))
    ok &= res['usb']['ok']
    # the prop
    gap = bod.min_gap(pr, 2.0)
    res['prop_clear'] = dict(ok=gap >= PROP['pin_clr'] - 2e-3, least_gap_mm=round(gap, 3), designed_least=PROP['pin_clr'])
    ok &= res['prop_clear']['ok']
    bumps = None
    for side, x0, x1 in _bumps():
        ys = (k['y1'] + PROP['slot']) if side > 0 else (k['y0'] - PROP['slot'])
        bx = C.box_mf(*_place_box(x0 - 0.1, x1 + 0.1, *sorted((ys - side * 1.5, ys + side * 0.3))), k['za'] - 2.0, k['za'] + 2.0)
        bumps = bx if bumps is None else bumps + bx
    bod_nb = bod - bumps
    sweep, free_to, first = {}, None, None
    al = ST['alpha']
    for a in [x * 1.0 for x in range(0, int(al) - 2)] + [al - 2, al - 1, al - 0.5, al, al + 0.5, al + 1, al + 2]:
        gp = bod_nb.min_gap(_rot_prop(pr, a), 1.0)
        sweep[a] = round(gp, 3)
        if gp > 0.002:
            if first is None:
                free_to = a
        elif first is None:
            first = a
    o = free_to is not None and free_to >= al - 1.0 and first is not None and abs(first - al) <= 0.5
    res['prop_sweep'] = dict(ok=o, free_to_deg=free_to, first_contact_deg=first, gap_mm=sweep)
    ok &= o
    # captive: the pin's full section inside each of the prop's bores, over the knuckle; and nudged 0.5 any way from half
    # open, the prop meets the cover
    pk, _ = prop_layout()
    inside = []
    for a, b in pk:
        x0_, x1_ = k['x_c'] + a + 0.2, k['x_c'] + b - 0.2
        pin = C.box_mf(x0_, x1_, k['y_h'] - PROP['pin_d'] / 2 + 0.05, k['y_h'] + PROP['pin_d'] / 2 - 0.05,
                       k['za'] - PROP['pin_d'] / 2 + 0.05, k['za'] + PROP['pin_d'] / 2 - 0.05) ^ bod
        bore = C.box_mf(x0_, x1_, k['y_h'] - k['r_bore'] - 0.4, k['y_h'] + k['r_bore'] + 0.4, k['za'] - k['r_bore'] - 0.6,
                        k['za'] + k['r_bore'] + 0.4) ^ pr
        inside.append(dict(knuckle=[round(x0_, 2), round(x1_, 2)], pin_mm3=round(C.vol(pin), 3),
                           prop_round_it=C.vol(bore) > C.EPS))
    half = _rot_prop(pr, al / 2)
    nudges = {}
    for nm, d in (('+x', (0.5, 0, 0)), ('-x', (-0.5, 0, 0)), ('+y', (0, 0.5, 0)), ('-y', (0, -0.5, 0)), ('+z', (0, 0, 0.5)),
                  ('-z', (0, 0, -0.5))):
        nudges[nm] = round(C.vol(half.translate(list(d)) ^ bod), 4)
    o = all(i['pin_mm3'] > 0.5 and i['prop_round_it'] for i in inside) and all(v > C.EPS for v in nudges.values())
    res['prop_captive'] = dict(ok=o, pin_in_bores=inside, nudged_0p5_overlap_mm3=nudges,
                               release_mm=dict(v6=None, v5=0.3, note='v6: the pin runs through every knuckle; v5: the leg came '
                                               'free once an end moved 0.3 off its cone (its engagement)'), ok_v5=False)
    ok &= o
    s_ = stand(out_dir)
    res['stand'] = s_
    ok &= s_['ok']
    sz = v5_size()
    sz['ok'] = sz['depth_v6_mm'] <= 0.6 * sz['depth_v5_mm']
    sz['ok_v5'] = False
    res['size_vs_v5'] = sz
    ok &= sz['ok']
    res['ok'] = ok
    return res


def v5_size():
    """v5's cover (the reversible box) against v6's: footprint and depth, from v5's own frame()."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('slidecover_v5', ROOT / 'archive' / 'v5-src' / 'slidecover_v5_final.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    f5 = m.frame()
    f6 = frame()
    d5, d6 = f5['z_po'] - f5['z_wb'], f6['z_po'] - f6['z_wb']
    return dict(depth_v5_mm=round(d5, 1), depth_v6_mm=round(d6, 1), depth_saved_pct=round(100 * (1 - d6 / d5), 1),
                walls_v5='past the grip\'s back plane (both poses)', walls_v6='to lip A (the front only)')


# ---- the stand ----------------------------------------------------------------------------------------------------------

DENS = dict(glass=2.5, board=1.9, battery=2.2)              # g/cm3; the printed parts take their sliced grams


def stand(out_dir=OUT):
    """The device standing in the cover (stand_matrix), its round in the seat, the prop open at its stop: theta found as
    the recline at which the device's back first meets the prop (bisection on manifold min_gap); there
      contact       which part meets the prop and where (device frame), which must be the spine's back past the cove
      clearances    the device's least gap to the side walls (their designed cy: they guide it), the prongs' ridges (must
                    not touch), the rest of the cover (>= 0.5) and the prop but its free end (>= 0.5)
      seat          the grip's round to the groove (it rests in it: ~0, no overlap)
      dropped in    lowered into its pose from 15 above, the device meets nothing (it goes in past the ridges)
      balance       the centre of mass behind the seat, the prop's push N (the moment about the round's centre), the stop's
                    moment on the hinge and the heels' load; the press on a key cap (normal to the screen) that slides the
                    whole stand on the table (mu 0.3, 0.5), against the switch's click (MJTP1117 1.57, TS365ZJ 2.45 N)"""
    import numpy as np
    import trimesh
    import checks as C
    out_dir = Path(out_dir)
    st = out_dir / 'stl'
    f = frame()
    sd = stand_design()
    k = prop_geom()
    bod = C.mf_of(C.load(st / 'slidecover-body.stl'))
    pr = C.mf_of(C.load(st / 'slidecover-prop.stl'))
    po = _rot_prop(pr, ST['alpha'])
    names = ['tub', 'back', 'cover', 'grip'] + [f'keycap-{r}' for r in P.BOTTOM_SWITCHES]
    dev = {n: C.mf_of(C.load(st / f'{n}.stl')) for n in names}
    backs = ('cover', 'grip', 'back')

    def gap(th):
        M = stand_matrix(th)
        return min(_mf_xf(dev[n], M).min_gap(po, 8.0) for n in backs)
    lo, hi = 5.0, 45.0
    if gap(lo) <= 0.0:
        return dict(ok=False, note='the device meets the prop standing almost upright')
    if gap(hi) > 0.0:
        return dict(ok=False, note='the device never reaches the prop')
    for _ in range(40):
        mid = (lo + hi) / 2
        if gap(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    th = (lo + hi) / 2
    M = stand_matrix(th)
    Mi = np.linalg.inv(M)
    placed = {n: _mf_xf(m, M) for n, m in dev.items()}
    # the contact: overlap a little further back, the part and where it is on the device
    M2 = stand_matrix(th + 0.3)
    cont = {}
    for n in backs:
        ov = _mf_xf(dev[n], M2) ^ po
        if C.vol(ov) > 1e-6:
            bb = C.bbox(ov)
            c = Mi @ np.array([(bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2, 1.0])
            cont[n] = dict(overlap_mm3=round(C.vol(ov), 4), device_y=round(float(c[1]), 2), device_z=round(float(c[2]), 2))
    on_spine = 'cover' in cont and cont['cover']['device_y'] >= P.HUMP_Y + P.R_COVE + 1.0 and set(cont) == {'cover'}
    # clearances, by feature: the side walls (designed cy off the device's sides: they guide it), the prongs' ridges (must
    # not touch), everything else (>= 0.5); the seat (the grip's round rests in it) and the prop's free end are contacts
    G = ST['groove']
    seat_boxes = None
    for x0, x1 in groove_runs():
        b_ = C.box_mf(x0 - 0.5, x1 + 0.5, sd['groove_front'] - 2.5, sd['groove_back'] + 0.5, f['z_pi'] - 4.0, f['z_po'] + 0.1)
        seat_boxes = b_ if seat_boxes is None else seat_boxes + b_
    ridges = None
    for bx in ridge_boxes():
        r_ = C.box_mf(*bx)
        ridges = r_ if ridges is None else ridges + r_
    x0i, x1i = f['x_in']
    sides = C.box_mf(f['x_out'][0] - 1, x0i + 0.3, -50, 200, -30, 30) + C.box_mf(x1i - 0.3, f['x_out'][1] + 1, -50, 200, -30, 30)
    tip_keep = _rot_prop(C.box_mf(k['xs'][0] - 2, k['xs'][1] + 2, k['y_free'] + 6.0, k['y_back'] + 2, f['z_pi'] - 5,
                                  f['z_po'] + 5), ST['alpha'])
    po_rest = po ^ tip_keep                                  # the open prop but its last 6 mm (its free end)
    near = lambda part: min(m.min_gap(part, 3.0) for m in placed.values())
    g_walls = near((bod ^ sides) - ridges - seat_boxes)
    g_ridges = near(bod ^ ridges)
    g_rest = near(bod - sides - ridges - seat_boxes)
    g_prop = near(po_rest)
    g_seat = placed['grip'].min_gap(bod, 3.0)
    whole = None
    for m in placed.values():
        whole = m if whole is None else whole + m
    v_seat = C.vol(whole ^ bod)                              # nothing of the device inside the cover, anywhere
    clear_ok = g_walls >= S['cy'] - 0.02 and g_ridges >= 0.1 and g_rest >= 0.5 and g_prop >= 0.5 and g_seat <= 0.05 \
        and v_seat <= C.EPS
    # dropped in: the device lowered into its pose from 15 above (straight down in the stand: -z here), the prop open
    drop = {}
    for d in (15.0, 10.0, 7.0, 5.0, 3.0, 2.0, 1.0, 0.5):
        drop[d] = round(C.vol(whole.translate([0, 0, -d]) ^ (bod + po)), 4)
    drop_ok = all(v <= C.EPS for v in drop.values())
    # mass and balance
    sl = json.loads((out_dir / 'slice.json').read_text()) if (out_dir / 'slice.json').exists() else {}
    grams_src = {}

    def grams(n, t, fill):
        """The part's sliced grams while its STL is the mesh that was sliced (slice.json's stl_volume_mm3 within 1 mm3;
        v6 verifier, B2: a slide cover sliced before a change had been weighed); else its volume at PLA 1.24 x fill."""
        e = sl.get(n, {})
        v = abs(float(t.volume))
        if e.get('grams') and e.get('stl_volume_mm3') is not None and abs(float(e['stl_volume_mm3']) - v) <= 1.0:
            grams_src[n] = 'sliced'
            return float(e['grams'])
        grams_src[n] = 'estimate' + (' (slice stale)' if e.get('grams') else '')
        return v * 1.24e-3 * fill
    mass, com = 0.0, np.zeros(3)
    for n in ['tub', 'back', 'cover', 'grip', 'midplate'] + [f'keycap-{r}' for r in P.BOTTOM_SWITCHES]:
        t = trimesh.load(str(st / f'{n}.stl'))
        g = grams(n, t, 0.6)
        com += g * t.center_mass
        mass += g
    cell = None
    for n, d in DENS.items():
        p = st / f'{n}.stl'
        if p.exists():
            t = trimesh.load(str(p))
            g = abs(t.volume) * d / 1000
            com += g * t.center_mass
            mass += g
            if n == 'battery':
                cell = (g, np.array(t.center_mass))
    com_dev = com / mass
    com_cov = (M @ np.append(com_dev, 1.0))[:3]
    W = mass * 9.81e-3
    thr = math.radians(th)
    y_seat = sd['y_C'] - sd['Rg'] * math.sin(math.radians(ST['phi']))
    behind = float(com_cov[1]) - y_seat
    # the prop's push N on the device (along the back's normal at the contact), from moments about the round's centre
    t_c = (cont.get('cover', {}).get('device_y', sd['yd_c'] + sd['t'])) - sd['yd_c']
    N = W * (float(com_cov[1]) - sd['y_C']) / max(t_c, 1e-6)       # its line is square to the back, t_c up it from C
    # the seat's push on the device, from vertical: the round and the ramp offer it up to theta (their normals)
    seat_deg = math.degrees(math.atan2(N * math.cos(thr), W - N * math.sin(thr)))
    stop_M = N * k['L'] * math.sin(math.radians(ST['alpha']) - thr)
    g_cover = grams('slidecover', trimesh.load(str(st / 'slidecover.stl')), 0.55)
    W_all = W + g_cover * 9.81e-3
    slides = {f'mu {m_}': round(m_ * W_all / (math.cos(thr) - m_ * math.sin(thr)), 2) for m_ in MU}
    cell_room = _cell_room(out_dir, M, mass, com, cell, sd, t_c, thr)
    out = dict(theta_deg=round(th, 2), theta_design_deg=ST['theta'], contact=cont, contact_on_spine=on_spine,
               least_gap_mm=dict(side_walls=round(g_walls, 3), ridges=round(g_ridges, 3), rest_of_cover=round(g_rest, 3),
                                 prop_but_its_end=round(g_prop, 3)),
               seat_gap_mm=round(g_seat, 3), seat_overlap_mm3=round(v_seat, 4), dropped_in_overlap_mm3=drop,
               mass_g=round(mass, 1), cover_g=round(g_cover, 1), grams_from=grams_src,
               com_height_mm=round(f['z_pi'] - float(com_cov[2]), 1), com_behind_seat_mm=round(behind, 1),
               prop_push_N=round(N, 2), seat_angle_deg=dict(needed=round(seat_deg, 1), offered=ST['theta']),
               stop_moment_Nmm=round(stop_M, 1), heel_load_N=round(stop_M / k['e'], 2),
               key_press_slides_stand_N=slides, key_click_N=dict(MJTP1117=1.57, TS365ZJ=2.45), heavier_cell=cell_room)
    out['ok'] = bool(abs(th - ST['theta']) <= 2.0 and on_spine and clear_ok and drop_ok and behind >= 5.0
                     and seat_deg <= ST['theta'] - 1.0)
    out['_theta'] = th
    return out


def _seat_needed(m_g, y_com, sd, t_c, thr):
    """The angle from vertical (deg) at which the seat must push a device of m_g grams whose centre of mass is at y_com
    along the table (cover frame): the prop's push N from moments about the round's centre, t_c up the back."""
    W_ = m_g * 9.81e-3
    N_ = W_ * (y_com - sd['y_C']) / max(t_c, 1e-6)
    return math.degrees(math.atan2(N_ * math.cos(thr), W_ - N_ * math.sin(thr)))


def _cell_room(out_dir, M, mass, com, cell, sd, t_c, thr):
    """v6 verifier (R2), Ian: "the option of using a thicker battery as long as it fits with the case shut". The stand
    holds by the seat's shape while the centre of mass is no further than t_c sin(theta) past the round's centre along the
    table (stand(): the seat's push within theta of vertical). With the stock cell (battery.stl, DENS) swapped for one
    that fills the battery room (checks.battery_room's 503035 footprint, its whole thickness behind the midplate, the same
    density): the seat's angle then, and the friction at the seat it would need; and how many grams more at that cell's
    centre the shape alone still holds."""
    import numpy as np
    if cell is None:
        return None
    try:
        rooms = json.loads((Path(out_dir) / 'checks.json').read_text())['battery_room']['rooms']
        t_room = float(rooms['503035_footprint']['thickness_mm'])
    except (OSError, KeyError, ValueError):
        return None
    g0, c0 = cell
    (x0, x1), (y0, y1) = P.BATT['x'], P.BATT['y']
    g1 = (x1 - x0) * (y1 - y0) * t_room * DENS['battery'] / 1000
    c1 = np.array([(x0 + x1) / 2, (y0 + y1) / 2, P.MID_REAR - t_room / 2])
    m1 = mass - g0 + g1
    com1 = (com - g0 * c0 + g1 * c1) / m1
    cov = lambda p: float((M @ np.append(p, 1.0))[1])
    y_com0, y_com1, y_cell = cov(com / mass), cov(com1), cov(c1)
    th_deg = math.degrees(thr)
    need1 = _seat_needed(m1, y_com1, sd, t_c, thr)
    y_lim = sd['y_C'] + t_c * math.sin(thr)
    extra = math.inf if y_cell <= y_lim else mass * (y_lim - y_com0) / (y_cell - y_lim)
    return dict(stock_cell_g=round(g0, 1), room_thickness_mm=t_room, room_full_cell_g=round(g1, 1),
                room_full_seat_needed_deg=round(need1, 1), offered_deg=round(th_deg, 1),
                room_full_seat_friction_needed=round(math.tan(math.radians(max(0.0, need1 - th_deg))), 3),
                extra_g_at_cell_before_friction=None if math.isinf(extra) else round(extra, 1))


def _tm(m):
    import numpy as np
    import trimesh
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


# ---- pictures ------------------------------------------------------------------------------------------------------------

PICTURES = ('slidecover_on_front.png', 'slidecover_outer.png', 'slidecover_inner.png', 'slidecover_prop_open.png',
            'slidecover_stand_side.png', 'slidecover_stand_front.png', 'slidecover_stand_back.png',
            'slidecover_cut_hinge_heel.png', 'slidecover_cut_hinge_knuckle.png', 'slidecover_cut_pin.png',
            'slidecover_cut_detent.png', 'slidecover_cut_stand_seat.png', 'slidecover_cut_stand_prop.png',
            'slidecover_cut_lips.png')


def pictures(out_dir=OUT, theta=None):
    """Pictures first (Ian's rule for anything outside): on the front; the cover's outer and inner faces; the prop open;
    standing on the table (side, from the front, from behind); true sections through a prop knuckle (heel, stop wall, pin
    in its bore), a plate knuckle, along the pin, a detent, the stand's seat and the prop's free end on the spine, and
    lip A's channel."""
    import numpy as np
    import trimesh
    import pictures as PI
    from render import render
    import checks as C
    out_dir = Path(out_dir)
    st, pic = out_dir / 'stl', out_dir / 'pictures'
    tmp = out_dir / 'slidecover_tmp'
    tmp.mkdir(parents=True, exist_ok=True)
    s = lambda n: str(st / f'{n}.stl')
    Cc = PI.C
    col_cov, col_prop = '#7a8fa6', '#5f7690'
    f = frame()
    k = prop_geom()
    sd = stand_design()

    def save(tm, name):
        p = tmp / f'{name}.stl'
        tm.export(str(p))
        return str(p)
    dev = [(s('tub'), Cc['tub'], 1.0), (s('back'), Cc['back'], 1.0), (s('cover'), Cc['cover'], 1.0), (s('grip'), Cc['grip'], 1.0),
           (s('glass'), Cc['glass'], 1.0)] + [(s(f'keycap-{r}'), Cc['keycap'], 1.0) for r in P.BOTTOM_SWITCHES] + \
          [(str(p), Cc['inlay'], 1.0) for p in sorted(st.glob('cover-inlay-*.stl'))]
    inl = [(str(p), Cc['inlay'], 1.0) for p in sorted(st.glob('slidecover-inlay-*.stl'))]
    cov = [(s('slidecover-body'), col_cov, 1.0), (s('slidecover-prop'), col_prop, 1.0)] + inl
    for old in pic.glob('slidecover_*.png'):
        if old.name not in PICTURES:
            old.unlink()
    render(dev + cov, pic / 'slidecover_on_front.png', view='land_iso')
    render(cov, pic / 'slidecover_outer.png', view='front', ortho=True)
    render(cov, pic / 'slidecover_inner.png', view='iso_inside')
    prm = C.mf_of(C.load(st / 'slidecover-prop.stl'))
    po = _tm(_rot_prop(prm, ST['alpha']))
    p_open = save(po, 'prop-open')
    render([(s('slidecover-body'), col_cov, 1.0), (p_open, col_prop, 1.0)], pic / 'slidecover_prop_open.png', view='iso_inside')
    # standing on the table
    if theta is None:
        theta = stand(out_dir)['_theta']
    W = world_matrix()
    Md = W @ stand_matrix(theta)
    items = []
    for n, col in (('tub', Cc['tub']), ('back', Cc['back']), ('cover', Cc['cover']), ('grip', Cc['grip']), ('glass', Cc['glass'])) + \
            tuple((f'keycap-{r}', Cc['keycap']) for r in P.BOTTOM_SWITCHES):
        t = trimesh.load(s(n))
        t.apply_transform(Md)
        items.append((save(t, 'stand-' + n), col, 1.0))
    for p in sorted(st.glob('cover-inlay-*.stl')):
        t = trimesh.load(str(p))
        t.apply_transform(Md)
        items.append((save(t, 'stand-' + p.stem), Cc['inlay'], 1.0))
    cb = trimesh.load(s('slidecover-body'))
    cb.apply_transform(W)
    items.append((save(cb, 'stand-cover-body'), col_cov, 1.0))
    pw = po.copy()
    pw.apply_transform(W)
    items.append((save(pw, 'stand-prop'), col_prop, 1.0))
    allv = np.vstack([trimesh.load(i[0]).vertices for i in items])
    lo_, hi_ = allv.min(0), allv.max(0)
    table = save(trimesh.creation.box(bounds=[[lo_[0] - 15, lo_[1] - 30, -1.5], [hi_[0] + 15, hi_[1] + 15, 0.0]]), 'table')
    scene = items + [(table, '#9aa3ab', 1.0)]
    render(scene, pic / 'slidecover_stand_side.png', view='right', ortho=True)
    render(scene, pic / 'slidecover_stand_front.png', view='stand_front')
    render(scene, pic / 'slidecover_stand_back.png', view='stand_back')
    # sections: the hinge (cover frame) at a prop knuckle and at a plate knuckle, along the pin, a detent
    fill = [(s('slidecover-body'), col_cov), (s('slidecover-prop'), col_prop)]
    pk, Pk = prop_layout()
    xk = k['x_c'] + (pk[2][0] + pk[2][1]) / 2
    win = (k['y_h'] - 7, k['y_h'] + 6, f['z_pi'] - 1.0, f['z_po'] + 1.0)
    PI.section_plot(fill, 'x', xk, win, pic / 'slidecover_cut_hinge_heel.png',
                    title=f'prop knuckle, cut at x {xk:.1f}: the pin in its teardrop bore, the heel, the stop wall (inner face down, '
                          f'the prop toward the open end on the left)', scale=90)
    xP = k['x_c'] + (Pk[1][0] + Pk[1][1]) / 2
    PI.section_plot(fill, 'x', xP, win, pic / 'slidecover_cut_hinge_knuckle.png',
                    title=f'plate knuckle, cut at x {xP:.1f}: the pin fused in it, the prop notched round it', scale=90)
    PI.section_plot(fill, 'y', k['y_h'], (k['xs'][0] - 5, k['xs'][0] + 22, f['z_pi'] - 0.5, f['z_po'] + 0.5),
                    pic / 'slidecover_cut_pin.png', title=f'along the hinge (y {k["y_h"]:.1f}): the pin through the knuckles, '
                    f'fused in the plate\'s, {PROP["pin_clr"]} clear in the prop\'s', scale=45)
    yb = k['y_h'] - (_bumps()[0][1] + _bumps()[0][2]) / 2
    x_end = k['xs'][0] - PROP['slot']
    PI.section_plot(fill, 'y', yb, (x_end - 3.0, x_end + 2.5, f['z_pi'] - 0.5, f['z_po'] + 0.5), pic / 'slidecover_cut_detent.png',
                    title=f'detent, cut at y {yb:.1f}: the finger\'s bump in the prop\'s groove (the slit beside the finger)', scale=110)
    # the stand, in the table's frame: through a groove run (the grip's round in its seat) and through the prop's middle
    stand_fill = [(save(trimesh.load(i[0]), 'sec-' + Path(i[0]).stem), i[1]) for i in items if 'inlay' not in i[0]]
    xs_ = -((k['xs'][1] + f['x_in'][1]) / 2)                   # between the prop and the +x wall (world x is -x)
    ylo = sd['front_edge_y'] - 6
    PI.section_plot(stand_fill, 'x', xs_, (ylo, ylo + 30, -4.0, 22.0), pic / 'slidecover_cut_stand_seat.png',
                    title=f'standing, cut beside the prop: the grip\'s chin round in its seat, theta {theta:.1f} deg', scale=30)
    PI.section_plot(stand_fill, 'x', -k['x_c'], (ylo, k['y_back'] + 4, -4.0, sd['h_B'] + 18), pic / 'slidecover_cut_stand_prop.png',
                    title=f'standing, cut through the prop: its free end flat on the spine\'s back, its heels on the stop wall', scale=12)
    fill2 = [(s('tub'), Cc['tub']), (s('back'), Cc['back']), (s('cover'), Cc['cover']), (s('glass'), '#8a8a84'),
             (s('slidecover-body'), col_cov)]
    yk = (f['lip_y0'] + f['lip_y1']) / 2
    PI.section_plot(fill2, 'y', yk, (P.OUT_X1 - 6, P.OUT_X1 + 3, f['z_wb'] - 0.8, f['z_po'] + 0.5), pic / 'slidecover_cut_lips.png',
                    title=f'slide cover channel on the front, cut at y {yk:.1f}: lip A hooks the thin zone\'s back round', scale=40)
    for p in tmp.glob('*'):
        p.unlink()
    tmp.rmdir()
    return list(PICTURES)


if __name__ == '__main__':
    import sys
    import time
    t0 = time.time()
    b, l = export(OUT)
    print(P.SIZE, 'exported', f'{time.time() - t0:.0f}s', 'body solids', len(b.solids().vals()), 'valid', b.val().isValid(),
          'prop solids', len(l.solids().vals()), 'valid', l.val().isValid(), flush=True)
    rep = dict(info=info())
    if '--no-check' not in sys.argv:
        rep['check'] = check(OUT)
        print(P.SIZE, 'check', 'ok' if rep['check']['ok'] else 'FAIL', f'{time.time() - t0:.0f}s', flush=True)
        for k_, v in rep['check'].items():
            if isinstance(v, dict):
                print('  ', k_, json.dumps({a: b_ for a, b_ in v.items() if a not in ('gap_mm',)}, default=str)[:700])
    (OUT / 'slidecover.json').write_text(json.dumps(rep, indent=1, default=str))
    if '--no-pictures' not in sys.argv:
        th = rep.get('check', {}).get('stand', {}).get('_theta')
        print(P.SIZE, 'pictures', pictures(OUT, th), f'{time.time() - t0:.0f}s')
