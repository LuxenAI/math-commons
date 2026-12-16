r"""Item 5 cross-check: the 1-D hypotheses of the positive controls (5,7) and (6,8) re-decided by a
second exact method (Bernstein coefficients with subdivision, no Sturm), plus exact knot values
recomputed by direct derivative evaluation.  Items: ECT(m',a') for every chain level, and the
N = 1 Hermite determinants H_{m'-2} on each unit piece of (a', a'+m'-1).
Usage: python3 t5_bernstein.py [--out=FILE] m,a [m,a ...]   (default FILE logs/t5_bernstein.json)"""
import sys, json
from fractions import Fraction as F
import flint
from bsp import wronsk_piece, wronsk_val, piece, Mval, polydet, hermite, bernstein_positive_open01, Qp, fq
out = []
OUT = 'logs/t5_bernstein.json'
args = [x for x in sys.argv[1:] if not x.startswith('--out=')]
for x in sys.argv[1:]:
    if x.startswith('--out='): OUT = x[6:]
for arg in args:
    m, a = map(int, arg.split(','))
    allok = True
    for t in range(m - 1):
        mp, ap = m - t, a + t
        for k in range(2, mp + 1):
            leaves = 0; ok = True
            for j in range(ap):
                p = wronsk_piece(k, ap, j)
                okp, lv = bernstein_positive_open01(p, maxdepth=40); leaves += lv
                ok &= okp
                if j >= 1:
                    v = wronsk_val(k, ap, F(j)); ok &= (v > 0)
            out.append({'chain': [m, a], 'item': f'ECT W_{k} of M_{ap}..M_{ap+k-1} on (0,{ap})', 'bernstein_ok': ok, 'leaves': leaves})
            allok &= ok
        n0 = mp - 1
        if n0 >= 3:
            const = [[Qp([fq(Mval(ap + 1 + i, ap, d))]) for i in range(mp - 1)] for d in range(n0 - 1)]
            leaves = 0; ok = True; knots = {}
            for p_ in range(n0):
                cols = const + [[piece(ap + 1 + i, ap + p_) for i in range(mp - 1)]]
                P = polydet([[cols[c][i] for c in range(mp - 1)] for i in range(mp - 1)])
                okp, lv = bernstein_positive_open01(P, maxdepth=40); leaves += lv; ok &= okp
                if p_ >= 1:
                    knots[ap + p_] = float(hermite(mp, ap, n0, [F(ap + p_)]))
            out.append({'chain': [m, a], 'item': f'(C) H_{n0-1} at level ({mp},{ap}), x in (a\',a\'+{n0}) non-integer',
                        'bernstein_ok': ok, 'leaves': leaves, 'knot_values_float': knots})
            allok &= ok
    print(arg, 'ALL 1-D ITEMS POSITIVE BY BERNSTEIN:', allok, flush=True)
    for o in out:
        if o['chain'] == [m, a]: print('   ', o)
json.dump(out, open(OUT, 'w'), indent=1)
