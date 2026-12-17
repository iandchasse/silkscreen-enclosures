"""The two-colour switch, read back from the plate files (v4; Ian: "add branding similar to the 4.26"/3.68" design, and do
the same thing with mutli-filament printing setups"). The 4.26's configs_slice.logo_switch, for the Oasis's plate files:
every inlay (the T cover's wordmark and icon, each key cap's icon, v5: the slide cover's wordmark and icon) is a modifier
part with no setting, so the file prints in
one colour as shipped (OFF), and the user's two clicks per inlay in OrcaSlicer (Change type -> Part, then filament 2) make
it two colours (ON). For each plate file (cc2 and generic, each size) and each plate that carries inlays:

  file      the inlays are modifier parts with a name and a place and no setting (not even a filament); two filaments; the
            prime tower off (make_plates.INLAY_NAMES says why)
  OFF       slices (the file as shipped, one plate a run as the control and ON are), prints in filament 1 only, and is the
            no-inlay control: the same file with the inlay parts removed, sliced, has the same extrusion object by object,
            role by role, layer by layer (a difference counts if a second slice of both repeats it: off_vs_control)
  ON        a copy with the parts switched as the GUI does it (subtype normal_part, extruder 2) slices; it prints in both
            filaments with no tower; filament 2 only in the inlays' two layers, its lines only inside the inlays, covering
            each glyph; no filament-1 line inside a glyph

The inlays' places on the bed come from plates3mf.lay_out (the layout the file was written with; each inlay is in its
part's print frame, its part neither turned nor spun): a wrong frame can only make the read-back fail. The limits are the
4.26's (configs_slice TWO_*, OFF_*). --wrong reads the ON G-code against the inlays moved 1 mm: it must FAIL.

    python -B src/inlay_switch.py [--size 576|750] [--printer cc2|generic] [--wrong]
-> out/<size>/inlay_switch.json, and the G-code in out/plates/<size>-plates/switch/.
"""
import argparse
import json
import re
import sys
import zipfile
from pathlib import Path

import numpy as np
import shapely
import shapely.affinity as sa
import trimesh
from shapely.geometry import LineString
from shapely.ops import unary_union

import plates3mf as PM

MP = PM.MP
ROOT = PM.ROOT
TWO_COVER = (0.80, 0.85)        # share of all the inlays' area that filament-2 lines cover, layer 1 and layer 2 (the 4.26's)
EXPECTED_INLAYS = 8             # the T cover's wordmark and icon, the four key caps' icons, (v5) the slide cover's two; and
#                                 the light strip's plate 6 (when built) four more, its key caps' icons: expected_inlays()
TWO_COVER_PIECE = (0.65, 0.65)  # ... and of each piece (a glyph, an icon)
KEY_ICON_COVER = 0.83           # round 7 (Ian: the key caps' icons "too small to print right as the infill layer for
#                                 multimaterial"): each key cap's icon, both layers. His Dec 13 job laid every round-6 icon
#                                 as one closed loop one bead wide (0.38-0.50): the arrowheads hollow (77 % here), the 0.7
#                                 strokes collapsed into a line (cover cannot see that: round 6's OK covered 93 %; the CAD
#                                 rule checks.keycap_icons, strokes >= 1.0, is the gate for it). Round 7's lay an outer
#                                 loop and gap infill or an inner wall (CC2), or a loop widened to fill the stroke: 86-92 %
TWO_ZMAX = 0.45                 # filament 2 in the first two layers only (the inlays are 0.4 deep)
TWO_GROW = 0.1                  # filament 2's line centres inside the inlays grown by this ...
TWO_OUTSIDE_MM = 0.2            # ... with at most this much line length outside
TWO_SHRINK = 0.15               # no filament-1 line inside a glyph shrunk by this: at most TWO_T0_MAX of its area
TWO_T0_MAX = 0.02
OFF_E_TOL = 0.3                 # OFF against the control: no (object, role, layer) bucket of extrusion differs by more (mm of E),
OFF_FIL_TOL = 0.1               # the filament in all by more (mm, plus 5e-5 of it), the time by more than OFF_TIME_TOL s
OFF_TIME_TOL = 10
NOT_PART = ('Custom', 'Skirt', 'Prime tower', 'Wipe tower')
SUPPORT = ('Support', 'Support interface', 'Support transition')
INLAY_PART = re.compile(r'    <part id="(\d+)" subtype="(modifier_part|normal_part)">\n      <metadata key="name" value="([^"]*)"/>\n'
                        r'((?:      <metadata key="[^"]*" value="[^"]*"/>\n)*)      <mesh_stat [^>]*/>\n    </part>\n')


