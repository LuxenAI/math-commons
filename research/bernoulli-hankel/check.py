#!/usr/bin/env python3
"""Exact checks for MathOverflow 504555 (Coulombel): is H_d(2d+1) positive definite?

H_d(m) = ( B_{i+j+1}(m)/(i+j+1) )_{i,j=0..d},  L_m(x^n) := B_{n+1}(m)/(n+1).

Standard library only.  Everything below is exact rational arithmetic except the
two clearly marked float evaluations (a closed-form constant and a sanity check
of two classical integrals).

Usage:
  python3 check.py            # identities + PD checks for d <= 30 (about 15 s)
  python3 check.py 60         # PD checks for d <= 60 (about 10 min)
  python3 check.py 60 --minm  # also recompute the minimal PD integer m for each d
"""
import sys, math
from fractions import Fraction as Fr
from math import comb, lcm

NMAX = 2 * 140 + 4
B = [Fr(0)] * (NMAX + 1)
B[0] = Fr(1)
for n in range(1, NMAX + 1):                       # convention B_1 = -1/2
    B[n] = -sum(comb(n + 1, k) * B[k] for k in range(n)) / (n + 1)


def Bpoly_coeffs(n):
    """coefficients (ascending in x) of B_n(x) = sum_k C(n,k) B_k x^(n-k)"""
    c = [Fr(0)] * (n + 1)
    for k in range(n + 1):
        c[n - k] += comb(n, k) * B[k]
    return c


def ev(c, x):
    x = Fr(x); s = Fr(0)
    for a in reversed(c):
        s = s * x + a
    return s


BP = {}
def Bp(n, x):
    if n not in BP:
        BP[n] = Bpoly_coeffs(n)
    return ev(BP[n], x)


def L(n, m):
    """L_m(x^n) = B_{n+1}(m)/(n+1)"""
    return Bp(n + 1, m) / (n + 1)


def L_poly(q, m):
    """L_m applied to polynomial q (ascending coefficient list)"""
    return sum(Fr(a) * L(n, m) for n, a in enumerate(q))


def H(d, m):
    mom = [L(n, m) for n in range(2 * d + 1)]
    return [[mom[i + j] for j in range(d + 1)] for i in range(d + 1)]


def leading_minor_signs(A):
    """Fraction-free Bareiss on the integer matrix D*A (D>0 = lcm of denominators).
    Returns (all leading principal minors > 0, index of first failure)."""
    n = len(A); D = 1
    for r in A:
        for x in r:
            D = lcm(D, x.denominator)
    M = [[int(x * D) for x in r] for r in A]
    prev = 1
    for k in range(n):
        if M[k][k] <= 0:
            return False, k
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return True, n


def ldl_pd(A):
    """independent check: exact LDL^T pivots with Fractions"""
    n = len(A); M = [r[:] for r in A]
    for k in range(n):
        if M[k][k] <= 0:
            return False
        for i in range(k + 1, n):
            f = M[i][k] / M[k][k]
            for j in range(k + 1, n):
                M[i][j] -= f * M[k][j]
    return True


def pmul(a, b):
    c = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i + j] += x * y
    return c


def compose_affine(q, s, t):
    """coefficients of q(s*x + t)"""
    out = [Fr(0)]; powr = [Fr(1)]
    lin = [Fr(t), Fr(s)]
    for a in q:
        out = [ (out[i] if i < len(out) else 0) + a * (powr[i] if i < len(powr) else 0)
                for i in range(max(len(out), len(powr))) ]
        powr = pmul(powr, lin)
    return out


