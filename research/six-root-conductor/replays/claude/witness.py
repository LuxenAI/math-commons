"""Exact check of the equality examples: conductor, Galois index and length.

Arithmetic is in Z[x]/(Phi_N(x)) with integer coefficients (x = zeta_N).
For each example alpha (a list of exponents of zeta_N):
  * the stabilizer H of alpha in (Z/N)^* is computed exactly;
  * the conductor is N: for each prime p | N, some element of
    Gal(Q(zeta_N)/Q(zeta_(N/p))) moves alpha (for N = 4m with m odd this
    also excludes Q(zeta_(N/2)), which equals Q(zeta_(N/4)) only when N/2 is
    odd, so the test is exactly "alpha lies in no Q(zeta_d), d | N, d < N");
  * no sum of fewer roots of unity equals alpha.  By Loxton's lemma
    (Herbig-Hung, Lemma 2.1) a shortest representation lies in mu_N
    (N is even here), so it suffices to rule out sums of at most k-1
    N-th roots of unity.  This is done by a meet-in-the-middle search modulo
    a prime l = 1 (mod N); every modular hit would be re-checked exactly.  An
    exact equality survives reduction, so "no modular hit" is a proof.
"""

import sys
from itertools import combinations_with_replacement
from math import gcd


def poly_divmod(a, b):
    a = a[:]
    out = [0] * max(1, len(a) - len(b) + 1)
    while len(a) >= len(b) and any(a):
        if a[-1] == 0:
            a.pop()
            continue
        c = a[-1] // b[-1]
        sh = len(a) - len(b)
        out[sh] = c
        for i, bc in enumerate(b):
            a[sh + i] -= c * bc
        a.pop()
    return out, a


def cyclotomic(n, cache={}):
    if n in cache:
        return cache[n]
    num = [-1] + [0] * (n - 1) + [1]
    for d in range(1, n):
        if n % d == 0:
            num, r = poly_divmod(num, cyclotomic(d))
            assert not any(r)
    while num and num[-1] == 0:
        num.pop()
    cache[n] = num
    return num


class Field:
    def __init__(self, N):
        self.N = N
        self.phi = cyclotomic(N)
        self.deg = len(self.phi) - 1
        table = []
        v = [1] + [0] * (self.deg - 1)
        for e in range(N):
            table.append(v)
            w = [0] + v  # multiply by x
            top = w.pop()  # coefficient of x^deg
            if top:
                for i in range(self.deg):
                    w[i] -= top * self.phi[i]
            v = w
        self.table = table

    def vec(self, exps):
        acc = [0] * self.deg
        for e in exps:
            for i, c in enumerate(self.table[e % self.N]):
                acc[i] += c
        return tuple(acc)

    def act(self, t, exps):
        return [(t * e) % self.N for e in exps]


def is_prime(n):
    if n < 2:
        return False
    for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % q == 0:
            return n == q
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


def check(name, N, exps, k_expected):
    exps = [e % N for e in exps]
    F = Field(N)
    a = F.vec(exps)
    units = [t for t in range(1, N) if gcd(t, N) == 1]
    H = [t for t in units if F.vec(F.act(t, exps)) == a]
    primes = [p for p in range(2, N + 1) if N % p == 0 and all(p % q for q in range(2, p))]
    cond_ok = True
    for p in primes:
        m = N // p
        sub = [t for t in units if t % m == 1]
        if all(F.vec(F.act(t, exps)) == a for t in sub):
            cond_ok = False
    # meet in the middle for sums of at most k-1 roots in mu_N
    ell = N * (2 ** 61 // N) + 1
    while not is_prime(ell):
        ell += N
    g = next(h for h in range(2, 10 ** 6) if all(pow(pow(h, (ell - 1) // N, ell), N // p, ell) != 1
                                              for p in primes))
    z = pow(g, (ell - 1) // N, ell)
    pw = [pow(z, e, ell) for e in range(N)]
    target = sum(pw[e] for e in exps) % ell
    k = len(exps)
    small = {}
    half = (k - 1) // 2
    for r in range(0, half + 1):
        for ms in combinations_with_replacement(range(N), r):
            small.setdefault(sum(pw[e] for e in ms) % ell, []).append(ms)
    hits = 0
    for r in range(0, k - half):  # second part sizes, total <= k - 1
        for ms in combinations_with_replacement(range(N), r):
            s = sum(pw[e] for e in ms) % ell
            for other in small.get((target - s) % ell, []):
                if len(other) + r <= k - 1:
                    if F.vec(list(other) + list(ms)) == a:
                        hits += 1
    n_second = sum(1 for r in range(0, k - half) for _ in combinations_with_replacement(range(N), r))
    print(f"{name}: N = {N}, |H| = {len(H)}, H = {H}")
    print(f"   searched {sum(len(v) for v in small.values())} short multisets against {n_second} others")
    print(f"   conductor equals N: {cond_ok};  representations with < {k} terms: {hits}")
    ok = cond_ok and hits == 0 and len(H) == k_expected
    print("   CHECK", "PASS" if ok else "FAIL")
    return ok


def main():
    results = []
    # zeta_N^e conventions: N = 420.  i = 105, zeta_6 = 70, zeta_5 = 84, zeta_7 = 60.
    N = 420
    i, z6, z5, z7 = 105, 70, 84, 60
    alpha420 = [i + z6, i + z5, i + 4 * z5, z7, 2 * z7, 4 * z7]
    results.append(check("i(z6 + z5 + z5^4) + z7 + z7^2 + z7^4", N, alpha420, 12))
    # length five: i(z7 + z7^2 + z7^4 - z5 - z5^4), N = 140
    N = 140
    i, z5, z7, m1 = 35, 28, 20, 70
    alpha140 = [i + z7, i + 2 * z7, i + 4 * z7, i + m1 + z5, i + m1 + 4 * z5]
    results.append(check("i(z7 + z7^2 + z7^4 - z5 - z5^4)", N, alpha140, 12))
    # control: a 6-term sum that is not shortest must produce hits
    N = 420
    control = [0, 140, 280, 60, 120, 240]  # 1 + z3 + z3^2 + z7 + z7^2 + z7^4 = z7 + z7^2 + z7^4
    print("control (must FAIL with hits > 0):")
    check("1 + z3 + z3^2 + z7 + z7^2 + z7^4", N, control, 0)
    print("ALL PASS" if all(results) else "SOME CHECK FAILED")


if __name__ == "__main__":
    main()
