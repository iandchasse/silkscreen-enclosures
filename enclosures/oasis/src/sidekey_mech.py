"""v6: the side keys' mechanics (checks.side_keys), the design study's model (README v6).

A flexure tab in the T cover at the spine's edge, hinged inboard along Y, a rod hanging inside the wall to a nose on the
plunger. Local frame per key: u outward from the flexure's end (the rigid tab starts at u = 0), h below the flexure's
mid-plane (device +Z). The flexure is a cantilever u in [-L, 0], t thick, b wide: [V, M] = K [w, theta] at its end.
Forces on the key: the press P (direction (cu, cz)) at (u_p, h_p); the switch's push N (+u) at the nose (u_n, h_n) and
friction mu N on it (-h: the nose slides +h); the stops' reactions (-h).
"""
import itertools
import json
import math

import numpy as np

E = 3000.0
MU = 0.3
SW = {'MJTP': (1.27, 1.57, 1.86), 'TS365': (1.96, 2.45, 2.94)}
TRAVEL = (0.15, 0.25, 0.45)
REST = dict(load=0.3, pretravel=0.5)
REACH = (0.39, 0.34)          # typical, worst: plunger travel left at the case stop (the 4.26's REACH_LEFT)
PRINT = 0.10
Z_BACK = -6.7
PLUNGER_ZC = -2.7089 - 0.10   # as the board sits (BOARD_DZ)


def make_key(ref, board=None):
    """The key's numbers in its own frame (sidekeys.kinematics), the plunger's tip on `board` ('1.0' or '1.03'; the
    key's own by default): u_n moves with the tip (u outward from the flexure's end)."""
    import params as P
    import sidekeys
    k = dict(sidekeys.kinematics(ref))
    k['EI'] = E * k['b'] * k['t'] ** 3 / 12
    g = sidekeys.geometry(ref)
    if board is not None and board != g['board']:
        d = P.SIDE_REV103.get(ref, 0.0) * (1 if board == '1.03' else -1)     # how much further out the tip stands
        k['u_n'] += d
        k['g_shift'] = -d                                    # the rest gap on that board: d less
    else:
        k['g_shift'] = 0.0
    return k


def N_of(th, k, g, f):
    x = th * k['h_n'] - g
    if x <= 0:
        return 0.0
    return f[1] / TRAVEL[1] * x if x < TRAVEL[1] else f[2]


def strain(V, M, k):
    return max(abs(M), abs(M + V * k['L'])) * (k['t'] / 2) / k['EI']


