"""OrcaSlicer plate files for both cases, written with the silkscreen-enclosures plate writer (its enclosures/make_plates.py,
imported as a library and not edited): the same stock presets, the whole OrcaSlicer key set (project_settings, with
filament_colour, so OrcaSlicer 2.3.2 and later open the file), the one-loop skirt, no brim, the prime tower off, and on
the key caps the 4.26 plate file's small-part setting (elephant-foot compensation 0: v6, their posts' crush ribs are the
fit).
Nothing needs supports or a raft.

    python -B src/plates3mf.py [--printer cc2|generic] [--size 576|750]     (default: both printers, both sizes)

  cc2      Ian's Elegoo Centauri Carbon 2 presets, laid out on its 256 mm bed: print/cc2-local/silkscreen-oasis-<size>-plates.3mf
  generic  OrcaSlicer's own Generic Marlin printer / 0.20mm Standard / Generic PLA, every plate inside the 220 x 210 corner
           of the bed (any common printer): print/silkscreen-oasis-<size>-plates.3mf

Plates, each size (v4):
  1 Front (tub) and key caps: the tub face down, the four snap-on caps (Back, OK, Left, Right) face down beside it
  2 Back shell: printed inverted (its seam face on the bed), so the whole outside prints as top surfaces
  3 T cover and grip: the T cover outside face down, its posts, skirt and latch arms up; the grip in front of it, its
    face on the bed, its rounded top up
  4 Midplate (v6: the side keys are part of the T cover now, flexure tabs printed in it)
  5 Slide cover (when built: out/<size>/print/slidecover.stl): round 5, the front shield that folds into an easel, outer
    face down, its back printed in place on its captive pin hinge beside its base (slidecover.py; the halves' laid gap,
    the stop and the click as laid are slice.kick_readback's, easel_stop_readback's and click_readback's); round 6: the
    click is a catch, a flat stop's tongues and a deeper snap (click_readback reads the catch and the tongues' gaps)
  6 Front for the light strip (when built: out/<size>/print/tub-ls.stl, lightstrip.py): tub-ls and the four key caps, as
    plate 1. Print plate 1 or plate 6, not both: tub-ls is the tub with room for the silkscreen-light-strip on the
    screen's -X short border (every other part is the same)
The back shell and the T cover are each the device's full width (131 / 177 mm), so they cannot share a 256 mm bed.
v4, two colours (Ian: "do the same thing with multi-filament printing setups"), as the 4.26's: the T cover carries its
wordmark and icon, each key cap its icon, and (v5) the slide cover its wordmark and icon, as MODIFIER parts with no
settings (make_plates.INLAY_SUBTYPE): they print
nothing until switched on (in OrcaSlicer: select them -> Change type -> Part -> Change filament -> 2); the prime tower
is off (make_plates.INLAY_NAMES says why). Each file is then sliced, every plate, with the OrcaSlicer CLI: exit 0 and one
G-code per plate (--no-slice skips it). Screws, socket head (a pan head fits too): v6, M2 x 12 seven (the grip's five,
and the board's two at H3 / H4 through the grip) and M2 x 8 two (the far corners).
The make_plates.py location: $SILKSCREEN_ENCLOSURES (the repo's root), default this repo's root (two levels up from this
folder, enclosures/oasis); the plate files go to that repo's print/ and print/cc2-local/, the plate slices to out/plates/.
"""
import argparse
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent                                             # enclosures/oasis
REPO = Path(os.environ.get('SILKSCREEN_ENCLOSURES', ROOT.parents[1]))   # this repo's root: enclosures/make_plates.py, print/
sys.path.insert(0, str(REPO / 'enclosures'))
import make_plates as MP                                       # noqa: E402

SIZES = ('576', '750')
OUT_NAME = 'silkscreen-oasis-{}-plates.3mf'
DEST = {'cc2': REPO / 'print' / 'cc2-local', 'generic': REPO / 'print'}
TITLE = {'576': 'Silkscreen 5.76" Oasis case - all printed parts', '750': 'Silkscreen 7.5" Oasis case - all printed parts'}
CAP_NAMES = {'SW9': 'key cap Back (SW9)', 'SW8': 'key cap OK (SW8)', 'SW3': 'key cap Down (SW3)', 'SW2': 'key cap Up (SW2)'}
CAP_INLAY = 'icon: change type to Part + filament 2 for a two-colour icon'


