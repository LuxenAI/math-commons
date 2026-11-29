#!/usr/bin/env python3
"""P(11p) for every prime p other than 11: the exact computations of README.md.

  1. Norms of the principal minors d_T = det(zeta^(ab))_(a,b in T) of F_11, for
     one T in each orbit of the affine group of Z_11 on subsets (translation
     multiplies d_T by a root of unity, a unit multiplier maps it to a Galois
     conjugate, so the norm is constant on orbits).  Each norm is recovered by
     the Chinese remainder theorem from its residues modulo primes l = 1
     (mod 11), where it is the product of the determinants over the ten
     primitive 11th roots of unity, and is then factored.
     The union of the prime factors is the exceptional set.
  2. For every exceptional prime p other than 11: in each chart above p (an
     irreducible factor of the 11th cyclotomic polynomial modulo p), the list
     of singular subsets T of Z_11, and an exhaustive search for a covering
     chain: nested nonempty subsets, at most p of them, containing a singular
     subset of every chart.  If there is none, every index set K in
     Z_11 x Z_p has a chart in which none of its level sets is singular, and
     Theorem 3(ii) of the second-order report gives D_K != 0.
     If there is a covering chain, the other presentation Z_p x Z_11 is tried
     when p is small: if no principal minor of F_p vanishes in any chart above
     11, the same theorem gives P(11p) (ordinary lifting from base p).

Usage: python3 family11.py > family11.txt       (about a minute)
Standard library only.  so_lib.py of the second-order report supplies the
finite-field arithmetic for part 2.
"""
import os
import sys
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "second-order", "ganesh-claude-minors"))
import so_lib as so  # noqa: E402

M = 11


def is_prime(n):
    if n < 2:
        return False
    for b in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % b == 0:
            return n == b
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x in (1, n - 1):
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho(n):
    """A nontrivial factor of the composite n (Pollard rho, Brent's variant)."""
    if n % 2 == 0:
        return 2
    c = 1
    while True:
        y, r, g = 2, 1, 1
        f = lambda v: (v * v + c) % n
        while g == 1:
            x = y
            for _ in range(r):
                y = f(y)
            k = 0
            while k < r and g == 1:
                ys = y
                q = 1
                for _ in range(min(64, r - k)):
                    y = f(y)
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += 64
            r *= 2
        if g == n:
            g = 1
            while g == 1:
                ys = f(ys)
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        c += 1


def factor(n):
    out = {}
    for p in range(2, 5000):
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
        else:
            d = rho(m)
            stack += [d, m // d]
    return out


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


def canon(mask):
    best = mask
    for u in range(1, M):
        for t in range(M):
            img = 0
            for a in range(M):
                if mask >> a & 1:
                    img |= 1 << ((u * a + t) % M)
            best = min(best, img)
    return best


def covering_chain(fams, maxlen):
    """fams[i]: the singular subsets (bit masks) of chart i.  A list of nested masks,
    at most maxlen distinct ones, containing a member of every fams[i]; or None."""
    order = sorted(range(len(fams)), key=lambda i: len(fams[i]))

    def go(k, chain):
        if k == len(order):
            return chain
        for S in fams[order[k]]:
            if S in chain:
                r = go(k + 1, chain)
            elif len(chain) < maxlen and all(S & C in (S, C) for C in chain):
                r = go(k + 1, chain + [S])
            else:
                continue
            if r is not None:
                return r
        return None

    return go(0, [])


def main():
    # 1. norms
    primes, l = [], (1 << 30) - ((1 << 30) % M) + 1
    while len(primes) < 9:
        if is_prime(l):
            primes.append(l)
        l += M
    modulus = 1
    for l in primes:
        modulus *= l
    reps = sorted({canon(mask) for mask in range(1, 1 << M)})
    roots = {}
    for l in primes:
        w = next(pow(g, (l - 1) // M, l) for g in range(2, 100) if pow(g, (l - 1) // M, l) != 1)
        roots[l] = [pow(w, k, l) for k in range(M)]
    support = {}
    worst = 0
    for mask in reps:
        T = [a for a in range(M) if mask >> a & 1]
        norm = 0
        for l in primes:
            w = roots[l]
            res = 1
            for k in range(1, M):
                res = res * det_mod([[w[k * a * b % M] for b in T] for a in T], l) % l
            mi = modulus // l
            norm = (norm + res * mi * pow(mi, l - 2, l)) % modulus
        bound = float(len(T)) ** (5 * len(T))          # Hadamard: |d_T| <= |T|^(|T|/2) in each of 10 embeddings
        assert 0 < norm <= bound * 1.000001 and bound * 4 < modulus
        worst = max(worst, norm)
        for p in factor(norm):
            support.setdefault(p, []).append(T)
    exceptional = sorted(support)
    print("1. Principal minors of F_11: %d orbits of nonempty subsets under the affine group of Z_11; norms recovered modulo a product of %d primes (largest norm %d)." % (len(reps), len(primes), worst))
    print("   Prime support of the norms: %s" % exceptional)
    for p in exceptional:
        sizes = sorted({len(T) for T in support[p]})
        print("   %d divides the norm for %d orbits, subset sizes %s, e.g. T = %s" % (p, len(support[p]), sizes, support[p][0]))

    # 2. exceptional primes
    print("2. Exceptional primes other than 11: singular subsets per chart and covering chains of at most p nested subsets")
    all_ok = True
    for p in exceptional:
        if p == M:
            continue
        charts = so.charts(M, p)
        fams = []
        for ch in charts:
            fam = []
            for mask in range(1, 1 << M):
                T = [a for a in range(M) if mask >> a & 1]
                if ch.minor(T, T) < 0:
                    fam.append(mask)
            fams.append(fam)
        sizes = sorted({bin(S).count("1") for fam in fams for S in fam})
        chain = covering_chain(fams, min(p, M))
        verdict = "P(%d) holds" % (M * p) if chain is None else "not decided in this presentation"
        print("   p = %d: residue field %d^%d, %d charts; singular subsets per chart %s, sizes %s; covering chain: %s  =>  %s" % (
            p, p, charts[0].K.f, len(charts), [len(f) for f in fams], sizes,
            "none" if chain is None else [[a for a in range(M) if S >> a & 1] for S in chain], verdict))
        if chain is not None and p <= 13:
            other = so.charts(p, M)
            zeros = sum(1 for ch in other for mask in range(1, 1 << p)
                        if ch.minor([a for a in range(p) if mask >> a & 1], [a for a in range(p) if mask >> a & 1]) < 0)
            print("          other presentation, base %d above 11: residue field 11^%d, %d charts, %d principal minors of F_%d each; singular: %d  =>  %s" % (
                p, other[0].K.f, len(other), (1 << p) - 1, p, zeros, "P(%d) holds by ordinary lifting" % (M * p) if zeros == 0 else "not decided"))
            if zeros == 0:
                chain = None
        all_ok = all_ok and chain is None
    print("3. Conclusion: " + ("P(11p) holds for every prime p other than 11 (primes outside the support by lifting, the others by part 2)." if all_ok else "some exceptional prime is not decided; see part 2."))


if __name__ == "__main__":
    main()
