#!/usr/bin/env python3
"""Exact checks of the Fekete-type reduction C3 for r = 6 (ADDENDUM.md, section 5).

Standard library only.  Minors are written [rows | cols] with sorted index sets; a minor of order m
with rows a_1<...<a_m and columns b_1<...<b_m is *admissible* iff b_s <= a_s for all s; the
dispersion of an index set x is d(x) = x_m - x_1 - (m-1).

(B) Bookkeeping of the induction step, exhaustive for m = 2..6 and all index sets in {0..NB}.
    For every admissible (alpha, beta) of order m that is not a base case, and for EVERY auxiliary
    index j the step may choose, the minors of the three-term identity have the properties the
    proof uses:
    Step 1 (d(beta) = 0, d(alpha) > 0; j not in alpha, a_1 < j < a_m; i = a_1, l = a_m,
            omega = alpha \\ {i,l}, beta' = beta \\ {b_m}):
        [alpha|beta] [omega j|beta'] = [omega i j|beta] [omega l|beta'] + [omega j l|beta] [omega i|beta']
        den  [omega j|beta']   : order m-1, admissible                       (> 0 by the outer induction)
        P1   [omega j l|beta]  : order m, admissible, d(rows) < d(alpha)     (> 0 by the inner induction)
        P2   [omega i|beta']   : order m-1, admissible                       (> 0 by the outer induction)
        N1   [omega i j|beta]  : order m, inadmissible or d(rows) < d(alpha) (>= 0 by C1 / inner induction)
        N2   [omega l|beta']   : order m-1                                    (>= 0; it is in fact admissible)
    Step 2 (d(beta) > 0; j not in beta, b_1 < j < b_m; i = b_1, l = b_m, omega = beta \\ {i,l},
            alpha' = alpha \\ {a_1}):
        [alpha|beta] [alpha'|omega j] = [alpha|omega i j] [alpha'|omega l] + [alpha|omega j l] [alpha'|omega i]
        den  [alpha'|omega j]  : order m-1, admissible
        P1   [alpha|omega i j] : order m, admissible, d(cols) < d(beta)
        P2   [alpha'|omega l]  : order m-1, admissible
        N1   [alpha|omega j l] : order m, inadmissible or d(cols) < d(beta)
        N2   [alpha'|omega i]  : order m-1 (in fact admissible)
    Also: the base cases (d(alpha) = d(beta) = 0) are exactly the D_m(n,k) with 0 <= k <= n.
(I) The identities themselves, exactly, on the Eulerian matrix: random admissible (alpha, beta, j)
    with indices <= NI, m = 2..6, SAMPLES of each step type, integer determinants; checks LHS = RHS, den > 0, P1 > 0, P2 > 0,
    N1 >= 0, N2 >= 0 and [alpha|beta] > 0.  Also the identity with a random integer matrix
    (it is a general Pluecker identity, not specific to E).
"""
import sys, time, random
from itertools import combinations

NB = int(sys.argv[1]) if len(sys.argv) > 1 else 12
NI = 40
SAMPLES = 1000   # per step type and per m
T0 = time.time()


def adm(rows, cols):
    return all(b <= a for a, b in zip(rows, cols))


def disp(x):
    return x[-1] - x[0] - (len(x) - 1)


def srt(*parts):
    s = sorted(set().union(*map(set, parts)))
    assert len(s) == sum(len(p) for p in parts), 'index collision'
    return tuple(s)


def step_terms(alpha, beta, j):
    """returns (step, LHS-minor, den, P1, P2, N1, N2) as (rows, cols) pairs."""
    m = len(alpha)
    if disp(beta) > 0:
        i, l = beta[0], beta[-1]
        om = beta[1:-1]
        ap = alpha[1:]
        return (2, (alpha, beta), (ap, srt(om, [j])), (alpha, srt(om, [i, j])), (ap, srt(om, [l])),
                (alpha, srt(om, [j, l])), (ap, srt(om, [i])))
    i, l = alpha[0], alpha[-1]
    om = alpha[1:-1]
    bp = beta[:-1]
    return (1, (alpha, beta), (srt(om, [j]), bp), (srt(om, [j, l]), beta), (srt(om, [i]), bp),
            (srt(om, [i, j]), beta), (srt(om, [l]), bp))


