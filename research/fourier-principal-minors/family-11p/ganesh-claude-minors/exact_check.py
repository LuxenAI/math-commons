#!/usr/bin/env python3
"""
exact_check.py -- independent exact check of the 11p-family report (README.md, this folder).

Written by a referee pass that was given only the two README files.  It shares no code
with family11.py, so_lib.py or any other script of the repository and imports nothing
but the standard library (Python 3.9).  Run:  python3 exact_check.py > exact_check.txt

Notation of the report: d_T = det(eta^(ab))_(a,b in T) for T in Z_11, eta of order 11.

 (a) N(d_T) for ALL 2047 nonempty T, exactly over Z and without any CRT:
       d_T is computed in the group ring Z[x]/(x^11 - 1) by a division-free expansion
       over column subsets.  Its norm is obtained twice:
         (1) determinant of "multiplication by d_T" on Z[x]/(Phi_11)  (Bareiss),
         (2) product of the ten Galois conjugates x -> x^k in the group ring.
       The norms are factored by trial division alone (the cofactor must be 1).
 (b) p = 23, 67, 199, 419: for each of the ten roots w of order 11 in F_p, every minor
       det(w^(ab)) by Gaussian elimination in F_p, compared with the exact d_T reduced
       at x = w; singular subsets; a dynamic programme over the inclusion order gives
       the largest number of roots one chain can cover; a depth-first search over the
       roots is run as a second opinion.
 (c) p = 3: the two quintic factors h of Phi_11 mod 3; minors in F_3[x]/(h) by Gaussian
       elimination with log tables, compared with the exact d_T reduced mod (3, h);
       covering chain.  Then base 3 above 11: the 7 minors of F_3 in F_11[x]/(x^2+x+1).
 (d) end-to-end, without the lifting criterion: principal minors of F_33, F_253, F_737
       on random index sets modulo a prime l = 1 (mod 11p), l > 2^61.
"""
import hashlib
import random
import sys
import time
from itertools import permutations

START = time.time()
FAIL = []

REPORT_SUPPORT = [3, 11, 23, 67, 199, 419]
REPORT_TABLE = {            # p: (charts, singular subsets per chart, min size, max size)
    3: (2, 22, 5, 6),
    23: (10, 110, 3, 8),
    67: (10, 22, 4, 7),
    199: (10, 22, 5, 6),
    419: (10, 22, 5, 6),
}
REPORT_CHAIN_3 = ([0, 1, 2, 4, 7], [0, 1, 2, 4, 5, 7])


def check(cond, label):
    if not cond:
        FAIL.append(label)
        print("  ** DISCREPANCY: " + label)
    return cond


def popcount(x):
    return bin(x).count("1")


def members(mask, n=11):
    return [i for i in range(n) if mask >> i & 1]


def to_mask(elems):
    m = 0
    for a in elems:
        m |= 1 << a
    return m


DIG = "0123456789a"


def sname(mask):
    return "".join(DIG[i] for i in members(mask))


def digest(masks):
    return hashlib.sha256(",".join(str(m) for m in sorted(masks)).encode()).hexdigest()[:12]


def hist(values):
    h = {}
    for v in values:
        h[v] = h.get(v, 0) + 1
    return " ".join("%s:%d" % (k, h[k]) for k in sorted(h))


# --------------------------------------------------------------------------------------
# exact arithmetic
# --------------------------------------------------------------------------------------
def minor_groupring(T, n):
    """det(x^(ab))_(a,b in T) in Z[x]/(x^n - 1) as an n-tuple of integers.
    f[S] = determinant of rows 0..|S|-1 and columns S; expansion along the last row."""
    k = len(T)
    f = [None] * (1 << k)
    f[0] = (1,) + (0,) * (n - 1)
    e = [[(a * b) % n for b in T] for a in T]
    for mask in range(1, 1 << k):
        bits = [j for j in range(k) if mask >> j & 1]
        er = e[len(bits) - 1]
        acc = [0] * n
        plus = (len(bits) - 1) % 2 == 0
        for j in bits:
            g = f[mask ^ (1 << j)]
            s = er[j]
            if s:
                g = g[-s:] + g[:-s]            # times x^s
            if plus:
                acc = [u + v for u, v in zip(acc, g)]
            else:
                acc = [u - v for u, v in zip(acc, g)]
            plus = not plus
        f[mask] = tuple(acc)
    return f[-1]


def to_phi(v):
    """Z[x]/(x^n - 1) -> Z[x]/(1 + x + ... + x^(n-1)), n prime, basis 1, ..., x^(n-2)."""
    return [c - v[-1] for c in v[:-1]]


