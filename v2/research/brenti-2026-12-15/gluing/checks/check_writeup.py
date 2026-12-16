"""Exact checks of the formulas exactly as they are written in ../GLUING.md (sign conventions included).
These complement (do not replace) ../review/checks and ../stress, which test the same identities on
B-spline data.  Everything is exact (sympy rationals / Fractions).  Deterministic seed.

  E1  Wronskian rules of Lemma E, step 2:  W(phi f_0..phi f_{k-1}) = phi^k W(f)  and
      W(1, w_1..w_{k-1}) = W(w_1'..w_{k-1}').
  E2  Lemma E, step 3: det[w_i(s_l)] (w_0 = 1) equals the iterated integral over prod [s_{l-1}, s_l]
      of det[w_i'(y_l)]_{i,l>=1}.
  P1  Section 3 (Pluecker): f(i,l)g(j) = f(i,j)g(l) + f(j,l)g(i) for unsorted columns, and the sorting
      sign (-1)^{pi(x)+pi(y)} for [alpha|omega x y], (-1)^{pi(z)} for [alpha'|omega z]; any deleted row.
  C1  Lemma 4.3 (confluent expansion): det[P(b+h y_1)..P(b+h y_n), B] has no h-power below C(n,2) and
      its h^{C(n,2)} coefficient is V(y)/prod_{k<n} k! * det[P(b), P'(b), .., P^{(n-1)}(b), B].
  S1  Lemma 4.4: V(z_{!=c}) = V(z) (-1)^{c-1} / prod_{t!=c}(tau_c - tau_t)  (z = -tau),
      S := sum_c (-1)^{c-1} tau_c^{a-1} V(z_{!=c}) = det[tau^{a-1}; z^0; ..; z^{n-2}]
         = V(z) sum_c tau_c^{a-1}/prod_{t!=c}(tau_c-tau_t) = V(z) h_{a-n}(tau).
  B1  Lemma 2.1(iv): M_q(q - y) = y^{q-1}/(q-1)! for y in [0,1] (truncated powers), q <= 16.
usage: python3 -I -B check_writeup.py    (prints 'CHECK_WRITEUP: ALL OK' and exits 0 on success)"""
import itertools
import random
import sys
from fractions import Fraction as Fr
from math import comb, factorial, prod

import sympy as sp

random.seed(20261215)
t = sp.Symbol('t')
h = sp.Symbol('h')
FAIL = []


def check(name, cond):
    if not cond:
        FAIL.append(name)


def rnd_poly(deg):
    return sum(sp.Rational(random.randint(-9, 9), random.randint(1, 5)) * t ** e for e in range(deg + 1))


def wronskian(fs):
    k = len(fs)
    return sp.Matrix(k, k, lambda r, c: sp.diff(fs[c], t, r)).det()


def V(z):
    return prod((z[j] - z[i]) for i in range(len(z)) for j in range(i + 1, len(z)))


def hcomplete(r, xs):
    return sum(prod(c) for c in itertools.combinations_with_replacement(xs, r)) if r > 0 else 1


# ---------------- E1 ----------------
n_e1 = 0
for k in range(1, 5):
    for _ in range(4):
        fs = [rnd_poly(random.randint(k, k + 3)) for _ in range(k)]
        phi = rnd_poly(3) + 7
        lhs = wronskian([phi * f for f in fs])
        check("E1a", sp.expand(lhs - phi ** k * wronskian(fs)) == 0)
        ws = [sp.Integer(1)] + [rnd_poly(random.randint(k, k + 3)) for _ in range(k - 1)]
        check("E1b", sp.expand(wronskian(ws) - wronskian([sp.diff(w, t) for w in ws[1:]])) == 0)
        n_e1 += 1

# ---------------- E2 ----------------
n_e2 = 0
for m in (2, 3, 4):
    for _ in range(3):
        ws = [sp.Integer(1)] + [rnd_poly(random.randint(m, m + 2)) for _ in range(m - 1)]
        s = sorted(set(sp.Rational(random.randint(-30, 30), 7) for _ in range(3 * m)))[:m]
        if len(s) < m:
            continue
        lhs = sp.Matrix(m, m, lambda i, l: ws[i].subs(t, s[l])).det()
        ys = sp.symbols(f'y1:{m}')
        integrand = sp.Matrix(m - 1, m - 1, lambda i, l: sp.diff(ws[i + 1], t).subs(t, ys[l])).det()
        val = sp.expand(integrand)
        for l in range(m - 1):
            val = sp.integrate(val, (ys[l], s[l], s[l + 1]))
        check("E2", sp.simplify(lhs - val) == 0)
        n_e2 += 1

