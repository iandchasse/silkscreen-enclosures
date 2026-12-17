"""Read the front keys' noses back from a tub G-code (Ian's real job or a CLI slice): per key, the nose's face as laid on
the layers through its flat, and where each layer's outer-wall seam sits relative to the nose. Board frame via
slice._bed_offset / _print_xy (the tub prints face down: x -> x, y -> -y, z -> Z_FRONT - z)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
import params as P
import slice as SL
import tub as T


def seams(gcode, z_want):
    """[(x, y)] bed points where an outer-wall loop starts on the layer at z_want (the first extruding move after a
    travel, inside an Outer wall block)."""
    out, z, role, x, y, prev_travel, in_layer = [], None, None, 0.0, 0.0, True, False
    for line in Path(gcode).read_text(errors='ignore').splitlines():
        if line.startswith(';Z:'):
            z = round(float(line[3:]), 3)
            in_layer = abs(z - z_want) < 1e-6
        elif line.startswith(';TYPE:'):
            role = line[6:].strip()
        elif line.startswith(('G1 ', 'G0 ', 'G2 ', 'G3 ')):
            v = {}
            for q in line.split(';')[0].split()[1:]:
                if q[0] in 'XYE' and len(q) > 1:
                    try:
                        v[q[0]] = float(q[1:])
                    except ValueError:
                        pass
            nx, ny = v.get('X', x), v.get('Y', y)
            ext = v.get('E', 0.0) > 0
            if in_layer and ext and prev_travel and role == 'Outer wall':
                out.append((x, y))
            prev_travel = not ext
            x, y = nx, ny
    return out


def main(gcode, name='tub'):
    lay = SL.layers(gcode)
    zs = sorted(lay)
    dx, dy = SL._bed_offset(lay, name)
    to_print = SL._print_xy(name)

    def bed(x, y, z=0.0):
        px, py, pz = to_print(x, y, z)
        return px + dx, py + dy, pz
    yb, yr, yf = T.rod_y()
    ze, lo, hi = T.rod_z()
    res = {'bed_offset': [round(dx, 3), round(dy, 3)], 'keys': {}}
    for x, ref in zip(P.KEY_X, P.BOTTOM_SWITCHES):
        rows = []
        for zn in (lo + 0.1, P.NOSE_Z, hi - 0.1):
            lz = SL._layer_at(zs, P.Z_FRONT - zn)
            off = []
            for ox in (-2.0, -1.0, 0.0, 1.0, 2.0):
                b0 = bed(x + ox, yf + 1.0)
                b1 = bed(x + ox, yf - 1.0)
                d = SL._first_cover(lay[lz], b0[:2], b1[:2])
                off.append(None if d is None else round(1.0 - d, 3))
            sm = []
            for sx, sy in seams(gcode, lz):
                bx, by, _ = bed(x, yf)
                if abs(sx - bx) < 3.5 and abs(sy - by) < 2.5:
                    sm.append([round(sx - bx, 2), round(by - sy, 2)])
            rows.append(dict(z_board=round(zn, 2), layer=lz, face_offset=off, seams_near_nose=sm))
        res['keys'][ref] = rows
    return res


if __name__ == '__main__':
    g = sys.argv[1]
    print(json.dumps(main(g), indent=1))
