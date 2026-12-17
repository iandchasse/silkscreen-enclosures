"""The light strip in the Oasis cases: a light-strip front plate (tub-ls) for each size (Ian 2026-12-13: "it would be nice
to have versions of the front plate that holds the display to have room for the light strip ... It would be on a short
edge of the display interfaced with a long fpc cable ... just as long as there's room for the light strip to sit and point
up towards the screen (ideally with an angle towards it but no big deal), only modify the front plate, ensure
compatibility, and try not to make anything thicker").

The strip is silkscreen-light-strip rev A (untested): hardware/reference/light-strip/strip-geometry.json, the copy of that
repo's build/geometry.json the 4.26 and 3.68 cases carry. Its bar, 2.3 wide, carries twelve side-view LEDs 0.8 tall in
six warm/cool pairs, their faces 0.1 behind its inner edge, shining parallel to it. Here the bar lies on the panel's -X
short border (the bottom of the screen held right-handed, the chin on the right: its light goes up the page), taped on
LS['inset'] inside the glass edge (0 to 0.2: the 4.26's placement); its foot on the bottom (FPC) border at that corner;
its neck over the glass's bottom edge and down into the chin, where Ian's extension takes it to J3 (not modelled).

Why the LEDs stand in the open. Over the glass there is only the skin (P.SKIN 1.2, up to the face). On the glass the
strip stands 1.185 to its LEDs' tops (tape 0.05, stiffener 0.225, flex 0.11, LED 0.8), so no skin can cover them unless
the face rises about 0.6 (0.2 clear and 0.4 of skin), and the slide cover's plate rides only 0.25 over the face, so it
would change too. Beside the glass the wall is 3.0 from the glass edge to the outside, rounded R2.5 at the face: a 2.3
bar sunk below the glass's front would leave about 0.3 of it. So, front plate only and no thicker: the LEDs on the
border, the skin cut away over them.

tub-ls is the standard tub with, at its -X short edge (every change a cut: it lies inside the tub, check()['subset']):
  ceiling   the skin's underside over the whole strip on the glass raised to LIP + LS['ceiling'] (0.4; the stack's top
            stands at LIP + 0.385): the bar, its top piece and the bare flex hinge between them (hinge_y), its foot,
            its neck and the neck's bend over the glass's bottom edge
  notches   the skin cut through over each LED pair, from LS['led_clr'] clear of the LEDs' backs to the band and
            LS['notch_margin'] past their ends, at the worst placement: the LEDs stand in the open, their tops at the face
  pads      over the LEDs' pads (PAD: 0.65 past the LEDs' ends, 0.05 behind their backs) at every placement, the skin's
            underside raised a layer more, to LIP + LS['pad_pocket'] (blind pockets: no finger rests on their solder,
            and the face is the same)
  band      the window carried out to LS['finger_end'] short of the LEDs' faces along the bar: the light's path
  fingers   the skin left between the pairs over the bar's flex: they hold the bar down and, through it, take the
            midplate springs' push at that border in place of the lip (the bar's top settles at their underside)
  stops     the glass's FPC-edge stops opened where the neck goes over the glass's bottom edge
  drop      where the strip lies past the glass's outline (the 5.76's top piece, past its top edge into the top wall), a
            way in from the back through the wall under the ceiling, so the glass goes in with the strip taped on

    python -B src/lightstrip.py      (OASIS_SIZE=576 or 750): export, check, pictures -> out/<size>/lightstrip.json
"""
import json
import math
import shutil
from pathlib import Path

import cadquery as cq
import shapely.geometry as sg
from shapely.ops import unary_union

import logo
import params as P
from geom import box

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'out' / P.SIZE
GEOM = ROOT / 'hardware' / 'reference' / 'light-strip' / 'strip-geometry.json'

# inset / inset_tol: the bar's outer edge inside the glass's -X edge (0 to 0.2, the 4.26's); y_tol: placed by hand along the
# edge; shift: the pairs' middle off the active area's middle (the 7.5's foot would reach 0.2 into the active area);
# tape: the 3M 9077 under the stiffener; stack_tol / led_h_tol: the stack's (the stiffener's +-0.1) and the LEDs' height;
# ceiling: the skin's underside over the bar, LIP + this (on the face-down tub's layer grid); floor: the ceiling cut reaches at
# least this far under the glass's front where it leaves the pocket (on the grid: 0.4); led_clr: the notches' edges off
# the LEDs' backs at the worst placement; notch_margin: the notches past the LEDs' ends along the edge at the worst
# placement; pad_clr / pad_pocket: over the LEDs' pads (PAD) at every placement, pad_clr round, the skin's underside is
# raised to LIP + pad_pocket (a one-layer pocket: the solder clears it, the face stays whole); finger_end: the fingers stop this
# far behind the LEDs' faces at their nearest; stop_gap: the FPC-edge stops open this far past the neck at its widest;
# wrap: the neck's bend over the glass's bottom edge reaches this far past it; wrap_reach: the bend, down past the glass's
# back (DISP_REAR), goes on this far into the chin, which is open there (Ian routes it on from there, with his extension to
# J3); margin: the ceiling's and the drop corridor's room round the strip in plan
LS = dict(inset=0.1, inset_tol=0.1, y_tol=0.5, shift={'576': 0.0, '750': -1.0}[P.SIZE], tape=0.05, stack_tol=0.1,
          led_h_tol=0.05, ceiling=0.4, floor=0.3, led_clr=0.1, notch_margin=0.2, pad_clr=0.1, pad_pocket=0.6,
          finger_end=0.1, stop_gap=1.0, wrap=2.2, wrap_reach=3.0, margin=0.2, fan_deg=60.0)
# the LEDs' pads, from the strip's KiCad footprint (LED_SideView_XINGLIGHT_XL-4008, the datasheet's land pattern): 1.6 long and
# 1.0 across, centred +-1.85 along the LED and 0.05 toward its face, so 0.65 past the 4.0 body's ends and 0.05 behind its
# back. Their solder (the paste, and the fillet up the LED's end terminals) stands up to `solder` over the flex in the check
PAD = dict(len=1.6, w=1.0, at=1.85, off=0.05, solder=0.1)

_G = {}