# ---------------- P1 ----------------
n_p1 = 0
for m in range(3, 8):
    for _ in range(40):
        pts = sorted(random.sample(range(1, 60), m + 1))
        cols = {p: [random.randint(-6, 6) for _ in range(m)] for p in pts}
        drop = random.randrange(m)
        pos = sorted(random.sample(range(m + 1), 3))
        i, j, l = (pts[q] for q in pos)
        omega = [p for p in pts if p not in (i, j, l)]

        def full(ps):  # [alpha | ps] with columns in the order given
            return sp.Matrix([[cols[p][r] for p in ps] for r in range(m)]).det()

        def red(ps):  # [alpha' | ps], row `drop` deleted
            return sp.Matrix([[cols[p][r] for p in ps] for r in range(m) if r != drop]).det()

        f = lambda u, v: full(omega + [u, v])
        g = lambda w: red(omega + [w])
        check("P1-unsorted", f(i, l) * g(j) == f(i, j) * g(l) + f(j, l) * g(i))
        pi = lambda u: sum(1 for w in omega if w > u)
        for (u, v) in ((i, l), (i, j), (j, l)):
            check("P1-sign2", full(sorted(omega + [u, v])) == (-1) ** (pi(u) + pi(v)) * f(u, v))
        for w in (i, j, l):
            check("P1-sign1", red(sorted(omega + [w])) == (-1) ** pi(w) * g(w))
        S = lambda ps: sorted(ps)
        check("P1-sorted", full(S(omega + [i, l])) * red(S(omega + [j])) ==
              full(S(omega + [i, j])) * red(S(omega + [l])) + full(S(omega + [j, l])) * red(S(omega + [i])))
        n_p1 += 1

# ---------------- C1 ----------------
n_c1 = 0
for n in range(0, 5):
    for N in range(1, 3):
        for _ in range(3):
            dim = n + N
            b = sp.Rational(random.randint(-5, 5), random.randint(1, 3))
            P = [rnd_poly(random.randint(n + 1, n + 5)) for _ in range(dim)]
            Bm = [[sp.Rational(random.randint(-9, 9), random.randint(1, 4)) for _ in range(N)] for _ in range(dim)]
            ys = sorted(set(sp.Rational(random.randint(-20, 20), random.randint(1, 6)) for _ in range(n + 4)))[:n]
            while len(ys) < n:
                ys = sorted(set(ys + [sp.Rational(random.randint(-40, 40), 3)]))[:n]
            Mat = sp.Matrix(dim, dim, lambda r, c: P[r].subs(t, b + h * ys[c]) if c < n else Bm[r][c - n])
            D = sp.Poly(sp.expand(Mat.det()), h)
            e = comb(n, 2)
            coeffs = {mon[0]: cf for mon, cf in zip(D.monoms(), D.coeffs())}
            low_ok = all(coeffs.get(k, 0) == 0 for k in range(e))
            Hm = sp.Matrix(dim, dim, lambda r, c: sp.diff(P[r], t, c).subs(t, b) if c < n else Bm[r][c - n])
            pred = V(ys) / prod(factorial(k) for k in range(n)) * Hm.det()
            check("C1", low_ok and sp.simplify(coeffs.get(e, 0) - pred) == 0)
            n_c1 += 1

# ---------------- S1 ----------------
n_s1 = 0
for n in range(1, 7):
    for a in range(n, n + 9):
        for _ in range(2):
            tau = sorted(set(Fr(random.randint(1, 60), random.randint(1, 9)) for _ in range(n + 5)), reverse=True)[:n]
            if len(tau) < n:
                continue
            z = [-x for x in tau]
            Vz = V(z)
            ok = True
            for c in range(n):
                zc = [z[k] for k in range(n) if k != c]
                ok &= V(zc) == Vz * (-1) ** c / prod(tau[c] - tau[k] for k in range(n) if k != c)  # c is 0-based
            S = sum((-1) ** c * tau[c] ** (a - 1) * V([z[k] for k in range(n) if k != c]) for c in range(n))
            A = sp.Matrix([[sp.Rational(x.numerator, x.denominator) ** (a - 1) for x in tau]] +
                          [[sp.Rational(x.numerator, x.denominator) ** r for x in z] for r in range(n - 1)])
            pf = sum(tau[c] ** (a - 1) / prod(tau[c] - tau[k] for k in range(n) if k != c) for c in range(n))
            ok &= sp.Rational(S.numerator, S.denominator) == A.det()
            ok &= S == Vz * pf
            ok &= pf == hcomplete(a - n, tau)
            ok &= (a - n < 0) or (S > 0)
            check("S1", ok)
            n_s1 += 1


# ---------------- B1 ----------------
def M_trunc(q, x):  # truncated-power formula, independent of the referee/stress code
    return sum((-1) ** i * comb(q, i) * (max(x - i, 0) ** (q - 1) if q > 1 else (1 if x - i >= 0 else 0))
               for i in range(q + 1)) / Fr(factorial(q - 1))


n_b1 = 0
for q in range(2, 17):
    for _ in range(6):
        y = Fr(random.randint(0, 1000), 1000)
        check("B1", M_trunc(q, q - y) == y ** (q - 1) / factorial(q - 1) == M_trunc(q, y))
        n_b1 += 1

print(f"E1 Wronskian rules: {n_e1} cases; E2 Lemma E column-difference/integral identity: {n_e2} cases")
print(f"P1 Pluecker (unsorted form + sorting signs + sorted form, random deleted row): {n_p1} cases")
print(f"C1 confluent expansion lemma: {n_c1} cases; S1 S-identity chain: {n_s1} cases; B1 end pieces: {n_b1} cases")
if FAIL:
    print("FAILURES:", sorted(set(FAIL)))
    sys.exit(1)
print("CHECK_WRITEUP: ALL OK")
