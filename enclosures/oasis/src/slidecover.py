"""The slide cover, round 6: the easel (Ian 2026-12-12: "let's try out easel. My suggestion would be to improve grip with
the actual slide cover mechanism, it should be able to clip in/snap in with some security/tightness so it doesn't slide
off easy. And its corners should be rounded, at least the ones that hit human contact on the edges/brims"). Round 3's
shield stand (the Dilex kind) is archive/v6r3-src/slidecover_shield.py, round 2's reversible box
archive/v5-src/slidecover_v5_final.py, round 5's easel archive/v6r5-src/slidecover_easel_r5.py.

Round 6 (Ian 2026-12-13, after printing round 5): "it would be nice if the flap didn't fall back further than the 180",
"it seems to hit something when sliding on", "the easel bend peg to keep it propped up isn't nearly strong enough to hold
it up on its own ... Something that you need to manually dis-engage wouldn't be the worst thing", "the slide cover when
on fully isn't strong, slides off with gravity pretty easy". So: a flat stop (tongues), the click made a catch (a steep
face; released by pushing the back's top down firmly), the snap's prongs deeper and stiffer (its pull-off now read off the
CAD: round 5's 18.3 N was a formula's, the corners hold about 4), and more lead-in where the cover goes on.

In carry it is round 3's front shield: the plate gp off the front face, lip A hooking the thin zones' back rounds, the
prongs' ridges snapped into the chin corners; it slides on from the far end and stops on the far end's U wall. Round 5
gripped harder than round 3 (stiffer prongs, lip A 0.25 off the thin zone's round, walls 2.4 thick); round 6's prongs are
longer and thicker and their ridges go d_eng into the corners (S), about twice round 5's hold (check()['snap']).

The stand is the easel Ian picked (out/concepts/options_<size>.png, B): the cover folds once, across, FOLD from flat.
  base     the open end (P1), outer face down on the table. The device stands on it, screen toward the reader, keys in a
           row along the table, its grip's chin round in round 3's seat (a groove, its front a ramp at theta)
  back     the rest (P2), folded up behind the device, 3 degrees back from vertical. The device leans theta back onto the
           U wall's rim (the far end, the easel's top) on the T cover between the side keys (the rim is notched over them)
  hinge    knuckles across the whole width on one pin, fused to the base's knuckles and turning in the back's teardrop
           bores (round 3's prop hinge, full width). It prints in place
  catch    the device's lean pushes the back toward flat, so the back catches up. Each side wall laps at the fold: the
           base keeps the wall's outer LAP['strip'] there as a spring strip, freed by a slit along LAP['root'] (like the
           prongs: it bends in the layers' plane); the back keeps its inner LAP['cheek'], which swings inside the strip.
           A bump on the strip drops into a window in the back's cheek at FOLD (a clearance fit), and the strip's end is
           the stop the back's plate lands on there. Round 6: the bump's face toward flat is steep (DET['catch_deg']), so
           the back stays up until its top is pushed down firmly (detent()['release_push_at_top_N']); its other face
           is a shallow lead-in, so folding it up takes little
  flat     round 6: the base's knuckles but the end ones carry tongues on past the axis in the plate's outer half; the
           back's plate over them keeps a shelf under them, so the back stops just past flat (FLAT)
Rounded where hands go: the outer face's edge (a 45-degree bed chamfer rounded R1.2), the walls' rims (R1.0), the open
end's corners (R1.5 in plan) and the U wall's rim, the easel's top.

The logo: the brand's lockup on the back's outer face, reading right in carry and from behind in the stand; its two inlay
bodies give the two-colour version (plates3mf: modifier parts with no settings).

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
from geom import box, zcyl

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / P.SIZE

# lip_from_cove: the base's lip A starts this far past the hump's cove (the device's grip, standing on the base, clears
# it). gn 0.25 (0.33); tw 2.4 (1.6): the laps.
# Round 6 (Ian 2026-12-13, after printing round 5: "the slide cover when on fully isn't strong, slides off with gravity
# pretty easy"): the round-5 snap's 18.3 N was a formula's (a 55-degree back face on a sharp corner). The ridges bear on
# the device's R5 chin corners, whose slope where they sit is about 32 degrees: read off the CAD (the ridges swept against
# the corners, check()['snap']) it holds 4-5 N. Deeper ridges on longer, thicker prongs (as long as the hump allows: the
# prong's root stays short of lip A) hold about twice that; the prong's stiffness and strain are now taken at the ridge
# (its lever arm from the root), not at the prong's end. root_r: the slot's end is a full round (round 5's was square).
# lip_from_cove 0.3 -> 0.8, pocket_end 0.6 -> 1.2: more room before anything but the U wall can stop the cover going on
# ("it seems to hit something when sliding on"); flare: the key caps' pockets open out at the leading edge
S = dict(cy=0.20, end_clr=0.20, gp=0.25, gn=0.25, tw=2.4, tp=3.6, tl=1.2, lip_deg=47.0,
         pr_t={'576': 1.5, '750': 1.8}[P.SIZE], pr_L={'576': 23.0, '750': 27.0}[P.SIZE],
         d_eng={'576': 1.5, '750': 1.8}[P.SIZE], d_pre=0.22, lead_deg=23.0, rem_deg=55.0, ridge_top=0.4,
         ridge_z=(-2.6, 2.2), key_clr=0.25, key_raise=0.8, pocket_x=0.6, pocket_end=1.2, flare=0.8, flare_len=2.0,
         lip_from_cove=0.8, lip_lead=1.8)
# the edges: the outer face's (the bed's in print), a chamfer rounded into the side; the rims' outer edges; the open
# end's plan corners (the prongs' tips); the plate's inner edge at the open end (round 6: 0.6 -> 1.2, a lead-in)
EDGE = dict(bed_chamfer=0.4, bed_r=1.2, rim_r=1.0, open_r=1.5, lead_r=1.2)
# The stand. theta: the device's recline from vertical; fold: the back's turn from flat (90 - fold: its lean back from
# vertical). front_margin: the chin's front edge this far in from the open end (the prongs' ridges stand in the first 4
# mm). phi: where the seat's push puts the grip's round in its groove (from vertical). groove: round 3's seat. notch: the
# U wall's rim notched depth over each side key's tab and slits (sidekeys.zone, mirrored into the cover), margin each side
ST = dict(theta=18.0, fold=87.0, front_margin=3.0, phi=10.0,
          groove=dict(clr=0.3, depth=1.2, end=0.05, ramp_off=0.08, seat_gap=0.01), notch=dict(depth=2.0, margin=1.5))
# The hinge: knuckles along x across the inner width (less `end` at each wall), the base's lP long at both ends and
# between the back's, `gap` apart; the pin pin_d through them all, pin_clr round it in the back's bores (teardrops, their
# flats bore_top from the axis); e: the base's plate ends this far from the axis, and the back's plate is notched to it
# round the base's knuckles; seam: the back's plate starts this far past the axis outside the knuckles
HINGE = dict(lP=5.0, n={'576': 10, '750': 13}[P.SIZE], gap=0.4, end=0.4, pin_d=1.4, pin_clr=0.3, bore_top=1.3,
             edge_gap=0.45, seam=0.2)
# The laps at the fold (each side wall, cover frame, relative to the hinge's axis): the base keeps the wall's outer
# `strip` (a slit `gap` wide frees it from `root` before the axis); the back keeps its inner `cheek` from `cheek_a` past
# the axis to the zone's end (lap_zone()), where its whole wall goes on; the base's inner wall and lip A stop that far
# before the axis (strip + gap + cheek = tw). zone_clr: the zone runs this far past the walls' reach below the axis (the
# back's cheek tip swings to the base's inner wall there; round 5's first 7.5 had 10.4 for its 10.94-deep walls and met
# it at 78 degrees). floor_clr: the back's cheek stays this far off the base's floor at the fold
LAP = dict(strip=1.2, gap=0.3, cheek=0.9, root=20.0, zone_clr=0.45, cheek_a=2.1, floor_clr=0.3, slit_end_r=0.2,
           stop_contact=3.0, stop_relief=0.5)
# stop_contact / stop_relief: the strip's end meets the back's plate only over its last stop_contact toward the rim (8-10
# from the axis); above that it is cut back, stop_relief at the plate. Its whole height touching at once (round 5's first
# try), a print 0.1 long at the top, 2.5 from the axis, stopped the back 2.3 degrees early; at 9 out it is 0.6
# Round 6 (Ian 2026-12-13: "the easel bend peg to keep it propped up isn't nearly strong enough to hold it up on its own.
# It might need something a bit stronger. Something that you need to manually dis-engage wouldn't be the worst thing"):
# round 5's click wedged a 45-degree bump into a window narrower than it (a 0.1 preload, 0.6 of ride), near the cheek's
# free corner: the hinge's 0.3 radial play and the back's 0.4 float along the pin ate most of that ride, and the cheek
# there gives 9.7 N/mm (a hex8 FE with the window cut out; round 5 took 20 from a 1.0 plate without one). Now the click is
# a catch: the bump on each strip has a steep face (catch_deg) toward the way the back goes when it is pushed flat and a
# shallow lead-in (lead_deg) toward the way it comes up, it rides reach - gap (0.9), and the window is a clearance fit
# (win_clr round the bump where it meets the cheek, win_clr_catch on its catch side), not a wedge.
#   theta_L   where the bump's middle is at the fold (cover frame, from +y about the axis; -125: the catch face prints
#             at about 61 degrees from the bed, round 5's -143 would have left it at 37)
#   r         its middle's radius from the axis; the window comes there at the fold (psi = theta_L + fold, back frame)
#   reach     the bump's height off the strip: gap + cheek, so its top is flush with the cheek's inner face and with the
#             walls' inner faces, cy off the device's sides (the fix round: 1.4 left it on the 7.5's side plane, and the
#             device, cy free toward either wall, met it)
#   top, Lr   the bump's flat top along its arc and its base across it (the inward side 45 degrees, the outward square)
#   win_clr_catch  the window's clearance on the catch side: the back turns this far (over the face's outer end, r +
#             Lr / 2) from the stop before the catch takes the device's lean (the fix round: 0.15 gave 1.0 degree of slack)
#   k_cheek   the cheek's give at the window's catch edge (the FE above at the round-6 window: 22.8 / 42.8 N/mm for a 0.8 /
#             1.0 cheek, so about 32 for 0.9)
# Layers: the cheek 0.8 -> 0.9, the laps' gap 0.4 -> 0.3 (it is not a print gap: the strip and the cheek are 3.6 apart in
# the print and meet only folded), the strip's root 21.3 -> 20 (stiffer, for the shorter ride; the prongs' roots stop
# 3.7 / 3.2 short of it)
DET = dict(r=8.8, theta_L=-125.0, reach=1.2, catch_deg=58.0, lead_deg=30.0, top=0.6, Lr=3.0, win_clr=0.15, win_clr_r=0.2,
           win_clr_catch=0.05, k_cheek=32.0, mu=0.3, mu_range=(0.2, 0.45), bar_min=1.0, slack_max=0.5, dev_clr_min=0.02)
# Round 6 (Ian: "it would be nice if the flap didn't fall back further than the 180, with the travel only being inward to
# its L position"): a stop past flat. Each base knuckle but the two at the walls carries a tongue on past the axis in the
# plate's outer half (tongue_z0 .. the outer face, T long); the back's plate there keeps only a shelf under it
# (.. shelf_top, a `gap` under the tongue: two layers, the shelf's first one a bridge across the tongue) to T + tip_clr.
# Turned back past flat, the shelf rises into the tongue: about gap / T (1.9 degrees; the hinge's 0.3 play can add about
# 1.4). Folding up, the shelf drops away from it
FLAT = dict(T=12.0, gap=0.4, tongue_z0=-0.2, tip_clr=0.5, skip_end=1)
LOGO_COVER = {'576': dict(wordmark=50.0, icon=30.0, gap=8.0), '750': dict(wordmark=62.0, icon=37.0, gap=10.0)}[P.SIZE]
E = 3000.0                                   # PLA, MPa (the strip, the prongs)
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
                y_lead=P.OUT_Y0, y_far=P.OUT_Y1 + s['end_clr'] + s['tw'], y_fi=P.OUT_Y1 + s['end_clr'],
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
        x0, x1, y0, y1 = keycaps.plan_pockets(x)
        out.append((x0 - s['pocket_x'], x1 + s['pocket_x'], f['y_lead'] - 1, y1 + s['pocket_end'], f['z_pi'] - 1, zc))
    return out


def _pocket_flares():
    """Round 6: each key cap's pocket opens out at the leading edge, `flare` wider each side and taller over flare_len (a
    ruled solid, the pocket's mouth at the leading face), so a cap a little off line or raised is led in, not caught."""
    f = frame()
    s = S
    out = []
    for x0, x1, y0, y1, z0, z1 in _pocket_boxes():
        ya, yb = f['y_lead'] - 0.01, f['y_lead'] + s['flare_len']
        fl = s['flare']
        wa = cq.Wire.makePolygon([cq.Vector(x0 - fl, ya, z0), cq.Vector(x1 + fl, ya, z0), cq.Vector(x1 + fl, ya, z1 + fl),
                                  cq.Vector(x0 - fl, ya, z1 + fl)], close=True)
        wb = cq.Wire.makePolygon([cq.Vector(x0, yb, z0), cq.Vector(x1, yb, z0), cq.Vector(x1, yb, z1), cq.Vector(x0, yb, z1)],
                                 close=True)
        out.append(cq.Workplane(obj=cq.Solid.makeLoft([wa, wb], True)))
    return out


