#!/usr/bin/env python3
"""EXACT sanity checks of the formulas in SPEC.md (Gaussian rationals, Python Fractions).

Run from anywhere:  nice -n 10 python3 -I -B check_exact.py
Every claim prints PASS/FAIL with the label EXACT. Exit status 0 iff all pass.

  X1  exact Cayley unitaries; Lemma 1: squared minors, M(mu) = |U_ij|^2, sum mu = 1,
      d_U = sum mu z = sum lambda z (generic, repeated, zero-factor spectra)
  X2  permutation matrices: mu(P_t) = delta_t, d = z_t, Gamma = p_t / S, zero iff t in T
  X3  invariances of N and S (hence Gamma): the 28,800-element group acting on (U, a, b),
      translation, complex scaling, Moebius maps, diagonal phases, conjugation, theta > 0 rescaling
  X4  degenerate high-contact strata: four equal a's (>= 24 contacts, closed form of Gamma >= 0),
      a zero factor a_0 + b_0 = 0 with 24 contacts at 0
  X5  the group: order 28,800, faithful; Burnside orbit counts (n = 4, 6-sets: 214 calibration;
      n = 5, 8-sets)
  X6  fake controls: an outside point is detected, a non-unitary matrix is rejected
"""
import sys
import time
from fractions import Fraction as Fr
from itertools import combinations
from math import comb
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spec_lib import (Q, ONE, ZERO, adj, cayley_exact, compose, d_exact, det, eye, gap_exact,  # noqa: E402
                      group_maps, inverse, is_unitary_exact, lam_exact, matmul, perms,
                      random_cayley_exact, sgn, skew_from_rationals, z_exact)

RESULTS = []


def report(ok, text):
    RESULTS.append(bool(ok))
    print(("PASS" if ok else "FAIL") + " [EXACT] " + text, flush=True)


n = 5
P = perms(n)
IDX = {s: k for k, s in enumerate(P)}


def rq(rng, num=3, den=4):
    return Q(Fr(int(rng.integers(-num, num + 1)), int(rng.integers(1, den + 1))),
             Fr(int(rng.integers(-num, num + 1)), int(rng.integers(1, den + 1))))


def gamma(z, d, theta):
    m, p, N, S, T = gap_exact(z, d, theta)
    return N, S, T, p


def minor_sq(U, K, J):
    if not K:
        return Fr(1)
    return det([[U[i][j] for j in J] for i in K]).abs2()


t0 = time.time()
rng = np.random.default_rng(20261216)

# ------------------------------------------------------------------ X1
print("== X1 Lemma 1 at exact Cayley unitaries ==")
configs = []
for seed in range(3):
    U = random_cayley_exact(n, np.random.default_rng([20261216, seed]))
    report(is_unitary_exact(U), f"seed {seed}: U U* = U* U = I")
    lam = lam_exact(U, P)
    mu = [x.re for x in lam]
    ok = True
    for k in range(0, n + 1):
        for K in combinations(range(n), k):
            for J in combinations(range(n), k):
                s = sum((lam[i] for i, sg in enumerate(P) if tuple(sorted(sg[x] for x in K)) == J), ZERO)
                if not (s.im == 0 and s.re == minor_sq(U, K, J)):
                    ok = False
    report(ok, f"seed {seed}: |det U[K,J]|^2 = sum_(s(K)=J) lambda_s for all 252 pairs (imaginary parts cancel)")
    report(sum(mu) == 1, f"seed {seed}: sum mu = 1")
    M_ok = all(sum((mu[k] for k, s in enumerate(P) if s[i] == j), Fr(0)) == U[i][j].abs2()
               for i in range(n) for j in range(n))
    report(M_ok, f"seed {seed}: M(mu)_ij = |U_ij|^2")
    report(all(abs(x) <= 1 for x in mu), f"seed {seed}: |mu_s| <= 1 ({sum(x < 0 for x in mu)} of 120 negative)")
    for kind in ("generic", "repeated", "zero-factor"):
        a = [rq(rng) for _ in range(n)]
        b = [rq(rng) for _ in range(n)]
        if kind == "repeated":
            a[1] = a[0]
            b[3] = b[2]
        if kind == "zero-factor":
            b[2] = -a[1]
        z = z_exact(a, b, P)
        d = d_exact(a, b, U)
        s1 = sum((mu[k] * z[k] for k in range(120)), ZERO)
        s2 = sum((lam[k] * z[k] for k in range(120)), ZERO)
        report(d == s1 == s2, f"seed {seed}, {kind} spectra: det(D_a + U D_b U*) = sum mu z = sum lambda z")
    configs.append((U, mu))

