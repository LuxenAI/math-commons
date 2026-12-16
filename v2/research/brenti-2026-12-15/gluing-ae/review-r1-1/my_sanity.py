#!/usr/bin/env python3
"""Referee sanity checks for GLUING-AE (exact; flint fmpq; no floating point). Not proof steps.

(a) Lemma 3.2 in its strengthened (closed-set) form: H^{(m,a)}_{n0-1}(x) >= 0 for random x with
    a <= x_1 <= ... <= x_N, deliberately including points OUTSIDE D (x_r integer, x_1 = a, repeated
    coordinates, coordinates beyond the D bounds), on the chains (6,8), (7,11), (8,13).
(b) Lemma 4.2/4.3 with FREE auxiliary points j satisfying (4.2) (not of the form a - h tau), on (5,7),
    (6,8), (7,11): exact identity (4.1) for every push, memberships of the tuples in the claimed regions,
    and the signs K_1(T2) > 0, K(T3) > 0, K_1(T4) > 0, K_1(T6) >= 0 (which hold at every point here,
    since G* is known for these pairs; the test is that nothing in the bookkeeping is off).
(c) The quantifier order of section 4.4 executed literally at random s in Omega^N: Lemma 4.6 cluster
    j* = a - h tau with tau_c = n0+1-c and the h-bound of step 2, then a random j in a small box around
    j* with f(j) > 0, then the descending pushes give K(s) > 0, and K(s) is recomputed directly.
"""
import random
import flint
import sys
sys.path.insert(0, ".")
from my_gate import bspline_values, H_value

fmpq = flint.fmpq
rng = random.Random(4242)


def K(mu, b, pts):
    qmax = b + mu - 1
    vals = [bspline_values(x, qmax) for x in pts]
    M = flint.fmpq_mat(mu, mu, [vals[l][b + i] for i in range(mu) for l in range(mu)])
    return M.det()


def in_Omega(mu, b, p, strict_circ=False):
    if not (p[0] > 0 and all(p[l] < p[l + 1] for l in range(mu - 1)) and all(p[l] < b + l for l in range(mu))):
        return False
    if strict_circ:
        return all(p[l] != b + t for l in range(mu) for t in range(mu))
    return True


def rq(lo, hi, den=997):
    # random rational in the open interval (lo, hi)
    while True:
        x = lo + (hi - lo) * fmpq(rng.randrange(1, den), den)
        if lo < x < hi:
            return x


def part_a():
    bad = 0
    tot = 0
    cache = {}
    for (m, a) in [(6, 8), (7, 11), (8, 13)]:
        for n0 in range(1, m):
            N = m - n0
            for _ in range(12):
                xs = []
                for r in range(N):
                    kind = rng.randrange(5)
                    if kind == 0:
                        xs.append(fmpq(a + rng.randrange(0, m + 1)))      # an integer >= a (knot)
                    elif kind == 1 and xs:
                        xs.append(xs[-1])                                   # repeated coordinate
                    else:
                        xs.append(rq(fmpq(a), fmpq(a + m + 1)))           # possibly beyond D's bounds
                if rng.randrange(4) == 0:
                    xs[0] = fmpq(a)                                         # x_1 = a
                xs.sort()
                h = H_value(m, a, n0, xs, cache)
                tot += 1
                if h < 0:
                    bad += 1
                    print('  NEGATIVE H', (m, a, n0), [str(t) for t in xs], h)
    print(f"(a) Lemma 3.2 closed-set form: {tot} points (many outside D), negative H: {bad}")
    return bad == 0


def random_s(m, a, N):
    """Random point of Omega^N for (m,a): n0 = m-N below a, N beyond (non-integer, bounded)."""
    n0 = m - N
    while True:
        q = sorted(rq(fmpq(0), fmpq(a)) for _ in range(n0))
        x = []
        lo = fmpq(a)
        ok = True
        for r in range(1, N + 1):
            hi = fmpq(a + n0 + r - 1)
            if lo >= hi:
                ok = False
                break
            v = rq(lo, hi)
            if v.q == 1:
                ok = False
                break
            x.append(v)
            lo = v
        if ok and len(set(q)) == n0:
            return q, x