def geometry():
    if 'g' not in _G:
        _G['g'] = json.loads(GEOM.read_text(encoding='utf-8'))
    return _G['g']


def strip():
    """The flat pattern's numbers (KiCad mm, y down toward the foot): the bar's outer edge x0, the pairs' centres, an LED
    pair's half length, the LEDs' backs and faces (x), the stack under an LED, the neck's x and the foot's bottom edge."""
    g = geometry()
    led = g['led']
    leds = sorted(g['leds'], key=lambda d: d['y'])
    pairs = [(leds[i], leds[i + 1]) for i in range(0, len(leds), 2)]
    centres = [(a['y'] + b['y']) / 2 for a, b in pairs]
    half = max(abs(b['y'] - a['y']) for a, b in pairs) / 2 + led['len'] / 2
    x0 = min(p[0] for p in g['front_pieces'][1])
    out = sg.Polygon(g['outline'])
    neck = out.intersection(sg.box(0, g['foot_b'] + 0.5, 200, g['foot_b'] + 3.0))
    return dict(x0=x0, centres=centres, half=half, rear=leds[0]['x'] - led['rear_behind'], face=leds[0]['x'] + led['face_ahead'],
                led=led, leds=leds, mid=(centres[0] + centres[-1]) / 2, stack=LS['tape'] + g['stiffener'] + g['flex_t'],
                flex_t=g['flex_t'], foot_b=g['foot_b'], neck_x=(neck.bounds[0], neck.bounds[2]),
                top_y=min(p[1] for p in g['front_pieces'][0]))


def y_mid():
    """Board y of the pairs' middle: the active area's middle, shifted LS['shift']."""
    return (P.AA[2] + P.AA[3]) / 2 + LS['shift']


def place(xk, yk, d=(0.0, 0.0)):
    """Flat pattern (KiCad) -> board (x, y), the strip moved d off its nominal place (its LED side toward the viewer)."""
    s = strip()
    return P.GLASS[0] + LS['inset'] + (xk - s['x0']) + d[0], y_mid() - (yk - s['mid']) + d[1]


def glass_range():
    """(lo, hi): how far the glass's -X (or bottom) edge can sit off nominal: against the pocket's wall, or the smallest
    glass against the far wall."""
    pc = P.PANEL['tol_wh'] / 2 + P.POCKET_CLR
    return -pc, pc + P.PANEL['tol_wh'] / 2


def placements():
    """{name: (glass d, strip d on the glass)}: nominal and the four corners of the strip's place (the glass in its pocket,
    the bar 0 to 0.2 inside the glass edge, LS['y_tol'] along it)."""
    g0, g1 = glass_range()
    it, yt = LS['inset_tol'], LS['y_tol']
    return {'nominal': ((0.0, 0.0), (0.0, 0.0)),
            '-x-y': ((g0, g0), (-it, -yt)), '+x-y': ((g1, g0), (it, -yt)),
            '-x+y': ((g0, g1), (-it, yt)), '+x+y': ((g1, g1), (it, yt))}


def _sum(a, b):
    return a[0] + b[0], a[1] + b[1]


def plan_pieces(d=(0.0, 0.0)):
    """The stiffened pieces (the top pair's; the bar and foot) in plan, board frame."""
    return unary_union([sg.Polygon([place(x, y, d) for x, y in poly]) for poly in geometry()['front_pieces']])


def plan_neck(gd=(0.0, 0.0), sd=(0.0, 0.0)):
    """The neck in plan on the glass's front: from the foot's bottom edge to the glass's bottom edge (with the glass)."""
    s = strip()
    d = _sum(gd, sd)
    xa = place(s['neck_x'][0], 0, d)[0]
    xb = place(s['neck_x'][1], 0, d)[0]
    y_foot = place(0, s['foot_b'], d)[1]
    return sg.box(xa, P.GLASS[2] + gd[1], xb, max(y_foot + 0.05, P.GLASS[2] + gd[1] + 0.05))


def plan_flex(gd=(0.0, 0.0), sd=(0.0, 0.0)):
    """The whole strip on the glass's front in plan, board frame: its outline up to the glass's bottom edge, so the
    stiffened pieces and the bare flex between and past them (the hinge between the top pair's piece and the bar,
    hinge_y; the neck's root and the neck)."""
    s = strip()
    d = _sum(gd, sd)
    yk_edge = y_mid() + s['mid'] + sd[1] - P.GLASS[2]             # the glass's bottom edge in the flat pattern
    part = sg.Polygon(geometry()['outline']).intersection(sg.box(0.0, -1e3, 1e3, yk_edge))
    polys = [p for p in getattr(part, 'geoms', [part]) if p.geom_type == 'Polygon' and p.area > 1e-6]
    return unary_union([sg.Polygon([place(x, y, d) for x, y in p.exterior.coords]) for p in polys] + [plan_pieces(d)])


def plan_bare(gd=(0.0, 0.0), sd=(0.0, 0.0)):
    """The bare flex on the glass's front in plan (plan_flex less the stiffened pieces), slivers dropped."""
    fl = plan_flex(gd, sd).difference(plan_pieces(_sum(gd, sd))).buffer(-0.01, join_style=2).buffer(0.01, join_style=2)
    return unary_union([p for p in getattr(fl, 'geoms', [fl]) if p.area > 0.01])


def led_boxes(d=(0.0, 0.0)):
    """[(x0, x1, y0, y1)]: each LED's body in plan (its back to its face, its length), board frame."""
    s = strip()
    xa = place(s['rear'], 0, d)[0]
    xb = place(s['face'], 0, d)[0]
    out = []
    for e in s['leds']:
        y = place(0, e['y'], d)[1]
        out.append((xa, xb, y - s['led']['len'] / 2, y + s['led']['len'] / 2))
    return out


def pad_boxes(d=(0.0, 0.0)):
    """[(x0, x1, y0, y1)]: each LED's two pads in plan (PAD), board frame."""
    s = strip()
    xc = place(s['leds'][0]['x'] + PAD['off'], 0, d)[0]
    out = []
    for e in s['leds']:
        y = place(0, e['y'], d)[1]
        for sgn in (-1, 1):
            yc = y + sgn * PAD['at']
            out.append((xc - PAD['w'] / 2, xc + PAD['w'] / 2, yc - PAD['len'] / 2, yc + PAD['len'] / 2))
    return out


