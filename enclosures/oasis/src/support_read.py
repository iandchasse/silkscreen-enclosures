"""Pass 2 (printability, no supports): what every bead stands on, read from the G-code.

Per layer, the layer below's beads are rasterised at their widths (RES) and its distance transform taken; each new bead
is sampled every STEP along its centre line, and d = how far the sample is from any material below (0 over a bead; a 45
degree overhang gives 0, 70 degrees 0.34, 80 degrees 0.92). A sample is over air when d > FLOAT for walls, solid infill
and gap fill, or d > UNSUP for Orca's 'Bridge' / 'Internal Bridge' beads. Along each bead's polyline the runs over air
are then judged as the printer sees them:

  short      a run up to ANCHOR_RUN long: an overhang the bead's own layer carries. Passes.
  bridged    a run whose both ends rest on material: on its own polyline's supported samples, or touching (within a
             bead's width) supported material laid in the same layer, or a run already found bridged (so the infill
             between two bridged perimeters counts). It must be at most BRIDGE_MAX long. Passes.
  FAIL       anything else: an unanchored cantilever, a floating island (a closed loop wholly over air), or a bridge
             longer than BRIDGE_MAX.
Wall samples between STEEP and FLOAT are counted (Orca's overhang walls), not graded. Sparse infill crosses the lines
below by design and is not graded; skirt, brim, raft and support are not graded but count as material below (the cranks
print on a raft).

`python support_read.py <gcode> [...]` prints each summary; `--demo <out/size>` is the check's proof (see demo()).
"""
import json
import sys
from pathlib import Path

import numpy as np

RES = 0.05
STEP = 0.1
FLOAT = 1.0
STEEP = 0.45
BRIDGE_MAX = 25.0                     # the midplate's 22 mm spring strips (21.5 bridged; the 4.26's are 14): their ridge's
                                      # contact height is its top layer's z, so a sagging first layer leaves the preload
ANCHOR_RUN = 1.0                      # an air run this long touching a bridge's end = unanchored
UNSUP = 0.25                          # a bridge sample this far off the material below is over air (half a bead)
BRIDGE = ('Bridge', 'Internal Bridge')
WALL = ('Outer wall', 'Inner wall', 'Overhang wall')
SOLID = ('Top surface', 'Bottom surface', 'Internal solid infill', 'Solid infill', 'Gap infill')


def _layers(g):
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from slice import layers
    return layers(g)


def _raster(segs, x0, y0, W, H):
    from PIL import Image, ImageDraw
    im = Image.new('1', (W, H), 0)
    dr = ImageDraw.Draw(im)
    for s in segs:
        a = ((s[0] - x0) / RES, (s[1] - y0) / RES)
        b = ((s[2] - x0) / RES, (s[3] - y0) / RES)
        w = max(1, int(round(s[5] / RES)))
        dr.line([a, b], fill=1, width=w)
        r = w / 2
        for p in (a, b):
            dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=1)
    return np.array(im, dtype=bool)


def _samples(segs):
    """(points (n, 2), segment index (n,), arc position along the segment (n,))."""
    pts, idx, pos = [], [], []
    for i, s in enumerate(segs):
        L = float(np.hypot(s[2] - s[0], s[3] - s[1]))
        n = max(2, int(np.ceil(L / STEP)) + 1)
        t = np.linspace(0, 1, n)
        pts.append(np.column_stack([s[0] + (s[2] - s[0]) * t, s[1] + (s[3] - s[1]) * t]))
        idx.append(np.full(n, i))
        pos.append(t * L)
    if not pts:
        return np.zeros((0, 2)), np.zeros(0, int), np.zeros(0)
    return np.vstack(pts), np.concatenate(idx), np.concatenate(pos)


def _polylines(segs):
    """Consecutive segments that join end to start, as lists of segment indices."""
    out, cur = [], []
    for i, s in enumerate(segs):
        if cur and np.hypot(s[0] - segs[cur[-1]][2], s[1] - segs[cur[-1]][3]) < 1e-3:
            cur.append(i)
        else:
            if cur:
                out.append(cur)
            cur = [i]
    if cur:
        out.append(cur)
    return out