def _seat():
    """Round 3's seat, at theta: y along the cover, h up from the base's floor (the plate's inner face; h = z_pi - z). The
    device's grip round's centre C (device frame yd_c, zd_c) sits at (y_C, h_C), pushed toward the open end against its
    groove (centre y_s, h_s) at phi; theta tilts it back toward the hinge. y_C puts the chin's front edge front_margin in
    from the open end. The groove: its circle (Rs round the grip's round) from its back edge round the bottom to theta
    forward, then a ramp at theta (ramp_off under the chin face) up to the floor."""
    f = frame()
    th = math.radians(ST['theta'])
    Rg = P.GRIP['r_top']
    yd_c, zd_c = P.OUT_Y0 + Rg, P.Z_HUMP + Rg
    u_f = Rg * math.sin(th) + (P.Z_FRONT - zd_c) * math.cos(th)
    G = ST['groove']
    Rs = Rg + G['clr']
    ph = math.radians(ST['phi'])
    h_s = Rs - G['depth']
    h_C = h_s - (Rs - Rg - G['seat_gap']) * math.cos(ph)
    y_C = f['y_lead'] + ST['front_margin'] + u_f
    y_s = y_C + (Rs - Rg - G['seat_gap']) * math.sin(ph)
    Rr = Rs + G['ramp_off']
    T = (y_s - Rr * math.sin(th), h_s - Rr * math.cos(th))
    F = (T[0] + T[1] / math.sin(th) * math.cos(th), 0.0)
    Bk = (y_s + math.sqrt(Rs ** 2 - h_s ** 2), 0.0)
    return dict(Rg=Rg, Rs=Rs, yd_c=yd_c, zd_c=zd_c, y_C=y_C, h_C=h_C, y_s=y_s, h_s=h_s, groove_T=T, groove_front=F[0],
                groove_back=Bk[0], front_edge_y=y_C - u_f,
                front_edge_h=h_C - Rg * math.cos(th) + (P.Z_FRONT - zd_c) * math.sin(th))


def stand_matrix(theta, seat=None):
    """4x4: the device's frame -> the cover's (the base flat, as in carry), the device standing on the base reclined theta
    degrees: its x reversed along the cover, its up (+y) leaning back toward the hinge, its front (+z) toward the open
    end; its grip round's centre on the seat's (y_C, h_C)."""
    import numpy as np
    f = frame()
    sd = seat or _seat()
    th = math.radians(theta)
    Rm = np.column_stack([(-1.0, 0.0, 0.0), (0.0, math.sin(th), -math.cos(th)), (0.0, -math.cos(th), -math.sin(th))])
    c_dev = np.array([(P.OUT_X0 + P.OUT_X1) / 2, sd['yd_c'], sd['zd_c']])
    c_cov = np.array([(f['x_in'][0] + f['x_in'][1]) / 2, sd['y_C'], f['z_pi'] - sd['h_C']])
    M = np.eye(4)
    M[:3, :3] = Rm
    M[:3, 3] = c_cov - Rm @ c_dev
    return M


def _fold_yz(y, z, y_h, za, deg):
    """A point (y, z) of the back, folded deg about the hinge's axis (y_h, za) toward the inner face (-z): turned -deg
    about +x."""
    a = math.radians(deg)
    dy, dz = y - y_h, z - za
    return y_h + dy * math.cos(a) + dz * math.sin(a), za - dy * math.sin(a) + dz * math.cos(a)


def stand_design():
    """The seat, and the hinge's place: the axis on the plate's mid-plane at y_h, where the back, folded ST['fold'], lands
    its U wall's rim on the T cover's back (the plane z = Z_BACK of the device, standing at theta): the rim's outer edge
    (rounded EDGE['rim_r']; with the device leaning theta it is the one that meets the back) touches the plane. Its
    distance to the plane is linear in y_h."""
    import numpy as np
    f = frame()
    sd = _seat()
    M = stand_matrix(ST['theta'], sd)
    n = M[:3, :3] @ np.array([0.0, 0.0, -1.0])                         # out of the device's back, cover frame
    p0 = M @ np.array([(P.OUT_X0 + P.OUT_X1) / 2, 0.0, P.Z_BACK, 1.0])
    r = EDGE['rim_r']
    yc, zc = f['y_far'] - r, f['z_wb'] + r                             # the rim edge's round, carry

    def dist(y_h):
        y, z = _fold_yz(yc, zc, y_h, f['za'], ST['fold'])
        return n[1] * (y - p0[1]) + n[2] * (z - p0[2]) - r
    d0, d1 = dist(0.0), dist(1.0)
    y_h = -d0 / (d1 - d0)
    sd.update(y_h=y_h, L_base=y_h - f['y_lead'], L_back=f['y_far'] - y_h, back_lean_deg=90.0 - ST['fold'])
    return sd


# ---- the hinge -----------------------------------------------------------------------------------------------------------

def hinge_layout():
    """([(x0, x1)] the base's knuckles, [(x0, x1)] the back's): along the axis (x, cover frame), the base's at both ends of
    the inner width (less HINGE['end'] at each wall), the back's between, all `gap` apart."""
    f = frame()
    H = HINGE
    x0, x1 = f['x_in'][0] + H['end'], f['x_in'][1] - H['end']
    n = H['n']
    lp = (x1 - x0 - (n + 1) * H['lP'] - 2 * n * H['gap']) / n
    base, back = [], []
    x = x0
    for i in range(n + 1):
        base.append((x, x + H['lP']))
        x += H['lP']
        if i < n:
            back.append((x + H['gap'], x + H['gap'] + lp))
            x += 2 * H['gap'] + lp
    assert abs(x - x1) < 1e-6, (x, x1)
    return base, back


def hinge_geom():
    """The hinge's numbers: the axis (y_h, za), the knuckles' radius R (half the plate), e, the bore."""
    f = frame()
    sd = stand_design()
    R = S['tp'] / 2
    base, back = hinge_layout()
    return dict(y_h=sd['y_h'], za=f['za'], R=R, e=R + HINGE['edge_gap'], r_bore=HINGE['pin_d'] / 2 + HINGE['pin_clr'],
                lp=round(back[0][1] - back[0][0], 3), lP=HINGE['lP'], x=(base[0][0], base[-1][1]))


# ---- small builders ------------------------------------------------------------------------------------------------------

def _yz_prism(pts, x0, x1):
    """A prism along x (x0..x1) of a polygon in (y, z)."""
    return cq.Workplane('YZ', origin=(x0, 0, 0)).polyline(pts).close().extrude(x1 - x0)


def _xcyl(r, x0, x1, y, z):
    """A cylinder of radius r along x, x0..x1, about (y, z)."""
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))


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


def lap_zone():
    """How far each side of the axis the laps run: the walls' reach below the axis (za - z_wb) and LAP['zone_clr']."""
    f = frame()
    return f['za'] - f['z_wb'] + LAP['zone_clr']


def lip_runs():
    """[(y0, y1)]: lip A on the base (from past the hump's cove to the laps' zone) and on the back (from the zone's end)."""
    f = frame()
    y_h = stand_design()['y_h']
    z = lap_zone()
    return [(f['lip_y0'], y_h - z), (y_h + z, f['lip_y1'])]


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
        xa, xb = sorted((xo - side * 4.5, xo))
        out.append((xa, xb, f['y_lead'] - 0.5, f['ridge_y'] + 3.5, zr0 - 0.3, zr1 + 0.3))
    return out


def notch_ranges():
    """[(x0, x1)] cover frame: the U wall's rim notches, over each side key's moving part and slits (sidekeys.zone and its
    slits' reach), the device standing (its x mirrored: x_cover = OUT_X0 + OUT_X1 - x_device), merged per side, margin
    each side."""
    import sidekeys
    m = ST['notch']['margin']
    spans = {}
    for ref, side in P.SIDE_KEYS.items():
        g = sidekeys.geometry(ref)
        z = sidekeys.zone(ref, grow=0.0)
        xa = min(z[0], g['x_f0'], g['x_wo'] + side * 2.0)
        xb = max(z[1], g['x_f0'], g['x_wo'] + side * 2.0)
        lo, hi = spans.get(side, (xa, xb))
        spans[side] = (min(lo, xa), max(hi, xb))
    c = P.OUT_X0 + P.OUT_X1
    return sorted((c - b - m, c - a + m) for a, b in spans.values())


# ---- the cover ----------------------------------------------------------------------------------------------------------

def shell():
    """Plate, walls and U wall, carry pose, with round 5's edges: the outer face's edge a 45-degree bed chamfer rounded
    into the side, the rims' outer edges rounded, the open end's plan corners rounded (the prongs' tips), the plate's
    inner edge at the open end rounded."""
    f = frame()
    x0o, x1o = f['x_out']
    x0i, x1i = f['x_in']
    R = P.CORNER_R
    g_in, g_out = S['end_clr'], S['end_clr'] + S['tw']
    y0, y1 = f['y_lead'], f['y_far']
    ro = EDGE['open_r']
    b = shape.rounded_prism([(x0o, y0), (x1o, y0), (x1o, y1), (x0o, y1)], [ro, ro, R + g_out, R + g_out], f['z_wb'], f['z_po'])
    c = EDGE['bed_chamfer']
    b = b.faces('>Z').edges().chamfer(c)
    zc = f['z_po'] - c
    b = b.edges(cq.selectors.BoxSelector((x0o - 1, y0 - 1, zc - 0.01), (x1o + 1, y1 + 1, zc + 0.01))).fillet(EDGE['bed_r'])
    b = b.faces('<Z').edges().fillet(EDGE['rim_r'])
    pocket = shape.rounded_prism([(x0i, y0 - 1), (x1i, y0 - 1), (x1i, f['y_fi']), (x0i, f['y_fi'])],
                                 [0.0, 0.0, R + g_in, R + g_in], f['z_wb'] - 1, f['z_pi'])
    b = b.cut(pocket)
    b = b.edges(cq.selectors.BoxSelector((x0i + 0.5, y0 - 0.01, f['z_pi'] - 0.01), (x1i - 0.5, y0 + 0.01, f['z_pi'] + 0.01))) \
        .fillet(EDGE['lead_r'])
    return b


def _lip_lead_cut(side, y0):
    """Round 6: lip A's leading end (y0, the end that goes onto the device first) cut back at about 45 degrees in plan over
    lip_lead, so it meets the device's far corners and the hump's cove with a slope, not a square end."""
    s = S
    zw, zt, zb = frame()['zA']
    q_hi, q_lo = s['cy'], frame()['qA'] - 0.3
    e = P.OUT_X1 if side > 0 else P.OUT_X0
    pts = [(e + side * q_hi, y0 - 0.1), (e + side * q_lo, y0 - 0.1), (e + side * q_lo, y0 + s['lip_lead'])]
    return logo.prism(sg.Polygon(pts), zb - 1.0, zw + 0.01)