# ------------------------------------------------------------------ X2
print("== X2 permutation matrices ==")
a = [rq(rng) for _ in range(n)]
b = [rq(rng) for _ in range(n)]
c4 = Q(Fr(1, 3), Fr(-1, 2))
a_line = [c4, c4, c4, c4, Q(2, 1)]          # >= 24 contacts at every supporting line (X4)
theta = Q(3, -2)
for name, (aa, bb) in (("generic", (a, b)), ("four equal a", (a_line, b))):
    z = z_exact(aa, bb, P)
    N0, S0, T0, p0 = gamma(z, ZERO, theta)    # p does not depend on U
    ok_mu = ok_d = ok_g = True
    zeros = []
    for t, tau in enumerate(P):
        Pt = [[ONE if tau[i] == j else ZERO for j in range(n)] for i in range(n)]
        lam = lam_exact(Pt, P)
        if any(not (lam[k] == (ONE if k == t else ZERO)) for k in range(120)):
            ok_mu = False
        d = d_exact(aa, bb, Pt)
        if not d == z[t]:
            ok_d = False
        N, S, T, p = gamma(z, d, theta)
        if not (N == p[t] and S == S0 and N / S >= 0):
            ok_g = False
        if N == 0:
            zeros.append(t)
    report(ok_mu, f"{name}: mu(P_t) = delta_t for all 120 t")
    report(ok_d, f"{name}: d_(P_t) = z_t for all 120 t")
    report(ok_g and sorted(zeros) == sorted(T0),
           f"{name}: Gamma(P_t) = p_t / S >= 0, and Gamma(P_t) = 0 exactly for the {len(T0)} t in the contact set T")

# ------------------------------------------------------------------ X3
print("== X3 invariances ==")
U, mu = configs[0]
a = [rq(rng) for _ in range(n)]
b = [rq(rng) for _ in range(n)]
theta = Q(Fr(2, 3), Fr(5, 7))
z = z_exact(a, b, P)
d = d_exact(a, b, U)
N0, S0, T0, p0 = gamma(z, d, theta)
print(f"   reference configuration: Gamma = {float(N0 / S0):.6g}, |T| = {len(T0)}")


def act(U, a, b, alpha, beta, eps):
    """Group element: eps = 0: (P_alpha U P_beta^T, a o alpha, b o beta);
    eps = 1: the same applied after the swap (U, a, b) -> (U*, b, a)."""
    if eps:
        U, a, b = adj(U), b, a
    U2 = [[U[alpha[i]][beta[j]] for j in range(n)] for i in range(n)]
    return U2, [a[alpha[i]] for i in range(n)], [b[beta[i]] for i in range(n)]


def expected_map(alpha, beta, eps):
    """index map g with z'_s = z_{g(s)}."""
    ai, bi = inverse(alpha), inverse(beta)
    if eps == 0:
        return [IDX[compose(beta, compose(s, ai))] for s in P]
    return [IDX[compose(alpha, compose(inverse(s), bi))] for s in P]


