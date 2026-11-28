#!/usr/bin/env python3
"""exact_check.py -- independent exact check of the 13p-family report (referee pass).

Written from the README only.  It shares no code with family_prime.py, so_lib.py or any
other script of the repository.  Python 3.9, standard library only, about one minute.

Methods (chosen to differ from the report's "determinants modulo primes + CRT"):

(a) For EVERY nonempty T in Z_13 the minor d_T = det(zeta^(ab))_(a,b in T) is computed as
    an exact element g_T of Z[x]/(x^13 - 1) by Laplace expansion along rows (a dynamic
    programme over column subsets; the ring is realised as Z/(2^(13B) - 1), x = 2^B).
    The norm is computed exactly in two ways: the product of the 12 conjugates
    g_T(x^k) in Z[x]/(x^13 - 1), and the Bareiss determinant of multiplication by g_T
    on Z[x]/Phi_13.  No modular reconstruction is used.  Norms are factored by trial
    division.
(b) Singular subsets per chart from g_T reduced modulo (p, h), confirmed by Gaussian
    elimination in the residue field; covering chains by three separate methods: a
    dynamic programme over the whole subset lattice (families of undominated chart
    sets), a bitset recursion over the poset of singular subsets, and a depth-first
    search over the charts.
(c) p = 3, 5 with base 13, and the role exchange (F_3, F_5 above 13).
(d) End-to-end: principal minors of F_(13p) modulo a prime l = 1 (mod 13p),
    l >= 2^61 - 1.
"""
import random
import sys
import time
from itertools import permutations
from math import factorial
from operator import mul

T_START = time.time()
random.seed(20261128)
PROBLEMS = []

CLAIMED_SUPPORT = [3, 5, 13, 29, 53, 79, 131, 313, 443, 521, 599, 677, 911, 1223, 1327,
                   2081, 5591, 6553, 131561]
# singular subsets per chart claimed in the report's table (as sorted multisets)
CLAIMED_COUNTS = {
    3: [208, 208, 416, 416],
    5: [78, 78, 78],
    29: None,            # "0 or 52"
    53: None,            # "156 or 208"
    79: None,            # "52 or 156"
    2081: [52] * 12,
}
CLAIMED_VALUES = {29: {0, 52}, 53: {156, 208}, 79: {52, 156}}
ZERO_OR_52 = [131, 313, 443, 521, 599, 677, 911, 1223, 1327, 5591, 6553, 131561]


def check(ok, text):
    print(("ok    " if ok else "FAIL  ") + text)
    if not ok:
        PROBLEMS.append(text)
    sys.stdout.flush()
    return ok


def popcount(x):
    return bin(x).count("1")


def elements(mask, M=13):
    return [a for a in range(M) if mask >> a & 1]


# ----------------------------------------------------------------------------------
# exact minors in Z[x]/(x^M - 1)
# ----------------------------------------------------------------------------------

def minor_polys(M):
    """g_T (tuple of M integer coefficients) for every nonempty T, indexed by bitmask."""
    B = 40                                   # slots of 40 bits; |coefficient| <= M! < 2^39
    assert factorial(M) < 1 << (B - 2)
    L = M * B
    MASK = (1 << L) - 1
    OFF = sum(1 << (B * j + B - 1) for j in range(M))
    SLOT = (1 << B) - 1
    HALF = 1 << (B - 1)
    nsub = 1 << M
    pc = [popcount(i) for i in range(nsub)]
    par = [c & 1 for c in pc]
    out = [None] * nsub
    for T in range(1, nsub):
        els = [a for a in range(M) if T >> a & 1]
        n = len(els)
        sh = [[B * ((a * b) % M) for b in els] for a in els]
        val = [0] * (1 << n)
        val[0] = 1
        for C in range(1, 1 << n):
            row = sh[pc[C] - 1]              # expand along the last of the first |C| rows
            acc = 0
            m = C
            while m:
                low = m & -m
                j = low.bit_length() - 1
                v = val[C ^ low]
                if v:
                    s = row[j]
                    t = ((v << s) | (v >> (L - s))) & MASK      # times x^(a b)
                    if par[C >> (j + 1)]:
                        acc -= t
                    else:
                        acc += t
                m ^= low
            val[C] = acc % MASK
        w = (val[(1 << n) - 1] + OFF) % MASK
        out[T] = tuple(((w >> (B * j)) & SLOT) - HALF for j in range(M))
    return out


def minor_poly_bruteforce(els, M):
    """Leibniz expansion, for cross-checking minor_polys on small subsets."""
    n = len(els)
    c = [0] * M
    for perm in permutations(range(n)):
        inv = 0
        for i in range(n):
            for j in range(i + 1, n):
                if perm[i] > perm[j]:
                    inv += 1
        e = sum(els[i] * els[perm[i]] for i in range(n)) % M
        c[e] += -1 if inv & 1 else 1
    return tuple(c)


