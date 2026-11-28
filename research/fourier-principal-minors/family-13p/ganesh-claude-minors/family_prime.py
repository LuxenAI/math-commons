#!/usr/bin/env python3
"""The family M p for a prime base M (default 13): the exact computations of README.md.

  1. For one subset T in each orbit of the affine group of Z_M, the principal
     minor d_T of F_M as an exact polynomial g_T(x) modulo x^M - 1 (d_T is its
     value at zeta), and its norm.  Both come from the values det(w^(kab))
     modulo primes l = 1 (mod M), by interpolation and the Chinese remainder
     theorem, with explicit bounds.  For T' = uT + t one has
     d_T' = (root of unity) * g_T(zeta^(u^2)).
     The union of the prime factors of the norms is the exceptional set.
  2. For every exceptional prime p other than M and every chart (irreducible
     factor h of the M-th cyclotomic polynomial modulo p): the subsets
     singular in that chart, read off from g_T(x^(u^2)) modulo (p, h).
     Then an exact dynamic programme decides whether a covering chain exists:
     nested nonempty subsets, at most min(p, M) of them, containing a singular
     subset of every chart.  No covering chain gives P(M p) by Theorem 3(ii)
     of the second-order report.  If there is one and p <= 11, the other
     presentation (base p above M) is tried by a full scan of F_p.

Usage: python3 family_prime.py [M] > family13.txt       (M = 13: about a minute)
Standard library only; so_lib.py of the second-order report supplies the
factorisation of cyclotomic polynomials and, for the cross-checks and the
other presentation, finite-field determinants.
"""
import os
import random
import sys
from math import factorial, gcd, log2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "second-order", "ganesh-claude-minors"))
import so_lib as so  # noqa: E402

M = int(sys.argv[1]) if len(sys.argv) > 1 else 13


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


