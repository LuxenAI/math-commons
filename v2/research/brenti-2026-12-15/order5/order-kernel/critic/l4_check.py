#!/usr/bin/env python3
"""Critic's bounded exact check of link L4 (collocation factor) of the order-5 chain.

The chain uses, for p = n+2-a0 >= 1 and every k,
    G_{p,k}(s) = det[ M_p(k+1+j-s_l) ]_{l,j<m}
and needs (TN)  G >= 0 for all ordered s (a.e.), and
           (SW)  G(s*) > 0 at s*_l = sigma+l, sigma = min(k+1,a0)-1/2.
Both are cited (Karlin 1968; de Boor 1976), never proved in the drafts, and before this run they
had been machine-tested only at s* and only for p <= 45. The chain is needed only for n > 600
(C4 covers n+m-1 <= 600), i.e. p >= 595 for (m,a0) = (5,7).

Parts (all exact integer arithmetic, standard library only, own B-spline code):
  V  validation of the two B-spline evaluators against each other.
  A  TN + Schoenberg-Whitney on the LITERAL matrices [M_p(k+1+j-s_l)]: every minor of a 7x7
     (6x6 for large p) block, at random / clustered / on-knot / near-knot rational points,
     p = 1..60 and p in {595, 600, 1000}. Checks: every minor >= 0, and each square minor > 0
     iff all its diagonal entries are > 0.
  C  SW at the proof's own points: det[M_p(c+j-l)]_{l,j<m} > 0 for every half-integer c in (0,p),
     m = 1..5 (leading principal minors), for all p <= PMAX_C and spot p in SPOT_C. This is
     exactly G(s*) for every (n,k), all (m,a0) used (c = max(0,k+1-a0)+1/2, p = n+2-a0).
  T  Elementary alternative for the two boundary strips (no SW needed): if k <= a0-1 take
     sigma = k+1/2, if n-k <= a0-1 take sigma = k-n+a0-1/2; then the literal G at s = sigma+l is
     triangular with positive diagonal. Checked exactly on a range; S1 covers these sigma.
  N  Negative control: with NON-integer column shifts the B-spline kernel is not TN; the same
     minor test must find a negative minor.
"""
import sys, random, time
from math import comb, factorial
from itertools import combinations

T0 = time.time()
PMAX_A = 60
BIG_A = (595, 600, 1000)
PMAX_C = int(sys.argv[1]) if len(sys.argv) > 1 else 700
SPOT_C = (1000, 1500, 2000)
A0 = {2: 1, 3: 4, 4: 5, 5: 7}


def log(*a):
    print('[%6.1fs]' % (time.time() - T0), *a, flush=True)


# ---------- evaluator 1: truncated powers, integer-scaled ----------
def Mscaled(p, X, Q):
    """(p-1)! * Q^(p-1) * M_p(X/Q), exact integer; (y)_+^0 = [y >= 0] so M_1 = 1_[0,1)."""
    s = 0
    for i in range(p + 1):
        y = X - i * Q
        if y < 0:
            break
        s += (-1) ** i * comb(p, i) * (y ** (p - 1) if p > 1 else 1)
    return s


# ---------- evaluator 2: half-integer table by Cox-de Boor ----------
def half_tables(pmax):
    """V[p][h] = 2^(p-1) (p-1)! M_p(h+1/2), h = 0..p-1, by
    V_q(h) = (2h+1) V_{q-1}(h) + (2q-2h-1) V_{q-1}(h-1)."""
    V = {1: [1]}
    cur = [1]
    for q in range(2, pmax + 1):
        new = [0] * q
        for h in range(q):
            a = cur[h] if h < q - 1 else 0
            b = cur[h - 1] if h >= 1 else 0
            new[h] = (2 * h + 1) * a + (2 * q - 2 * h - 1) * b
        cur = new
        V[q] = cur
    return V


# ---------- all minors of an R x C integer matrix ----------
def all_minors(Z):
    R, C = len(Z), len(Z[0])
    prev = {((), ()): 1}
    out = {}
    for r in range(1, min(R, C) + 1):
        cur = {}
        for T in combinations(range(R), r):
            t = T[-1]
            Tm = T[:-1]
            for S in combinations(range(C), r):
                v = 0
                for pos, sc in enumerate(S):
                    z = Z[t][sc]
                    if z:
                        sub = prev[(Tm, S[:pos] + S[pos + 1:])]
                        if sub:
                            v += z * sub if (r - 1 + pos) % 2 == 0 else -z * sub
                cur[(T, S)] = v
        out.update(cur)
        prev = cur
    return out