def norm_by_conjugates(c, M):
    """N(g(zeta)) as the product of g(x^k), k = 1..M-1, computed in Z[x]/(x^M - 1)."""
    l1 = sum(abs(x) for x in c)
    B2 = max((l1 ** (M - 1)).bit_length() + 3, 8)
    L2 = M * B2
    MASK2 = (1 << L2) - 1
    prod = 1
    for k in range(1, M):
        v = 0
        for j, cj in enumerate(c):
            if cj:
                v += cj << (B2 * ((j * k) % M))
        prod = (prod * (v % MASK2)) % MASK2
    off = sum(1 << (B2 * j + B2 - 1) for j in range(M))
    w = (prod + off) % MASK2
    slot = (1 << B2) - 1
    half = 1 << (B2 - 1)
    h = [((w >> (B2 * j)) & slot) - half for j in range(M)]
    # the product is Galois invariant: h = N + c (1 + x + ... + x^(M-1)), N + M c = g(1)^(M-1)
    if any(h[j] != h[1] for j in range(2, M)):
        raise AssertionError("product of conjugates is not Galois invariant")
    if h[0] + (M - 1) * h[1] != sum(c) ** (M - 1):
        raise AssertionError("value at x = 1 does not match")
    return h[0] - h[1]


def bareiss_det(A):
    n = len(A)
    A = [row[:] for row in A]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for i in range(k + 1, n):
                if A[i][k]:
                    A[k], A[i] = A[i], A[k]
                    sign = -sign
                    break
            else:
                return 0
        akk = A[k][k]
        rowk = A[k]
        for i in range(k + 1, n):
            rowi = A[i]
            aik = rowi[k]
            for j in range(k + 1, n):
                rowi[j] = (rowi[j] * akk - aik * rowk[j]) // prev
        prev = akk
    return sign * A[n - 1][n - 1]


def norm_by_matrix(c, M):
    """Determinant of multiplication by g on Z[x]/Phi_M (M prime), basis 1, x, ..., x^(M-2)."""
    r = [c[j] - c[M - 1] for j in range(M - 1)]
    cols = []
    for _ in range(M - 1):
        cols.append(r)
        top = r[M - 2]
        r = [-top] + [r[j - 1] - top for j in range(1, M - 1)]
    A = [[cols[j][i] for j in range(M - 1)] for i in range(M - 1)]
    return bareiss_det(A)


# ----------------------------------------------------------------------------------
# integers
# ----------------------------------------------------------------------------------

def sieve(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


PRIME_LIMIT = 10 ** 6
PRIMES = sieve(PRIME_LIMIT)


def is_prime_mr(n):
    """Deterministic Miller-Rabin for n < 3.3e24 (first 13 prime bases)."""
    if n < 2:
        return False
    bases = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41]
    for q in bases:
        if n % q == 0:
            return n == q
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in bases:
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


def factorize(n):
    """Complete factorisation by trial division up to 10^6; returns (dict, leftover)."""
    f = {}
    for q in PRIMES:
        if n == 1:
            break
        if n % q == 0:
            e = 0
            while n % q == 0:
                n //= q
                e += 1
            f[q] = e
    leftover = 1
    if n > 1:
        if n < PRIME_LIMIT ** 2:
            f[n] = 1                      # no factor below 10^6 and n < 10^12: prime
        else:
            leftover = n                  # would need another method; reported as a failure
    return f, leftover


def fmt_factors(f):
    return " * ".join("%d^%d" % (q, e) if e > 1 else "%d" % q for q, e in sorted(f.items()))


def det_mod(mat, p):
    """Determinant modulo a prime p by Gaussian elimination."""
    A = [row[:] for row in mat]
    n = len(A)
    det = 1
    for k in range(n):
        piv = -1
        for i in range(k, n):
            if A[i][k] % p:
                piv = i
                break
        if piv < 0:
            return 0
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        rowk = A[k]
        akk = rowk[k] % p
        det = det * akk % p
        inv = pow(akk, p - 2, p)
        for i in range(k + 1, n):
            rowi = A[i]
            f = rowi[k] * inv % p
            if f:
                A[i] = [(x - f * y) % p for x, y in zip(rowi, rowk)]
    return det % p


# ----------------------------------------------------------------------------------
# extension fields F_p[x]/(h)
# ----------------------------------------------------------------------------------

def monic_factors_of_phi(M, p, d):
    """All monic polynomials of degree d over F_p dividing Phi_M, by exhaustive search."""
    found = []
    for idx in range(p ** d):
        h = []
        t = idx
        for _ in range(d):
            h.append(t % p)
            t //= p
        if h[0] == 0:
            continue
        h.append(1)
        r = [1] * M
        for i in range(M - 1, d - 1, -1):
            c = r[i] % p
            if c:
                for j in range(d + 1):
                    r[i - d + j] = (r[i - d + j] - c * h[j]) % p
        if not any(x % p for x in r[:d]):
            found.append(h)
    return found


def poly_mul_mod_p(a, b, p):
    r = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            r[i + j] = (r[i + j] + ai * bj) % p
    return r


