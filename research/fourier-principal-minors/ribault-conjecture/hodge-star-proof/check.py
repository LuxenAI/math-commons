#!/usr/bin/env python3
"""Checks for README.md: Ribault's maps are the Hodge stars of the reflections.

For t in Z/M the map star_t is built only from its action on points. The
B_t-dual of delta_k is delta_(t-k), so the lemma of README.md gives, for every
sorted N-subset K,

    star_t(delta_(t-k_1) ^ ... ^ delta_(t-k_N)) = sgn(K, K^c) delta_(K^c).

This is a signed permutation of point coordinates, so it preserves triple
products. The script checks part 1 of the theorem against it:

  (1) star_t f_E = zeta^(t sum E) s_E f_(E^c) with s_E = sgn(E, E^c) M^N / det Phi,
      for every N-subset E, every t in Z/M, all 2 <= M <= MAX_M and 1 <= N < M,
      where f_E[K] = det(zeta^(k_i e_j)) is computed as a minor of Phi;
  (2) sgn(E, E^c) = (-1)^(sum E - N(N-1)/2) and
      s_E = (-1)^(N(N-1)/2) (-1)^(sum E) det(Phi_-) / M^(M-N), Phi_- = (zeta^(-ke)),
      which matches the factors of ../ganesh-claude-minors and ../factor-classification;
  (3) the conjecture itself, from the Fourier side only: for random f, g, h,
      phi(fgh) = phi(f) phi(g) phi(h), where phi multiplies the f_E-coordinate
      by a_E = zeta^(t sum E) s_E and fgh is expanded in the f_E by solving a
      linear system; all t, M <= 8, three random triples per (M, N, t);
  (4) a negative control: multiplying one a_E by 2 makes (3) fail.

Fields: two primes l = 1 (mod M) near 10^9, with zeta of order exactly M, and
the complex numbers for M <= 7 (tolerance 1e-9, relative). Checks (3) and (4)
use the first prime only.

Usage: python3 check.py [MAX_M]     (default 10; about ten seconds)
Standard library only; the random seed is fixed.
"""
import cmath
import random
import sys
from itertools import combinations


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def prime_factors(n):
    return [q for q in range(2, n + 1) if n % q == 0 and is_prime(q)]


def sort_sign(seq):
    """Sign of the permutation that sorts a list of distinct numbers."""
    s = 1
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                s = -s
    return s