def pair_spans(d=(0.0, 0.0)):
    """[(y0, y1)]: each LED pair's length along the edge, board frame (from the chin up)."""
    s = strip()
    out = []
    for c in s['centres']:
        y = place(0, c, d)[1]
        out.append((y - s['half'], y + s['half']))
    return sorted(out)


def levels(thick=0.0, led_dh=0.0):
    """(bar_bottom, bar_top, led_top) in board z: the stack on the glass's front at LIP, pressed down by the fingers when
    it stands taller than the ceiling (the springs under the glass give)."""
    s = strip()
    top = P.LIP + s['stack'] + thick
    dz = min(0.0, (P.LIP + LS['ceiling']) - top)
    return P.LIP + dz, top + dz, top + dz + s['led']['h'] + led_dh


# ---- the tub ------------------------------------------------------------------------------------------------------------

def x_back():
    """The LEDs' backs at their outermost (the glass at its -X wall, the bar at the glass's edge)."""
    s = strip()
    g0, _ = glass_range()
    return P.GLASS[0] + g0 - LS['inset_tol'] + LS['inset'] + (s['rear'] - s['x0'])


def x_cut():
    """The notches' outer edge: LS['led_clr'] outside the LEDs' backs at their outermost (the pads, 0.05 further out, are in
    their pockets: pad_plan())."""
    return x_back() - LS['led_clr']


def x_band():
    """The band's (and the fingers' inner) edge: LS['finger_end'] behind the LEDs' faces at their outermost."""
    s = strip()
    g0, _ = glass_range()
    return P.GLASS[0] + g0 - LS['inset_tol'] + LS['inset'] + (s['face'] - s['x0']) - LS['finger_end']


def notch_spans():
    """[(y0, y1)]: each pair's notch along the edge: its LEDs' ends at every placement, LS['notch_margin'] past them."""
    spans = [pair_spans(_sum(*v)) for v in placements().values()]
    return [(min(sp[i][0] for sp in spans) - LS['notch_margin'], max(sp[i][1] for sp in spans) + LS['notch_margin'])
            for i in range(len(spans[0]))]


def band_span():
    """(y0, y1): the band along the edge, from the first notch's end to the last's."""
    ns = notch_spans()
    return ns[0][0], ns[-1][1]


def pad_plan():
    """The LEDs' pads at every placement, LS['pad_clr'] round: where the skin's underside is raised to LIP +
    LS['pad_pocket'] (most of it is in the notches and the band; the rest lies under the fingers' ends, past the notches'
    ends, and past the band's ends at the +x placements)."""
    return unary_union([sg.box(*b[::2], *b[1::2]).buffer(LS['pad_clr'], join_style=2)
                        for gd, sd in placements().values() for b in pad_boxes(_sum(gd, sd))])


def wrap_face(gd=(0.0, 0.0)):
    """The board y the neck's bend hugs going down: the glass's bottom edge, or the midplate's where the glass sits back
    of it (the glass toward the top of its pocket), 0.05 off."""
    return min(P.GLASS[2] + gd[1], P.MID_Y0) - 0.05


def plan_wrap(gd=(0.0, 0.0), sd=(0.0, 0.0)):
    """The neck's bend over the glass's bottom edge in plan: its width, from the edge out LS['wrap'] / 2 (it rises
    flex_t over the glass's front there and turns down past the edge)."""
    x0, _, x1, _ = plan_neck(gd, sd).bounds
    ye = P.GLASS[2] + gd[1]
    return sg.box(x0, wrap_face(gd) - 0.9 - strip()['flex_t'] - 0.1, x1, ye + 0.05)


def ceiling_plan():
    """The plan the skin's underside is raised over: the whole strip on the glass (its pieces and its bare flex), the neck
    and its bend over the glass's edge, at every placement, LS['margin'] round."""
    shapes = []
    for gd, sd in placements().values():
        shapes.append(plan_flex(gd, sd))
        shapes.append(plan_neck(gd, sd))
        shapes.append(plan_wrap(gd, sd))
    return unary_union([g.buffer(LS['margin'], join_style=2) for g in shapes])


def stop_span():
    """(x0, x1): where the FPC-edge stops open for the neck."""
    xs = [plan_neck(gd, sd).bounds for gd, sd in placements().values()]
    return min(b[0] for b in xs) - LS['stop_gap'], max(b[2] for b in xs) + LS['stop_gap']


def drop_plan():
    """Where the strip on the glass lies past the glass's own outline at any placement (the 5.76's top piece, past the
    glass's top edge), LS['margin'] round, kept off the pocket's -X wall (the glass and the bar meet its plane at worst,
    never pass it); None if nowhere. Inside the glass's outline the strip comes in with the glass, through the pocket; here
    it needs its own way in from the back (drop)."""
    shapes = []
    for gd, sd in placements().values():
        g = sg.box(P.GLASS[0] + gd[0], P.GLASS[2] + gd[1], P.GLASS[1] + gd[0], P.GLASS[3] + gd[1])
        rest = plan_flex(gd, sd).difference(g).buffer(-0.01, join_style=2).buffer(0.01, join_style=2)   # no slivers
        shapes += [p for p in getattr(rest, 'geoms', [rest]) if p.geom_type == 'Polygon' and p.area > 0.01]
    if not shapes:
        return None
    u = unary_union([p.buffer(LS['margin'], join_style=2) for p in shapes])
    u = u.intersection(sg.box(P.POCKET[0], -1e3, 1e3, 1e3))
    return None if u.is_empty else u


