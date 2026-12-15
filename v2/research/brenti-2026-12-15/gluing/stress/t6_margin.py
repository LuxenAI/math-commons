r"""Item 6 near-miss data: scale-free top-level Wronskian margin around the thresholds.
rho(x) = W_m(M_a..M_{a+m-1})(x) / prod_i M_{a+i}(x)  (invariant under rescaling each M_{a+i}),
evaluated exactly at x = j + k/256 on (1,a), reported as float min and argmin.
Negative min <=> (A) fails at top level."""
import json
from fractions import Fraction as F
import flint
from bsp import wronsk_piece, piece, tofrac
res = []
for (m, a) in [(5, 6), (5, 7), (6, 7), (6, 8), (7, 10), (7, 11), (8, 12), (8, 13)]:
    best = None
    for j in range(1, a):
        W = wronsk_piece(m, a, j)
        Ps = [piece(a + i, j) for i in range(m)]
        for k in range(0, 256):
            t = flint.fmpq(k, 256)
            den = 1
            for P in Ps: den *= P(t)
            r = W(t) / den
            if best is None or r < best[0]:
                best = (r, j + F(k, 256))
    rec = {'m': m, 'a': a, 'min_rho': float(tofrac(best[0])), 'argmin_x': str(best[1])}
    res.append(rec); print(rec, flush=True)
json.dump(res, open('logs/t6_margin.json', 'w'), indent=1)