def check_identities(N=24):
    ok = True
    half = Fr(1, 2)
    # (1) antidifference: (B_{n+1}(x+1)-B_{n+1}(x))/(n+1) = x^n and int_0^1 B_{n+1} = 0
    for n in range(N + 1):
        c = Bpoly_coeffs(n + 1)
        shifted = compose_affine(c, 1, 1)
        diff = [(shifted[i] - c[i]) / (n + 1) for i in range(len(c))]
        target = [Fr(0)] * len(c); target[n] = Fr(1)
        integral = sum(a / (i + 1) for i, a in enumerate(c))
        ok &= (diff == target) and integral == 0
    print("(1) Delta B_{n+1}/(n+1) = x^n and int_0^1 B_{n+1} = 0, n<=%d:" % N, ok)
    # (1') H_d(m+1)-H_d(m) = v v^T, v=(m^i): L_{m+1}(x^n)-L_m(x^n) = m^n
    ok1 = all(L(n, m + 1) - L(n, m) == Fr(m) ** n for n in range(N + 1) for m in range(-5, 8))
    print("(1') L_{m+1}(x^n) - L_m(x^n) = m^n:", ok1); ok &= ok1
    # (2) probabilistic form: B_{n+1}(c+1/2) = sum_k C(n+1,k) B_k(1/2) c^{n+1-k}, B_k(1/2)=E[(iY)^k]
    ok2 = True
    for n in range(N + 1):
        for cc in [Fr(-7, 3), Fr(0), Fr(5, 2), Fr(11)]:
            lhs = Bp(n + 1, cc + half)
            rhs = sum(comb(n + 1, k) * Bp(k, half) * cc ** (n + 1 - k) for k in range(n + 2))
            ok2 &= (lhs == rhs)
    print("(2) translation formula for B_n(c+1/2):", ok2); ok &= ok2
    # (3) Abel-Plana and (M) midpoint forms, at coefficient level, using
    #     int_0^inf t^(2r-1)/(e^{2 pi t}-1) dt = |B_{2r}|/(4r),
    #     int_0^inf t^(2r-1)/(e^{2 pi t}+1) dt = (1-2^{1-2r})|B_{2r}|/(4r).
    I_minus = lambda k: abs(B[k + 1]) / (2 * (k + 1))
    I_plus = lambda k: (1 - Fr(1, 2 ** k)) * abs(B[k + 1]) / (2 * (k + 1))
    ok3 = True
    for n in range(N + 1):
        for m in [Fr(0), Fr(1), Fr(3), Fr(7, 2), Fr(9)]:
            # Im (m+it)^n = sum_{k odd} C(n,k) m^{n-k} t^k (-1)^{(k-1)/2}
            im_int = lambda I, x: sum(comb(n, k) * x ** (n - k) * (-1) ** ((k - 1) // 2) * I(k)
                                      for k in range(1, n + 1, 2))
            ap = m ** (n + 1) / (n + 1) - m ** n / 2 + 2 * im_int(I_minus, m)
            cpt = m - half
            mid = cpt ** (n + 1) / (n + 1) - 2 * im_int(I_plus, cpt)
            ok3 &= (ap == L(n, m)) and (mid == L(n, m))
    print("(3) Abel-Plana form and midpoint form (exact, given the two integrals):", ok3); ok &= ok3
    # float sanity check of the two classical integrals (Simpson rule)
    def simpson(f, a, b, n=20000):
        h = (b - a) / n
        return h / 3 * (f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n)))
    err = 0.0
    for r in range(1, 5):
        k = 2 * r - 1
        fm = lambda t: (t ** k / math.expm1(2 * math.pi * t)) if t > 0 else (1 / (2 * math.pi) if k == 1 else 0.0)
        fp = lambda t: t ** k / (math.exp(2 * math.pi * t) + 1)
        err = max(err, abs(simpson(fm, 0, 12) - float(I_minus(k))), abs(simpson(fp, 0, 12) - float(I_plus(k))))
    print("    float check of the two integrals, max error: %.1e" % err)
    # (4) zeta form: L_0(x^n) = B_{n+1}/(n+1) = -zeta(-n)  (classical; spot check zeta(-1)=-1/12, zeta(-3)=1/120)
    ok4 = (L(1, 0) == Fr(1, 12)) and (L(3, 0) == Fr(-1, 120)) and (L(0, 0) == Fr(-1, 2))
    print("(4) L_0(1),L_0(x),L_0(x^3) = -zeta(0),-zeta(-1),-zeta(-3):", ok4); ok &= ok4
    # (5) reflections: L_{1-m}(x^n) = (-1)^{n+1} L_m(x^n);
    #     L_m(q)+L_m(q(-x)) = sum_{|j|<m} q(j);  L_m(q)+L_m(q(2c-x)) = int_0^{2c} q, c=m-1/2
    ok5 = True
    for n in range(N + 1):
        for m in range(1, 9):
            ok5 &= L(n, 1 - m) == (-1) ** (n + 1) * L(n, m)
            ok5 &= L(n, m) + (-1) ** n * L(n, m) == sum(Fr(j) ** n for j in range(1 - m, m))
            c2 = 2 * (Fr(m) - half)
            q = [Fr(0)] * n + [Fr(1)]
            refl = compose_affine(q, -1, c2)
            ok5 &= L(n, m) + L_poly(refl, m) == c2 ** (n + 1) / (n + 1)
    print("(5) reflection identities about 0 and about c=m-1/2:", ok5); ok &= ok5
    return ok