def rho(n, c):
    y, r, g, x, ys = 2, 1, 1, 2, 2
    while g == 1:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            q = 1
            for _ in range(min(128, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += 128
        r *= 2
    if g == n:
        g = 1
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
    return g


def factor(n):
    out = {}
    for p in range(2, 20000):
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
    stack = [n] if n > 1 else []
    while stack:
        m = stack.pop()
        if is_prime(m):
            out[m] = out.get(m, 0) + 1
            continue
        c = 1
        while True:
            d = rho(m, c)
            if d != m:
                break
            c += 1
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


def image(mask, u, t):
    img = 0
    for a in range(M):
        if mask >> a & 1:
            img |= 1 << ((u * a + t) % M)
    return img


def crt(residues, primes):
    modulus = 1
    for l in primes:
        modulus *= l
    x = 0
    for r, l in zip(residues, primes):
        mi = modulus // l
        x = (x + r * mi * pow(mi, l - 2, l)) % modulus
    return x, modulus


def covering_chain(cover, n_charts, maxlen):
    """cover: singular subset (bit mask) -> bit mask of the charts in which it is
    singular.  True if nested subsets, at most maxlen, cover all charts.  Dynamic
    programme over the subsets by size: for every subset S, the least length of a
    chain with top S, for each set of charts such a chain can cover."""
    full = (1 << n_charts) - 1
    sets = sorted(cover, key=lambda S: bin(S).count("1"))
    best = {}
    for i, S in enumerate(sets):
        table = {cover[S]: 1}
        for R in sets[:i]:
            if R != S and R & S == R:
                for m, ln in best[R].items():
                    m2 = m | cover[S]
                    if ln + 1 < table.get(m2, 99):
                        table[m2] = ln + 1
        best[S] = table
        if table.get(full, 99) <= maxlen:
            return True
    return False


def main():
    assert is_prime(M)
    bits = log2(4.0) + (M - 1) * M / 2.0 * log2(M)       # 4 * Hadamard bound M^(M/2) in M - 1 embeddings
    primes, l = [], (1 << 30) - ((1 << 30) % M) + 1
    while len(primes) < int(bits / 30) + 2:
        if is_prime(l):
            primes.append(l)
        l += M
    orbit = {}
    for mask in range(1, 1 << M):
        c = min(image(mask, u, t) for u in range(1, M) for t in range(M))
        orbit.setdefault(c, None)
    reps = sorted(orbit)
    roots = {}
    for l in primes:
        w = next(pow(g, (l - 1) // M, l) for g in range(2, 200) if pow(g, (l - 1) // M, l) != 1)
        roots[l] = [pow(w, k, l) for k in range(M)]
    g_poly, norms, support = {}, {}, {}
    for mask in reps:
        T = [a for a in range(M) if mask >> a & 1]
        vals = {}
        for l in primes:
            w = roots[l]
            vals[l] = [det_mod([[w[k * a * b % M] for b in T] for a in T], l) for k in range(M)]
        res = []
        for l in primes:
            r = 1
            for k in range(1, M):
                r = r * vals[l][k] % l
            res.append(r)
        norm, modulus = crt(res, primes)
        assert 0 < norm and norm * 4 < modulus and log2(norm) <= (M - 1) * len(T) / 2.0 * log2(len(T)) + 1e-6
        norms[mask] = norm
        coeffs = []
        for j in range(M):
            res = []
            for l in primes[:3]:
                w = roots[l]
                res.append(sum(vals[l][k] * w[(-j * k) % M] for k in range(M)) * pow(M, l - 2, l) % l)
            c, mod3 = crt(res, primes[:3])
            if c > mod3 // 2:
                c -= mod3
            assert abs(c) <= factorial(len(T))
            coeffs.append(c)
        g_poly[mask] = coeffs
        for p in factor(norm):
            support.setdefault(p, []).append(mask)
    exceptional = sorted(support)
    print("1. Principal minors of F_%d: %d affine orbits of nonempty subsets; norms recovered modulo a product of %d primes (largest norm has %d digits)." % (
        M, len(reps), len(primes), len(str(max(norms.values())))))
    print("   Prime support of the norms: %s" % exceptional)
    for p in exceptional:
        print("   %d: %d orbits, subset sizes %s" % (p, len(support[p]), sorted({bin(m).count("1") for m in support[p]})))

    print("2. Exceptional primes other than %d" % M)
    rng = random.Random(M)
    decided, open_primes = [], []
    for p in exceptional:
        if p == M:
            continue
        f, facs = so.fr.cyclotomic_factors(M, p)
        cover = {}
        for ci, h in enumerate(facs):
            xpow = [[1] + [0] * (f - 1)]
            for _ in range(M - 1):
                prev = xpow[-1]
                top = prev[-1]
                nxt = [0] + prev[:-1]
                xpow.append([(nxt[i] - top * h[i]) % p for i in range(f)])
            for mask in support[p]:
                coeffs = g_poly[mask]
                for u in range(1, M):
                    u2 = u * u % M
                    acc = [0] * f
                    for j, c in enumerate(coeffs):
                        if c % p:
                            xp = xpow[j * u2 % M]
                            for i in range(f):
                                acc[i] += c * xp[i]
                    if all(v % p == 0 for v in acc):
                        for t in range(M):
                            img = image(mask, u, t)
                            cover[img] = cover.get(img, 0) | (1 << ci)
        if p ** f <= 200000:                                 # cross-check against direct determinants
            for ci, ch in enumerate(so.charts(M, p)):
                for _ in range(150):
                    mask = rng.choice(list(cover)) if rng.random() < 0.5 else rng.randrange(1, 1 << M)
                    T = [a for a in range(M) if mask >> a & 1]
                    assert (ch.minor(T, T) < 0) == bool(cover.get(mask, 0) >> ci & 1)
        per_chart = [sum(1 for m in cover.values() if m >> ci & 1) for ci in range(len(facs))]
        chain = covering_chain(cover, len(facs), min(p, M))
        line = "   p = %d: residue field %d^%d, %d charts; singular subsets per chart %s, sizes %s; covering chain: %s" % (
            p, p, f, len(facs), per_chart, sorted({bin(S).count("1") for S in cover}), "exists" if chain else "none")
        ok = not chain
        if chain and p <= 11:
            other = so.charts(p, M)
            zeros = sum(1 for ch in other for mask in range(1, 1 << p)
                        if ch.minor([a for a in range(p) if mask >> a & 1], [a for a in range(p) if mask >> a & 1]) < 0)
            line += "; other presentation, base %d above %d: %d singular principal minors" % (p, M, zeros)
            ok = zeros == 0
        print(line + ("  =>  P(%d) holds" % (M * p) if ok else "  =>  not decided here"))
        (decided if ok else open_primes).append(p)
    print("3. P(%d p) holds for every prime p other than %d%s." % (M, M, "" if not open_primes else ", except possibly p in %s, which this computation does not decide" % open_primes))


if __name__ == "__main__":
    main()