def check_TN_SW(Z, tag):
    mins = all_minors(Z)
    nneg = nsw = 0
    for (T, S), v in mins.items():
        if v < 0:
            nneg += 1
        diag = all(Z[t][s] > 0 for t, s in zip(T, S))
        if (v > 0) != diag:
            nsw += 1
    if nneg or nsw:
        log('FAIL', tag, 'negative minors', nneg, 'SW mismatches', nsw)
    return len(mins), nneg, nsw


def rand_points(rng, mode, k, p, R, Q):
    lo, hi = (k + 1 - p - 1) * Q, (k + R + 2) * Q          # covers every support window
    if mode == 'uniform':
        pts = rng.sample(range(lo, hi), R)
    elif mode == 'cluster':
        c = rng.randrange(lo, hi)
        d = rng.randint(1, 3)
        pts = [c + d * i for i in range(R)]
    elif mode == 'knots':                                    # on integers and +-1/Q off them
        base = [rng.randrange(lo // Q, hi // Q + 1) * Q + rng.choice((-1, 0, 0, 1)) for _ in range(3 * R)]
        pts = rng.sample(sorted(set(base)), R) if len(set(base)) >= R else rng.sample(range(lo, hi), R)
    elif mode == 'mixed':                                    # half-integers, perturbed, clusters
        pts = set()
        while len(pts) < R:
            h = rng.randrange(lo // Q, hi // Q + 1) * Q + Q // 2
            pts.add(h + rng.choice((0, 0, 1, -1, 2, Q // 4)))
        pts = list(pts)
    pts = sorted(pts)
    if len(set(pts)) < R:
        return None
    return pts


def part_A(rng):
    tot = neg = sw = cfg = 0
    for p in list(range(1, PMAX_A + 1)) + list(BIG_A):
        big = p > PMAX_A
        R = 6 if big else 7
        reps = 2 if big else 6
        for mode in ('uniform', 'cluster', 'knots', 'mixed'):
            for _ in range(reps):
                Q = rng.choice((2, 4, 6, 7, 1024, 99991, 2 ** 20 + 7))
                if mode in ('cluster', 'knots') and Q < 1000:
                    Q = 2 ** 20 + 7
                k = rng.randrange(0, 3 * p + 5)
                pts = rand_points(rng, mode, k, p, R, Q)
                if pts is None:
                    continue
                # literal G-matrix: rows l (points s_l = pts[l]/Q), cols j: M_p(k+1+j - s_l)
                Z = [[Mscaled(p, (k + 1 + j) * Q - S, Q) for j in range(R)] for S in pts]
                n, a, b = check_TN_SW(Z, 'A p=%d mode=%s k=%d Q=%d pts=%r' % (p, mode, k, Q, pts))
                tot += n; neg += a; sw += b; cfg += 1
        if p % 10 == 0 or big:
            log('A p=%d done: configs %d, minors %d, negative %d, SW mismatches %d' % (p, cfg, tot, neg, sw))
    return cfg, tot, neg, sw


def bareiss_leading(A):
    """leading principal minors of an integer matrix by fraction-free elimination without pivoting;
    returns list of the r x r leading minors (stops at a zero pivot)."""
    A = [row[:] for row in A]
    n = len(A)
    out = []
    prev = 1
    for k in range(n):
        piv = A[k][k]
        out.append(piv)
        if piv == 0:
            break
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * piv - A[i][k] * A[k][j]) // prev
        prev = piv
    return out


def part_C(V, plist):
    cnt = 0
    worst = None
    for p in plist:
        Vp = V[p]
        get = lambda x: Vp[x] if 0 <= x < p else 0
        for h in range((p + 1) // 2):                      # c = h+1/2; c <-> p-c by symmetry (checked in V)
            T = [[get(h + j - l) for j in range(5)] for l in range(5)]
            lead = bareiss_leading(T)
            if len(lead) < 5 or any(x <= 0 for x in lead):
                log('FAIL C p=%d c=%d/2 leading minors %r' % (p, 2 * h + 1, [x > 0 for x in lead]))
                return None
            cnt += 1
        if p % 100 == 0 or p in SPOT_C:
            log('C p=%d done (%d Toeplitz checks so far)' % (p, cnt))
    return cnt


def part_T():
    """boundary strips: literal G triangular with positive diagonal at the alternative sigma."""
    cnt = 0
    for m, a0 in A0.items():
        for n in range(a0 - 1, a0 + 60):
            p = n + 2 - a0
            for k in range(0, n + 1):
                for sig2 in ([2 * k + 1] if k <= a0 - 1 else []) + ([2 * (k - n + a0) - 1] if n - k <= a0 - 1 else []):
                    assert 0 < sig2 < 2 * a0           # sigma is one of the S1 half-integers
                    # s_l = (sig2 + 2l)/2 ; entries (p-1)! 2^(p-1) M_p(k+1+j-s_l)
                    Z = [[Mscaled(p, 2 * (k + 1 + j) - (sig2 + 2 * l), 2) for j in range(m)] for l in range(m)]
                    up = all(Z[l][j] == 0 for l in range(m) for j in range(l))
                    lo = all(Z[l][j] == 0 for l in range(m) for j in range(l + 1, m))
                    assert (up or lo) and all(Z[l][l] > 0 for l in range(m)), (m, a0, n, k, sig2)
                    cnt += 1
    return cnt


def part_N(rng):
    """non-integer shifts t_j: kernel M_p(x - t) is not TN_3; the minor test must detect it."""
    for p in (1, 2, 3):
        for trial in range(20000):
            Q = 64
            xs = sorted(rng.sample(range(0, 6 * Q), 3))
            ts = sorted(rng.sample(range(-p * Q, 6 * Q), 3))
            Z = [[Mscaled(p, x - t, Q) for t in ts] for x in xs]
            d = all_minors(Z)[((0, 1, 2), (0, 1, 2))]
            if d < 0:
                return p, [x / Q for x in xs], [t / Q for t in ts]
    return None


def main():
    rng = random.Random(20261215)
    # ---- V: evaluator cross-validation ----
    pmax = max(PMAX_C, max(SPOT_C))
    V = half_tables(pmax)
    log('V tables built to p=%d' % pmax)
    for p in range(1, 81):
        for h in range(p):
            assert V[p][h] == Mscaled(p, 2 * h + 1, 2), (p, h)
    for p in range(1, pmax + 1):
        assert sum(V[p]) == 2 ** (p - 1) * factorial(p - 1), p      # partition of unity
        assert V[p] == V[p][::-1], p                                 # symmetry M_p(x) = M_p(p-x)
    E = {(0, 0): 1}
    for N in range(1, 30):
        for k in range(N + 1):
            E[(N, k)] = (k + 1) * E.get((N - 1, k), 0) + (N - k + 1) * E.get((N - 1, k - 1), 0)
    for N in range(30):
        for k in range(N + 1):   # E(N,k) = (N+1)! M_{N+2}(k+1); Mscaled gives (N+1)! M_{N+2}
            assert E[(N, k)] == Mscaled(N + 2, k + 1, 1)
    log('V ok: half-integer table = truncated powers (p<=80); partition of unity and symmetry (p<=%d); '
        'E(N,k)=(N+1)!M_{N+2}(k+1) for N<30' % pmax)

    # ---- N: negative control ----
    nc = part_N(rng)
    log('N negative control (non-integer shifts): %s' % (
        'negative 3x3 minor found at p=%d, x=%r, t=%r' % nc if nc else 'NO NEGATIVE FOUND (control failed)'))

    # ---- T: boundary strips ----
    nt = part_T()
    log('T ok: %d (m,a0,n,k,sigma) boundary-strip cases, n <= a0+59: literal G triangular, diagonal > 0' % nt)

    # ---- C: SW at s* ----
    plist = list(range(1, PMAX_C + 1)) + [p for p in SPOT_C if p > PMAX_C]
    nc_ = part_C(V, plist)
    if nc_ is None:
        log('C FAILED')
    else:
        log('C ok: det[M_p(c+j-l)]_{l,j<m} > 0 for m=1..5, every half-integer c in (0,p) (via symmetry), '
            'all p<=%d and p in %r: %d Toeplitz 5x5 eliminations' % (PMAX_C, SPOT_C, nc_))

    # ---- A: TN and SW at generic points ----
    cfg, tot, neg, sw = part_A(rng)
    log('A %s: %d configurations, %d minors (orders 1..7, or 1..6 for p in %r); negative %d; SW mismatches %d'
        % ('ok' if neg == 0 and sw == 0 else 'FAILED', cfg, tot, BIG_A, neg, sw))
    ok = nc is not None and nc_ is not None and neg == 0 and sw == 0
    log('OVERALL', 'PASS' if ok else 'FAIL')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