def contact(k, P, at, d, g, G, g_l, f):
    """The key under a press P at point `at` ('c', 'f', 'm') in direction d (cu, cz): an exact solve. The switch acts in
    one of five regimes (free: no contact; spring: its pre-click spring f[1] / TRAVEL[1]; click: held at the click, its
    force anywhere from f[1] to f[2] (the jump between the spring's last and the force past it: without it a press that
    needs a force in between had no state); over: past the click, f[2]; stop: at its stop, f[2] plus a reaction), each stop (the flank on the notch's floor after G, the rod's foot on the
    ledge after g_l) bears or not: every combination is one linear solve of K [w, theta] = loads, kept if consistent.
    Friction mu N on the nose. Returns the state or None."""
    L, ei, h, un = k['L'], k['EI'], k['h_n'], k['u_n']
    K = np.linalg.inv(np.array([[L ** 3 / 3, L ** 2 / 2], [L ** 2 / 2, L]]) / ei)
    cu, cz = d
    u_p, h_p = k['u_' + at], k['h_' + at]
    Fp = np.array([P * cz, P * cz * u_p - P * cu * h_p])
    arm = np.array([MU, h + MU * un])                         # the switch's push N acts as -N arm on [V, M]
    ks = f[1] / TRAVEL[1]
    pts = {'flank': (k['u_b'], G), 'ledge': (k['u_r'], g_l)}
    for regime in ('free', 'spring', 'click', 'over', 'stop'):
        for act in itertools.product((0, 1), repeat=2):
            names = [n for n, a in zip(('flank', 'ledge'), act) if a]
            n_u = 2 + len(names) + (1 if regime in ('stop', 'click') else 0)
            A = np.zeros((n_u, n_u))
            b = np.zeros(n_u)
            A[:2, :2] = K
            b[:2] = Fp
            if regime == 'spring':                           # N = ks (theta h - g)
                A[:2, 1] += arm * ks * h
                b[:2] += arm * ks * g
            elif regime in ('over', 'stop'):
                b[:2] -= arm * f[2]
            for j, nm in enumerate(names):
                u_s, gap = pts[nm]
                A[:2, 2 + j] = np.array([1.0, u_s])
                A[2 + j, :2] = np.array([1.0, u_s])
                b[2 + j] = gap
            if regime in ('stop', 'click'):                   # push held (TRAVEL[2] / TRAVEL[1]); the unknown: Q / N
                jq = 2 + len(names)
                A[:2, jq] = arm
                A[jq, 1] = 1.0
                b[jq] = (g + (TRAVEL[2] if regime == 'stop' else TRAVEL[1])) / h
            try:
                x = np.linalg.solve(A, b)
            except np.linalg.LinAlgError:
                continue
            w, th = x[0], x[1]
            push = th * h - g
            reac = {nm: x[2 + j] for j, nm in enumerate(names)}
            Q = x[-1] if regime in ('stop', 'click') else 0.0
            tol = 1e-7
            if any(r < -tol for r in reac.values()) or Q < -tol:
                continue
            if regime == 'click' and not (f[1] - tol <= Q <= f[2] + tol):
                continue
            if regime == 'free' and push > tol:
                continue
            if regime == 'spring' and not (-tol <= push <= TRAVEL[1] + tol):
                continue
            if regime == 'over' and not (TRAVEL[1] - tol <= push <= TRAVEL[2] + tol):
                continue
            if any(nm not in names and w + th * pts[nm][0] > pts[nm][1] + tol for nm in pts):
                continue
            N = {'free': 0.0, 'spring': ks * max(push, 0.0), 'click': Q, 'over': f[2], 'stop': f[2] + Q}[regime]
            V = Fp[0] - arm[0] * N - sum(reac.get(n, 0.0) for n in pts)
            M = Fp[1] - arm[1] * N - sum(reac.get(n, 0.0) * pts[n][0] for n in pts)
            stops = names + (['switch'] if regime == 'stop' else [])
            return dict(P=P, stops=stops, regime=regime, N=round(N, 2), strain_pct=round(100 * strain(V, M, k), 2),
                        theta_deg=round(math.degrees(th), 2), theta=th, w=w, flank_dz=round(w + th * k['u_b'], 3),
                        rod_dz=round(w + th * k['u_r'], 3), push=round(push, 3), travel=round(w + th * u_p, 3))
    return None


def _is_click(s):
    return s['regime'] in ('click', 'over', 'stop')


def _on_case_stop(s):
    return 'flank' in s['stops'] or 'ledge' in s['stops']


def ramp(k, at, d, g, G, g_l, f, P_max=10.0, n=160, tol=1e-4):
    """Press from 0 to P_max: the press, travel and strain at the click (plunger 0.25 in), the first stop reached and the
    strain at P_max (the stops take the rest). The click and the first stop are found on n steps, then bisected to tol
    between the step before and the step after (v6 verifier: the steps alone overstated the click by up to 0.06 N)."""
    click = first = None
    prev = 0.0
    for i in range(1, n + 1):
        P = P_max * i / n
        s = contact(k, P, at, d, g, G, g_l, f)
        if s is None:
            continue
        if click is None and _is_click(s):
            click = _bisect(k, at, d, g, G, g_l, f, prev, P, s, _is_click, tol)
        if first is None and _on_case_stop(s):
            first = _bisect(k, at, d, g, G, g_l, f, prev, P, s, _on_case_stop, tol)
        prev = P
    return click, first, contact(k, P_max, at, d, g, G, g_l, f)


def _bisect(k, at, d, g, G, g_l, f, lo, hi, s_hi, pred, tol):
    """The state at the least press in (lo, hi] where pred holds (it does at hi, s_hi; not at lo)."""
    while hi - lo > tol:
        mid = (lo + hi) / 2
        s = contact(k, mid, at, d, g, G, g_l, f)
        if s is not None and pred(s):
            hi, s_hi = mid, s
        else:
            lo = mid
    return s_hi


