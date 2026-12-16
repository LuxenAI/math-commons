"""Self-test of bsp.py: two independent evaluators, pieces, Eulerian identity, hunter witnesses."""
import json, random, sys, os
from fractions import Fraction as F
from bsp import *
HERE = os.path.dirname(os.path.abspath(__file__))
random.seed(20261215)
# 1. truncated power vs Cox-de Boor vs piece polynomials
bad = 0
for _ in range(400):
    q = random.randint(2, 22); x = F(random.randint(-5, 25 * 7), 7) if random.random() < .3 else F(random.randint(0, q * 97), 97)
    v1 = Mval(q, x); v2 = Mval_cdb(q, x)
    j = x.numerator // x.denominator
    v3 = tofrac(piece(q, j)(fq(x - j))) if 0 <= j < q else F(0)
    v4 = tofrac(piece_x(q, j)(fq(x))) if 0 <= j < q else F(0)
    if not (v1 == v2 == v3 == v4): bad += 1; print('MISMATCH', q, x, v1, v2, v3, v4)
# derivatives: piece derivative vs Mval(d)
for _ in range(300):
    q = random.randint(3, 22); d = random.randint(0, q - 2); x = F(random.randint(1, q * 97 - 1), 97)
    j = x.numerator // x.denominator
    if tofrac(piece(q, j, d)(fq(x - j))) != Mval(q, x, d): bad += 1; print('DMISMATCH', q, d, x)
# derivative consistency: piece(q,j,d) == d-th derivative of piece(q,j,0)
for q in range(2, 16):
    for j in range(q):
        p = piece(q, j)
        for d in range(q):
            if piece(q, j, d) != p: bad += 1; print('DERIV', q, j, d)
            p = p.derivative()
# 2. Eulerian numbers E(N,k) = (N+1)! M_{N+2}(k+1)
def eul(n, k):
    E = [[1]]
    for N in range(1, n + 1):
        prev = E[-1] + [0]
        E.append([(kk + 1) * prev[kk] + (N - kk + 1) * (prev[kk - 1] if kk > 0 else 0) for kk in range(N + 1)])
    return E[n][k]
for N in range(0, 14):
    for k in range(0, N + 1):
        from math import factorial
        if factorial(N + 1) * Mval(N + 2, k + 1) != eul(N, k): bad += 1; print('EUL', N, k)
# 3. hunter witnesses, recomputed by both determinant routes and by the Cox-de Boor evaluator
W = json.load(open(os.path.join(HERE, '..', '..', 'order5', 'order-kernel', 'hunter', 'witnesses_final.json')))
for w in W:
    m, a = w['m'], w['a']; s = [F(v) for v in w['s']]; Kv = F(w['K'])
    k1 = K(m, a, s); k2 = K(m, a, s, 'frac'); k3 = K_cdb(m, a, s)
    ok = (k1 == k2 == k3 == Kv)
    if not ok: bad += 1
    print(f"witness ({m},{a}) K<0:{k1<0} matches file:{ok}")
print('SELFTEST', 'PASS' if bad == 0 else f'FAIL {bad}')
