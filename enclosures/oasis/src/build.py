"""Build one size (OASIS_SIZE = 576 or 750): every part, the hardware it holds, the exports, the checks, the pictures.

  out/<size>/stl/      board frame, every part and the hardware (the checks and pictures read these)
  out/<size>/step/     Ian's plate frame (overlays hardware/plates/top-plate-<size>.step in Onshape), one STEP per part,
                       and assembly.step with everything in place
  out/<size>/print/    each printed part in its print orientation, on the bed (z 0), as STL
  out/<size>/report.json   the numbers: params, the joint, the tub's screws and keys, the midplate's springs, the lid's
                           USB tunnel, the side keys, and every check (checks.py)

python -B src/build.py [--no-checks] [--no-pictures]
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

import cadquery as cq

import params as P

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / P.SIZE


def _export_stl(wp, path, tol=0.02, ang=0.15):
    path.parent.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(wp, str(path), tolerance=tol, angularTolerance=ang)


def _to_plate(wp):
    return wp.translate((P.X0B, P.Y0B, -P.LIP))


def parts():
    """{name: (Workplane, print_transform)}: the printed parts in the board frame, assembled; the transform puts one on
    the bed as it prints. v2: the back shell (inner face down) and the T cover (outside face down) replace the lid.
    v4: no cranks, rod or gate (Ian's rod keys); the four snap-on key caps."""
    import tub, back, cover, grip, midplate, keycaps
    t0 = time.time()
    out = {}
    out['tub'] = (tub.build(), 'face_down')
    print(f'  tub {time.time() - t0:.0f}s', flush=True)
    out['back'] = (back.build(), 'face_down')                 # its bed is the seam: the same half turn as the tub's
    print(f'  back shell {time.time() - t0:.0f}s', flush=True)
    out['cover'] = (cover.build(), 'as_is')                   # v6: the side keys are its tabs, printed in place
    print(f'  T cover {time.time() - t0:.0f}s', flush=True)
    out['grip'] = (grip.build(), 'face_down')                 # v3: its face on the T cover onto the bed
    out['midplate'] = (midplate.build(), 'face_down')
    print(f'  midplate {time.time() - t0:.0f}s', flush=True)
    for ref in P.BOTTOM_SWITCHES:
        out[f'keycap-{ref}'] = (keycaps.cap(ref), f'keycap:{ref}')
    print(f'  small parts {time.time() - t0:.0f}s', flush=True)
    return out


def inlays():
    """{part: {name: Workplane}} (v4): the second-colour bodies, board frame: the T cover's wordmark and icon, each key
    cap's icon. export() writes them in their part's print frame (print/<part>-inlay-<name>.stl)."""
    import logo, keycaps
    out = {'cover': logo.inlays()}
    for ref in P.BOTTOM_SWITCHES:
        out[f'keycap-{ref}'] = {'icon': keycaps.inlay(ref)}
    return out


def hardware():
    """{name: Workplane}: what the case holds, board frame: the board (every part), the glass, the FPC tail, the cell."""
    import hw, panel
    out = {'board': cq.Workplane(obj=hw.all_hardware()), 'glass': panel.glass(), 'fpc': panel.fpc_solid()}
    try:
        import trimesh
        m = trimesh.load(str(ROOT / 'hardware' / 'board' / 'battery-connected-mm.stl'))
        b = m.bounds
        bx, by, bz = P.BATT['x'], P.BATT['y'], P.BATT['z']
        m.apply_translation([bx[0] - b[0][0], by[0] - b[0][1], bz[0] - b[0][2]])
        out['battery_mesh'] = m
    except Exception as e:                                     # the cell's model is only for the pictures
        print('battery model:', e)
    return out


def _pose_rot(how):
    """The print pose's rotation: (axis, degrees) or None."""
    if how == 'face_down' or how.startswith('cap:') or how.startswith('keycap:'):
        return ((1, 0, 0), 180)
    return None


def print_pose(wp, how, ref_wp=None):
    """wp turned and moved onto the bed as `how` prints it. ref_wp: place wp as its parent part (ref_wp) lands (an
    inlay rides with its part)."""
    rot = _pose_rot(how)
    g = wp.rotate((0, 0, 0), *rot) if rot else wp
    r = ref_wp.rotate((0, 0, 0), *rot) if (rot and ref_wp is not None) else (ref_wp if ref_wp is not None else g)
    from geom import tight_box
    bb = tight_box(r)          # not BoundingBox(): an exported (meshed) shape's box is padded by the mesh's deflection
    return g.translate((-bb.xmin, -bb.ymin, -bb.zmin))


def export(ps, hwr, inl=None):
    for d in ('stl', 'print', 'step'):                       # v1's lid, v3's cranks / gate / rod, v4's side keys are gone
        if not (OUT / d).exists():
            continue
        for pat in ('lid.*', 'crank-*', 'gate.*', 'rod.*', 'cranks.*', 'sidekey-*'):
            for f in (OUT / d).glob(pat):
                f.unlink()
    for name, (wp, how) in ps.items():
        _export_stl(wp, OUT / 'stl' / f'{name}.stl')
        _export_stl(print_pose(wp, how), OUT / 'print' / f'{name}.stl')
        (OUT / 'step').mkdir(parents=True, exist_ok=True)
        cq.exporters.export(_to_plate(wp), str(OUT / 'step' / f'{name}.step'))
    for part, bodies in (inl or {}).items():
        wp, how = ps[part]
        for n, b in bodies.items():
            _export_stl(b, OUT / 'stl' / f'{part}-inlay-{n}.stl', tol=0.01, ang=0.1)
            _export_stl(print_pose(b, how, ref_wp=wp), OUT / 'print' / f'{part}-inlay-{n}.stl', tol=0.01, ang=0.1)
    for name, wp in hwr.items():
        if name == 'battery_mesh':
            wp.export(str(OUT / 'stl' / 'battery.stl'))
            continue
        _export_stl(wp, OUT / 'stl' / f'{name}.stl', tol=0.03, ang=0.25)
    # the assembly, in Ian's plate frame
    asm = cq.Assembly(name=f'silkscreen-oasis-{P.SIZE}')
    col = {'tub': (0.85, 0.83, 0.78), 'back': (0.80, 0.78, 0.72), 'cover': (0.70, 0.68, 0.62), 'grip': (0.66, 0.64, 0.58),
           'midplate': (0.55, 0.62, 0.75)}
    for name in ('tub', 'back', 'cover', 'grip', 'midplate'):
        asm.add(_to_plate(ps[name][0]), name=name, color=cq.Color(*col[name]))
    for name, (wp, how) in ps.items():
        if name.startswith('keycap-'):
            asm.add(_to_plate(wp), name=name.replace('-', '_'), color=cq.Color(0.3, 0.3, 0.3))
    for part, bodies in (inl or {}).items():
        for n, b in bodies.items():
            asm.add(_to_plate(b), name=f'{part}_inlay_{n}'.replace('-', '_'), color=cq.Color(0.85, 0.55, 0.2))
    asm.add(_to_plate(hwr['glass']), name='panel_glass', color=cq.Color(0.2, 0.2, 0.2))
    asm.add(_to_plate(hwr['board']), name='board', color=cq.Color(0.18, 0.49, 0.2))
    asm.save(str(OUT / 'step' / 'assembly.step'))


def report(extra):
    import joint, tub, midplate, back, cover, grip, sidekeys, panel, shape, keycaps
    rep = dict(params=P.summary(), shape=shape.summary(), joint=joint.summary_v2(), tub=tub.info(), midplate=midplate.info(),
               back=back.info(), cover=cover.info(), grip=grip.info(), sidekeys=sidekeys.info(), keycaps=keycaps.info(),
               fpc=panel.reach())
    rep.update(extra)
    (OUT / 'report.json').write_text(json.dumps(rep, indent=1, default=str))
    return rep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--no-checks', action='store_true')
    ap.add_argument('--no-pictures', action='store_true')
    ap.add_argument('--no-build', action='store_true', help='reuse out/<size>/stl (checks and pictures only)')
    a = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    if not a.no_build:
        print(P.SIZE, 'building', flush=True)
        ps = parts()
        hwr = hardware()
        export(ps, hwr, inlays())
        print(f'  exported {time.time() - t0:.0f}s', flush=True)
    extra = {}
    if not a.no_checks:
        import checks
        extra['checks'] = checks.run(OUT)
        print(f'  checked {time.time() - t0:.0f}s', flush=True)
    rep = report(extra)
    if not a.no_pictures:
        import pictures
        pictures.make(OUT)
        print(f'  pictures {time.time() - t0:.0f}s', flush=True)
    bad = [k for k, v in rep.get('checks', {}).items() if isinstance(v, dict) and v.get('ok') is False]
    print(P.SIZE, 'done', f'{time.time() - t0:.0f}s', 'FAILED: ' + ', '.join(bad) if bad else 'all checks pass')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