def bareiss(A):
    A = [row[:] for row in A]
    n = len(A)
    sign, prev = 1, 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for i in range(k + 1, n):
                if A[i][k] != 0:
                    A[k], A[i] = A[i], A[k]
                    sign = -sign
                    break
            else:
                return 0
        akk = A[k][k]
        for i in range(k + 1, n):
            aik = A[i][k]
            Ai, Ak = A[i], A[k]
            for j in range(k + 1, n):
                Ai[j] = (Ai[j] * akk - aik * Ak[j]) // prev
        prev = akk
    return sign * A[n - 1][n - 1]


def norm_by_matrix(v):
    n = len(v)
    cols = []
    for j in range(n - 1):
        g = v[-j:] + v[:-j] if j else v
        cols.append(to_phi(g))
    return bareiss([[cols[j][i] for j in range(n - 1)] for i in range(n - 1)])


def norm_by_conjugates(v):
    n = len(v)
    acc = list(v)
    for k in range(2, n):
        conj = [0] * n
        for i, c in enumerate(v):
            conj[(i * k) % n] = c
        w = [0] * n
        for i, a in enumerate(acc):
            if a:
                for j, b in enumerate(conj):
                    if b:
                        w[(i + j) % n] += a * b
        last = w[-1]
        acc = [c - last for c in w]            # same element modulo Phi_n
    if any(acc[1:]):
        return None
    return acc[0]


