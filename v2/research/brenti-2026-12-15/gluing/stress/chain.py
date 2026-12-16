r"""Items 4-6: exact evaluation of the hypotheses of Theorem G along the chain
(m',a') = (m-t, a+t), t = 0..m-2  (PROOF-DRAFT 5.3).

  (A) at level t:  ECT(m',a'):  W_k := W(M_{a'}, ..., M_{a'+k-1}) > 0 on (0,a'),  k = 1..m'.
  (C) at level t:  for 3 <= n0 <= m'-1, N = m'-n0:
        H_{n0-1}(x) = det[U(a'), U'(a'), ..., U^{(n0-2)}(a'), U(x_1), ..., U(x_N)] > 0,
        U = (M_{a'+1}, ..., M_{a'+m'-1}),  a' < x_1 < ... < x_N non-integer, x_r < a'+n0+r-1.
  (B) at level t is (A)+(C) at levels > t (recursively), ending at G*(1,.) which is trivial.

1-D items (all W_k, and H with N = 1) are decided EXACTLY on every unit piece:
  exact polynomial (Bareiss over Q[t]) -> Sturm count of distinct roots in the open piece ->
  sign at the midpoint and exact values at the interior knots.  A failure is reported with an
  exact rational point and the exact value, recomputed independently by direct (Fraction)
  derivative evaluation (wronsk_val / hermite).
For N >= 2 the exact 1-D *fully confluent* reduction (all x_r -> y) is analysed in the same way
(a necessary condition for (C) with ">="), and the full H is sampled exactly (see c_sample.py).
"""
import json, sys, time, os
from fractions import Fraction as F
import flint
from bsp import (piece, Mval, polydet, wronsk_piece, wronsk_val, hermite, sturm_count_open01,
                 tofrac, fq, Qp, det_frac)


def analyse_poly_open01(p, n_scan=256):
    """Exact sign analysis on (0,1). Returns dict(status in {'pos','neg_somewhere','touch','zero_poly'})."""
    if p.is_zero():
        return {'status': 'zero_poly'}
    nr = sturm_count_open01(p)
    half = flint.fmpq(1, 2)
    if nr == 0:
        v = p(half)
        return {'status': 'pos' if v > 0 else 'neg_somewhere', 'roots': 0,
                'point_t': str(half) if v < 0 else None, 'value': str(v) if v < 0 else None}
    # roots inside: look for an exact negative point
    best = None
    for nn in (n_scan, 4 * n_scan, 32 * n_scan):
        for k in range(1, nn):
            t = flint.fmpq(k, nn)
            v = p(t)
            if best is None or v < best[0]:
                best = (v, t)
        if best[0] < 0:
            return {'status': 'neg_somewhere', 'roots': nr, 'point_t': str(best[1]), 'value': str(best[0])}
    # roots but no negative value found: double roots (touching) or tiny negative pocket
    sqf = p.factor_squarefree()
    mult = [(str(f), e) for f, e in sqf[1]] if isinstance(sqf, tuple) else str(sqf)
    rr = [str(r) for r in p.real_roots()] if hasattr(p, 'real_roots') else None
    return {'status': 'touch_or_unresolved', 'roots': nr, 'squarefree_factors': mult[:4], 'real_roots': rr}


# ------------------------------------------------------------------ (A): ECT items
ECT_CACHE = {}


def ect_item(k, b):
    """W(M_b..M_{b+k-1}) > 0 on (0,b)?  Exact, piece by piece."""
    key = (k, b)
    if key in ECT_CACHE:
        return ECT_CACHE[key]
    out = {'k': k, 'b': b, 'interval': f'(0,{b})', 'ok': True, 'failures': [], 'pieces_checked': 0}
    prev_right = None
    for j in range(b):
        p = wronsk_piece(k, b, j)
        r = analyse_poly_open01(p)
        out['pieces_checked'] += 1
        if j >= 1:
            vk = p(flint.fmpq(0))
            # continuity check at the knot (W_k is continuous since k-1 <= b-2)
            if prev_right is not None and prev_right != vk:
                out['failures'].append({'type': 'discontinuity_at_knot', 'x': j})
                out['ok'] = False
            if vk <= 0:
                out['ok'] = False
                out['failures'].append({'type': 'knot_value_nonpositive', 'x': str(j), 'W': str(vk),
                                        'W_direct': str(wronsk_val(k, b, F(j)))})
        prev_right = p(flint.fmpq(1))
        if r['status'] != 'pos':
            out['ok'] = False
            rec = {'type': r['status'], 'piece': [j, j + 1], 'detail': r}
            if r.get('point_t'):
                x = j + F(r['point_t'])
                rec['x'] = str(x)
                rec['W_direct'] = str(wronsk_val(k, b, x))  # independent recomputation
                rec['W_direct_float'] = float(F(rec['W_direct']))
            out['failures'].append(rec)
    ECT_CACHE[key] = out
    return out


# ------------------------------------------------------------------ (C): Hermite items
def hermite_const_cols(mp, ap, n0):
    return [[Qp([fq(Mval(ap + 1 + i, ap, d))]) for i in range(mp - 1)] for d in range(n0 - 1)]