def _runs(air, s_pos, closed):
    """[(a, b, length, end_a, end_b)]: the air runs along one polyline's samples; end_* True where the run reaches the
    polyline's own end (an open polyline's start or finish; a closed loop wholly in air has both)."""
    n = len(air)
    if closed and air.all():
        return [(0, n - 1, float(s_pos[-1] - s_pos[0]), True, True)]
    order = np.arange(n)
    if closed:
        k0 = int(np.argmin(air))                       # start the loop on a supported sample
        order = np.concatenate([np.arange(k0, n), np.arange(0, k0)])
    a_ = air[order]
    out, k = [], 0
    L_tot = float(s_pos[-1] - s_pos[0])
    while k < n:
        if a_[k]:
            j = k
            while j + 1 < n and a_[j + 1]:
                j += 1
            i0, i1 = order[k], order[j]
            L = float(s_pos[i1] - s_pos[i0]) if i1 >= i0 else float(L_tot - s_pos[i0] + s_pos[i1])
            out.append((int(i0), int(i1), L, (not closed) and k == 0, (not closed) and j == n - 1))
            k = j + 1
        else:
            k += 1
    return out


def read(g, to_cad=None):
    """The summary for one G-code. to_cad(bx, by, bz) -> board-frame (x, y, z), for the report's locations."""
    from scipy.ndimage import distance_transform_edt
    from PIL import Image, ImageDraw
    lay = _layers(g)
    zs = sorted(lay)
    allx = [v for z in zs for s in lay[z] for v in (s[0], s[2])]
    ally = [v for z in zs for s in lay[z] for v in (s[1], s[3])]
    x0, y0 = min(allx) - 2, min(ally) - 2
    W, H = int((max(allx) + 2 - x0) / RES) + 1, int((max(ally) + 2 - y0) / RES) + 1
    px = lambda p: (np.clip(((p[:, 0] - x0) / RES).astype(int), 0, W - 1), np.clip(((p[:, 1] - y0) / RES).astype(int), 0, H - 1))
    fails, steep, worst, spans = [], 0, {}, []
    below = _raster(lay[zs[0]], x0, y0, W, H)
    for zi in range(1, len(zs)):
        z = zs[zi]
        segs = lay[z]
        graded = [s for s in segs if s[4] in WALL + SOLID + BRIDGE]
        if not graded:
            below = _raster(segs, x0, y0, W, H)
            continue
        D = distance_transform_edt(~below) * RES
        polys = []
        for poly in _polylines(graded):
            ps = [graded[k] for k in poly]
            p, ii, pos = _samples(ps)
            seglen = np.array([np.hypot(s[2] - s[0], s[3] - s[1]) for s in ps])
            s_pos = np.concatenate([[0], np.cumsum(seglen)])[ii] + pos
            c, r = px(p)
            d = D[r, c]
            role = ps[0][4]
            worst[role] = max(worst.get(role, 0.0), float(d.max()))
            if role in WALL:
                steep += int(((d > STEEP) & (d <= FLOAT)).sum())
            air = d > (UNSUP if role in BRIDGE else FLOAT)
            closed = len(ps) > 1 and np.hypot(ps[0][0] - ps[-1][2], ps[0][1] - ps[-1][3]) < 1e-3
            polys.append(dict(p=p, d=d, air=air, w=ps[0][5], role=role, runs=_runs(air, s_pos, closed) if air.any() else []))
        if not any(q['runs'] for q in polys):
            below = _raster(segs, x0, y0, W, H)
            continue
        # anchors in this layer: every supported stretch, then every run found anchored (a bridge holds what touches it)
        im = Image.new('1', (W, H), 0)
        dr = ImageDraw.Draw(im)

        def stamp(q, i0, i1):
            pts = [tuple(v) for v in ((q['p'][i0:i1 + 1] - [x0, y0]) / RES)]
            if len(pts) == 1:
                pts = pts * 2
            dr.line(pts, fill=1, width=max(1, int(round(q['w'] / RES))), joint='curve')

        for q in polys:
            sup = ~q['air']
            k, n = 0, len(sup)
            while k < n:
                if sup[k]:
                    j = k
                    while j + 1 < n and sup[j + 1]:
                        j += 1
                    stamp(q, k, j)
                    k = j + 1
                else:
                    k += 1
        pending = [(q, run) for q in polys for run in q['runs']]
        for _ in range(4):
            A = distance_transform_edt(~np.array(im, dtype=bool)) * RES
            nxt, changed = [], False
            for q, (a, b, L, ea, eb) in pending:
                if L <= ANCHOR_RUN:
                    continue
                ends = []
                for i, own in ((a, ea), (b, eb)):
                    if not own:
                        ends.append(True)
                    else:
                        c, r = px(q['p'][i:i + 1])
                        ends.append(bool(A[r[0], c[0]] <= q['w']))
                if all(ends) and L <= BRIDGE_MAX:
                    m = (a + b) // 2 if b >= a else a
                    spans.append((L, float(q['p'][m][0]), float(q['p'][m][1]), z, q['role']))
                    i0, i1 = (a, b) if b >= a else (b, a)
                    stamp(q, i0, i1)
                    changed = True
                else:
                    nxt.append((q, (a, b, L, ea, eb)))
            pending = nxt
            if not changed:
                break
        for q, (a, b, L, ea, eb) in pending:
            if L <= ANCHOR_RUN:
                continue
            m = (a + b) // 2 if b >= a else a
            mx, my = q['p'][m]
            fails.append(dict(bed=[round(float(mx), 2), round(float(my), 2), z], role=q['role'], run=round(L, 2),
                              d_max=round(float(q['d'][min(a, b):max(a, b) + 1].max()), 2),
                              why='too long' if L > BRIDGE_MAX and not (ea or eb) else 'unanchored',
                              cad=[round(v, 2) for v in to_cad(mx, my, z)] if to_cad else None))
        below = _raster(segs, x0, y0, W, H)
    fails.sort(key=lambda f: -f['run'])
    spans.sort(key=lambda s: -s[0])
    longest = [dict(span=round(L, 2), bed=[round(mx, 2), round(my, 2), z], role=role,
                    cad=[round(v, 2) for v in to_cad(mx, my, z)] if to_cad else None) for L, mx, my, z, role in spans[:3]]
    out = dict(layers=len(zs), fails=len(fails), worst=fails[:10], bridged_spans=len(spans),
               bridged_span_max=round(spans[0][0], 2) if spans else 0.0, longest_bridges=longest, steep_wall_samples=steep,
               worst_d_by_role={k: round(v, 2) for k, v in sorted(worst.items())},
               limits=dict(float=FLOAT, unsup_bridge=UNSUP, anchor_run=ANCHOR_RUN, bridge_max=BRIDGE_MAX))
    out['ok'] = not fails
    return out


