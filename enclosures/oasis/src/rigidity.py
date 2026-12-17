"""Pass 3 (rigidity) for one size: the numbers that decide whether the v2 back is stiff enough, from the built geometry
and the CC2 process's real shells (out/<size>/slice/process.json: 3 bottom layers, 5 top, 15% infill).

  thin zones   a fingertip (10 x 10 mm) pressing a thin zone toward the midplate: the force that closes its 0.5 mm gap
               (after that the press goes through the midplate into the glass). Kirchhoff plate, finite differences on
               a 1 mm grid, the zone's real span; edges: the spine's and the hump's walls clamp it (C), the tub's rim
               under its outer and far edges carries it (S). Bounded below by all edges S.
  edge lift    the midplate's 'shell' springs push the thin zones outward and nothing holds their outer edges down: the
               lift there at the springs' highest preload (a cantilever strip off the spine's wall, effective width
               1.2 x the load's distance, the usual slab rule).
  hump bays    the T cover's 1.2 mm roof over the hump's hollow ends with the v3 grip on it, squeezed by a finger: mm per N,
               edges S (walls under it) and C; the two plates slipping (lower bound) and bonded, and v2's roof alone.
  section      EI of the case (tub + back shell + T cover + grip) across the device (a cut at the thin zones' middle, bending
               the long way) and along it (a cut through the spine), bonded (one section: the upper bound) and as
               separate parts (the lower bound: the seams slip).
  far end      v3: the back (shell + cover) held only at the hump, pushed out by every spring: its far end's lift.
Writes out/<size>/rigidity.json.
"""
import json
import math
from pathlib import Path

import numpy as np

import params as P

E = 2500.0                 # printed PLA, MPa (conservative; layer bonds are not loaded in plate bending in-plane)
NU = 0.35
GAP = 0.5                  # the thin zones' plate to the midplate
OUT = Path(__file__).resolve().parents[1] / 'out' / P.SIZE


def shells():
    d = json.loads((OUT / 'slice' / 'process.json').read_text())
    return P.LAYER * int(d['bottom_shell_layers']), P.LAYER * int(d['top_shell_layers'])


def sandwich_D(t, infill=False):
    """D (N mm) of a printed plate t thick: solid bottom and top skins, the infill between ignored (conservative)."""
    b, tp = shells()
    b, tp = min(b, t / 2), min(tp, t / 2)
    parts = [(0.0, b), (t - tp, t)]
    A = sum(z1 - z0 for z0, z1 in parts)
    zc = sum((z1 - z0) * (z0 + z1) / 2 for z0, z1 in parts) / A
    I = sum((z1 - z0) ** 3 / 12 + (z1 - z0) * ((z0 + z1) / 2 - zc) ** 2 for z0, z1 in parts)
    return E * I / (1 - NU ** 2), I, t ** 3 / 12


def plate(a, b, D, edges, patch=10.0, h=1.0, grid=7):
    """Max deflection per newton (mm/N) of an a x b plate (x along a) under a patch load anywhere on a grid of positions.
    edges: dict x0/x1/y0/y1 -> 'C' or 'S'."""
    from scipy.sparse import lil_matrix
    from scipy.sparse.linalg import splu
    nx, ny = int(round(a / h)) + 1, int(round(b / h)) + 1
    hx, hy = a / (nx - 1), b / (ny - 1)
    hh = (hx + hy) / 2
    idx = -np.ones((nx, ny), int)
    k = 0
    for i in range(1, nx - 1):
        for j in range(1, ny - 1):
            idx[i, j] = k
            k += 1
    A = lil_matrix((k, k))
    st = [(0, 0, 20), (1, 0, -8), (-1, 0, -8), (0, 1, -8), (0, -1, -8), (1, 1, 2), (1, -1, 2), (-1, 1, 2), (-1, -1, 2),
          (2, 0, 1), (-2, 0, 1), (0, 2, 1), (0, -2, 1)]
    sgn = {'C': 1.0, 'S': -1.0}

    def ref(i, j):
        s = 1.0
        if i < 0:
            i, s = -i, s * sgn[edges['x0']]
        if i > nx - 1:
            i, s = 2 * (nx - 1) - i, s * sgn[edges['x1']]
        if j < 0:
            j, s = -j, s * sgn[edges['y0']]
        if j > ny - 1:
            j, s = 2 * (ny - 1) - j, s * sgn[edges['y1']]
        return i, j, s
    for i in range(1, nx - 1):
        for j in range(1, ny - 1):
            r = idx[i, j]
            for di, dj, c in st:
                ii, jj, s = ref(i + di, j + dj)
                if idx[ii, jj] >= 0:
                    A[r, idx[ii, jj]] += c * s
    lu = splu((A.tocsc() * (D / hh ** 4)))
    worst = (0.0, None)
    xs = np.linspace(patch / 2 + 1, a - patch / 2 - 1, grid)
    ys = np.linspace(patch / 2 + 1, b - patch / 2 - 1, grid)
    for cx in xs:
        for cy in ys:
            q = np.zeros(k)
            sel = [(i, j) for i in range(1, nx - 1) for j in range(1, ny - 1)
                   if abs(i * hx - cx) <= patch / 2 and abs(j * hy - cy) <= patch / 2]
            for i, j in sel:
                q[idx[i, j]] = 1.0 / len(sel)               # 1 N over the patch, as nodal forces
            w = lu.solve(q / (hx * hy))
            if w.max() > worst[0]:
                worst = (float(w.max()), (round(float(cx), 1), round(float(cy), 1)))
    return worst


