#!/usr/bin/env python3
"""Second, separately written check for README.md (MathOverflow 504555).

(a) exact positive definiteness of H_d(2d+1) and H_d(d+1) for d <= D: all leading
    principal minors > 0 by fraction-free (Bareiss) elimination, with B_n(m)
    evaluated directly from the Bernoulli numbers;
(b) Lemma 2, exactly for d <= 25: R_a vanishes on (x-a)^(2r); the pair weights g_i
    solved at two junctions agree; signs alternate with g_1 < 0; |g_i| strictly
    decreases; |g_i| <= gamma_i C(2d-1,d-i)/C(2d-1,d) <= gamma_i (float comparison);
(c) the constants of section 5: sigma_{5/2}, sigma_2, 2 sqrt2 sigma_{5/2}/pi^4 < 1/75,
    and the exponent bound of 5(b) at d = 5625.

Usage: python3 verify.py [D]   (default 30; D = 88 takes about 30 minutes)
Standard library only.
"""
import sys, math
from fractions import Fraction as Fr
from math import comb

def bernoulli_numbers(N):
    B = [Fr(0)] * (N + 1); B[0] = Fr(1)
    for n in range(1, N + 1):
        B[n] = -sum(comb(n + 1, k) * B[k] for k in range(n)) / (n + 1)
    return B  # B_1 = -1/2

BN = bernoulli_numbers(200)

def bpoly(n, x):
    return sum(comb(n, k) * BN[k] * Fr(x) ** (n - k) for k in range(n + 1))

def L(m, n):  # L_m(x^n) = B_{n+1}(m)/(n+1)
    return bpoly(n + 1, m) / (n + 1)

def leading_minors_positive(d, m):
    mom = [L(m, n) for n in range(2 * d + 1)]
    den = math.lcm(*[v.denominator for v in mom])
    A = [[int(mom[i + j] * den) for j in range(d + 1)] for i in range(d + 1)]
    n, prev = d + 1, 1
    for k in range(n):
        if A[k][k] <= 0:
            return False
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return True

def pair_weights(d, k0):
    """g_i from R_a(q) = L_{k0}(q) - int_0^a q, a = k0 - 1/2, on q = (x-a)^(2r+1)."""
    a = Fr(2 * k0 - 1, 2)
    xs = [Fr(2 * i - 1, 2) for i in range(1, d + 1)]
    rows, rhs = [], []
    for r in range(d):
        e = 2 * r + 1
        # expand (x-a)^e = sum_n C(e,n) x^n (-a)^(e-n)
        Lq = sum(comb(e, n) * (-a) ** (e - n) * L(k0, n) for n in range(e + 1))
        Iq = -((-a) ** (e + 1)) / (e + 1)
        rows.append([2 * x ** e for x in xs]); rhs.append(Lq - Iq)
    # solve exactly
    n = d
    M = [rows[i][:] + [rhs[i]] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        inv = 1 / M[c][c]; M[c] = [v * inv for v in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                f = M[r][c]; M[r] = [u - f * v for u, v in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]

def R_vanishes_on_symmetric(d, k0):
    """R_a((x-a)^(2r)) = L_{k0} - int_0^a = 0 for r <= d, a = k0 - 1/2."""
    a = Fr(2 * k0 - 1, 2)
    for r in range(d + 1):
        e = 2 * r
        Lq = sum(comb(e, n) * (-a) ** (e - n) * L(k0, n) for n in range(e + 1))
        if Lq != -((-a) ** (e + 1)) / (e + 1):
            return False
    return True

def check_weights(D):
    ok = True
    for d in range(1, D + 1):
        ok &= R_vanishes_on_symmetric(d, d) and R_vanishes_on_symmetric(d, d + 1)
        g = pair_weights(d, d + 1)
        g2 = pair_weights(d, d) if d >= 1 else g
        ok &= g == g2  # independent of the junction
        for i, gi in enumerate(g, 1):
            x = (i - 0.5)
            gam = 1 / (math.pi ** 3 * x * x)
            ref = gam * comb(2 * d - 1, d - i) / comb(2 * d - 1, d)
            ok &= (gi > 0) == (i % 2 == 0)
            ok &= abs(float(gi)) <= ref * (1 + 1e-12) and ref <= gam * (1 + 1e-12)
            if i > 1:
                ok &= abs(g[i - 1]) < abs(g[i - 2])
    return ok

def constants():
    def sig(s, J=10 ** 6):
        part = sum((2 * j - 0.5) ** (-s) for j in range(1, J + 1))
        tail = ((2 * J - 0.5) ** (1 - s)) / (2 * (s - 1))  # >= sum_{j>J}, by the integral from J
        return part, part + tail
    s52, s2 = sig(2.5), sig(2)
    lead = 2 * math.sqrt(2) * s52[1] / math.pi ** 4
    d = 5625
    tb = (math.sqrt(d) / 25 + 3) * math.log(2 * d) + 1.2002 * d ** 0.75 - d * math.log(4)
    return s52, s2, lead, 1 / 75, tb / d

if __name__ == "__main__":
    D = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    print("sigma_5/2, sigma_2 (lower, upper):", constants()[:2])
    print("leading coeff, 1/75, log Tb/d at 5625:", constants()[2:], flush=True)
    print("Lemma 2, d <= 25 (symmetric part, two junctions, signs, decrease, bounds):", check_weights(25), flush=True)
    for d in range(0, D + 1):
        print(d, "H_d(2d+1) PD:", leading_minors_positive(d, 2 * d + 1),
              " H_d(d+1) PD:", leading_minors_positive(d, d + 1), flush=True)