def pair_weights(d):
    """g_1..g_d with R_a(q) = sum_i g_i [q(d+i) - q(d+1-i)] on P_{2d}, a = d+1/2.
    Conditions: sum_i 2 g_i (i-1/2)^{2r-1} = R_a((x-a)^{2r-1}), r = 1..d, where
    R_a((x-a)^{2r-1}) = -2 (-1)^{r-1} int_0^inf t^{2r-1} w(t) dt = -2(-1)^{r-1}(1-2^{1-2r})|B_2r|/(4r)."""
    rhs = [-2 * (-1) ** (r - 1) * (1 - Fr(1, 2 ** (2 * r - 1))) * abs(B[2 * r]) / (4 * r) for r in range(1, d + 1)]
    A = [[2 * Fr(2 * i - 1, 2) ** (2 * r - 1) for i in range(1, d + 1)] + [rhs[r - 1]] for r in range(1, d + 1)]
    n = d
    for k in range(n):
        p = next(i for i in range(k, n) if A[i][k] != 0); A[k], A[p] = A[p], A[k]
        for i in range(n):
            if i != k and A[i][k] != 0:
                f = A[i][k] / A[k][k]; A[i] = [x - f * y for x, y in zip(A[i], A[k])]
    return [A[i][n] / A[i][i] for i in range(n)]


def check_pair_identity(D=20):
    """L_{2d+1}(q) = int_0^{d+1/2} q + sum_i (1+g_i) q(d+i) - sum_i g_i q(d+1-i), all q in P_{2d};
    also report sign pattern of g and the total negative weight sum_{g_i>0} g_i."""
    ok = True; info = []
    for d in range(1, D + 1):
        g = pair_weights(d); a = Fr(2 * d + 1, 2)
        for n in range(2 * d + 1):
            rhs = a ** (n + 1) / (n + 1) + sum((1 + gi) * Fr(d + i) ** n - gi * Fr(d + 1 - i) ** n
                                               for i, gi in enumerate(g, 1))
            ok &= (rhs == L(n, 2 * d + 1))
        alt = all((gi < 0) == (i % 2 == 1) for i, gi in enumerate(g, 1))
        ok &= alt and min(g) > -1
        info.append((d, float(sum(x for x in g if x > 0))))
    print("(6) pair-weight identity at m=2d+1 exact, g_i strictly alternating (g_1<0), all g_i > -1, d<=%d:" % D, ok)
    print("    total negative weight sum_{i even} g_i at d=%d: %.5f" % info[-1])
    return ok


def check_averaged_identity(cases=((5, 3), (8, 2), (12, 4), (20, 1), (20, 5))):
    """Theorem E bookkeeping, exact: for M = 2d+K average the pair identities at junctions
    a_k = d+k+1/2 (k=0..K-1). Check L_M(x^n) = (1/K) sum_k a_k^{n+1}/(n+1) + sum_x c_x x^n (n<=2d),
    c_x >= 0 for x >= d+1 and for x = d-n with n even, and c_x >= -g_{n+1}/K for n odd.
    Also checks |g_i| strictly decreasing (needed for the alternating-sum bounds)."""
    ok = True
    for d, K in cases:
        g = pair_weights(d); M = 2 * d + K
        ok &= all(abs(g[i]) > abs(g[i + 1]) for i in range(d - 1))
        c = {}
        for k in range(K):
            for j in range(d + k + 1, M):
                c[j] = c.get(j, 0) + Fr(1, K)
            for i, gi in enumerate(g, 1):
                c[d + k + i] = c.get(d + k + i, 0) + gi / K
                c[d + k + 1 - i] = c.get(d + k + 1 - i, 0) - gi / K
        for n in range(2 * d + 1):
            rhs = sum(Fr(2 * (d + k) + 1, 2) ** (n + 1) / (n + 1) for k in range(K)) / K
            rhs += sum(cx * Fr(x) ** n for x, cx in c.items())
            ok &= (rhs == L(n, M))
        for x, cx in c.items():
            if x >= d + 1 or (d - x) % 2 == 0:
                ok &= cx >= 0
            else:
                ok &= cx >= -g[d - x] / K      # n = d-x odd, g_{n+1} = g[n]
    print("(7) averaged pair identities at m=2d+K: exact, sign pattern as in Theorem E:", ok)
    return ok


