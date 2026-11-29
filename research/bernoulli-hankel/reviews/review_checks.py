"""Reviewer's own checks of research/bernoulli-hankel/README.md (commit dc82b159).

Written from the statements in the README, without reusing check.py or verify.py.
Exact rational arithmetic unless a line says "float".

  1. Form M on monomials, through the exact moments of w(t) = 1/(e^(2 pi t) + 1).
  2. Lemma 2: pair weights g_i from the Lagrange form (not from a linear solve);
     the pair identity at several junctions a, including a not a half-integer;
     signs, strict decrease, and the bound (iii) against a rational lower bound
     for 1/pi^3.
  3. Theorem F: the quadratic form
        L_{2d+1}(p^2) - int_0^A p^2 + (1/K) sum_{i even} |g_i| p(A - x_i)^2
     is positive semidefinite on P_d, for every d <= 9 and 1 <= K <= d + 1.
  4. Section 5: T_K(d) evaluated directly (float) against the explicit bound, and
     the explicit bound checked against K for every 86 <= d <= 2*10^6 (float).
  5. Lemmas 3 and 4 and Bernstein's inequality on grids (float); Theorem B's
     reflection identity (exact).
"""
import math
import sys
from fractions import Fraction as Fr
from math import comb, factorial


def bernoulli(N):
    """B_0..B_N (B_1 = -1/2) from sum_{k<=n} C(n+1,k) B_k = 0."""
    B = [Fr(1)]
    for n in range(1, N + 1):
        B.append(-sum(comb(n + 1, k) * B[k] for k in range(n)) / (n + 1))
    return B


NMAX = 260
B = bernoulli(NMAX + 2)


def L(m, n):
    """L_m(x^n) = B_{n+1}(m)/(n+1), as a power sum plus a Bernoulli number (m >= 0 integer)."""
    return Fr(sum(j ** n for j in range(m))) + B[n + 1] / (n + 1) if n else Fr(2 * m - 1, 2)


def wmoment(r):
    """int_0^inf t^(2r-1) w(t) dt = (1 - 2^(1-2r)) |B_2r| / (4r)."""
    return (1 - Fr(1, 2 ** (2 * r - 1))) * abs(B[2 * r]) / (4 * r)