def expected_inlays(size):
    """EXPECTED_INLAYS, and plate 6's four when the light strip's front is built (out/<size>/print/tub-ls.stl)."""
    return EXPECTED_INLAYS + (4 if (ROOT / 'out' / size / 'print' / 'tub-ls.stl').exists() else 0)


def _offset(text):
    m = re.search(r'^; extruder_offset = (-?[\d.]+)x(-?[\d.]+)', text, re.M)
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)


def tool_lines(path, zmax=TWO_ZMAX):
    """-> (lines, layers, changes): lines [(z, tool, role, (x, y), (x2, y2), width)] of every extruding move up to zmax, in the
    plate's bed frame (the extruder offset added back: the CC2 profile's 0x1.5); layers {tool: sorted z it extrudes part
    lines in}; changes: the tool-change lines."""
    t = path.read_text(errors='ignore')
    ox, oy = _offset(t)
    lines, layers, changes = [], {}, 0
    tool, role, z, w, x, y = 0, None, 0.0, 0.42, 0.0, 0.0
    for line in t.splitlines():
        if line.startswith(';TYPE:'):
            role = line[6:].strip()
        elif line.startswith(';Z:'):
            z = float(line[3:])
        elif line.startswith(';WIDTH:'):
            w = float(line[7:])
        elif re.match(r'T\d+\s*$', line):
            tool = int(line[1:])
            changes += 1
        elif line.startswith(('G1 ', 'G0 ')):
            v = {q[0]: float(q[1:]) for q in line.split(';')[0].split()[1:] if q[0] in 'XYE' and len(q) > 1}
            nx, ny = v.get('X', x), v.get('Y', y)
            if line[:2] == 'G1' and v.get('E', 0.0) > 0 and (nx, ny) != (x, y) and role not in (None, 'Custom'):
                if role not in NOT_PART:
                    layers.setdefault(tool, set()).add(round(z, 3))
                if z <= zmax:
                    lines.append((round(z, 3), tool, role, (x + ox, y + oy), (nx + ox, ny + oy), w))
            x, y = nx, ny
    return lines, {k: sorted(v) for k, v in layers.items()}, changes


def buckets(path):
    """The extrusion as {(object, role, z or 'z>1'): mm of E} and the header's {'time': s, 'filament_mm': mm}."""
    t = path.read_text(errors='ignore')
    out, obj, role, z = {}, None, None, 0.0
    for line in t.splitlines():
        if line.startswith(';TYPE:'):
            role = line[6:].strip()
        elif line.startswith(';Z:'):
            z = float(line[3:])
        elif line.startswith('; printing object '):
            obj = line[18:].split(' id:')[0]
        elif line.startswith('; stop printing object'):
            obj = None
        elif line.startswith('G1 ') and ' E' in line and ('X' in line or 'Y' in line):
            m = re.search(r' E(-?[\d.]+)', line.split(';')[0])
            if m and float(m.group(1)) > 0:
                k = (obj, role, z if z <= 1.0 else 'z>1')
                out[k] = out.get(k, 0.0) + float(m.group(1))
    m = re.search(r'estimated printing time \(normal mode\) = (?:(\d+)d )?(?:(\d+)h )?(?:(\d+)m )?(\d+)s', t)
    secs = sum(int(g or 0) * f for g, f in zip(m.groups(), (86400, 3600, 60, 1))) if m else None
    m = re.search(r'^; filament used \[mm\] = ([\d., ]+?)\s*$', t, re.M)
    return out, {'time': secs, 'filament_mm': round(sum(float(v) for v in m.group(1).split(',')), 2) if m else None}


