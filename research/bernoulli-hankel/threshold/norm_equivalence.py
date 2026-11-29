"""How close is Q(p) = L_m(p^2) to the mixed norm N_a(p) = int_0^a p^2 + sum_{j=k0}^{m-1} p(j)^2 ?

For a junction a = k0 - 1/2 the exact identity is Q = N_a + R_a (README of the parent
folder, Lemma 1).  This script computes, for m = d + 1,

  lo(k0), hi(k0) = extreme generalized eigenvalues of Q relative to N_a,
                   so lo * N_a <= Q <= hi * N_a on P_d;
  Theta(k', k)   = largest |eigenvalue| of R_{a'} relative to int_0^a p^2 (a' < a),
                   so |R_{a'}(p^2)| <= Theta * int_0^a p^2;
  mz(k', k)      = largest eigenvalue of int_{a'}^a p^2 relative to
                   (1 - Theta) int_0^{a'} p^2 + sum_{j >= k'} p(j)^2.

By the reduction lemma (threshold note), Theta * mz < 1 implies H_d(m) > 0.

The forms are assembled exactly (rationals) in the monomial basis and the eigenvalue
problems are solved in multiprecision floating point (mpmath, 200 digits).  The
output is numerical evidence, not a proof.

Usage: python norm_equivalence.py d [m]
"""
import sys
from fractions import Fraction as Fr
from math import comb

import mpmath as mp

mp.mp.dps = 200


def bernoulli(N):
    B = [Fr(1)]
    for n in range(1, N + 1):
        B.append(-sum(comb(n + 1, k) * B[k] for k in range(n)) / (n + 1))
    return B


def to_mp(M):
    n = len(M)
    A = mp.matrix(n, n)
    for i in range(n):
        for j in range(n):
            A[i, j] = mp.mpf(M[i][j].numerator) / mp.mpf(M[i][j].denominator)
    return A


def gen_eigs(A, Bm):
    """Eigenvalues of A relative to the positive definite form Bm."""
    Lc = mp.cholesky(Bm)
    Li = mp.inverse(Lc)
    C = Li * A * Li.T
    C = (C + C.T) / 2
    return mp.eigsy(C, eigvals_only=True)


def main():
    d = int(sys.argv[1])
    m = int(sys.argv[2]) if len(sys.argv) > 2 else d + 1
    B = bernoulli(2 * d + 2)
    n = d + 1
    mom = [Fr(sum(j ** e for j in range(m))) + B[e + 1] / (e + 1) if e else Fr(2 * m - 1, 2) for e in range(2 * d + 1)]
    H = [[mom[i + j] for j in range(n)] for i in range(n)]

    def leb(lo, hi):
        return [[(Fr(hi) ** (i + j + 1) - Fr(lo) ** (i + j + 1)) / (i + j + 1) for j in range(n)] for i in range(n)]

    def comb_form(k0, k1):
        return [[Fr(sum(x ** (i + j) for x in range(k0, k1))) if i + j else Fr(k1 - k0) for j in range(n)] for i in range(n)]

    def add(*Ms, coef=None):
        coef = coef or [1] * len(Ms)
        return [[sum(c * M[i][j] for c, M in zip(coef, Ms)) for j in range(n)] for i in range(n)]

    Hm = to_mp(H)
    print(f"d = {d}, m = {m}")
    print("junction k0, k0/d, lo, hi   (lo * N_a <= Q <= hi * N_a)")
    ks = sorted(set([1, 2] + [round(f * d) for f in (0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 0.85, 0.9)] + [m - 1, m]))
    for k0 in ks:
        if not 1 <= k0 <= m:
            continue
        a = Fr(2 * k0 - 1, 2)
        N = add(leb(0, a), comb_form(k0, m))
        E = gen_eigs(Hm, to_mp(N))
        print(f"  {k0:4d} {k0 / d:5.2f}  {mp.nstr(E[0], 6):>12s} {mp.nstr(E[n - 1], 6):>12s}")
    print("pairs k' < k: Theta, mz, Theta * mz")
    for fp, f in ((0.3, 0.6), (0.35, 0.7), (0.4, 0.8), (0.45, 0.9), (0.5, 0.9), (0.5, 1.0)):
        kp, k = max(1, round(fp * d)), round(f * d)
        ap, a = Fr(2 * kp - 1, 2), Fr(2 * k - 1, 2)
        # R_{a'} = Q - N_{a'}
        Rp = add(H, leb(0, ap), comb_form(kp, m), coef=[1, -1, -1])
        E = gen_eigs(to_mp(Rp), to_mp(leb(0, a)))
        theta = max(abs(E[0]), abs(E[n - 1]))
        low = mp.nstr(-E[0], 5)  # sup of -R_{a'} / int_0^a p^2, the side the lemma uses
        if theta >= 1:
            print(f"  k' = {kp} ({kp / d:.2f} d), k = {k} ({k / d:.2f} d): Theta = {mp.nstr(theta, 5)} >= 1 (one-sided {low}), lemma not applicable")
            continue
        thf = Fr(int(theta * 10 ** 6) + 1, 10 ** 6)
        denom = add(leb(0, ap), comb_form(kp, m), coef=[1 - thf, 1])
        E2 = gen_eigs(to_mp(leb(ap, a)), to_mp(denom))
        mz = E2[n - 1]
        print(f"  k' = {kp} ({kp / d:.2f} d), k = {k} ({k / d:.2f} d): Theta = {mp.nstr(theta, 5)} (one-sided {low}), mz = {mp.nstr(mz, 5)}, product = {mp.nstr(theta * mz, 5)}")


if __name__ == "__main__":
    main()