tr = [(1, 0, 2, 3, 4), (0, 2, 1, 3, 4), (0, 1, 3, 2, 4), (0, 1, 2, 4, 3)]
ident = tuple(range(n))
cases = [(t, ident, 0) for t in tr] + [(ident, t, 0) for t in tr] + [(ident, ident, 1),
                                                                    ((2, 4, 0, 1, 3), (3, 0, 4, 2, 1), 1),
                                                                    ((4, 3, 2, 1, 0), (1, 2, 3, 4, 0), 0)]
maps_set = None
ok_all = True
for alpha, beta, eps in cases:
    U2, a2, b2 = act(U, a, b, alpha, beta, eps)
    g = expected_map(alpha, beta, eps)
    z2 = z_exact(a2, b2, P)
    mu2 = [x.re for x in lam_exact(U2, P)]
    d2 = d_exact(a2, b2, U2)
    N2, S2, T2, _ = gamma(z2, d2, theta)
    ok = (all(z2[k] == z[g[k]] for k in range(120)) and all(mu2[k] == mu[g[k]] for k in range(120))
          and d2 == d and N2 == N0 and S2 == S0)
    ok_all = ok_all and ok
report(ok_all, f"group action on (U, a, b): z' = z o g, mu' = mu o g, d' = d, N and S unchanged "
               f"({len(cases)} elements: 8 generators, the swap, 2 composites)")
GM, _ = group_maps(n)
gm_set = {tuple(r) for r in GM.tolist()}
report(all(tuple(expected_map(al, be, ep)) in gm_set for al, be, ep in cases),
       "each tested index map belongs to the group of order 28,800 used for 8-set orbits")

cshift = Q(Fr(5, 4), Fr(-2, 3))
a2 = [x + cshift for x in a]
b2 = [x - cshift for x in b]
z2, d2 = z_exact(a2, b2, P), d_exact(a2, b2, U)
report(z2 == z and d2 == d, "translation (a + c, b - c): every z_s and d unchanged")

tsc = Q(Fr(2, 3), Fr(1, 2))
t5 = ONE
for _ in range(n):
    t5 = t5 * tsc
a2 = [tsc * x for x in a]
b2 = [tsc * x for x in b]
z2, d2 = z_exact(a2, b2, P), d_exact(a2, b2, U)
th2 = theta * t5.conj()
N2, S2, _, _ = gamma(z2, d2, th2)
w = t5.abs2()
report(all(z2[k] == t5 * z[k] for k in range(120)) and d2 == t5 * d and N2 == w * N0 and S2 == w * S0,
       "scaling (t a, t b), theta' = theta conj(t)^5: z' = t^5 z, d' = t^5 d, (N, S) -> |t|^10 (N, S)")

al, be, ga = Q(1, Fr(1, 2)), Q(Fr(1, 3), 0), Q(Fr(-1, 4), Fr(1, 5))
de = (ONE + be * ga) / al                      # al de - be ga = 1
assert al * de - be * ga == ONE
a2 = [(al * x + be) / (ga * x + de) for x in a]
b2 = [(al * x - be) / (de - ga * x) for x in b]     # -b' = g(-b)
cfac = ONE
for x in a:
    cfac = cfac * (ga * x + de)
for x in b:
    cfac = cfac * (de - ga * x)
cfac = ONE / cfac
z2, d2 = z_exact(a2, b2, P), d_exact(a2, b2, U)
th2 = theta * cfac.conj()
N2, S2, _, _ = gamma(z2, d2, th2)
w = cfac.abs2()
report(all(z2[k] == cfac * z[k] for k in range(120)) and d2 == cfac * d and N2 == w * N0 and S2 == w * S0,
       "Moebius a' = g(a), -b' = g(-b), g in SL2(Q(i)): z' = c z, d' = c d with the same U, "
       "c = 1/(prod(ga a_i + de) prod(de - ga b_j)); Gamma unchanged with theta' = theta conj(c)")

