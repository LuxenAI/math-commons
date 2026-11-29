"""Exact and modular arithmetic for sums of roots of unity of order dividing 2310.

A root of unity of order dividing L0 = 2310 = 2*3*5*7*11 is stored as an
exponent e in Z/L0 and stands for z(e) = prod_p zeta_p^(e mod p), with
zeta_p = exp(2*pi*i/p).  The map e -> z(e) is a group isomorphism Z/L0 -> mu_L0,
and the Galois automorphism with parameter t in (Z/L0)^* sends z(e) to z(t*e).
The root -1 is z(1155).

Exact zero test: Q(mu_L0) is the tensor product of the fields Q(zeta_p), and
{zeta_p^1, ..., zeta_p^(p-1)} is a Q-basis of Q(zeta_p) in which
1 = -(zeta_p + ... + zeta_p^(p-1)).  The coordinates of z(e) in the product
basis are the tensor product of the per-prime coordinate vectors.  A sum of
roots vanishes if and only if its coordinate vector (length 480) is zero.

Fast filter: reduction modulo two primes l = 1 (mod L0).  A sum that vanishes
exactly also vanishes modulo l, so a nonzero residue proves a sum is nonzero.
Every equality that the analysis relies on is confirmed with exact vectors.
"""

from itertools import product

L0 = 2310
PRIMES = (2, 3, 5, 7, 11)
MINUS_ONE = 1155


def comp(e):
    return tuple(e % p for p in PRIMES)


def from_comp(c):
    """Exponent e in Z/L0 with e = c[p] (mod p) for each p."""
    e = 0
    for p, a in zip(PRIMES, c):
        q = L0 // p
        e += a * q * pow(q, -1, p)
    return e % L0


def root_p(p, a):
    """Exponent of zeta_p^a."""
    return from_comp(tuple(a if q == p else 0 for q in PRIMES))


def _vp(p, a):
    if p == 2:
        return [1] if a == 0 else [-1]
    if a == 0:
        return [-1] * (p - 1)
    v = [0] * (p - 1)
    v[a - 1] = 1
    return v


def _tensor(vectors):
    out = [1]
    for v in vectors:
        out = [x * y for x in out for y in v]
    return out


VEC = [_tensor([_vp(p, e % p) for p in PRIMES]) for e in range(L0)]
DIM = len(VEC[0])  # 480


def exact_vector(exps, coeff=None):
    """Coordinate vector of sum_i coeff_i * z(exps_i) (coefficients default 1)."""
    acc = [0] * DIM
    if coeff is None:
        coeff = [1] * len(exps)
    for e, c in zip(exps, coeff):
        v = VEC[e % L0]
        for i in range(DIM):
            if v[i]:
                acc[i] += c * v[i]
    return acc


def exact_zero(exps, coeff=None):
    return not any(exact_vector(exps, coeff))


def exact_equal(a, b):
    """sum z(a) == sum z(b) exactly."""
    return exact_zero(list(a) + list(b), [1] * len(a) + [-1] * len(b))


def _is_prime(n):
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


def _modular_setup(start):
    ell = start - (start % L0) + 1
    while not _is_prime(ell):
        ell += L0
    for h in range(2, 10 ** 6):
        g = pow(h, (ell - 1) // L0, ell)
        if all(pow(g, L0 // p, ell) != 1 for p in PRIMES):
            break
    pw = [pow(g, e, ell) for e in range(L0)]
    dlog = {x: e for e, x in enumerate(pw)}
    return ell, pw, dlog


ELL1, PW1, DLOG1 = _modular_setup(2 ** 61)
ELL2, PW2, DLOG2 = _modular_setup(2 ** 59 + 12345)


def hsum(exps):
    return (sum(PW1[e] for e in exps) % ELL1, sum(PW2[e] for e in exps) % ELL2)


def canon(exps):
    """Canonical form of a multiset up to rotation: lexicographically least
    sorted tuple among the rotations that send some term to 1 (exponent 0)."""
    best = None
    for v in set(exps):
        t = tuple(sorted((e - v) % L0 for e in exps))
        if best is None or t < best:
            best = t
    return best


def has_vanishing_subsum(exps, proper=True):
    """True if some nonempty (proper, if proper=True) sub-multiset sums to 0."""
    n = len(exps)
    h1 = [PW1[e] for e in exps]
    h2 = [PW2[e] for e in exps]
    top = (1 << n) - 1
    for mask in range(1, top + (0 if proper else 1)):
        s1 = s2 = 0
        sub = []
        m = mask
        i = 0
        while m:
            if m & 1:
                s1 += h1[i]
                s2 += h2[i]
                sub.append(exps[i])
            m >>= 1
            i += 1
        if s1 % ELL1 == 0 and s2 % ELL2 == 0 and exact_zero(sub):
            return True
    return False


def primes_used(exps):
    """Primes p such that two terms differ in their p-component."""
    used = []
    for p in PRIMES:
        if len({e % p for e in exps}) > 1:
            used.append(p)
    return tuple(used)


def ratio_conductor(exps):
    """lcm of the orders of the ratios of terms, as a divisor of L0 written
    as the product of the primes in which the terms differ."""
    m = 1
    for p in primes_used(exps):
        m *= p
    return m


def units(m):
    from math import gcd
    return [t for t in range(1, m + 1) if gcd(t, m) == 1] if m > 1 else [1]


def lift_unit(t, m):
    """Some unit of Z/L0 congruent to t modulo m (m divides L0)."""
    from math import gcd
    for s in range(t % m if m > 1 else 1, 10 ** 7, m if m > 1 else 1):
        if s > 0 and gcd(s, L0) == 1:
            return s % L0
    raise ValueError