def section(mesh, z):
    """The filled polygons of a mesh at height z (each closed loop's even-odd XOR: a loop in a loop is a hole)."""
    sec = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return []
    flat, _ = (getattr(sec, 'to_2D', None) or sec.to_planar)(to_2D=np.eye(4), check=False)
    xor = None
    for q in flat.polygons_closed:
        q = q if q.is_valid else q.buffer(0)
        xor = q if xor is None else xor.symmetric_difference(q)
    if xor is None or xor.is_empty:
        return []
    return [g for g in getattr(xor, 'geoms', [xor]) if g.geom_type == 'Polygon' and g.area > 0.02]


def inlays_on_bed(size, printer):
    """{plate number: [(object name, inlay name, mesh in the plate's bed frame)]}: plates3mf's own layout."""
    out = {}
    for n, (name, parts) in enumerate(PM.lay_out(size, printer), start=1):
        for p in parts:
            for iname, m in p.inlays:
                v = np.array(m.vertices) + p.mesh.bounds[0]
                out.setdefault(n, []).append((p.name, iname, trimesh.Trimesh(v, np.array(m.faces), process=False)))
    return out


def variant(src, dest, how):
    """A copy of the plate file with its inlay parts changed: 'control' removes them (the parts and their components),
    'on' does what OrcaSlicer's GUI writes for Change type -> Part and filament 2. -> the parts found."""
    with zipfile.ZipFile(src) as zi:
        items = [(it, zi.read(it.filename)) for it in zi.infolist()]
    found, out = [], []
    for it, data in items:
        if it.filename == 'Metadata/model_settings.config':
            text = data.decode('utf-8')
            found = [f for f in INLAY_PART.findall(text) if f[1] == 'modifier_part']
            mod = lambda m: m.group(0) if m.group(2) != 'modifier_part' else (
                '' if how == 'control' else m.group(0).replace('subtype="modifier_part"', 'subtype="normal_part"')
                .replace('      <mesh_stat', '      <metadata key="extruder" value="2"/>\n      <mesh_stat'))
            data = INLAY_PART.sub(mod, text).encode('utf-8')
        out.append((it, data))
    if how == 'control' and found:
        ids = '|'.join(f[0] for f in found)
        out = [(it, re.sub(r'    <component [^>]*objectid="(%s)"[^>]*/>\n' % ids, '', d.decode('utf-8')).encode('utf-8')
                if it.filename == '3D/3dmodel.model' else d) for it, d in out]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dest, 'w') as zo:
        for it, data in out:
            zinfo = zipfile.ZipInfo(it.filename, it.date_time)
            zinfo.compress_type = zipfile.ZIP_DEFLATED
            zinfo.external_attr = it.external_attr
            zo.writestr(zinfo, data)
    return found


def slice_plate(f, n, dest):
    import subprocess
    dest.mkdir(parents=True, exist_ok=True)
    for g in dest.glob('*.gcode'):
        g.unlink()
    r = subprocess.run([str(MP.ORCA), '--slice', str(n), '--outputdir', str(dest), str(f)], capture_output=True, text=True,
                       timeout=1800, cwd=dest)
    return r, dest / f'plate_{n}.gcode'


