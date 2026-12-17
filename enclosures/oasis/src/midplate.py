"""Midplate: a 1 mm printed plate between the glass and the board (the 4.26's, grown to these panels). Printed screen side
down.

  backs the whole glass         touches never load it through a point
  perimeter bridge springs      each a strip across a window with a ridge on its back (the 4.26's), laid round the glass
                                3.2 in from its edge, behind the bezel band, so the push goes straight into the lip and
                                never bows the middle of the glass into the window. A ridge lands on the board's front
                                face, on a T cover post at the same height (SPRING_TOP) inside the spine, or (v2) on the
                                back shell's thin-zone plate or wall ('shell')
  pins through H1, H2, H6       the 4.26's d1.90 'pole' pins: the board drops onto them (v6: the T cover's H5 pin and the
                                H3 / H4 screws' shanks then hold it to +-0.10)
  the battery's room            in the board's notch, the cell's front on this plate's back (v4: no bay, foam or tape)
  no side-key parts (v6)        v4's rails under the sliding keys are gone: the side keys are tabs of the T cover
"""
import math
import cadquery as cq
import shapely.geometry as sg
from shapely.ops import unary_union
import hw
import joint
import params as P
from geom import box, rbox, zcyl, xcyl, xz_prism, yz_prism

EDGE = P.MID_EDGE_CLR
X0, X1 = P.POCKET[0] + EDGE, P.POCKET[1] - EDGE
Y0, Y1 = P.MID_Y0, P.POCKET[3] - EDGE
LEAD_CLR = 0.5
WINDOW_R = 0.7


def tht_pads():
    """Every drilled pad on the board (the 4.26's midplate.tht_pads): (x, y, radius). DNP parts are left out, but for the
    ones Ian fits (P.FITTED_DNP)."""
    out = []
    for f in hw.footprints().values():
        if (f['dnp'] and f['ref'] not in P.FITTED_DNP) or f['ref'].startswith('H'):
            continue
        fx, fy = f['cad']
        rot = math.radians(f['rot'])
        for p in f['pads']:
            if not p['drill']:
                continue
            try:
                if float(p['drill'][0]) < 0.6:
                    continue
            except ValueError:
                pass
            lx, ly = p['local']
            kx = lx * math.cos(rot) + ly * math.sin(rot)
            ky = -lx * math.sin(rot) + ly * math.cos(rot)
            out.append((fx + kx, fy - ky, max(p['size'] or [1.0]) / 2))
    return out


def board_plan(margin=0.0):
    """The board's outline in plan (shapely), shrunk by margin."""
    pts = [(0.0, 0.0), (60.0, 0.0), (60.0, 111.25), (40.0, 111.25), (40.0, 80.75), (0.0, 80.75)]
    g = sg.Polygon(pts)
    g = g.difference(sg.box(-1, 36.25, 6.36, 54.95))            # the antenna notch
    return g.buffer(-margin, join_style=2) if margin else g


# ---- the rods' and reset's paths (shared with lid.py and sidekeys.py) ------------------------------------
def rod_path(ref):
    """(x_in, x_out, y, side): a side key's rod from its switch's plunger face to the case's outer face."""
    s = hw.switch(ref)
    side = P.SIDE_KEYS[ref]
    x_face, y = s['face'][0], s['face'][1]
    x_out = P.OUT_X1 if side > 0 else P.OUT_X0
    return x_face, x_out, y, side


def reset_span():
    return 60.0 + 0.6, X1


def keepouts_plan():
    """Plan regions (shapely) a spring's window may not take (v2): the cell's room (v4: no bay, the cell lies on the
    plate's back), the side keys (v4: their skis and rails), the USB plug's path and its runway (the plate's back is the
    runway's floor), the T cover's latch arms, the pins."""
    import shape
    import sidekeys
    g = [sg.box(P.BATT['x'][0] - 3.0, P.BATT['y'][0] - 2.5, P.BATT['x'][1] + 3.0, P.BATT['y'][1] + 2.5)]
    x0, xi0, xi1, x1 = shape.band_x()
    for ref in P.SIDE_KEYS:                                   # v6: the keys' rods and the back shell's ledges under them
        k = sidekeys.geometry(ref)
        a, b = sorted((k['x_tip'] - k['side'] * 1.0, k['x_wi'] + k['side'] * 2.5))
        g.append(sg.box(a, k['y'] - k['w'] / 2 - 1.0, b, k['y'] + k['w'] / 2 + 1.0))
    u = shape.usb()
    g.append(sg.box(60.0, u['y'] - u['half'] - 2.0, u['x1'] + 2.0, u['y'] + u['half'] + 2.0))
    for w, cs in joint.cover_latches().items():
        if w not in ('band_l', 'band_r'):
            continue
        xa, xb = (xi0 - 0.5, xi0 + 2.5) if w == 'band_l' else (xi1 - 2.5, xi1 + 0.5)
        for c in cs:
            g.append(sg.box(xa, c - P.SNAP['w'] / 2 - 1.0, xb, c + P.SNAP['w'] / 2 + 1.0))
    for ref in P.MID_PIN_HOLES + ('H5',) + P.TUB_PIN_HOLES + P.BOARD_SCREW_HOLES:
        x, y = hw.hole(ref)
        g.append(sg.Point(x, y).buffer(3.5))
    return unary_union(g)