class ExtField:
    def __init__(self, p, h, M):
        self.p = p
        self.h = h
        self.d = len(h) - 1
        self.q = p ** self.d
        self.one = tuple([1] + [0] * (self.d - 1))
        self.zero = tuple([0] * self.d)
        xp = [self.one]
        xel = tuple(([0, 1] + [0] * self.d)[: self.d]) if self.d > 1 else (-h[0] % p,)
        for _ in range(M - 1):
            xp.append(self.mul(xp[-1], xel))
        self.xpow = xp                      # x^j mod (p, h), j = 0..M-1
        self.M = M

    def mul(self, a, b):
        d, p, h = self.d, self.p, self.h
        r = [0] * (2 * d - 1)
        for i, ai in enumerate(a):
            if ai:
                for j, bj in enumerate(b):
                    r[i + j] += ai * bj
        for i in range(2 * d - 2, d - 1, -1):
            ri = r[i] % p
            if ri:
                for j in range(d):
                    r[i - d + j] -= ri * h[j]
        return tuple(x % p for x in r[:d])

    def sub(self, a, b):
        p = self.p
        return tuple((x - y) % p for x, y in zip(a, b))

    def inv(self, a):
        e = self.q - 2
        result = self.one
        base = a
        while e:
            if e & 1:
                result = self.mul(result, base)
            base = self.mul(base, base)
            e >>= 1
        return result

    def reduce_poly(self, c):
        """Residue of sum c_j x^j modulo (p, h)."""
        p = self.p
        return tuple(sum(c[j] * self.xpow[j][i] for j in range(self.M)) % p
                     for i in range(self.d))

    def minor_is_zero(self, els):
        """det(x^(ab))_(a,b in els) = 0 in the field?  Gaussian elimination."""
        M = self.M
        A = [[self.xpow[(a * b) % M] for b in els] for a in els]
        n = len(els)
        zero = self.zero
        for k in range(n):
            piv = -1
            for i in range(k, n):
                if A[i][k] != zero:
                    piv = i
                    break
            if piv < 0:
                return True
            if piv != k:
                A[k], A[piv] = A[piv], A[k]
            inv = self.inv(A[k][k])
            rowk = A[k]
            for i in range(k + 1, n):
                if A[i][k] != zero:
                    f = self.mul(A[i][k], inv)
                    rowi = A[i]
                    A[i] = rowi[:k + 1] + [self.sub(rowi[j], self.mul(f, rowk[j]))
                                           for j in range(k + 1, n)]
        return False


# ----------------------------------------------------------------------------------
# covering chains
# ----------------------------------------------------------------------------------

def chain_dp(cmask, M, maxlen, use_len):
    """Dynamic programme over ALL subsets S of Z_M (increasing bitmask order).

    fam[S] = undominated pairs (set of charts covered, least number of members) over all
    nested families of singular subsets contained in S.  Returns fam[Z_M] as a dict
    chartmask -> (length, chain)."""
    nsub = 1 << M
    fam = [None] * nsub
    fam[0] = {0: (0, ())}
    for S in range(1, nsub):
        merged = {}
        m = S
        while m:
            low = m & -m
            for mk, entry in fam[S ^ low].items():
                old = merged.get(mk)
                if old is None or entry[0] < old[0]:
                    merged[mk] = entry
            m ^= low
        cs = cmask[S]
        if cs:
            add = {}
            for mk, (ln, ch) in merged.items():
                nm = mk | cs
                if nm == mk or ln >= maxlen:
                    continue
                nl = ln + 1 if use_len else 0
                old = add.get(nm)
                if old is None or nl < old[0]:
                    add[nm] = (nl, ch + (S,))
            for nm, entry in add.items():
                old = merged.get(nm)
                if old is None or entry[0] < old[0]:
                    merged[nm] = entry
        if len(merged) > 1:
            items = sorted(merged.items(), key=lambda kv: (-popcount(kv[0]), kv[1][0]))
            keep = []
            for mk, entry in items:
                for mk2, entry2 in keep:
                    if mk | mk2 == mk2 and entry2[0] <= entry[0]:
                        break
                else:
                    keep.append((mk, entry))
            merged = dict(keep)
        fam[S] = merged
    return fam[nsub - 1]


def dfs_cover(sing_by_chart, cmask, maxlen):
    """Depth-first search over the charts: one comparable singular subset per chart.
    Returns (found chain or None, number of nodes visited)."""
    nch = len(sing_by_chart)
    if any(len(s) == 0 for s in sing_by_chart):
        return None, 0
    order = sorted(range(nch), key=lambda i: len(sing_by_chart[i]))
    nodes = [0]

    def rec(idx, chosen, covered):
        nodes[0] += 1
        while idx < nch and covered >> order[idx] & 1:
            idx += 1
        if idx == nch:
            return list(chosen)
        if len(chosen) >= maxlen:
            return None
        for S in sing_by_chart[order[idx]]:
            ok = True
            for C in chosen:
                x = S & C
                if x != S and x != C:
                    ok = False
                    break
            if ok:
                chosen.append(S)
                res = rec(idx + 1, chosen, covered | cmask[S])
                chosen.pop()
                if res is not None:
                    return res
        return None

    return rec(0, [], 0), nodes[0]