def hermite_1d_item(mp, ap, n0):
    """N = 1: H(x) on each unit piece of (a', a'+n0)."""
    assert mp - n0 == 1
    out = {'level': [mp, ap], 'n0': n0, 'N': 1, 'ok': True, 'failures': [], 'knot_values': {}}
    const = hermite_const_cols(mp, ap, n0)
    for p_ in range(n0):
        col = [piece(ap + 1 + i, ap + p_) for i in range(mp - 1)]
        cols = const + [col]
        P = polydet([[cols[c][i] for c in range(mp - 1)] for i in range(mp - 1)])
        r = analyse_poly_open01(P)
        if p_ >= 1:
            out['knot_values'][str(ap + p_)] = str(P(flint.fmpq(0)))
        if r['status'] != 'pos':
            out['ok'] = False
            rec = {'type': r['status'], 'piece': [ap + p_, ap + p_ + 1], 'detail': r}
            if r.get('point_t'):
                x = ap + p_ + F(r['point_t'])
                rec['x'] = str(x)
                rec['H_direct'] = str(hermite(mp, ap, n0, [x]))
            out['failures'].append(rec)
    return out


def hermite_confluent_item(mp, ap, n0):
    """N >= 2: fully confluent reduction Hc(y) = det[U^{(0..n0-2)}(a'), U^{(0..N-1)}(y)], y in (a',a'+n0).
    (C) with '>=' implies Hc >= 0 there (limit of H / (V(x)/prod k!) as x -> y)."""
    N = mp - n0
    out = {'level': [mp, ap], 'n0': n0, 'N': N, 'reduction': 'all x_r -> y', 'ok': True, 'failures': []}
    const = hermite_const_cols(mp, ap, n0)
    for p_ in range(n0):
        cols = const + [[piece(ap + 1 + i, ap + p_, d) for i in range(mp - 1)] for d in range(N)]
        P = polydet([[cols[c][i] for c in range(mp - 1)] for i in range(mp - 1)])
        r = analyse_poly_open01(P)
        if r['status'] != 'pos':
            out['ok'] = False
            rec = {'type': r['status'], 'piece': [ap + p_, ap + p_ + 1], 'detail': r}
            if r.get('point_t'):
                y = ap + p_ + F(r['point_t'])
                rec['y'] = str(y)
                A = [[Mval(ap + 1 + i, ap, d) for d in range(n0 - 1)] + [Mval(ap + 1 + i, y, d) for d in range(N)]
                     for i in range(mp - 1)]
                rec['Hc_direct'] = str(det_frac(A))
            out['failures'].append(rec)
    return out


def chain(m, a, do_C=True):
    res = {'m': m, 'a': a, 'levels': []}
    for t in range(0, m - 1):
        mp, ap = m - t, a + t
        lev = {'level': [mp, ap], 'ECT': [], 'C_1d': [], 'C_confluent': []}
        for k in range(1, mp + 1):
            if k == 1:
                lev['ECT'].append({'k': 1, 'b': ap, 'ok': True, 'note': 'M_b > 0 on (0,b)'})
                continue
            lev['ECT'].append(ect_item(k, ap))
        if do_C:
            for n0 in range(3, mp):
                if mp - n0 == 1:
                    lev['C_1d'].append(hermite_1d_item(mp, ap, n0))
                else:
                    lev['C_confluent'].append(hermite_confluent_item(mp, ap, n0))
        lev['ECT_ok'] = all(e['ok'] for e in lev['ECT'])
        lev['C_1d_ok'] = all(e['ok'] for e in lev['C_1d'])
        lev['C_confluent_ok'] = all(e['ok'] for e in lev['C_confluent'])
        res['levels'].append(lev)
        print(f"  ({m},{a}) level ({mp},{ap}): ECT_ok={lev['ECT_ok']} "
              f"[fail k: {[e['k'] for e in lev['ECT'] if not e['ok']]}] C_1d_ok={lev['C_1d_ok']} "
              f"C_confluent_ok={lev['C_confluent_ok']} "
              f"[fail n0: {[e['n0'] for e in lev['C_1d'] + lev['C_confluent'] if not e['ok']]}]", flush=True)
    res['all_1d_hyp_ok'] = all(l['ECT_ok'] and l['C_1d_ok'] for l in res['levels'])
    res['all_necessary_reductions_ok'] = all(l['C_confluent_ok'] for l in res['levels'])
    return res


if __name__ == '__main__':
    pairs = [tuple(map(int, s.split(','))) for s in sys.argv[2:]]
    outname = sys.argv[1]
    allres = []
    for (m, a) in pairs:
        t0 = time.time()
        print(f'chain ({m},{a})', flush=True)
        r = chain(m, a)
        r['seconds'] = round(time.time() - t0, 1)
        allres.append(r)
        json.dump(allres, open(outname, 'w'), indent=1)
        print(f'  -> all 1-D hypotheses ok: {r["all_1d_hyp_ok"]}; confluent reductions ok: '
              f'{r["all_necessary_reductions_ok"]}; {r["seconds"]}s', flush=True)