class ModP:
    def __init__(self, M, l):
        self.l = l
        for a in range(2, l):
            z = pow(a, (l - 1) // M, l)
            if all(pow(z, M // q, l) != 1 for q in prime_factors(M)):
                self.zeta = z
                break
        assert pow(self.zeta, M, l) == 1
        self.name = f"F_{l}"

    def z(self, k):
        return pow(self.zeta, k % (self.l - 1), self.l)

    def r(self, x):
        return x % self.l

    def inv(self, x):
        return pow(x, self.l - 2, self.l)

    def size(self, x):
        return 1 if x % self.l else 0

    def eq(self, x, y):
        return (x - y) % self.l == 0


class Cplx:
    def __init__(self, M):
        self.M = M
        self.name = "C"

    def z(self, k):
        return cmath.exp(2j * cmath.pi * (k % self.M) / self.M)

    def r(self, x):
        return x

    def inv(self, x):
        return 1 / x

    def size(self, x):
        return abs(x)

    def eq(self, x, y):
        return abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y))


def det(A, F):
    A = [row[:] for row in A]
    n, d = len(A), 1
    for c in range(n):
        p = max(range(c, n), key=lambda r: F.size(A[r][c]))
        if F.size(A[p][c]) == 0:
            return 0
        if p != c:
            A[c], A[p], d = A[p], A[c], -d
        d = F.r(d * A[c][c])
        inv = F.inv(A[c][c])
        for r in range(c + 1, n):
            m = F.r(A[r][c] * inv)
            for j in range(c, n):
                A[r][j] = F.r(A[r][j] - m * A[c][j])
    return F.r(d)


def solve(A, b, F):
    """Solve A x = b for square invertible A."""
    n = len(A)
    A = [A[i][:] + [b[i]] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: F.size(A[r][c]))
        A[c], A[p] = A[p], A[c]
        inv = F.inv(A[c][c])
        A[c] = [F.r(x * inv) for x in A[c]]
        for r in range(n):
            if r != c and F.size(A[r][c]):
                m = A[r][c]
                A[r] = [F.r(x - m * y) for x, y in zip(A[r], A[c])]
    return [A[i][n] for i in range(n)]


def setup(M, F):
    """Minors f_E[K] for all subset sizes, and det Phi, det Phi_-."""
    minors = {}
    for n in range(M + 1):
        subs = list(combinations(range(M), n))
        minors[n] = {E: {K: det([[F.z(k * e) for e in E] for k in K], F) for K in subs}
                     for E in subs}
    det_phi = det([[F.z(k * e) for e in range(M)] for k in range(M)], F)
    det_phi_minus = det([[F.z(-k * e) for e in range(M)] for k in range(M)], F)
    return minors, det_phi, det_phi_minus


def comp(S, M):
    return tuple(x for x in range(M) if x not in S)


def factors(M, N, t, F, det_phi):
    out = {}
    for E in combinations(range(M), N):
        s = F.r(sort_sign(E + comp(E, M)) * M ** N * F.inv(det_phi))
        out[E] = F.r(F.z(t * sum(E)) * s)
    return out


def check_parts_1_2(M, F, minors, det_phi, det_phi_minus):
    cases = 0
    for N in range(1, M):
        subs = list(combinations(range(M), N))
        for t in range(M):
            # star_t on points: delta_Kp -> sign * delta_L
            point_map = {}
            for Kp in subs:
                ks = [(t - k) % M for k in Kp]
                K = tuple(sorted(ks))
                point_map[Kp] = (sort_sign(ks) * sort_sign(K + comp(K, M)), comp(K, M))
            a = factors(M, N, t, F, det_phi)
            for E in subs:
                Ec = comp(E, M)
                image = {L: F.r(sgn * minors[N][E][Kp]) for Kp, (sgn, L) in point_map.items()}
                assert all(F.eq(image[L], F.r(a[E] * minors[M - N][Ec][L])) for L in image), \
                    (F.name, M, N, t, E)
                cases += 1
                if t == 0:
                    shuffle = sort_sign(E + Ec)
                    assert shuffle == (-1) ** ((sum(E) - N * (N - 1) // 2) % 2)
                    ganesh = F.r((-1) ** (sum(E) % 2) * det_phi_minus * F.inv(F.r(M ** (M - N))))
                    assert F.eq(a[E], F.r((-1) ** (N * (N - 1) // 2 % 2) * ganesh)), (F.name, M, N, E)
    return cases


def triple_test(M, N, a, F, minors, rng):
    """True if phi(fgh) = phi(f)phi(g)phi(h) for one random triple."""
    subs = list(combinations(range(M), N))
    cosubs = list(combinations(range(M), M - N))
    A = [[minors[N][E][K] for E in subs] for K in subs]  # point values of the basis

    def rand_coeffs():
        if isinstance(F, ModP):
            return [rng.randrange(F.l) for _ in subs]
        return [complex(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in subs]

    def values(c):
        return [F.r(sum(A[i][j] * c[j] for j in range(len(subs)))) for i in range(len(subs))]

    def phi(c):
        return [F.r(sum(c[j] * a[E] * minors[M - N][comp(E, M)][L] for j, E in enumerate(subs)))
                for L in cosubs]

    cs = [rand_coeffs() for _ in range(3)]
    vals = [values(c) for c in cs]
    product = [F.r(x * y * z) for x, y, z in zip(*vals)]
    lhs = phi(solve(A, product, F))
    images = [phi(c) for c in cs]
    rhs = [F.r(x * y * z) for x, y, z in zip(*images)]
    return all(F.eq(x, y) for x, y in zip(lhs, rhs))


def main():
    max_m = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    rng = random.Random(55007)
    total = triples = controls = 0
    for M in range(2, max_m + 1):
        primes, l = [], 10 ** 9 - (10 ** 9 % M) + 1
        while len(primes) < 2:
            if is_prime(l):
                primes.append(l)
            l += M
        fields = [ModP(M, p) for p in primes] + ([Cplx(M)] if M <= 7 else [])
        line = []
        for i, F in enumerate(fields):
            minors, det_phi, det_phi_minus = setup(M, F)
            cases = check_parts_1_2(M, F, minors, det_phi, det_phi_minus)
            total += cases
            line.append(f"{F.name}: {cases}")
            if i == 0 and M <= 8:
                for N in range(1, M):
                    for t in range(M):
                        a = factors(M, N, t, F, det_phi)
                        for _ in range(3):
                            assert triple_test(M, N, a, F, minors, rng), (M, N, t)
                            triples += 1
                    bad = factors(M, N, 0, F, det_phi)
                    E0 = next(iter(bad))
                    bad[E0] = F.r(2 * bad[E0])
                    assert not triple_test(M, N, bad, F, minors, rng), ("control passed", M, N)
                    controls += 1
        print(f"M = {M}: part 1 and 2 cases (N, t, E) per field: " + ", ".join(line))
    print(f"\nParts 1 and 2: {total} cases (N, t, E, field), all pass.")
    print(f"Conjecture from the Fourier side: {triples} random triples, all pass.")
    print(f"Negative controls (one factor doubled): {controls}, all fail as they should.")


if __name__ == "__main__":
    main()
