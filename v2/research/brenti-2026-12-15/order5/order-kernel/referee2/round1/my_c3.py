#!/usr/bin/env python3
"""Referee-2 checks for section 6 (C1-C3) and for Theorem 1 in a finite range.
 I1: the three-term identity C2, exactly, on random integer matrices and on the Eulerian matrix,
     for m = 2..6, every choice of deleted column position, and its transpose.
 I2: every step of the C3 induction (Step 1 and Step 2) on random admissible (alpha, beta) of the
     Eulerian matrix: the auxiliary minors have the claimed admissibility and the claimed
     dispersion decrease, and the claimed signs hold.
 F : Theorem 1 directly: every minor of order r<=5 of (E(n,k))_{0<=n,k<=N} is >=0, and >0 iff
     b_s <= a_s for all s (no use of C1-C3).
"""
import random, sys
from itertools import combinations

def bareiss(A):
    A = [list(r) for r in A]; n = len(A); sgn = 1; prev = 1
    if n == 0: return 1
    for k in range(n - 1):
        if A[k][k] == 0:
            p = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if p is None: return 0
            A[k], A[p] = A[p], A[k]; sgn = -sgn
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sgn * A[n - 1][n - 1]

N0 = 60
E = {(0, 0): 1}
for n in range(1, N0 + 1):
    for k in range(n + 1):
        E[(n, k)] = (k + 1) * E.get((n - 1, k), 0) + (n - k + 1) * E.get((n - 1, k - 1), 0)
def e(n, k): return E.get((n, k), 0)

def minor(L, rows, cols):
    rows, cols = sorted(rows), sorted(cols)
    return bareiss([[L(r, c) for c in cols] for r in rows])

rng = random.Random(4242)
# I1
cnt = 0
for trial in range(3000):
    m = rng.randrange(2, 7)
    NR = m + 1 + rng.randrange(0, 6)
    if trial % 2:
        A = [[rng.randrange(-9, 10) for _ in range(12)] for _ in range(NR)]
        L = lambda r, c: A[r][c]
        ncols = 12
    else:
        off = rng.randrange(0, 20)
        L = lambda r, c, off=off: e(r + off, c)
        ncols = 30
    beta = sorted(rng.sample(range(ncols), m))
    rows = rng.sample(range(NR), m + 1)
    i, j, l = sorted(rng.sample(rows, 3))
    omega = [x for x in rows if x not in (i, j, l)][:m - 2]
    if len(omega) != m - 2: continue
    for t in beta:
        bp = [b for b in beta if b != t]
        for TR in (False, True):
            LL = (lambda r, c: L(c, r)) if TR else L
            if TR and max(beta) >= NR and trial % 2: continue
            # transposed: rows<->cols roles swapped
            lhs = minor(LL, omega + [i, l], beta) * minor(LL, omega + [j], bp) if not TR else \
                  minor(L, beta, omega + [i, l]) * minor(L, bp, omega + [j])
            rhs = (minor(LL, omega + [i, j], beta) * minor(LL, omega + [l], bp) +
                   minor(LL, omega + [j, l], beta) * minor(LL, omega + [i], bp)) if not TR else \
                  (minor(L, beta, omega + [i, j]) * minor(L, bp, omega + [l]) +
                   minor(L, beta, omega + [j, l]) * minor(L, bp, omega + [i]))
            assert lhs == rhs, (m, omega, i, j, l, beta, t, TR)
            cnt += 1
print('I1: three-term identity C2 (and transpose) holds in %d exact instances' % cnt, flush=True)

# I2: the induction steps of C3 on E
def adm(a, b): return all(bb <= aa for aa, bb in zip(sorted(a), sorted(b)))
def disp(a): a = sorted(a); return a[-1] - a[0] - (len(a) - 1)
cnt1 = cnt2 = 0
for trial in range(4000):
    m = rng.randrange(2, 6)
    alpha = sorted(rng.sample(range(0, 22), m))
    step = trial % 2
    if step == 0:
        bmax = min(alpha[s] - s for s in range(m))
        if bmax < 0 or disp(alpha) == 0: continue
        b1 = rng.randrange(0, bmax + 1); beta = list(range(b1, b1 + m))
        assert adm(alpha, beta)
        j = rng.choice([x for x in range(alpha[0] + 1, alpha[-1]) if x not in alpha])
        i, l, om = alpha[0], alpha[-1], alpha[1:-1]
        bp = beta[:-1]
        T = dict(wj=(om + [j], bp), wl=(om + [l], bp), wi=(om + [i], bp), wjl=(om + [j, l], beta), wij=(om + [i, j], beta))
        for key in ('wj', 'wl', 'wi', 'wjl'):
            assert adm(*T[key]), (key, alpha, beta, j)
        assert disp(T['wjl'][0]) < disp(alpha) and disp(T['wij'][0]) < disp(alpha)
        v = {k: minor(e, *T[k]) for k in T}
        assert v['wj'] > 0 and v['wl'] > 0 and v['wi'] > 0 and v['wjl'] > 0 and v['wij'] >= 0
        assert (v['wij'] > 0) == adm(*T['wij'])
        cnt1 += 1
    else:
        # random admissible beta with positive dispersion
        beta, lo = [], 0
        for s in range(m):
            if lo > alpha[s]: break
            b = rng.randrange(lo, alpha[s] + 1); beta.append(b); lo = b + 1
        if len(beta) < m or disp(beta) == 0: continue
        j = rng.choice([x for x in range(beta[0] + 1, beta[-1]) if x not in beta])
        i, l, om = beta[0], beta[-1], beta[1:-1]
        ap = alpha[1:]
        T = dict(wj=(ap, om + [j]), wl=(ap, om + [l]), wi=(ap, om + [i]), wij=(alpha, om + [i, j]), wjl=(alpha, om + [j, l]))
        for key in ('wj', 'wl', 'wi', 'wij'):
            assert adm(*T[key]), (key, alpha, beta, j)
        assert disp(T['wij'][1]) < disp(beta) and disp(T['wjl'][1]) < disp(beta)
        v = {k: minor(e, *T[k]) for k in T}
        assert v['wj'] > 0 and v['wl'] > 0 and v['wi'] > 0 and v['wij'] > 0 and v['wjl'] >= 0
        lhs = minor(e, alpha, beta) * v['wj']
        assert lhs == v['wij'] * v['wl'] + v['wjl'] * v['wi']
        cnt2 += 1
print('I2: C3 Step 1 instances %d, Step 2 instances %d: admissibility, dispersion and signs as claimed' % (cnt1, cnt2), flush=True)

# F
NF = int(sys.argv[1]) if len(sys.argv) > 1 else 12
tot = pos = zer = 0
for r in range(1, 6):
    subs = list(combinations(range(NF + 1), r))
    for a in subs:
        for b in subs:
            d = bareiss([[e(x, y) for y in b] for x in a])
            assert d >= 0, (a, b, d)
            assert (d > 0) == all(bb <= aa for aa, bb in zip(a, b)), (a, b, d)
            tot += 1; pos += d > 0
print('F: all %d minors of order <=5 with row/column indices <= %d are >= 0; %d positive, exactly the admissible ones' % (tot, NF, pos), flush=True)
print('ALL MY_C3 CHECKS PASSED')
