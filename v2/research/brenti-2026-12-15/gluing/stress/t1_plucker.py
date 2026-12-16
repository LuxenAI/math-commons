r"""Item 1: exact check of the transposed three-term Pluecker identity of PROOF-DRAFT 5.2
  [a|w i l][a'|w j] = [a|w i j][a'|w l] + [a|w j l][a'|w i]      (columns sorted, i<j<l)
for (m,a) in {(5,7),(6,8),(7,11)}, alpha = rows M_a..M_{a+m-1}, alpha' = alpha minus one row.
For each random configuration of m+1 sorted rational points, ALL C(m+1,3) choices of the positions of
(i,j,l) among them are tested (so every interleaving of i<j<l with omega occurs).  The row removed for
alpha' is row 0 (the case used in Theorem G) and additionally every other row."""
import random, itertools, sys
from fractions import Fraction as F
from bsp import Mval, det_flint
seed = 1215; random.seed(seed)
def dsorted(cols, rows):
    return det_flint([[Mval(q, x) for x in cols] for q in rows])
total = fails = nonzero = 0
for (m, a) in [(5, 7), (6, 8), (7, 11)]:
    rows = list(range(a, a + m))
    for trial in range(40):
        mode = trial % 3
        while True:
            if mode == 0:   # anywhere in the support
                pts = sorted(F(random.randint(1, 1000 * (a + m - 1) - 1), 1000) for _ in range(m + 1))
            elif mode == 1: # inside (0,a)
                pts = sorted(F(random.randint(1, 997 * a - 1), 997) for _ in range(m + 1))
            else:           # a few points beyond a
                pts = sorted([F(random.randint(1, 991 * a - 1), 991) for _ in range(m - 1)] +
                             [F(random.randint(991 * a + 1, 991 * (a + 2) - 1), 991) for _ in range(2)])
            if len(set(pts)) == m + 1: break
        for drop in range(m):          # alpha' = alpha minus row `drop`
            if drop != 0 and trial % 4: continue
            rows1 = rows[:drop] + rows[drop + 1:]
            for (pi, pj, pl) in itertools.combinations(range(m + 1), 3):
                i, j, l = pts[pi], pts[pj], pts[pl]
                w = [p for t, p in enumerate(pts) if t not in (pi, pj, pl)]
                S = lambda *c: sorted(list(c))
                lhs = dsorted(S(*w, i, l), rows) * dsorted(S(*w, j), rows1)
                rhs = dsorted(S(*w, i, j), rows) * dsorted(S(*w, l), rows1) + dsorted(S(*w, j, l), rows) * dsorted(S(*w, i), rows1)
                total += 1
                if lhs != 0: nonzero += 1
                if lhs != rhs:
                    fails += 1; print('FAIL', m, a, drop, pts, (pi, pj, pl))
    print(f'(m,a)=({m},{a}) done; cumulative checks={total} fails={fails} nonzero_lhs={nonzero}', flush=True)
print(f'PLUCKER seed={seed} checks={total} nonzero_lhs={nonzero} fails={fails}')
