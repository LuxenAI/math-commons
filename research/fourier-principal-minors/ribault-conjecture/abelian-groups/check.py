#!/usr/bin/env python3
"""Checks for README.md: Ribault's conjecture over a finite abelian group G.

G = Z_m1 x ... x Z_mr, |G| = M, characters chi_a(x) = zeta^(sum a_i x_i exp/m_i)
with zeta of order exp = lcm(m_i). All arithmetic is modulo a prime l = 1 (mod exp).
For every listed G:

  (1) Existence. For every g in G, 1 <= N < M and every N-set E of characters,
      the signed point permutation star_g (built from the dual pairs
      delta_x <-> delta_(g-x)) sends f_E to chi_E(g) sgn(E,E^c) M^N / det Phi_G f_(E^c).
  (2) Classification. The signed permutations T of N-subsets of G that are
      diagonal in the basis f_E are counted by exhaustive search. Each one gives
      the solution star_0 T, and every solution arises this way. The theorem says
      there are exactly 2M. N runs up to M/2: conjugating by star_0 matches the
      solutions for N with those for M - N.

Usage: python3 check.py            (all abelian groups of order <= 10, plus Z_12 and Z_2 x Z_6)
Standard library only. Deterministic.
"""
import sys
from itertools import combinations, product
from math import gcd

GROUPS = [(2,), (3,), (4,), (2, 2), (5,), (6,), (7,), (8,), (2, 4), (2, 2, 2),
          (9,), (3, 3), (10,), (12,), (2, 6)]


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def det(A, l):
    A = [r[:] for r in A]
    n, d = len(A), 1
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c]), None)
        if p is None:
            return 0
        if p != c:
            A[c], A[p], d = A[p], A[c], -d
        d = d * A[c][c] % l
        inv = pow(A[c][c], l - 2, l)
        for r in range(c + 1, n):
            f = A[r][c] * inv % l
            if f:
                Ar, Ac = A[r], A[c]
                for j in range(c, n):
                    Ar[j] = (Ar[j] - f * Ac[j]) % l
    return d % l


def sort_sign(seq):
    s = 1
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                s = -s
    return s


class Group:
    def __init__(self, ms):
        self.ms = ms
        self.M = 1
        self.exp = 1
        for m in ms:
            self.M *= m
            self.exp = self.exp * m // gcd(self.exp, m)
        l = 10 ** 6 - (10 ** 6 % self.exp) + 1
        while not is_prime(l):
            l += self.exp
        self.l = l
        primes = [q for q in range(2, self.exp + 1) if self.exp % q == 0 and is_prime(q)]
        for a in range(2, l):
            z = pow(a, (l - 1) // self.exp, l)
            if all(pow(z, self.exp // q, l) != 1 for q in primes):
                self.zeta = z
                break
        self.pts = list(product(*[range(m) for m in ms]))   # points and character labels
        self.index = {x: i for i, x in enumerate(self.pts)}

    def chi(self, a, x):
        e = sum(ai * xi * (self.exp // m) for ai, xi, m in zip(self.pts[a], self.pts[x], self.ms))
        return pow(self.zeta, e % self.exp, self.l)

    def minus(self, g, x):
        return self.index[tuple((gi - xi) % m for gi, xi, m in zip(self.pts[g], self.pts[x], self.ms))]

    def minors(self, N):
        l, subs = self.l, list(combinations(range(self.M), N))
        return subs, {E: {K: det([[self.chi(e, k) for e in E] for k in K], l) for K in subs} for E in subs}


def check_existence(G):
    l, M = G.l, G.M
    det_phi = det([[G.chi(e, x) for e in range(M)] for x in range(M)], l)
    tables = {N: G.minors(N) for N in range(1, M)}
    cases = 0
    for N in range(1, M):
        subs, f = tables[N]
        _, f_co = tables[M - N]
        for g in range(M):
            point_map = {}
            for Kp in subs:
                ks = [G.minus(g, k) for k in Kp]
                K = tuple(sorted(ks))
                Kc = tuple(x for x in range(M) if x not in K)
                point_map[Kp] = (sort_sign(ks) * sort_sign(K + Kc), Kc)
            for E in subs:
                Ec = tuple(x for x in range(M) if x not in E)
                chi_E = 1
                for e in E:
                    chi_E = chi_E * G.chi(e, g) % l
                coef = chi_E * sort_sign(E + Ec) * pow(M, N, l) * pow(det_phi, l - 2, l) % l
                for Kp, (s, L) in point_map.items():
                    assert (s * f[E][Kp] - coef * f_co[Ec][L]) % l == 0, (G.ms, N, g, E)
                cases += 1
    return cases


def count_diagonal_signed_permutations(G, N):
    l = G.l
    subs, f = G.minors(N)
    n = len(subs)
    A = [[f[E][K] for E in subs] for K in subs]          # A[K][E] = f_E[K]
    zero = [tuple(v == 0 for v in row) for row in A]
    rows = {}
    for L, row in enumerate(A):
        rows[tuple(row)] = L
        rows[tuple((-v) % l for v in row)] = L
    order = sorted(range(n), key=lambda i: -sum(1 for v in A[i] if v))
    found = set()

    def complete(d):
        # T is determined by d: row K of T A = A D must equal +-(some row of A).
        used = set()
        for K in range(n):
            L = rows.get(tuple(d[E] * A[K][E] % l for E in range(n)))
            if L is None or L in used:
                return
            used.add(L)
        found.add(tuple(d[E] for E in range(n)))

    def search(depth, d, used):
        if len(d) == n:
            complete(d)
            return
        K = order[depth]
        for L in range(n):
            if L in used or zero[L] != zero[K]:
                continue
            for s in (1, l - 1):
                new, ok = {}, True
                for E in range(n):
                    a = A[K][E]
                    if a:
                        v = s * A[L][E] * pow(a, l - 2, l) % l
                        if d.get(E, v) != v:
                            ok = False
                            break
                        new[E] = v
                if ok:
                    search(depth + 1, {**d, **new}, used | {L})

    search(0, {}, frozenset())
    return len(found)


def main():
    all_ok = True
    for ms in GROUPS:
        G = Group(ms)
        cases = check_existence(G) if G.M <= 10 else None
        counts = {N: count_diagonal_signed_permutations(G, N) for N in range(1, G.M // 2 + 1)}
        ok = all(c == 2 * G.M for c in counts.values())
        all_ok &= ok
        name = " x ".join(f"Z_{m}" for m in ms)
        ex = f"existence cases {cases}" if cases is not None else "existence not run (M > 10)"
        print(f"{name:14} M = {G.M:2}  {ex:24}  solutions per N: "
              + " ".join(f"{N}:{c}" for N, c in counts.items()) + f"   expected {2 * G.M}  {'ok' if ok else 'MISMATCH'}",
              flush=True)
    print("\nAll counts equal 2|G|." if all_ok else "\nMISMATCH found.")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