def cuts():
    """The cuts that make tub-ls of the tub (board frame): the ceiling (its floor at least LS['floor'] under the glass's
    front, on the layer grid, so a piece that overhangs the glass's edge onto the wall, the 5.76's top pair, settles with
    the glass), the drop corridor under such a piece (its way in from the back, drop_plan()), the notches, the band and the
    stops' gap."""
    import tub as T
    z_ceil = T.tz(P.LIP + LS['ceiling'])
    z_floor = T.tz_down(P.LIP - LS['floor'])
    out = [logo.prism(ceiling_plan(), z_floor, z_ceil)]
    dp = drop_plan()
    if dp is not None:
        out.append(logo.prism(dp, P.Z_SEAM - 1.0, z_floor + 0.01))
    xc, xb = x_cut(), x_band()
    z0, z1 = P.LIP - 0.2, P.Z_FRONT + 0.2
    ns = notch_spans()
    for y0, y1 in ns:
        out.append(box(xc, xb + 0.01, y0, y1, z0, z1))
    out.append(box(xb, P.WINDOW[0] + 0.5, *band_span(), z0, z1))
    out.append(logo.prism(pad_plan(), z_floor, T.tz(P.LIP + LS['pad_pocket'])))
    a, b = stop_span()
    out.append(box(a, b, P.POCKET[2] - 1.0, P.POCKET[2] + 0.01, T.tz(P.DISP_REAR - 0.45) - 0.2, P.LIP + 0.01))
    return out


def build():
    import tub as T
    t = T.build()
    for c in cuts():
        t = t.cut(c)
    return t.clean()


def model(gd=(0.0, 0.0), sd=(0.0, 0.0), thick=0.0, led_dh=0.0, parts=('pieces', 'flex', 'leds', 'wrap'), drop=None):
    """The strip as it sits, board frame (CadQuery): the stiffened pieces (the stack), the LEDs on them, their pads' solder
    (PAD), the bare flex on the glass's front (the hinge between the top pair's piece and the bar, the neck's root and the
    neck: anywhere from lying on the glass up to level with the pieces' flex, the top of the stack), and its bend over the
    glass's bottom edge and down into the chin (the wrap). drop (a board z): every part reaching down to it, i.e. all the
    strip passes through on its way in with the glass, which goes into its pocket straight from the back."""
    s = strip()
    d = _sum(gd, sd)
    zb, zt, zl = levels(thick, led_dh)
    lo = (lambda z: z) if drop is None else (lambda z: drop)
    out = []
    if 'pieces' in parts:
        out.append(logo.prism(plan_pieces(d), lo(zb), zt))
    if 'leds' in parts:
        for x0, x1, y0, y1 in led_boxes(d):
            out.append(box(x0, x1, y0, y1, lo(zt - 0.01), zl))
    if 'pads' in parts:
        for x0, x1, y0, y1 in pad_boxes(d):
            out.append(box(x0, x1, y0, y1, lo(zt - 0.01), zt + PAD['solder']))
    if 'flex' in parts:
        out.append(logo.prism(plan_bare(gd, sd), lo(zb), zt))
    if 'wrap' in parts:
        x0, _, x1, _ = plan_neck(gd, sd).bounds
        y_in, t = wrap_face(gd), 0.9 + s['flex_t']
        zt_ = P.DISP_REAR
        out.append(box(x0, x1, y_in - t, y_in, lo(zt_ - t), zt))                   # over the edge and down past the glass
        out.append(box(x0, x1, y_in - LS['wrap_reach'], y_in, lo(zt_ - t), zt_))   # and on into the chin
    w = out[0]
    for o in out[1:]:
        w = w.union(o)
    return w


def export(out_dir=OUT):
    """tub-ls in the board frame (stl/tub-ls.stl), face down on the bed (print/tub-ls.stl, as the tub prints), in Ian's
    plate frame (step/tub-ls.step); the strip at its nominal place (stl/lightstrip.stl, stl/lightstrip-leds.stl)."""
    import build as B
    out_dir = Path(out_dir)
    t = build()
    B._export_stl(t, out_dir / 'stl' / 'tub-ls.stl')
    B._export_stl(B.print_pose(t, 'face_down'), out_dir / 'print' / 'tub-ls.stl')
    cq.exporters.export(B._to_plate(t), str(out_dir / 'step' / 'tub-ls.step'))
    B._export_stl(model(parts=('pieces', 'flex', 'wrap')), out_dir / 'stl' / 'lightstrip.stl', tol=0.01, ang=0.1)
    B._export_stl(model(parts=('leds',)), out_dir / 'stl' / 'lightstrip-leds.stl', tol=0.01, ang=0.1)
    return t


# ---- checks ---------------------------------------------------------------------------------------------------------------

def _fan(x0, y0, y1, reach, deg, z0, z1):
    """A LED's light in plan: from its face (x0, y0..y1) forward `reach`, spreading `deg` each side, between z0 and z1."""
    t = math.tan(math.radians(deg))
    poly = sg.Polygon([(x0, y0), (x0 + reach, y0 - reach * t), (x0 + reach, y1 + reach * t), (x0, y1)])
    return poly


def peep(band=None):
    """Through the notches and the band, past the glass's edge, the case's inside (the pocket's clearance round the glass, the
    drop corridor) shows where the strip doesn't cover it: its area at each placement; none at nominal and at most 0.25 mm2
    (about the pocket's 0.25 clearance's worth) at a corner. band: the band's span (default band_span())."""
    b0, b1 = band_span() if band is None else band
    cut_plan = unary_union([sg.box(x_cut(), a, x_band(), b) for a, b in notch_spans()] +
                           [sg.box(x_band(), b0, P.WINDOW[0] + 0.5, b1)])
    below = sg.box(P.POCKET[0], P.POCKET[2], P.POCKET[1], P.POCKET[3])
    dp = drop_plan()
    if dp is not None:
        below = below.union(dp)
    seen = {}
    for pn, (gd, sd) in placements().items():
        g = sg.box(P.GLASS[0] + gd[0], P.GLASS[2] + gd[1], P.GLASS[1] + gd[0], P.GLASS[3] + gd[1])
        seen[pn] = round(cut_plan.intersection(below).difference(g).difference(plan_pieces(_sum(gd, sd))).area, 3)
    return dict(ok=seen['nominal'] <= 1e-3 and max(seen.values()) <= 0.25, see_through_mm2=seen)