def common():
    """The cover before the fold splits it: the shell, lip A on its runs (round 6: their leading ends cut back), the prongs
    (each freed by a slot whose root end is a full round) and their ridges, the key caps' pockets (round 6: longer, their
    mouths flared), the seat's groove, the U wall's notches, the logo's engraving on the back's outer face."""
    f = frame()
    s = S
    c = shell()
    for side in (-1, 1):
        for y0, y1 in lip_runs():
            c = c.union(_wall_prism(side, _lip_A(), y0, y1))
            c = c.cut(_lip_lead_cut(side, y0))
    x0o, x1o = f['x_out']
    x0i, x1i = f['x_in']
    for side in (-1, 1):
        xo = x1o if side > 0 else x0o
        xin = x1i if side > 0 else x0i
        xa, xb = sorted((xin, xo - side * s['pr_t']))
        r = (xb - xa) / 2
        y_end = f['y_lead'] + s['pr_L']
        slot = box(xa, xb, f['y_lead'] - 1, y_end - r, f['z_wb'] - 1, f['z_po'] + 1)
        slot = slot.union(zcyl((xa + xb) / 2, y_end - r, f['z_wb'] - 1, f['z_po'] + 1, 2 * r))
        c = c.cut(slot)
        c = c.union(_ridge(side))
    for b in _pocket_boxes():
        c = c.cut(box(*b))
    for fl in _pocket_flares():
        c = c.cut(fl)
    for g_ in groove_cuts():
        c = c.cut(g_)
    zn = f['z_wb'] + ST['notch']['depth']
    for xa, xb in notch_ranges():
        c = c.cut(box(xa, xb, f['y_fi'] - 1.0, f['y_far'] + 1.0, f['z_wb'] - 1, zn))
    d = P.LOGO_WORDMARK['depth']
    for g in placed_logo().values():
        c = c.cut(logo.prism(g, f['z_po'] - d, f['z_po'] + 0.2))
    return c.clean()


def groove_runs():
    """[(x0, x1)]: the seat's groove, wall to wall."""
    f = frame()
    G = ST['groove']
    return [(f['x_in'][0] + G['end'], f['x_in'][1] - G['end'])]


def groove_cuts():
    """The seat: its profile (_seat: the circle, Rs round the grip's round, depth into the plate's inner face, and the
    front ramp at theta) along x over each run, cut 1 above the floor too."""
    f = frame()
    sd = _seat()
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


# ---- the fold: laps, click, hinge ------------------------------------------------------------------------------------------

def _side_x(side):
    """The wall's x layers at `side`: (x_in, x_out, the inner layer's outer face, the strip's inner face)."""
    f = frame()
    xi = f['x_in'][1] if side > 0 else f['x_in'][0]
    xo = f['x_out'][1] if side > 0 else f['x_out'][0]
    return xi, xo, xi + side * LAP['cheek'], xi + side * (LAP['cheek'] + LAP['gap'])


def stop_y(z_rel):
    """The stop line (relative to the axis): where the back's plate's inner face lies at the fold."""
    a = math.radians(ST['fold'])
    return (-S['tp'] / 2 - z_rel * math.cos(a)) / math.sin(a)


def strip_end_y(z_rel):
    """The strip's end face (relative to the axis): on the stop line over its last LAP['stop_contact'] toward the rim (the
    back's plate lands there at the fold), cut back from it above that, LAP['stop_relief'] at the plate's inner face."""
    f = frame()
    z_top = f['z_pi'] - f['za']
    z_c = f['z_wb'] - f['za'] + LAP['stop_contact']
    if z_rel <= z_c:
        return stop_y(z_rel)
    return stop_y(z_rel) - LAP['stop_relief'] * min(1.0, (z_rel - z_c) / (z_top - z_c))


def detent_points():
    """Round 6: the bump's middle where it sits (cover frame, relative to the axis: on the strip, at theta_L) and where the
    window's middle is in the back's own frame (carry), psi = theta_L + fold; the radial unit vectors, and the catch's
    direction at the bump (the clockwise tangent: the way the window's edge comes at the bump when the back is pushed
    back toward flat)."""
    r, th = DET['r'], math.radians(DET['theta_L'])
    ps = th + math.radians(ST['fold'])
    yb, zb = r * math.cos(th), r * math.sin(th)
    a_d, z_d = r * math.cos(ps), r * math.sin(ps)
    return dict(window=(a_d, z_d), bump=(yb, zb), u_window=(math.cos(ps), math.sin(ps)), u_bump=(math.cos(th), math.sin(th)),
                v_catch=(math.sin(th), -math.cos(th)), psi_deg=round(math.degrees(ps), 3), r=r)


def _bump_quads(side):
    """The bump's base (0.05 into the strip, so it fuses) and top (reach out) as (t, u, h) corner lists: t along the catch
    direction, u radial outward, h toward the device. The catch face rises at catch_deg, the lead-in at lead_deg, the
    inward side at 45 degrees, the outward side square, each through its line at the strip's face (h = 0): the base's
    corners lie on those faces carried on 0.05 into the strip."""
    D = DET
    hb = D['reach'] + 0.05
    tb = (-(D['top'] / 2 + hb / math.tan(math.radians(D['lead_deg']))),
          D['top'] / 2 + hb / math.tan(math.radians(D['catch_deg'])))
    ub = -D['Lr'] / 2 - 0.05
    base_q = [(tb[0], ub, -0.05), (tb[1], ub, -0.05), (tb[1], D['Lr'] / 2, -0.05), (tb[0], D['Lr'] / 2, -0.05)]
    u0 = -D['Lr'] / 2 + D['reach']
    top_q = [(-D['top'] / 2, u0, D['reach']), (D['top'] / 2, u0, D['reach']), (D['top'] / 2, D['Lr'] / 2, D['reach']),
             (-D['top'] / 2, D['Lr'] / 2, D['reach'])]
    return base_q, top_q


def _bump_point(side, t, u, h):
    """(t, u, h) of the bump's frame -> cover frame (x, y, z)."""
    k = hinge_geom()
    dp = detent_points()
    xi, xo, x_cheek, x_strip = _side_x(side)
    yb, zb = dp['bump']
    vy, vz = dp['v_catch']
    uy, uz = dp['u_bump']
    return (x_strip - side * h, k['y_h'] + yb + t * vy + u * uy, k['za'] + zb + t * vz + u * uz)


def _bump(side):
    """Round 6: the catch's bump on the strip's inner face (cover frame): a ruled solid from its base to its top."""
    base_q, top_q = _bump_quads(side)
    wa = cq.Wire.makePolygon([cq.Vector(*_bump_point(side, *p)) for p in base_q], close=True)
    wb = cq.Wire.makePolygon([cq.Vector(*_bump_point(side, *p)) for p in top_q], close=True)
    return cq.Workplane(obj=cq.Solid.makeLoft([wa, wb], True))


def window_poly():
    """Round 6: the window's outline in the back's frame (carry; (a, z) relative to the axis): the bump's section where it
    meets the cheek (gap out from the strip) at the fold, win_clr round it along its arc (win_clr_catch on the catch side)
    and win_clr_r across, turned back by the fold into the back's frame."""
    D = DET
    dp = detent_points()
    h = LAP['gap']
    t0 = -(D['top'] / 2 + (D['reach'] - h) / math.tan(math.radians(D['lead_deg']))) - D['win_clr']
    t1 = D['top'] / 2 + (D['reach'] - h) / math.tan(math.radians(D['catch_deg'])) + D['win_clr_catch']
    u0, u1 = -D['Lr'] / 2 + h - D['win_clr_r'], D['Lr'] / 2 + D['win_clr_r']
    yb, zb = dp['bump']
    vy, vz = dp['v_catch']
    uy, uz = dp['u_bump']
    a = math.radians(ST['fold'])
    out = []
    for t, u in ((t0, u0), (t1, u0), (t1, u1), (t0, u1)):
        y, z = yb + t * vy + u * uy, zb + t * vz + u * uz
        out.append((y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)))
    return out


def _window(side):
    """Round 6: the catch's window through the back's cheek (cover frame, carry), a clearance fit round the bump."""
    k = hinge_geom()
    xi, xo, x_cheek, x_strip = _side_x(side)
    pts = [(k['y_h'] + a, k['za'] + z) for a, z in window_poly()]
    xa, xb = sorted((xi - side * 0.3, x_cheek + side * 0.15))
    return _yz_prism(pts, xa, xb)


def base():
    """The base (P1), carry pose: the cover before the axis, its plate ending e short of it; at each wall the laps' zone
    cleared of the inner wall and lip A, the spring strip (slit free from LAP['root'], its end the stop line) and its
    bump; the base's knuckles (each a cylinder on the axis and a web back to the plate in the plate's outer half: the
    back's plate sweeps the inner half as it folds), and the pin, fused in them."""
    f = frame()
    k = hinge_geom()
    y_h, za, R, e = k['y_h'], k['za'], k['R'], k['e']
    big = 400.0
    com = common()
    g = com.intersect(box(-big, big, -big, y_h - e, -big, big))
    for side in (-1, 1):
        xi, xo, x_cheek, x_strip = _side_x(side)
        # the strip runs on past the plate's end to the stop line, below the plate
        xa, xb = sorted((x_strip, xo + side * 1.0))
        ext = com.intersect(box(xa, xb, y_h - e - 0.01, y_h + 1.0, f['z_wb'] - 1, f['z_pi']))
        zr0, zr1 = f['z_pi'] - za, f['z_wb'] - 1 - za
        z_c = f['z_wb'] - za + LAP['stop_contact']
        stop = _yz_prism([(y_h + strip_end_y(zr0), f['z_pi'] + 0.01), (y_h + 2.0, f['z_pi'] + 0.01), (y_h + 2.0, f['z_wb'] - 1),
                          (y_h + strip_end_y(zr1), f['z_wb'] - 1), (y_h + strip_end_y(z_c), za + z_c)], xa - 0.1, xb + 0.1)
        g = g.union(ext.cut(stop))
        # the laps' zone: no inner wall, no lip A
        xa, xb = sorted((xi - side * 2.5, x_strip))
        g = g.cut(box(xa, xb, y_h - lap_zone(), y_h + 1.0, f['z_wb'] - 1, f['z_pi']))
        # the slit that frees the strip (0.4 wide: a print gap, though the laps' gap is 0.3), its root end round
        xa, xb = sorted((xi + side * (LAP['cheek'] + LAP['gap'] - 0.4), x_strip))
        r_s = LAP['slit_end_r']
        y_root = y_h - LAP['root']
        g = g.cut(box(xa, xb, y_root + r_s, y_h + 1.0, f['z_wb'] - 1, f['z_po'] + 1))
        g = g.cut(cq.Workplane(obj=cq.Solid.makeCylinder(abs(xb - xa) / 2, f['z_po'] - f['z_wb'] + 2,
                                                         cq.Vector((xa + xb) / 2, y_root + r_s, f['z_wb'] - 1))))
        g = g.union(_bump(side))
    base_k, back_k = hinge_layout()
    for a, b in base_k:
        g = g.union(_xcyl(R, a, b, y_h, za)).union(box(a, b, y_h - e - 0.3, y_h, za, f['z_po']))
    for a, b in flat_tongues():
        g = g.union(box(a, b, y_h - 0.01, y_h + FLAT['T'], za + FLAT['tongue_z0'], f['z_po']))
    pin_r = HINGE['pin_d'] / 2
    g = g.union(_xcyl(pin_r, base_k[0][0] + 0.5, base_k[-1][1] - 0.5, y_h, za))
    return g.clean()


def flat_tongues():
    """Round 6: [(x0, x1)] the base knuckles that carry the flat stop's tongues (all but skip_end at each wall)."""
    base_k, _ = hinge_layout()
    s = FLAT['skip_end']
    return base_k[s:len(base_k) - s]


def _teardrop(r_b, bt, y_h, za, x0, x1):
    """The back's bore: a circle r_b on the axis with 45-degree flanks toward the inner face (-z: up in print), flat at bt."""
    c = r_b / math.sqrt(2)
    hw = max(math.sqrt(2) * r_b - bt, 0.02)
    pts = [(y_h - c, za - c), (y_h - hw, za - bt), (y_h + hw, za - bt), (y_h + c, za - c), (y_h, za)]
    return _xcyl(r_b, x0, x1, y_h, za).union(_yz_prism(pts, x0, x1))