ph = [Q(Fr(3, 5), Fr(4, 5)), Q(Fr(5, 13), Fr(12, 13)), Q(Fr(-8, 17), Fr(15, 17)), Q(Fr(7, 25), Fr(-24, 25)),
      Q(Fr(20, 29), Fr(21, 29))]
ph2 = [ph[(k + 2) % 5].conj() for k in range(5)]
U2 = [[ph[i] * U[i][j] * ph2[j] for j in range(n)] for i in range(n)]
mu2 = [x.re for x in lam_exact(U2, P)]
report(is_unitary_exact(U2) and mu2 == mu and d_exact(a, b, U2) == d,
       "diagonal phases U -> D1 U D2 (Pythagorean phases): mu and d unchanged")

U2 = [[x.conj() for x in row] for row in U]
a2 = [x.conj() for x in a]
b2 = [x.conj() for x in b]
z2, d2 = z_exact(a2, b2, P), d_exact(a2, b2, U2)
N2, S2, _, _ = gamma(z2, d2, theta.conj())
report(all(z2[k] == z[k].conj() for k in range(120)) and d2 == d.conj() and N2 == N0 and S2 == S0,
       "complex conjugation of (U, a, b, theta): z' = conj z, d' = conj d, N and S unchanged")

N2, S2, _, _ = gamma(z, d, theta * Q(Fr(7, 3)))
report(N2 / S2 == N0 / S0, "theta -> 7/3 theta: Gamma unchanged (Gamma is homogeneous of degree 0 in theta)")

# ------------------------------------------------------------------ X4
print("== X4 degenerate strata with many contacts ==")
cc = Q(Fr(1, 2), Fr(1, 3))
a4 = Q(-1, Fr(2, 5))
bq = [Q(1, 0), Q(Fr(-1, 2), Fr(3, 2)), Q(2, Fr(-1, 3)), Q(Fr(-3, 2), Fr(-1, 1)), Q(Fr(1, 4), Fr(5, 2))]
aq = [cc, cc, cc, cc, a4]
z = z_exact(aq, bq, P)
y = []
for k in range(n):
    v = a4 + bq[k]
    for j in range(n):
        if j != k:
            v = v * (cc + bq[j])
    y.append(v)
report(all(z[i] == y[s[4]] for i, s in enumerate(P)), "a = (c,c,c,c,a4): z_s = y_(s(4)) with y_k = (a4 + b_k) prod_(j != k)(c + b_j)")
ok = True
vals = []
for seed, (U, mu) in enumerate(configs):
    for th in (Q(1, 0), Q(Fr(-2, 3), 1), Q(0, -1), Q(3, 5)):
        d = d_exact(aq, bq, U)
        N, S, T, p = gamma(z, d, th)
        r = [(th * v).re for v in y]
        mk = min(r)
        Pk = [x - mk for x in r]
        closed = sum((U[4][k].abs2() * Pk[k] for k in range(n)), Fr(0)) / (24 * sum(Pk))
        ok = ok and (N / S == closed) and closed >= 0 and len(T) == 24 * Pk.count(0)
        vals.append(float(closed))
report(ok, f"a = (c,c,c,c,a4): Gamma = sum_k |U_4k|^2 P_k / (24 sum_k P_k) >= 0 and |T| = 24 x #argmin "
           f"(3 unitaries x 4 directions; Gamma in [{min(vals):.4g}, {max(vals):.4g}])")

# zero factor a_0 + b_0 = 0, all other factors in the sector |arg| < pi/10, so Re z > 0 off the 24 zeros
az = [Q(0), Q(1, Fr(1, 4)), Q(2, Fr(-1, 2)), Q(Fr(3, 2), Fr(1, 3)), Q(Fr(1, 2), Fr(-1, 10))]
bz = [Q(0), Q(Fr(3, 4), Fr(1, 5)), Q(1, Fr(-3, 10)), Q(Fr(5, 2), Fr(1, 2)), Q(Fr(1, 3), Fr(1, 10))]
z = z_exact(az, bz, P)
vals = []
ok = True
for U, mu in configs:
    d = d_exact(az, bz, U)
    N, S, T, p = gamma(z, d, ONE)
    ok = ok and sorted(T) == sorted(k for k, s in enumerate(P) if s[0] == 0) and N / S >= 0
    vals.append(float(N / S))
