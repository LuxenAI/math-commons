r"""Extra check of the 'Necessity' remark and of the leading-term sign in a NEGATIVE case.
Search (C)-type Hermite determinants H_{n0-1} with H < 0 (exact) at small a (a <= m+1 allowed; the
derivatives at a exist because n0-2 <= a-1), then verify that K_{m,a}(a - h tau; x) < 0 exactly at a
small h, as Step 3 predicts.  Usage: python3 t8_necessity.py"""
import random, json
from fractions import Fraction as F
from bsp import hermite, K, Mval
from c_faces import rq
random.seed(31337)
found = []
for (m, a) in [(4, 3), (4, 4), (5, 4), (5, 5), (5, 6), (6, 5), (6, 6), (6, 7), (7, 6), (7, 7), (7, 8), (7, 10)]:
    for n0 in range(3, m):
        N = m - n0
        if n0 - 2 > a - 1: continue
        neg = None; cnt = 0
        for _ in range(4000):
            xs, lo = [], F(a)
            for r in range(1, N + 1):
                hi = F(a + n0 + r - 1); xs.append(rq(lo, hi)); lo = xs[-1]
            if random.random() < .5:  # cluster variant
                y = rq(F(a), F(a + n0)); eps = F(1, random.choice([10, 100, 1000]))
                xs = [y + eps * r for r in range(N)]
                if not all(xs[r] < a + n0 + r for r in range(N)) or any(x.denominator == 1 for x in xs): continue
            v = hermite(m, a, n0, xs); cnt += 1
            if v < 0 and (neg is None or v < neg[1]): neg = (xs, v)
        rec = {'m': m, 'a': a, 'n0': n0, 'N': N, 'samples': cnt, 'H_negative_found': neg is not None}
        if neg:
            xs, v = neg
            rec['x'] = [str(x) for x in xs]; rec['H'] = str(v)
            taus = [F(t) for t in range(n0, 0, -1)]  # tau_1 > ... > tau_n0
            for hexp in range(2, 12):
                h = F(1, 10 ** hexp)
                pts = [a - h * t for t in taus] + xs
                kv = K(m, a, pts)
                if kv < 0:
                    rec['cluster_K_negative'] = {'h': str(h), 'tau': [str(t) for t in taus], 's': [str(p) for p in pts], 'K_sign': -1, 'K_float': float(kv)}
                    break
            else:
                rec['cluster_K_negative'] = None
        found.append(rec); print(rec if not neg else {k: rec[k] for k in ('m', 'a', 'n0', 'N', 'H_negative_found', 'cluster_K_negative')}, flush=True)
json.dump(found, open('logs/t8_necessity.json', 'w'), indent=1)