def check(out_dir=OUT):
    """tub-ls against the strip and the case:
      subset      tub-ls lies inside the tub (every change a cut), so every part that clears the tub clears it
      fit         the strip at nominal and at the four corners of its place, at the nominal, thick and thin stack: its
                  pieces, its bare flex on the glass (the hinge, the neck), the LEDs, their pads' solder (PAD) and the wrap
                  meet tub-ls nowhere (the stack's top may touch the ceiling: it sets it), the LEDs stand at least
                  LS['led_clr'] off it, the pads 0.05
      drop        all the strip passes through on its way in with the glass (straight from the back, its neck bent down
                  round the glass's edge), at every placement and stack: no tub-ls
      active_area nothing of the strip over the active area at any placement; the foot's top edge to it and to the window
      peep        through the notches and the band, past the glass's edge, nothing of the case's inside shows (peep())
      exposed     nothing of tub-ls over any LED at any placement (the LEDs' footprints up past the face)
      light       in front of each LED's face (the part of its length that faces the active area), up to its top and out to
                  the active area: no tub-ls; and the share of each LED's +-60-degree fan toward the active area (to 3
                  past its edge) that tub-ls shades
      led_tops    the LEDs' tops against the face and the slide cover's plate (S['gp'] over the face)
      slide_cover the slide cover (at home) under its plate over the strip's border, at or below the notches' top end: none
                  (it goes on from the far end, so all of that swept along the notches); its plate to the LEDs at their highest
      case        the strip (every placement; the thick and thin stack) against every other part of the case: no overlap
                  (the glass moved with it; the board and the battery, open meshes, by their boxes)
      grid        the heights the cuts set (the ceiling, its floor, the stops' gap's bottom) on the face-down tub's layer grid
      hold        the fingers: how many, their plan area over the bar at nominal, and the midplate's springs at that
                  border
      device      checks.run on the case with tub-ls in place of the tub (out/<size>/light-strip/)"""
    import checks as C
    import slidecover as SC
    out_dir = Path(out_dir)
    st = out_dir / 'stl'
    tub = C.mf_of(C.load(st / 'tub.stl'))
    tls = C.mf_of(C.load(st / 'tub-ls.stl'))
    res, ok = {}, True
    added, removed = C.vol(tls - tub), C.vol(tub - tls)
    res['subset'] = dict(ok=added <= 0.05, added_mm3=round(added, 3), removed_mm3=round(removed, 1))
    ok &= res['subset']['ok']
    # fit
    s = strip()
    fit = {}
    stacks = {'nominal': (0.0, 0.0), 'thick': (LS['stack_tol'], LS['led_h_tol']), 'thin': (-LS['stack_tol'], -LS['led_h_tol'])}
    o_fit = True
    for pn, (gd, sd) in placements().items():
        for sn, (th, dh) in stacks.items():
            if pn != 'nominal' and sn != 'nominal':
                continue
            groups = {k: C.cq_mf(model(gd, sd, th, dh, parts=(k,)), tol=0.01, ang=0.1)
                      for k in ('pieces', 'flex', 'leds', 'pads', 'wrap')}
            ov = {k: round(C.vol(m ^ tls), 4) for k, m in groups.items()}
            gap = {k: round(m.min_gap(tls, 2.0), 3) for k, m in groups.items()}
            good = all(v <= 1e-3 for v in ov.values()) and gap['leds'] >= LS['led_clr'] - 0.02 and gap['pads'] >= 0.04
            fit[f'{pn}/{sn}'] = dict(ok=good, overlap_mm3=ov, least_gap_mm=gap)
            o_fit &= good
    res['fit'] = dict(ok=o_fit, **fit)
    ok &= o_fit
    # drop: the glass goes into its pocket straight from the back (the device's corridor check) with the strip taped on and
    # its neck bent down round the glass's bottom edge: all the strip passes through on the way (model(drop=...)) meets no
    # tub-ls
    drop = {}
    for pn, (gd, sd) in placements().items():
        for sn, (th, dh) in stacks.items():
            if pn != 'nominal' and sn != 'nominal':
                continue
            m = C.cq_mf(model(gd, sd, th, dh, parts=('pieces', 'flex', 'leds', 'pads', 'wrap'), drop=P.Z_SEAM - 2.0),
                        tol=0.01, ang=0.1)
            drop[f'{pn}/{sn}'] = round(C.vol(m ^ tls), 4)
    res['drop'] = dict(ok=all(v <= 1e-3 for v in drop.values()), swept_overlap_mm3=drop)
    ok &= res['drop']['ok']
    # the active area: the strip and the glass move together, the strip LS['y_tol'] along it: nothing of the strip over the
    # active area at any placement; the foot's top edge to the active area (+: off it) and to the window's edge (tub frame;
    # +: under the skin)
    aa_ = {}
    for pn, (gd, sd) in placements().items():
        aa = sg.box(P.AA[0] + gd[0], P.AA[2] + gd[1], P.AA[1] + gd[0], P.AA[3] + gd[1])
        pl = plan_flex(gd, sd)
        foot = pl.intersection(sg.box(P.AA[0] + gd[0], -1e3, 1e3, (P.AA[2] + P.AA[3]) / 2 + gd[1]))
        top = None if foot.is_empty else foot.bounds[3]
        aa_[pn] = dict(over_mm2=round(pl.intersection(aa).area, 3),
                       foot_top_to_aa=None if top is None else round(P.AA[2] + gd[1] - top, 3),
                       foot_top_to_window=None if top is None else round(P.WINDOW[2] - top, 3))
    res['active_area'] = dict(ok=all(v['over_mm2'] <= 1e-6 for v in aa_.values()), by_placement=aa_)
    ok &= res['active_area']['ok']
    res['peep'] = peep()
    ok &= res['peep']['ok']
    # exposed: the LEDs' footprints, from their tops up past the face
    exp = {}
    for pn, (gd, sd) in placements().items():
        zb, zt, zl = levels()
        cols = None
        for x0, x1, y0, y1 in led_boxes(_sum(gd, sd)):
            c_ = C.box_mf(x0, x1, y0, y1, zt, P.Z_FRONT + 2.0)
            cols = c_ if cols is None else cols + c_
        exp[pn] = round(C.vol(cols ^ tls), 4)
    res['exposed'] = dict(ok=all(v <= 1e-3 for v in exp.values()), over_leds_mm3=exp)
    ok &= res['exposed']['ok']
    # light: straight ahead, and the fan
    zb, zt, zl = levels()
    ahead, fan = {}, {}
    far = P.AA[0] + 3.0
    for pn, (gd, sd) in placements().items():
        d = _sum(gd, sd)
        a_ov, f_ov, f_v = 0.0, 0.0, 0.0
        for x0, x1, y0, y1 in led_boxes(d):
            ya, yb = max(y0, P.AA[2] + gd[1]), min(y1, P.AA[3] + gd[1])      # the part of it that faces the active area
            if yb > ya:
                a = C.box_mf(x1, P.AA[0] + gd[0] + 0.5, ya, yb, P.LIP, zl)
                a_ov += C.vol(a ^ tls)
            poly = _fan(x1, y0, y1, far + gd[0] - x1, LS['fan_deg'], P.LIP, zl)
            poly = poly.intersection(sg.box(x1 - 1, P.AA[2] + gd[1], far + 5, P.AA[3] + gd[1]))
            if poly.is_empty:
                continue
            fm = C.mf_of(_tm_prism(poly, P.LIP + 0.01, zl))
            f_v += C.vol(fm)
            f_ov += C.vol(fm ^ tls)
        ahead[pn] = round(a_ov, 4)
        fan[pn] = round(100 * f_ov / f_v, 2) if f_v else None
    res['light'] = dict(ok=all(v <= 1e-3 for v in ahead.values()), ahead_overlap_mm3=ahead, fan_shaded_pct=fan,
                        fan_deg=LS['fan_deg'])
    ok &= res['light']['ok']
    # the LEDs' tops
    lo = levels(-LS['stack_tol'], -LS['led_h_tol'])[2]
    hi = levels(LS['stack_tol'], LS['led_h_tol'])[2]
    gp = SC.S['gp']
    res['led_tops'] = dict(ok=P.Z_FRONT + gp - hi >= 0.15, under_face_mm=[round(P.Z_FRONT - hi, 3), round(P.Z_FRONT - levels()[2], 3),
                                                                     round(P.Z_FRONT - lo, 3)],
                           slide_cover_plate_clear_mm=round(P.Z_FRONT + gp - hi, 3))
    ok &= res['led_tops']['ok']
    # the slide cover: it goes on from the far end, sliding toward the chin with its plate gp over the face, so whatever sits
    # (at home) at or below the notches' top end has swept along them: none of it may lie under the plate over the strip's
    # border. The far end's U wall stays above them. At home its plate clears the LEDs at their highest
    sc = [st / f'slidecover-{n}.stl' for n in ('base', 'back')]
    if all(p.exists() for p in sc):
        cov = C.mf_of(C.load(sc[0])) + C.mf_of(C.load(sc[1]))
        slab = C.box_mf(x_cut() - 0.5, P.WINDOW[0] + 0.5, -100.0, notch_spans()[-1][1] + 0.5, P.LIP, P.Z_FRONT + gp - 0.02)
        under = C.vol(cov ^ slab)
        leds_hi = C.cq_mf(model(thick=LS['stack_tol'], led_dh=LS['led_h_tol'], parts=('leds',)), tol=0.01, ang=0.1)
        g_ = cov.min_gap(leds_hi, 2.0)
        res['slide_cover'] = dict(ok=under <= 1e-3 and g_ >= 0.15, under_plate_over_border_mm3=round(under, 4),
                                  to_leds_at_highest_mm=round(g_, 3))
        ok &= res['slide_cover']['ok']
    # the case: the strip at every placement (and the thick and thin stack at nominal) against every other part, the glass
    # moved with the placement (and down under the thick stack: levels()). The board and the battery are not closed
    # meshes: their boxes against the strip's
    import numpy as np
    import trimesh
    skip = ('tub', 'tub-ls', 'lightstrip', 'lightstrip-leds', 'usb_plug', 'slidecover')
    p_mf, p_box = {}, {}
    for f in sorted(st.glob('*.stl')):
        if f.stem in skip or '-inlay-' in f.stem:
            continue
        try:
            p_mf[f.stem] = C.mf_of(C.load(f))
        except ValueError:
            p_box[f.stem] = trimesh.load(str(f)).bounds
    worst = {n: [0.0, 9.0] for n in p_mf}
    sb = None
    for pn, (gd, sd) in placements().items():
        for sn, (th, dh) in stacks.items():
            if pn != 'nominal' and sn != 'nominal':
                continue
            m = C.cq_mf(model(gd, sd, th, dh), tol=0.01, ang=0.1)
            b = np.array(m.bounding_box()).reshape(2, 3)
            sb = b if sb is None else np.array([np.minimum(sb[0], b[0]), np.maximum(sb[1], b[1])])
            dz = levels(th, dh)[0] - P.LIP
            for n, o in p_mf.items():
                if n == 'glass':
                    o = o.translate([gd[0], gd[1], dz])
                worst[n][0] = max(worst[n][0], C.vol(m ^ o))
                worst[n][1] = min(worst[n][1], m.min_gap(o, 3.0))
    boxes = {n: round(float(max(np.max(b[0] - sb[1]), np.max(sb[0] - b[1]))), 2) for n, b in p_box.items()}
    res['case'] = dict(ok=all(v <= 1e-3 for v, _ in worst.values()) and all(g > 0.5 for g in boxes.values()),
                       overlap_mm3={n: round(v, 4) for n, (v, _) in worst.items()},
                       least_gap_mm={n: round(g, 3) for n, (_, g) in worst.items()}, box_gap_mm=boxes)
    ok &= res['case']['ok']
    # the heights the cuts set, on the face-down tub's layer grid (a height on a layer's mid-plane flips between slices)
    import tub as T
    hz = {'ceiling': T.tz(P.LIP + LS['ceiling']), 'floor': T.tz_down(P.LIP - LS['floor']),
          'pad_pockets': T.tz(P.LIP + LS['pad_pocket']), 'stops_bottom': T.tz(P.DISP_REAR - 0.45) - 0.2}
    off = {k: round(((P.Z_FRONT - z) / P.LAYER) % 1.0, 3) for k, z in hz.items()}
    res['grid'] = dict(ok=all(min(v, 1.0 - v) <= 0.05 for v in off.values()), layers_from_face={k: round((P.Z_FRONT - z) / P.LAYER, 3)
                                                                                                 for k, z in hz.items()})
    ok &= res['grid']['ok']
    # hold: the fingers over the bar at nominal
    z_ceil = T.tz(P.LIP + LS['ceiling'])
    band = sg.box(x_cut(), min(sp[0] for sp in notch_spans()), x_band(), max(sp[1] for sp in notch_spans()))
    fingers = band.difference(unary_union([sg.box(x_cut(), a, x_band(), b) for a, b in notch_spans()])).difference(pad_plan())
    bar = plan_pieces()
    on_bar = [g.intersection(bar).area for g in getattr(fingers, 'geoms', [fingers]) if g.intersection(bar).area > 0.05]
    import midplate
    springs = [sp for sp in midplate.spring_layout() if sp[0] < P.GLASS[0] + 8.0]
    res['hold'] = dict(fingers=len(on_bar), finger_area_on_bar_mm2=[round(a, 2) for a in on_bar], underside_z=round(z_ceil, 3),
                       bar_top_gap_nominal_mm=round(z_ceil - levels()[1], 3),
                       springs_at_this_border=[[round(v, 2) for v in sp[:2]] for sp in springs])
    # the case with tub-ls
    vd = out_dir / 'light-strip'
    for sub in ('stl', 'print'):
        (vd / sub).mkdir(parents=True, exist_ok=True)
        for f in (out_dir / sub).glob('*.stl'):
            if f.stem in ('tub-ls',) or f.stem.startswith('slidecover') or f.stem.startswith('lightstrip'):
                continue
            src = out_dir / sub / 'tub-ls.stl' if f.stem == 'tub' else f
            shutil.copyfile(src, vd / sub / f.name)
    import checks
    dev = checks.run(vd)
    bad = [k for k, v in dev.items() if isinstance(v, dict) and v.get('ok') is False]
    res['device'] = dict(ok=not bad, failing=bad, checks={k: v.get('ok') for k, v in dev.items() if isinstance(v, dict) and 'ok' in v})
    ok &= res['device']['ok']
    res['ok'] = bool(ok)
    return res


