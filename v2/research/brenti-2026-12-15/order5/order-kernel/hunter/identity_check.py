"""Numerical check (mpmath, dps=40) of the continuous Cauchy-Binet identity
  D_m(n,k) = prod_i (n+i+1)! * int_{s_0<...<s_{m-1}} det[M_{a0+i}(s_l)] det[M_p(k+1+j-s_l)] ds,
p = n+2-a0, by nested Gauss-Legendre quadrature over the ordered simplex, splitting every
level at the integers (the integrand and all partial integrals are piecewise polynomial with
integer breakpoints, so the quadrature is exact up to rounding when enough nodes are used).
usage: identity_check.py m n k a0
"""
import sys, math
import mpmath as mp
from fractions import Fraction
from bsk import pieces_exact

mp.mp.dps = 40

def E(n, k, memo={}):
    if (n, k) in memo:
        return memo[(n, k)]
    if k < 0 or k > n:
        r = 0
    elif n == 0:
        r = 1
    else:
        r = (k + 1) * E(n - 1, k) + (n - k + 1) * E(n - 1, k - 1)
    memo[(n, k)] = r
    return r

def det_int(A):
    from bsk import det_fraction
    return det_fraction([[Fraction(x) for x in r] for r in A])

_pc = {}
def M(q, x):
    if x < 0 or x >= q:
        return mp.mpf(0)
    j = int(mp.floor(x))
    key = (q, j)
    if key not in _pc:
        _pc[key] = [mp.mpf(c.numerator) / c.denominator for c in pieces_exact(q)[j]]
    co = _pc[key]
    u = x - j
    r = mp.mpf(0)
    for c in reversed(co):
        r = r * u + c
    return r

def mpdet(A):
    A = [list(r) for r in A]
    n = len(A)
    d = mp.mpf(1)
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        if A[p][c] == 0:
            return mp.mpf(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for kk in range(c + 1, n):
                    A[r][kk] -= f * A[c][kk]
    return d

def main(m, n, k, a0):
    p = n + 2 - a0
    assert p >= 1
    lo = max(0, k + 1 - p)
    hi = min(a0 + m - 1, k + m)
    degvar = (a0 + m - 2) + (p - 1)
    def f(s):
        A = [[M(a0 + i, s[l]) for l in range(m)] for i in range(m)]
        B = [[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)]
        return mpdet(A) * mpdet(B)
    nodes_cache = {}
    def gl(nn):
        if nn not in nodes_cache:
            # Gauss-Legendre nodes/weights on [-1,1]
            xs, ws = [], []
            for i in range(1, nn + 1):
                x = mp.cos(mp.pi * (i - mp.mpf(1) / 4) / (nn + mp.mpf(1) / 2))
                for _ in range(100):
                    p0, p1 = mp.mpf(1), x
                    for kk in range(2, nn + 1):
                        p0, p1 = p1, ((2 * kk - 1) * x * p1 - (kk - 1) * p0) / kk
                    dp = nn * (x * p1 - p0) / (x * x - 1)
                    dx = p1 / dp
                    x -= dx
                    if abs(dx) < mp.mpf(10) ** (-mp.mp.dps + 2):
                        break
                xs.append(x)
                ws.append(2 / ((1 - x * x) * dp * dp))
            nodes_cache[nn] = (xs, ws)
        return nodes_cache[nn]
    def integrate(level, upper, fixed):
        # integrate variable s_level over [lo, upper], with s_{level+1..} fixed
        # degree in this variable after integrating inner ones
        deg = degvar * (level + 1) + level
        nn = deg // 2 + 2
        xs, ws = gl(nn)
        brk = [mp.mpf(lo)] + [mp.mpf(t) for t in range(int(lo) + 1, int(mp.ceil(upper)))] + [upper]
        brk = [b for b in brk if b <= upper]
        tot = mp.mpf(0)
        for b0, b1 in zip(brk[:-1], brk[1:]):
            if b1 <= b0:
                continue
            h = (b1 - b0) / 2
            c = (b1 + b0) / 2
            for x, w in zip(xs, ws):
                s = c + h * x
                if level == 0:
                    tot += w * h * f([s] + fixed)
                else:
                    tot += w * h * integrate(level - 1, s, [s] + fixed)
        return tot
    I = integrate(m - 1, mp.mpf(hi), [])
    pref = 1
    for i in range(m):
        pref *= math.factorial(n + i + 1)
    lhs = det_int([[E(n + i, k + j) for j in range(m)] for i in range(m)])
    rhs = pref * I
    rel = abs(rhs - mp.mpf(lhs.numerator) / lhs.denominator) / max(abs(mp.mpf(lhs.numerator)), 1)
    print(f"m={m} n={n} k={k} a0={a0} p={p}: D_m={lhs}  integral*prefactor={mp.nstr(rhs, 30)}  rel.err={mp.nstr(rel, 5)}", flush=True)

if __name__ == '__main__':
    main(*map(int, sys.argv[1:5]))
