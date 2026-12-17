"""Slice every printed part of one size with the OrcaSlicer CLI on Ian's CC2 presets and read the G-code back.

Presets (as enclosures/case-426/src/slice_check.py): Elegoo Centauri Carbon 2 0.4 nozzle, 0.20mm Standard @Elegoo CC2,
Elegoo PLA @ECC2, no brim. v4: the key caps print with elephant-foot compensation 0 (their tines and barbs are the
fit); the inlay bodies (print/*-inlay-*.stl) are not parts (the two-colour projects add them to their part).

Read-backs (each against the CAD; heights from the bed):
  slits       the four key slits stay open through every skin layer (no line crosses the slit's centre line)
  hinge       how many layers the key's thinned root keeps (HINGE['t'] / 0.2)
  rods        v4: each rod's end (its last layer) and its nose's face as laid (the bead's edge on the layer through the
              nose's middle: what the rest gap changes by); v6: each cap's plain socket open through its depth and its
              section as laid; the far pillars' ends; round 3: each socket's centre, the plate's edge past the slit and
              the end of the tab's rigid part (the room a reversible cap has)
  rim         the tub's rim (the back shell sits on it)
  back        the back shell's walls' top (the T cover sits on it), its thin plates' top; v6: the side keys' notch floors
              and their ledges' tops (the keys' case stops) as laid
  grip        its top (HUMP_RISE) and each screw's seat (v6: the board screws' at H3 / H4 too)
  cover       its board posts' tops as laid; v4: the far screws' seats (the stepped bridge) and bosses' ends, and the
              logo's recess open in the first two layers and closed by the third; v6: each side key's flexure (its two
              layers), its slits open, its nose's face as laid; the USB bezel's hole as laid
  keycaps     v4: the icon's recess open (two layers); v6: the post across its crush ribs as laid; round 3: the cap's
              reach from its post toward each end
  slidecover  round 5, the easel: its back prints free of its base at the fold, its stop (the strips' ends) and its click
              (the laps' gap, the bump, the window) as laid; round 6: the catch (the bump's reach and ride, the window's
              catch edge, the strips' slits open) and the flat stop (each tongue's gap to the back's shelf) as laid;
              the tub (round 5): its crush ribs past the groove's side
  midplate    the spring strips laid as bridges and whole
  support     every part: support_read (what every bead stands on; no cantilever, island or overlong bridge)
  as_printed  the T cover's home (the rim's and the walls' errors as laid), its posts against the board, and the thread
              each screw forms with its head on its seat as laid (the grip's five, v4: the cover's two far ones); v6: the
              board screws' tips against the tub's locating bores, the key caps' rib interference in their sockets (round
              3: and either way round, each cap's reach against the tub's room for it), and the
              USB plug against the bezel's hole at both J1 heights (USB_FIT_MIN a flat; the hole's top in print, laid over
              air, USB_FIT_MIN + USB_ROOF_ALLOW)
The bed offset is the G-code header's extruder offset, checked by a fit of the first layer (_bed_offset); every edge is
found by a walk, then bisected to 0.0001 (_first_cover, _edge_x).
Writes out/<size>/slice/<part>/plate_1.gcode and out/<size>/slice.json (with each sliced mesh's volume, stl_volume_mm3,
for slidecover.stand's grams). `--readback-only` re-reads the G-code.
"""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

import params as P

ORCA = Path(r'C:\Program Files\OrcaSlicer\orca-slicer.exe')
PROFILES = Path(r'C:\Program Files\OrcaSlicer\resources\profiles')
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / P.SIZE
PRESETS = {'machine': 'Elegoo Centauri Carbon 2 0.4 nozzle', 'process': '0.20mm Standard @Elegoo CC2 0.4 nozzle',
           'filament': 'Elegoo PLA @ECC2'}
NO_BRIM = {'brim_type': 'no_brim', 'brim_width': '0'}
SMALL = {'elefant_foot_compensation': '0'}
KICK_LAID_GAP_MIN = 0.05                   # v5: the slide cover's prop against the cover, between laid bead edges (print in place);
#                                            round 5: the easel's back against its base
KICK_STOP_WINDOW = (-4.0, 6.0)             # v5 round 3: the prop's stop as laid, degrees off its CAD angle (alpha)
EASEL_STOP_WINDOW = (-1.5, 1.0)            # round 5: the easel's stop as laid (the back's plate on the strip's end), off the fold
EASEL_RIDE = (0.7, 1.1)                    # round 6: the catch's ride as laid (the bump's reach less the laps' gap; CAD 0.9)
EASEL_CATCH_EDGE = (-0.10, 0.12)           # round 6: the window's catch edge as laid, + into the window (its clearance is 0.15)
STRIP_SLIT_MIN = 0.20                      # round 6: the slit freeing each catch strip, bead to bead as laid (CAD 0.4)
FLAT_GAP_MIN = 0.35                        # round 6: each flat-stop tongue's top layer to the back's shelf's first (CAD 0.4)
RIB_LAID_MIN = 0.05                        # round 5: each crush rib on the tub's tongue past the groove's outer side as laid
#                                            (CAD 0.12); round 4's tongue stands 0.15 short of it
CAP_RIB_FIT = (0.05, 0.20)                 # v6: the key caps' crush ribs into their sockets as laid, mm a side (round 7: 0.05;
#                                            round 6's ribs laid 0.04 into Ian's sockets)
CAP_RIB_Z = 1.0                            # round 7: where the ribs and the socket are read, under the tab's face (the ribs bite
#                                            from the socket's 0.3 mouth to 1.75)
FAR_MEET = (-0.10, 0.15)                   # round 7: the T cover's far bosses' ends past the pillars' ends as laid, the cover home
CAP_RIGID_CLR = 0.15                       # v6 round 3: a cap's reach (either way round) short of the tab's rigid part's end, as laid
SLIT_LAID_MIN = 0.50                       # v6 round 4: each chin key's slit, wall to wall as laid on every skin layer above the
#                                            first. Ian's round-3 tub laid 0.50 and its keys caught (a seam in every slit on
#                                            every layer): round 4 widened it to 0.8 (0.75 laid). Round 7 (Ian: it is the rod
#                                            on the switches, not the tabs on the walls; "buff out the area of the tabs"): 0.6
#                                            slits, 0.50 laid (round 3's, whose walls Ian now clears)
LS_LED_GAP_MIN = 0.05                      # the light strip's front plate (tub-ls): each notch's edges as laid, short of its LEDs
#                                            at their worst placement (CAD: 0.1 at their backs, 0.2 past their ends)
LS_SHARED = ('rim_top_layer', 'slit_width_laid', 'hinge_layers', 'rods', 'sockets', 'far_pillar_end_layer',
             'board_screw_bores', 'seam_ribs')     # tub-ls: the tub's read-back rows that must come out as the tub's


def _index():
    idx = {}
    for kind in ('machine', 'process', 'filament'):
        for f in PROFILES.rglob(f'{kind}/**/*.json'):
            try:
                d = json.loads(f.read_text(encoding='utf-8'))
            except Exception:
                continue
            if 'name' in d:
                idx.setdefault((kind, d['name']), f)
    return idx


def _flatten(kind, name, idx):
    d = json.loads(idx[(kind, name)].read_text(encoding='utf-8'))
    parent = d.get('inherits')
    base = _flatten(kind, parent, idx) if parent and (kind, parent) in idx else {}
    base.update({k: v for k, v in d.items() if k != 'inherits'})
    return base


def presets(dest):
    idx = _index()
    out = {}
    for kind, name in PRESETS.items():
        d = _flatten(kind, name, idx)
        d['name'] = name
        d.pop('instantiation', None)
        if kind == 'process':
            d.update(NO_BRIM)
            q = dest / 'process-small.json'
            q.write_text(json.dumps({**d, **SMALL}, indent=1))
            out['process-small'] = q
        p = dest / f'{kind}.json'
        p.write_text(json.dumps(d, indent=1))
        out[kind] = p
    return out


def slice_one(stl, pre, dest):
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob('*.gcode'):
        old.unlink()
    proc = pre['process-small'] if stl.stem.startswith('keycap-') else pre['process']
    cmd = [str(ORCA), '--orient', '0', '--arrange', '0', '--slice', '0', '--load-settings', f"{pre['machine']};{proc}",
           '--load-filaments', str(pre['filament']), '--outputdir', str(dest), str(stl)]
    # the CLI writes its log (00000.log) into the working directory: keep it in out/
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, cwd=dest)
    g = next(dest.glob('*.gcode'), None)
    import trimesh
    # the volume of the mesh sliced: slidecover.stand() takes these grams only while the part's STL still has it (v6
    # verifier, B2: it had weighed a slide cover sliced before a change)
    info = {'exit': r.returncode, 'stl_volume_mm3': round(float(abs(trimesh.load(str(stl)).volume)), 1)}
    if g:
        head = g.read_text(errors='ignore')
        for key, pat in {'time': r'estimated printing time \(normal mode\) = (.+)', 'grams': r'total filament used \[g\] = ([\d.]+)',
                         'layers': r'total layers count = (\d+)'}.items():
            m = re.search(pat, head)
            info[key] = m.group(1).strip() if m else None
        info['gcode'] = str(g.relative_to(ROOT))
    else:
        info['stderr'] = r.stderr[-2000:] + r.stdout[-2000:]
    return info, g


def layers(gcode):
    """{z: [(x0, y0, x1, y1, role, width), ...]} of the extrusion moves (relative E, as Orca writes for this machine)."""
    out = {}
    z, role, w, x, y = 0.0, None, 0.42, 0.0, 0.0
    rel = True
    for line in Path(gcode).read_text(errors='ignore').splitlines():
        if line.startswith(';Z:'):
            z = round(float(line[3:]), 3)
        elif line.startswith(';TYPE:'):
            role = line[6:].strip()
        elif line.startswith(';WIDTH:'):
            w = float(line[7:])
        elif line.startswith('M82'):
            rel = False
        elif line.startswith(('G1 ', 'G0 ')):
            v = {}
            for q in line.split(';')[0].split()[1:]:
                if q[0] in 'XYE' and len(q) > 1:
                    try:
                        v[q[0]] = float(q[1:])
                    except ValueError:
                        pass
            nx, ny = v.get('X', x), v.get('Y', y)
            if line.startswith('G1') and v.get('E', 0) > 0 and (nx, ny) != (x, y) and role not in (None, 'Custom'):
                out.setdefault(z, []).append((x, y, nx, ny, role, w))
            x, y = nx, ny
    return out


def _seg_dist(px, py, segs):
    """Min distance from (px, py) to the segments' centre lines (numpy)."""
    if not segs:
        return 1e9
    a = np.array([(s[0], s[1]) for s in segs])
    b = np.array([(s[2], s[3]) for s in segs])
    d = b - a
    L2 = (d ** 2).sum(1)
    L2[L2 == 0] = 1e-12
    t = np.clip(((px - a[:, 0]) * d[:, 0] + (py - a[:, 1]) * d[:, 1]) / L2, 0, 1)
    q = a + d * t[:, None]
    return float(np.sqrt(((q - [px, py]) ** 2).sum(1)).min())


def _fit_xy(lay, cad_pts_bed):
    """The first layer's extrusion bounds (x0, y0, x1, y1) on the bed (_bed_offset sets them against the part's own first
    layer)."""
    z0 = min(lay)
    xs = [v for s in lay[z0] for v in (s[0], s[2])]
    ys = [v for s in lay[z0] for v in (s[1], s[3])]
    return min(xs), min(ys), max(xs), max(ys)


def _footprint(name, z=None):
    """The print STL's filled section at height z (default: the first layer's mid-plane), as shapely polygons in the print
    frame (each closed loop's even-odd XOR: a loop in a loop is a hole)."""
    import trimesh
    m = trimesh.load(str(OUT / 'print' / f'{name}.stl'))
    sec = m.section(plane_origin=[0, 0, P.LAYER / 2 if z is None else z], plane_normal=[0, 0, 1])
    if sec is None:
        return None
    flat, _ = sec.to_2D(to_2D=np.eye(4), check=False)
    xor = None
    for q in flat.polygons_closed:
        if q is None:
            continue
        q = q if q.is_valid else q.buffer(0)
        xor = q if xor is None else xor.symmetric_difference(q)
    return xor


def _header_offset(g):
    """(dx, dy) from the G-code's own header: the machine's extruder_offset (the CC2's 0x1.5) shifts every move by its
    negative. None if the header has none."""
    if g is None:
        return None
    with open(g, errors='ignore') as fh:
        for line in fh:
            if line.startswith('; extruder_offset = '):
                try:
                    ox, oy = (float(v) for v in line.split('=', 1)[1].strip().split(',')[0].split('x'))
                except ValueError:
                    return None
                return -ox, -oy
    return None