def back():
    """The back (P2), carry pose: the cover past the axis (its plate from HINGE['seam'] on), notched to e round the base's
    knuckles; at each wall the laps' zone: the outer wall gone (the strip's room) and the inner wall, the cheek, from
    cheek_a with the click's window; its knuckles on the axis with their teardrop bores."""
    f = frame()
    k = hinge_geom()
    y_h, za, R, e = k['y_h'], k['za'], k['R'], k['e']
    big = 400.0
    g = common().intersect(box(-big, big, y_h + HINGE['seam'], big, -big, big))
    base_k, back_k = hinge_layout()
    for a, b in base_k:
        g = g.cut(_xcyl(e, a - HINGE['gap'], b + HINGE['gap'], y_h, za))
    # round 6: over each flat-stop tongue only a shelf under it (gap below the tongue), to T + tip_clr
    shelf_top = FLAT['tongue_z0'] - FLAT['gap']
    for a, b in flat_tongues():
        g = g.cut(box(a - HINGE['gap'], b + HINGE['gap'], y_h - 0.01, y_h + FLAT['T'] + FLAT['tip_clr'], za + shelf_top,
                      f['z_po'] + 1))
    for side in (-1, 1):
        xi, xo, x_cheek, x_strip = _side_x(side)
        xa, xb = sorted((x_cheek, xo + side * 1.0))
        g = g.cut(box(xa, xb, y_h, y_h + lap_zone(), f['z_wb'] - 1, f['z_pi']))
        xa, xb = sorted((xi - side * 2.5, x_cheek + side * 0.01))
        g = g.cut(box(xa, xb, y_h, y_h + LAP['cheek_a'], f['z_wb'] - 1, f['z_pi']))
        g = g.cut(_window(side))
    for a, b in back_k:
        g = g.union(_xcyl(R, a, b, y_h, za))
    for a, b in back_k:
        g = g.cut(_teardrop(k['r_bore'], HINGE['bore_top'], y_h, za, a - 0.05, b + 0.05))
    return g.clean()


# ---- the logo -----------------------------------------------------------------------------------------------------------

_LOGO = {}


def placed_logo():
    """{'wordmark' | 'icon': shapely geometry} on the outer face, reading right with the chin down (right = +x, up = +y) in
    the carry pose: the lockup centred across the plate and along the back, between its plate's start and the far wall."""
    if _LOGO:
        return _LOGO
    f = frame()
    y_h = stand_design()['y_h']
    L = LOGO_COVER
    span = L['wordmark'] + L['gap'] + L['icon']
    out = {}
    for name, cfg, along in (('wordmark', dict(P.LOGO_WORDMARK, axes=None, width=L['wordmark'], x=0.0, y=0.0), -span / 2 + L['wordmark'] / 2),
                             ('icon', dict(P.LOGO_ICON, axes=None, width=L['icon'], x=0.0, y=0.0), span / 2 - L['icon'] / 2)):
        g = logo.placed(cfg)
        b = g.bounds
        out[name] = sa.translate(g, along - (b[0] + b[2]) / 2, -(b[1] + b[3]) / 2)
    y0 = y_h + FLAT['T'] + FLAT['tip_clr'] + 2.0                       # round 6: past the flat stop's tongues (was y_h + 6)
    y1 = f['y_far'] - 6.0
    x_c = (f['x_in'][0] + f['x_in'][1]) / 2
    for name in out:
        out[name] = sa.translate(out[name], x_c, (y0 + y1) / 2)
    _LOGO.update(out)
    return _LOGO


def inlays():
    """{name: Workplane}: the bodies that fill the logo's engraving (the outer face's two layers)."""
    f = frame()
    d = P.LOGO_WORDMARK['depth']
    return {n: logo.prism(g, f['z_po'] - d, f['z_po']) for n, g in placed_logo().items()}


def build():
    """(base, back) Workplanes, carry pose (flat)."""
    return base(), back()


# ---- the numbers ---------------------------------------------------------------------------------------------------------

def prong():
    """The prongs' snap: each a cantilever (its height the plate and the walls to lip A, pr_t thick), loaded at its ridge
    (round 6: the lever arm from the root to the ridge, not the prong's whole length), the ridge d_eng into the device's
    side while the cover slides (the drag, friction 0.3) and in the chin's R5 corner at home. The pull-off is read off the
    CAD (check()['snap']: the ridges swept against the corners); round 5's formula (the 55-degree back face on a sharp
    corner) gave 18.3 / 19.8 N, the corners 4 / 4.6."""
    f = frame()
    s = S
    h = f['z_po'] - f['z_wb']
    arm = s['pr_L'] - (f['ridge_y'] - f['y_lead'])
    I = h * s['pr_t'] ** 3 / 12
    kp = 3 * E * I / arm ** 3
    return dict(height=round(h, 2), arm_mm=round(arm, 2), k_N_per_mm=round(kp, 3), force_riding_N=round(kp * s['d_eng'], 2),
                strain_pct=round(100 * 1.5 * s['pr_t'] * s['d_eng'] / arm ** 2, 3), slide_drag_N=round(2 * 0.3 * kp * s['d_eng'], 2))