def _tm_prism(poly, z0, z1):
    import trimesh
    return trimesh.creation.extrude_polygon(poly, z1 - z0).apply_translation([0, 0, z0])


# ---- pictures -------------------------------------------------------------------------------------------------------------

PICTURES = ('ls_front.png', 'ls_device.png', 'ls_edge.png', 'ls_corner.png', 'ls_cut_led.png', 'ls_cut_finger.png',
            'ls_cut_along.png', 'ls_cut_corner.png', 'ls_cut_top.png', 'ls_concept_hidden.png')


def concept_hidden():
    """Not built: the hidden alternative at the strip's edge, for the comparison picture only (a block round the edge):
    the face 0.6 higher, the LEDs under 0.4 of skin with 0.215 over them, the light's path under it to the window, the
    bar's outer part under the fingers' 0.4 ceiling."""
    import tub as T
    rise = 0.6
    yc = (P.AA[2] + P.AA[3]) / 2
    blk = box(P.OUT_X0 - 1, P.GLASS[0] + 9, yc - 25, yc + 25, P.Z_SEAM, P.Z_FRONT + rise + 0.1)
    b = T.outer_body(P.Z_SEAM, P.Z_FRONT + rise, front=True).intersect(blk)
    b = b.cut(T.cavity()).cut(box(*P.WINDOW, P.LIP - 0.2, P.Z_FRONT + rise + 0.2))
    b = b.cut(box(x_cut(), P.WINDOW[0] + 0.5, yc - 26, yc + 26, P.LIP - 0.01, P.LIP + strip()['stack'] + strip()['led']['h'] + 0.215))
    b = b.cut(box(P.POCKET[0] - 0.2, x_cut() + 0.01, yc - 26, yc + 26, P.LIP - 0.01, P.LIP + LS['ceiling']))
    return b