def _bed_offset(lay, name, info=None, g=None):
    """(dx, dy): a print-frame xy maps to the bed by adding them. The per-part slices keep the STL's place, so it is the
    G-code header's extruder offset (_header_offset: (0, -1.5) on the CC2) unless the print STL moved after it was
    sliced. The fit below checks that: within 0.02 of the header it takes the header's (exact; v6 verifier B3: the T
    cover's fit came out 0.002 off, which moved its USB hole's edges as laid by as much), else the fit (and says so).
    The fit, on the first layer: every outer-wall bead lies one
    distance c (half a line plus the elephant-foot compensation) inside the print STL's footprint at that layer's
    mid-plane, so (dx, dy, c) are fitted by least squares over points every 0.5 mm along those beads, the points more than
    0.06 off the median left out (a spot the slicer lays differently, such as a far end laid with no elephant-foot
    compensation). It starts from the box centres. Not the whole part's box: a side key's nub is not on its first layer,
    and centring on the whole box put the side keys' scans 0.24 to 0.46 off in x (the v4 verifier). info (a dict) gets
    the fit's numbers."""
    dx, dy = _bed_offset_fit(lay, name, info)
    hd = _header_offset(g)
    if info is not None:
        info.update(fit=[round(dx, 4), round(dy, 4)], header=None if hd is None else [round(hd[0], 4), round(hd[1], 4)])
    if hd is not None and abs(dx - hd[0]) <= 0.02 and abs(dy - hd[1]) <= 0.02:
        if info is not None:
            info['used'] = 'header'
        return hd
    if info is not None:
        info['used'] = 'fit' if hd is None else 'fit (the print STL moved after it was sliced?)'
    return dx, dy


def _bed_offset_fit(lay, name, info=None):
    """The least-squares fit of _bed_offset."""
    import shapely
    ex0, ey0, ex1, ey1 = _fit_xy(lay, None)
    fp = _footprint(name)
    if fp is None or fp.is_empty:
        import trimesh
        b = trimesh.load(str(OUT / 'print' / f'{name}.stl')).bounds
        return (ex0 + ex1) / 2 - (b[0][0] + b[1][0]) / 2, (ey0 + ey1) / 2 - (b[0][1] + b[1][1]) / 2
    fx0, fy0, fx1, fy1 = fp.bounds
    dx, dy = (ex0 + ex1) / 2 - (fx0 + fx1) / 2, (ey0 + ey1) / 2 - (fy0 + fy1) / 2
    pts = []
    for s in lay[min(lay)]:
        if s[4] != 'Outer wall':
            continue
        n = max(int(math.hypot(s[2] - s[0], s[3] - s[1]) / 0.5), 1)
        pts += [(s[0] + (s[2] - s[0]) * (i + 0.5) / n, s[1] + (s[3] - s[1]) * (i + 0.5) / n) for i in range(n)]
    if len(pts) < 20:
        return dx, dy
    pts = np.array(pts)
    edge = fp.boundary
    keep = np.ones(len(pts), bool)
    c = 0.0
    for _ in range(6):
        q = pts - [dx, dy]
        ln = shapely.shortest_line(edge, shapely.points(q))         # from the outline to each point
        a = shapely.get_coordinates(ln).reshape(-1, 2, 2)
        v = a[:, 1] - a[:, 0]
        d = np.hypot(v[:, 0], v[:, 1])
        nrm = v / np.maximum(d, 1e-9)[:, None]                         # unit, outline -> point (inward)
        r = d - np.median(d[keep])
        keep = np.abs(r) <= 0.06
        # d(dx, dy) moves the points by -(dx, dy) in the print frame: d_i - n_i . delta = c
        A = np.column_stack([-nrm[keep, 0], -nrm[keep, 1], -np.ones(keep.sum())])
        sol = np.linalg.lstsq(A, -d[keep], rcond=None)[0]
        dx, dy, c = dx + sol[0], dy + sol[1], sol[2]
    if info is not None:
        q = pts - [dx, dy]
        d = shapely.distance(edge, shapely.points(q))
        info.update(points=len(pts), kept=int(keep.sum()), c=round(float(c), 3),
                    rms=round(float(np.sqrt(np.mean((d[keep] - c) ** 2))), 4),
                    box_centres=[round(((ex0 + ex1) - (fx0 + fx1)) / 2, 3), round(((ey0 + ey1) - (fy0 + fy1)) / 2, 3)])
    return dx, dy


def _print_xy(name):
    """board-frame (x, y, z) -> the part's print STL frame (build.print_pose), as a function."""
    import trimesh
    import build
    import tub as T, lid as L, midplate as M
    stl = OUT / 'stl' / f'{name}.stl'
    m = trimesh.load(str(stl))
    b0 = m.bounds
    if name in ('tub', 'tub-ls', 'midplate', 'back', 'grip', 'slidecover') or name.startswith('keycap-'):   # turned over about X
        def f(x, y, z):
            return x - b0[0][0], (-y) - (-b0[1][1]), (-z) - (-b0[1][2])
    else:
        def f(x, y, z):
            return x - b0[0][0], y - b0[0][1], z - b0[0][2]
    return f


def _first_cover(segs, p0, p1, step=0.005, tol=1e-4):
    """Walking from p0 toward p1 (bed XY): how far until a laid bead covers the point (its edge), or None. Walked in
    `step`, then bisected to `tol` (v6 verifier: the walk alone put an edge up to a step past it)."""
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(dx, dy)
    near = [s for s in segs if min(s[0], s[2]) - 1 <= max(p0[0], p1[0]) and max(s[0], s[2]) + 1 >= min(p0[0], p1[0])
            and min(s[1], s[3]) - 1 <= max(p0[1], p1[1]) and max(s[1], s[3]) + 1 >= min(p0[1], p1[1])]
    if not near:
        return None

    def covered(d):
        t = d / L
        x, y = p0[0] + dx * t, p0[1] + dy * t
        return min(_seg_dist(x, y, [s]) - s[5] / 2 for s in near) <= 0

    for i in range(int(L / step) + 1):
        if covered(i * step):
            return 0.0 if i == 0 else _bisect_edge(covered, (i - 1) * step, i * step, tol)
    return None


def _bisect_edge(covered, lo, hi, tol):
    """The least d in (lo, hi] that covered(d) holds for (it does at hi, not at lo), to tol."""
    while hi - lo > tol:
        mid = (lo + hi) / 2
        if covered(mid):
            hi = mid
        else:
            lo = mid
    return hi


def _covered(segs, pts_bed):
    """The fraction of bed points (x, y) a laid bead covers."""
    if not pts_bed:
        return 0.0
    n = 0
    for x, y in pts_bed:
        near = _near(segs, x, y, 0.6)
        if near and min(_seg_dist(x, y, [s]) - s[5] / 2 for s in near) <= 0:
            n += 1
    return n / len(pts_bed)


def _layer_at(zs, z_print):
    """The layer whose middle is nearest a print height (G-code z is the layer's top)."""
    return min(zs, key=lambda q: abs(q - P.LAYER / 2 - z_print))


def slit_widths(lay, zs, bed, gap=None, grow=None):
    """v6 round 4: each chin key's slit wall to wall as laid, on the skin's layers: from points on its centre line (both
    sides, n_side along each, and across the free end's straight part), the first bead's edge each way, summed. `bed`
    maps board (x, y) to the G-code's bed (x, y, ...); `gap` is the slit the centre line is drawn for and `grow` the tab's
    growth past Ian's outline (round 7: KEY_SLIT and KEY_TAB_GROW; Ian's round 3: 0.5 and 0; round 4-6: 0.8 and 0).
    Returns {key: dict(first=least on the first layer, above=least on the rest, n=points read)}."""
    gap = P.KEY_SLIT if gap is None else gap
    grow = P.KEY_TAB_GROW if grow is None else grow
    hw = P.KEY_HALF + grow + gap / 2
    yc = P.KEY_FREE - grow - gap / 2
    out = {}
    for x in P.KEY_X:
        cuts = []
        for t in np.linspace(P.KEY_FREE + P.KEY_R, P.KEY_HINGE - 0.3, 12):
            for sgn in (-1, 1):
                cuts.append(((x + sgn * hw, t), (-sgn, 0.0)))
        for u in np.linspace(x - P.KEY_HALF + P.KEY_R, x + P.KEY_HALF - P.KEY_R, 5):
            cuts.append(((u, yc), (0.0, 1.0)))
        first, above, n = None, None, 0
        for i, z in enumerate(zs):
            if z > P.SKIN + 1e-6:
                break
            for (cx, cy), (ux, uy) in cuts:
                c = bed(cx, cy)[:2]
                # a 0.05 walk can't step over a bead (0.4 or more wide); the bisection then finds its edge to 1e-4
                a = _first_cover(lay[z], c, bed(cx + ux, cy + uy)[:2], step=0.05)
                b = _first_cover(lay[z], c, bed(cx - ux, cy - uy)[:2], step=0.05)
                if a is None or b is None:
                    continue                                      # the flexure's layers: no tab beside the slit there
                w = a + b
                n += 1
                if i == 0:
                    first = w if first is None else min(first, w)
                else:
                    above = w if above is None else min(above, w)
        out[f'x{x:.1f}'] = dict(first=None if first is None else round(first, 3),
                                above=None if above is None else round(above, 3), n=n)
    return out