def push_terms(m, a, q, j, x, c):
    """The six brackets of push c (1-based) for the chain with free j."""
    n0 = len(q)
    s_prev = q[c - 1:] + j[:c - 1] + x
    s_next = q[c:] + j[:c] + x
    T2 = q[c:] + j[:c] + x[1:]
    T3 = q[c - 1:] + j[:c] + x[1:]
    T4 = q[c:] + j[:c - 1] + x
    T6 = q[c - 1:] + j[:c - 1] + x[1:]
    return s_prev, s_next, T2, T3, T4, T6


def part_b():
    bad = 0
    pushes = 0
    for (m, a) in [(5, 7), (6, 8), (7, 11)]:
        for N in range(1, m):
            n0 = m - N
            for _ in range(4):
                q, x = random_s(m, a, N)
                lo = max(q[-1], fmpq(a - 1))
                j = sorted(rq(lo, fmpq(a)) for _ in range(n0))
                if len(set(j)) < n0:
                    continue
                for c in range(1, n0 + 1):
                    sp, sn, T2, T3, T4, T6 = push_terms(m, a, q, j, x, c)
                    lhs = K(m, a, sp) * K(m - 1, a + 1, T2)
                    rhs = K(m, a, T3) * K(m - 1, a + 1, T4) + K(m, a, sn) * K(m - 1, a + 1, T6)
                    pushes += 1
                    mem = (in_Omega(m - 1, a + 1, T2, True) and in_Omega(m - 1, a + 1, T4, True)
                           and in_Omega(m - 1, a + 1, T6, True) and in_Omega(m, a, T3, True)
                           and in_Omega(m, a, sn, True) and sum(1 for t in T3 if t > a) == N - 1
                           and sum(1 for t in sn if t > a) == N)
                    sg = (K(m - 1, a + 1, T2) > 0 and K(m, a, T3) > 0 and K(m - 1, a + 1, T4) > 0
                          and K(m - 1, a + 1, T6) >= 0)
                    if lhs != rhs or not mem or not sg:
                        bad += 1
                        print('  FAIL', (m, a, N, c), lhs == rhs, mem, sg)
    print(f"(b) free-j push chains: {pushes} pushes, failures {bad}")
    return bad == 0


def part_c():
    bad = 0
    runs = 0
    for (m, a) in [(5, 7), (6, 8)]:
        for N in range(1, m):
            n0 = m - N
            for _ in range(3):
                q, x = random_s(m, a, N)
                tau = [n0 + 1 - c for c in range(1, n0 + 1)]
                hb = min(fmpq(1), fmpq(a) - q[-1]) / n0
                # shrink h until the cluster value is > 0 (Lemma 4.6 guarantees this for small h when H(x) > 0)
                h = hb / 2
                for _ in range(60):
                    js = [fmpq(a) - h * t for t in tau]
                    if K(m, a, js + x) > 0:
                        break
                    h /= 2
                else:
                    bad += 1
                    print('  no positive cluster found', (m, a, N))
                    continue
                # random j in a small box around j* with f(j) > 0 and (4.2)
                lo = max(q[-1], fmpq(a - 1))
                for _ in range(50):
                    j = [v + h * fmpq(rng.randrange(-99, 100), 1000) for v in js]
                    if lo < j[0] and all(j[i] < j[i + 1] for i in range(n0 - 1)) and j[-1] < a and K(m, a, j + x) > 0:
                        break
                else:
                    bad += 1
                    print('  no generic j found', (m, a, N))
                    continue
                val = K(m, a, j + x)
                for c in range(n0, 0, -1):
                    sp, sn, T2, T3, T4, T6 = push_terms(m, a, q, j, x, c)
                    num = K(m, a, T3) * K(m - 1, a + 1, T4) + val * K(m - 1, a + 1, T6)
                    val = num / K(m - 1, a + 1, T2)
                runs += 1
                direct = K(m, a, q + x)
                if val != direct or not (val > 0):
                    bad += 1
                    print('  FAIL descending pushes', (m, a, N), val == direct, val > 0)
    print(f"(c) section 4.4 executed literally: {runs} runs, failures {bad}")
    return bad == 0


if __name__ == '__main__':
    ok = part_a() & part_b() & part_c()
    print('MY SANITY: ' + ('ALL PASS' if ok else 'FAILURES'))