def check_left_junctions(cases=((2, 2), (3, 2), (4, 3), (6, 4), (9, 3), (12, 5), (16, 6), (20, 2), (20, 7))):
    """Theorem F bookkeeping, exact: for M = 2d+1 average the pair identities at the junctions
    a_k = d+1/2-k (k=0..K-1, K<=d+1). Left nodes may be negative. Check
    L_M(x^n) = (1/K) sum_k a_k^{n+1}/(n+1) + sum_x c_x x^n for n<=2d, and that c_x >= 0 except at
    x = d+2-K-i with i even, 2<=i<=d, where c_x >= -|g_i|/K.
    Also checks the refined bound |g_i| pi^3 x_i^2 <= C(2d-1,d-i)/C(2d-1,d) (float)."""
    from math import comb, pi
    ok = True
    for d, K in cases:
        assert 1 <= K <= d + 1
        g = pair_weights(d); M = 2 * d + 1
        c = {}
        for k in range(K):
            for j in range(d + 1 - k, M):
                c[j] = c.get(j, 0) + Fr(1, K)
            for i, gi in enumerate(g, 1):
                c[d - k + i] = c.get(d - k + i, 0) + gi / K
                c[d + 1 - k - i] = c.get(d + 1 - k - i, 0) - gi / K
        for n in range(2 * d + 1):
            rhs = sum(Fr(2 * (d - k) + 1, 2) ** (n + 1) / (n + 1) for k in range(K)) / K
            rhs += sum(cx * Fr(x) ** n for x, cx in c.items())
            ok &= (rhs == L(n, M))
        neg = {d + 2 - K - i: i for i in range(2, d + 1, 2)}
        for x, cx in c.items():
            if x in neg:
                ok &= cx >= -abs(g[neg[x] - 1]) / K
            else:
                ok &= cx >= 0
        for i in range(1, d + 1):
            ok &= abs(float(g[i - 1])) * pi ** 3 * (i - 0.5) ** 2 <= comb(2 * d - 1, d - i) / comb(2 * d - 1, d) * (1 + 1e-12)
    print("(8) left-shifted junctions at m=2d+1: exact identity, sign pattern of Theorem F, refined |g_i| bound:", ok)
    return ok


SIGMA52 = None


def sigma(s, N=200000):
    """Upper bound for sum_{j>=1} (2j-1/2)^{-s}: partial sum plus integral tail."""
    return sum((2 * j - 0.5) ** -s for j in range(1, N + 1)) + (2 * N - 0.5) ** (1 - s) / (2 * (s - 1))


def F_bound(d, K, s52, s2):
    """Theorem F: explicit upper bound for T_K(d) = sum_{i even} |g_i| Lambda_A(A - x_i), A = d+3/2-K.
    Part (a): nodes in [0,A); part (b): nodes < 0 (log of the bound returned separately)."""
    from math import pi, sqrt, log, comb
    A = d + 1.5 - K
    Hd = log(d) + 1 if d > 1 else 1.0
    a = (sqrt(2) * s52 * (2 * d + Hd) / (pi ** 4 * sqrt(A)) + 8 * (2 * d + Hd) / (pi ** 4 * A * A)
         + s2 / (pi ** 3 * A) + (d + 1) ** 2 / (pi ** 3 * A ** 3))
    if K <= 2:
        return a, float("-inf")
    u = K / A
    logb = (log(K) + K * log(2 * d) + log(4 * sqrt(d)) - d * log(4) + log((d + 1) ** 2 / A) + 6 * d * sqrt(u))
    return a, logb