def read_on(g, inl, shift=(0.0, 0.0)):
    """The ON G-code against the inlays (moved by shift for --wrong) -> (verdicts {what: (ok, value)}, coverage)."""
    v = {}
    lines, _, changes = tool_lines(g)
    _, layers_all, _ = tool_lines(g, zmax=1e9)
    text = g.read_text(errors='ignore')
    v['both filaments (T0 and T1)'] = (set(layers_all) == {0, 1} and changes >= 2, {'tools': sorted(layers_all), 'changes': changes})
    v['no prime tower'] = (';TYPE:Prime tower' not in text and ';TYPE:Wipe tower' not in text, None)
    sup = sorted({t for z, t, ro, a, b, w in tool_lines(g, zmax=1e9)[0] if ro in SUPPORT})
    v['no support line in filament 2'] = (sup in ([], [0]), sup)
    t1z = layers_all.get(1, [])
    zs = sorted({z for z, t, ro, a, b, w in lines if ro not in NOT_PART})[:2]
    v[f'filament 2 in the first two layers only ({", ".join(f"{z:g}" for z in zs)})'] = (bool(t1z) and max(t1z) <= TWO_ZMAX, t1z)
    per = {}
    for k, z in enumerate(zs):
        for oname, iname, m in inl:
            for i, p in enumerate(sorted(section(m, z - 0.1), key=lambda q: (round(q.centroid.x, 1), round(q.centroid.y, 1)))):
                per.setdefault((oname, iname.split(':')[0], i), [None, None])[k] = sa.translate(p, *shift)
    allg = unary_union([p for ps in per.values() for p in ps if p is not None])
    seg1 = [(a, b, w) for z, t, ro, a, b, w in lines if t == 1 and ro not in NOT_PART]
    cl = unary_union([LineString([a, b]) for a, b, _ in seg1]) if seg1 else shapely.Polygon()
    outside = cl.difference(allg.buffer(TWO_GROW)).length if seg1 else 0.0
    v[f'filament 2 only inside the inlays (line centres within {TWO_GROW}; <= {TWO_OUTSIDE_MM} mm outside)'] = (
        bool(seg1) and outside <= TWO_OUTSIDE_MM, round(outside, 3))
    cover = {}
    for key, ps in per.items():
        row = []
        for k, z in enumerate(zs):
            p = ps[k]
            if p is None:
                row.append(None)
                continue
            ss = [(a, b, w) for zz, t, ro, a, b, w in lines if t == 1 and zz == z and ro not in NOT_PART]
            c = unary_union([LineString([a, b]).buffer(w / 2, cap_style=2, join_style=2) for a, b, w in ss]) if ss else shapely.Polygon()
            row.append(round(c.intersection(p).area / p.area, 3))
        cover[f'{key[0]}: {key[1]} #{key[2] + 1}'] = {'mm2': round((ps[0] or ps[1]).area, 2), 'layer1': row[0], 'layer2': row[1]}
    weak = {k: c for k, c in cover.items() if any(c[f'layer{i}'] is not None and c[f'layer{i}'] < TWO_COVER_PIECE[i - 1] for i in (1, 2))}
    whole = []
    for i in (1, 2):
        deep = [c for c in cover.values() if c[f'layer{i}'] is not None]
        tot = sum(c['mm2'] for c in deep)
        whole.append(round(sum(c['mm2'] * c[f'layer{i}'] for c in deep) / tot, 3) if tot else 0.0)
    v[f'filament 2 covers the inlays (all >= {TWO_COVER[0]:.0%} / {TWO_COVER[1]:.0%}; each of the {len(cover)} pieces '
      f'>= {TWO_COVER_PIECE[0]:.0%} / {TWO_COVER_PIECE[1]:.0%})'] = (
        bool(cover) and not weak and whole[0] >= TWO_COVER[0] and whole[1] >= TWO_COVER[1],
        {'all': whole, 'least': [min((c[f'layer{i}'] for c in cover.values() if c[f'layer{i}'] is not None), default=None)
                                 for i in (1, 2)], 'weak': weak})
    caps = {k: c for k, c in cover.items() if 'key cap' in k}
    if caps:
        low = {k: c for k, c in caps.items() if any(c[f'layer{i}'] is None or c[f'layer{i}'] < KEY_ICON_COVER for i in (1, 2))}
        v[f'round 7: each key cap icon >= {KEY_ICON_COVER:.0%} filament 2 on both its layers'] = (
            not low, {'least': [min(c[f'layer{i}'] or 0 for c in caps.values()) for i in (1, 2)], 'low': low})
    inside = area = 0.0
    for k, z in enumerate(zs):
        shr = unary_union([ps[k].buffer(-TWO_SHRINK) for ps in per.values() if ps[k] is not None])
        if shr.is_empty:
            continue
        t0 = [(a, b, w) for zz, t, ro, a, b, w in lines if t == 0 and ro not in NOT_PART and zz == z]
        c = unary_union([LineString([a, b]).buffer(w / 2, cap_style=2, join_style=2) for a, b, w in t0]) if t0 else shapely.Polygon()
        inside += c.intersection(shr).area
        area += shr.area
    share = inside / area if area else 0.0
    v[f'no filament-1 line inside a glyph shrunk {TWO_SHRINK} (<= {TWO_T0_MAX:.0%} of its area)'] = (share <= TWO_T0_MAX, round(share, 4))
    return v, cover