report(ok, "zero factor a_0 = b_0 = 0, other factors in |arg| < pi/10: T = {s : s(0) = 0} (24 contacts at 0) "
           f"for theta = 1, and Gamma >= 0 at 3 unitaries (values {', '.join(f'{v:.4g}' for v in vals)})")

# ------------------------------------------------------------------ X5
print("== X5 the group and Burnside counts ==")


def burnside(nn, kmax):
    """Orbit counts of k-subsets, k = 0..kmax, under the group of group_maps(nn) (Burnside)."""
    G, _ = group_maps(nn)
    order = len(G)
    distinct = len({tuple(r) for r in G.tolist()})
    total = [0] * (kmax + 1)
    for g in G.tolist():
        seen = [False] * len(g)
        poly = [1] + [0] * kmax              # prod over cycles of (1 + x^len), truncated
        for s in range(len(g)):
            if not seen[s]:
                L = 0
                t = s
                while not seen[t]:
                    seen[t] = True
                    t = g[t]
                    L += 1
                for deg in range(kmax, L - 1, -1):
                    poly[deg] += poly[deg - L]
        for k in range(kmax + 1):
            total[k] += poly[k]
    assert all(t % order == 0 for t in total)
    return order, distinct, [t // order for t in total]


o4, dist4, orb4 = burnside(4, 6)
report(o4 == 1152 and dist4 == 1152 and orb4[6] == 214,
       f"n = 4: group order {o4}, faithful ({dist4} distinct maps); orbits of 6-sets = {orb4[6]} (strata README: 214)")
o5, dist5, orb5 = burnside(5, 8)
report(o5 == 28800 and dist5 == 28800,
       f"n = 5: group order {o5}, faithful ({dist5} distinct maps on S5)")
report(orb5[8] * 28800 >= comb(120, 8),
       f"n = 5: orbits of 8-subsets of S5 = {orb5[8]} (Burnside, exact); C(120,8) = {comb(120, 8)}; "
       f"C(120,8)/28800 = {comb(120, 8) / 28800:.1f}")
print("   n = 5: orbits of k-subsets, k = 1..8: " + ", ".join(f"{k}: {orb5[k]}" for k in range(1, 9)))

# ------------------------------------------------------------------ X6
print("== X6 fake controls ==")
U, mu = configs[1]
a = [rq(rng) for _ in range(n)]
b = [rq(rng) for _ in range(n)]
z = z_exact(a, b, P)
theta = Q(1, Fr(1, 2))
m, p, N, S, T = gap_exact(z, d_exact(a, b, U), theta)
fake_d = z[T[0]] - theta.conj() * Q(Fr(1, 1000))     # step outward from a contact point
_, _, Nf, Sf, _ = gap_exact(z, fake_d, theta)
report(Nf < 0, f"a point 1/1000 beyond the supporting line is detected: N = {float(Nf):.3g} < 0")
X = [[Fr(int(v), 3) for v in row] for row in np.random.default_rng(7).integers(-3, 4, (n, n))]
Kbad = skew_from_rationals(X)
Kbad[0][1] = Kbad[0][1] + Q(Fr(1, 7))                # no longer skew-Hermitian
report(not is_unitary_exact(cayley_exact(Kbad)), "Cayley of a non-skew-Hermitian K is rejected by the exact unitarity test")

print(f"== summary: {sum(RESULTS)} PASS, {len(RESULTS) - sum(RESULTS)} FAIL, {time.time() - t0:.1f}s ==")
sys.exit(0 if all(RESULTS) else 1)