def poset_dp(cmask, nch, maxlen):
    """Bitset recursion over the poset of singular subsets.  R(S) is the set of chart
    sets (as a bitset over the 2^nch masks) covered by some nested family of singular
    subsets with largest member S and at most maxlen members.
    Returns (covering chain exists, largest number of charts covered by one chain)."""
    nsub = len(cmask)
    sing = sorted((T for T in range(1, nsub) if cmask[T]), key=popcount)
    nm = 1 << nch
    full_bits = (1 << nm) - 1
    has = []
    for i in range(nch):
        b = 0
        for m in range(nm):
            if m >> i & 1:
                b |= 1 << m
        has.append(b)

    def shift(bits, c):                       # every chart set m becomes m | c
        for i in range(nch):
            if c >> i & 1:
                bits = (bits & has[i]) | ((bits & ~has[i] & full_bits) << (1 << i))
        return bits

    below = {}
    for S in sing:
        below[S] = [S2 for S2 in sing if S2 != S and S2 & S == S2]
    if maxlen >= 13:
        R = {}
        for S in sing:                        # increasing size: one pass suffices
            acc = 1
            for S2 in below[S]:
                acc |= R[S2]
            R[S] = shift(acc, cmask[S])
    else:
        R = dict((S, 0) for S in sing)
        for _ in range(maxlen):
            newR = {}
            for S in sing:
                acc = 1
                for S2 in below[S]:
                    acc |= R[S2]
                newR[S] = shift(acc, cmask[S])
            R = newR
    total = 1
    for S in sing:
        total |= R[S]
    best = max(popcount(m) for m in range(nm) if total >> m & 1)
    return bool(total >> (nm - 1) & 1), best


def is_chain(sets):
    s = sorted(sets, key=popcount)
    return all(s[i] & s[i + 1] == s[i] and s[i] != s[i + 1] for i in range(len(s) - 1))


# ==================================================================================
print("exact_check.py -- independent check of the 13p-family report")
print()
print("(a) minors of F_13 as exact elements of Z[x]/(x^13 - 1), all 8191 subsets")

M = 13
FULL = (1 << M) - 1
G = minor_polys(M)
t_polys = time.time() - T_START

# cross-check of the dynamic programme against the Leibniz expansion
nbf = 0
bad = 0
for _ in range(260):
    k = random.randint(1, 6)
    els = sorted(random.sample(range(M), k))
    T = sum(1 << a for a in els)
    nbf += 1
    if minor_poly_bruteforce(els, M) != G[T]:
        bad += 1
for els in ([0, 1, 2, 3, 4, 5, 6, 7], [1, 3, 4, 6, 8, 9, 11, 12], [0, 2, 3, 5, 7, 8, 10, 11, 12]):
    T = sum(1 << a for a in els)
    nbf += 1
    if minor_poly_bruteforce(els, M) != G[T]:
        bad += 1
check(bad == 0, "g_T agrees with the Leibniz expansion on %d subsets (sizes 1 to 9)" % nbf)

# coefficient facts: sum = 0 for |T| >= 2, l1 norm <= |T|! with equal parity
bad = 0
maxratio = 0.0
for T in range(1, FULL + 1):
    n = popcount(T)
    c = G[T]
    l1 = sum(abs(x) for x in c)
    if sum(c) != (1 if n == 1 else 0) or l1 > factorial(n) or (l1 - factorial(n)) % 2:
        bad += 1
    if max(abs(x) for x in c) > factorial(n):
        bad += 1
check(bad == 0, "coefficients: g_T(1) = 0 for |T| >= 2, sum |c_j| <= |T|! and same parity (so |c_j| <= |T|!), all 8191")

# the transformation rule, as an identity in Z[x]/(x^13 - 1)
ntr = 0
bad_sq = 0
plain_u_ok = 0
plain_u_tested = 0
for _ in range(6000):
    T = random.randint(1, FULL)
    u = random.randint(1, 12)
    t = random.randint(0, 12)
    els = elements(T)
    T2 = 0
    for a in els:
        T2 |= 1 << ((u * a + t) % M)
    e0 = (t * t * len(els) + 2 * u * t * sum(els)) % M
    c, c2 = G[T], G[T2]
    ntr += 1
    if any(c2[(e0 + u * u * j) % M] != c[j] for j in range(M)):
        bad_sq += 1
    if u != 1 and 2 <= len(els) <= 11:
        plain_u_tested += 1
        # would "g_T(zeta^u) times a root of unity" also work?  compare in Z[zeta] (mod Phi_13)
        for sh in range(M):
            diff = [c2[(sh + u * j) % M] - c[j] for j in range(M)]
            if all(x == diff[0] for x in diff):
                plain_u_ok += 1
                break
check(bad_sq == 0, "g_(uT+t)(x) = x^(t^2|T| + 2ut sum T) g_T(x^(u^2)) in Z[x]/(x^13-1): %d random (T,u,t)" % ntr)
print("      (the same with u in place of u^2, any root of unity: holds for only %d of %d samples "
      "with u != 1 and 2 <= |T| <= 11; so the exponent u^2 is needed)" % (plain_u_ok, plain_u_tested))

# norms, two exact ways
NORM = [None] * (FULL + 1)
bad = 0
for T in range(1, FULL + 1):
    NORM[T] = norm_by_conjugates(G[T], M)
t_n1 = time.time() - T_START
for T in range(1, FULL + 1):
    if norm_by_matrix(G[T], M) != NORM[T]:
        bad += 1
check(bad == 0, "norms: product of 12 conjugates in Z[x]/(x^13-1) = Bareiss determinant of multiplication on Z[x]/Phi_13, all 8191")
bad = 0
for T in range(1, FULL + 1):
    n = popcount(T)
    if not (0 < NORM[T] <= n ** (6 * n)):
        bad += 1
