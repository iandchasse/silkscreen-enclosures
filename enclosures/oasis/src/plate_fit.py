"""Fit where a part sits in one of Ian's plate G-codes (ElegooSlicer, several parts, no object labels): its first layer
rasterised and cross-correlated (FFT) against the same part's first layer in a CLI slice of it alone, over the four
quarter turns. Returns the map from the CLI slice's bed to Ian's bed; then reads the front keys' noses back (nose_read) on
Ian's layers through it."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[0]))
import params as P
import slice as SL
import tub as T
import nose_read as NR

RES = 0.2


def raster(segs, lo, shape):
    img = np.zeros(shape, np.float32)
    for x0, y0, x1, y1, role, w in segs:
        n = max(2, int(np.hypot(x1 - x0, y1 - y0) / (RES / 2)) + 1)
        xs = np.linspace(x0, x1, n)
        ys = np.linspace(y0, y1, n)
        i = ((xs - lo[0]) / RES).astype(int)
        j = ((ys - lo[1]) / RES).astype(int)
        ok = (i >= 0) & (i < shape[0]) & (j >= 0) & (j < shape[1])
        img[i[ok], j[ok]] = 1.0
    return img


def fit(ian_g, cli_g, z=0.2):
    li, lc = SL.layers(ian_g), SL.layers(cli_g)
    si, sc = li[min(li)], lc[min(lc)]
    lo = np.array([-10.0, -10.0])
    N = int(300 / RES)
    A = raster(si, lo, (N, N))
    best = None
    pts = np.array([(s[0], s[1]) for s in sc] + [(s[2], s[3]) for s in sc])
    c0 = pts.mean(0)
    for k in range(4):
        th = k * np.pi / 2
        R = np.array([[np.cos(th), -np.sin(th)], [np.sin(th), np.cos(th)]])
        segs = []
        for x0, y0, x1, y1, role, w in sc:
            a = R @ (np.array([x0, y0]) - c0) + 130
            b = R @ (np.array([x1, y1]) - c0) + 130
            segs.append((a[0], a[1], b[0], b[1], role, w))
        B = raster(segs, lo, (N, N))
        F = np.fft.irfft2(np.fft.rfft2(A) * np.conj(np.fft.rfft2(B)), s=A.shape)
        idx = np.unravel_index(np.argmax(F), F.shape)
        sh = np.array([(idx[0] if idx[0] < N // 2 else idx[0] - N) * RES, (idx[1] if idx[1] < N // 2 else idx[1] - N) * RES])
        score = F[idx] / B.sum()
        if best is None or score > best[0]:
            best = (score, k, R, sh)
    score, k, R, sh = best
    # cli bed point p -> ian bed: R (p - c0) + 130 + sh
    return dict(score=float(score), quarter_turns=k, R=R, c0=c0, shift=sh,
                to_ian=lambda x, y: tuple(R @ (np.array([x, y]) - c0) + 130 + sh))


def noses(ian_g, cli_g):
    f = fit(ian_g, cli_g)
    lay_c = SL.layers(cli_g)
    dx, dy = SL._bed_offset(lay_c, 'tub')
    to_print = SL._print_xy('tub')
    lay = SL.layers(ian_g)
    zs = sorted(lay)

    def bed(x, y):
        px, py, _ = to_print(x, y, 0.0)
        return f['to_ian'](px + dx, py + dy)
    yb, yr, yf = T.rod_y()
    ze, lo, hi = T.rod_z()
    out = dict(fit_score=round(f['score'], 3), quarter_turns=f['quarter_turns'], shift=[round(v, 2) for v in f['shift']], keys={})
    for x, ref in zip(P.KEY_X, P.BOTTOM_SWITCHES):
        rows = []
        for zn in (lo + 0.1, P.NOSE_Z, hi - 0.1):
            lz = SL._layer_at(zs, P.Z_FRONT - zn)
            off = []
            for ox in (-2.0, -1.0, 0.0, 1.0, 2.0):
                b0, b1 = bed(x + ox, yf + 1.0), bed(x + ox, yf - 1.0)
                d = SL._first_cover(lay[lz], b0, b1)
                off.append(None if d is None else round(1.0 - d, 3))
            bx, by = bed(x, yf)
            # the seam: outer-wall loop starts within the nose's box (its face +-0.6 along Y, the rod's width along X)
            near = []
            for sx, sy in NR.seams(ian_g, lz):
                # back to board offsets: invert the quarter turn
                v = f['R'].T @ (np.array([sx, sy]) - 130 - f['shift']) + f['c0']
                ux, uy = v[0] - dx, v[1] - dy                     # the CLI print frame (x, -y)
                if abs(ux - x) < P.ROD['w'] / 2 + 0.6 and abs(-uy - yf) < 1.2:
                    near.append([round(ux - x, 2), round(-uy - yf, 2)])
            rows.append(dict(z_board=round(zn, 2), layer=lz, face_offset=off, seams_on_nose=near))
        out['keys'][ref] = rows
    return out


if __name__ == '__main__':
    print(json.dumps(noses(sys.argv[1], sys.argv[2]), indent=1))