def off_vs_control(g_off, g_ctl):
    """(same, numbers): the OFF G-code against the no-inlay control's, bucket by bucket. OrcaSlicer's CLI is not
    bit-repeatable: on 2026-12-11 one whole-file run in six of the same 3MF bytes laid about 1 % more internal solid
    infill on plates 1 and 5, scattered over 24 inner layers (every wall identical, nothing in the inlays' two layers), so
    run() counts a difference only if a second slice of both repeats it (an inlay that changes the print repeats)."""
    b_off, h_off = buckets(g_off)
    b_ctl, h_ctl = buckets(g_ctl)
    diff = {k: round(b_off.get(k, 0.0) - b_ctl.get(k, 0.0), 3) for k in set(b_off) | set(b_ctl)
            if abs(b_off.get(k, 0.0) - b_ctl.get(k, 0.0)) > OFF_E_TOL}
    dt = abs(h_off['time'] - h_ctl['time'])
    dfil = abs(h_off['filament_mm'] - h_ctl['filament_mm'])
    same_layers = sorted({k[2] for k in b_off if k[2] != 'z>1'}) == sorted({k[2] for k in b_ctl if k[2] != 'z>1'})
    ok = dt <= OFF_TIME_TOL and dfil <= OFF_FIL_TOL + 5e-5 * h_ctl['filament_mm'] and same_layers and not diff
    return ok, {'time_s': [h_off['time'], h_ctl['time']], 'filament_mm': [h_off['filament_mm'], h_ctl['filament_mm']],
                'buckets_apart': [[list(map(str, k)), d] for k, d in sorted(diff.items(), key=lambda kv: -abs(kv[1]))[:5]]}


