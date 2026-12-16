# Referee: recompute the (6,7) control of GLUING-AE section 4.7 (G1a, G1b) and test (C_ae) at stage (6,7)
# with the referee's own points (not the author's).  Exact arithmetic only.
import json, sys, random
import flint
sys.path.insert(0, '.')
from my_gate import bspline_values, deriv_at_int, cells, H_value
fmpq = flint.fmpq
W = json.load(open('../../order5/order-kernel/hunter/witnesses_final.json'))
for w in W:
    if (w['m'], w['a']) == (6, 7):
        s = [fmpq(*map(int, t.split('/'))) if '/' in t else fmpq(int(t)) for t in w['s']]
        m, a = 6, 7
        rows = []
        vals = [bspline_values(x, a + m - 1) for x in s]
        M = flint.fmpq_mat(m, m, [vals[l][a + i] for i in range(m) for l in range(m)])
        K = M.det()
        inOmega = all(s[l] < s[l + 1] for l in range(m - 1)) and s[0] > 0 and all(s[l] < a + l for l in range(m))
        print('witness (6,7):', w['s'], 'K =', K, 'K<0:', K < 0, 'equals record:', str(K) == w['K'], 'in Omega_{6,7}:', inOmega)
# G1a: W_6 of ECT(6,7) at 57/32 and 7/4.  Wronskian W(M_7..M_12)(x) = det[M_{7+i}^{(r)}(x)], derivatives via
# differences M_q^{(r)}(x) = sum_j (-1)^j C(r,j) M_{q-r}(x-j) (valid for q-r >= 2).
from math import comb
def deriv(q, r, x):
    return sum((-1) ** j * comb(r, j) * bspline_values(x - j, q - r)[q - r] for j in range(r + 1))
for x in [fmpq(57, 32), fmpq(7, 4)]:
    Wm = flint.fmpq_mat(6, 6, [deriv(7 + i, r, x) for r in range(6) for i in range(6)])
    print('W_6 of ECT(6,7) at', x, '=', Wm.det(), '<0:', Wm.det() < 0)
# (C_ae) at the top stage (6,7): one referee-chosen rational point per cell (random, fixed seed), n0 = 2..5
rng = random.Random(20261215)
cache = {}
allok = True
for n0 in range(2, 6):
    N = 6 - n0
    nz = 0; neg = 0; tot = 0
    for c in cells(7, n0, N):
        # random point in the open cell: per group, sorted distinct fractions in (0,1)
        while True:
            t = [fmpq(rng.randrange(1, 997), 997) for _ in range(N)]
            x = []
            ok = True
            for r in range(N):
                x.append(c[r] + t[r])
            # enforce strict increase inside groups by sorting t within groups
            groups = {}
            for r in range(N): groups.setdefault(c[r], []).append(r)
            for g, idx in groups.items():
                ts = sorted(t[r] for r in idx)
                if len(set(ts)) < len(ts): ok = False
                for r, tv in zip(idx, ts): x[r] = c[r] + tv
            if ok: break
        h = H_value(6, 7, n0, x, cache)
        tot += 1
        if h == 0: nz += 1
        if h < 0: neg += 1
    print(f'(C_ae) item H^(6,7)_{n0-1}: cells {tot}, zero values {nz}, negative values {neg}')
    allok &= (nz == 0 and neg == 0)
print('G1 REFEREE:', 'PASS' if allok else 'FAIL')