def plates(size):
    """[(plate name, rows, cols)] for make_plates.layout, from out/<size>/print. The T cover, the key caps and the slide
    cover carry their second-colour bodies as modifier parts (inlay_files, in their print frames: build.export,
    slidecover.export)."""
    src = ROOT / 'out' / size / 'print'
    Part = MP.Part
    caps = [Part(CAP_NAMES[r], src / f'keycap-{r}.stl', efc0=True, inlay_files=[(CAP_INLAY, src / f'keycap-{r}-inlay-icon.stl')])
            for r in ('SW9', 'SW8', 'SW3', 'SW2')]
    cover = Part('T cover', src / 'cover.stl',
                 inlay_files=[(label, src / f'cover-inlay-{stem.split("_")[1]}.stl') for stem, label in MP.INLAY_NAMES])
    out = [('Front (tub) and key caps', [[Part('tub', src / 'tub.stl')]], [caps[:2], caps[2:]]),
           ('Back shell', [[Part('back shell', src / 'back.stl')]], []),
           ('T cover and grip', [[Part('grip', src / 'grip.stl')], [cover]], []),
           ('Midplate', [[Part('midplate', src / 'midplate.stl')]], [])]
    if (src / 'slidecover.stl').exists():
        sc = Part('slide cover', src / 'slidecover.stl',
                  inlay_files=[(label, src / f'slidecover-inlay-{stem.split("_")[1]}.stl') for stem, label in MP.INLAY_NAMES])
        out.append(('Slide cover', [[sc]], []))
    if (src / 'tub-ls.stl').exists():
        caps_ls = [Part(CAP_NAMES[r], src / f'keycap-{r}.stl', efc0=True, inlay_files=[(CAP_INLAY, src / f'keycap-{r}-inlay-icon.stl')])
                   for r in ('SW9', 'SW8', 'SW3', 'SW2')]
        out.append(('Front for the light strip (tub-ls) and key caps - print this or plate 1',
                    [[Part('tub for the light strip', src / 'tub-ls.stl')]], [caps_ls[:2], caps_ls[2:]]))
    return out


def keep_unturned(p):
    """A key cap the layout turned (round 9: the 5.76's caps are a little wider than long now, so make_plates' columns turn
    them 90 degrees) put back as it prints, in the same place: nearly square, it fits there (check_plate), its icon is laid
    the way it was, and make_plates takes its inlays (it refuses them on a turned part)."""
    at = p.mesh.bounds[0].copy()
    p.turned = False
    MP.load(p, turn=False)
    p.mesh.apply_translation(at)


def lay_out(size, printer):
    """Each plate laid out by make_plates.layout (large parts in a row, the small ones in columns beside them), moved to the
    centre of the printer's bed (the generic printers' 220 x 210 area), and checked (make_plates.check_plate: on the bed,
    5 mm apart, rafts apart, the skirt on the bed and off the CC2's excluded corner)."""
    pr = MP.PRINTERS[printer]
    w, h = pr['area'] or (pr['bed'], pr['bed'])
    out, errs = [], []
    for name, rows, cols in plates(size):
        missing = [str(p.stl) for g in (*rows, *cols) for p in g if not p.stl.exists()]
        if missing:
            sys.exit('missing (run src/build.py first): ' + ', '.join(missing))
        parts = MP.layout(rows, cols)
        lo = np.min([p.mesh.bounds[0] for p in parts], axis=0)
        hi = np.max([p.mesh.bounds[1] for p in parts], axis=0)
        shift = [round(w / 2 - (lo[0] + hi[0]) / 2, 3), round(h / 2 - (lo[1] + hi[1]) / 2, 3), 0]
        for p in parts:
            p.mesh.apply_translation(shift)
            if p.turned and p.inlay_files:
                keep_unturned(p)
            if p.inlay_files:                                   # v4: the two-colour bodies, in the part's own frame
                p.inlays = MP.load_inlays(p)
        e, gap = MP.check_plate(parts, pr['bed'], pr['exclude'], pr['area'])
        errs += [f'{name}: {x}' for x in e]
        lo = np.min([p.mesh.bounds[0] for p in parts], axis=0)
        hi = np.max([p.mesh.bounds[1] for p in parts], axis=0)
        print(f'  {name}: {len(parts)} objects, x {lo[0]:.1f}-{hi[0]:.1f}, y {lo[1]:.1f}-{hi[1]:.1f}, closest {gap:.1f} mm, '
              f'{sum(p.efc0 for p in parts)} with EFC 0, {sum(p.raft for p in parts)} on a raft')
        out.append((name, parts))
    if errs:
        sys.exit('layout errors:\n  ' + '\n  '.join(errs))
    return out


