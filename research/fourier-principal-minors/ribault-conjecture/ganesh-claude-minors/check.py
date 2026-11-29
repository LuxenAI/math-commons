#!/usr/bin/env python3
"""Exact checks of README.md (Ribault's conjecture).

All arithmetic is in a prime field F_l with l = 1 (mod M), where zeta is an
element of order M and complex conjugation is zeta -> zeta^(-1).  An identity
between elements of Z[zeta_M][1/M] holds modulo every such prime. The pointwise identity uses two
primes per M. The direct triple-product and control checks use the first prime.

  1. The pointwise identity of the Theorem,
         s_E * f_(E^c)[K^c] = eps(K) * f_E[-K],
     for every pair of N-element subsets K, E of Z_M, for all 2 <= M <= MAX_M
     and 1 <= N <= M - 1, with s_E = (-1)^(sum E) * conj(det Phi) / M^(M-N) and
     eps(K) = (-1)^(sum K) * (sign of the permutation sorting -K).
  2. The conjecture itself, phi(f g h) = phi(f) phi(g) phi(h) for basis
     elements f, g, h: the product f_E1 f_E2 f_E3 is expanded in the basis
     (f_E) by exact linear algebra and phi is applied term by term.  All
     triples when the basis has at most 10 elements, 40 random triples
     otherwise, for all M <= 8.
  3. That no other choice of signs works by accident is not claimed; but the
     family s_E * zeta^(t * sum E), t in Z_M, is checked to work as well
     (Remark 2), and a wrong sign pattern is checked to fail (negative control).

Usage: python3 check.py [MAX_M]        (default 10; about a minute)
Standard library only; the random seed is fixed.
"""
import itertools
import random
import sys


def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True


def det_mod(A, l):
    n = len(A)
    A = [r[:] for r in A]
    d = 1
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c]), None)
        if piv is None:
            return 0
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d = d * A[c][c] % l
        inv = pow(A[c][c], l - 2, l)
        for r in range(c + 1, n):
            f = A[r][c] * inv % l
            if f:
                Ar, Ac = A[r], A[c]
                for j in range(c, n):
                    Ar[j] = (Ar[j] - f * Ac[j]) % l
    return d % l


def inverse_mod(A, l):
    n = len(A)
    B = [r[:] + [int(i == j) for j in range(n)] for i, r in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if B[r][c])
        B[c], B[piv] = B[piv], B[c]
        iv = pow(B[c][c], l - 2, l)
        B[c] = [x * iv % l for x in B[c]]
        for r in range(n):
            if r != c and B[r][c]:
                f = B[r][c]
                B[r] = [(x - f * y) % l for x, y in zip(B[r], B[c])]
    return [r[n:] for r in B]


def sort_sign(seq):
    s = 1
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                s = -s
    return s


def run(M, l, rng, do_triples):
    w = next(pow(g, (l - 1) // M, l) for g in range(2, 500)
             if all(pow(pow(g, (l - 1) // M, l), M // r, l) != 1 for r in range(2, M + 1) if M % r == 0 and is_prime(r)))
    zp = [pow(w, k, l) for k in range(M)]
    det_phi_conj = det_mod([[zp[(-k * e) % M] for e in range(M)] for k in range(M)], l)
    pairs = triples = family = 0
    tables = {}
    for N in range(0, M + 1):
        subs = list(itertools.combinations(range(M), N))
        tables[N] = (subs, {K: {E: det_mod([[zp[k * e % M] for e in E] for k in K], l) for E in subs} for K in subs})
    for N in range(1, M):
        subs, f = tables[N]
        _, fc = tables[M - N]
        comp = lambda S: tuple(k for k in range(M) if k not in S)
        c = det_phi_conj * pow(pow(M, M - N, l), l - 2, l) % l
        s = {E: (c if sum(E) % 2 == 0 else l - c) for E in subs}
        eps = {K: (-1) ** sum(K) * sort_sign([(-k) % M for k in K]) for K in subs}
        neg = {K: tuple(sorted((-k) % M for k in K)) for K in subs}
        for K in subs:
            Kc, nK, e = comp(K), neg[K], eps[K]
            for E in subs:
                assert s[E] * fc[Kc][comp(E)] % l == e * f[nK][E] % l, (M, N, K, E)
                pairs += 1
        if do_triples and M <= 8:
            A = [[f[K][E] for E in subs] for K in subs]              # values of the basis on the points K
            Ainv = inverse_mod(A, l)
            phi = {E: [s[E] * fc[comp(K)][comp(E)] % l for K in subs] for E in subs}      # phi(f_E) on the points K^c
            todo = list(itertools.product(subs, repeat=3)) if len(subs) <= 10 else [tuple(rng.choice(subs) for _ in range(3)) for _ in range(40)]
            for E1, E2, E3 in todo:
                prod = [f[K][E1] * f[K][E2] % l * f[K][E3] % l for K in subs]
                coef = [sum(Ainv[i][j] * prod[j] for j in range(len(subs))) % l for i in range(len(subs))]
                lhs = [sum(coef[i] * phi[E][j] for i, E in enumerate(subs)) % l for j in range(len(subs))]
                rhs = [phi[E1][j] * phi[E2][j] % l * phi[E3][j] % l for j in range(len(subs))]
                assert lhs == rhs, (M, N, E1, E2, E3)
                triples += 1
            # Remark 2: the factors s_E * zeta^(t sum E) work too; a wrong sign pattern does not
            if 2 <= len(subs) <= 40:
                for t, wrong in ((rng.randrange(1, M), False), (0, True)):
                    s2 = {E: s[E] * zp[t * sum(E) % M] % l for E in subs}
                    if wrong:
                        s2[subs[0]] = (2 * s2[subs[0]]) % l
                    phi2 = {E: [s2[E] * fc[comp(K)][comp(E)] % l for K in subs] for E in subs}
                    ok = True
                    for _ in range(25):
                        E1, E2, E3 = (rng.choice(subs) for _ in range(3))
                        prod = [f[K][E1] * f[K][E2] % l * f[K][E3] % l for K in subs]
                        coef = [sum(Ainv[i][j] * prod[j] for j in range(len(subs))) % l for i in range(len(subs))]
                        lhs = [sum(coef[i] * phi2[E][j] for i, E in enumerate(subs)) % l for j in range(len(subs))]
                        rhs = [phi2[E1][j] * phi2[E2][j] % l * phi2[E3][j] % l for j in range(len(subs))]
                        ok = ok and lhs == rhs
                    assert ok != wrong, (M, N, t, wrong)
                    family += 1
    return pairs, triples, family


def main():
    max_m = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    rng = random.Random(55007)
    tot = [0, 0, 0]
    for M in range(2, max_m + 1):
        primes, l = [], 10 ** 9 - (10 ** 9 % M) + 1
        while len(primes) < 2:
            if is_prime(l):
                primes.append(l)
            l += M
        res = [run(M, l, rng, i == 0) for i, l in enumerate(primes)]
        tot = [tot[0] + res[0][0], tot[1] + res[0][1], tot[2] + res[0][2]]
        print("M = %d: pointwise identity on %d pairs (K, E), N = 1..%d, modulo %d and %d; three-algebra property on %d triples; %d family and control checks" % (
            M, res[0][0], M - 1, primes[0], primes[1], res[0][1], res[0][2]))
    print("total: %d pairs, %d triples, %d family and control checks; all checks passed" % tuple(tot))


if __name__ == "__main__":
    main()