def thin_zones():
    import shape
    import midplate as M
    x0, xi0, xi1, x1 = shape.band_x()
    rc = P.R_COVE / 2                                     # the cove's middle: where the wall's clamp starts
    D, I, I_solid = sandwich_D(P.THIN_T)
    zones = {'left': (P.OUT_X0, x0 - rc), 'right': (x1 + rc, P.OUT_X1)}
    ya, yb = P.HUMP_Y + rc, P.OUT_Y1
    out = dict(D_Nmm=round(D, 1), I_vs_solid=round(I / I_solid, 3), plate_t=P.THIN_T)
    springs = [s for s in M.spring_layout() if s[3] == 'shell']
    f_hi = M.info()['force_each_N'][1]
    for name, (xa, xb) in zones.items():
        a, b = xb - xa, yb - ya
        # x0 of the solver is the zone's outer edge on the left zone, the spine side on the right one
        e_real = dict(x0='S', x1='C', y0='C', y1='S') if name == 'left' else dict(x0='C', x1='S', y0='C', y1='S')
        w_r, at_r = plate(a, b, D, e_real)
        w_s, at_s = plate(a, b, D, dict(x0='S', x1='S', y0='S', y1='S'))
        lifts = []
        for sx, sy, ax, lands in springs:
            if not (xa - 2 <= sx <= xb + 2):
                continue
            d = (xb - sx) if name == 'left' else (sx - xa)   # from the spine's wall
            w_eff = max(1.2 * d, P.SPRING['L'])
            EI = D * w_eff
            tip = f_hi * d ** 2 * (3 * a - d) / (6 * EI)
            lifts.append(dict(spring=[round(sx, 1), round(sy, 1)], from_wall=round(d, 1), edge_lift_mm=round(tip, 3)))
        out[name] = dict(span_mm=[round(a, 1), round(b, 1)], mm_per_N=round(w_r, 5), worst_at=at_r,
                         close_gap_N=round(GAP / w_r, 1), close_gap_N_all_S=round(GAP / w_s, 1),
                         spring_force_hi_N=f_hi, edge_lift=lifts,
                         edge_lift_max_mm=max((l['edge_lift_mm'] for l in lifts), default=0.0))
    return out


def hump_bays():
    """v3: the grip (HUMP_RISE thick, its own skins) lies on the T cover's roof over each bay. Lower bound: the two
    plates slip on each other (D summed); upper bound: bonded into one plate (the screws and the grip's flat seat on the
    roof sit between the two). The v2 roof alone is kept for comparison."""
    import shape
    x0, _, _, x1 = shape.band_x()
    t = P.LID_FLOOR_IN - P.Z_BACK
    D, _, _ = sandwich_D(t)
    Dg, _, _ = sandwich_D(P.HUMP_RISE)
    Db, _, _ = sandwich_D(t + P.HUMP_RISE)
    a = (P.HUMP_Y - P.WALL_T) - (P.OUT_Y0 + P.CHIN_WALL_T)
    b = x0 - (P.OUT_X0 + P.END_WALL_T)
    out = dict(span_mm=[round(a, 1), round(b, 1)], cover_t=round(t, 2), grip_t=P.HUMP_RISE)
    for name, d in (('v2_cover_only', D), ('v3_slipping', D + Dg), ('v3_bonded', Db)):
        w_s, _ = plate(a, b, d, dict(x0='S', x1='S', y0='S', y1='S'))
        w_c, _ = plate(a, b, d, dict(x0='C', x1='C', y0='C', y1='C'))
        out[name] = dict(D_Nmm=round(d, 1), mm_per_N_S=round(w_s, 5), mm_per_N_C=round(w_c, 5),
                         at_20N_mm=[round(20 * w_c, 4), round(20 * w_s, 4)])
    return out