def choices(alpha, beta):
    if disp(beta) > 0:
        return [j for j in range(beta[0] + 1, beta[-1]) if j not in beta]
    return [j for j in range(alpha[0] + 1, alpha[-1]) if j not in alpha]


def check_bookkeeping(alpha, beta, j):
    st, lhs, den, P1, P2, N1, N2 = step_terms(alpha, beta, j)
    m = len(alpha)
    for (r, c), mm in ((den, m - 1), (P1, m), (P2, m - 1), (N1, m), (N2, m - 1)):
        assert len(r) == len(c) == mm and min(c) >= 0
    assert adm(*den), ('den not admissible', alpha, beta, j)
    assert adm(*P2), ('P2 not admissible', alpha, beta, j)
    assert adm(*N2), ('N2 not admissible', alpha, beta, j)
    assert adm(*P1), ('P1 not admissible', alpha, beta, j)
    if st == 1:
        assert P1[1] == beta and N1[1] == beta and disp(P1[0]) < disp(alpha) and disp(N1[0]) < disp(alpha)
        assert den[1] == beta[:-1] == P2[1] == N2[1]
    else:
        assert P1[0] == alpha and N1[0] == alpha and disp(P1[1]) < disp(beta) and disp(N1[1]) < disp(beta)
        assert den[0] == alpha[1:] == P2[0] == N2[0]
    return st, adm(*N1)


# ---------------------------------------------------------------- Eulerian numbers, determinants
EM = {}


def E(n, k):
    if n < 0 or k < 0 or k > n:
        return 0
    if n == 0:
        return 1
    if (n, k) not in EM:
        EM[(n, k)] = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    return EM[(n, k)]


def bareiss(A):
    A = [list(r) for r in A]
    n, sign, prev = len(A), 1, 1
    if n == 0:
        return 1
    for i in range(n - 1):
        if A[i][i] == 0:
            sw = next((r for r in range(i + 1, n) if A[r][i] != 0), None)
            if sw is None:
                return 0
            A[i], A[sw] = A[sw], A[i]
            sign = -sign
        for r in range(i + 1, n):
            for c in range(i + 1, n):
                A[r][c] = (A[r][c] * A[i][i] - A[r][i] * A[i][c]) // prev
        prev = A[i][i]
    return sign * A[n - 1][n - 1]


def minor(F, rc):
    r, c = rc
    return bareiss([[F(a, b) for b in c] for a in r])


