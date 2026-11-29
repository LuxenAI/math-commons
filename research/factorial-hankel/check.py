#!/usr/bin/env python3
"""Checks for README.md (MathOverflow 426204).

(1) 1 - a(n) = det H_n(1) / det[(i+j+2)!^2]_{i,j<n} equals 1 / sum_{k<=n} prod_{j<=k} c_{2j-1}/c_{2j},
    where c_i are the Stieltjes continued fraction coefficients of sum (m!)^2 z^m
    (exact rationals; determinants for n <= DET_N);
(2) the model weight v(t) = pi/cosh(pi t): its moments are pi |E_2k| / 4^k (trapezoid check,
    k <= 5), and the continued fraction of these moments has c_k = k^2/4 exactly (k <= 60);
(3) the closed forms of Lemma 4 for p_2j(0)^2 and p'_2j+1(0)^2, from the monic recurrence
    with b_k^2 = k^2/4 in exact rationals (j <= 40);
(4) the two K_0 bounds of Lemma 5 and the weight inequalities w <= C1 v(t/pi) and
    w >= c0 t^2 v(t) on a grid (K_0 by trapezoid quadrature), and c0 = min f > 0.8015;
(5) the Theorem's bounds L_n <= 1 - a(n) <= U_n and the explicit log bounds for n <= N.

Usage: python3 check.py [N]   (default 150; about a minute)
Standard library only.
"""
import math
import sys
from fractions import Fraction as Fr
from math import comb, factorial

N = int(sys.argv[1]) if len(sys.argv) > 1 else 150
DET_N = 20


def scf(moments, count):
    """First `count` coefficients c_1, c_2, ... of the S-fraction, by the qd algorithm."""
    q = [moments[k + 1] / moments[k] for k in range(len(moments) - 1)]
    e = [Fr(0)] * len(moments)
    c = []
    while len(c) < count:
        c.append(q[0])
        e = [q[k + 1] - q[k] + e[k + 1] for k in range(len(q) - 1)]
        c.append(e[0])
        q = [q[k + 1] * e[k + 1] / e[k] for k in range(len(e) - 1)]
    return c[:count]


def det(M):
    M = [r[:] for r in M]
    n, d = len(M), Fr(1)
    for i in range(n):
        p = next(r for r in range(i, n) if M[r][i] != 0)
        if p != i:
            M[i], M[p], d = M[p], M[i], -d
        d *= M[i][i]
        for r in range(i + 1, n):
            f = M[r][i] / M[i][i]
            M[r] = [a - f * b for a, b in zip(M[r], M[i])]
    return d


# (1) exact values of 1 - a(n)
s = [Fr(factorial(m) ** 2) for m in range(2 * N + 2)]
c = scf(s, 2 * N)
lam, K, pr = [Fr(1)], Fr(1), Fr(1)
for k in range(1, N + 1):
    pr *= c[2 * k - 2] / c[2 * k - 1]
    K += pr
    lam.append(1 / K)
for n in range(1, DET_N + 1):
    H = [[s[i + j] for j in range(n + 1)] for i in range(n + 1)]
    H2 = [[s[i + j + 2] for j in range(n)] for i in range(n)]
    assert det(H) / det(H2) == lam[n], n
    assert all(det([r[:k] for r in H[:k]]) > 0 for k in range(1, n + 2))
print("(1) S-fraction formula = determinant ratio for n <=", DET_N)
print("    c_1..c_6 =", ", ".join(str(x) for x in c[:6]))
print("    a(1..6) =", ", ".join(str(1 - lam[n]) for n in range(1, 7)))

# (2) model weight v(t) = pi / cosh(pi t)
E = [Fr(1)]  # Euler numbers E_0, E_2, ... from sum_k C(2n,2k) E_2k = 0
for n in range(1, 62):
    E.append(-sum(comb(2 * n, 2 * k) * E[k] for k in range(n)))
mv = [abs(E[k]) * math.pi / 4 ** k for k in range(6)]
h = 1e-3
for k in range(6):
    quad = 2 * h * sum((i * h) ** (2 * k) * math.pi / math.cosh(math.pi * i * h) * (0.5 if i == 0 else 1)
                       for i in range(0, 40000))
    assert abs(quad - mv[k]) < 1e-9 * mv[k], (k, quad, mv[k])