def pictures(out_dir=OUT):
    """Pictures first (Ian's rule for anything outside): the front as Ian sees it (the strip's edge on the left), the whole
    device with the strip; the strip's edge close up (the LEDs in their notches, the fingers between) and its bottom corner
    (the foot, the neck going over the glass's edge, the stops opened); true sections across an LED and a finger (with the
    slide cover's plate over the face), along the LEDs, through the neck; and the hidden alternative's section (not built:
    the face 0.6 higher, so the slide cover as it is would not go on)."""
    import pictures as PI
    from render import render
    import build as B
    out_dir = Path(out_dir)
    st, pic = out_dir / 'stl', out_dir / 'pictures'
    tmp = out_dir / 'lightstrip_tmp'
    tmp.mkdir(parents=True, exist_ok=True)
    s = lambda n: str(st / f'{n}.stl')
    Cc = PI.C
    col_strip, col_led = '#202124', '#f0b429'
    caps = [(s(f'keycap-{r}'), Cc['keycap'], 1.0) for r in P.BOTTOM_SWITCHES]
    strip_items = [(s('lightstrip'), col_strip, 1.0), (s('lightstrip-leds'), col_led, 1.0)]
    front = [(s('tub-ls'), Cc['tub'], 1.0), (s('glass'), Cc['glass'], 1.0)] + strip_items + caps
    for old in pic.glob('ls_*.png'):
        if old.name not in PICTURES:
            old.unlink()
    render(front, pic / 'ls_front.png', view='front', ortho=True)
    shell = [(s(n), Cc[n], 1.0) for n in ('back', 'cover', 'grip')]
    render(front + shell, pic / 'ls_device.png', view='land_iso')
    yc = (P.AA[2] + P.AA[3]) / 2
    ns = notch_spans()
    i = len(ns) // 2
    foc = (P.OUT_X0 - 1, P.GLASS[0] + 9, ns[i - 1][0] - 2, ns[i][1] + 2, P.Z_SEAM, P.Z_FRONT + 1)
    render(front, pic / 'ls_edge.png', view='iso_front', focus=foc)
    a, b = stop_span()
    foc2 = (P.OUT_X0 - 1, b + 3, P.OUT_Y0 + 2, ns[0][1] + 3, P.Z_SEAM - 1, P.Z_FRONT + 1)
    render([(s('tub-ls'), Cc['tub'], 1.0), (s('glass'), Cc['glass'], 1.0)] + strip_items, pic / 'ls_corner.png',
           view='iso_front', focus=foc2)
    # sections
    cover = [(s('slidecover-base'), '#7a8fa6'), (s('slidecover-back'), '#5f7690')] if (st / 'slidecover-base.stl').exists() else []
    fill = [(s('tub-ls'), Cc['tub']), (s('glass'), '#8a8a84'), (s('midplate'), Cc['midplate']), (s('lightstrip'), col_strip),
            (s('lightstrip-leds'), '#d9c98f')] + cover
    win = (P.OUT_X0 - 0.8, P.GLASS[0] + 6.5, P.Z_SEAM - 0.3, P.Z_FRONT + 0.9)
    s_ = strip()
    y_led = place(0, s_['leds'][len(s_['leds']) // 2]['y'])[1]
    PI.section_plot(fill, 'y', y_led, win, pic / 'ls_cut_led.png',
                    title=f'across an LED (y {y_led:.1f}): in its notch, its top at the face; the slide cover\'s plate over it', scale=110)
    yf = (ns[i - 1][1] + ns[i][0]) / 2
    PI.section_plot(fill, 'y', yf, win, pic / 'ls_cut_finger.png',
                    title=f'across a finger (y {yf:.1f}): over the bar\'s flex, {LS["ceiling"] - s_["stack"]:.3f} above it', scale=110)
    xm = (place(s_['rear'], 0)[0] + place(s_['face'], 0)[0]) / 2
    PI.section_plot(fill, 'x', xm, (ns[i - 1][0] - 3, ns[i][1] + 3, P.LIP - 1.2, P.Z_FRONT + 0.9), pic / 'ls_cut_along.png',
                    title=f'along the LEDs (x {xm:.1f}): two pairs in their notches, a finger between, pocketed over the pads',
                    scale=40)
    dp = drop_plan()
    if dp is not None:
        xt = (dp.bounds[0] + dp.bounds[2]) / 2
        top = fill + [(s('back'), Cc['back']), (s('cover'), Cc['cover'])]
        PI.section_plot(top, 'x', xt, (P.GLASS[3] - 6, P.GLASS[3] + 5, P.Z_SEAM - 1.5, P.Z_FRONT + 0.9), pic / 'ls_cut_top.png',
                        title=f'through the top piece (x {xt:.1f}): past the glass, open from the back',
                        scale=55)
    xn = (a + b) / 2
    chin = fill + [(s('back'), Cc['back']), (s('cover'), Cc['cover'])]
    PI.section_plot(chin, 'x', xn, (P.GLASS[2] - 9, P.GLASS[2] + 6, P.Z_SEAM - 4.0, P.Z_FRONT + 0.9), pic / 'ls_cut_corner.png',
                    title=f'through the neck (x {xn:.1f}): over the glass\'s edge, down past it, into the open chin', scale=55)
    cb = concept_hidden()
    p_cb = tmp / 'concept-hidden.stl'
    B._export_stl(cb, p_cb, tol=0.01, ang=0.1)
    PI.section_plot([(str(p_cb), '#c9b48a'), (s('glass'), '#8a8a84'), (s('midplate'), Cc['midplate']), (s('lightstrip'), col_strip),
                     (s('lightstrip-leds'), '#d9c98f')], 'y', y_led, win, pic / 'ls_concept_hidden.png',
                    title='NOT BUILT, the hidden alternative: the face 0.6 higher, 0.4 of skin over the LEDs (needs a new slide cover)',
                    scale=110)
    for p in tmp.glob('*'):
        p.unlink()
    tmp.rmdir()
    return [p for p in PICTURES if (pic / p).exists()]


def info():
    s = strip()
    xs = place(s['rear'], 0)[0], place(s['face'], 0)[0]
    return dict(strip=dict(source=str(GEOM.relative_to(ROOT)), stack=round(s['stack'], 3), led=s['led'],
                           bar_outer_edge_x=round(place(s['x0'], 0)[0], 3), led_back_face_x=[round(v, 3) for v in xs],
                           pairs_y=[round(place(0, c)[1], 2) for c in s['centres']],
                           top_end_y=round(place(0, s['top_y'])[1], 2), foot_bottom_y=round(place(0, s['foot_b'])[1], 2),
                           neck_x=[round(place(v, 0)[0], 2) for v in s['neck_x']]),
                glass=dict(x0=round(P.GLASS[0], 3), y0=round(P.GLASS[2], 3), range=glass_range()),
                active_area=[round(v, 3) for v in P.AA], window=[round(v, 3) for v in P.WINDOW],
                tub=dict(x_cut=round(x_cut(), 3), x_band=round(x_band(), 3),
                         notches=[[round(a, 2), round(b, 2)] for a, b in notch_spans()],
                         pad_pockets_z=round(P.LIP + LS['pad_pocket'], 3), pad_pockets_mm2=round(pad_plan().area, 2),
                         drop=None if drop_plan() is None else [round(v, 3) for v in drop_plan().bounds],
                         stops_open_x=[round(v, 2) for v in stop_span()], ceiling_z=round(P.LIP + LS['ceiling'], 3),
                         window_x_was=round(P.WINDOW[0], 3)),
                levels=dict(zip(('bar_bottom', 'bar_top', 'led_top'), [round(v, 3) for v in levels()])), LS=LS)


if __name__ == '__main__':
    import sys
    import time
    t0 = time.time()
    t = export(OUT)
    print(P.SIZE, 'exported', f'{time.time() - t0:.0f}s', 'solids', len(t.solids().vals()), 'valid', t.val().isValid(), flush=True)
    rep = dict(info=info())
    if '--no-check' not in sys.argv:
        rep['check'] = check(OUT)
        print(P.SIZE, 'check', 'ok' if rep['check']['ok'] else 'FAIL', f'{time.time() - t0:.0f}s', flush=True)
        for k, v in rep['check'].items():
            if isinstance(v, dict):
                print('  ', k, json.dumps(v, default=str)[:700])
    (OUT / 'lightstrip.json').write_text(json.dumps(rep, indent=1, default=str))
    if '--no-pictures' not in sys.argv:
        print(P.SIZE, 'pictures', pictures(OUT), f'{time.time() - t0:.0f}s')