def rest(g, k, f):
    """Overlap g < 0 at rest: shared by the flexure (k_f at the nose) and the switch's pre-click spring. theta and w: the
    flexure end's state there (the stiff switch: the most raised), for checks.side_keys' sweep."""
    if g >= 0:
        return dict(pre=0.0, load=0.0, raised=0.0, kf=round(k['EI'] / (k['h_n'] ** 2 * k['L']), 3), theta=0.0, w=0.0)
    kf = k['EI'] / (k['h_n'] ** 2 * k['L'])
    soft, stiff = f[0] / TRAVEL[1], f[2] / TRAVEL[0]
    x_soft = kf * -g / (kf + soft)
    x_stiff = kf * -g / (kf + stiff)
    N = stiff * x_stiff
    L = k['L']
    th = -N * k['h_n'] * L / k['EI']
    w = -N * k['h_n'] * L * L / (2 * k['EI'])
    return dict(pre=round(x_soft, 3), load=round(N, 3), raised=round(-(w + th * k['u_c']), 3), kf=round(kf, 3), theta=th, w=w)


DIRS = {'down': (0.0, 1.0), 'diagonal': (-math.sqrt(0.5), math.sqrt(0.5)), 'inward': (-1.0, 0.0)}


def evaluate(k, g0, G, g_l, slack, rev=0.0, sw='MJTP'):
    f = SW[sw]
    rest_lo = g0 - slack - PRINT - max(rev, 0.0)
    r = rest(rest_lo, k, f)
    out = dict(rest_gap_range=[round(rest_lo, 3), round(g0 + slack + PRINT - min(rev, 0.0), 3)],
               rest_worst={k_: v for k_, v in r.items() if k_ not in ('theta', 'w')},
               rest_ok=bool(r['load'] <= REST['load'] * f[0] and r['pre'] <= REST['pretravel'] * TRAVEL[0]))
    cases = {}
    for case, gl in (('typ', g0 + 0.5 * slack), ('worst', g0 + slack + PRINT - min(rev, 0.0))):
        gl = max(gl, 0.0)
        row = {}
        for nm, at, dd in (('corner_down', 'c', 'down'), ('corner_diagonal', 'c', 'diagonal'),
                           ('flank_diagonal', 'f', 'diagonal'), ('flank_inward', 'f', 'inward'), ('hinge_down', 'm', 'down')):
            click, first, hard = ramp(k, at, DIRS[dd], gl, G, g_l, f)
            row[nm] = dict(click_N=None if click is None else round(click['P'], 2),
                           click_travel=None if click is None else click['travel'],
                           click_strain=None if click is None else click['strain_pct'],
                           first_stop=None if first is None else (first['stops'], round(first['P'], 2), first['push']),
                           hard10_strain=None if hard is None else hard['strain_pct'],
                           hard10_stops=None if hard is None else hard['stops'],
                           hard10_switch_N=None if hard is None else hard['N'])
        # REACH: the plunger's travel left when the corner press first lands on a case stop (flank or ledge)
        fs = row['corner_down']['first_stop']
        row['left_at_case_stop'] = None if fs is None else fs[2]
        cases[case] = row
    out['cases'] = cases
    w, t = cases['worst'], cases['typ']
    out['ok'] = bool(out['rest_ok'] and w['left_at_case_stop'] is not None and w['left_at_case_stop'] >= REACH[1]
                 and t['left_at_case_stop'] >= REACH[0]
                 and all(v['hard10_strain'] is not None and v['hard10_strain'] <= 2.2 for c in cases.values()
                         for v in c.values() if isinstance(v, dict))
                 and t['corner_down']['click_strain'] is not None and t['corner_down']['click_strain'] <= 1.2)
    return out


def summary(r):
    t, w = r['cases']['typ'], r['cases']['worst']
    return dict(ok=r['ok'], rest_ok=r['rest_ok'], rest=r['rest_worst'],
                typ_click_N={kk: t[kk]['click_N'] for kk in ('corner_down', 'corner_diagonal', 'flank_diagonal', 'flank_inward')},
                typ_travel=t['corner_down']['click_travel'], typ_click_strain=t['corner_down']['click_strain'],
                left=(w['left_at_case_stop'], t['left_at_case_stop']),
                hard10_strain_max=max(v['hard10_strain'] or 99 for c in r['cases'].values() for v in c.values() if isinstance(v, dict)),
                hard10_hinge=(w['hinge_down']['hard10_stops'], w['hinge_down']['hard10_strain']),
                hard10_corner=(w['corner_down']['hard10_stops'], w['corner_down']['hard10_strain'], w['corner_down']['hard10_switch_N']))
