"""Independent numerical checks of the claims added in PR 161 (exact arithmetic).

Uses this folder's own field arithmetic (witness.Field, polynomials modulo
Phi_N) and shortness test (core.is_minimal), not the PR's trace code.

  1. Conductor, field degree and deficiency of every example in
     exact-symmetry/examples.py, and length where it is cheap to certify.
  2. Five-root classification: for B = (sqrt(-7) + sqrt(5))/2 and twists
     zeta_n^k (n <= 44 with ambient order <= 4000, two values of k), deficiency 12 holds exactly when 4 | n and
     gcd(n, 35) = 1, and then the conductor is 35 n.
  3. The 5+1 row: x = eps*B + rho with ord(eps) = n in {4, 8, 12},
     ord(rho) = m <= 30 (ambient order at most 4000, two choices of rho);
     deficiency 12 exactly when gcd(nm, 35) = 1 and
     v2(m) < v2(n), with conductor 35 lcm(n, m) in canonical form.
  4. Sharp family alpha_n = i xi B, n = 7, 11, 13: deficiency 8, conductor
     60 n; shortest (by core.is_minimal) for n = 7, 11.
"""

import sys
from math import gcd

from core import is_minimal
from cyclo import MINUS_ONE, L0, root_p
from witness import Field


def lcm(a, b):
    return a * b // gcd(a, b)


def canonical(c):
    return c // 2 if c % 4 == 2 else c


_FIELDS = {}


def field(N):
    if N not in _FIELDS:
        _FIELDS[N] = Field(N)
    return _FIELDS[N]


def invariants(N, exps):
    """(conductor, degree of Q(x), deficiency) for x = sum zeta_N^e."""
    F = field(N)
    exps = [e % N for e in exps]
    a = F.vec(exps)
    units = [t for t in range(1, N) if gcd(t, N) == 1]
    H = {t for t in units if F.vec(F.act(t, exps)) == a}
    divisors = [d for d in range(1, N + 1) if N % d == 0]
    cond = next(d for d in divisors if all(t in H for t in units if (t - 1) % d == 0))
    degree = len(units) // len(H)
    phi_c = sum(1 for i in range(cond) if gcd(i, cond) == 1)
    return canonical(cond), degree, phi_c // degree


def v2(m):
    k = 0
    while m % 2 == 0:
        m //= 2
        k += 1
    return k


def b_exponents(N):
    """(sqrt(-7)+sqrt(5))/2 = eta7 + 1 + theta5 = z7 + z7^2 + z7^4 - z5^2 - z5^3,
    as exponents of zeta_N (35 | N, 2 | N)."""
    z7, z5, m1 = N // 7, N // 5, N // 2
    return [z7, 2 * z7, 4 * z7, m1 + 2 * z5, m1 + 3 * z5]


def check_examples():
    print("1. examples of exact-symmetry/examples.py")
    rows = [("five-term-component", 140, [5, 7, 45, 63, 125], (140, 4, 12)),
            ("5+1", 140, [5, 7, 45, 63, 125, 0], (140, 4, 12)),
            ("4+2", 420, [175, 165, 225, 345, 84, 336], (420, 8, 12)),
            ("4+1+1", 924, [385, 363, 495, 759, 84, 840], (924, 20, 12)),
            ("3+3", 420, [175, 189, 21, 60, 120, 240], (420, 8, 12)),
            ("3+1+1+1", 780, [325, 351, 39, 60, 180, 540], (780, 16, 12)),
            ("single-coset", 420, [2 * e + 135 for e in (5, 35, 42, 168, 54, 96)], (420, 12, 8))]
    ok = True
    for name, N, exps, expected in rows:
        got = invariants(N, exps)
        ok &= got == expected
        print(f"   {name:20s} N={N:4d} (conductor, degree, deficiency) = {got}  expected {expected}")
    return ok


def check_twists():
    print("2. twists of B = (sqrt(-7)+sqrt(5))/2")
    ok = True
    for n in range(1, 45):
        N = lcm(70, n)
        if N > 4000:
            continue
        for k in ([k for k in range(n) if gcd(k, n) == 1] or [0])[:2]:
            eps = (N // n) * k
            x = [(eps + e) % N for e in b_exponents(N)]
            c, deg, d = invariants(N, x)
            predicted = (n % 4 == 0 and gcd(n, 35) == 1)
            if (d == 12) != predicted or (predicted and c != canonical(35 * n)):
                ok = False
                print("   MISMATCH", n, k, c, deg, d)
    print("   n = 1..44 (N <= 4000), two primitive twists each: criterion holds" if ok else "   criterion FAILED")
    return ok


def check_five_plus_one():
    print("3. the 5+1 row eps*B + rho")
    ok = True
    tested = 0
    for n in (4, 8, 12):
        for m in range(1, 31):
            N = lcm(lcm(140, n), lcm(m, 2))
            if N > 4000:
                continue
            eps = N // n
            for j in ([j for j in range(m) if gcd(j, m) == 1] or [0])[:2]:
                rho = (N // m) * j
                x = [(eps + e) % N for e in b_exponents(N)] + [rho]
                c, deg, d = invariants(N, x)
                predicted = gcd(n * m, 35) == 1 and v2(m) < v2(n)
                tested += 1
                if (d == 12) != predicted or (predicted and c != canonical(35 * lcm(n, m))):
                    ok = False
                    print("   MISMATCH", n, m, j, c, d)
    print(f"   {tested} cases: criterion and conductor formula hold" if ok else "   FAILED")
    return ok


def check_family():
    print("4. sharp family alpha_n = i * xi * B")
    ok = True
    for n in (7, 11, 13):
        N = 60 * n
        v, z = N // 6, N // 5
        w = N - N // n  # zeta_n^-1
        xi_i = N // (2 * n) + N // 4
        terms = [v, z, -z, w + v, w + 2 * z, w - 2 * z]
        x = [(xi_i + t) % N for t in terms]
        c, deg, d = invariants(N, x)
        good = (c, d) == (60 * n, 8)
        line = f"   n = {n}: (conductor, degree, deficiency) = {(c, deg, d)}"
        if n in (7, 11):
            # B's terms are products of zeta_6, zeta_5^{+-1,+-2}, zeta_n^{-1}: build directly
            v_ = (MINUS_ONE + root_p(3, 2)) % L0
            w_ = root_p(n, n - 1)
            X = [v_, root_p(5, 1), root_p(5, 4), (w_ + v_) % L0,
                 (w_ + root_p(5, 2)) % L0, (w_ + root_p(5, 3)) % L0]
            short = is_minimal(X)
            good &= short
            line += f", shortest: {short}"
        ok &= good
        print(line)
    return ok


def main():
    results = [check_examples(), check_twists(), check_five_plus_one(), check_family()]
    print("ALL PASS" if all(results) else "SOME CHECK FAILED")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__" and len(sys.argv) == 1:
    main()


def check_lengths():
    """Exhaustive length certificates (witness.check: no sum of fewer N-th roots
    equals x; by Loxton's lemma a shorter presentation would lie in mu_N)."""
    from witness import check
    print("5. exact length of the new conductor-140 and conductor-420 equality examples")
    ok = check("5+1 (PR 161)", 140, [5, 7, 45, 63, 125, 0], 12)
    ok &= check("4+2 (PR 161)", 420, [175, 165, 225, 345, 84, 336], 12)
    return ok


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "--lengths":
    sys.exit(0 if check_lengths() else 1)
