"""Exact Wronskian W_{m,a}(x)=det[M_{a+i}^{(r)}(x)]_{i,r<m} on each open unit interval (j,j+1).

Pure-Fraction pipeline:
  * W restricted to (j,j+1) is a polynomial in u=x-j of degree <= m(a-1);
    evaluate it exactly at deg+1 points, recover coefficients (Newton), verify at 2 extra points.
  * convert to Bernstein form on [0,1]; recursive de Casteljau subdivision:
      - all Bernstein coeffs >= 0 on a box  => W >= 0 there (proof);
      - some exact value < 0                => W < 0 there (proof, point reported).
Output per (m,a): list of points with W<0 (one per interval, first found) or 'W>=0 proved'.
usage: wronsk3.py m a_min a_max
"""
import sys
from fractions import Fraction as F
from math import comb
from bs import piece, det_exact

def derivs(q, j, u, m):
    c = piece(q, j)
    out = []
    for r in range(m):
        s = F(0)
        for e in range(q - 1, r - 1, -1):
            ff = 1
            for t in range(r):
                ff *= (e - t)
            s = s * u + c[e] * ff if False else s
        # Horner for derivative
        s = F(0)
        for e in range(q - 1, r - 1, -1):
            ff = 1
            for t in range(r):
                ff *= (e - t)
            s = s * u + c[e] * ff
        out.append(s)
    return out

def Wval(m, a, j, u):
    return det_exact([derivs(a + i, j, u, m) for i in range(m)])

def interp(xs, ys):
    # Newton divided differences -> monomial coefficients
    n = len(xs)
    dd = list(ys)
    coef = [dd[0]]
    for k in range(1, n):
        dd = [(dd[i + 1] - dd[i]) / (xs[i + k] - xs[i]) for i in range(n - k)]
        coef.append(dd[0])
    # expand Newton form
    poly = [F(0)] * n
    basis = [F(1)]
    for k in range(n):
        for i, b in enumerate(basis):
            poly[i] += coef[k] * b
        # basis *= (x - xs[k])
        nb = [F(0)] * (len(basis) + 1)
        for i, b in enumerate(basis):
            nb[i + 1] += b
            nb[i] -= xs[k] * b
        basis = nb
    return poly

def horner(p, x):
    r = F(0)
    for c in reversed(p):
        r = r * x + c
    return r

def Wpoly(m, a, j):
    d = m * (a - 1)
    xs = [F(k, d) for k in range(d + 1)] if d > 0 else [F(0)]
    ys = [Wval(m, a, j, x) for x in xs]
    p = interp(xs, ys)
    for t in (F(1, 7), F(5, 11)):
        assert horner(p, t) == Wval(m, a, j, t)
    return p

def bernstein(p):
    d = len(p) - 1
    return [sum(p[i] * F(comb(k, i), comb(d, i)) for i in range(k + 1)) for k in range(d + 1)]

def split(b):
    # de Casteljau at 1/2 -> (left, right)
    d = len(b) - 1
    left, right = [b[0]], [b[-1]]
    cur = list(b)
    for k in range(d):
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
        left.append(cur[0]); right.append(cur[-1])
    return left, right[::-1]

def analyse(p, depth=30):
    """Return ('nonneg', None) if proved >=0 on [0,1], ('neg', u) with exact W(u)<0, or ('undecided', None)."""
    if all(c == 0 for c in p):
        return ('zero', None)
    stack = [(bernstein(p), F(0), F(1), 0)]
    undecided = False
    while stack:
        b, lo, hi, dep = stack.pop()
        if min(b) >= 0:
            continue
        # endpoint / midpoint test
        mid = (lo + hi) / 2
        for x in (lo, mid, hi):
            if horner(p, x) < 0:
                return ('neg', x)
        if b[0] < 0:
            return ('neg', lo)
        if b[-1] < 0:
            return ('neg', hi)
        if dep >= depth:
            undecided = True
            continue
        L, R = split(b)
        stack.append((L, lo, mid, dep + 1)); stack.append((R, mid, hi, dep + 1))
    return ('undecided', None) if undecided else ('nonneg', None)

if __name__ == "__main__":
    m = int(sys.argv[1]); amin, amax = int(sys.argv[2]), int(sys.argv[3])
    for a in range(amin, amax + 1):
        negs, und = [], []
        for j in range(0, a):          # W == 0 identically for j >= a (row of M_a vanishes)
            st, x = analyse(Wpoly(m, a, j))
            if st == 'neg':
                negs.append(float(j + x))
            elif st == 'undecided':
                und.append(j)
            elif st == 'zero':
                und.append(f"{j}:zero")
        msg = f"m={m} a={a}: "
        msg += ("W<0 at x=" + ", ".join(f"{x:.4f}" for x in negs)) if negs else "W>=0 on [0,a] PROVED (Bernstein)"
        if und:
            msg += f"  undecided/zero intervals: {und}"
        print(msg, flush=True)
