#!/usr/bin/env python3
"""Referee-2 small exact sanity check of the cited L4-TN and of the Schoenberg-Whitney 'if'
direction for integer-knot cardinal B-splines (not a proof; the manuscript cites these).
For p = 1..9, m = 1..6, random increasing rational points (uniform, clustered, on and near knots)
and random increasing integer shifts j: det[M_p(y_l - j_r)] >= 0, and > 0 iff every diagonal
entry M_p(y_l - j_l) > 0."""
import random
from fractions import Fraction as Fr
from math import comb, factorial

def M(q, x):
    s = Fr(0)
    for i in range(q + 1):
        y = x - i
        if y >= 0:
            s += (-1) ** i * comb(q, i) * (y ** (q - 1) if q > 1 else 1)
    return s / factorial(q - 1)

def det(A):
    A = [list(r) for r in A]; n = len(A); d = Fr(1)
    for i in range(n):
        p = next((r for r in range(i, n) if A[r][i] != 0), None)
        if p is None: return Fr(0)
        if p != i: A[i], A[p] = A[p], A[i]; d = -d
        d *= A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f:
                for c in range(i, n): A[r][c] -= f * A[i][c]
    return d

rng = random.Random(31337)
cnt = pos = 0
for trial in range(12000):
    p = rng.randrange(1, 10); m = rng.randrange(1, 7)
    mode = trial % 3
    pts = set()
    while len(pts) < m:
        if mode == 0:
            pts.add(Fr(rng.randrange(-20, 20 * (p + m + 1)), 20))
        elif mode == 1:
            c = rng.randrange(0, p + m)
            pts.add(c + Fr(rng.randrange(-3, 4), 1000))
        else:
            c = Fr(rng.randrange(0, 4 * (p + m)), 4)
            pts.add(c + Fr(rng.randrange(0, 50), 997))
    y = sorted(pts)
    js = sorted(rng.sample(range(-p - 1, p + m + 2), m))
    A = [[M(p, yl - j) for j in js] for yl in y]
    d = det(A)
    assert d >= 0, (p, y, js, d)
    diag = all(A[l][l] > 0 for l in range(m))
    assert (d > 0) == diag, (p, y, js, d, diag)
    cnt += 1; pos += d > 0
print('L4 sanity: %d random integer-knot collocation minors (p<=9, m<=6) all >= 0; %d positive, '
      'exactly those with positive diagonal' % (cnt, pos))

# second pass: shifts chosen so that the diagonal is positive whenever possible
import math
cnt2 = pos2 = 0
for trial in range(8000):
    p = rng.randrange(2, 10); m = rng.randrange(2, 7)
    pts = set()
    base = Fr(rng.randrange(0, 40), 8)
    while len(pts) < m:
        pts.add(base + Fr(rng.randrange(0, 8 * (m + p)), 8) + Fr(rng.randrange(0, 30), 211))
    y = sorted(pts)
    js, prev = [], None
    for yl in y:
        lo = math.floor(yl) - p + 1
        if prev is not None: lo = max(lo, prev + 1)
        hi = math.ceil(yl) - 1
        j = rng.randrange(lo, hi + 1) if lo <= hi else lo
        js.append(j); prev = j
    A = [[M(p, yl - j) for j in js] for yl in y]
    d = det(A)
    assert d >= 0
    assert (d > 0) == all(A[l][l] > 0 for l in range(m))
    cnt2 += 1; pos2 += d > 0
print('L4 sanity, pass 2: %d minors with shifts adapted to the points (p<=9, m<=6): all >= 0; %d positive, '
      'exactly those with positive diagonal' % (cnt2, pos2))