def _shield():
    """Round 3's module (the shield stand), archive/v6r3-src/slidecover_shield.py, for the comparisons."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('slidecover_shield', ROOT / 'archive' / 'v6r3-src' / 'slidecover_shield.py')
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def detent(i_ride=None):
    """Round 6: the catch's numbers. The strip a cantilever from its root to the bump (its full height, LAP['strip']
    thick), in series with the cheek's give at the window's catch edge (DET['k_cheek']); the bump rides i_ride into the
    cheek (its reach less the laps' gap: 0.9; the back's float along the pin, stopped by the laps' gap, moves it +-gap on
    one side and -+gap on the other, so the two sides' sum stays). Hold: the turn it takes to push the back down out of the
    catch, both sides, the window's edge climbing the catch face (catch_deg) with friction mu over the whole ride (no
    preload: the window is a clearance fit) at the face's outer end (r + Lr/2: the edge turns about the axis, so it meets
    the face there first), at mu 0.2 / 0.3 / 0.45 (PLA on PLA); the push at the back's top that
    releases it (the back's length from the axis); the push that folds it up into it (the lead-in face)."""
    f = frame()
    dp = detent_points()
    h = f['z_po'] - f['z_wb'] - 0.5
    t = LAP['strip']
    L = LAP['root'] - abs(dp['bump'][0])
    k_s = 3 * E * (h * t ** 3 / 12) / L ** 3
    k = 1.0 / (1.0 / k_s + 1.0 / DET['k_cheek'])
    i0 = DET['reach'] - LAP['gap'] if i_ride is None else i_ride
    r = dp['r']
    r_c = r + DET['Lr'] / 2                  # the window's edge turns about the axis: it meets the face first at its outer end
    hold = lambda mu, deg=DET['catch_deg']: 2 * k * i0 * r_c * math.tan(math.radians(deg) + math.atan(mu))
    L_back = stand_design()['L_back']
    mus = (DET['mu_range'][0], DET['mu'], DET['mu_range'][1])
    strain = lambda i: 100 * 1.5 * t * (i * k / k_s) / L ** 2
    return dict(k_strip_N_per_mm=round(k_s, 2), k_cheek_N_per_mm=DET['k_cheek'], k_N_per_mm=round(k, 2),
                strip_free_len=round(L, 2), r_mm=r, r_contact_mm=r_c, ride_mm=round(i0, 3),
                ride_range_mm=[round(i0 - LAP['gap'], 3), round(i0 + LAP['gap'], 3)],
                hold_Nmm={f'mu {m}': round(hold(m), 1) for m in mus},
                release_push_at_top_N={f'mu {m}': round(hold(m) / L_back, 2) for m in mus},
                fold_up_push_at_top_N=round(hold(DET['mu'], DET['lead_deg']) / L_back, 2),
                strip_strain_pct=dict(nominal=round(strain(i0), 2), float_max=round(strain(i0 + LAP['gap']), 2)))


def catch_give_deg(turn_Nmm):
    """The fix round: how far the back turns toward flat once the window's edge bears on the catch face under a turn
    (both sides, at the face's outer end, no friction: the most it can give), before it would let go."""
    dt = detent()
    a = math.radians(DET['catch_deg'])
    d = turn_Nmm / (2 * dt['r_contact_mm'] * dt['k_N_per_mm'] * math.tan(a))       # the strip's give
    return math.degrees(d / math.tan(a) / dt['r_contact_mm'])


def info():
    f = frame()
    sd = stand_design()
    k = hinge_geom()
    base_k, back_k = hinge_layout()
    return dict(z=dict(plate_in=round(f['z_pi'], 3), plate_out=round(f['z_po'], 3), walls_bottom=round(f['z_wb'], 3)),
                walls=S['tw'], z_play_front=round(f['play_front'], 3),
                lip_A_runs=[[round(a, 2), round(b, 2)] for a, b in lip_runs()], prong=prong(),
                stand=dict(theta_deg=ST['theta'], back_from_vertical_deg=round(sd['back_lean_deg'], 1),
                           seat_y=round(sd['y_s'], 2), round_centre=[round(sd['y_C'], 2), round(sd['h_C'], 3)],
                           chin_front_edge=[round(sd['front_edge_y'], 2), round(sd['front_edge_h'], 2)],
                           base_mm=round(sd['L_base'], 2), back_mm=round(sd['L_back'], 2),
                           rim_notches_x=[[round(a, 2), round(b, 2)] for a, b in notch_ranges()]),
                hinge=dict(y=round(k['y_h'], 2), knuckles=dict(base=len(base_k), back=len(back_k), lP=k['lP'], lp=k['lp'],
                           gap=HINGE['gap']), pin_d=HINGE['pin_d'], bore_r=round(k['r_bore'], 3), e=round(k['e'], 3)),
                laps=dict(LAP, zone=round(lap_zone(), 3)), click=detent(), window_bars=window_bars(),
                flat_stop=dict(FLAT, tongues=len(flat_tongues()), droop_deg=round(math.degrees(math.atan(FLAT['gap'] / FLAT['T'])), 2)),
                size_mm=[round(f['x_out'][1] - f['x_out'][0], 1), round(f['y_far'] - f['y_lead'], 1), round(f['z_po'] - f['z_wb'], 1)])


# ---- export -------------------------------------------------------------------------------------------------------------

def export(out_dir=OUT):
    """The board frame (out/<size>/stl: slidecover.stl, -base, -back, -inlay-<name>) and the print pose, outer face down,
    with its inlays in the same frame (out/<size>/print: slidecover.stl, slidecover-inlay-<name>.stl): the plate files'
    slide-cover plate."""
    import build as B
    from geom import tight_box
    out_dir = Path(out_dir)
    b, k = build()
    both = cq.Workplane(obj=cq.Compound.makeCompound([b.val(), k.val()]))
    st = out_dir / 'stl'
    B._export_stl(both, st / 'slidecover.stl')
    B._export_stl(b, st / 'slidecover-base.stl', tol=0.01, ang=0.1)
    B._export_stl(k, st / 'slidecover-back.stl', tol=0.01, ang=0.1)
    for old in ('slidecover-leg.stl', 'slidecover-body.stl', 'slidecover-prop.stl'):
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
    return b, k


# ---- poses --------------------------------------------------------------------------------------------------------------

def fold(m, deg):
    """The back (a Manifold, cover frame) folded deg about the hinge's axis toward the inner face."""
    k = hinge_geom()
    return m.translate([0, -k['y_h'], -k['za']]).rotate([-deg, 0, 0]).translate([0, k['y_h'], k['za']])


def world_matrix():
    """4x4: the cover's frame -> the table's: the base outer face down (turned about y), the table at z 0, the open end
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
    c = trimesh.creation.cylinder(radius=d / 2, segment=[p0, p1], sections=32)
    return C.mf_of(c)


def _tm(m):
    import numpy as np
    import trimesh
    g = m.to_mesh()
    return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=False)


# ---- checks -------------------------------------------------------------------------------------------------------------

def _bumps_mf():
    import checks as C
    return C.cq_mf(_bump(-1).union(_bump(1)), tol=0.01, ang=0.1)


def click_profile(bs, bk, bumps, phis, shift=0.25):
    """{phi: (d_left, d_right)}: how far each strip must give for the back's cheek, folded phi, to clear its bump (the
    bump's reach past the cheek's outer face where the cheek covers it). The bump reaches past the cheek's inner face
    (round 6: 1.4 into a 0.3 gap and a 0.9 cheek), so it is read off the bump moved `shift` back toward its strip (its top
    inside the cheek then: the overlap's x-depth + shift), and off the bump where it stands for the small depths."""
    import checks as C
    out = {}
    halves = []
    f = frame()
    xm = (f['x_in'][0] + f['x_in'][1]) / 2
    for side in (-1, 1):
        hb = C.box_mf(xm, 400, -400, 400, -400, 400) if side > 0 else C.box_mf(-400, xm, -400, 400, -400, 400)
        h = bumps ^ hb
        halves.append((h, h.translate([side * shift, 0, 0])))

    def depth(a, b):
        ov = a ^ b
        if ov.is_empty() or ov.volume() < 1e-6:
            return 0.0
        bb = ov.bounding_box()
        return bb[3] - bb[0]
    for ph in phis:
        fb = fold(bk, ph)
        d = []
        for h, hs in halves:
            ds = depth(fb, hs)
            d.append(round(ds + shift, 4) if ds > 0 else round(depth(fb, h), 4))
        out[round(ph, 3)] = tuple(d)
    return out


def flat_stop(bs, bk, step=0.25, to=6.0):
    """Round 6: the back turned past flat (folded -deg) in steps: the first angle it meets the base, and that the tongues
    are what it meets there; again with the back moved pin_clr toward its inner face (the play the bore leaves when the
    pin carries the stop's reaction: the back's far end pushed outward)."""
    import checks as C
    k = hinge_geom()
    f = frame()
    tg = None
    for a, b in flat_tongues():
        t_ = C.box_mf(a - 0.05, b + 0.05, k['y_h'] + 0.5, k['y_h'] + FLAT['T'] + 0.05, k['za'] + FLAT['tongue_z0'] - 0.05,
                      f['z_po'] + 0.05) ^ bs
        tg = t_ if tg is None else tg + t_
    out = {}
    for nm, dz in (('nominal', 0.0), ('with_play', -(HINGE['pin_clr'] - 0.02))):
        first, by_tongue, gaps = None, None, {}
        n = int(round(to / step))
        prev = 0.0
        for i in range(n + 1):
            deg = i * step
            m = fold(bk, -deg).translate([0, 0, dz])
            g = bs.min_gap(m, 1.0)
            gaps[deg] = round(g, 3)
            if g <= 0.002 and first is None:
                lo, hi = prev, deg                              # the fix round: bisected, not the step
                for _ in range(14):
                    mid = (lo + hi) / 2
                    if bs.min_gap(fold(bk, -mid).translate([0, 0, dz]), 1.0) <= 0.002:
                        hi = mid
                    else:
                        lo = mid
                first = round(hi, 2)
                by_tongue = tg.min_gap(fold(bk, -hi).translate([0, 0, dz]), 1.0) <= 0.01
                break
            prev = deg
        out[nm] = dict(first_contact_deg=first, tongues_take_it=by_tongue, gap_at_flat_mm=gaps[0.0])
    return out


def window_bars():
    """The cheek's bars round the catch's window (the back's frame, carry; relative to the axis): the least run from the
    window's corners to the cheek's edges: its free start (a = cheek_a), its free tip (the walls' rims), the plate it hangs
    from and the zone's end. Round 6: the catch bears on the window's edge toward the start and the tip."""
    f = frame()
    pts = window_poly()
    z_tip = f['z_wb'] - f['za']
    return dict(start=round(min(a for a, z in pts) - LAP['cheek_a'], 3), tip=round(min(z for a, z in pts) - z_tip, 3),
                plate=round(-S['tp'] / 2 - max(z for a, z in pts), 3), zone_end=round(lap_zone() - max(a for a, z in pts), 3))


def snap_profile(bs, dev, step=0.05):
    """Round 6: the carry snap read off the CAD. Each prong's ridge (ridge_boxes) is moved along the slide from past the U
    wall's stop to well off the chin's corner; its x-reach into the device is how far the prong must give. Pulling the cover
    off (+y) takes k i tan(atan(di/dy) + atan(mu)) per prong while that reach grows (k at the ridge, prong()); with the
    ridges on the side faces only the drag 2 mu k d_eng is left. The cover rests on the U wall's stop (-end_clr: the ridges'
    preload pushes it there)."""
    import numpy as np
    import checks as C
    k = prong()['k_N_per_mm']
    mu = 0.3
    ds = np.round(np.arange(-S['end_clr'] - 0.2, 4.0, step), 3)
    prof = []
    for bx in ridge_boxes():
        rid = bs ^ C.box_mf(*bx)
        row = []
        for d in ds:
            ov = rid.translate([0, float(d), 0]) ^ dev
            row.append(0.0 if ov.is_empty() or ov.volume() < 1e-6 else ov.bounding_box()[3] - ov.bounding_box()[0])
        prof.append(row)
    pull = []
    for j in range(len(ds) - 1):
        tot = 0.0
        for row in prof:
            i0, i1 = row[j], row[j + 1]
            di = (i1 - i0) / (ds[j + 1] - ds[j])
            im = (i0 + i1) / 2
            if im > 0 and di > 0:
                tot += k * im * math.tan(math.atan(di) + math.atan(mu))
        pull.append(tot)
    j0 = int(np.argmin(np.abs(ds + S['end_clr'])))
    jh = int(np.argmin(np.abs(ds)))
    # round 6: the ridges along the whole slide (the slide sweep in check()['front'] leaves them out, as they ride the
    # sides): from 3 mm off home to the far corners each must stand d_eng into the device with no dip to catch in
    L = P.OUT_Y1 - P.OUT_Y0 - 6.0
    dp_ = np.arange(3.0, L, 0.5)
    path = []
    for bx in ridge_boxes():
        rid = bs ^ C.box_mf(*bx)
        r_ = []
        for d in dp_:
            ov = rid.translate([0, float(d), 0]) ^ dev
            r_.append(0.0 if ov.is_empty() or ov.volume() < 1e-6 else ov.bounding_box()[3] - ov.bounding_box()[0])
        path.append((round(min(r_), 3), round(max(r_), 3)))
    out = dict(k_N_per_mm=k, reach_at_home_mm=[round(r[jh], 3) for r in prof], pull_at_stop_N=round(pull[j0], 2),
               pull_at_home_N=round(pull[jh], 2), pull_off_N=round(max(pull[j0:]), 2),
               pull_N={f'{ds[j]:+.2f}': round(pull[j], 2) for j in range(j0, len(pull)) if round(ds[j] * 100) % 25 == 0},
               off_corner_from_mm=float(next((ds[j] for j in range(jh, len(ds)) if all(abs(r[j] - S['d_eng']) < 0.02 for r in prof)), -1)),
               drag_N=prong()['slide_drag_N'],
               path_reach_min_max_mm=dict(span_off_home_mm=[3.0, round(float(dp_[-1]), 1)], per_ridge=path))
    return out


def check(out_dir=OUT, step=1.0):
    """The cover against the built device (out/<size>/stl), flat and folded:
      front        at home nothing but the ridges' designed preload in the chin corners; along the slide (fully off to
                   home, step mm) nothing but the ridges riding the side faces; lifted past its play lip A catches it,
                   within it free
      caps_raised  the key caps resting raised (the tight corner, checks._rest) clear the cover's pockets, at home and
                   (round 6) over the slide's last 20 mm, where they go in
      usb          the cover on: a plug in J1 and its cable leaving the runway toward the back clear it
      hinge_clear  the base and the back printed in place: their least gap (manifold min_gap) at least pin_clr
      fold_sweep   the back folded in steps from flat: free of the base (the bumps aside: they ride the cheeks and give
                   way) until the stop, which it meets at the fold (+-0.5)
      click        round 6, the catch: the strips' give for the cheeks to clear their bumps through the fold
                   (click_profile): none before 25 degrees (the lead-in meets the cheek's start at about 34), at most the
                   ride, none at the fold (the window a clearance fit); the turn it takes to push the back down out of it,
                   read off that profile (the strip's work k d dd/dphi, friction on the face it climbs, both sides) at mu
                   0.2 / 0.3 / 0.45, against detent(); the window's free bars (start, tip); the fix round: the slack (the
                   back's turn from the fold until its cheek meets a bump) at most DET['slack_max'], and each bump clear
                   of the device along the whole slide with the device moved cy toward its wall
      flat_stop    round 6: turned back past flat the back meets the tongues first, within 3 degrees (4 with the hinge's
                   play)
      snap         round 6: the carry snap's pull-off at home read off the CAD (snap_profile) at least 8 N, the drag
                   while it slides at most 4, and each ridge d_eng into the device's side (+-0.05) all the way from 3 mm
                   off home to the far corners (nothing along the sides for it to drop into and catch on)
      captive      the pin runs inside every back knuckle's bore (the back comes off only by breaking it), and moved 0.5
                   any way from half folded the back meets the base
      stand        the device standing on the base against the folded back (stand(), the catch's hold at mu 0.2); the fix
                   round: again with the back where the catch holds it under the worst turn (stand_on_catch)"""
    import numpy as np
    import checks as C
    out_dir = Path(out_dir)
    f = frame()
    k = hinge_geom()
    st = out_dir / 'stl'
    bs = C.mf_of(C.load(st / 'slidecover-base.stl'))
    bk = C.mf_of(C.load(st / 'slidecover-back.stl'))
    cov = bs + bk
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
    # round 6 (Ian: "it seems to hit something when sliding on, I think the bottom bezel"): the last 20 mm of the slide,
    # where the caps go into their pockets, with the caps resting raised
    hits_r = []
    for d in np.arange(0.0, 20.001, 0.5):
        vr = C.vol((bs.translate([0, float(d), 0]) ^ devr) - ridges.translate([0, float(d), 0]))
        if vr > C.EPS:
            hits_r.append(dict(off_home_mm=round(float(d), 2), overlap_mm3=round(vr, 4)))
    res['caps_raised'] = dict(ok=v <= C.EPS and not hits_r, cap_turn_deg=round(th, 2), overlap_mm3=round(v, 4),
                              slide_last_20mm_hits=hits_r[:8])
    ok &= res['caps_raised']['ok']
    plug, _ = C._plug(P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ)
    za = P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ
    x_end = P.J1_MOUTH_X + 0.45 + P.USB_PLUG['over_len']
    xr = shape.usb()['x1'] - 4.0
    cable = _cyl_mf((x_end - 0.5, P.J1_Y, za), (xr, P.J1_Y, za), 4.0) + _cyl_mf((xr, P.J1_Y, za), (xr, P.J1_Y, za - 14.0), 4.0)
    vp, vc = C.vol(plug ^ cov), C.vol(cable ^ cov)
    res['usb'] = dict(ok=vp <= C.EPS and vc <= C.EPS, plug_overlap_mm3=round(vp, 4), cable_overlap_mm3=round(vc, 4))
    ok &= res['usb']['ok']
    # printed in place
    gap = bs.min_gap(bk, 2.0)
    res['hinge_clear'] = dict(ok=gap >= HINGE['pin_clr'] - 2e-3, least_gap_mm=round(gap, 3), designed_least=HINGE['pin_clr'])
    ok &= res['hinge_clear']['ok']
    # the fold: free of the base (less the bumps) to the stop
    bumps = _bumps_mf()
    bz = []
    for side in (-1, 1):
        bb = C.cq_mf(_bump(side), tol=0.01, ang=0.1).bounding_box()
        bz.append(C.box_mf(bb[0] - 0.3, bb[3] + 0.3, bb[1] - 0.3, bb[4] + 0.3, bb[2] - 0.3, bb[5] + 0.3))
    bs_nb = bs - (bz[0] + bz[1])
    fd = ST['fold']
    sweep, free_to, first = {}, None, None
    angles = [x * 1.0 for x in range(0, int(fd) - 2)] + [fd - 2, fd - 1, fd - 0.6, fd - 0.3, fd - 0.1, fd, fd + 0.2, fd + 0.5, fd + 1, fd + 2]
    for a in angles:
        g_ = bs_nb.min_gap(fold(bk, a), 1.0)
        sweep[a] = round(g_, 3)
        if g_ > 0.002:
            if first is None:
                free_to = a
        elif first is None:
            first = a
    o = free_to is not None and free_to >= fd - 0.6 and first is not None and abs(first - fd) <= 0.5
    res['fold_sweep'] = dict(ok=o, free_to_deg=free_to, first_contact_deg=first, fold_deg=fd, gap_mm=sweep)
    ok &= o
    # the click
    phis = [round(x, 3) for x in np.arange(20.0, fd + 0.001, 0.25)]
    prof = click_profile(bs, bk, bumps, phis)
    dmax = {p: max(v) for p, v in prof.items()}
    engaged = [p for p in phis if dmax[p] > 0.01]
    at_fold = prof[round(fd, 3)]
    dt = detent()
    kk = dt['k_N_per_mm']

    def torques(mu):
        """The turn each way, both sides: the strip's work k d dd/dphi off the profile (the window's edge meets the bump's
        face at its outer end, about 10.5 from the axis, so this is read, not taken at DET['r']) times friction's factor
        on the face it climbs, tan(a + atan mu) / tan(a) (a: catch_deg pushing the back down, lead_deg folding it up)."""
        rel, ins = {0: 0.0, 1: 0.0}, {0: 0.0, 1: 0.0}
        fr = lambda deg: math.tan(math.radians(deg) + math.atan(mu)) / math.tan(math.radians(deg))
        for side in (0, 1):
            for p0, p1 in zip(phis, phis[1:]):
                i0, i1 = prof[p0][side], prof[p1][side]
                im = (i0 + i1) / 2
                di = (i1 - i0) / math.radians(p1 - p0)           # mm per rad
                if im <= 0.0 or abs(di) < 1e-6:
                    continue
                if di < 0:
                    rel[side] = max(rel[side], kk * im * -di * fr(DET['catch_deg']))
                else:
                    ins[side] = max(ins[side], kk * im * di * fr(DET['lead_deg']))
        return sum(rel.values()), sum(ins.values())
    mus = (DET['mu_range'][0], DET['mu'], DET['mu_range'][1])
    hold = {f'mu {m}': round(torques(m)[0], 1) for m in mus}
    click_in = round(torques(DET['mu'])[1], 1)
    bars = window_bars()
    hold_lo = hold[f"mu {DET['mu_range'][0]}"]
    # the fix round (the verifier's finds): the slack, the back turned from the fold toward flat until its cheek first meets
    # a bump (bisected); and each bump's least gap to the device along the slide, the device moved cy toward its wall
    def touch(a):
        return C.vol(fold(bk, a) ^ bumps) > 1e-5
    slack = None
    lo_, hi_ = fd, fd - 3.0
    if not touch(lo_) and touch(hi_):
        for _ in range(24):
            mid = (lo_ + hi_) / 2
            if touch(mid):
                hi_ = mid
            else:
                lo_ = mid
        slack = round(fd - (lo_ + hi_) / 2, 3)
    dev_clr = {}
    for side in (-1, 1):
        b_ = C.cq_mf(_bump(side), tol=0.01, ang=0.1)
        dv = dev.translate([side * S['cy'], 0, 0])
        dev_clr['+x' if side > 0 else '-x'] = round(min(b_.translate([0, float(d), 0]).min_gap(dv, 1.0)
                                                      for d in np.arange(0.0, P.OUT_Y1 - P.OUT_Y0 + 2.0, 1.0)), 3)
    o = bool(engaged) and min(engaged) >= 25.0 and max(dmax.values()) <= dt['ride_mm'] + 0.05 and \
        max(at_fold) <= 0.02 and hold[f"mu {DET['mu']}"] >= 0.8 * dt['hold_Nmm'][f"mu {DET['mu']}"] and \
        min(bars['start'], bars['tip']) >= DET['bar_min'] and slack is not None and slack <= DET['slack_max'] and \
        min(dev_clr.values()) >= DET['dev_clr_min']
    res['click'] = dict(ok=o, engaged_from_deg=min(engaged) if engaged else None, ride_max_mm=round(max(dmax.values()), 3),
                        at_fold_mm=at_fold, slack_deg=slack, bump_to_device_mm=dev_clr,
                        hold_from_profile_Nmm=hold, click_in_from_profile_Nmm=click_in,
                        release_push_at_top_N={m_: round(v / stand_design()['L_back'], 2) for m_, v in hold.items()},
                        window_bar_mm=bars, model=dt,
                        profile={p: prof[p] for p in phis if p >= (min(engaged) - 1 if engaged else fd)})
    ok &= o
    # the flat stop
    fs = flat_stop(bs, bk)
    o = all(v['first_contact_deg'] is not None and v['tongues_take_it'] for v in fs.values()) and \
        fs['nominal']['first_contact_deg'] <= 3.0 and fs['with_play']['first_contact_deg'] <= 4.0 and \
        fs['nominal']['gap_at_flat_mm'] >= HINGE['pin_clr'] - 2e-3
    res['flat_stop'] = dict(ok=o, designed_deg=round(math.degrees(math.atan(FLAT['gap'] / FLAT['T'])), 2), **fs)
    ok &= o
    # the carry snap
    sp = snap_profile(bs, dev)
    o = sp['pull_at_home_N'] >= 8.0 and sp['drag_N'] <= 4.0 and \
        all(abs(a - S['d_eng']) <= 0.05 and abs(b - S['d_eng']) <= 0.05 for a, b in sp['path_reach_min_max_mm']['per_ridge'])
    res['snap'] = dict(ok=o, **sp)
    ok &= o
    # captive
    base_k, back_k = hinge_layout()
    inside = []
    pd = HINGE['pin_d']
    for a, b in back_k:
        x0_, x1_ = a + 0.2, b - 0.2
        pin = C.box_mf(x0_, x1_, k['y_h'] - pd / 2 + 0.05, k['y_h'] + pd / 2 - 0.05, k['za'] - pd / 2 + 0.05,
                       k['za'] + pd / 2 - 0.05) ^ bs
        bore = C.box_mf(x0_, x1_, k['y_h'] - k['r_bore'] - 0.4, k['y_h'] + k['r_bore'] + 0.4, k['za'] - k['r_bore'] - 0.6,
                        k['za'] + k['r_bore'] + 0.4) ^ bk
        inside.append(dict(knuckle=[round(x0_, 2), round(x1_, 2)], pin_mm3=round(C.vol(pin), 3), back_round_it=C.vol(bore) > C.EPS))
    half = fold(bk, fd / 2)
    nudges = {}
    for nm, d in (('+x', (0.5, 0, 0)), ('-x', (-0.5, 0, 0)), ('+y', (0, 0.5, 0)), ('-y', (0, -0.5, 0)), ('+z', (0, 0, 0.5)),
                  ('-z', (0, 0, -0.5))):
        nudges[nm] = round(C.vol(half.translate(list(d)) ^ bs), 4)
    o = all(i['pin_mm3'] > 0.5 and i['back_round_it'] for i in inside) and all(v > C.EPS for v in nudges.values())
    res['captive'] = dict(ok=o, pin_in_bores=inside, nudged_0p5_overlap_mm3=nudges)
    ok &= o
    s_ = stand(out_dir, hold_low=hold_lo)
    res['stand'] = s_
    ok &= s_['ok']
    # the fix round: standing, the device's lean turns the back off its stop onto the catch (the slack) and the catch
    # gives under it (catch_give_deg, no friction, at the worst turn: a key pressed with a full-room cell): the stand
    # again with the back there
    ld = s_.get('loads') or {}
    worst = max(ld.get('turn_key_Nmm', 0.0), ld.get('room_full_cell', {}).get('turn_key_Nmm', 0.0))
    give = catch_give_deg(worst)
    rest = fd - (slack or 0.0) - give
    s2 = stand(out_dir, hold_low=hold_lo, fold_deg=rest)
    res['stand_on_catch'] = dict(ok=bool(s2.get('ok')), back_fold_deg=round(rest, 2), give_deg=round(give, 2),
                                 theta_deg=s2.get('theta_deg'), contact_on_t_cover=s2.get('contact_on_t_cover'),
                                 least_gap_mm=s2.get('least_gap_mm'), seat_gap_mm=s2.get('seat_gap_mm'),
                                 side_keys_to_cover_mm=s2.get('side_keys_to_cover_mm'), note=s2.get('note'))
    ok &= res['stand_on_catch']['ok']
    res['size_vs_round3'] = shield_size(s_)
    res['ok'] = bool(ok)
    return res


def shield_size(stand_res=None):
    """Round 3's shield stand against the easel: the table it takes (depth, open end to the back's foot; round 6: the flat
    stop's tongues lie on past the hinge, foot_y()) and the cover's depth (outer face to the rims)."""
    m = _shield()
    f3 = m.frame()
    f5 = frame()
    k = hinge_geom()
    depth3 = f3['y_far'] - f3['y_lead']
    depth5 = k['y_h'] + k['R'] - f5['y_lead']
    return dict(table_depth_round3_mm=round(depth3, 1), table_depth_round5_mm=round(depth5, 1),
                table_depth_round6_mm=round(foot_y() - f5['y_lead'], 1),
                cover_depth_round3_mm=round(f3['z_po'] - f3['z_wb'], 2), cover_depth_round5_mm=round(f5['z_po'] - f5['z_wb'], 2),
                cover_width_round3_mm=round(f3['x_out'][1] - f3['x_out'][0], 1),
                cover_width_round5_mm=round(f5['x_out'][1] - f5['x_out'][0], 1))


def foot_y():
    """The stand's rear edge on the table (cover frame y): round 6, the flat stop's tongues' ends (round 5: the knuckles)."""
    k = hinge_geom()
    return k['y_h'] + max(k['R'], FLAT['T'])


# ---- the stand ----------------------------------------------------------------------------------------------------------

DENS = dict(glass=2.5, board=1.9, battery=2.2)              # g/cm3; the printed parts take their sliced grams


def _mass(out_dir, st, cell_room=False):
    """(grams, centre of mass (device frame), where the grams came from): the printed parts at their sliced grams while
    their STL is the mesh that was sliced (else an estimate), the glass, board and cell at DENS. cell_room: the stock cell
    swapped for one that fills the battery room (checks.battery_room's 503035 footprint, its whole thickness)."""
    import numpy as np
    import trimesh
    sl = json.loads((out_dir / 'slice.json').read_text()) if (out_dir / 'slice.json').exists() else {}
    src = {}
    mass, com = 0.0, np.zeros(3)
    for n in ['tub', 'back', 'cover', 'grip', 'midplate'] + [f'keycap-{r}' for r in P.BOTTOM_SWITCHES]:
        t = trimesh.load(str(st / f'{n}.stl'))
        e = sl.get(n, {})
        v = abs(float(t.volume))
        if e.get('grams') and e.get('stl_volume_mm3') is not None and abs(float(e['stl_volume_mm3']) - v) <= 1.0:
            g, src[n] = float(e['grams']), 'sliced'
        else:
            g, src[n] = v * 1.24e-3 * 0.6, 'estimate' + (' (slice stale)' if e.get('grams') else '')
        com += g * t.center_mass
        mass += g
    for n, d in DENS.items():
        p = st / f'{n}.stl'
        if not p.exists():
            continue
        t = trimesh.load(str(p))
        g = abs(t.volume) * d / 1000
        c = np.array(t.center_mass)
        if n == 'battery' and cell_room:
            try:
                rooms = json.loads((out_dir / 'checks.json').read_text())['battery_room']['rooms']
                t_room = float(rooms['503035_footprint']['thickness_mm'])
                (x0, x1), (y0, y1) = P.BATT['x'], P.BATT['y']
                g = (x1 - x0) * (y1 - y0) * t_room * d / 1000
                c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, P.MID_REAR - t_room / 2])
            except (OSError, KeyError, ValueError):
                pass
        com += g * c
        mass += g
    return mass, com / mass, src