def demo(size_out):
    """The check's own proof: the back shell sliced in the pose v2 rejected (outside face down, as the old lid printed:
    the thin zones' plates then hang 5 mm over the bed off the spine's walls) must FAIL; the inverted pose PASSes (its
    G-code is the real slice)."""
    import trimesh
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import slice as S
    size_out = Path(size_out).resolve()
    dest = size_out / 'slice_demo'
    dest.mkdir(parents=True, exist_ok=True)
    m = trimesh.load(str(size_out / 'stl' / 'back.stl'))
    m.apply_translation(-m.bounds[0])
    stl = dest / 'back-outside-down.stl'
    m.export(str(stl))
    info, g = S.slice_one(stl, S.presets(dest), dest / 'back-outside-down')
    wrong = read(g) if g else dict(ok=False, error=info)
    right = read(next((size_out / 'slice' / 'back').glob('*.gcode')))
    return dict(wrong_pose=dict(slice=info, **{k: wrong[k] for k in wrong if k != 'worst'}, worst=wrong.get('worst', [])[:4]),
                inverted_pose_ok=right['ok'], shown_both_ways=bool(g) and wrong.get('fails', 0) > 0 and right['ok'])


if __name__ == '__main__':
    if sys.argv[1:2] == ['--demo']:
        print(json.dumps(demo(sys.argv[2]), indent=1))
    else:
        for a in sys.argv[1:]:
            print(a, json.dumps(read(a), indent=1))