check(bad == 0, "0 < N(d_T) <= |T|^(6|T|) (Hadamard) for all 8191; N(d_T) is never 0")
maxnorm = max(NORM[1:])
check(len(str(maxnorm)) == 87 and maxnorm == 13 ** 78 and NORM[FULL] == maxnorm,
      "largest norm is N(det F_13) = 13^78, %d digits (report: 87 digits)" % len(str(maxnorm)))

# affine orbits (generated by a -> a+1 and a -> 2a) and orbit invariance of the norm
def rot1(T):
    return ((T << 1) | (T >> 12)) & FULL


def dbl(T):
    r = 0
    for a in range(M):
        if T >> a & 1:
            r |= 1 << ((2 * a) % M)
    return r


orbit_id = [None] * (FULL + 1)
orbits = []
for T in range(1, FULL + 1):
    if orbit_id[T] is None:
        comp = [T]
        orbit_id[T] = len(orbits)
        i = 0
        while i < len(comp):
            S = comp[i]
            i += 1
            for S2 in (rot1(S), dbl(S)):
                if orbit_id[S2] is None:
                    orbit_id[S2] = len(orbits)
                    comp.append(S2)
        orbits.append(comp)
check(len(orbits) == 73, "affine group of Z_13: %d orbits on nonempty subsets (report: 73)" % len(orbits))
bad = sum(1 for comp in orbits if len(set(NORM[S] for S in comp)) != 1)
check(bad == 0, "the norm is constant on every orbit (checked on all 8191 subsets, not on a sample)")

# factorisation
distinct = sorted(set(NORM[1:]))
FACT = {}
leftovers = 0
for n in distinct:
    f, left = factorize(n)
    FACT[n] = f
    if left != 1:
        leftovers += 1
    prodcheck = left
    for q, e in f.items():
        prodcheck *= q ** e
    assert prodcheck == n
check(leftovers == 0, "all %d distinct norms factor completely by trial division below 10^6 "
      "(every prime factor found is < 10^12 with no divisor below 10^6, hence prime)" % len(distinct))
support = sorted(set(q for f in FACT.values() for q in f))
print("      support found:   %s" % support)
print("      support claimed: %s" % CLAIMED_SUPPORT)
check(support == CLAIMED_SUPPORT, "prime support of the norms equals the claimed set of 19 primes")
nsub_by_prime = dict((q, sum(1 for T in range(1, FULL + 1) if NORM[T] % q == 0)) for q in support)
print("      subsets T with p | N(d_T):  " +
      ", ".join("%d: %d" % (q, nsub_by_prime[q]) for q in support))
print("      orbit table (representative; orbit size; norm):")
for comp in sorted(orbits, key=lambda comp: (popcount(comp[0]), min(comp))):
    rep = min(comp)
    print("        {%s}; %d; %s" % (",".join(map(str, elements(rep))), len(comp),
                                    fmt_factors(FACT[NORM[rep]]) if NORM[rep] > 1 else "1"))

# small primes, without norms: p inert in Z[zeta_13] (order 12), d_T in (p) iff g_T = 0 mod (p, Phi_13)
for p in (2, 7, 11):
    order = next(k for k in range(1, 13) if pow(p, k, 13) == 1)
    cnt = sum(1 for T in range(1, FULL + 1)
              if all((G[T][j] - G[T][12]) % p == 0 for j in range(12)))
    check(order == 12 and cnt == 0,
          "p = %d (inert, order %d mod 13): no d_T is divisible by p, checked on coefficients (orders %d)"
          % (p, order, 13 * p))
