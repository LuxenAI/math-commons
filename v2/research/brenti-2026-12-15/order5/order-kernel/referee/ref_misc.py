"""Referee spot checks (exact, standard library only)."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from itertools import combinations
from refcore import M, K, E, det_bareiss

A0 = {2: 1, 3: 4, 4: 5, 5: 7}

# 1. S1 and strictness window, collocation factor at s*
for m, a0 in A0.items():
    vals = [K(m, a0, [Fr(2 * j + 1, 2) + l for l in range(m)]) for j in range(a0)]
    assert all(v > 0 for v in vals)
    ncase = 0
    for n in range(a0 - 1, a0 - 1 + 45):
        p = n + 2 - a0
        for k in range(0, n + 1):
            sig = Fr(2 * min(k + 1, a0) - 1, 2)
            assert k + 1 - p < sig < k + 1          # Schoenberg-Whitney window for every l
            assert 0 < sig < a0                    # sigma is one of the S1 points
            s = [sig + l for l in range(m)]
            G = det_bareiss([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
            assert G > 0, (m, a0, n, k, G)
            ncase += 1
    print('S1/G ok m=%d a0=%d: K(sigma+l)>0 for all half-integer sigma<a0 (min %s); '
          'G(s*)>0 and SW window for n in [a0-1, a0+43], 0<=k<=n (%d cases)' % (m, a0, min(vals), ncase))

# 2. small D_m
for m in range(1, 6):
    for n in range(0, 16):
        for k in range(0, n + 1):
            assert det_bareiss([[E(n + i, k + j) for j in range(m)] for i in range(m)]) > 0
print('D_m(n,k) > 0 for m<=5, 0<=k<=n<=15')

# 3. orientation: known negative witnesses
W = {(3, 3): ['15/16', '1', '9/8'], (4, 4): ['2', '57/28', '29/14', '59/28'],
     (5, 6): ['83/58', '85/58', '3/2', '89/58', '91/58'], (5, 5): ['3', '109/36', '55/18', '37/12', '28/9']}
for (m, a), s in W.items():
    v = K(m, a, [Fr(x) for x in s])
    print('K_{%d,%d}(%s) = %s  (%s)' % (m, a, ','.join(s), float(v), 'NEG' if v < 0 else 'nonneg'))

# 4. C2 identity (rows version and transposed), any deletion position, random integer matrices
rng = random.Random(7)
def minor(A, R, C):
    return det_bareiss([[A[r][c] for c in C] for r in R])
cnt = 0
for trial in range(400):
    mm = rng.randint(2, 4)
    N = mm + 4
    A = [[rng.randint(-5, 9) for _ in range(N)] for _ in range(N)]
    rows = sorted(rng.sample(range(N), mm + 1))     # omega + i, j, l
    i, j, l = sorted(rng.sample(rows, 3))
    om = [r for r in rows if r not in (i, j, l)]
    beta = sorted(rng.sample(range(N), mm))
    for dele in ([beta[0], beta[-1]] + beta[1:-1]):
        bp = [b for b in beta if b != dele]
        S = lambda X: sorted(om + X)
        lhs = minor(A, S([i, l]), beta) * minor(A, S([j]), bp)
        rhs = minor(A, S([i, j]), beta) * minor(A, S([l]), bp) + minor(A, S([j, l]), beta) * minor(A, S([i]), bp)
        assert lhs == rhs, (trial, dele)
        cnt += 1
print('C2 three-term identity holds in %d exact random instances (first/last/interior deleted column)' % cnt)

# 5. brute force all minors of order 2..5 of E on 0..NB
NB = 11
EM = [[E(a, b) for b in range(NB + 1)] for a in range(NB + 1)]
tot = 0
for r in range(2, 6):
    for R in combinations(range(NB + 1), r):
        for C in combinations(range(NB + 1), r):
            d = det_bareiss([[EM[a][b] for b in C] for a in R])
            adm = all(C[s] <= R[s] for s in range(r))
            assert (d > 0) if adm else (d == 0), (R, C, d)
            tot += 1
print('brute force: all %d minors of order 2..5 with indices <= %d: >0 iff admissible, else 0' % (tot, NB))