def write(size, printer):
    print(f'{size} {printer}')
    pl = lay_out(size, printer)
    towers = MP.tower_points(pl, printer)
    path = DEST[printer] / OUT_NAME.format(size)
    MP.write_3mf(path, TITLE[size] + (' (Elegoo CC2)' if printer == 'cc2' else ''), pl,
                 MP.project_settings(printer, towers)[0], printer)
    with zipfile.ZipFile(path) as z:                           # what the objects carry, read back from the file
        cfg = z.read('Metadata/model_settings.config').decode()
    n_inlays = sum(len(p.inlays) for _, parts in pl for p in parts)
    n_efc0 = sum(p.efc0 for _, parts in pl for p in parts)
    for key, n in (('raft_layers', 0), ('wall_generator', 0), ('elefant_foot_compensation', n_efc0)):
        got = len(re.findall(rf'key="{key}"', cfg))
        if got != n:
            sys.exit(f'{path.name}: {got} objects carry {key}, expected {n}')
    got = len(re.findall(r'subtype="modifier_part"', cfg))
    if got != n_inlays:
        sys.exit(f'{path.name}: {got} modifier parts, expected {n_inlays} (the two-colour bodies)')
    print(f'  -> {path.relative_to(REPO)} ({path.stat().st_size} bytes), {n_inlays} two-colour bodies (off)')
    return path, len(pl)


def slice_all(path, n):
    """Every plate of the file through the OrcaSlicer CLI with the file's own settings: exit 0, one G-code per plate, and
    nothing on a support or a raft in the first 0.5 mm (v4: no part has one). The G-code is kept in out/plates/<file>/."""
    import slice as S
    dest = ROOT / 'out' / 'plates' / path.stem.replace('silkscreen-oasis-', '') / path.parent.name
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob('*.gcode'):
        old.unlink()
    cmd = [str(MP.ORCA), '--slice', '0', '--outputdir', str(dest), str(path)]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=3600, cwd=dest)
    gs = sorted(dest.glob('*.gcode'))
    ok = r.returncode == 0 and len(gs) == n
    rows = []
    for g in gs:
        text = g.read_text(errors='ignore')
        t = re.search(r'estimated printing time \(normal mode\) = (.+)', text)
        m = re.search(r'total filament used \[g\] = ([\d.]+)', text)
        lay = S.layers(g)
        low = sorted({s[4] for z, segs in lay.items() if z <= 0.5 + 1e-6 for s in segs})
        if any('upport' in role for role in low):
            ok = False
        tools = sorted(set(re.findall(r'^T(\d+)\s*$', text, re.M)))
        rows.append(f'{g.stem}: {t.group(1).strip() if t else "?"}, {m.group(1) if m else "?"} g, '
                    f'first 0.5 mm: {", ".join(low)}; tools {",".join(tools) or "0"}')
    print(f'  sliced {path.name}: exit {r.returncode}, {len(gs)} / {n} plates' + ('' if ok else '  FAILED'))
    for row in rows:
        print('    ' + row)
    if r.returncode or len(gs) != n:
        print(r.stdout[-2000:], r.stderr[-2000:])
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--printer', choices=('cc2', 'generic'))
    ap.add_argument('--size', choices=SIZES)
    ap.add_argument('--no-slice', action='store_true')
    a = ap.parse_args()
    ok = True
    for size in ([a.size] if a.size else SIZES):
        for printer in ([a.printer] if a.printer else ('cc2', 'generic')):
            path, n = write(size, printer)
            if not a.no_slice:
                ok &= slice_all(path, n)
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