def _cover_grams(out_dir, st):
    import trimesh
    sl = json.loads((out_dir / 'slice.json').read_text()) if (out_dir / 'slice.json').exists() else {}
    e = sl.get('slidecover', {})
    v = abs(float(trimesh.load(str(st / 'slidecover.stl')).volume))
    if e.get('grams') and e.get('stl_volume_mm3') is not None and abs(float(e['stl_volume_mm3']) - v) <= 1.0:
        return float(e['grams']), 'sliced'
    return v * 1.24e-3 * 0.6, 'estimate' + (' (slice stale)' if e.get('grams') else '')


def _loads(M, sd, k, com_dev, mass, pc, n, key=None):
    """The back's turn toward flat about its axis (N mm, + unfolds), from the device's statics in the cover frame's (y, z)
    plane: its weight (gravity +z here) about its grip round's centre C, balanced by the back's push along -n at pc (the
    contact), and a key press (key: (point, direction, N), device frame). Returns (push N, torque)."""
    import numpy as np
    f = frame()
    C = np.array([sd['y_C'], f['z_pi'] - sd['h_C']])
    W = mass * 9.81e-3
    G = (M @ np.append(com_dev, 1.0))[1:3]
    tau = (G[0] - C[0]) * W
    if key is not None:
        p, d, F = key
        pk = (M @ np.append(p, 1.0))[1:3]
        dk = (M[:3, :3] @ np.asarray(d, float))[1:3] * F
        tau += (pk[0] - C[0]) * dk[1] - (pk[1] - C[1]) * dk[0]
    nn = np.asarray(n[1:3], float)
    q = np.asarray(pc[1:3], float)
    arm = (q[0] - C[0]) * (-nn[1]) - (q[1] - C[1]) * (-nn[0])
    N = -tau / arm
    A = np.array([k['y_h'], k['za']])
    t_back = (q[0] - A[0]) * (N * nn[1]) - (q[1] - A[1]) * (N * nn[0])
    return N, t_back


