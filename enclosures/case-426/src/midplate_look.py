"""The midplate's openings in plan (the "ripple" look): a roomy rounded bay over each group of through-hole leads, and
between them windows divided by ribs in arcs spreading from the H6 pin. Plan geometry only (shapely); midplate.py cuts
what openings() returns through the plate, then cuts every lead hole as it always has.

What must stay solid is kept out of every opening: a rim at the plate's edge, the battery's ground, a boss round each
pin and the plate at both ends of every spring."""
import math
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import params as P

# ---- the bays over the leads (CAD x, y) ----------------------------------------------------------------------------
# (what each covers; a new board that moves a part needs its bay moved: midplate.py's lead holes still cut whatever a
# bay misses, as a scallop)
BAY_LOW = ([(47.2, 23.4), (55.4, 23.4), (58.8, 27.2), (58.8, 49.0), (47.2, 49.0)], 3.4)     # SW11 and J1
BAY_MID = ((53.2, 55.2, 59.35, 80.6), 1.9)                                                  # SW1 and SW4
BAY_J5 = ((47.3, 79.3, 52.0, 84.9), 1.6)
BAY_TOP = ((53.3, 87.4, 58.95, 101.5), 2.0)                                                 # SW10, joined to J6's:
BAY_J6 = ((42.6, 98.45, 59.4, 105.0), 2.6)
BAY_LEFT = ((0.95, 55.1, 7.25, 80.65), 2.5)                                                 # SW5 and SW7
BAY_J7 = ((14.1, 72.4, 27.0, 78.2), 2.8)                                                    # the card socket's two

RIM = 3.0                       # a free window keeps this much plate at the edge,
WEB = 2.6                       # this much to a bay or a spring's window
EDGE_KEEP = 0.95                # no opening comes nearer the plate's edge than this
PIN_KEEP, PIN_FIELD = 2.45, 3.5  # radius kept solid round a pin; no free window within PIN_FIELD
MIN_RADIUS = 0.6                # openings are opened by this: no slivers, no inside corner sharper
# the ripple: arcs about H6 (their centre radii), RIB wide, and spokes (angle in degrees, from radius)
ARCS = (9.6, 20.6, 32.8, 45.4)
SPOKES = ((72, 0), (162, 0), (252, 0), (342, 0), (117, 20.6), (27, 20.6))
RIB = 2.9
WINDOW_R, WINDOW_MIN = 1.8, 34.0   # a free window's corner radius, and the least area that is cut (mm2)
Q = 24                             # segments per quarter circle


def _round(poly, r):
    """Convex corners rounded by r."""
    return poly.buffer(-r, quad_segs=Q).buffer(r, quad_segs=Q)


def _polys(geom):
    return [g for g in getattr(geom, 'geoms', [geom]) if g.geom_type == 'Polygon' and not g.is_empty]


def bays():
    low = _round(Polygon(BAY_LOW[0]), BAY_LOW[1])
    mid, j5, left, j7 = (_round(box(*b), r) for b, r in (BAY_MID, BAY_J5, BAY_LEFT, BAY_J7))
    top = unary_union([_round(box(*BAY_TOP[0]), BAY_TOP[1]), _round(box(*BAY_J6[0]), BAY_J6[1])])
    top = top.buffer(2.2, quad_segs=Q).buffer(-2.2, quad_segs=Q).difference(box(48.0, 87.0, 53.3, 98.45))
    return [low, mid, j5, top, left, j7]


def _anchors(springs, length):
    """The plate at both ends of every spring: what each strip hangs from."""
    out = []
    for cx, cy, axis in springs:
        for e in (-1, 1):
            a0, a1 = length / 2 - 0.1, length / 2 + 2.0
            along = sorted((e * a0, e * a1))
            if axis == 'x':
                # the two bottom springs: out to the plate's edge on the outer end
                outer = (e < 0) == (cx < 30)
                if outer:
                    along = sorted((e * (length / 2 - 2.0), e * (length / 2 + 4.0)))
                else:
                    along = sorted((e * length / 2, e * (length / 2 + 2.4)))
                out.append(box(cx + along[0], cy - 3.5, cx + along[1], cy + 4.1))
            else:
                out.append(box(cx - 2.4, cy + along[0], cx + 2.4, cy + along[1]))
    return unary_union(out)


def _arc_ribs(centre):
    cx, cy = centre
    ribs = [Point(cx, cy).buffer(r + RIB / 2, quad_segs=4 * Q).difference(Point(cx, cy).buffer(r - RIB / 2, quad_segs=4 * Q))
            for r in ARCS]
    for deg, r0 in SPOKES:
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        ribs.append(LineString([(cx + r0 * c, cy + r0 * s), (cx + 75 * c, cy + 75 * s)]).buffer(RIB / 2, quad_segs=Q))
    return unary_union(ribs)


def openings(outline, springs, spring_windows, spring_l, pins, h6):
    """-> [shapely Polygon]: what is cut through the plate besides the lead holes and the springs' windows.
    outline: the plate's plan; springs: midplate.SPRINGS; spring_windows: their plan polygons; pins: [(x, y)]."""
    wins = unary_union(spring_windows)
    pin = lambda r: unary_union([Point(*c).buffer(r, quad_segs=Q) for c in pins])
    battery_y = P.BATT['y'][0] - 1.3
    battery = box(-5.0, battery_y, P.BATT['x'][1] + 3.2, P.POCKET_Y1 + 3.0)
    anchors = _anchors(springs, spring_l)
    bay = unary_union(bays())
    bottom = max(w.bounds[3] for w, s in zip(spring_windows, springs) if s[2] == 'x') + WEB
    field = (outline.buffer(-RIM, quad_segs=Q)
             .difference(bay.buffer(WEB, quad_segs=Q))
             .difference(wins.buffer(WEB - 0.3, quad_segs=Q))
             .difference(pin(PIN_FIELD))
             .difference(anchors.buffer(0.6))
             .difference(box(-5.0, battery_y - 2.2, P.POCKET_X1 + 3.0, P.POCKET_Y1 + 3.0))
             .difference(box(-5.0, -5.0, P.POCKET_X1 + 3.0, bottom)))
    free = []
    for cell in _polys(field.difference(_arc_ribs(h6))):
        free += [q for q in _polys(_round(cell, WINDOW_R)) if q.area > WINDOW_MIN]
    keep = unary_union([outline.difference(outline.buffer(-EDGE_KEEP, join_style='mitre')), battery, pin(PIN_KEEP), anchors])
    cut = unary_union(bays() + free).difference(keep)
    cut = cut.buffer(-MIN_RADIUS, quad_segs=Q).buffer(MIN_RADIUS, quad_segs=Q).difference(keep)
    return [g.simplify(0.01) for g in _polys(cut) if g.area > 1.0]
