"""Pictures of one size from out/<size>/stl (board frame) into out/<size>/pictures/.

Held like a Kindle Oasis: the chin (Ian's four keys) is the grip, on the right; the plate's +X is up. The 'portrait_*'
views show it that way; the sections are in the board frame.
"""
import math
from pathlib import Path

import cadquery as cq

import params as P
import hw
from render import render
from geom import rrect_x

C = dict(tub='#ebe7dd', back='#ddd7c8', cover='#c8c1ae', grip='#b8a98a', lid='#d9d4c6', midplate='#93a7c4', glass='#c9c9c2', board='#2e7d32',
         sidekey='#a8987a', keycap='#8f8a7c', inlay='#c8792a', fpc='#e0a030', battery='#7c7ca0', plug='#333333')


def _plug_stl(stl):
    U = P.USB_PLUG
    za = P.J1_Z
    x_m = P.J1_MOUTH_X
    tongue = rrect_x(x_m - U['len'], x_m + 0.45, P.J1_Y, za, U['w'], U['h'], 0.9)
    over = rrect_x(x_m + 0.45, x_m + 0.45 + U['over_len'], P.J1_Y, za, U['over_w'], U['over_h'], U['over_r'])
    cable = cq.Workplane('YZ').circle(1.9).extrude(25).translate((x_m + 0.45 + U['over_len'], P.J1_Y, za))
    p = stl / 'usb_plug.stl'
    cq.exporters.export(tongue.union(over).union(cable), str(p), tolerance=0.03, angularTolerance=0.2)
    return p