def stand(out_dir=OUT, hold_low=None, fold_deg=None):
    """The device standing on the base, the back folded ST['fold'] (its click engaged; the fix round: or fold_deg, where
    the catch holds it under the device's lean): theta found as the recline at which
    the device first meets the back (bisection on manifold min_gap); there
      contact      which part meets the back and where (device frame): the T cover's back between the notches
      clearances   the device's least gap to the base's walls (their designed cy: they guide it), the prongs' ridges (must
                   not touch), the rest of the base but the seat (>= 0.5), the back but its U wall's rim (>= 0.5); each side
                   key's moving part to the whole cover (>= 1.0)
      seat         the grip's round to the groove (it rests in it: ~0, no overlap)
      set in       lowered straight down into its pose at theta from 15 above (round 3's test), it meets nothing
      balance      the centre of mass between the open end and the back's foot; the back's push and the turn it puts on
                   the click at rest and with a key pressed (the TS365ZJ's click, 2.45 N, square to the screen), against
                   the catch's hold at mu 0.2 (hold_low; round 6: at least twice the worst); the key press that would slide the stand
                   (mu 0.3, 0.5) or tip it back"""
    import numpy as np
    import checks as C
    import keycaps
    import sidekeys
    out_dir = Path(out_dir)
    st = out_dir / 'stl'
    f = frame()
    sd = stand_design()
    k = hinge_geom()
    bs = C.mf_of(C.load(st / 'slidecover-base.stl'))
    bk = C.mf_of(C.load(st / 'slidecover-back.stl'))
    fdeg = ST['fold'] if fold_deg is None else fold_deg
    bkf = fold(bk, fdeg)
    cov = bs + bkf
    names = ['tub', 'back', 'cover', 'grip'] + [f'keycap-{r}' for r in P.BOTTOM_SWITCHES]
    dev = {n: C.mf_of(C.load(st / f'{n}.stl')) for n in names}

    def gap(th):
        M = stand_matrix(th, sd)
        return min(_mf_xf(m, M).min_gap(bkf, 8.0) for m in dev.values())
    lo, hi = 5.0, 40.0
    if gap(lo) <= 0.0:
        return dict(ok=False, note='the device meets the back standing almost upright')
    if gap(hi) > 0.0:
        return dict(ok=False, note='the device never reaches the back')
    for _ in range(40):
        mid = (lo + hi) / 2
        if gap(mid) > 0.0:
            lo = mid
        else:
            hi = mid
    th = (lo + hi) / 2
    M = stand_matrix(th, sd)
    Mi = np.linalg.inv(M)
    placed = {n: _mf_xf(m, M) for n, m in dev.items()}
    M2 = stand_matrix(th + 0.3, sd)
    cont, pc = {}, None
    for n, m in dev.items():
        ov = _mf_xf(m, M2) ^ bkf
        if C.vol(ov) > 1e-6:
            bb = C.bbox(ov)
            ctr = np.array([(bb[0] + bb[3]) / 2, (bb[1] + bb[4]) / 2, (bb[2] + bb[5]) / 2, 1.0])
            c = Mi @ ctr
            cont[n] = dict(overlap_mm3=round(C.vol(ov), 4), device_x=[round(float((Mi @ np.array([bb[0], ctr[1], ctr[2], 1]))[0]), 1),
                                                                         round(float((Mi @ np.array([bb[3], ctr[1], ctr[2], 1]))[0]), 1)],
                           device_y=round(float(c[1]), 2), device_z=round(float(c[2]), 2))
            if n == 'cover':
                pc = ctr[:3]
    xs = sorted(v for xr in notch_ranges() for v in xr)
    c_mid = P.OUT_X0 + P.OUT_X1
    on_cover = set(cont) == {'cover'} and abs(cont['cover']['device_z'] - P.Z_BACK) <= 0.6
    # clearances, by feature
    seat_box = None
    for x0, x1 in groove_runs():
        seat_box = C.box_mf(x0 - 0.5, x1 + 0.5, sd['groove_front'] - 2.5, sd['groove_back'] + 0.5, f['z_pi'] - 4.0, f['z_po'] + 0.1)
    ridges = None
    for bx in ridge_boxes():
        r_ = C.box_mf(*bx)
        ridges = r_ if ridges is None else ridges + r_
    x0i, x1i = f['x_in']
    sides = C.box_mf(f['x_out'][0] - 1, x0i + 0.3, -50, 200, -40, 40) + C.box_mf(x1i - 0.3, f['x_out'][1] + 1, -50, 200, -40, 40)
    rim = fold(C.box_mf(f['x_out'][0] - 1, f['x_out'][1] + 1, f['y_fi'] - 1.0, f['y_far'] + 1, f['z_wb'] - 1, f['z_wb'] + 3.0),
               fdeg)
    near = lambda part: min(m.min_gap(part, 3.0) for m in placed.values())
    g_walls = near((bs ^ sides) - ridges - seat_box)
    g_ridges = near(bs ^ ridges)
    g_base = near(bs - sides - ridges - seat_box)
    g_back = near(bkf - rim)
    g_seat = placed['grip'].min_gap(bs, 3.0)
    whole = None
    for m in placed.values():
        whole = m if whole is None else whole + m
    v_in = C.vol(whole ^ cov)
    cover_mesh = dev['cover']
    g_keys = {}
    for ref in P.SIDE_KEYS:
        kp = _mf_xf(C._key_part(cover_mesh, ref), M)
        g_keys[ref] = round(kp.min_gap(cov, 3.0), 3)
    clear_ok = g_walls >= S['cy'] - 0.02 and g_ridges >= 0.1 and g_base >= 0.5 and g_back >= 0.5 and g_seat <= 0.05 \
        and v_in <= C.EPS and min(g_keys.values()) >= 1.0
    # set in: lowered straight down (the stand's up is -z here) into its pose at theta, from 15 above
    drop = {}
    for d in (15.0, 10.0, 5.0, 2.0, 1.0, 0.5, 0.2):
        drop[d] = round(C.vol(whole.translate([0, 0, -d]) ^ cov), 4)
    drop_ok = all(v <= C.EPS for v in drop.values())
    # balance and loads
    mass, com_dev, src = _mass(out_dir, st)
    g_cov, src['slidecover'] = _cover_grams(out_dir, st)
    com_cov = (M @ np.append(com_dev, 1.0))[:3]
    y_foot = foot_y()
    margin_front = float(com_cov[1]) - f['y_lead']
    margin_back = y_foot - float(com_cov[1])
    n = M[:3, :3] @ np.array([0.0, 0.0, -1.0])
    cap = keycaps.plan(P.KEY_X[1])
    p_key = np.array([P.KEY_X[1], (cap[2] + cap[3]) / 2, P.Z_FRONT + P.KEY_CAP['t']])
    d_key = np.array([0.0, 0.0, -1.0])
    F_key = 2.45
    loads = {}
    if pc is not None:
        N0, t0 = _loads(M, sd, k, com_dev, mass, pc, n)
        N1, t1 = _loads(M, sd, k, com_dev, mass, pc, n, key=(p_key, d_key, F_key))
        m2, c2, _ = _mass(out_dir, st, cell_room=True)
        N2, t2 = _loads(M, sd, k, c2, m2, pc, n, key=(p_key, d_key, F_key))
        loads = dict(push_rest_N=round(N0, 3), turn_rest_Nmm=round(t0, 1), push_key_N=round(N1, 3), turn_key_Nmm=round(t1, 1),
                     room_full_cell=dict(mass_g=round(m2, 1), turn_key_Nmm=round(t2, 1)), key_press_N=F_key,
                     click_hold_low_Nmm=hold_low)
    W_all = (mass + g_cov) * 9.81e-3
    dk = (M[:3, :3] @ d_key)
    pk = (M @ np.append(p_key, 1.0))[:3]
    slides = {f'mu {m_}': round(m_ * W_all / max(abs(dk[1]) - m_ * dk[2], 1e-9), 2) for m_ in MU}
    h_k = f['z_po'] - float(pk[2])
    den = abs(dk[1]) * h_k - dk[2] * (y_foot - float(pk[1]))
    com_all_y = (mass * float(com_cov[1]) + g_cov * (f['y_lead'] + k['y_h']) / 2) / (mass + g_cov)
    tip = round(W_all * (y_foot - com_all_y) / den, 2) if den > 0 else None
    worst = max(loads.get('turn_key_Nmm', 0.0), loads.get('room_full_cell', {}).get('turn_key_Nmm', 0.0))
    hold_ok = hold_low is None or (loads and hold_low >= 2.0 * worst and loads['turn_rest_Nmm'] > 0)
    out = dict(theta_deg=round(th, 2), theta_design_deg=ST['theta'], contact=cont, contact_on_t_cover=on_cover,
               contact_between_notches=[round(c_mid - xs[2], 1), round(c_mid - xs[1], 1)],
               least_gap_mm=dict(base_walls=round(g_walls, 3), ridges=round(g_ridges, 3), rest_of_base=round(g_base, 3),
                                 back_but_its_rim=round(g_back, 3)), side_keys_to_cover_mm=g_keys,
               seat_gap_mm=round(g_seat, 3), device_in_cover_mm3=round(v_in, 4), set_in_from_above_overlap_mm3=drop,
               mass_g=round(mass, 1), cover_g=round(g_cov, 1), grams_from=src,
               com_height_mm=round(f['z_po'] - float(com_cov[2]), 1), com_from_open_end_mm=round(margin_front, 1),
               com_to_back_foot_mm=round(margin_back, 1), table_depth_mm=round(y_foot - f['y_lead'], 1), loads=loads,
               key_press_slides_stand_N=slides, key_press_tips_back_N=tip, key_click_N=dict(MJTP1117=1.57, TS365ZJ=2.45))
    out['ok'] = bool(abs(th - ST['theta']) <= 2.0 and on_cover and clear_ok and drop_ok and margin_front >= 10.0
                     and margin_back >= 5.0 and hold_ok)
    out['_theta'] = th
    return out


# ---- pictures ------------------------------------------------------------------------------------------------------------

PICTURES = ('slidecover_on_front.png', 'slidecover_outer.png', 'slidecover_inner.png', 'slidecover_easel.png',
            'slidecover_stand_side.png', 'slidecover_stand_front.png', 'slidecover_stand_back.png',
            'slidecover_fold_flat.png', 'slidecover_fold_up.png', 'slidecover_cut_knuckle_base.png',
            'slidecover_cut_knuckle_back.png', 'slidecover_cut_pin.png', 'slidecover_cut_click.png',
            'slidecover_cut_catch.png', 'slidecover_cut_catch_profile.png', 'slidecover_cut_flatstop.png',
            'slidecover_cut_stand_seat.png', 'slidecover_cut_stand_mid.png', 'slidecover_cut_lips.png')