def main():
    # (B) exhaustive bookkeeping
    tot_pairs = tot_steps = 0
    for m in range(2, 7):
        sets = list(combinations(range(NB + 1), m))
        npairs = nbase = nsteps = n1 = n2 = n1adm = 0
        for alpha in sets:
            for beta in sets:
                if not adm(alpha, beta):
                    continue
                npairs += 1
                if disp(alpha) == 0 and disp(beta) == 0:
                    n_, k_ = alpha[0], beta[0]
                    assert 0 <= k_ <= n_ and alpha == tuple(range(n_, n_ + m)) and beta == tuple(range(k_, k_ + m))
                    nbase += 1
                    continue
                js = choices(alpha, beta)
                assert js, ('no auxiliary index', alpha, beta)
                for j in js:
                    st, a1 = check_bookkeeping(alpha, beta, j)
                    nsteps += 1
                    n1 += st == 1
                    n2 += st == 2
                    n1adm += a1
        # base cases are exactly the D_m(n,k), 0 <= k <= n, with n + m - 1 <= NB
        assert nbase == sum(n + 1 for n in range(0, NB - m + 2))
        print('[OK] B m=%d: %d admissible pairs in {0..%d}, %d base cases (= all D_%d(n,k), 0<=k<=n<=%d), '
              '%d induction steps checked (step 1: %d, step 2: %d; N1 admissible in %d)'
              % (m, npairs, NB, nbase, m, NB - m + 1, nsteps, n1, n2, n1adm), flush=True)
        tot_pairs += npairs
        tot_steps += nsteps
    print('[OK] B: every denominator is an admissible minor of order m-1; P1, P2 admissible; '
          'P1/N1 have smaller dispersion (%d pairs, %d steps)' % (tot_pairs, tot_steps), flush=True)

    # (I) identities, exactly
    rng = random.Random(20261215)
    R = {}

    def Rnd(a, b):
        if (a, b) not in R:
            R[(a, b)] = rng.randint(-50, 50)
        return R[(a, b)]

    for m in range(2, 7):
        done = 0
        st_cnt = [0, 0, 0]
        while done < 2 * SAMPLES:
            alpha = tuple(sorted(rng.sample(range(NI + 1), m)))
            want = 1 if st_cnt[1] < SAMPLES else 2          # SAMPLES of each step type
            if want == 1:
                # consecutive admissible beta = (b, ..., b+m-1), b + s <= a_{s+1} (0-based s)
                bmax = min(alpha[s] - s for s in range(m))
                if bmax < 0:
                    continue
                b0 = rng.randint(max(0, bmax - 3), bmax) if rng.random() < 0.5 else rng.randint(0, bmax)
                beta = tuple(range(b0, b0 + m))
            else:
                # random admissible beta: b_s <= a_s, increasing
                beta, lo = [], 0
                for s in range(m):
                    hi = alpha[s]
                    if lo > hi:
                        break
                    b = rng.randint(lo, hi) if rng.random() < 0.5 else rng.randint(max(lo, hi - 2), hi)
                    beta.append(b)
                    lo = b + 1
                if len(beta) < m:
                    continue
                beta = tuple(beta)
            js = choices(alpha, beta)
            if not js or (disp(beta) > 0) != (want == 2):
                continue
            j = rng.choice(js)
            st, lhs, den, P1, P2, N1, N2 = step_terms(alpha, beta, j)
            v = {nm: minor(E, t) for nm, t in (('lhs', lhs), ('den', den), ('P1', P1), ('P2', P2),
                                                ('N1', N1), ('N2', N2))}
            if st == 2:
                assert v['lhs'] * v['den'] == v['P1'] * v['P2'] + v['N1'] * v['N2'], ('identity', alpha, beta, j)
            else:
                assert v['lhs'] * v['den'] == v['N1'] * v['N2'] + v['P1'] * v['P2'], ('identity', alpha, beta, j)
            assert v['den'] > 0 and v['P1'] > 0 and v['P2'] > 0 and v['N1'] >= 0 and v['N2'] >= 0 and v['lhs'] > 0
            # the same identity for a random integer matrix (general Pluecker relation)
            w = {nm: minor(Rnd, t) for nm, t in (('lhs', lhs), ('den', den), ('P1', P1), ('P2', P2),
                                                  ('N1', N1), ('N2', N2))}
            if st == 2:
                assert w['lhs'] * w['den'] == w['P1'] * w['P2'] + w['N1'] * w['N2']
            else:
                assert w['lhs'] * w['den'] == w['N1'] * w['N2'] + w['P1'] * w['P2']
            st_cnt[st] += 1
            done += 1
        print('[OK] I m=%d: %d random (alpha,beta,j) with indices <= %d (step 1: %d, step 2: %d): identity exact '
              'for E and for a random integer matrix; den, P1, P2, [alpha|beta] > 0; N1, N2 >= 0'
              % (m, done, NI, st_cnt[1], st_cnt[2]), flush=True)
    print('ALL C3 CHECKS PASSED (r=6)  wall %.1f s' % (time.time() - T0))


if __name__ == '__main__':
    main()