cv = scf([abs(E[k]) / Fr(4) ** k for k in range(62)], 60)
assert all(cv[k - 1] == Fr(k * k, 4) for k in range(1, 61))
print("(2) moments of v are pi|E_2k|/4^k (k <= 5); continued fraction c_k = k^2/4 (k <= 60)")

# (3) Lemma 4 closed forms from the monic recurrence P_{k+1} = t P_k - (k^2/4) P_{k-1}
b2 = [Fr(0)] + [Fr(k * k, 4) for k in range(1, 100)]
P0, P1 = [Fr(1), Fr(0)], [Fr(0), Fr(1)]  # [P_k(0), P_k'(0)]
vals, hk = [P0, P1], [Fr(1), b2[1]]  # h_k / pi
for k in range(1, 82):
    a, bb = vals[k], vals[k - 1]
    vals.append([-b2[k] * bb[0], a[0] - b2[k] * bb[1]])
    hk.append(hk[-1] * b2[k + 1])
g2 = [Fr(comb(2 * j, j), 4 ** j) ** 2 for j in range(41)]
Ej = 0
for j in range(41):
    Ej += g2[j]
    assert vals[2 * j][0] ** 2 / hk[2 * j] == g2[j]  # = pi * p_2j(0)^2
    assert vals[2 * j + 1][1] ** 2 / hk[2 * j + 1] == 4 * Ej ** 2 / ((2 * j + 1) ** 2 * g2[j])
    assert vals[2 * j + 1][0] == 0 and vals[2 * j][1] == 0
    assert 1 / (math.pi * (j + 0.5)) <= g2[j] <= 1 / (math.pi * (j + 0.25))
print("(3) p_2j(0)^2 = g_j^2/pi and p'_2j+1(0)^2 = 4E_j^2/(pi(2j+1)^2 g_j^2) for j <= 40; Wallis bounds")


# (4) K_0 bounds and weight inequalities
def K0(z):
    hh = 0.01
    return hh * sum(math.exp(-z * math.cosh(i * hh)) * (0.5 if i == 0 else 1) for i in range(2000))


C1 = 1 / math.sqrt(2 * math.pi * math.e)
f = lambda t: math.sqrt(2 * math.pi) * math.exp((math.pi - 2) * t) / (math.pi * t * math.sqrt(8 * t + 1))
tstar = (12 - (math.pi - 2) + math.sqrt((12 - (math.pi - 2)) ** 2 + 32 * (math.pi - 2))) / (16 * (math.pi - 2))
c0 = f(tstar)
assert c0 > 0.8015 and min(f(i / 1000) for i in range(1, 30000)) >= c0 * (1 - 1e-12)
worst_up = worst_lo = 0
for i in range(1, 4001):
    t = i / 200  # 0.005 .. 20
    k0 = K0(2 * t)
    assert math.sqrt(2 * math.pi / (8 * t + 1)) * math.exp(-2 * t) <= k0 <= math.sqrt(math.pi / (4 * t)) * math.exp(-2 * t)
    w = 2 * t * k0
    worst_up = max(worst_up, w / (C1 * math.pi / math.cosh(t)))
    worst_lo = max(worst_lo, c0 * t * t * math.pi / math.cosh(math.pi * t) / w)
assert worst_up <= 1 and worst_lo <= 1
print("(4) c0 = %.6f at t* = %.4f; on 0 < t <= 20: max w/(C1 u) = %.4f, max c0 t^2 v/w = %.4f"
      % (c0, tstar, worst_up, worst_lo))

# (5) the Theorem
G = S = Ecur = 0.0
for n in range(N + 1):
    gn2 = (comb(2 * n, n) / 4 ** n) ** 2
    G += gn2
    Ecur += gn2
    S += 4 * Ecur ** 2 / (math.pi * (2 * n + 1) ** 2 * gn2)
    U, L, x = C1 * math.pi ** 2 / G, c0 / S, float(lam[n])
    assert L <= x <= U, n
    assert U <= math.pi ** 3 / (math.sqrt(2 * math.pi * math.e) * math.log(2 * n + 3))
    assert L >= (4 * math.pi ** 2 / 5) / ((4 + math.log(4 * n + 1)) ** 2 * (2 + math.log(2 * n + 1)))
    if n in (1, 2, 5, 10, 20, 50, 100, 150, 200, 300) and n <= N:
        print("    n = %3d   a(n) = %.6f   L_n = %.5f <= 1 - a(n) = %.5f <= U_n = %.5f" % (n, 1 - x, L, x, U))
print("(5) Theorem bounds hold for all n <=", N)