def _inside_pts(geom, inset, step=0.25, cap=400):
    """Sample points inside a shapely geometry, at least `inset` from its edges (a grid, thinned to `cap` points)."""
    g = geom.buffer(-inset)
    if g.is_empty:
        return []
    import shapely.geometry as sg
    x0, y0, x1, y1 = g.bounds
    pts = [(x, y) for x in np.arange(x0, x1 + 1e-9, step) for y in np.arange(y0, y1 + 1e-9, step) if g.contains(sg.Point(x, y))]
    if len(pts) > cap:
        pts = pts[::len(pts) // cap + 1]
    return pts


def _near(segs, bx, by, r):
    """The segments whose bounding box comes within r of (bx, by)."""
    return [s for s in segs if min(s[0], s[2]) - r <= bx <= max(s[0], s[2]) + r and min(s[1], s[3]) - r <= by <= max(s[1], s[3]) + r]


def _edge_x(segs, bx, by, x_from, x_to, step=0.005, tol=1e-4):
    """Scanning along bed X from x_from toward x_to at bed y = by: the first x a laid bead covers (its edge), or None
    (walked in `step`, then bisected to `tol`)."""
    near = [s for s in segs if min(s[1], s[3]) - 1 <= by <= max(s[1], s[3]) + 1
            and min(s[0], s[2]) - 1 <= max(x_from, x_to) and max(s[0], s[2]) + 1 >= min(x_from, x_to)]
    if not near:
        return None
    n = int(abs(x_to - x_from) / step) + 1
    sgn = 1 if x_to > x_from else -1

    def covered(d):
        return min(_seg_dist(x_from + sgn * d, by, [s]) - s[5] / 2 for s in near) <= 0

    for i in range(n):
        if covered(i * step):
            return x_from if i == 0 else x_from + sgn * _bisect_edge(covered, (i - 1) * step, i * step, tol)
    return None


def _cove_offset(z):
    """How far the cove stands out of its wall at height z (board frame)."""
    R, zt = P.R_COVE, P.Z_THIN
    if not (zt - R <= z <= zt):
        return 0.0
    import math
    return R - math.sqrt(max(R * R - (z - (zt - R)) ** 2, 0.0))


def _span_across(segs, c, d, reach):
    """From a point c inside an opening (bed XY) out along the unit direction d and back along -d: the distance to the
    first laid bead each way (None where none within reach): the opening's width as laid is their sum."""
    a = _first_cover(segs, c, (c[0] + d[0] * reach, c[1] + d[1] * reach))
    b = _first_cover(segs, c, (c[0] - d[0] * reach, c[1] - d[1] * reach))
    return a, b


def _top_at(lay, zs, bx, by, r=0.5):
    top = None
    for z in zs:
        near = _near(lay[z], bx, by, 1.0)
        if near and _seg_dist(bx, by, near) <= r:
            top = z
    return top


def _section_poly(mesh, z):
    """A mesh's filled section at height z as shapely (each closed loop's even-odd XOR), or None."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return None
    flat, _ = sec.to_2D(to_2D=np.eye(4), check=False)
    xor = None
    for q in flat.polygons_closed:
        if q is None:
            continue
        q = q if q.is_valid else q.buffer(0)
        xor = q if xor is None else xor.symmetric_difference(q)
    return xor


def kick_readback(lay, dx, dy, shift=0.0, part='slidecover-prop', band=None):
    """The slide cover's print-in-place part as laid (v5 its leg, v6 its prop, round 5 the easel's back: `part`): in every
    layer through it, its beads (those whose middle lies on its own section, <part>.stl in the print pose) against the rest's
    beads within 2 mm of it: the least gap between their laid edges (each bead a capsule of its width round its centre
    line) must stay open, or it prints fused (v6: the pin in its bores is the tightest). band (y0, y1, board frame): only
    the beads there (round 5: the fold, where the two halves meet). shift > 0 moves its beads that far each of four ways
    (+-x, +-y) and keeps the least: it must close on the tightest gaps (the read-back's own test)."""
    import trimesh
    from shapely.geometry import LineString
    from shapely.ops import unary_union
    import shapely.affinity as sa_
    b0 = trimesh.load(str(OUT / 'stl' / 'slidecover.stl')).bounds

    def to_print(path):
        m = trimesh.load(str(path))
        v = np.asarray(m.vertices)
        return trimesh.Trimesh(np.column_stack([v[:, 0] - b0[0][0], b0[1][1] - v[:, 1], b0[1][2] - v[:, 2]]), m.faces, process=False)
    leg = to_print(OUT / 'stl' / f'{part}.stl')
    pb = None if band is None else (b0[1][1] - band[1] + dy, b0[1][1] - band[0] + dy)
    zs = sorted(lay)
    worst, where, per = 9.9, None, {}
    for z in zs:
        zm = z - P.LAYER / 2
        if zm > leg.bounds[1][2]:
            break
        sl = _section_poly(leg, zm)
        if sl is None or sl.is_empty:
            continue
        near, mine = sl.buffer(2.0), sl.buffer(0.25)
        L, B = [], []
        for s in lay[z]:
            if pb is not None and (max(s[1], s[3]) < pb[0] or min(s[1], s[3]) > pb[1]):
                continue
            ln = LineString([(s[0] - dx, s[1] - dy), (s[2] - dx, s[3] - dy)])
            if ln.length < 1e-6 or not ln.intersects(near):
                continue
            (L if mine.contains(ln.interpolate(0.5, normalized=True)) else B).append(ln.buffer(s[5] / 2, cap_style=1))
        if not L or not B:
            continue
        lu, bu = unary_union(L), unary_union(B)
        if shift:
            g = min(sa_.translate(lu, ox, oy).distance(bu) for ox, oy in ((shift, 0), (-shift, 0), (0, shift), (0, -shift)))
        else:
            g = lu.distance(bu)
        per[round(z, 2)] = round(g, 3)
        if g < worst:
            worst, where = g, z
    return dict(kick_laid_gap_min_mm=round(worst, 3), at_layer=where, layers_read=len(per),
                kick_laid_gap_by_layer={k: v for k, v in list(per.items())[:40]})


def _easel_bed(dx, dy):
    """board (x, y) -> the slide cover's G-code bed (x, y) (printed outer face down: turned over about X), and the
    layer's band in the board frame from a G-code z."""
    import trimesh
    b0 = trimesh.load(str(OUT / 'stl' / 'slidecover.stl')).bounds
    to_bed = lambda x, y: (x - b0[0][0] + dx, b0[1][1] - y + dy)
    band = lambda z: (b0[1][2] - z, b0[1][2] - z + P.LAYER)
    return to_bed, band, b0


def easel_stop_readback(lay, dx, dy):
    """Round 5, the easel's stop as laid: at the middle of each side's spring strip, on every layer of the wall below the
    plate, the strip's end (walking from past the axis toward the base: the first bead's edge); then the fold at which the
    back's plate's inner face (its laid top in print is the plate's, on the layer grid) reaches that end at either edge of
    the layer's band: y = (-tp/2 - z cos(fold)) / sin(fold) about the axis. The stop as laid is the least over the layers;
    it must land within EASEL_STOP_WINDOW of the fold."""
    import slidecover as SC
    to_bed, band, b0 = _easel_bed(dx, dy)
    k = SC.hinge_geom()
    f = SC.frame()
    fd = SC.ST['fold']
    zs = sorted(lay)
    R_p = SC.S['tp'] / 2

    def phi_at(y_rel, z_rel):
        g = lambda ph: (-R_p - z_rel * math.cos(math.radians(ph))) / math.sin(math.radians(ph)) - y_rel
        lo, hi = 60.0, 110.0
        if g(lo) < 0 or g(hi) > 0:
            return None
        for _ in range(50):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
        return (lo + hi) / 2
    res, ok = {}, True
    for side in (-1, 1):
        xi, xo, x_cheek, x_strip = SC._side_x(side)
        xm = (x_strip + xo) / 2
        rows = []
        for z in zs:
            zlo, zhi = band(z)
            if zlo < f['z_wb'] + 0.4 or zhi > f['z_pi'] + 1e-6:
                continue
            d = _first_cover(lay[z], to_bed(xm, k['y_h'] + 1.0), to_bed(xm, k['y_h'] - 4.0))
            if d is None:
                continue
            y_end = 1.0 - d
            ph = [phi_at(y_end, zz - k['za']) for zz in (zlo, zhi)]
            ph = [p for p in ph if p is not None]
            cad = SC.strip_end_y((zlo + zhi) / 2 - k['za'])
            rows.append(dict(z=round((zlo + zhi) / 2, 2), end_laid=round(y_end, 3), end_cad=round(cad, 3),
                             stop_deg=round(min(ph), 2) if ph else None))
        stops = [r['stop_deg'] for r in rows if r['stop_deg'] is not None]
        stop = min(stops) if stops else None
        good = stop is not None and fd + EASEL_STOP_WINDOW[0] <= stop <= fd + EASEL_STOP_WINDOW[1] and len(rows) >= 10
        ok &= good
        res['+x' if side > 0 else '-x'] = dict(stop_deg=stop, ok=good, layers=len(rows), rows=rows[::4])
    return dict(sides=res, window=[fd + EASEL_STOP_WINDOW[0], fd + EASEL_STOP_WINDOW[1]], ok=ok)


def click_readback(lay, dx, dy):
    """Round 6, the easel's catch as laid, each side: the strip's inner face (beside the bump, clear of its base, in the
    laps' zone) and the bump's tip on the layer through the bump's middle, walking out from inside; the back's cheek's
    outer face (in its start bar, away from the window), walking in from outside: the laps' gap as laid (CAD LAP['gap']),
    the bump's reach (CAD DET['reach']) and the ride (their difference, the strip's bend while the bump rides the cheek;
    CAD 0.9) within EASEL_RIDE; the window's catch edge (the edge the back is pushed onto it by) and its far edge on the
    layer through the catch edge's middle, against the CAD's (EASEL_CATCH_EDGE: + = into the window); the slit that frees
    the strip open (bead to bead, SLIT_OPEN_MIN) along it on every 4th layer; and the flat stop: over each tongue, the
    gap from its top layer to the back's shelf's first (FLAT['gap'], at least FLAT_GAP_MIN)."""
    import shapely.geometry as sg_
    import slidecover as SC
    to_bed, band, b0 = _easel_bed(dx, dy)
    k = SC.hinge_geom()
    f = SC.frame()
    dp = SC.detent_points()
    zs = sorted(lay)
    lay_at = lambda zc: lay[_layer_at(zs, b0[1][2] - zc)]
    z_mid_of = lambda zc: b0[1][2] - (_layer_at(zs, b0[1][2] - zc) - P.LAYER / 2)       # the layer's middle, board z
    wp = sg_.Polygon(SC.window_poly())
    pts = SC.window_poly()
    zce = (pts[1][1] + pts[2][1]) / 2                                 # the catch edge's middle (corners (t1, u0), (t1, u1))
    res, ok = {}, True

    def x_edge(segs, x0, x1, y):
        d = _first_cover(segs, to_bed(x0, y), to_bed(x1, y))
        return None if d is None else x0 + (x1 - x0) / abs(x1 - x0) * d

    def y_edge(segs, x, y0, y1):
        d = _first_cover(segs, to_bed(x, y0), to_bed(x, y1))
        return None if d is None else y0 + (y1 - y0) / abs(y1 - y0) * d
    for side in (-1, 1):
        xi, xo, x_cheek, x_strip = SC._side_x(side)
        yb, zb = k['y_h'] + dp['bump'][0], k['za'] + dp['bump'][1]
        lb = lay_at(zb)
        x_in = x_strip - side * 2.0
        faces = [x_edge(lb, x_in, x_strip + side * 0.6, yb + o) for o in (-2.5, 3.0)]    # beside the bump, clear of its base
        tip = x_edge(lb, x_in, x_strip + side * 0.6, yb)
        # the cheek's outer face (carry: the back flat), in its start bar
        ya, za_ = k['y_h'] + 3.6, k['za'] - 4.0
        cheek = x_edge(lay_at(za_), x_cheek + side * 1.2, x_cheek - side * 0.6, ya)
        face = None if None in faces else sum(faces) / 2
        gap = None if None in (face, cheek) else round(side * (face - cheek), 3)
        reach = None if None in (face, tip) else round(side * (face - tip), 3)
        ride = None if None in (gap, reach) else round(reach - gap, 3)
        # the window on the layer through its catch edge's middle: the run along y the CAD's polygon has at that layer's
        # middle, and the laid edges walking out from its middle
        zl = z_mid_of(k['za'] + zce) - k['za']
        run = wp.intersection(sg_.LineString([(-50, zl), (50, zl)]))
        a0, a1 = run.bounds[0], run.bounds[2]
        lw = lay_at(k['za'] + zl)
        xc = xi + side * SC.LAP['cheek'] / 2
        ym = k['y_h'] + (a0 + a1) / 2
        e0 = y_edge(lw, xc, ym, ym - 4.0)
        e1 = y_edge(lw, xc, ym, ym + 4.0)
        catch_in = None if e0 is None else round(e0 - (k['y_h'] + a0), 3)            # + = laid into the window
        far_in = None if e1 is None else round((k['y_h'] + a1) - e1, 3)
        # the slit along the strip, every 4th layer of the wall and the plate
        xs = xi + side * (SC.LAP['cheek'] + SC.LAP['gap'] - 0.2)                        # the slit's middle
        y_root = k['y_h'] - SC.LAP['root'] + SC.LAP['slit_end_r'] + 1.0
        y_zone = k['y_h'] - SC.lap_zone() - 0.6
        slit_min, slit_at, n_sl = 9.9, None, 0
        for z in zs[::4]:
            zlo, zhi = band(z)
            if zlo < f['z_wb'] + 0.2 or zhi > f['z_po'] - 0.2:
                continue
            for yy in np.linspace(y_root, y_zone, 4):
                c = to_bed(xs, yy)
                if _covered(lay[z], [c]) > 0:
                    w = 0.0
                else:
                    wa = _first_cover(lay[z], c, to_bed(xs - side * 1.0, yy))
                    wb = _first_cover(lay[z], c, to_bed(xs + side * 1.0, yy))
                    w = 9.9 if None in (wa, wb) else wa + wb
                n_sl += 1
                if w < slit_min:
                    slit_min, slit_at = w, (round((zlo + zhi) / 2, 2), round(yy, 2))
        good = (ride is not None and EASEL_RIDE[0] <= ride <= EASEL_RIDE[1] and catch_in is not None
                and EASEL_CATCH_EDGE[0] <= catch_in <= EASEL_CATCH_EDGE[1] and far_in is not None and abs(far_in) <= 0.25
                and n_sl >= 8 and slit_min >= STRIP_SLIT_MIN)
        ok &= good
        res['+x' if side > 0 else '-x'] = dict(gap_laid=gap, gap_cad=SC.LAP['gap'], bump_reach_laid=reach,
                                               bump_reach_cad=SC.DET['reach'], ride_laid=ride,
                                               ride_cad=round(SC.DET['reach'] - SC.LAP['gap'], 3),
                                               window_catch_edge_into_mm=catch_in, window_far_edge_into_mm=far_in,
                                               window_run_cad=[round(a0, 3), round(a1, 3)], window_layer_z_rel=round(zl, 3),
                                               slit_open_least_mm=round(slit_min, 3), slit_least_at=slit_at, slit_points=n_sl,
                                               ok=good)
    # the flat stop: over each tongue (its footprint less 0.3 round it, clear of the knuckle), the layers any bead crosses:
    # the tongue's (from the bed), then none (the gap), then the back's shelf's first (a bridge)
    from shapely.geometry import LineString as LS_, box as sbox_
    tong = {}
    for a, b in SC.flat_tongues():
        c0, c1 = to_bed(a + 0.3, k['y_h'] + 2.5), to_bed(b - 0.3, k['y_h'] + SC.FLAT['T'] - 0.3)
        fp = sbox_(min(c0[0], c1[0]), min(c0[1], c1[1]), max(c0[0], c1[0]), max(c0[1], c1[1]))
        occ = []
        for z in zs:
            if b0[1][2] - z < f['z_pi'] - 0.5:
                break
            if any(LS_([(s[0], s[1]), (s[2], s[3])]).intersects(fp) for s in lay[z]
                   if max(s[0], s[2]) >= fp.bounds[0] and min(s[0], s[2]) <= fp.bounds[2]
                   and max(s[1], s[3]) >= fp.bounds[1] and min(s[1], s[3]) <= fp.bounds[3]):
                occ.append(z)
        top_t = None
        for z in occ:
            if top_t is None or abs(z - top_t - P.LAYER) < 1e-6:
                top_t = z
            else:
                break
        shelf = next((z for z in occ if top_t is not None and z > top_t + 1e-6), None)
        tong[f'{(a + b) / 2:.1f}'] = None if None in (top_t, shelf) else dict(tongue_top=round(top_t, 2), shelf_first=round(shelf, 2),
                                                                              gap=round(shelf - P.LAYER - top_t, 3))
    gaps = [v['gap'] for v in tong.values() if v]
    flat_ok = len(gaps) == len(SC.flat_tongues()) and min(gaps) >= FLAT_GAP_MIN
    ok &= flat_ok
    return dict(sides=res, ride_window=list(EASEL_RIDE), catch_edge_window=list(EASEL_CATCH_EDGE),
                flat_stop=dict(ok=flat_ok, least_gap_mm=min(gaps) if gaps else None, gap_cad=SC.FLAT['gap'], tongues=tong), ok=ok)


def rib_readback(lay, zs, bed):
    """Round 5, the tub's crush ribs as laid: on the layer through the groove's straight side (Z_SEAM - 0.45, above the
    tub's seam face in its face-down print: only the tongue and its ribs are laid there), at each rib's middle, walking in
    from 1.6 outside the wall's inner face: the first bead's edge, how far past the groove's outer side (t + clr) it
    stands. Round 4's tongue reads -0.15 there."""
    import joint
    T = P.SEAM_TONGUE
    lz = lay[_layer_at(zs, P.Z_FRONT - (P.Z_SEAM - 0.45))]
    out = {}
    for wall, spans in joint.seam_rib_spans().items():
        w = joint.WALLS[wall]
        for a0, a1 in spans:
            a = (a0 + a1) / 2

            def pt(d):
                c = w['face'] + w['out'] * d
                return bed(c, a)[:2] if w['run'] == 'y' else bed(a, c)[:2]
            dd = _first_cover(lz, pt(1.6), pt(0.5))
            out[f'{wall}:{a:.1f}'] = None if dd is None else round(1.6 - dd - (T['t'] + T['clr']), 3)
    vals = [v for v in out.values()]
    return dict(past_groove_side_mm=out, least=min((v for v in vals if v is not None), default=None),
                designed=P.SEAM_RIB['proud'], ok=bool(vals) and all(v is not None and v >= RIB_LAID_MIN for v in vals))


def kick_stop_readback(lay, dx, dy, spec, leg_stl, cover_stl):
    """v5 round 3, the kickstand's stop as laid (the verifier's find: round 2's stop passed in CAD on a grazing corner);
    round 3's prop used it (its spec: archive/v6r3-src/slice_kick_stop_spec.py); round 5's easel has easel_stop_readback.
    At a few stations along the hinge, each layer's laid beads are cut by the line across the hinge: on that line U runs
    from the axis along the leg (spec: U = sign * (plan coordinate - at)), Z from the plate's mid-plane (za). The leg's beads
    (their middles on the leg's own section, as kick_readback sorts them) give the leg's farthest reach toward the stop,
    U_leg, per layer; the cover's give the stop wall's nearest face beyond the hinge, U_wall. Each layer's leg reach is
    taken as a corner at both ends of its band (its bead's height) and turned about the axis as the leg opens,
    (U, Z) -> (U cos b - Z sin b, U sin b + Z cos b), in 0.1 degree steps: the stop as laid is the first b at which a
    corner lies in a wall layer's band beyond its U_wall. It must land within KICK_STOP_WINDOW of alpha at every station;
    a stop that never lands (none by 90 degrees) fails."""
    import trimesh
    from shapely.geometry import LineString
    b0 = trimesh.load(str(cover_stl)).bounds
    leg = trimesh.load(str(leg_stl))
    to_cov = lambda x, y: (x - dx + b0[0][0], b0[1][1] - (y - dy))
    zs = sorted(lay)
    al, za, R = spec['alpha'], spec['za'], spec['R']
    res, ok = {}, True
    for st in spec['stations']:
        if spec['axis'] == 'x':
            line = LineString([(st, spec['at'] - 8.0), (st, spec['at'] + 8.0)])
            u_of = lambda px, py: spec['sign'] * (py - spec['at'])
        else:
            line = LineString([(spec['at'] - 8.0, st), (spec['at'] + 8.0, st)])
            u_of = lambda px, py: spec['sign'] * (px - spec['at'])
        legs, walls = [], []
        zsg = spec.get('zsign', 1.0)
        wall_from = spec.get('wall_from', 0.2)
        for z in zs:
            zc_lo = b0[1][2] - z                                   # the layer's band in the cover frame
            Zlo, Zhi = sorted((zsg * (zc_lo - za), zsg * (zc_lo + P.LAYER - za)))
            if Zhi < -R - 0.3 or Zlo > R + 0.3:
                continue
            sec = _section_poly(leg, zc_lo + P.LAYER / 2)
            mine = sec.buffer(0.25) if sec is not None and not sec.is_empty else None
            u_leg, u_wall = None, None
            for s in lay[z]:
                a, b = to_cov(s[0], s[1]), to_cov(s[2], s[3])
                seg = LineString([a, b])
                if seg.length < 1e-6 or seg.distance(line) > s[5]:
                    continue
                hit = seg.buffer(s[5] / 2, cap_style=1).intersection(line)
                if hit.is_empty:
                    continue
                us = [u_of(*c) for g in getattr(hit, 'geoms', [hit]) for c in g.coords]
                is_leg = mine is not None and mine.contains(seg.interpolate(0.5, normalized=True))
                if is_leg:
                    u_leg = min(us + ([u_leg] if u_leg is not None else []))
                else:
                    near = [u for u in us if -6.0 < u < -wall_from]
                    if near:
                        u_wall = max(near + ([u_wall] if u_wall is not None else []))
            if u_leg is not None and u_leg < 0:
                legs += [(u_leg, Zlo), (u_leg, Zhi)]
            if u_wall is not None:
                walls.append((Zlo, Zhi, u_wall))

        def inside(u, zz):
            return any(lo <= zz <= hi and u <= uw for lo, hi, uw in walls)
        closed = [p for p in legs if inside(*p)]
        stop = None
        for i in range(1, 901):
            b = math.radians(i / 10)
            cb, sb = math.cos(b), math.sin(b)
            if any(inside(u * cb - zz * sb, u * sb + zz * cb) for u, zz in legs):
                stop = i / 10
                break
        good = (not closed) and stop is not None and al + KICK_STOP_WINDOW[0] <= stop <= al + KICK_STOP_WINDOW[1]
        ok &= good
        res[f'{st:.1f}'] = dict(stop_deg=stop, ok=good, leg_reach_U=round(min(u for u, _ in legs), 3) if legs else None,
                                wall_U_by_Z={f'{(lo + hi) / 2:+.1f}': round(uw, 3) for lo, hi, uw in walls},
                                inside_when_closed=len(closed))
    return dict(kick_stop_as_laid=res, kick_stop_window=[al + KICK_STOP_WINDOW[0], al + KICK_STOP_WINDOW[1]], ok=ok)


def ls_readback(lay, zs, bed):
    """The light strip's front plate (tub-ls, face down) as laid, against the strip at every placement lightstrip checks:
      open      nothing laid in the notches or the band (the LEDs and the light's path), on any layer
      ceiling   over the whole strip on the glass (its pieces and its bare flex: the hinge, the neck; every placement, off
                the open part): the skin's last layer is the ceiling's (its underside at LIP + LS['ceiling']) and nothing
                is laid over it on any layer above (the strip's room, and its way in where it lies past the glass)
      wrap      the neck's way over the glass's bottom edge: down past the glass (nothing laid under the skin) and on into
                the chin (nothing laid in the leg's height)
      fingers   each finger solid between its pads' pockets (every skin layer covers 0.8 of its points: a sparse layer
                covers about a fifth, while the junction of the outer wall and the top surface's lines leaves a point or
                three of 65 bare) and as many layers as the ceiling's
      pads      over every LED's pads at every placement (lightstrip.PAD) nothing laid on a layer that reaches down to their
                solder's top at its highest (the stack at the ceiling, PAD['solder'] over it): no finger rests on it
      notches   each notch's outer edge and ends as laid (the innermost of its skin layers), short of its LEDs at their
                worst placement by LS_LED_GAP_MIN
      led_tops  the LEDs' tops at their highest (the bar pressed to the ceiling as laid) to the slide cover's plate"""
    import shapely.geometry as sg
    from shapely.ops import unary_union
    import lightstrip as LT
    import slidecover as SC
    import tub as T
    L_ = LT.LS
    xc, xb = LT.x_cut(), LT.x_band()
    ns = LT.notch_spans()
    pl = list(LT.placements().values())
    z_skin = P.Z_FRONT - T.tz(P.LIP + L_['ceiling'])
    z_floor = P.Z_FRONT - T.tz_down(P.LIP - L_['floor'])
    skin = [z for z in zs if z <= z_skin + 1e-6]

    def pts(geom, inset, step=0.3, cap=600):
        return [bed(x, y)[:2] for x, y in _inside_pts(geom, inset, step, cap)]

    def hits(z, p):
        if not p:
            return 0
        xs, ys = [q[0] for q in p], [q[1] for q in p]
        x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
        segs = [s for s in lay[z] if min(s[0], s[2]) <= x1 and max(s[0], s[2]) >= x0 and min(s[1], s[3]) <= y1 and max(s[1], s[3]) >= y0]
        return int(round(_covered(segs, p) * len(p)))

    res = {}
    open_plan = unary_union([sg.box(xc, a, xb, b) for a, b in ns] +
                            [sg.box(xb, LT.band_span()[0], P.WINDOW[0] + 0.5, LT.band_span()[1])])
    p_open = pts(open_plan, 0.12)
    bad = {}
    for z in zs:
        h = hits(z, p_open)
        if h:
            bad[f'{z:.2f}'] = h
    res['open'] = dict(ok=not bad and len(p_open) > 50, points=len(p_open), beads_by_layer=bad)
    plan = unary_union([LT.plan_flex(gd, sd) for gd, sd in pl] + [LT.plan_neck(gd, sd) for gd, sd in pl])
    p_ceil = pts(plan.difference(open_plan.buffer(0.12)), 0.12)
    under, last = {}, None
    for z in zs:
        h = hits(z, p_ceil)
        if h and z <= z_skin + 1e-6:
            last = z
        elif h:
            under[f'{z:.2f}'] = h
    res['ceiling'] = dict(ok=not under and last is not None and abs(last - z_skin) < 1e-6 and len(p_ceil) > 50,
                          points=len(p_ceil), skin_last_layer=last, skin_last_layer_cad=round(z_skin, 3),
                          underside_z_laid=None if last is None else round(P.Z_FRONT - last, 3),
                          beads_under_by_layer=under, floor_layer=round(z_floor, 3))
    s_ = LT.strip()
    t_ = 0.9 + s_['flex_t']
    downs, legs = [], []
    for gd, sd in pl:
        x0, _, x1, _ = LT.plan_neck(gd, sd).bounds
        y_in = LT.wrap_face(gd)
        downs.append(sg.box(x0, y_in - t_, x1, y_in))
        legs.append(sg.box(x0, y_in - L_['wrap_reach'], x1, y_in - t_))
    p_wrap = pts(unary_union(downs), 0.1, 0.15)
    p_leg = pts(unary_union(legs).difference(unary_union(downs)), 0.1, 0.2)
    z_leg = (P.Z_FRONT - P.DISP_REAR, P.Z_FRONT - (P.DISP_REAR - t_))       # the leg into the chin, print z
    wbad, lbad = {}, {}
    for z in zs:
        if z > z_skin + 1e-6:
            h = hits(z, p_wrap)
            if h:
                wbad[f'{z:.2f}'] = h
        if z_leg[0] - 1e-6 < z - P.LAYER / 2 < z_leg[1] + 1e-6:
            h = hits(z, p_leg)
            if h:
                lbad[f'{z:.2f}'] = h
    res['wrap'] = dict(ok=not wbad and not lbad and len(p_wrap) > 20 and len(p_leg) > 20, points=[len(p_wrap), len(p_leg)],
                       beads_down_by_layer=wbad, beads_into_chin_by_layer=lbad)
    fingers = {}
    pads_plan = LT.pad_plan()
    for (a0, a1), (b0, b1) in zip(ns[:-1], ns[1:]):
        p_f = pts(sg.box(xc, a1, xb, b0).difference(pads_plan), 0.15, 0.2)
        cov = [round(hits(z, p_f) / len(p_f), 3) if p_f else None for z in skin]
        fingers[f'{(a1 + b0) / 2:.1f}'] = dict(points=len(p_f), covered_by_layer=cov,
                                               solid_layers=sum(1 for c in cov if c is not None and c >= 0.8))
    res['fingers'] = dict(ok=all(v['solid_layers'] == len(skin) for v in fingers.values()), skin_layers=len(skin), by_y=fingers)
    # the pads' pockets: over every pad at every placement, nothing laid on a layer that reaches down to the solder's top at
    # its highest (the stack's top at the ceiling, PAD['solder'] over it); the skin over the pocket is laid (outside the
    # notches and the band)
    z_pocket = P.Z_FRONT - T.tz(P.LIP + L_['pad_pocket'])
    z_solder = P.Z_FRONT - (T.tz(P.LIP + L_['ceiling']) + LT.PAD['solder'])            # print z of the solder's top
    pad_pts = pts(unary_union([sg.box(b[0], b[2], b[1], b[3]) for gd, sd in pl for b in LT.pad_boxes(LT._sum(gd, sd))]), 0.0, 0.1, 2000)
    over = {f'{z:.2f}': h for z in zs if z > z_solder + 1e-6 for h in [hits(z, pad_pts)] if h}
    p_skin = pts(pads_plan.difference(open_plan), 0.12, 0.1)
    laid = [round(hits(z, p_skin) / len(p_skin), 3) if p_skin else None for z in zs if z <= z_pocket + 1e-6]
    res['pads'] = dict(ok=not over and len(pad_pts) > 100, points=len(pad_pts), beads_over_pads_by_layer=over,
                       solder_top_print_z=round(z_solder, 3), pocket_layer_cad=round(z_pocket, 3),
                       skin_over_pockets_covered_by_layer=laid)
    nt = {}
    ok_n = True
    back_led = LT.x_back()
    for i, (a, b) in enumerate(ns):
        spans = [LT.pair_spans(LT._sum(gd, sd))[i] for gd, sd in pl]
        lo, hi = min(sp[0] for sp in spans), max(sp[1] for sp in spans)
        cx, cy = (xc + xb) / 2, (a + b) / 2
        c_ = bed(cx, cy)[:2]
        ex, e0, e1 = [], [], []
        for z in skin:
            d = _first_cover(lay[z], c_, bed(xc - 1.0, cy)[:2])
            ex.append(None if d is None else cx - d)
            d = _first_cover(lay[z], c_, bed(cx, a - 1.0)[:2])
            e0.append(None if d is None else cy - d)
            d = _first_cover(lay[z], c_, bed(cx, b + 1.0)[:2])
            e1.append(None if d is None else cy + d)
        if None in ex + e0 + e1:
            nt[f'{cy:.1f}'] = dict(ok=False, edges_found=False)
            ok_n = False
            continue
        g_back = back_led - max(ex)
        g_lo, g_hi = lo - max(e0), min(e1) - hi
        good = min(g_back, g_lo, g_hi) >= LS_LED_GAP_MIN
        ok_n &= good
        nt[f'{cy:.1f}'] = dict(ok=good, outer_edge_x_laid=round(max(ex), 3), outer_edge_x_cad=round(xc, 3),
                               ends_y_laid=[round(max(e0), 3), round(min(e1), 3)], ends_y_cad=[round(a, 3), round(b, 3)],
                               to_led_backs=round(g_back, 3), to_pair_ends=[round(g_lo, 3), round(g_hi, 3)])
    res['notches'] = dict(ok=ok_n, min_gap=LS_LED_GAP_MIN, by_y=nt)
    gp = SC.S['gp']
    if last is not None:
        led_hi = (P.Z_FRONT - last) + s_['led']['h'] + L_['led_h_tol']
        res['led_tops'] = dict(over_face_at_highest=round(led_hi - P.Z_FRONT, 3), slide_cover_plate_clear=round(P.Z_FRONT + gp - led_hi, 3))
    res['ok'] = all(res[k]['ok'] for k in ('open', 'ceiling', 'wrap', 'fingers', 'pads', 'notches'))
    return res


def _to_cad(name, lay, g=None):
    """The inverse of readback()'s bed(): bed (x, y, z) -> board frame, for the parts whose print pose is a plain flip
    (tub, tub-ls, midplate, back: face down; v5: the slide cover, outer face down) or none (cover); None for the rest."""
    if name not in ('tub', 'tub-ls', 'midplate', 'back', 'cover', 'grip', 'slidecover'):
        return None
    import trimesh
    b0 = trimesh.load(str(OUT / 'stl' / f'{name}.stl')).bounds
    dx, dy = _bed_offset(lay, name, g=g)
    if name == 'cover':
        return lambda bx, by, bz: (bx - dx + b0[0][0], by - dy + b0[0][1], bz + b0[0][2])
    return lambda bx, by, bz: (bx - dx + b0[0][0], b0[1][1] - (by - dy), b0[1][2] - bz)


def pin_readback(lay, zs, bed):
    """Round 9: the T cover's H5 pin as laid (checks.board_held's read-off, on the beads). On every layer of its straight
    part, every 3 degrees, how far out from its centre the beads reach (walked in from 2.0 out): at least three crests
    past the board hole's radius, no half turn without one, and the core between them inside it."""
    import hw, lid as L
    H = P.H5_PIN
    x, y = hw.hole('H5')
    r_hole = H['hole_d'] / 2
    z0 = bed(x, y, L.POST_TOP['H5'])[2]
    z1 = bed(x, y, L.lid_z(H['top'] + P.BOARD_DZ) - H['cone'])[2]
    rows = []
    for z in zs:
        if not z0 + 0.05 < z - P.LAYER / 2 < z1 - 0.05:
            continue
        radii = []
        for k in range(120):
            a = math.radians(3 * k)
            d = _first_cover(lay[z], bed(x + 2.0 * math.cos(a), y + 2.0 * math.sin(a))[:2], bed(x, y)[:2])
            radii.append(0.0 if d is None else 2.0 - d)
        crest = [r >= r_hole + 0.02 for r in radii]
        at = [3 * i for i in range(120) if crest[i]]
        widest = max((b - a for a, b in zip(at, at[1:] + [at[0] + 360])), default=360) if at else 360
        rows.append(dict(z=round(z, 3), d_across=[round(2 * min(radii), 3), round(2 * max(radii), 3)],
                         crests=sum(1 for i in range(120) if crest[i] and not crest[i - 1]), widest_gap_deg=widest,
                         ok=bool(sum(1 for i in range(120) if crest[i] and not crest[i - 1]) >= 3 and widest < 180
                                 and min(radii) <= r_hole - 0.02)))
    return dict(ok=bool(rows) and all(r['ok'] for r in rows), hole_d=H['hole_d'], layers=rows)


def readback(name, g):
    lay = layers(g)
    zs = sorted(lay)
    res = {'layers': len(zs)}
    # bed offset: the G-code header's, checked against the first layer as laid (_bed_offset)
    fit = {}
    dx, dy = _bed_offset(lay, name, fit, g=g)
    res['bed_offset'] = [round(dx, 3), round(dy, 3)]
    res['bed_offset_from'] = fit.get('used')
    res['bed_offset_fit'] = fit.get('fit')
    to_print = _print_xy(name)

    def bed(x, y, z=0.0):
        px, py, pz = to_print(x, y, z)
        return px + dx, py + dy, pz

    if name in ('tub', 'tub-ls'):
        slit, hinge, tips = {}, {}, {}
        top_skin = P.SKIN
        for x in P.KEY_X:
            # the slit's centre line: both sides and round the free end (straight part); round 7: round the grown tab
            g_ = P.KEY_TAB_GROW + P.KEY_SLIT / 2
            hw_ = P.KEY_HALF + g_
            pts = []
            for t in np.linspace(P.KEY_FREE + P.KEY_R, P.KEY_HINGE - 0.3, 25):
                pts += [(x - hw_, t), (x + hw_, t)]
            for t in np.linspace(x - P.KEY_HALF + P.KEY_R, x + P.KEY_HALF - P.KEY_R, 9):
                pts.append((t, P.KEY_FREE - g_))
            worst = 9.0
            for z in zs:
                if z > top_skin + 1e-6:
                    break
                segs = lay[z]
                for px, py in pts:
                    bx, by, _ = bed(px, py)
                    near = [s for s in segs if min(s[0], s[2]) - 1 < bx < max(s[0], s[2]) + 1 and min(s[1], s[3]) - 1 < by < max(s[1], s[3]) + 1]
                    if near:
                        worst = min(worst, _seg_dist(bx, by, near) - max(s[5] for s in near) / 2)
            slit[f'x{x:.1f}'] = round(worst, 3)
            # hinge: layers with extrusion at the middle of the thinned root
            hx, hy = x, P.KEY_HINGE - P.HINGE['L'] / 2
            bx, by, _ = bed(hx, hy)
            n = 0
            for z in zs:
                segs = lay[z]
                near = [s for s in segs if min(s[0], s[2]) - 1 < bx < max(s[0], s[2]) + 1 and min(s[1], s[3]) - 1 < by < max(s[1], s[3]) + 1]
                if near and _seg_dist(bx, by, near) <= max(s[5] for s in near) / 2:
                    n += 1
            hinge[f'x{x:.1f}'] = n
        import tub as T
        import shape
        # v4: the rods as laid. The nose's face: on the layer through its middle, scanned from 1.0 in front of it (toward
        # the switch) back toward the rod at three X across it: the first bead's edge (+ = it stands nearer the switch:
        # the rest gap is that much less). The rod's end: its last layer. The socket: no bead in its neck or undercut.
        yb, yr, yf = T.rod_y()
        ze, lo, hi = T.rod_z()
        lz_n = _layer_at(zs, P.Z_FRONT - P.NOSE_Z)
        rods, sockets = {}, {}
        nh = P.ROD['nose_w'] / 2
        for x in P.KEY_X:
            off, shoulder = [], []
            # round 7: inside the nose (its face at yf) and beside it on the rod's body (its face `nose` behind)
            for ox in (-(nh - 0.4), 0.0, nh - 0.4):
                b0 = bed(x + ox, yf + 1.0)
                b1 = bed(x + ox, yf - 1.0)
                d = _first_cover(lay[lz_n], b0[:2], b1[:2])
                off.append(None if d is None else round(1.0 - d, 3))
            for ox in (-(nh + 0.6), nh + 0.6):
                d = _first_cover(lay[lz_n], bed(x + ox, yf + 1.0)[:2], bed(x + ox, yf - 1.5)[:2])
                shoulder.append(None if d is None else round(1.0 - d, 3))
            bx, by, _ = bed(x, yb + 0.6)
            end = _top_at(lay, zs, bx, by, 0.3)
            # v6: the plain socket open through its depth, and its section as laid at mid-depth (the caps' rib fit). v6 round
            # 3 (reversible caps): the socket's centre as laid, the plate's edge past the slit at the free end (layer 2: the
            # first layer's slit is wider by the elephant-foot compensation) and the end of the tab's rigid part (layer 4:
            # above the flexure's three layers), all along the key's centre line: the room a cap has from its post
            sg_ = T.socket_geometry(x)
            cov = []
            for z in zs:
                zb = P.Z_FRONT - (z - P.LAYER / 2)                     # board z of the layer's middle
                if zb < sg_['z_end'] or zb > P.Z_FRONT:
                    continue
                pts = [bed(x + u, sg_['y'] + v)[:2] for u in np.linspace(-sg_['w'] / 2 + 0.08, sg_['w'] / 2 - 0.08, 7)
                       for v in np.linspace(-sg_['t'] / 2 + 0.08, sg_['t'] / 2 - 0.08, 3)]
                cov.append(_covered(lay[z], pts))
            zm = (P.Z_FRONT + sg_['z_end']) / 2
            lzm = lay[_layer_at(zs, P.Z_FRONT - zm)]
            c_ = bed(x, sg_['y'], zm)[:2]
            dp = _first_cover(lzm, c_, bed(x, sg_['y'] + 2.5, zm)[:2])
            dm = _first_cover(lzm, c_, bed(x, sg_['y'] - 2.5, zm)[:2])
            tx = _span_across(lzm, c_, (1.0, 0.0), 3.0)
            # round 7: the socket's t where the caps' ribs bite (CAP_RIB_Z under the face)
            lzr = lay[_layer_at(zs, CAP_RIB_Z)]
            c_r = bed(x, sg_['y'], P.Z_FRONT - CAP_RIB_Z)[:2]
            dpr = _first_cover(lzr, c_r, bed(x, sg_['y'] + 2.5, P.Z_FRONT - CAP_RIB_Z)[:2])
            dmr = _first_cover(lzr, c_r, bed(x, sg_['y'] - 2.5, P.Z_FRONT - CAP_RIB_Z)[:2])
            ys_ = P.KEY_FREE - P.KEY_TAB_GROW - P.KEY_SLIT / 2
            d_edge = _first_cover(lay[zs[1]], bed(x, ys_)[:2], bed(x, ys_ - 2.0)[:2])
            yh_ = P.KEY_HINGE - P.HINGE['L'] / 2
            d_rig = _first_cover(lay[zs[3]], bed(x, yh_)[:2], bed(x, yh_ - P.HINGE['L'])[:2])
            rods[f'x{x:.1f}'] = dict(nose_face_offset_mm=off, shoulder_face_offset_mm=shoulder, end_layer=end)
            sockets[f'x{x:.1f}'] = dict(covered_max=round(max(cov), 3) if cov else None, layers=len(cov),
                                        t_laid=None if None in (dp, dm) else round(dp + dm, 3),
                                        t_laid_at_ribs=None if None in (dpr, dmr) else round(dpr + dmr, 3),
                                        w_laid=None if None in tx else round(sum(tx), 3), t_cad=sg_['t'], w_cad=sg_['w'],
                                        y_laid=None if None in (dp, dm) else round(sg_['y'] + (dp - dm) / 2, 3), y_cad=round(sg_['y'], 3),
                                        plate_edge_laid=None if d_edge is None else round(ys_ - d_edge, 3),
                                        plate_edge_cad=round(P.KEY_FREE - P.KEY_GAP, 3),
                                        rigid_end_laid=None if d_rig is None else round(yh_ - d_rig, 3),
                                        rigid_end_cad=round(T.rigid_y()[1], 3))
        st = shape.far_stack()
        pillars = {}
        for fx, fy in shape.far_screws():
            r = (P.M2_CLEAR / 2 + P.FAR_PILLAR['d'] / 2) / 2
            bx, by, _ = bed(fx + r, fy)
            pillars[f'{fx:.2f},{fy:.2f}'] = _top_at(lay, zs, bx, by, 0.25)
        # the rim: the last layer laid in the left wall's middle, halfway along it
        wx = (P.OUT_X0 + P.POCKET[0]) / 2
        bx, by, _ = bed(wx, (P.POCKET[2] + P.POCKET[3]) / 2)
        rim = None
        for z in zs:
            near = _near(lay[z], bx, by, 1.0)
            if near and _seg_dist(bx, by, near) <= 0.5:
                rim = z
        res['rim_top_layer'] = rim
        res['rim_cad_from_bed'] = round(P.Z_FRONT - P.Z_SEAM, 3)
        res['slit_gap_min_mm'] = slit
        res['slit_open'] = all(v > 0.0 for v in slit.values())
        # v6 round 4: the slits wall to wall (SLIT_LAID_MIN above the first layer, where the keys move past each other)
        res['slit_width_laid'] = slit_widths(lay, zs, bed)
        res['slit_width_min_mm'] = SLIT_LAID_MIN
        res['slit_wide'] = all(v['above'] is not None and v['above'] >= SLIT_LAID_MIN for v in res['slit_width_laid'].values())
        res['hinge_layers'] = hinge
        res['hinge_layers_expected'] = round(P.HINGE['t'] / P.LAYER)
        res['rods'] = rods
        res['rod_end_cad_from_bed'] = round(P.Z_FRONT - ze, 3)
        res['sockets'] = sockets
        res['far_pillar_end_layer'] = pillars
        # v6: the board screws' locating bores: each floor's top as laid (the bore runs from the boss's end down to it)
        import hw
        B_ = P.BOARD_SCREW
        bores = {}
        for ref in P.BOARD_SCREW_HOLES:
            bx, by, _ = bed(*hw.hole(ref))
            bores[ref] = dict(floor_layer=_top_at(lay, zs, bx, by, 0.3), cad=round(B_['locate_end_wall'], 3))
        res['board_screw_bores'] = bores
        res['far_pillar_end_cad_from_bed'] = round(P.Z_FRONT - st['pillar_end'], 3)
        noses = [v for r in rods.values() for v in r['nose_face_offset_mm']]
        shoulders = [v for r in rods.values() for v in r['shoulder_face_offset_mm']]
        # round 5: the crush ribs on the tongue, past the back shell's groove side as laid
        res['seam_ribs'] = rib_readback(lay, zs, bed)
        res['ok'] = (res['slit_open'] and res['slit_wide'] and all(v == res['hinge_layers_expected'] for v in hinge.values())
                     and all(v is not None and abs(v) <= 0.1 for v in noses)
                     and all(v is not None and abs(v + P.ROD['nose'] + P.ROD['shoulder']) <= 0.1 for v in shoulders)
                     and all(r['end_layer'] is not None and abs(r['end_layer'] - res['rod_end_cad_from_bed']) <= 0.101 for r in rods.values())
                     and all(s['covered_max'] == 0 and s['t_laid'] is not None and s['y_laid'] is not None
                             and abs(s['y_laid'] - s['y_cad']) <= 0.1 for s in sockets.values())
                     and all(v is not None and abs(v - res['far_pillar_end_cad_from_bed']) <= 0.101 for v in pillars.values())
                     and all(v['floor_layer'] is not None and abs(v['floor_layer'] - v['cad']) <= 0.101 for v in bores.values())
                     and res['seam_ribs']['ok'])
        if name == 'tub-ls':
            res['light_strip'] = ls_readback(lay, zs, bed)
            res['ok'] = res['ok'] and res['light_strip']['ok']
    elif name == 'cover':
        import hw, lid as L, shape, logo
        posts = {}
        pts = {r: hw.hole(r) for r in P.LID_POST_D}
        for r, (x, y) in pts.items():
            d = P.LID_POST_D[r] / 2
            bx, by, _ = bed(x + d - 0.5, y)
            posts[r] = dict(top_layer=_top_at(lay, zs, bx, by, 0.4), cad=round(L.POST_TOP[r] - P.Z_BACK, 3))
        res['board_posts'] = posts
        # v4: the far screws' seats (the stepped bridge's first layer, beside the slot) and their bosses' ends
        st = shape.far_stack()
        seats = {}
        for fx, fy in shape.far_screws():
            bx, by, _ = bed(fx, fy + 1.65)
            first = next((z for z in zs if z > 0.6 and (_near(lay[z], bx, by, 0.6) and
                                                       min(_seg_dist(bx, by, [s]) - s[5] / 2 for s in _near(lay[z], bx, by, 0.6)) <= 0)), None)
            bx, by, _ = bed(fx + 2.3, fy)
            seats[f'{fx:.2f},{fy:.2f}'] = dict(seat_laid=None if first is None else round(first - P.LAYER, 3),
                                               seat_cad=round(st['seat'] - P.Z_BACK, 3),
                                               boss_end_layer=_top_at(lay, zs, bx, by, 0.2), boss_end_cad=round(st['boss_end'] - P.Z_BACK, 3))
        res['far_seats'] = seats
        # v4: the logo's recess: no bead inside it in the first two layers (its depth), the third closes it
        marks = {}
        for nm, g in logo.placed_marks().items():
            pts_ = [bed(x, y)[:2] for x, y in _inside_pts(g, 0.12)]
            marks[nm] = dict(samples=len(pts_), covered_layers=[round(_covered(lay[z], pts_), 3) for z in zs[:3]])
        res['logo'] = marks
        # v6: the side keys as laid: the flexure (its layers at the flexure's middle: flex_t on the bed), the two slits open
        # through the tab, the nose's face on the layer through the plunger (scanned out from inside the switch at three
        # spots across it; + = laid further from the plunger than drawn: less preload)
        import sidekeys
        keys = {}
        for ref in P.SIDE_KEYS:
            g = sidekeys.geometry(ref)
            s = g['side']
            bx, by, _ = bed((g['x_f0'] + g['x_f1']) / 2, g['y'])
            n = 0
            for z in zs:
                near = _near(lay[z], bx, by, 0.6)
                if near and min(_seg_dist(bx, by, [q]) - q[5] / 2 for q in near) <= 0:
                    n += 1
            sl_cov = 0.0
            xs_ = np.linspace(min(g['x_f0'], g['x_wo']) + 0.6, max(g['x_f0'], g['x_wo']) - 0.3, 25)
            for yc in (g['slit'][0] + P.SIDE_KEY['slit'] / 2, g['slit'][1] - P.SIDE_KEY['slit'] / 2):
                pts = [bed(xx, yc)[:2] for xx in xs_]
                for z in zs:
                    sl_cov = max(sl_cov, _covered(lay[z], pts))
            lz = lay[_layer_at(zs, g['z_nose'] - P.Z_BACK)]
            off = []
            for oy in (-1.0, 0.0, 1.0):
                x0_ = g['x_tip'] - s * 1.0
                d = _first_cover(lz, bed(x0_, g['y'] + oy)[:2], bed(g['x_tip'] + s * 1.5, g['y'] + oy)[:2])
                off.append(None if d is None else round(s * (x0_ + s * d - g['x_nose']), 3))
            # the rod's inner face on a plain layer under the nose (between the flank's bottom and the nose's flank),
            # from the board model's plunger tip: the room a proud plunger has before the rod would land on it
            zr = (g['z_flank'] + g['z_nose'] - P.SIDE_KEY['nose_flat'] / 2 - g['nose_len']) / 2
            x0_ = g['x_tip'] - s * 1.0
            d = _first_cover(lay[_layer_at(zs, zr - P.Z_BACK)], bed(x0_, g['y'])[:2], bed(g['x_tip'] + s * 2.5, g['y'])[:2])
            keys[ref] = dict(flexure_layers=n, slits_covered_max=round(sl_cov, 3), nose_face_offset_mm=off,
                             rod_room_laid=None if d is None else round(s * (x0_ + s * d - g['x_tip']), 3),
                             rod_room_cad=g['rod_room'])
        res['side_keys'] = keys
        res['flexure_layers_expected'] = round(P.SIDE_KEY['flex_t'] / P.LAYER)
        # v6: the USB bezel's hole as laid: its y edges on its middle layer (scanned out from its centre), its z edges the
        # band of layers where its middle is open (the bezel is a bead or two across x)
        import cover as Cv
        h = Cv.usb_hole()
        xb_ = sum(h['bezel_x']) / 2
        yc_, zc_ = sum(h['y']) / 2, sum(h['z']) / 2
        a_, b_ = _span_across(lay[_layer_at(zs, zc_ - P.Z_BACK)], bed(xb_, yc_)[:2], (0.0, 1.0), 6.0)
        open_z = [z for z in zs if h['z'][0] - 1.0 < z + P.Z_BACK < h['z'][1] + 1.2
                  and _covered(lay[z], [bed(xb_, yc_ + v)[:2] for v in (-2.0, 0.0, 2.0)]) == 0]
        bez = [z for z in zs if z + P.Z_BACK < h['z'][0] - 0.3 and _covered(lay[z], [bed(xb_, yc_)[:2]]) > 0]
        res['usb_hole'] = dict(y_laid=None if a_ is None or b_ is None else [round(yc_ - b_, 3), round(yc_ + a_, 3)],
                               z_laid=[round(min(open_z) - P.LAYER + P.Z_BACK, 3), round(max(open_z) + P.Z_BACK, 3)] if open_z else None,
                               y_cad=h['y'], z_cad=h['z'], bezel_layers_below_hole=len(bez))
        hole_ok = res['usb_hole']['y_laid'] is not None and res['usb_hole']['z_laid'] is not None and len(bez) > 0
        keys_ok = all(v['rod_room_laid'] is not None and v['rod_room_laid'] >= P.SIDE_ROD_ROOM - 0.05
                      for v in keys.values())
        keys_ok &= all(v['flexure_layers'] == res['flexure_layers_expected'] and v['slits_covered_max'] == 0
                      and all(o is not None and abs(o) <= 0.1 for o in v['nose_face_offset_mm']) for v in keys.values())
        res['ok'] = (all(v['top_layer'] is not None and abs(v['top_layer'] - v['cad']) <= 0.101 for v in posts.values())
                     and all(v['seat_laid'] is not None and abs(v['seat_laid'] - v['seat_cad']) <= 0.101
                             and v['boss_end_layer'] is not None and abs(v['boss_end_layer'] - v['boss_end_cad']) <= 0.101
                             for v in seats.values())
                     and all(m['covered_layers'][0] == 0 and m['covered_layers'][1] == 0 and m['covered_layers'][2] >= 0.95
                             for m in marks.values()) and keys_ok and hole_ok)
        res['board_pin'] = pin_readback(lay, zs, bed)
        res['ok'] = res['ok'] and res['board_pin']['ok']
    elif name.startswith('keycap-'):
        import keycaps
        import tub as T
        ref = name.split('-', 1)[1]
        C_ = P.KEY_CAP
        S_ = C_['post']
        xc = P.KEY_X[P.BOTTOM_SWITCHES.index(ref)]
        # the icon's recess open for its two layers and closed by the third
        pts_ = [bed(x, y, P.Z_FRONT + C_['t'])[:2] for x, y in _inside_pts(keycaps.icon(ref), 0.1, step=0.1)]
        res['icon_covered_layers'] = [round(_covered(lay[z], pts_), 3) for z in zs[:3]]
        # v6: the post as laid across its crush ribs (at ribs_x, scanned in along Y from both sides) and between them (its
        # own thickness): the ribs are small for a slicer, so their fit is taken as laid. Round 7: read where they bite
        # (CAP_RIB_Z under the tab's face), and the plain post below them (its guide) 3.0 under it
        yc = T.socket_geometry(xc)['y']
        zb = P.Z_FRONT - CAP_RIB_Z
        lz = lay[_layer_at(zs, bed(xc, yc, zb)[2])]

        def across(xx, lz_=None, zz=None):
            lz_ = lz if lz_ is None else lz_
            zz = zb if zz is None else zz
            a, b = bed(xx, yc - 2.5, zz)[:2], bed(xx, yc + 2.5, zz)[:2]
            d0, d1 = _first_cover(lz_, a, b), _first_cover(lz_, b, a)
            return None if d0 is None or d1 is None else round(5.0 - d0 - d1, 3)
        ribs = [across(xc + rx) for rx in S_['ribs_x']]
        res['post_t_ribs_laid'] = ribs
        res['post_t_laid'] = across(xc)
        zg = P.Z_FRONT - 3.0
        res['post_t_guide_laid'] = across(xc + S_['ribs_x'][0], lay[_layer_at(zs, bed(xc, yc, zg)[2])], zg)
        res['post_t_ribs_cad'] = round(S_['t'] + 2 * S_['rib_h'], 3)
        res['post_t_cad'] = S_['t']

        # v6 round 3 (reversible caps): the cap's reach from its post toward each end as laid: the post's centre on its
        # mid-length layer (its faces at the key's centre line, between the ribs) and the plate's ends on its middle layer
        def edge(lz_, y_from, y_to, zz):
            d = _first_cover(lz_, bed(xc, y_from, zz)[:2], bed(xc, y_to, zz)[:2])
            return None if d is None else y_from + math.copysign(d, y_to - y_from)
        f0, f1 = edge(lz, yc - 2.5, yc + 2.5, zb), edge(lz, yc + 2.5, yc - 2.5, zb)
        x0p, x1p, y0p, y1p = keycaps.plan(xc)
        zp = P.Z_FRONT + C_['t'] / 2
        lzp = lay[_layer_at(zs, bed(xc, yc, zp)[2])]
        e0, e1 = edge(lzp, y0p - 1.5, y1p + 1.5, zp), edge(lzp, y1p + 1.5, y0p - 1.5, zp)
        pc = None if None in (f0, f1) else (f0 + f1) / 2
        res['cap_reach'] = dict(post_y_laid=None if pc is None else round(pc, 3), post_y_cad=round(yc, 3),
                                toward_chin=None if None in (pc, e0) else round(pc - e0, 3),
                                toward_hinge=None if None in (pc, e1) else round(e1 - pc, 3),
                                cad=round((y1p - y0p) / 2, 3))
        cr = res['cap_reach']
        reach_ok = all(cr[k] is not None and abs(cr[k] - cr['cad']) <= 0.1 for k in ('toward_chin', 'toward_hinge'))
        res['ok'] = (res['icon_covered_layers'][0] == 0 and res['icon_covered_layers'][1] == 0
                     and res['icon_covered_layers'][2] >= 0.95 and res['post_t_laid'] is not None
                     and all(v is not None and abs(v - res['post_t_ribs_cad']) <= 0.15 for v in ribs) and reach_ok
                     and res['post_t_guide_laid'] is not None and abs(res['post_t_guide_laid'] - S_['t']) <= 0.1)
    elif name == 'slidecover':
        # round 5, the easel: its back prints free of its base in every layer at the fold (print in place), the stop as
        # laid (the strips' ends, where the back's plate lands) and the click as laid (the laps' gap, the bump, the window)
        import slidecover as SC
        k = SC.hinge_geom()
        res.update(kick_readback(lay, dx, dy, part='slidecover-back', band=(k['y_h'] - 14.0, k['y_h'] + 14.0)))
        res['stop_as_laid'] = easel_stop_readback(lay, dx, dy)
        res['click_as_laid'] = click_readback(lay, dx, dy)
        res['ok'] = (res['kick_laid_gap_min_mm'] >= KICK_LAID_GAP_MIN and res['stop_as_laid']['ok']
                     and res['click_as_laid']['ok'])
    elif name == 'back':
        import shape
        import sidekeys
        x0, xi0, xi1, x1 = shape.band_x()
        ym = (P.HUMP_Y + P.OUT_Y1) / 2 + 7.0
        # the -X wall's top (the T cover sits on it), halfway between the hump and the first side key's notch on that wall
        # (v6: the 7.5's old spot, y 73.6, fell in SW7's notch and read its floor), and the thin zone's plate
        y_free = min(sidekeys.notch_span(r)[0] for r, s in P.SIDE_KEYS.items() if s < 0)
        bx, by, _ = bed((x0 + xi0) / 2, (P.HUMP_Y + y_free) / 2)
        res['wall_top_layer'] = _top_at(lay, zs, bx, by)
        res['wall_cad_from_bed'] = round(P.Z_SEAM - P.LID_FLOOR_IN, 3)
        bx, by, _ = bed((P.OUT_X0 + x0) / 2, ym)
        res['thin_top_layer'] = _top_at(lay, zs, bx, by)
        res['thin_cad_from_bed'] = round(P.THIN_T, 3)
        # v6: the side keys' case stops as laid (the shell prints from the seam: both are top surfaces): each notch's floor
        # (the wall's last layer at the notch's middle) and each ledge's top
        import sidekeys
        stops = {}
        for ref in P.SIDE_KEYS:
            g = sidekeys.geometry(ref)
            s = g['side']
            bx, by, _ = bed((g['x_wi'] + g['x_wo']) / 2, g['y'])
            fl = _top_at(lay, zs, bx, by, 0.3)
            bx, by, _ = bed((g['x_tip'] + s * P.SIDE_KEY['ledge_clr'] + g['x_wi']) / 2, g['y'])
            le = _top_at(lay, zs, bx, by, 0.3)
            stops[ref] = dict(floor_laid=fl, floor_cad=round(P.Z_SEAM - g['z_floor'], 3), ledge_laid=le,
                              ledge_cad=round(P.Z_SEAM - g['z_ledge'], 3))
        res['side_key_stops'] = stops
        st_ok = all(v['floor_laid'] is not None and abs(v['floor_laid'] - v['floor_cad']) <= 0.101 and v['ledge_laid'] is not None
                    and abs(v['ledge_laid'] - v['ledge_cad']) <= 0.101 for v in stops.values())
        # the pockets the rods swing out into: the wall's inner face as laid half way down them, from the wall's own face,
        # at three spots along the rod, and the wall still there behind it
        pockets = {}
        for ref in P.SIDE_KEYS:
            g = sidekeys.geometry(ref)
            s = g['side']
            lz = lay[_layer_at(zs, P.Z_SEAM - (g['z_floor'] + g['z_ledge']) / 2)]
            x0_ = (g['x_rod_in'] + g['x_rod_out']) / 2
            deep, wall = [], []
            for oy in (-1.5, 0.0, 1.5):
                d = _first_cover(lz, bed(x0_, g['y'] + oy)[:2], bed(x0_ + s * 3.0, g['y'] + oy)[:2])
                deep.append(None if d is None else round(s * (x0_ + s * d - g['x_wi']), 3))
                wall.append(_covered(lz, [bed(g['x_wi'] + s * (P.SIDE_POCKET[ref] + 0.5), g['y'] + oy)[:2]]))
            pockets[ref] = dict(depth_laid=deep, depth_cad=P.SIDE_POCKET[ref], wall_behind_laid=wall)
        res['side_key_pockets'] = pockets
        st_ok &= len(pockets) == len(P.SIDE_KEYS) and all(
            all(d is not None and abs(d - v['depth_cad']) <= 0.1 for d in v['depth_laid']) and all(v['wall_behind_laid'])
            for v in pockets.values())
        # no loose scrap: nothing is laid where a far post's ring has a piece cut free of the shell (round 8)
        import back as B
        F = P.FAR_PILLAR
        scraps = {}
        for x, y in shape.far_screws():
            for d in (F['d'] + 2 * F['clr'], F['boss_d'] + 2 * F['boss_clr']):
                for p in B.far_post_ring(x, y, d)[1]:
                    c = p.representative_point()
                    scraps[f'{c.x:.1f},{c.y:.1f}'] = round(max(_covered(lay[z], [bed(c.x, c.y)[:2]]) for z in zs), 3)
        res['far_post_scraps_laid'] = scraps
        st_ok &= all(v == 0 for v in scraps.values())
        res['ok'] = (st_ok and res['wall_top_layer'] is not None
                     and abs(res['wall_top_layer'] - res['wall_cad_from_bed']) <= 0.101
                     and res['thin_top_layer'] is not None and abs(res['thin_top_layer'] - res['thin_cad_from_bed']) <= 0.101)
    elif name == 'grip':
        # its top over the middle of the hump (HUMP_RISE from the bed), and each screw's seat (the counterbore's floor)
        bx, by, _ = bed((P.OUT_X0 + P.OUT_X1) / 2 + 7.0, (P.OUT_Y0 + P.HUMP_Y) / 2)
        res['top_layer'] = _top_at(lay, zs, bx, by)
        res['top_cad_from_bed'] = round(P.HUMP_RISE, 3)
        seats = {}
        for x, y in P.SCREWS:
            bx, by, _ = bed(x + (P.M2_HEAD_CB + P.M2_CLEAR) / 4, y)
            seats[f'{x:.1f},{y:.1f}'] = dict(top_layer=_top_at(lay, zs, bx, by, 0.3),
                                             cad=round(P.HUMP_RISE - P.M2_HEAD_CB_DEPTH, 3))
        res['screw_seats'] = seats
        # v6: the H3 / H4 board screws' seats (their counterbores in the grip, as the grip screws')
        import hw
        bseats = {}
        for ref in P.BOARD_SCREW_HOLES:
            x, y = hw.hole(ref)
            bx, by, _ = bed(x + (P.M2_HEAD_CB + P.M2_CLEAR) / 4, y)
            bseats[ref] = dict(top_layer=_top_at(lay, zs, bx, by, 0.3), cad=round(P.HUMP_RISE - P.M2_HEAD_CB_DEPTH, 3))
        res['board_screw_seats'] = bseats
        res['ok'] = (res['top_layer'] is not None and abs(res['top_layer'] - res['top_cad_from_bed']) <= 0.101
                     and all(v['top_layer'] is not None and abs(v['top_layer'] - v['cad']) <= 0.101
                             for v in list(seats.values()) + list(bseats.values())))
    elif name == 'midplate':
        import midplate as M
        S = P.SPRING
        roles = {}
        for x, y, ax, lands in M.spring_layout():
            bx, by, _ = bed(x + (S['L'] / 4 if ax == 'x' else 0), y + (S['L'] / 4 if ax == 'y' else 0))
            got = []
            for z in zs:
                near = [s for s in _near(lay[z], bx, by, 0.5) if _seg_dist(bx, by, [s]) <= 0.35]
                if near:
                    got.append((z, sorted({s[4] for s in near})))
            roles[f'{x:.1f},{y:.1f}'] = got[:3]
        res['spring_strip_first_layers'] = roles
        # the strip sits on the window: its first layer must be bridge lines (or bridging overhang walls), never on air
        res['ok'] = all(v and any(r in ('Bridge', 'Overhang wall') for r in v[0][1]) for v in roles.values())
        # the DNP parts Ian fits: their lead holes open as laid through the whole plate (the lead's own radius)
        import checks as C
        plate = [z for z in zs if z - P.LAYER / 2 < P.MID_T]
        holes = {}
        for ref, pads in C.fitted_pads().items():
            for i, (x, y, r) in enumerate(pads):
                pts = [bed(x, y)[:2]] + [bed(x + r * math.cos(a * math.pi / 4), y + r * math.sin(a * math.pi / 4))[:2]
                                         for a in range(8)]
                holes[f'{ref} lead {i + 1}'] = round(max(_covered(lay[z], pts) for z in plate), 3)
        res['fitted_lead_holes_covered'] = holes
        res['plate_layers'] = len(plate)
        res['ok'] &= bool(plate) and all(v == 0 for v in holes.values())
    return res


def _same(a, b, tol=0.02):
    """Two read-back values alike: numbers within tol, the rest equal, through dicts and lists."""
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(_same(a[k], b[k], tol) for k in a)
    if isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)):
        return len(a) == len(b) and all(_same(u, v, tol) for u, v in zip(a, b))
    if isinstance(a, bool) or isinstance(b, bool):
        return a == b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= tol + 1e-9
    return a == b