def small_primes(bound):
    sieve = bytearray([1]) * (bound + 1)
    sieve[0:2] = b"\0\0"
    for i in range(2, int(bound ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
    return [i for i in range(bound + 1) if sieve[i]]


PRIMES = small_primes(100000)


def trial_factor(n):
    """(dict of prime exponents, cofactor); cofactor 1 means the factorisation is complete."""
    f = {}
    for q in PRIMES:
        if n == 1:
            break
        while n % q == 0:
            f[q] = f.get(q, 0) + 1
            n //= q
    return f, n


# --------------------------------------------------------------------------------------
# chains
# --------------------------------------------------------------------------------------
def cover_table(sing):
    cov = {}
    for j, S in enumerate(sing):
        for m in S:
            cov[m] = cov.get(m, 0) | (1 << j)
    return cov


def best_chain(sing):
    """Largest number of charts covered by one chain of nested subsets.
    reach[T] = all cover masks of chains with largest member T."""
    cov = cover_table(sing)
    U = sorted(cov, key=lambda m: (popcount(m), m))
    reach = {}
    best = (0, None, None)
    for idx, T in enumerate(U):
        r = {cov[T]: None}
        for Tp in U[:idx]:
            if Tp & T == Tp and Tp != T:
                for cm in reach[Tp]:
                    c2 = cm | cov[T]
                    if c2 not in r:
                        r[c2] = (Tp, cm)
        reach[T] = r
        for cm in r:
            if popcount(cm) > best[0]:
                best = (popcount(cm), T, cm)
    chain = []
    T, cm = best[1], best[2]
    while T is not None:
        chain.append(T)
        pred = reach[T][cm]
        if pred is None:
            break
        T, cm = pred
    return best[0], chain[::-1], cov


class TooManyNodes(Exception):
    pass


def dfs_cover(sing, cap=20000000):
    """Second opinion: one singular subset per chart, pairwise comparable (equality allowed)."""
    order = sorted(range(len(sing)), key=lambda j: len(sing[j]))
    lists = [sorted(sing[j]) for j in order]
    nodes = [0]

    def rec(i, chosen):
        if i == len(lists):
            return list(chosen)
        for T in lists[i]:
            nodes[0] += 1
            if nodes[0] > cap:
                raise TooManyNodes()
            if all((T & c) == T or (T & c) == c for c in chosen):
                chosen.append(T)
                res = rec(i + 1, chosen)
                if res is not None:
                    return res
                chosen.pop()
        return None

    return rec(0, []), nodes[0]


# --------------------------------------------------------------------------------------
# (a) norms
# --------------------------------------------------------------------------------------
print("exact_check.py: independent check of the 11p-family report")
print()
print("(a) norms N(d_T) for all 2047 nonempty T in Z_11, exact over Z, no CRT")

D = {}
NORM = {}
two_ways = True
for mask in range(1, 1 << 11):
    v = minor_groupring(members(mask), 11)
    D[mask] = v
    n1 = norm_by_matrix(v)
    n2 = norm_by_conjugates(v)
    if n1 != n2:
        two_ways = False
    NORM[mask] = n1
check(two_ways, "(a) the two exact norm computations disagree")
print("  regular-representation determinant = product of ten conjugates for all 2047 T: %s" % two_ways)

# known values as a self-test
check(all(NORM[1 << a] == 1 for a in range(11)), "(a) N(d_T) != 1 for a singleton")
check(all(NORM[m] == 11 for m in NORM if popcount(m) == 2), "(a) N(d_T) != 11 for a pair")
check(NORM[2047] == 11 ** 55, "(a) N(det F_11) != 11^55")
print("  self-test: singletons 1, pairs 11, full set 11^55: %s"
      % (all(NORM[1 << a] == 1 for a in range(11)) and all(NORM[m] == 11 for m in NORM if popcount(m) == 2)
         and NORM[2047] == 11 ** 55))

pos = all(NORM[m] > 0 for m in NORM)
had = all(NORM[m] <= popcount(m) ** (5 * popcount(m)) for m in NORM)
check(pos, "(a) some norm is not positive")
check(had, "(a) some norm exceeds the Hadamard bound |T|^(5|T|)")
maxdig = max(len(str(NORM[m])) for m in NORM)
print("  all norms positive: %s; all norms <= |T|^(5|T|): %s; largest norm has %d digits (report: 58)"
      % (pos, had, maxdig))
check(maxdig == 58, "(a) largest norm does not have 58 digits")
crt_ok = (2 ** 30) ** 9 > 4 * 11 ** 55
print("  CRT certificate of the report: (2^30)^9 > 4 * 11^55 = 4 * max |T|^(5|T|): %s" % crt_ok)
check(crt_ok, "(a) nine primes above 2^30 do not exceed four times the Hadamard bound")

# complement identity N(d_(T^c)) = 11^(55 - 10|T|) N(d_T)
comp = all(NORM[2047 ^ m] * 11 ** (10 * popcount(m)) == 11 ** 55 * NORM[m] for m in range(1, 2047))
print("  complement identity N(d_(T^c)) * 11^(10|T|) = 11^55 * N(d_T) for all proper T: %s" % comp)
check(comp, "(a) complement identity fails")


def image(mask, perm):
    r = 0
    for i in range(11):
        if mask >> i & 1:
            r |= 1 << perm[i]
    return r


assert pow(2, 5, 11) != 1 and pow(2, 2, 11) != 1          # 2 generates the units of Z_11
GENS = [[(i + 1) % 11 for i in range(11)], [(2 * i) % 11 for i in range(11)]]
seen = {}
orbits = []
for m in range(1, 1 << 11):
    if m in seen:
        continue
    orb = [m]
    seen[m] = len(orbits)
    stack = [m]
    while stack:
        t = stack.pop()
        for g in GENS:
            u = image(t, g)
            if u not in seen:
                seen[u] = len(orbits)
                orb.append(u)
                stack.append(u)
    orbits.append(orb)
inv = all(len(set(NORM[t] for t in orb)) == 1 for orb in orbits)
print("  orbits of the affine group on nonempty subsets: %d (report: 29); orbit sizes %s"
      % (len(orbits), hist(len(o) for o in orbits)))
print("  norm constant on every orbit (checked on all 2047 T): %s" % inv)
check(len(orbits) == 29, "(a) number of affine orbits is not 29")
check(inv, "(a) norm not constant on an affine orbit")

FACT = {}
cofactors = set()
for val in set(NORM.values()):
    f, c = trial_factor(val)
    FACT[val] = f
    if c != 1:
        cofactors.add(c)
support = sorted(set(q for f in FACT.values() for q in f))
print("  distinct norm values: %d; all factor completely by trial division below 10^5: %s"
      % (len(FACT), not cofactors))
check(not cofactors, "(a) a norm has a prime factor above 10^5: cofactors %s" % sorted(cofactors))
print("  prime support of the norms: %s" % support)
print("  report: %s -> %s" % (REPORT_SUPPORT, "CONFIRMED" if support == REPORT_SUPPORT and not cofactors else "REFUTED"))
check(support == REPORT_SUPPORT, "(a) prime support differs from the report")
for q in support:
    ms = [m for m in NORM if q in FACT[NORM[m]]]
    print("    %3d divides N(d_T) for %4d subsets in %2d orbits; sizes (size:count) %s; exponents (exp:count) %s"
          % (q, len(ms), len(set(seen[m] for m in ms)), hist(popcount(m) for m in ms),
             hist(FACT[NORM[m]][q] for m in ms)))
small = [q for q in (2, 5, 7, 13) if any(NORM[m] % q == 0 for m in NORM)]
print("  small primes 2, 5, 7, 13 dividing some norm: %s" % (small if small else "none"))
print("  summary (a): support %s, 29 orbits, invariance, bound"
      % ("confirmed" if support == REPORT_SUPPORT and not cofactors else "NOT confirmed"))
print()


# --------------------------------------------------------------------------------------
# (b) p = 23, 67, 199, 419
# --------------------------------------------------------------------------------------
def det_mod(A, P):
    """determinant modulo a prime P by Gaussian elimination; A is destroyed."""
    n = len(A)
    d = 1
    for c in range(n):
        piv = -1
        for r in range(c, n):
            if A[r][c]:
                piv = r
                break
        if piv < 0:
            return 0
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        Ac = A[c]
        pc = Ac[c]
        d = d * pc % P
        inv = pow(pc, P - 2, P)
        tail = Ac[c + 1:]
        for r in range(c + 1, n):
            Ar = A[r]
            f = Ar[c] * inv % P
            if f:
                A[r] = [0] * (c + 1) + [(x - f * y) % P for x, y in zip(Ar[c + 1:], tail)]
    return d % P


SUBSETS = [(m, members(m)) for m in range(1, 1 << 11)]
SING = {}          # p -> list of sets of masks, one per chart
BEST = {}          # p -> (max cover, chain, cover table)

print("(b) exceptional primes p = 1 (mod 11): singular subsets for each root, chains")
for p in (23, 67, 199, 419):
    roots1 = [w for w in range(2, p) if pow(w, 11, p) == 1]
    check(len(roots1) == 10, "(b) p=%d: not ten roots of order 11" % p)
    w1 = roots1[0]
    roots = [pow(w1, k, p) for k in range(1, 11)]          # chart k <-> eta -> w1^k
    check(sorted(roots) == roots1, "(b) p=%d: root labelling" % p)
    sing = []
    agree = True
    prodres = dict((m, 1) for m, _ in SUBSETS)
    for w in roots:
        pw = [pow(w, i, p) for i in range(11)]
        Fw = [[pw[(a * b) % 11] for b in range(11)] for a in range(11)]
        S = set()
        for m, T in SUBSETS:
            g = det_mod([[Fw[a][b] for b in T] for a in T], p)
            ev = 0
            for c in reversed(D[m]):
                ev = (ev * w + c) % p
            if g != ev:
                agree = False
            prodres[m] = prodres[m] * g % p
            if g == 0:
                S.add(m)
        sing.append(S)
    SING[p] = sing
    check(agree, "(b) p=%d: Gaussian elimination and reduction of the exact d_T disagree" % p)
    normres = all(prodres[m] == NORM[m] % p for m, _ in SUBSETS)
    check(normres, "(b) p=%d: product over the ten roots is not N(d_T) mod p" % p)
    print("  p = %d: roots of order 11: %s" % (p, roots))
    print("    Gaussian elimination in F_p = exact d_T at x = w for all 2047 T and 10 roots: %s;"
          " product over roots = N(d_T) mod p: %s" % (agree, normres))
    charts, cnt, smin, smax = REPORT_TABLE[p]
    for k, S in enumerate(sing):
        sizes = [popcount(m) for m in S]
        print("    root w^%-2d = %3d: %3d singular subsets, sizes %s, digest %s"
              % (k + 1, roots[k], len(S), hist(sizes), digest(S)))
        check(len(S) == cnt, "(b) p=%d root %d: %d singular subsets, report says %d" % (p, k + 1, len(S), cnt))
    allsizes = set(popcount(m) for S in sing for m in S)
    check(min(allsizes) == smin and max(allsizes) == smax,
          "(b) p=%d: sizes %s, report says %d to %d" % (p, sorted(allsizes), smin, smax))
    # Galois symmetry: Sing(w^k) = u * Sing(w^(k u^2)); complement symmetry: Sing(w^-k) = complements
    sym = True
    for k in range(1, 11):
        for u in range(1, 11):
            perm = [(u * i) % 11 for i in range(11)]
            if set(image(m, perm) for m in sing[(k * u * u) % 11 - 1]) != sing[k - 1]:
                sym = False
        if set(2047 ^ m for m in sing[k - 1]) != sing[(11 - k) - 1]:
            sym = False
    check(sym, "(b) p=%d: Galois / complement symmetry of the singular lists fails" % p)
    print("    Sing(w^k) = u.Sing(w^(k u^2)) and Sing(w^(-k)) = complements of Sing(w^k): %s" % sym)
    print("    singular subsets for the first root: " + " ".join(sname(m) for m in sorted(sing[0], key=lambda m: (popcount(m), m))))
    mx, chain, cov = best_chain(sing)
    BEST[p] = (mx, chain, cov)
    # p | N(d_T) iff singular somewhere; valuation >= number of roots
    iff = all((NORM[m] % p == 0) == (m in cov) for m, _ in SUBSETS)
    val = all(FACT[NORM[m]].get(p, 0) >= popcount(cov[m]) for m in cov)
    check(iff, "(b) p=%d: 'p | N(d_T) iff singular for some root' fails" % p)
    check(val, "(b) p=%d: v_p(N(d_T)) < number of roots at which T is singular" % p)
    print("    subsets singular for at least one root: %d; p | N(d_T) exactly for these: %s"
          % (len(cov), iff))
    print("    number of roots at which a singular subset is singular (roots:subsets): %s;"
          " v_p(N(d_T)) (v:subsets): %s"
          % (hist(popcount(c) for c in cov.values()), hist(FACT[NORM[m]][p] for m in cov)))
    pairs = sum(1 for a in cov for b in cov if a != b and a & b == a)
    try:
        found, nodes = dfs_cover(sing)
        dfs_txt = "depth-first search (%d nodes): %s" % (nodes, "chain found" if found else "no covering chain")
        check((found is not None) == (mx == 10), "(b) p=%d: the two chain searches disagree" % p)
    except TooManyNodes:
        found = None
        dfs_txt = "depth-first search: stopped at the node cap, no verdict"
    print("    strict inclusions between singular subsets: %d; largest number of roots covered by one chain: %d of 10"
          % (pairs, mx))
    print("      e.g. " + " < ".join("%s[roots %s]" % (sname(m), ",".join(str(j + 1) for j in range(10) if cov[m] >> j & 1))
                                    for m in chain))
    print("    covering chain: %s (dynamic programme); %s; report: none"
          % ("EXISTS" if mx == 10 else "none", dfs_txt))
    check(mx < 10, "(b) p=%d: a covering chain exists, the report says none" % p)
counts_ok = all(len(S) == REPORT_TABLE[p][1] for p in (23, 67, 199, 419) for S in SING[p])
print("  summary (b): singular subsets per root %s; most roots covered by one chain: %s; covering chain %s"
      % ("110, 22, 22, 22 as in the report" if counts_ok else "DIFFER from the report",
         ", ".join("%d of 10 for p = %d" % (BEST[p][0], p) for p in (23, 67, 199, 419)),
         "exists for none of the four primes" if all(BEST[p][0] < 10 for p in BEST) else "EXISTS for some p"))
print()


# --------------------------------------------------------------------------------------
# (c) p = 3
# --------------------------------------------------------------------------------------
def prem3(a, h):
    """remainder of a modulo the monic h over F_3 (coefficient lists, low degree first)."""
    a = [c % 3 for c in a]
    dh = len(h) - 1
    for i in range(len(a) - 1, dh - 1, -1):
        c = a[i]
        if c:
            for j in range(dh + 1):
                a[i - dh + j] = (a[i - dh + j] - c * h[j]) % 3
    return a[:dh]


def pmul3(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] = (r[i + j] + x * y) % 3
    return r


def enc(c):
    return c[0] + 3 * c[1] + 9 * c[2] + 27 * c[3] + 81 * c[4]


def dec(e):
    return [e // 3 ** i % 3 for i in range(5)]


class F243:
    def __init__(self, h):
        self.h = h
        for g in range(3, 243):
            gp = dec(g)
            cur = [1, 0, 0, 0, 0]
            exp = []
            for _ in range(242):
                exp.append(enc(cur))
                cur = prem3(pmul3(cur, gp), h)
            if enc(cur) == 1 and len(set(exp)) == 242:
                break
        else:
            raise RuntimeError("no generator")
        self.exp = exp
        self.log = dict((e, i) for i, e in enumerate(exp))
        self.add = [[enc([(x + y) % 3 for x, y in zip(dec(a), dec(b))]) for b in range(243)] for a in range(243)]
        self.neg = [enc([(-x) % 3 for x in dec(a)]) for a in range(243)]
        lx = self.log[3]                                    # 3 encodes x
        self.xpow = [exp[(lx * i) % 242] for i in range(11)]

    def mul(self, a, b):
        if a == 0 or b == 0:
            return 0
        return self.exp[(self.log[a] + self.log[b]) % 242]

    def det(self, A):
        n = len(A)
        d = 1
        flip = False
        exp, log, add, neg = self.exp, self.log, self.add, self.neg
        for c in range(n):
            piv = -1
            for r in range(c, n):
                if A[r][c]:
                    piv = r
                    break
            if piv < 0:
                return 0
            if piv != c:
                A[c], A[piv] = A[piv], A[c]
                flip = not flip
            pc = A[c][c]
            d = self.mul(d, pc)
            linv = (242 - log[pc]) % 242
            Ac = A[c]
            for r in range(c + 1, n):
                Ar = A[r]
                if Ar[c]:
                    lf = (log[Ar[c]] + linv) % 242
                    for j in range(c + 1, n):
                        if Ac[j]:
                            Ar[j] = add[Ar[j]][neg[exp[(lf + log[Ac[j]]) % 242]]]
        return neg[d] if flip else d


print("(c) p = 3")
check(pow(3, 5, 11) == 1 and 3 % 11 != 1, "(c) the order of 3 modulo 11 is not 5")
PHI = [1] * 11
quintics = []
for e in range(243):
    h = dec(e) + [1]
    if not any(prem3(PHI, h)):
        quintics.append(h)
print("  monic quintic divisors of Phi_11 mod 3 (low degree first): %s" % quintics)
check(len(quintics) == 2, "(c) Phi_11 mod 3 does not have exactly two monic quintic divisors")
prod_ok = len(quintics) == 2 and pmul3(quintics[0], quintics[1]) == PHI
lowdeg = [[a, 1] for a in range(3)] + [[a, b, 1] for a in range(3) for b in range(3)]
irr = all(any(prem3(h, g)) for h in quintics for g in lowdeg)
print("  their product is Phi_11 mod 3: %s; neither has a factor of degree 1 or 2 (irreducible): %s"
      % (prod_ok, irr))
check(prod_ok and irr, "(c) factorisation of Phi_11 mod 3")

sing3 = []
agree3 = True
for h in quintics:
    K = F243(h)
    check(K.xpow[0] == 1 and K.xpow[1] != 1 and K.mul(K.xpow[10], K.xpow[1]) == 1, "(c) x is not of order 11")
    Fx = [[K.xpow[(a * b) % 11] for b in range(11)] for a in range(11)]
    S = set()
    for m, T in SUBSETS:
        g = K.det([[Fx[a][b] for b in T] for a in T])
        red = enc(prem3(list(D[m]), h))
        if g != red:
            agree3 = False
        if g == 0:
            S.add(m)
    sing3.append(S)
SING[3] = sing3
check(agree3, "(c) Gaussian elimination in F_243 and reduction of the exact d_T disagree")
print("  Gaussian elimination in F_3[x]/(h) = exact d_T reduced mod (3, h), all 2047 T, both h: %s" % agree3)
charts, cnt, smin, smax = REPORT_TABLE[3]
for j, S in enumerate(sing3):
    print("  chart h%d: %d singular subsets, sizes %s" % (j + 1, len(S), hist(popcount(m) for m in S)))
    print("    " + " ".join(sname(m) for m in sorted(S, key=lambda m: (popcount(m), m))))
    check(len(S) == cnt, "(c) chart %d: %d singular subsets, report says %d" % (j + 1, len(S), cnt))
sizes3 = set(popcount(m) for S in sing3 for m in S)
check(sizes3 == {5, 6}, "(c) sizes over both charts are %s, report says 5, 6" % sorted(sizes3))
print("  sizes over both charts: %s (report: 5, 6; note that each chart has a single size)" % sorted(sizes3))
mx3, chain3, cov3 = best_chain(sing3)
BEST[3] = (mx3, chain3, cov3)
iff3 = all((NORM[m] % 3 == 0) == (m in cov3) for m, _ in SUBSETS)
check(iff3, "(c) '3 | N(d_T) iff singular in some chart' fails")
print("  subsets singular in some chart: %d; 3 | N(d_T) exactly for these: %s; charts per subset %s; v_3(N) %s"
      % (len(cov3), iff3, hist(popcount(c) for c in cov3.values()), hist(FACT[NORM[m]][3] for m in cov3)))
comp3 = set(2047 ^ m for m in sing3[0]) == sing3[1]
print("  the singular subsets of one chart are the complements of those of the other: %s" % comp3)
ncov = sum(1 for a in sing3[0] for b in sing3[1] if a & b == a or a & b == b)
print("  covering chain: %s; comparable pairs (one subset per chart): %d; e.g. %s"
      % ("exists" if mx3 == 2 else "NONE", ncov,
         " < ".join("%s[chart %s]" % (sname(m), ",".join(str(j + 1) for j in range(2) if cov3[m] >> j & 1)) for m in chain3)))
check(mx3 == 2, "(c) no covering chain for p = 3, the report exhibits one")
ra, rb = to_mask(REPORT_CHAIN_3[0]), to_mask(REPORT_CHAIN_3[1])
rep_ok = ra in cov3 and rb in cov3 and (cov3[ra] | cov3[rb]) == 3 and ra & rb == ra
print("  the chain of the report, 01247 < 012457: %s (01247 singular in chart %s, 012457 in chart %s)"
      % ("covering" if rep_ok else "NOT covering",
         ",".join(str(j + 1) for j in range(2) if cov3.get(ra, 0) >> j & 1) or "none",
         ",".join(str(j + 1) for j in range(2) if cov3.get(rb, 0) >> j & 1) or "none"))
check(rep_ok, "(c) the chain of the report is not a covering chain")

# base 3 above 11
print("  base 3 above 11: residue field F_11[x]/(x^2 + x + 1)")
irr11 = all((t * t + t + 1) % 11 for t in range(11))
check(irr11 and 11 % 3 == 2, "(c) x^2 + x + 1 is not irreducible modulo 11")


def mul121(u, v):
    a, b = u
    c, d = v
    return ((a * c - b * d) % 11, (a * d + b * c - b * d) % 11)


XP = [(1, 0), (0, 1), (10, 10)]
check(mul121(XP[1], XP[1]) == XP[2] and mul121(XP[2], XP[1]) == XP[0], "(c) powers of x in F_121")
minors3 = []
for m in range(1, 8):
    T = members(m, 3)
    tot = (0, 0)
    for perm in permutations(range(len(T))):
        sgn = 1
        for i in range(len(T)):
            for j in range(i + 1, len(T)):
                if perm[i] > perm[j]:
                    sgn = -sgn
        term = (1, 0)
        for i in range(len(T)):
            term = mul121(term, XP[(T[i] * T[perm[i]]) % 3])
        tot = ((tot[0] + sgn * term[0]) % 11, (tot[1] + sgn * term[1]) % 11)
    v = minor_groupring(T, 3)
    a, b = v[0] - v[2], v[1] - v[2]
    check(tot == (a % 11, b % 11), "(c) F_3 minor: Leibniz in F_121 and exact value disagree")
    minors3.append((sname(m), tot, a * a - a * b + b * b))
print("    minors (T, value a + b x, exact norm in Z[zeta_3]): "
      + "; ".join("%s: %d+%dx, N=%d" % (n, t[0], t[1], nm) for n, t, nm in minors3))
nz3 = all(t != (0, 0) for _, t, _ in minors3)
n3 = all(nm > 0 and nm % 11 != 0 and trial_factor(nm)[0].keys() <= {3} for _, _, nm in minors3)
print("    x^2+x+1 irreducible mod 11 (one chart, 121 elements): %s; all 7 minors nonzero: %s;"
      " all norms are powers of 3: %s" % (irr11, nz3, n3))
check(nz3 and n3, "(c) a principal minor of F_3 is singular above 11")
print("  summary (c): 2 charts, 22 singular subsets per chart, covering chain exists in Z_11 x Z_3,"
      " no singular minor of F_3 above 11: %s"
      % ("as in the report" if not any(x.startswith("(c)") for x in FAIL) else "DIFFERS"))
print()


# --------------------------------------------------------------------------------------
# (d) end-to-end
# --------------------------------------------------------------------------------------
def is_prime(n):
    """deterministic Miller-Rabin for n < 3.3 * 10^24"""
    if n < 2:
        return False
    bases = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for q in bases:
        if n % q == 0:
            return n == q
    d, s = n - 1, 0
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


def prime_1_mod(N, above):
    ell = above - above % N + 1
    while ell <= above or not is_prime(ell):
        ell += N
    return ell


def root_of_order(N, ell, prime_divisors):
    for g in range(2, 1000):
        w = pow(g, (ell - 1) // N, ell)
        if pow(w, N, ell) == 1 and all(pow(w, N // r, ell) != 1 for r in prime_divisors):
            return w
    raise RuntimeError("no root found")


def level_sets(Kset, p):
    c = [0] * 11
    for a, _ in Kset:
        c[a] += 1
    return [to_mask([a for a in range(11) if c[a] > m]) for m in range(p)]


def charts_obstructed(Kset, p):
    lv = set(t for t in level_sets(Kset, p) if t)
    return sum(1 for S in SING[p] if lv & S)


def structured(chain_desc, p, rng):
    """index set whose level sets contain the given chain (largest member first)."""
    while True:
        mu = [rng.choice((1, 1, 2)) for _ in chain_desc]
        top = rng.random() < 0.4
        bot = rng.random() < 0.4
        if sum(mu) + top + bot <= p:
            break
    levels = []
    if top:
        rest = [a for a in range(11) if not chain_desc[0] >> a & 1]
        extra = rng.sample(rest, rng.randint(0, len(rest)))
        levels.append(chain_desc[0] | to_mask(extra))
    for t, k in zip(chain_desc, mu):
        levels += [t] * k
    if bot:
        mem = members(chain_desc[-1])
        levels.append(to_mask(rng.sample(mem, rng.randint(1, len(mem)))))
    Kset = []
    for a in range(11):
        ca = sum(1 for t in levels if t >> a & 1)
        for b in rng.sample(range(p), ca):
            Kset.append((a, b))
    return Kset


print("(d) end-to-end: principal minors of F_(11p) modulo a prime l = 1 (mod 11p); the criterion is not used")
rng = random.Random(20261128)
d_all_nonzero = True
for p in (3, 23, 67):
    N = 11 * p
    ell1 = prime_1_mod(N, 2 ** 61)
    ell2 = prime_1_mod(N, ell1)
    tabs = []
    for ell in (ell1, ell2):
        w = root_of_order(N, ell, (11, p))
        tabs.append((ell, [pow(w, i, ell) for i in range(N)]))
    crt = [[next(k for k in range(N) if k % 11 == a and k % p == b) for b in range(p)] for a in range(11)]
    mx, chain, cov = BEST[p]
    # candidate chains: the best one, and pairs of nested subsets singular for different roots
    cands = [chain[::-1]]
    prs = [(b, a) for a in cov for b in cov if a != b and a & b == a and popcount(cov[a] | cov[b]) >= 2]
    rng.shuffle(prs)
    cands += [list(x) for x in prs[:40]]
    n_random = 200
    n_chain = 800 if p == 3 else 200
    sets = []
    for _ in range(n_random):                              # unstructured
        s = rng.randint(2, min(N, 72))
        ks = rng.sample(range(N), s)
        sets.append(("random", [(k % 11, k % p) for k in ks]))
    for i in range(n_chain):                               # level sets singular in several charts
        ch = cands[0] if 2 * i < n_chain else rng.choice(cands)
        sets.append(("chain", structured(ch, p, rng)))
    nonzero = 0
    second = 0
    zero_both = 0
    obst = {"random": [], "chain": []}
    sizes = []
    for kind, Kset in sets:
        idx = [crt[a][b] for a, b in Kset]
        check(len(set(idx)) == len(idx), "(d) repeated index")
        sizes.append(len(idx))
        obst[kind].append(charts_obstructed(Kset, p))
        ell, pw = tabs[0]
        val = det_mod([[pw[(k * l) % N] for l in idx] for k in idx], ell)
        if val == 0:
            second += 1
            ell, pw = tabs[1]
            val = det_mod([[pw[(k * l) % N] for l in idx] for k in idx], ell)
            if val == 0:
                zero_both += 1
        if val:
            nonzero += 1
    ncharts = len(SING[p])
    print("  order %d = 11 * %d, l = %d: %d index sets, sizes %d to %d" % (N, p, ell1, len(sets), min(sizes), max(sizes)))
    print("    %d uniformly random sets: number of charts above %d with a singular level set (charts:sets) %s"
          % (n_random, p, hist(obst["random"])))
    print("    %d sets built on singular chains (best chain covers %d of %d charts): (charts:sets) %s"
          % (n_chain, mx, ncharts, hist(obst["chain"])))
    print("    minors nonzero modulo l: %d of %d; needed the second prime: %d; zero modulo both primes: %d"
          % (nonzero, len(sets), second, zero_both))
    if nonzero != len(sets):
        d_all_nonzero = False
    check(nonzero == len(sets), "(d) order %d: a principal minor vanishes modulo two primes" % N)
print("  summary (d): %s" % ("every sampled minor of F_33, F_253, F_737 is nonzero" if d_all_nonzero
                             else "SOME sampled minor was not shown nonzero"))
print()

if FAIL:
    print("DISCREPANCIES (%d):" % len(FAIL))
    for x in FAIL:
        print("  " + x)
else:
    print("all checks passed")
sys.stderr.write("elapsed %.1f s\n" % (time.time() - START))