def _sec_I(polys, axis):
    """(area, I about the centroid's axis) of shapely polygons in the plane (u, z): axis 'z' bends about u (I = int z^2)."""
    A = sum(p.area for p in polys)
    zc = sum(p.area * p.centroid.y for p in polys) / A
    I = 0.0
    for p in polys:
        for ring, s in [(p.exterior, 1)] + [(r, -1) for r in p.interiors]:
            c = np.array(ring.coords)
            u, z = c[:, 0], c[:, 1] - zc
            cr = u[:-1] * z[1:] - u[1:] * z[:-1]
            I += s * abs(np.sum(cr * (z[:-1] ** 2 + z[:-1] * z[1:] + z[1:] ** 2)) / 12)
    return A, I


def section(cut_axis, at, names=('tub', 'back', 'cover', 'grip')):
    """EI (N mm^2) of the case cut by the plane cut_axis = at, bending about the in-plane horizontal axis."""
    import trimesh
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    stl = OUT / 'stl'
    normal = [0, 1, 0] if cut_axis == 'y' else [1, 0, 0]
    origin = [0, at, 0] if cut_axis == 'y' else [at, 0, 0]
    per = {}
    for n in names:
        m = trimesh.load(str(stl / f'{n}.stl'))
        s = m.section(plane_origin=origin, plane_normal=normal)
        if s is None:
            continue
        polys = []
        for ent in s.discrete:
            q = ent[:, [0 if cut_axis == 'y' else 1, 2]]
            if len(q) >= 4:
                pg = Polygon(q).buffer(0)
                if pg.area > 1e-3:
                    polys.append(pg)
        # rings nest (outer walls round hollows): union by even-odd
        u = None
        for pg in sorted(polys, key=lambda g: -g.area):
            u = pg if u is None else u.symmetric_difference(pg)
        per[n] = list(getattr(u, 'geoms', [u]))
    sep = sum(_sec_I(v, 'z')[1] for v in per.values())
    allp = unary_union([g for v in per.values() for g in v])
    bonded = _sec_I(list(getattr(allp, 'geoms', [allp])), 'z')[1]
    return dict(cut=f'{cut_axis}={round(at, 1)}', EI_bonded_Nmm2=round(E * bonded), EI_parts_Nmm2=round(E * sep),
                I_parts={n: round(_sec_I(v, 'z')[1], 1) for n, v in per.items()})


def far_end_lift(cut_y=52.0):
    """The back (shell + T cover) is held to the tub only at the hump, by the screws through the grip, and every midplate
    spring pushes it outward: the shell springs on its plates, the board springs through the board onto the cover's
    posts. Nothing but its own bending holds its far end down. A cantilever from the hump's wall (y = HUMP_Y) to the far
    end, EI from the built back + cover cut at y = cut_y (clear of the USB notch and the key pockets): bonded (the latch
    arms tie the cover to the walls) and slipping (the lower bound). Every spring starts at its highest preload and
    relaxes as the back lifts at it: (I + k C) w = k C d0, C the cantilever's influence matrix."""
    import midplate as M
    inf = M.info()
    k, d0 = inf['k_N_per_mm'], inf['deflection_mm'][2]
    y_root = P.HUMP_Y
    L = P.OUT_Y1 - y_root
    a = np.array([s[1] - y_root for s in M.spring_layout() if s[1] > y_root])
    sec = section('y', cut_y, names=('back', 'cover'))

    def infl(x, b, EI):
        lo, hi = np.minimum(x, b), np.maximum(x, b)
        return lo * lo * (3 * hi - lo) / (6 * EI)
    out = dict(span_mm=round(L, 1), cut_y=cut_y, springs=int(len(a)), k_N_per_mm=k, preload_mm=d0,
               force_start_N=round(k * d0, 3))
    for name, EI in (('bonded', sec['EI_bonded_Nmm2']), ('slipping', sec['EI_parts_Nmm2'])):
        C = infl(a[:, None], a[None, :], EI)
        w = np.linalg.solve(np.eye(len(a)) + k * C, k * C @ np.full(len(a), d0))
        f = k * (d0 - w)
        rigid = float(sum(k * d0 * infl(L, b, EI) for b in a))
        out[name] = dict(EI_Nmm2=round(EI), far_end_mm=round(float(infl(L, a, EI) @ f), 3),
                         far_end_no_relax_mm=round(rigid, 3), spring_force_min_N=round(float(f.min()), 3))
    return out


def run():
    import shape
    x0, _, _, x1 = shape.band_x()
    r = dict(size=P.SIZE, E_MPa=E, gap_mm=GAP, thin_zones=thin_zones(), hump_bays=hump_bays(),
             section_across=section('y', (P.HUMP_Y + P.OUT_Y1) / 2), section_along=section('x', (x0 + x1) / 2),
             far_end_lift=far_end_lift())
    (OUT / 'rigidity.json').write_text(json.dumps(r, indent=1))
    return r


if __name__ == '__main__':
    print(json.dumps(run(), indent=1))