def run(parts=None, readback_only=False):
    dest = OUT / 'slice'
    dest.mkdir(parents=True, exist_ok=True)
    pre = None if readback_only else presets(dest)
    prev = json.loads((OUT / 'slice.json').read_text()) if (OUT / 'slice.json').exists() else {}
    out = {}
    for stl in sorted((OUT / 'print').glob('*.stl')):
        if '-inlay-' in stl.stem:                              # v4: the two-colour bodies ride with their parts
            continue
        if parts and stl.stem not in parts:
            if stl.stem in prev:
                out[stl.stem] = prev[stl.stem]
            continue
        if readback_only:
            info = {k: v for k, v in prev.get(stl.stem, {}).items() if k not in ('readback', 'support')}
            g = next((dest / stl.stem).glob('*.gcode'), None)
        else:
            info, g = slice_one(stl, pre, dest / stl.stem)
        if g and (stl.stem in ('tub', 'tub-ls', 'back', 'cover', 'grip', 'midplate', 'slidecover') or stl.stem.startswith('keycap-')):
            try:
                info['readback'] = readback(stl.stem, g)
            except Exception as e:
                info['readback'] = {'error': repr(e)}
        if g:
            import support_read
            try:
                info['support'] = support_read.read(g, _to_cad(stl.stem, layers(g), g=g))
            except Exception as e:
                info['support'] = {'ok': False, 'error': repr(e)}
        out[stl.stem] = info
        print(stl.stem, json.dumps({k: v for k, v in info.items() if k not in ('readback', 'support')}), flush=True)
        if 'readback' in info:
            print('   ', json.dumps(info['readback'])[:1500], flush=True)
        if 'support' in info:
            sp = info['support']
            print('    support', 'ok' if sp.get('ok') else 'FAIL', {k: sp.get(k) for k in ('fails', 'bridged_span_max', 'steep_wall_samples')},
                  json.dumps(sp.get('worst', [])[:3]), flush=True)
    (OUT / 'slice.json').write_text(json.dumps(out, indent=1))
    # the light strip's front plate: the tub's own read-back rows on tub-ls against the tub's (its changes are all at the
    # strip). Informational: tub-ls passes the tub's limits itself (readback()); this says which rows came out the same
    try:
        a_, b_ = out['tub']['readback'], out['tub-ls']['readback']
        diff = {k: dict(tub=a_.get(k), tub_ls=b_.get(k)) for k in LS_SHARED if not _same(a_.get(k), b_.get(k))}
        b_['same_as_tub'] = dict(rows=list(LS_SHARED), tol=0.02, differ=sorted(diff), detail=diff)
        (OUT / 'slice.json').write_text(json.dumps(out, indent=1))
        print('tub-ls vs tub', 'same' if not diff else f'differ: {sorted(diff)}', flush=True)
    except (KeyError, TypeError):
        pass
    # v2: the T cover's home as printed. The back shell sits on the tub's rim and the cover on the back shell's walls, so the
    # cover stands back from CAD by the rim's and the walls' error as laid; its posts then sit that much off the board
    try:
        t, b, c = out['tub']['readback'], out['back']['readback'], out['cover']['readback']
        home = -((t['rim_top_layer'] - t['rim_cad_from_bed']) + (b['wall_top_layer'] - b['wall_cad_from_bed']))
        posts = {r: round(v['top_layer'] - v['cad'] + home, 3) for r, v in c['board_posts'].items()}
        out['as_printed'] = dict(cover_home_dz=round(home, 3), board_posts_vs_board_rear=posts,
                                 note='cover_home_dz < 0: the T cover sits that far behind CAD; a post value > 0 presses '
                                      'into the board (the board then rests on the tub\'s H3/H4 bosses and the springs)')
        # v3: the screws' heads sit on the grip's seats, the grip on the cover: the thread each screw forms as laid
        try:
            import tub as T
            gr = out['grip']['readback']
            sc = T.screw_geometry()[2]
            th = {}
            for k, v in gr['screw_seats'].items():
                d = home - (v['top_layer'] - v['cad'])            # + : the head (and the tip) sit nearer the front
                th[k] = dict(thread=round(sc['thread'] + d, 3), thread_cover_0p3_open=round(sc['thread_open_0p3'] + d, 3),
                             tip_to_pilot_end=round(sc['tip_to_pilot_end'] - d, 3))
            out['as_printed']['screws'] = th
            out['as_printed']['screws_ok'] = all(v['thread_cover_0p3_open'] >= P.THREAD_MIN and v['tip_to_pilot_end'] >= 0.3
                                                 for v in th.values())
        except (KeyError, TypeError):
            pass
        # v4: the far screws' heads sit on the cover's seats (as laid), the cover at its home as printed. Round 7: the
        # boss's end against the pillar's end as laid (the cover at its home): >= 0 the boss bears on the pillar (the
        # compression column); a little more and the cover's far corners stand that proud until the screw draws them
        try:
            import shape
            st = shape.far_stack()
            fth = {}
            for k, v in c['far_seats'].items():
                d = home + (v['seat_laid'] - v['seat_cad'])            # + : the head (and the tip) sit nearer the front
                fth[k] = dict(thread=round(st['thread'] + d, 3), thread_cover_0p3_open=round(st['thread'] - 0.3 + d, 3),
                              tip_to_pilot_end=round(st['tip_to_pilot_end'] - d, 3))
                pe = t['far_pillar_end_layer'].get(k)
                if pe is not None and v.get('boss_end_layer') is not None:
                    fth[k]['boss_meets_pillar_mm'] = round((P.Z_BACK + v['boss_end_layer'] + home) - (P.Z_FRONT - pe), 3)
            out['as_printed']['far_screws'] = fth
            out['as_printed']['far_screws_ok'] = all(v['thread_cover_0p3_open'] >= P.THREAD_MIN and v['tip_to_pilot_end'] >= 0.3
                                                     and FAR_MEET[0] <= v.get('boss_meets_pillar_mm', -9) <= FAR_MEET[1]
                                                     for v in fth.values())
        except (KeyError, TypeError):
            pass
        # v6: the board screws (H3 / H4): the head on its seat in the grip as laid, the grip on the cover at its home: how
        # far the tip stands short of the tub's locating bore's floor as laid (>= 0.3); the thread is the post's pilot
        try:
            import lid
            st = lid.board_screw_stack()
            gr = out['grip']['readback']['board_screw_seats']
            tb = out['tub']['readback']['board_screw_bores']
            bs = {}
            for ref, v in gr.items():
                d = home - (v['top_layer'] - v['cad'])                # + : the head (and the tip) sit nearer the front
                bore_err = tb[ref]['floor_layer'] - tb[ref]['cad']     # + : a thicker floor, the bore's end nearer the back
                bs[ref] = dict(tip_to_bore_end=round(st['tip_to_bore_end'] - d - bore_err, 3), thread=st['thread'])
            out['as_printed']['board_screws'] = bs
            out['as_printed']['board_screws_ok'] = all(v['tip_to_bore_end'] >= 0.3 and v['thread'] >= P.THREAD_MIN
                                                       for v in bs.values())
        except (KeyError, TypeError):
            pass
        # v6: the key caps' crush ribs in their sockets as laid: (the post across its ribs - the socket's section) / 2 a
        # side, within CAP_RIB_FIT (a press fit a thumb makes, not a loose one). v6 round 3: reversible caps: either way
        # round, the cap's longer reach from its post (as laid) against the tub's room from the socket (as laid): to the
        # plate past the slit at the free end (>= CAP_PLATE_CLR) and to the end of the tab's rigid part (>= CAP_RIGID_CLR)
        try:
            tbs = out['tub']['readback']['sockets']
            fit = {}
            for ref in P.BOTTOM_SWITCHES:
                kc = out[f'keycap-{ref}']['readback']
                sk = tbs[f"x{P.KEY_X[P.BOTTOM_SWITCHES.index(ref)]:.1f}"]
                ribs = [r for r in kc['post_t_ribs_laid'] if r is not None]
                st_ = sk.get('t_laid_at_ribs') or sk['t_laid']
                fit[ref] = dict(rib_interference_a_side=round((min(ribs) - st_) / 2, 3) if ribs and st_ else None,
                                post_clearance_a_side=round((sk['t_laid'] - kc['post_t_laid']) / 2, 3)
                                if kc['post_t_laid'] and sk['t_laid'] else None)
                cr = kc.get('cap_reach', {})
                if None not in (cr.get('toward_chin'), cr.get('toward_hinge'), sk.get('y_laid'), sk.get('plate_edge_laid'),
                                sk.get('rigid_end_laid')):
                    reach = max(cr['toward_chin'], cr['toward_hinge'])
                    fit[ref].update(reach_either_way=round(reach, 3),
                                    to_plate_at_free_end=round(sk['y_laid'] - sk['plate_edge_laid'] - reach, 3),
                                    to_rigid_end=round(sk['rigid_end_laid'] - sk['y_laid'] - reach, 3))
            out['as_printed']['key_caps'] = fit
            out['as_printed']['key_caps_ok'] = all(v['rib_interference_a_side'] is not None
                                                   and CAP_RIB_FIT[0] <= v['rib_interference_a_side'] <= CAP_RIB_FIT[1]
                                                   and v.get('to_plate_at_free_end') is not None
                                                   and v['to_plate_at_free_end'] >= P.CAP_PLATE_CLR
                                                   and v.get('to_rigid_end') is not None and v['to_rigid_end'] >= CAP_RIGID_CLR
                                                   for v in fit.values())
        except (KeyError, TypeError):
            pass
        # v6: the USB plug against the bezel's hole as laid, the cover at its home, at both J1 heights (each seated
        # J1_SEAT_DZ nearer the board, the board on its posts) with the board anywhere in its play along Y
        try:
            hh = c['usb_hole']
            U = P.USB_PLUG
            sl_ = P.BOARD_SCREW['slack']
            y0, y1 = hh['y_laid']
            z0, z1 = hh['z_laid'][0] + home, hh['z_laid'][1] + home
            fl = {}
            for rev, za in (('rev1.0', P.J1_Z + P.J1_SEAT_DZ + P.BOARD_DZ),
                            ('rev1.02', P.J1_Z + P.J1_REV102_DZ + P.J1_SEAT_DZ + P.BOARD_DZ)):
                fl[rev] = dict(y_minus=round((P.J1_Y - U['w'] / 2 - sl_) - y0, 3), y_plus=round(y1 - (P.J1_Y + U['w'] / 2 + sl_), 3),
                               z_minus=round((za - U['h'] / 2) - z0, 3), z_plus=round(z1 - (za + U['h'] / 2), 3))
            out['as_printed']['usb_fit'] = fl
            # the hole's top in print (+z) is its first layer over air: one free bead, round and sagging (USB_ROOF_ALLOW)
            out['as_printed']['usb_roof_min'] = round(P.USB_FIT_MIN + P.USB_ROOF_ALLOW, 3)
            out['as_printed']['usb_fit_ok'] = all(min(v.values()) >= P.USB_FIT_MIN - 1e-9
                                                  and v['z_plus'] >= P.USB_FIT_MIN + P.USB_ROOF_ALLOW - 1e-9 for v in fl.values())
        except (KeyError, TypeError):
            pass
        (OUT / 'slice.json').write_text(json.dumps(out, indent=1))
        print('as printed', json.dumps(out['as_printed']))
    except (KeyError, TypeError):
        pass
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    rb = '--readback-only' in args
    args = [a for a in args if a != '--readback-only']
    run(args or None, readback_only=rb)