def lead_plan():
    return unary_union([sg.Point(x, y).buffer(r + LEAD_CLR) for x, y, r in tht_pads()])


def spring_layout():
    """[(cx, cy, axis, lands)]: springs round the glass's perimeter, every ~SPRING_PITCH, the strip along the edge, its
    centre line SPRING_INSET in from the glass edge; lands 'board' (ridge on the board's front face, clear of every lead)
    or 'post' (a lid post under it)."""
    S = P.SPRING
    L, W = S['L'], S['w'] + 2 * S['window_clr']
    gx0, gx1, gy0, gy1 = P.GLASS
    e = SPRING_INSET
    keep = keepouts_plan()
    leads = lead_plan()
    board_ok = board_plan(margin=2.0)
    import shape
    band = shape.t_inner()
    # a ridge may not straddle the edge between the spine's hollow and its wall (half on a post, half in the air)
    band_edge = shape.t_inner().boundary.buffer(0.01)
    cands = []
    for y, along in ((gy0 + e + 0.5, 'x'), (gy1 - e, 'x')):
        n = max(2, int(round((gx1 - gx0 - 24) / SPRING_PITCH)) + 1)
        for i in range(n):
            cands.append((gx0 + 12 + (gx1 - gx0 - 24) * i / (n - 1), y, along))
    for x in (gx0 + e + 0.3, gx1 - e - 0.3):
        n = max(2, int(round((gy1 - gy0 - 30) / SPRING_PITCH)) + 1)
        for i in range(n):
            cands.append((x, gy0 + 15 + (gy1 - gy0 - 30) * i / (n - 1), 'y'))
    n_perimeter = len(cands)
    cands += BOARD_SPRINGS
    out = []
    for ci, (cx, cy, ax) in enumerate(cands):
        interior = ci >= n_perimeter
        best = None
        tries = [(ax, s) for s in (0, 3, -3, 6, -6, 9, -9, 12, -12)]
        if ax == 'y' and not interior:                 # a side edge: else a strip turned inward, between the rods' cradles
            inward = 1 if cx < (gx0 + gx1) / 2 else -1
            tries += [('x', s) for s in (0, 3, -3, 6, -6, 9, -9, 12, -12)]
        for a2, shift in tries:
            if a2 == ax:
                x, y = (cx + shift, cy) if ax == 'x' else (cx, cy + shift)
            else:
                x, y = cx + inward * (L / 2 - 1.5), cy + shift
            wx, wy = (L, W) if a2 == 'x' else (W, L)
            win = sg.box(x - wx / 2, y - wy / 2, x + wx / 2, y + wy / 2)
            if not sg.box(X0 + 0.8, Y0 + 0.8, X1 - 0.8, Y1 - 0.8).contains(win):
                continue
            if win.intersects(keep):
                continue
            ridge = sg.box(x - 1.5, y - 1.5, x + 1.5, y + 1.5)
            on_board = board_plan().intersects(ridge)
            if on_board:
                if not board_ok.contains(ridge) or ridge.buffer(0.6).intersects(leads) or win.intersects(leads.buffer(0.2)):
                    continue
                best = (round(x, 2), round(y, 2), a2, 'board')
            else:
                if interior or win.intersects(board_plan().buffer(1.0)):
                    continue
                # v2: inside the spine a T cover post takes the ridge; anywhere else the back shell's plate or wall does
                best = (round(x, 2), round(y, 2), a2, 'post' if band.contains(ridge.buffer(2.5)) else 'shell')
                if best[3] == 'shell' and band_edge.intersects(ridge.buffer(0.5)):
                    continue
            break
        if best and all(math.dist(best[:2], o[:2]) > L * 0.7 for o in out):
            out.append(best)
    return out


# Interior springs on the board (the 4.26's upper four, which press the board onto the lid's posts at H1, H2, H5, H6 and
# carry the side switches and J1 with it): tried at these centres, shifted till each window misses every lead
BOARD_SPRINGS = [(11.0, 61.0, 'y'), (19.0, 61.0, 'y'), (50.0, 70.0, 'y'), (44.0, 89.0, 'y'), (30.0, 40.0, 'y')]


SPRING_INSET = 3.2
SPRING_PITCH = 30.0