def run(size, printer, wrong=False):
    rows, info = [], {}

    def verdict(what, ok, value=None):
        rows.append({'check': what, 'ok': bool(ok), **({'value': value} if value is not None else {})})
        print(f'  {"ok  " if ok else "FAIL"} {what}' + (f': {value}' if value is not None else ''), flush=True)

    f = PM.DEST[printer] / PM.OUT_NAME.format(size)
    tag = f'{size} {printer}'
    print(tag, flush=True)
    with zipfile.ZipFile(f) as z:
        ms = z.read('Metadata/model_settings.config').decode('utf-8')
        ps = json.loads(z.read('Metadata/project_settings.config'))
    parts = [q for q in INLAY_PART.findall(ms) if q[1] == 'modifier_part']
    plain = all(re.findall(r'key="([^"]*)"', q[3]) == ['matrix'] for q in parts)
    inl = inlays_on_bed(size, printer)
    n_inl = sum(len(x) for x in inl.values())
    verdict(f'{tag}: the {len(parts)} inlays are modifier parts with a name and a place and no setting (not even a filament)',
            len(parts) == n_inl == expected_inlays(size) and plain, [(q[2][:24], re.findall(r'key="([^"]*)"', q[3])) for q in parts])
    verdict(f'{tag}: two filaments, the prime tower off', len(ps['filament_colour']) == 2 and ps['enable_prime_tower'] == '0',
            {k: ps[k] for k in ('filament_colour', 'enable_prime_tower')})
    base = ROOT / 'out' / 'plates' / f'{size}-plates'
    work = base / 'switch'
    ctl, on = work / f'{printer}-control.3mf', work / f'{printer}-on.3mf'
    variant(f, ctl, 'control')
    variant(f, on, 'on')
    for n, objs in sorted(inl.items()):
        what = f'{tag} plate {n} ({", ".join(sorted({o for o, _, _ in objs}))})'
        # OFF sliced as the control and ON are, one plate a run: not plates3mf's G-code (the whole file in one run), see
        # off_vs_control
        r, g_off = slice_plate(f, n, work / f'{printer}-off-{n}')
        _, lay_off, _ = tool_lines(g_off, zmax=1e9)
        txt = g_off.read_text(errors='ignore')
        verdict(f'{what}: OFF prints in filament 1 only, no prime tower', set(lay_off) == {0} and ';TYPE:Prime tower' not in txt, sorted(lay_off))
        r, g_ctl = slice_plate(ctl, n, work / f'{printer}-control-{n}')
        verdict(f'{what}: the no-inlay control slices', r.returncode == 0 and g_ctl.exists(), r.returncode)
        if g_ctl.exists():
            same, val = off_vs_control(g_off, g_ctl)
            if not same:
                _, g_off2 = slice_plate(f, n, work / f'{printer}-off-{n}-again')
                _, g_ctl2 = slice_plate(ctl, n, work / f'{printer}-control-{n}-again')
                same, val2 = off_vs_control(g_off2, g_ctl2)
                val = {'first': val, 'again': val2}
            verdict(f'{what}: OFF is the no-inlay control (time within {OFF_TIME_TOL} s, filament within {OFF_FIL_TOL} mm, the same '
                    f'layers, no object/role/layer bucket {OFF_E_TOL} mm of E apart; a difference counts if a second slice of both '
                    f'repeats it)', same, val)
        r, g_on = slice_plate(on, n, work / f'{printer}-on-{n}')
        verdict(f'{what}: ON (Change type -> Part, filament 2) slices', r.returncode == 0 and g_on.exists(), r.returncode)
        if not g_on.exists():
            info[what] = {'stderr': (r.stderr or '')[-400:]}
            continue
        v, cover = read_on(g_on, objs, shift=(1.0, 0.0) if wrong else (0.0, 0.0))
        for k, (ok, val) in v.items():
            verdict(f'{what}: ON, {k}', ok, val)
        h_on = buckets(g_on)[1]
        info[what] = {'on_gcode': g_on.relative_to(ROOT).as_posix(), 'coverage': cover, 'on': h_on,
                      'off': buckets(g_off)[1]}
    return rows, info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', choices=PM.SIZES)
    ap.add_argument('--printer', choices=('cc2', 'generic'))
    ap.add_argument('--wrong', action='store_true', help='the inlays moved 1 mm: the read-back must FAIL')
    a = ap.parse_args()
    ok = True
    for size in ([a.size] if a.size else PM.SIZES):
        allrows, allinfo = [], {}
        for printer in ([a.printer] if a.printer else ('cc2', 'generic')):
            rows, info = run(size, printer, a.wrong)
            allrows += rows
            allinfo.update(info)
        ok &= all(r['ok'] for r in allrows)
        if not a.wrong:
            (ROOT / 'out' / size / 'inlay_switch.json').write_text(json.dumps({'rows': allrows, 'info': allinfo}, indent=1, default=str))
        print(f'{size}: {sum(r["ok"] for r in allrows)} / {len(allrows)} pass', flush=True)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