def section_plot(items, plane, at, window, out, title=None, scale=60.0, overlay=None):
    """A true, filled section through the board-frame STLs: items [(stl path, colour)], the plane x = at, y = at or (v6
    round 2) z = at, window (u0, u1, z0, z1) on the plane's other horizontal axis and Z (for 'z': x0, x1, y0, y1, seen
    from the front); the front (+Z) up. The rendered 'section_*' views show the parts beyond a clip plane unfilled; this
    one shows what the plane cuts. overlay(ax): round 7, drawn over it (outlines the STLs do not carry)."""
    import numpy as np
    import trimesh
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import PathPatch
    from matplotlib.path import Path as MPath
    from shapely.geometry import Polygon, box as sbox
    from shapely.geometry.polygon import orient
    normal = {'x': [1, 0, 0], 'y': [0, 1, 0], 'z': [0, 0, 1]}[plane]
    origin = {'x': [at, 0, 0], 'y': [0, at, 0], 'z': [0, 0, at]}[plane]
    axes = {'x': [1, 2], 'y': [0, 2], 'z': [0, 1]}[plane]
    u0, u1, z0, z1 = window
    clipw = sbox(u0, z0, u1, z1)
    fig = plt.figure(figsize=((u1 - u0) * scale / 100 / 2.54 * 2.54, (z1 - z0) * scale / 100 / 2.54 * 2.54), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    for stl, colour in items:
        m = trimesh.load(str(stl))
        s = m.section(plane_origin=origin, plane_normal=normal)
        if s is None:
            continue
        polys = [Polygon(e[:, axes]).buffer(0) for e in s.discrete if len(e) >= 4]
        u = None
        for pg in sorted([p for p in polys if p.area > 1e-5], key=lambda g: -g.area):
            u = pg if u is None else u.symmetric_difference(pg)
        if u is None:
            continue
        u = u.intersection(clipw)
        for pg in getattr(u, 'geoms', [u]):
            if pg.is_empty or pg.geom_type != 'Polygon':
                continue
            pg = orient(pg)
            verts, codes = [], []
            for ring in [pg.exterior] + list(pg.interiors):
                c = np.asarray(ring.coords)
                verts += c.tolist()
                codes += [MPath.MOVETO] + [MPath.LINETO] * (len(c) - 2) + [MPath.CLOSEPOLY]
            ax.add_patch(PathPatch(MPath(verts, codes), facecolor=colour, edgecolor='#333333', lw=0.6))
    ax.set_xlim(u0, u1)
    ax.set_ylim(z0, z1)
    ax.set_aspect('equal')
    ax.axis('off')
    if overlay is not None:
        overlay(ax)
    if title:
        ax.text(0.01, 0.97, title, transform=ax.transAxes, va='top', fontsize=11, color='#333333')
    fig.savefig(str(out), facecolor='#f4f1ea')
    plt.close(fig)


def make(out_dir):
    import shape
    out_dir = Path(out_dir)
    stl, pic = out_dir / 'stl', out_dir / 'pictures'
    pic.mkdir(parents=True, exist_ok=True)
    s = lambda n: str(stl / f'{n}.stl')
    rods = []                                                  # v6: the side keys are the T cover's tabs
    for old in ('rails_close.png', 'midplate_back.png'):
        if (pic / old).exists():
            (pic / old).unlink()
    caps = [(s(f'keycap-{r}'), C['keycap'], 1.0) for r in P.BOTTOM_SWITCHES]
    # v4: the second colour (the T cover's wordmark and icon, the caps' icons), as the two-colour print lays it; round 5:
    # not the slide cover's (its lockup lies on its outer face, over the screen, and would float over the bare device)
    inl = [(str(p), C['inlay'], 1.0) for p in sorted(stl.glob('*-inlay-*.stl')) if not p.name.startswith('slidecover-')]
    plug = str(_plug_stl(stl))
    shell = [(s('back'), C['back'], 1.0), (s('cover'), C['cover'], 1.0), (s('grip'), C['grip'], 1.0)]
    case = [(s('tub'), C['tub'], 1.0)] + shell + [(s('glass'), C['glass'], 1.0)] + rods + caps + inl
    render(case, pic / 'front.png', view='portrait_front', ortho=True)
    render(case, pic / 'back.png', view='portrait_back', ortho=True)
    render(case, pic / 'iso_front.png', view='portrait_iso')
    render(case, pic / 'iso_back.png', view='portrait_iso_back')
    render(case + [(plug, C['plug'], 1.0)], pic / 'iso_back_usb.png', view='portrait_iso_back')
    render(case + [(plug, C['plug'], 1.0)], pic / 'iso_front_usb.png', view='portrait_iso')
    inner = [(s('glass'), C['glass'], 1.0), (s('midplate'), C['midplate'], 1.0), (s('board'), C['board'], 1.0),
             (s('fpc'), C['fpc'], 1.0), (s('battery'), C['battery'], 1.0)] + rods
    # the stack in the face-down tub, from the back (the back shell and the T cover off), then with the back shell on
    render([(s('tub'), C['tub'], 1.0)] + inner, pic / 'inside_stack.png', view='iso_inside')
    render([(s('tub'), C['tub'], 1.0), (s('back'), C['back'], 1.0)] + inner, pic / 'inside_shell.png', view='iso_inside')
    render([(s('tub'), C['tub'], 1.0), (s('glass'), C['glass'], 1.0)], pic / 'inside_tub.png', view='iso_inside')
    render([(s('cover'), C['cover'], 1.0)], pic / 'inside_cover.png', view='iso_front')
    render([(s('back'), C['back'], 1.0)], pic / 'inside_back.png', view='iso_front')
    # v3/v4: the keys in the spine's +X flank, the grip, the USB runway
    x0b, _, _, x1b = shape.band_x()
    render(case, pic / 'flank_keys.png', view='flank_keys', focus=(x1b - 6, x1b + 8, 25, 100, P.Z_HUMP, P.Z_FRONT))
    render(case, pic / 'grip_iso.png', view='grip_iso')
    render(case + [(plug, C['plug'], 1.0)], pic / 'usb_close.png', view='flank_keys',
           focus=(x1b - 6, x1b + P.RUNWAY['len'] + 4, 28, 56, P.Z_HUMP, P.Z_FRONT))
    # exploded, from behind: each layer stepped back and up so every one shows
    ex = [(s('tub'), C['tub'], 1.0, (0, 0, 0))] + [(c[0], c[1], 1.0, (0, 0, 8)) for c in caps]
    ex += [(s('glass'), C['glass'], 1.0, (0, 30, -22)),
           (s('midplate'), C['midplate'], 1.0, (0, 60, -44)), (s('battery'), C['battery'], 1.0, (0, 90, -66)),
           (s('board'), C['board'], 1.0, (0, 90, -66)), (s('fpc'), C['fpc'], 1.0, (0, 90, -66))]
    ex += [(s('back'), C['back'], 1.0, (0, 125, -95)), (s('cover'), C['cover'], 1.0, (0, 160, -125)),
           (s('grip'), C['grip'], 1.0, (0, 175, -150))]
    render(ex, pic / 'exploded.png', view='iso_inside', zoom=0.95)
    # v6: the T cover from inside, close on its +X edge (the key tabs, their rods and noses, the USB port box)
    render([(s('cover'), C['cover'], 1.0)], pic / 'cover_keys_inside.png', view='iso_front',
           focus=(x1b - 10, x1b + 2, 28, 100, P.Z_BACK, P.MID_REAR))
    # v6: the port straight on, from outside (the bezel framing J1, the board behind it), with and without a plug
    u = shape.usb()
    port = (x1b - 3, x1b + 6, u['y'] - 10, u['y'] + 10, P.Z_BACK - 1, P.Z_FRONT + 1)
    render([(s('tub'), C['tub'], 1.0)] + shell + [(s('board'), C['board'], 1.0), (s('midplate'), C['midplate'], 1.0)],
           pic / 'usb_face.png', view='right', ortho=True, focus=port, size=(900, 700))
    # the long edges (+X: USB-C, power and two keys, reset; -X: two keys), and the grip (the chin's edge)
    render(case, pic / 'edge_top.png', view='right', ortho=True, size=(1800, 360))
    render(case, pic / 'edge_bottom.png', view='left', ortho=True, size=(1800, 360))
    render(case, pic / 'edge_grip.png', view='bottom', ortho=True, size=(1800, 360))
    render(case, pic / 'edge_top_iso.png', view='edge_top_iso')
    render(case + [(plug, C['plug'], 1.0)], pic / 'edge_top_iso_usb.png', view='edge_top_iso')
    # the grip with its keys and their caps, close (and bare, without the caps)
    k0, k1 = P.KEY_X[0] - 12, P.KEY_X[-1] + 12
    near = (k0, k1, P.OUT_Y0, P.G + 6, P.Z_BACK, P.Z_FRONT + 2)
    render([(s('tub'), C['tub'], 1.0), (s('glass'), C['glass'], 1.0)] + caps + inl, pic / 'grip_keys.png', view='portrait_front',
           focus=near, ortho=True)
    render([(s('tub'), C['tub'], 1.0), (s('glass'), C['glass'], 1.0)], pic / 'grip_keys_bare.png', view='portrait_front',
           focus=near, ortho=True)
    render([(s('tub'), C['tub'], 1.0)] + caps + inl, pic / 'keycaps_iso.png', view='portrait_iso', focus=near)
    # v6 round 3: the same keys for the left hand: the device turned round in the screen's plane (the chin on the left),
    # the Back and OK caps turned round on their posts (the caps are reversible) so they read upright again; the two
    # arrow caps left as they were, so the upper one (SW3 there) points up
    import shutil
    import trimesh
    import tub as T_
    ya = T_.cap_axis_y()
    cx = (P.KEY_X[0] + P.KEY_X[-1]) / 2
    turn = trimesh.transformations.rotation_matrix(math.pi, [0, 0, 1], [cx, ya, 0])
    tmp = pic / '_left'
    tmp.mkdir(exist_ok=True)

    def turned(path, own=None):
        m = trimesh.load(path)
        if own is not None:
            m.apply_transform(own)
        m.apply_transform(turn)
        q = tmp / Path(path).name
        m.export(str(q))
        return str(q)
    left = [(turned(s('tub')), C['tub'], 1.0), (turned(s('glass')), C['glass'], 1.0)]
    for r, xk in zip(P.BOTTOM_SWITCHES, P.KEY_X):
        own = None if P.KEY_ICONS[r] in ('up', 'down') else trimesh.transformations.rotation_matrix(math.pi, [0, 0, 1], [xk, ya, 0])
        left.append((turned(s(f'keycap-{r}'), own), C['keycap'], 1.0))
        left.append((turned(s(f'keycap-{r}-inlay-icon'), own), C['inlay'], 1.0))
    near_l = (2 * cx - k1, 2 * cx - k0, 2 * ya - near[3], 2 * ya - near[2], near[4], near[5])
    render(left, pic / 'grip_keys_left.png', view='portrait_front', focus=near_l, ortho=True)
    shutil.rmtree(tmp)
    # sections
    x8 = P.KEY_X[1]
    sec = [(s('tub'), C['tub'], 1.0)] + shell + [(s('midplate'), C['midplate'], 1.0),
           (s('glass'), '#555555', 1.0), (s('board'), C['board'], 1.0), (s('fpc'), C['fpc'], 1.0),
           (s('battery'), C['battery'], 1.0)] + caps
    render(sec, pic / 'section_key.png', view='section_xm', clip=[f'x:{x8}'],
           focus=(x8 - 0.5, x8 + 0.5, P.OUT_Y0 - 1, P.G + 18, P.Z_BACK - 0.5, P.Z_FRONT + 2), ortho=True)
    render(sec + [(plug, C['plug'], 1.0)], pic / 'section_usb.png', view='section_ym', clip=[f'y:{P.J1_Y}:flip'],
           focus=(48, P.OUT_X1 + 2, P.J1_Y - 0.5, P.J1_Y + 0.5, P.Z_BACK - 0.5, P.Z_FRONT + 0.5), ortho=True)
    y10 = hw.switch('SW10')['face'][1]
    render(sec + rods, pic / 'section_sidekey.png', view='section_ym', clip=[f'y:{y10}:flip'],
           focus=(48, P.OUT_X1 + 3, y10 - 0.5, y10 + 0.5, P.Z_BACK - 0.5, P.Z_FRONT + 0.5), ortho=True)
    # the profile across the device: thin zone, spine, thin zone (Ian's side view), through SW4's keys
    y4 = hw.switch('SW4')['face'][1]
    render(sec + rods, pic / 'section_profile.png', view='section_y', clip=[f'y:{y4}'],
           focus=(P.OUT_X0 - 2, P.OUT_X1 + 2, y4 - 0.5, y4 + 0.5, P.Z_BACK - 1, P.Z_FRONT + 1), ortho=True, size=(1800, 300))
    xg = (P.OUT_X0 + shape.band_x()[0]) / 2
    render(sec, pic / 'section_grip.png', view='section_x', clip=[f'x:{xg}:flip'],
           focus=(0, 1, P.OUT_Y0 - 2, P.OUT_Y1 + 2, P.Z_BACK - 1, P.Z_FRONT + 1), ortho=True, size=(1800, 300))
    xs = (x0b + x1b) / 2
    render(sec, pic / 'section_hump.png', view='section_x', clip=[f'x:{xs}:flip'],
           focus=(0, 1, P.OUT_Y0 - 2, 40, P.Z_HUMP - 1, P.Z_FRONT + 1), ortho=True, size=(1800, 520))
    # true sections (filled): a side key in the spine's flank, a front key on its switch, a far screw, the grip, the profile
    fill = [(s('tub'), C['tub']), (s('back'), C['back']), (s('cover'), C['cover']), (s('grip'), C['grip']),
            (s('midplate'), C['midplate']), (s('glass'), '#8a8a84'), (s('board'), C['board']),
            (s('battery'), C['battery'])] + \
           [(s(f'keycap-{r}'), C['keycap']) for r in P.BOTTOM_SWITCHES] + [(p[0], C['inlay']) for p in inl]
    yk = hw.switch('SW4')['face'][1]
    section_plot(fill, 'y', yk, (x1b - 9, x1b + 9, P.Z_HUMP + 2, P.Z_FRONT + 0.5), pic / 'cut_sidekey.png',
                 title=f'SW4 key (a tab of the T cover), cut at y {yk:.1f} (front up, outside right)')
    y10 = hw.switch('SW10')['face'][1]
    section_plot(fill, 'y', y10, (x1b - 9, x1b + 9, P.Z_HUMP + 2, P.Z_FRONT + 0.5), pic / 'cut_sidekey_power.png',
                 title=f'SW10 (power) key, drawn for Rev 1.03 / 1.04, cut at y {y10:.1f} (front up, outside right)')
    y5 = hw.switch('SW5')['face'][1]
    section_plot(fill, 'y', y5, (x0b - 9, x0b + 9, P.Z_HUMP + 2, P.Z_FRONT + 0.5), pic / 'cut_sidekey_left.png',
                 title=f'SW5 key, cut at y {y5:.1f} (front up, outside left)')
    section_plot(fill + [(plug, C['plug'])], 'y', P.J1_Y, (52, x1b + 12, P.Z_HUMP + 2, P.Z_FRONT + 0.5), pic / 'cut_usb.png',
                 title=f'USB-C, cut at y {P.J1_Y:.1f}: the bezel in front of J1, a plug seated (front up, outside right)')
    section_plot(fill + [(plug, C['plug'])], 'x', (P.J1_MOUTH_X + 0.115 + 0.25), (P.J1_Y - 9, P.J1_Y + 9, P.Z_BACK - 0.5, P.Z_FRONT + 0.5),
                 pic / 'cut_usb_bezel.png', title='USB-C bezel, cut through it (front up): the plug shell in the hole', scale=50)
    hx, hy = hw.hole('H3')
    section_plot(fill, 'x', hx, (P.OUT_Y0 - 1, 12, P.Z_HUMP - 0.5, P.Z_FRONT + 0.5), pic / 'cut_board_screw.png',
                 title=f'H3 board screw, cut at x {hx:.2f} (front up, chin left)', scale=50)
    section_plot(fill, 'x', P.KEY_X[1], (P.OUT_Y0 - 1, 9, P.Z_HUMP - 0.5, P.Z_FRONT + 2), pic / 'cut_frontkey.png',
                 title=f'SW8 key (rod, nose, cap), cut at x {P.KEY_X[1]:.2f} (front up, chin left)', scale=60)

    def switches(ax):
        """Round 7: the TS365ZJ's housing and plunger (checks.SWITCH 'T', the board's slack not drawn) over the cut."""
        import checks as CK
        from matplotlib.patches import Rectangle
        sw = CK.SWITCH['T']
        (hy0, _, hy1, _), hhx = sw['housing']
        (ny0, _, ny1, _), nhx = sw['nub']
        for x in P.KEY_X:
            ax.add_patch(Rectangle((x - hhx, hy0), 2 * hhx, hy1 - hy0, fill=False, ec='#2a6db0', lw=1.2, ls='--'))
            ax.add_patch(Rectangle((x - nhx, ny0), 2 * nhx, ny1 - ny0, fill=True, fc='#2a6db0', alpha=0.35, ec='#2a6db0'))
    section_plot([(s('tub'), C['tub'])], 'z', P.NOSE_Z, (P.KEY_X[0] - 5, P.KEY_X[-1] + 5, -7.5, 1.0), pic / 'cut_nose.png',
                 title=f'round 7: the rods cut at the nose (z {P.NOSE_Z}), seen from the front; blue: the TS365ZJ, its '
                       f'plunger filled', scale=45, overlay=switches)
    zg = P.Z_SEAM - P.SEAM_TONGUE['h'] / 2
    section_plot([(s('back'), C['back']), (s('tub'), C['tub'])], 'z', zg,
                 (P.OUT_X0 - 0.5, P.OUT_X0 + 14, P.OUT_Y1 - 12, P.OUT_Y1 + 0.5), pic / 'cut_seam_corner.png',
                 title=f'round 7: the far-left corner cut through the seam\'s tongue (z {zg:.2f}): the groove stops short '
                       f'of the corner', scale=60)
    for old in ('cut_keycap_key.png', 'cut_keycap_key_turned.png'):        # round 2's keyed caps
        if (pic / old).exists():
            (pic / old).unlink()
    fx, fy = shape.far_screws()[1]
    section_plot(fill, 'x', fx, (fy - 7, P.OUT_Y1 + 1, P.Z_BACK - 0.5, P.Z_FRONT + 0.5), pic / 'cut_farscrew.png',
                 title=f'far screw, cut at x {fx:.2f} (front up, far end right)', scale=60)
    section_plot(fill, 'x', xs, (P.OUT_Y0 - 1, 30, P.Z_HUMP - 0.5, P.Z_FRONT + 0.5), pic / 'cut_grip.png',
                 title=f'the grip over the spine, cut at x {xs:.1f} (front up, chin left)', scale=40)
    section_plot(fill, 'y', yk, (P.OUT_X0 - 1, P.OUT_X1 + 1, P.Z_HUMP - 0.5, P.Z_FRONT + 0.5), pic / 'cut_profile.png',
                 title=f'across the device at y {yk:.1f}', scale=14)
    return sorted(str(p) for p in pic.glob('*.png'))

if __name__ == '__main__':
    import sys
    make(Path(__file__).resolve().parents[1] / 'out' / P.SIZE)
