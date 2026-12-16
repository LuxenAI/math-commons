r"""Item 6 indicator for m = 9, 10 (NOT a certificate): exact grid scan of the nested Wronskians of
(A) = ECT(m,a) at the Wronskian thresholds a = w(m) (15 for m=9, 17 for m=10) and one below.
W_k(M_a..M_{a+k-1}) is evaluated exactly (Fraction derivatives + flint det) at x = j + i/G (i=1..G-1)
and at the interior knots x = 1..a-1, for k = 2..m.  Reports, per (m,a,k), the number of points with
W_k <= 0 and the minimal scale-free ratio W_k / prod_i M_{a+i}(x).
Usage: python3 sharp_910.py OUT.json G m,a [m,a ...]"""
import sys, json, time
from fractions import Fraction as F
from bsp import Mval, det_flint

out, G = sys.argv[1], int(sys.argv[2])
pairs = [tuple(map(int, s.split(','))) for s in sys.argv[3:]]
rep = []
for (m, a) in pairs:
    t0 = time.time()
    rec = {'m': m, 'a': a, 'grid': f'j+i/{G}, i=1..{G-1}, plus knots 1..{a-1}', 'items': []}
    pts = [F(j * G + i, G) for j in range(a) for i in range(1, G)] + [F(j) for j in range(1, a)]
    vals = {x: [Mval(a + i, x, r) for i in range(m) for r in range(m)] for x in pts}
    for k in range(2, m + 1):
        nonpos, best = [], None
        for x in pts:
            V = vals[x]
            w = det_flint([[V[i * m + r] for i in range(k)] for r in range(k)])
            if w <= 0:
                nonpos.append((str(x), float(w)))
            den = 1
            for i in range(k):
                den *= V[i * m]
            rr = w / den
            if best is None or rr < best[0]:
                best = (rr, x)
        rec['items'].append({'k': k, 'points': len(pts), 'nonpositive': len(nonpos), 'examples': nonpos[:5],
                             'min_ratio_float': float(best[0]), 'argmin': str(best[1])})
        print(f"({m},{a}) k={k}: nonpositive {len(nonpos)}/{len(pts)}, min ratio {float(best[0]):.4e} at {best[1]}", flush=True)
    rec['seconds'] = round(time.time() - t0, 1)
    rep.append(rec)
    json.dump(rep, open(out, 'w'), indent=1)