def R(a, coeffs):
    """R_a(q) = -2 int Im q(a + it) w(t) dt for q = sum coeffs[n] x^n (exact)."""
    total = Fr(0)
    for n, c in enumerate(coeffs):
        if c == 0:
            continue
        for k in range(1, n + 1, 2):  # Im (a+it)^n = sum_{k odd} C(n,k) a^(n-k) (-1)^((k-1)/2) t^k
            total += c * comb(n, k) * Fr(a) ** (n - k) * (-1) ** ((k - 1) // 2) * wmoment((k + 1) // 2)
    return -2 * total


def polymul(p, q):
    out = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out


def pair_weights(d):
    """g_i = -(1/x_i) int_0^inf t l_i(-t^2) w(t) dt with l_i the Lagrange basis at y_k = x_k^2."""
    xs = [Fr(2 * i - 1, 2) for i in range(1, d + 1)]
    g = []
    for i in range(d):
        poly = [Fr(1)]  # in s = t^2: prod_{k != i} (s + x_k^2)
        den = Fr(1)
        for k in range(d):
            if k != i:
                poly = polymul(poly, [xs[k] ** 2, Fr(1)])
                den *= xs[k] ** 2 - xs[i] ** 2
        integral = sum(c * wmoment(r + 1) for r, c in enumerate(poly)) / den  # int t * s^r w
        g.append(-integral / xs[i])
    return xs, g


def ok(flag, text):
    print(("  ok   " if flag else "  FAIL ") + text)
    return flag


def check_form_m():
    print("1. Form M: L_m(x^n) = int_0^(m-1/2) x^n + R_(m-1/2)(x^n)")
    good = True
    for m in range(0, 9):
        c = Fr(2 * m - 1, 2)
        for n in range(0, 41):
            mono = [Fr(0)] * n + [Fr(1)]
            good &= L(m, n) == c ** (n + 1) / (n + 1) + R(c, mono)
    return ok(good, "m = 0..8, n = 0..40 (exact)")


def check_lemma2():
    print("2. Lemma 2: pair weights")
    good = True
    pi_cubed_upper = Fr(3100627669, 10 ** 8)  # pi^3 < 31.00627669
    assert math.pi ** 3 < float(pi_cubed_upper)
    for d in range(1, 31):
        xs, g = pair_weights(d)
        for a in (Fr(1, 2), Fr(7, 2), Fr(-5, 2), Fr(2, 3), Fr(0)):
            for n in range(0, 2 * d + 1):
                mono = [Fr(0)] * n + [Fr(1)]
                rhs = sum(g[i] * ((a + xs[i]) ** n - (a - xs[i]) ** n) for i in range(d))
                good &= R(a, mono) == rhs
        good &= all((g[i] < 0) == (i % 2 == 0) and g[i] != 0 for i in range(d))  # sign g_i = (-1)^i, 1-based
        good &= all(abs(g[i + 1]) < abs(g[i]) for i in range(d - 1))
        for i in range(d):
            ratio = Fr(comb(2 * d - 1, d - i - 1), comb(2 * d - 1, d))
            good &= abs(g[i]) * xs[i] ** 2 * pi_cubed_upper <= ratio  # |g_i| <= ratio / (pi^3 x_i^2)
    ok(good, "identity on x^n (n <= 2d) at a = 1/2, 7/2, -5/2, 2/3, 0; signs; decrease; bound (iii); d = 1..30 (exact)")
    # the junction form of Lemma 1 at a half-integer, against L directly
    good2 = True
    for d in range(1, 13):
        xs, g = pair_weights(d)
        for M in (d + 1, 2 * d + 1):
            for k0 in range(0, M + 1):
                a = Fr(2 * k0 - 1, 2)
                for n in range(0, 2 * d + 1):
                    val = a ** (n + 1) / (n + 1) + sum(Fr(j) ** n for j in range(k0, M)) \
                        + sum(g[i] * ((a + xs[i]) ** n - (a - xs[i]) ** n) for i in range(d))
                    good2 &= val == L(M, n)
    ok(good2, "Lemma 1 with the pair weights, all junctions 0 <= k0 <= M, M = d+1 and 2d+1, d = 1..12 (exact)")
    return good and good2


def gram_interval(d, A):
    return [[Fr(A) ** (i + j + 1) / (i + j + 1) for j in range(d + 1)] for i in range(d + 1)]


def is_psd(M):
    """Exact test by symmetric elimination (a zero pivot must have a zero row)."""
    n = len(M)
    M = [row[:] for row in M]
    for k in range(n):
        if M[k][k] < 0:
            return False
        if M[k][k] == 0:
            if any(M[k][j] != 0 for j in range(k, n)):
                return False
            continue
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            if f:
                for j in range(k, n):
                    M[i][j] -= f * M[k][j]
    return True


def check_theorem_f():
    print("3. Theorem F as a matrix inequality")
    good = True
    count = 0
    for d in range(1, 10):
        xs, g = pair_weights(d)
        H = [[L(2 * d + 1, i + j) for j in range(d + 1)] for i in range(d + 1)]
        for K in range(1, d + 2):
            A = Fr(2 * d + 3 - 2 * K, 2)
            G = gram_interval(d, A)
            M = [[H[i][j] - G[i][j] for j in range(d + 1)] for i in range(d + 1)]
            for i in range(1, d + 1):
                if i % 2 == 0:
                    y = A - xs[i - 1]
                    for r in range(d + 1):
                        for s in range(d + 1):
                            M[r][s] += abs(g[i - 1]) / K * y ** (r + s)
            good &= is_psd(M)
            count += 1
    return ok(good, f"{count} pairs (d, K), d = 1..9, 1 <= K <= d+1, negative nodes included (exact)")


def legendre_values(n, s):
    P = [1.0, s]
    for k in range(1, n):
        P.append(((2 * k + 1) * s * P[k] - k * P[k - 1]) / (k + 1))
    return P[: n + 1]


def christoffel(d, A, y):
    P = legendre_values(d, 2 * y / A - 1)
    return sum((2 * k + 1) / A * P[k] ** 2 for k in range(d + 1))


def explicit_bound(d):
    """Right side of section 5(a) plus the bound of 5(b); returns (K, bound)."""
    K = int(math.floor(math.sqrt(d) / 75)) + 2
    A = d + 1.5 - K
    Hd = math.log(d) + 1
    s52, s2 = 0.44045, 0.63548
    Ta = (math.sqrt(2) * s52 * (2 * d + Hd) / (math.pi ** 4 * math.sqrt(A)) + 8 * (2 * d + Hd) / (math.pi ** 4 * A ** 2)
          + s2 / (math.pi ** 3 * A) + (d + 1) ** 2 / (math.pi ** 3 * A ** 3))
    Tb = 0.0
    if K >= 3:
        logTb = (math.sqrt(d) / 25 + 3) * math.log(2 * d) + 1.2002 * d ** 0.75 - d * math.log(4)
        Tb = math.exp(logTb) if logTb > -700 else 0.0
    return K, Ta + Tb


def check_section5():
    print("4. Section 5")
    s52 = sum((2 * j - 0.5) ** -2.5 for j in range(1, 200001)) + (2 * 200000 + 0.5) ** -1.5 / 3
    s2 = sum((2 * j - 0.5) ** -2.0 for j in range(1, 200001)) + 1 / (2 * (2 * 200000 - 0.5))
    good = ok(s52 < 0.44045 and s2 < 0.63548 and 2 * math.sqrt(2) * 0.44045 / math.pi ** 4 < 1 / 75,
              f"sigma_5/2 <= {s52:.6f} < 0.44045, sigma_2 <= {s2:.6f} < 0.63548, leading coefficient < 1/75 (float, tails by integrals)")
    worst = min((K - b, d) for d in range(86, 2000001) for K, b in [explicit_bound(d)])
    good &= ok(worst[0] > 0, f"explicit bound < K for every 86 <= d <= 2*10^6; least margin {worst[0]:.4f} at d = {worst[1]} (float)")
    # direct evaluation of T_K(d) with exact weights
    rows = []
    for d in (5, 10, 20, 40, 60, 86, 100, 120):
        xs, g = pair_weights(d)
        for K in (1, 2):
            A = d + 1.5 - K
            T = 0.0
            for i in range(2, d + 1, 2):
                y = A - float(xs[i - 1])
                T += abs(float(g[i - 1])) * christoffel(d, A, y)
            rows.append((d, K, T))
    good &= ok(all(T < K for _, K, T in rows), "T_K(d) < K by direct evaluation: "
               + ", ".join(f"T_{K}({d}) = {T:.4f}" for d, K, T in rows) + " (float)")
    return good


def check_lemmas34():
    print("5. Lemmas 3 and 4, Theorem B")
    good = True
    for d in (1, 2, 5, 17, 60, 200):
        A = d + 0.5
        Hd = sum(1.0 / k for k in range(1, d + 1))
        for step in range(1, 400):
            y = A * step / 400
            good &= christoffel(d, A, y) <= 1 / A + (2 * d + Hd) / (math.pi * math.sqrt(y * (A - y)))
        good &= abs(christoffel(d, A, 0.0) - (d + 1) ** 2 / A) < 1e-9 * (d + 1) ** 2
        for step in range(1, 171):
            u = step / 1000
            lhs = christoffel(d, A, -u * A)
            good &= lhs <= (d + 1) ** 2 / A * math.exp(6 * d * math.sqrt(u)) * (1 + 1e-12)
    ok(good, "Lemma 3 on 399 interior points and Lemma 4 for u = 0.001..0.170, d in {1, 2, 5, 17, 60, 200} (float)")
    # Bernstein's inequality as quoted from Szego, Theorem 7.3.3 (a sanity check of the citation, not a proof)
    good3 = True
    for step in range(1, 2000):
        theta = math.pi * step / 2000
        P = legendre_values(400, math.cos(theta))
        good3 &= all(math.sqrt(math.sin(theta)) * abs(P[k]) < math.sqrt(2 / (math.pi * k)) for k in range(1, 401))
    ok(good3, "(sin t)^(1/2) |P_k(cos t)| < (2/(pi k))^(1/2) for k <= 400 on 1999 angles (float)")
    good &= good3
    good2 = True
    for d in range(0, 9):
        for m in range(1, 8):
            for i in range(d + 1):
                for j in range(d + 1):
                    n = i + j
                    # L_{1-m}(x^n) by the downward shift L_{k}(q) = L_{k+1}(q) - q(k)
                    low = L(0, n) - sum(Fr(k) ** n for k in range(1 - m, 0))
                    good2 &= low == -(-1) ** n * L(m, n)
    ok(good2, "H_d(1-m) = -S H_d(m) S for d <= 8, m <= 7 (exact)")
    return good and good2


def main():
    results = [check_form_m(), check_lemma2(), check_theorem_f(), check_section5(), check_lemmas34()]
    print("ALL PASS" if all(results) else "SOME CHECK FAILED")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