def theorem_F_check(D=10 ** 6):
    """Float check, for 2<=d<=D, that the explicit bound of Theorem F is < K(d) = floor(sqrt(d)/75)+2."""
    from math import isqrt, exp
    s52, s2 = sigma(2.5), sigma(2.0)
    worst = (1e9, None); worstb = -1e9
    for d in range(2, D + 1):
        K = isqrt(d // 5625) + 2                          # = floor(sqrt(d)/75) + 2 exactly
        a, logb = F_bound(d, K, s52, s2)
        margin = K - a - (exp(logb) if logb > -700 else 0.0)
        if margin < worst[0]:
            worst = (margin, d)
        worstb = max(worstb, logb / d if logb > float("-inf") else -1e9)
    print("Theorem F (float, explicit bound, K(d)=floor(sqrt(d)/75)+2): sigma_5/2<=%.6f sigma_2<=%.6f; "
          "min margin K-T over 2<=d<=%d is %.4f at d=%d; max log(b)/d = %.3f" % (s52, s2, D, worst[0], worst[1], worstb))
    return worst[0] > 0


def S_bound(d):
    """explicit criterion of Theorem E (float): K > S(d) implies H_d(2d+K) > 0"""
    a = d + 0.5; Hd = sum(1.0 / k for k in range(1, d + 1)); s = 0.0
    for i in range(2, d + 1, 2):
        x = i - 0.5
        s += (1 / (math.pi ** 3 * x * x)) * (1 / a + (2 * d + Hd) / (math.pi * math.sqrt((d + 1 - i) * x)))
    return s


def theorem_A_constant():
    # J(k) = (2/k) int_0^inf exp(a sqrt t - b t) dt, a = 4/sqrt k, b = 2 pi - 4/k
    # closed form: int_0^inf 2u e^{a u - b u^2} du = 1/b + (a/(2b)) sqrt(pi/b) e^{a^2/(4b)} (1+erf(a/(2 sqrt b)))
    out = {}
    for k in [2.0, 2.5]:
        a = 4 / math.sqrt(k); b = 2 * math.pi - 4 / k
        I = 1 / b + (a / (2 * b)) * math.sqrt(math.pi / b) * math.exp(a * a / (4 * b)) * (1 + math.erf(a / (2 * math.sqrt(b))))
        out[k] = 2 / k * I
    print("Theorem A constant (float, closed form): J(2) = %.4f, J(5/2) = %.4f  (need < 1)" % (out[2.0], out[2.5]))


def main():
    D = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 30
    want_minm = "--minm" in sys.argv
    print("identities:", "ALL OK" if (check_identities() & check_pair_identity() & check_averaged_identity()
                                      & check_left_junctions() & theorem_F_check()) else "FAILURE")
    theorem_A_constant()
    print("Theorem E criterion S(d) (float): S(10)=%.4f S(100)=%.4f S(1000)=%.4f S(12215)=%.6f S(12216)=%.6f"
          % tuple(S_bound(x) for x in (10, 100, 1000, 12215, 12216)))
    allok = True
    minm = []
    for d in range(D + 1):
        a, _ = leading_minor_signs(H(d, 2 * d + 1))
        b, _ = leading_minor_signs(H(d, d + 1))
        if d <= 12:   # independent LDL^T cross-check
            assert a == ldl_pd(H(d, 2 * d + 1)) and b == ldl_pd(H(d, d + 1))
        allok &= a and b
        if want_minm:
            # m_d >= m_{d-1} (H_{d-1}(m) is a principal submatrix of H_d(m)) and
            # m_d >= (d+2)/2 (Theorem B); PD is monotone under m -> m+1, so the first
            # PD value found is the threshold.
            m = max(1, (d + 3) // 2, minm[-1] if minm else 1)
            while not leading_minor_signs(H(d, m))[0]:
                m += 1
            minm.append(m)
        if not (a and b):
            print("NOT PD at d =", d, "2d+1:", a, "d+1:", b)
    print("H_d(2d+1) and H_d(d+1) positive definite for all 0 <= d <= %d:" % D, allok)
    if want_minm:
        print("minimal PD integer m, d = 0..%d:" % D, minm)


if __name__ == "__main__":
    main()