def spring(cx, cy, axis):
    """Window through the plate, a bridge strip across it at the back face, a ridge on the strip toward the board (the
    4.26's spring, longer)."""
    S = P.SPRING
    L, W, slot = S['L'], S['w'], S['window_clr']
    wx, wy = (L, W + 2 * slot) if axis == 'x' else (W + 2 * slot, L)
    window = rbox(cx - wx / 2, cx + wx / 2, cy - wy / 2, cy + wy / 2, P.MID_REAR - 1, P.DISP_REAR + 1, WINDOW_R)
    sx, sy = (L + 1.0, W) if axis == 'x' else (W, L + 1.0)
    strip = box(cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2, P.MID_REAR, P.MID_REAR + S['t'])
    c = cx if axis == 'x' else cy
    b, a = S['ridge_w'][0] / 2, S['ridge_w'][1] / 2
    z0, z1 = P.MID_REAR - S['ridge_h'], P.MID_REAR
    side = [(c - b, z1 + 0.01), (c + b, z1 + 0.01), (c + b, z1), (c + a, z0), (c - a, z0), (c - b, z1)]
    ridge = xz_prism(side, cy - W / 2, cy + W / 2) if axis == 'x' else yz_prism(side, cx - W / 2, cx + W / 2)
    return window, strip.union(ridge)


def outline():
    """The plate (v2: no notches; the T cover's latch arms stand inside the spine, away from its edges)."""
    return rbox(X0, X1, Y0, Y1, P.MID_REAR, P.DISP_REAR, 0.8)


def board_pins():
    out = []
    for ref in P.MID_PIN_HOLES:
        x, y = hw.hole(ref)
        pin = zcyl(x, y, P.PIN['tip'], P.MID_REAR + 0.01, P.PIN['d']).edges('<Z').fillet(P.PIN['tip_r'])
        out.append(pin)
    return out


def lead_holes():
    out = []
    for x, y, r in tht_pads():
        if X0 - 1 < x < X1 + 1 and Y0 - 1 < y < Y1 + 1:
            out.append(zcyl(x, y, P.MID_REAR - 1, P.DISP_REAR + 1, 2 * (r + LEAD_CLR)))
    # J1's shell stakes (Rev 1.0, the through-hole USB4085) stand to z 2.03 over its whole footprint: a 0.3 relief
    b = hw.bounds('J1')
    out.append(box(b[0] - 0.5, b[1] + 0.5, b[2] - 0.5, b[3] + 0.5, P.MID_REAR - 1, P.MID_REAR + 0.3))
    return out


def reset_guide():
    a, b = reset_span()
    s = hw.switch(P.RESET['ref'])
    y, z = s['face'][1], P.RESET['z']
    bar = box(a, b, y - 1.4, y + 1.4, z - 1.0, P.MID_REAR + 0.01)
    bar = bar.cut(xcyl(a - 1, b + 1, y, z, P.RESET['d']))
    lead = cq.Workplane(obj=cq.Solid.makeCone(P.RESET['d'] / 2 + 0.6, P.RESET['d'] / 2, 0.6, cq.Vector(b - 0.6, y, z), cq.Vector(1, 0, 0)))
    return bar.cut(lead)


def build():
    m = outline()
    springs = spring_layout()
    wins, bodies = [], []
    for cx, cy, ax, _ in springs:
        w, s = spring(cx, cy, ax)
        wins.append(w)
        bodies.append(s)
    for c in lead_holes() + wins:
        m = m.cut(c)
    for a in bodies + board_pins():                           # v6: no side-key rails (the keys are the T cover's tabs)
        m = m.union(a)
    return m.clean()


def info():
    sp = spring_layout()
    S = P.SPRING
    I = S['w'] * S['t'] ** 3 / 12
    k = 192 * 3000 * I / S['L'] ** 3
    nominal = P.SPRING_TOP - (P.MID_REAR - S['ridge_h'])
    lo, hi = nominal - P.PANEL['tol_t'], nominal + P.PANEL['tol_t']
    return dict(springs=sp, count=len(sp), on_board=sum(1 for s in sp if s[3] == 'board'),
                k_N_per_mm=round(k, 3), deflection_mm=[round(lo, 3), round(nominal, 3), round(hi, 3)],
                force_each_N=[round(k * lo, 3), round(k * hi, 3)], total_N=[round(k * lo * len(sp), 2), round(k * hi * len(sp), 2)],
                strain_pct_at_max=round(100 * (k * hi * S['L'] / 8) * (S['t'] / 2) / I / 3000, 3))


if __name__ == '__main__':
    import time, json
    t0 = time.time()
    m = build()
    v = m.val()
    print(P.SIZE, 'solids', len(m.solids().vals()), 'valid', v.isValid(), 'vol', round(v.Volume(), 1), f'{time.time() - t0:.1f}s')
    print(json.dumps(info(), indent=1))