# further split primes outside the support: no singular subset at any root, by evaluation
others = [q for q in PRIMES if q < 1500 and q % 13 == 1 and q not in CLAIMED_SUPPORT]
cnt = 0
for p in others:
    hgen = next(pow(g, (p - 1) // 13, p) for g in range(2, p) if pow(g, (p - 1) // 13, p) != 1)
    for k in range(1, 13):
        eta = pow(hgen, k, p)
        pw = [pow(eta, j, p) for j in range(13)]
        cnt += sum(1 for T in range(1, FULL + 1) if sum(map(mul, G[T], pw)) % p == 0)
check(cnt == 0, "split primes %s outside the support: no singular subset at any of the 12 roots" % others)
print("      time so far %.1f s (minors %.1f s)" % (time.time() - T_START, t_polys))
print()

# ==================================================================================
print("(b) exceptional primes: singular subsets per chart, covering chains")

CMASK = {}        # p -> list indexed by subset: bitmask of charts in which the subset is singular
BEST = {}         # p -> (max number of charts covered by one chain, an example chain)
NCH = {}


def analyse_chains(p, cmask, nch, maxlen, use_len):
    fam = chain_dp(cmask, M, maxlen, use_len)
    best_mask, (best_len, best_chain) = max(fam.items(), key=lambda kv: (popcount(kv[0]), -kv[1][0]))
    covering = popcount(best_mask) == nch
    sing_by_chart = [[T for T in range(1, FULL + 1) if cmask[T] >> i & 1] for i in range(nch)]
    found, nodes = dfs_cover(sing_by_chart, cmask, maxlen)
    # validate the example chain
    okc = is_chain(best_chain) if len(best_chain) > 1 else True
    cov = 0
    for S in best_chain:
        cov |= cmask[S]
    okc = okc and cov == best_mask and all(cmask[S] for S in best_chain)
    covering3, best3 = poset_dp(cmask, nch, maxlen)
    okc = okc and covering3 == covering and best3 == popcount(best_mask) \
        and (found is not None) == covering
    return covering, popcount(best_mask), best_chain, found, nodes, okc


split_primes = [q for q in support if q % 13 == 1]
check(split_primes == [53, 79, 131, 313, 443, 521, 599, 677, 911, 1223, 1327, 2081, 5591, 6553, 131561],
      "the support primes that are 1 mod 13 are the fifteen named in the task")
total_direct = 0
for p in split_primes:
    hgen = next(pow(g, (p - 1) // 13, p) for g in range(2, p) if pow(g, (p - 1) // 13, p) != 1)
    roots = [pow(hgen, k, p) for k in range(1, 13)]
    assert len(set(roots)) == 12 and all(pow(r, 13, p) == 1 and r != 1 for r in roots)
    cmask = [0] * (FULL + 1)
    counts = []
    direct_bad = 0
    direct_n = 0
    for i, eta in enumerate(roots):
        pw = [pow(eta, j, p) for j in range(13)]
        sing = [T for T in range(1, FULL + 1) if sum(map(mul, G[T], pw)) % p == 0]
        counts.append(len(sing))
        singset = set(sing)
        for T in sing:
            cmask[T] |= 1 << i
        # direct determinants: every singular subset, and as many random nonsingular ones
        sample = list(sing)
        want = max(len(sing), 40)
        while len(sample) < len(sing) + want:
            T = random.randint(1, FULL)
            if T not in singset:
                sample.append(T)
        for T in sample:
            els = elements(T)
            d = det_mod([[pw[(a * b) % 13] for b in els] for a in els], p)
            direct_n += 1
            if (d == 0) != (T in singset) or d != sum(map(mul, G[T], pw)) % p:
                direct_bad += 1
    total_direct += direct_n
    CMASK[p] = cmask
    NCH[p] = 12
    nsing = sum(1 for T in range(1, FULL + 1) if cmask[T])
    multi = sum(1 for T in range(1, FULL + 1) if popcount(cmask[T]) >= 2)
    normset = set(T for T in range(1, FULL + 1) if NORM[T] % p == 0)
    consistent = normset == set(T for T in range(1, FULL + 1) if cmask[T])
    sizes = sorted(set(popcount(T) for T in range(1, FULL + 1) if cmask[T]))
    covering, best, best_chain, found, nodes, okc = analyse_chains(p, cmask, 12, 13, False)
    BEST[p] = (best, best_chain)
    # the counts on the squares-coset of roots and on the other coset
    if p in ZERO_OR_52:
        claim = sorted(counts) == [0] * 6 + [52] * 6
        claim_txt = "0 or 52, six charts each"
    elif CLAIMED_COUNTS.get(p):
        claim = sorted(counts) == CLAIMED_COUNTS[p]
        claim_txt = "52 each"
    else:
        claim = set(counts) == CLAIMED_VALUES[p]
        claim_txt = " or ".join(str(v) for v in sorted(CLAIMED_VALUES[p]))
    print("  p = %d: singular subsets per root %s" % (p, counts))
    print("      distinct singular subsets %d (sizes %s), singular at two or more roots: %d"
          % (nsing, sizes, multi))
    check(claim, "p = %d: counts per chart match the report (%s)" % (p, claim_txt))
    check(direct_bad == 0 and consistent,
          "p = %d: %d direct determinants mod p equal g_T(root) (all singular pairs, as many nonsingular); "
          "{T : p | N(d_T)} = subsets singular at some root (%d)" % (p, direct_n, len(normset)))
    check((not covering) and found is None and okc,
          "p = %d: NO covering chain (lattice DP, poset bitset DP, chart DFS with %d nodes agree); "
          "a single chain covers at most %d of 12 roots, e.g. %s"
          % (p, nodes, best, " < ".join("{%s}" % ",".join(map(str, elements(S)))
                                        for S in sorted(best_chain, key=popcount))))
print("      direct determinants in (b), split primes: %d in total" % total_direct)


def extension_case(p, d, nch_expected, maxlen, label):
    """Charts above p when p has order d modulo 13."""
    assert next(k for k in range(1, 13) if pow(p, k, 13) == 1) == d
    hs = monic_factors_of_phi(M, p, d)
    prod = [1]
    for h in hs:
        prod = poly_mul_mod_p(prod, h, p)
    okfac = len(hs) == nch_expected and prod == [1] * 13
    fields = [ExtField(p, h, M) for h in hs]
    cmask = [0] * (FULL + 1)
    counts = []
    direct_bad = 0
    direct_n = 0
    for i, F in enumerate(fields):
        cols = [[F.xpow[j][c] for j in range(M)] for c in range(d)]
        sing = [T for T in range(1, FULL + 1)
                if all(sum(map(mul, G[T], col)) % p == 0 for col in cols)]
        counts.append(len(sing))
        singset = set(sing)
        for T in sing:
            cmask[T] |= 1 << i
        sample = sing if len(sing) <= 160 else random.sample(sing, 160)
        sample = list(sample)
        target = len(sample) + 120
        while len(sample) < target:
            T = random.randint(1, FULL)
            if T not in singset:
                sample.append(T)
        for T in sample:
            direct_n += 1
            if F.minor_is_zero(elements(T)) != (T in singset):
                direct_bad += 1
    CMASK[p] = cmask
    NCH[p] = len(hs)
    nsing = sum(1 for T in range(1, FULL + 1) if cmask[T])
    multi = sum(1 for T in range(1, FULL + 1) if popcount(cmask[T]) >= 2)
    normset = set(T for T in range(1, FULL + 1) if NORM[T] % p == 0)
    consistent = normset == set(T for T in range(1, FULL + 1) if cmask[T])
    sizes = sorted(set(popcount(T) for T in range(1, FULL + 1) if cmask[T]))
    print("  p = %d: Phi_13 = %d factors of degree %d mod p (found by exhaustive search): %s"
          % (p, len(hs), d, ["".join("%d," % c for c in h).rstrip(",") for h in hs]))
    print("      singular subsets per chart %s; distinct %d (sizes %s); singular in two or more charts: %d"
          % (counts, nsing, sizes, multi))
    check(okfac, "p = %d: the %d factors multiply to Phi_13 (residue field %d^%d)" % (p, len(hs), p, d))
    check(direct_bad == 0 and consistent,
          "p = %d: %d direct determinants over F_(%d^%d) agree; {T : p | N(d_T)} = subsets singular in some chart (%d)"
          % (p, direct_n, p, d, len(normset)))
    covering, best, best_chain, found, nodes, okc = analyse_chains(p, cmask, len(hs), maxlen, maxlen < 13)
    BEST[p] = (best, best_chain)
    return counts, covering, best, best_chain, found, nodes, okc, fields


counts, covering, best, best_chain, found, nodes, okc, _ = extension_case(29, 3, 4, 13, "29")
check(set(counts) == {0, 52}, "p = 29: counts per chart match the report (0 or 52); charts with none: %d"
      % counts.count(0))
check((not covering) and found is None and okc,
      "p = 29: NO covering chain (two charts have no singular subset; three methods agree); "
      "a single chain covers at most %d of 4 charts" % best)
print("      time so far %.1f s" % (time.time() - T_START))
print()

# ==================================================================================
print("(c) p = 3 and p = 5")
EXAMPLE = {}
for p, d, nch, claimed in ((3, 3, 4, [208, 208, 416, 416]), (5, 4, 3, [78, 78, 78])):
    counts, covering, best, best_chain, found, nodes, okc, fields = extension_case(p, d, nch, p, str(p))
    check(sorted(counts) == claimed, "p = %d: counts per chart match the report %s" % (p, claimed))
    chain_txt = " < ".join("{%s}" % ",".join(map(str, elements(S)))
                           for S in sorted(best_chain, key=popcount))
    # verify the example chain by direct determinants in every chart
    cov_direct = 0
    for S in best_chain:
        for i, F in enumerate(fields):
            if F.minor_is_zero(elements(S)):
                cov_direct |= 1 << i
    okdirect = cov_direct == (1 << nch) - 1 and (is_chain(best_chain) or len(best_chain) == 1)
    okdfs = found is not None and len(found) <= p
    check(covering and okc and okdirect and okdfs and len(best_chain) <= p,
          "p = %d with base 13: a covering chain EXISTS, least number of members %d <= %d (three methods; "
          "re-verified by direct determinants in all %d charts): %s"
          % (p, len(best_chain), p, nch, chain_txt))
    EXAMPLE[p] = best_chain

# role exchange: F_3 above 13
cube_roots = [r for r in range(2, 13) if pow(r, 3, 13) == 1]
nz = 0
tot = 0
for eta in cube_roots:
    for T in range(1, 8):
        els = elements(T, 3)
        tot += 1
        if det_mod([[pow(eta, a * b, 13) for b in els] for a in els], 13) != 0:
            nz += 1
check(cube_roots == [3, 9] and nz == tot == 14,
      "F_3 above 13: 13 = 1 mod 3, two charts (cube roots 3 and 9 in F_13); %d of %d principal minors nonzero" % (nz, tot))
G3 = minor_polys(3)
n3 = sorted(set(norm_by_conjugates(G3[T], 3) for T in range(1, 8)))
check(all(n % 13 for n in n3), "F_3: exact norms of the 7 principal minors are %s, none divisible by 13" % n3)

# role exchange: F_5 above 13
ord5 = next(k for k in range(1, 5) if pow(13, k, 5) == 1)
low_factors = monic_factors_of_phi(5, 13, 1) + monic_factors_of_phi(5, 13, 2)
F5 = ExtField(13, [1, 1, 1, 1, 1], 5)
G5 = minor_polys(5)
nz_coeff = 0
nz_direct = 0
bf_ok = 0
norms5 = set()
for T in range(1, 32):
    els = elements(T, 5)
    c = minor_poly_bruteforce(els, 5)
    if c == G5[T]:
        bf_ok += 1
    if any((c[j] - c[4]) % 13 for j in range(4)):
        nz_coeff += 1
    if not F5.minor_is_zero(els):
        nz_direct += 1
    n5 = norm_by_conjugates(c, 5)
    assert n5 == norm_by_matrix(c, 5)
    norms5.add(n5)
check(ord5 == 4 and not low_factors,
      "F_5 above 13: 13 has order %d mod 5 and Phi_5 has no factor of degree 1 or 2 mod 13, one chart F_13[x]/(Phi_5)" % ord5)
check(nz_coeff == nz_direct == bf_ok == 31,
      "F_5: all 31 principal minors nonzero in F_13[x]/(Phi_5) (Leibniz expansion: %d, Gaussian elimination: %d)"
      % (nz_coeff, nz_direct))
sup5 = sorted(set(q for n in norms5 for q in factorize(n)[0]))
check(all(n % 13 for n in norms5), "F_5: exact norms of the 31 principal minors have prime support %s, 13 not in it" % sup5)
print("      time so far %.1f s" % (time.time() - T_START))
print()

# ==================================================================================
print("(d) end-to-end: principal minors of F_(13p) modulo a prime l = 1 (mod 13p), no criterion used")


def affine_set(T, u, t):
    r = 0
    for a in range(M):
        if T >> a & 1:
            r |= 1 << ((u * a + t) % M)
    return r


def random_singular_chain(cmask, singlist, maxmembers, maxsum):
    chain = [random.choice(singlist)]
    total = popcount(chain[0])
    for S in random.sample(singlist, min(len(singlist), 500)):
        if len(chain) >= maxmembers:
            break
        if S in chain or total + popcount(S) > maxsum:
            continue
        if all((S & C) in (S, C) for C in chain):
            chain.append(S)
            total += popcount(S)
    return chain


def end_to_end(p, n_random, n_chain, n_best, maxsum):
    N = 13 * p
    cmask = CMASK[p]
    nch = NCH[p]
    ell = (1 << 61) - ((1 << 61) % N) + 1
    while not is_prime_mr(ell):
        ell += N
    while True:
        w = pow(random.randrange(2, ell - 1), (ell - 1) // N, ell)
        if pow(w, 13, ell) != 1 and pow(w, p, ell) != 1:
            break
    assert pow(w, N, ell) == 1
    wp = [pow(w, i, ell) for i in range(N)]
    idx = dict(((k % 13, k % p), k) for k in range(N))
    singlist = [T for T in range(1, FULL + 1) if cmask[T]]
    best_cov, best_chain = BEST[p]
    cases = []
    for _ in range(n_random):
        top = min(p, random.choice([1, 2, 3, 4, 5]))
        c = [random.randint(0, top) for _ in range(M)]
        if sum(c) == 0:
            c[random.randrange(M)] = 1
        cases.append(("random", c))
    for _ in range(n_chain):
        chain = random_singular_chain(cmask, singlist, min(p, random.choice([1, 2, 3, 4, 6])), maxsum)
        levels = list(chain)
        while len(levels) < p and random.random() < 0.35 and \
                sum(popcount(S) for S in levels) + popcount(levels[0]) <= maxsum:
            levels.append(random.choice(chain))             # a repeated level set
        if len(levels) < p and random.random() < 0.3:
            small = min(levels, key=popcount)
            sub = [a for a in elements(small) if random.random() < 0.5]
            if sub:
                levels.append(sum(1 << a for a in sub))      # an extra level below the chain
        c = [sum(1 for S in levels if S >> a & 1) for a in range(M)]
        cases.append(("chain", c))
    for _ in range(n_best):
        u = random.randint(1, 12)
        t = random.randint(0, 12)
        levels = [affine_set(S, u, t) for S in best_chain]
        c = [sum(1 for S in levels if S >> a & 1) for a in range(M)]
        cases.append(("best", c))
    nonzero = 0
    hist = {}
    sizes = []
    for kind, c in cases:
        K = []
        for a in range(M):
            for b in random.sample(range(p), c[a]):
                K.append(idx[(a, b)])
        obstructed = 0
        for m in range(max(c)):
            Tm = sum(1 << a for a in range(M) if c[a] > m)
            obstructed |= cmask[Tm]
        o = popcount(obstructed)
        hist[o] = hist.get(o, 0) + 1
        sizes.append(len(K))
        mat = [[wp[(k * k2) % N] for k2 in K] for k in K]
        if det_mod(mat, ell) != 0:
            nonzero += 1
    htxt = ", ".join("%d charts: %d" % (o, hist[o]) for o in sorted(hist))
    check(nonzero == len(cases),
          "order %d = 13 * %d: %d of %d principal minors nonzero mod l = %d (|K| from %d to %d); "
          "level sets singular in (of %d charts) %s"
          % (N, p, nonzero, len(cases), ell, min(sizes), max(sizes), nch, htxt))


end_to_end(3, 90, 90, 80, 39)
end_to_end(5, 90, 90, 60, 65)
end_to_end(29, 80, 80, 60, 60)
end_to_end(53, 80, 80, 60, 60)
print()
print("total time %.1f s" % (time.time() - T_START))
if PROBLEMS:
    print("DISCREPANCIES (%d):" % len(PROBLEMS))
    for text in PROBLEMS:
        print("  " + text)
else:
    print("all checks passed")