def pictures(out_dir=OUT, theta=None):
    """Pictures first (Ian's rule for anything outside): on the front; the cover's outer and inner faces; the easel alone;
    standing on the table (side, front, behind); the fold's corner flat and folded (the strip, its slit and bump, the
    back's cheek and window); true sections through a base knuckle and a back knuckle (the pin in its bore), along the pin,
    through the click folded (the bump in the window: across it, and in the cheek's plane, round 6's catch), through a flat
    stop's tongue (round 6), the stand's seat and middle, and lip A's channel."""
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
    col_b, col_k = '#7a8fa6', '#5f7690'
    f = frame()
    k = hinge_geom()
    sd = stand_design()

    def save(tm, name):
        p = tmp / f'{name}.stl'
        tm.export(str(p))
        return str(p)
    dev = [(s('tub'), Cc['tub'], 1.0), (s('back'), Cc['back'], 1.0), (s('cover'), Cc['cover'], 1.0), (s('grip'), Cc['grip'], 1.0),
           (s('glass'), Cc['glass'], 1.0)] + [(s(f'keycap-{r}'), Cc['keycap'], 1.0) for r in P.BOTTOM_SWITCHES] + \
          [(str(p), Cc['inlay'], 1.0) for p in sorted(st.glob('cover-inlay-*.stl'))]
    inl = [(str(p), Cc['inlay'], 1.0) for p in sorted(st.glob('slidecover-inlay-*.stl'))]
    cov = [(s('slidecover-base'), col_b, 1.0), (s('slidecover-back'), col_k, 1.0)] + inl
    for old in pic.glob('slidecover_*.png'):
        if old.name not in PICTURES:
            old.unlink()
    render(dev + cov, pic / 'slidecover_on_front.png', view='land_iso')
    render(cov, pic / 'slidecover_outer.png', view='front', ortho=True)
    render(cov, pic / 'slidecover_inner.png', view='iso_inside')
    bkm = C.mf_of(C.load(st / 'slidecover-back.stl'))
    folded = _tm(fold(bkm, ST['fold']))
    p_fold = save(folded, 'back-folded')
    inl_f = []
    for p in sorted(st.glob('slidecover-inlay-*.stl')):
        t = _tm(fold(C.mf_of(C.load(p)), ST['fold']))
        inl_f.append(save(t, 'folded-' + p.stem))
    # the stand, in the table's frame
    if theta is None:
        theta = stand(out_dir)['_theta']
    W = world_matrix()
    Md = W @ stand_matrix(theta)
    items, easel = [], []
    for n, col in (('tub', Cc['tub']), ('back', Cc['back']), ('cover', Cc['cover']), ('grip', Cc['grip']), ('glass', Cc['glass'])) + \
            tuple((f'keycap-{r}', Cc['keycap']) for r in P.BOTTOM_SWITCHES):
        t = trimesh.load(s(n))
        t.apply_transform(Md)
        items.append((save(t, 'stand-' + n), col, 1.0))
    for p in sorted(st.glob('cover-inlay-*.stl')):
        t = trimesh.load(str(p))
        t.apply_transform(Md)
        items.append((save(t, 'stand-' + p.stem), Cc['inlay'], 1.0))
    tb = trimesh.load(s('slidecover-base'))
    tb.apply_transform(W)
    easel.append((save(tb, 'stand-base'), col_b, 1.0))
    tk = folded.copy()
    tk.apply_transform(W)
    easel.append((save(tk, 'stand-back'), col_k, 1.0))
    for p in inl_f:
        t = trimesh.load(p)
        t.apply_transform(W)
        easel.append((save(t, 'stand-' + Path(p).stem), Cc['inlay'], 1.0))
    allv = np.vstack([trimesh.load(i[0]).vertices for i in items + easel])
    lo_, hi_ = allv.min(0), allv.max(0)
    table = save(trimesh.creation.box(bounds=[[lo_[0] - 15, lo_[1] - 30, -1.5], [hi_[0] + 15, hi_[1] + 15, 0.0]]), 'table')
    render(easel + [(table, '#9aa3ab', 1.0)], pic / 'slidecover_easel.png', view='stand_front')
    scene = items + easel + [(table, '#9aa3ab', 1.0)]
    render(scene, pic / 'slidecover_stand_side.png', view='right', ortho=True)
    render(scene, pic / 'slidecover_stand_front.png', view='stand_front')
    render(scene, pic / 'slidecover_stand_back.png', view='stand_back')
    # the fold's corner (+x wall), flat and folded, from outside
    xo = f['x_out'][1]
    foc = (xo - 12, xo + 1, k['y_h'] - 26, k['y_h'] + 14, f['z_wb'] - 1, f['z_po'] + 1)
    render([(s('slidecover-base'), col_b, 1.0), (s('slidecover-back'), col_k, 1.0)], pic / 'slidecover_fold_flat.png',
           view='land_iso_side', focus=foc)
    foc2 = (xo - 12, xo + 1, k['y_h'] - 26, k['y_h'] + 3, f['z_wb'] - 13, f['z_po'] + 1)
    render([(s('slidecover-base'), col_b, 1.0), (p_fold, col_k, 1.0)], pic / 'slidecover_fold_up.png',
           view='land_iso_side', focus=foc2)
    # sections (cover frame, flat): a base knuckle, a back knuckle, along the pin
    fill = [(s('slidecover-base'), col_b), (s('slidecover-back'), col_k)]
    base_k, back_k = hinge_layout()
    win = (k['y_h'] - 6, k['y_h'] + 6, f['z_pi'] - 1.0, f['z_po'] + 1.0)
    xa = (base_k[2][0] + base_k[2][1]) / 2
    PI.section_plot(fill, 'x', xa, win, pic / 'slidecover_cut_knuckle_base.png',
                    title=f'base knuckle, cut at x {xa:.1f}: the pin fused in it, its web in the plate\'s outer half (the '
                          f'back\'s plate sweeps the inner half as it folds); outer face up', scale=90)
    xb = (back_k[2][0] + back_k[2][1]) / 2
    PI.section_plot(fill, 'x', xb, win, pic / 'slidecover_cut_knuckle_back.png',
                    title=f'back knuckle, cut at x {xb:.1f}: the pin in its teardrop bore ({HINGE["pin_clr"]} round it), '
                          f'the base\'s plate {k["e"]:.2f} off the axis', scale=90)
    PI.section_plot(fill, 'y', k['y_h'], (base_k[0][0] - 4, base_k[0][0] + 24, f['z_pi'] - 0.5, f['z_po'] + 0.5),
                    pic / 'slidecover_cut_pin.png', title=f'along the hinge (y {k["y_h"]:.1f}): the pin through the '
                    f'knuckles, fused in the base\'s', scale=45)
    # the click, folded: a section square to Y through the bump's middle (the strip, the bump, the cheek and the
    # window's edges on them)
    dp = detent_points()
    zc = k['za'] + dp['bump'][1]
    yc = k['y_h'] + dp['bump'][0]
    PI.section_plot([(s('slidecover-base'), col_b), (p_fold, col_k)], 'y', yc,
                    (f['x_in'][1] - 3.0, f['x_out'][1] + 1.0, zc - 4.0, zc + 4.0), pic / 'slidecover_cut_click.png',
                    title=f'the catch at {ST["fold"]:.0f} deg, cut across the bump: the strip, the bump, the back\'s cheek',
                    scale=110)
    # round 6: the catch in the cheek's plane (square to X through the cheek's middle): the bump free in its window
    xcm = f['x_in'][1] + LAP['cheek'] / 2
    PI.section_plot([(s('slidecover-base'), col_b), (p_fold, col_k)], 'x', xcm,
                    (yc - 7.0, yc + 7.0, zc - 6.0, zc + 6.0), pic / 'slidecover_cut_catch.png',
                    title=f'the catch at {ST["fold"]:.0f} deg, cut through the back\'s cheek: the bump free in its window',
                    scale=60)
    # round 6: the catch's profile, cut level through the bump's middle (seen from the front): the steep face the window's
    # edge climbs when the back is pushed down, the shallow lead-in it rides folding up
    PI.section_plot([(s('slidecover-base'), col_b), (p_fold, col_k)], 'z', zc,
                    (f['x_in'][1] - 6.5, f['x_out'][1] + 0.5, yc - 4.5, yc + 4.5), pic / 'slidecover_cut_catch_profile.png',
                    title=f'the catch at {ST["fold"]:.0f} deg, cut level through the bump: steep face, shallow lead-in',
                    scale=90)
    # round 6: the flat stop, flat (carry), through a tongue's middle
    tg = flat_tongues()[len(flat_tongues()) // 2]
    xt = (tg[0] + tg[1]) / 2
    PI.section_plot(fill, 'x', xt, (k['y_h'] - 5, k['y_h'] + FLAT['T'] + 4, f['z_pi'] - 1.0, f['z_po'] + 1.0),
                    pic / 'slidecover_cut_flatstop.png',
                    title=f'the flat stop: the base\'s tongue over the back\'s shelf, {FLAT["gap"]} apart '
                          f'(stops {math.degrees(math.atan(FLAT["gap"] / FLAT["T"])):.1f} deg past flat); outer face up',
                    scale=45)
    # the stand, in the table's frame: through the seat (beside the click) and through the middle
    stand_fill = [(save(trimesh.load(i[0]), 'sec-' + Path(i[0]).stem), i[1]) for i in items + easel if 'inlay' not in i[0]]
    xs_ = -(f['x_in'][1] - 6.0)
    ylo = sd['front_edge_y'] - 6
    PI.section_plot(stand_fill, 'x', xs_, (ylo, ylo + 34, -2.0, 24.0), pic / 'slidecover_cut_stand_seat.png',
                    title=f'standing, cut near the +x wall: the grip\'s chin round in its seat, theta {theta:.1f} deg', scale=30)
    xm = -((f['x_in'][0] + f['x_in'][1]) / 2)
    top = sd['L_back'] + 6
    PI.section_plot(stand_fill, 'x', xm, (ylo, k['y_h'] + 14, -2.0, top), pic / 'slidecover_cut_stand_mid.png',
                    title=f'standing, cut through the middle: the device on the seat, leaning on the U wall\'s rim', scale=8)
    fill2 = [(s('tub'), Cc['tub']), (s('back'), Cc['back']), (s('cover'), Cc['cover']), (s('glass'), '#8a8a84'),
             (s('slidecover-back'), col_k)]
    yk = (lip_runs()[1][0] + lip_runs()[1][1]) / 2
    PI.section_plot(fill2, 'y', yk, (P.OUT_X1 - 6, f['x_out'][1] + 1, f['z_wb'] - 0.8, f['z_po'] + 0.5), pic / 'slidecover_cut_lips.png',
                    title=f'slide cover on the front, cut at y {yk:.1f}: lip A hooks the thin zone\'s back round', scale=40)
    for p in tmp.glob('*'):
        p.unlink()
    tmp.rmdir()
    return list(PICTURES)


if __name__ == '__main__':
    import sys
    import time
    t0 = time.time()
    b, k = export(OUT)
    print(P.SIZE, 'exported', f'{time.time() - t0:.0f}s', 'base solids', len(b.solids().vals()), 'valid', b.val().isValid(),
          'back solids', len(k.solids().vals()), 'valid', k.val().isValid(), flush=True)
    rep = dict(info=info())
    if '--no-check' not in sys.argv:
        rep['check'] = check(OUT)
        print(P.SIZE, 'check', 'ok' if rep['check']['ok'] else 'FAIL', f'{time.time() - t0:.0f}s', flush=True)
        for k_, v in rep['check'].items():
            if isinstance(v, dict):
                print('  ', k_, json.dumps({a: b_ for a, b_ in v.items() if a not in ('gap_mm', 'profile')}, default=str)[:900])
    (OUT / 'slidecover.json').write_text(json.dumps(rep, indent=1, default=str))
    if '--no-pictures' not in sys.argv:
        th = rep.get('check', {}).get('stand', {}).get('_theta')
        print(P.SIZE, 'pictures', pictures(OUT, th), f'{time.time() - t0:.0f}s')
