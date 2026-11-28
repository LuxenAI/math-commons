#!/usr/bin/env python3
"""
exact_check.py -- independent exact check of the double-block report (README.md in this folder).

Written by a referee pass from the statements of the report alone.  It imports nothing from the
repository and shares no code with db_check.py or with the scripts of the higher-order and
second-order folders.  Python 3.9, standard library only, fixed seeds.

    python3 exact_check.py > exact_check.txt        (about half a minute)

What is tested
  (0)  The arithmetic itself: the valuation routine against a division-free determinant.
  (a)  Lemma 0(a) and 0(c), q-adically, in (Z/q^r)[zeta_q] for q = 2, 3, 5, 7, 11, 13.
  (b0) Lemma 0(b): the L D L^T factorisation and its partial sums, as identities modulo a prime l.
  (b1) Proposition 1 as an identity modulo a prime l = 1 (mod N), Sigma built from the definitions.
  (c)  Theorem 2: v(D_K) computed exactly in (Z/q^r)[zeta_q] against e + (q-1)(beta-sigma) v_q(d_S),
       on base 10 above 11 (all four charts), base 12 above 13 and base 18 above 19 (v_q(d_S) = 2),
       together with the intermediate valuations of Steps A-D of the proof on a sample.
  (x)  Sets outside the hypotheses ((H2) fails; sigma > beta): the valuation is only reported.
Not tested: charts with residue field larger than F_q (so base 15 above 7 is reached only through
the identity (b1) modulo l), the window coefficients of Remark 2, and the order-105 counts.

Arithmetic.  O = Z_q[zeta] is handled modulo q^r in the basis of the powers of zeta (the vector
(1,...,1) is zero).  pi = zeta - 1 is a uniformizer and v(pi) = 1.  The valuation of a determinant
is found by elimination with unit pivots; when no entry of the remaining matrix is a unit the
whole matrix is divided by pi (exactly) and the precision drops by one.  The result is exact as
long as the precision (q-1)r exceeds the largest elementary divisor, otherwise an error is raised
and the computation is repeated with larger r.  No floating point is used anywhere.
"""
import random
import struct
import sys
import time
from itertools import combinations
from math import comb

T_START = time.time()
FAILS = []


def fail(msg):
    FAILS.append(msg)
    print('  FAIL: ' + msg)


# ----------------------------------------------------------------------------------------------
# 1. The ring O / q^r O
# ----------------------------------------------------------------------------------------------

class PrecisionError(Exception):
    """The precision ran out; args[0] is a lower bound for the valuation found so far."""


class Ring:
    """O/q^r O, O = Z_q[zeta].  An element sum c_i zeta^i (0 <= i < q, c_i mod q^r) is stored as
    one integer with q slots of W bits; products are cyclic convolutions done by one integer
    multiplication."""

    def __init__(self, q, r):
        self.q, self.r = q, r
        self.Q = Q = q ** r
        self.P = (q - 1) * r                       # pi-adic precision of the ring
        bound = 2 * (q * Q * Q + Q)
        self.wb = wb = max(8, (bound.bit_length() + 7) // 8)
        self.W = W = 8 * wb
        self.nbytes = q * wb
        self.fold = W * q
        self.mask = (1 << (W * q)) - 1
        self.sdiv = (1 << W) - 1                   # x mod sdiv = sum of the coefficients
        self.fmt = ('<%dQ' % q) if wb == 8 else None
        self.newton = 1
        while (1 << self.newton) < self.P:
            self.newton += 1
        self.pi = self.sub(self.mono(1, 1), 1)
        self._pipow = [1]

    def coeffs(self, x):
        b = x.to_bytes(self.nbytes, 'little')
        if self.fmt:
            return struct.unpack(self.fmt, b)
        wb = self.wb
        return [int.from_bytes(b[i:i + wb], 'little') for i in range(0, self.nbytes, wb)]

    def pack(self, c):
        if self.fmt:
            return int.from_bytes(struct.pack(self.fmt, *c), 'little')
        wb = self.wb
        return int.from_bytes(b''.join([v.to_bytes(wb, 'little') for v in c]), 'little')

    def red(self, z):
        z = (z & self.mask) + (z >> self.fold)
        Q = self.Q
        return self.pack([v % Q for v in self.coeffs(z)])

    def mul(self, x, y):
        return self.red(x * y)

    def neg(self, x):
        Q = self.Q
        return self.pack([(Q - v) % Q for v in self.coeffs(x)])

    def add(self, x, y):
        return self.red(x + y)

    def sub(self, x, y):
        Q = self.Q
        return self.pack([(a - b) % Q for a, b in zip(self.coeffs(x), self.coeffs(y))])

    def mono(self, c, k):
        """c * zeta^k"""
        return (c % self.Q) << (self.W * (k % self.q))

    def pipow(self, k):
        while len(self._pipow) <= k:
            self._pipow.append(self.mul(self._pipow[-1], self.pi))
        return self._pipow[k]

    def is_unit(self, x):
        return (x % self.sdiv) % self.q != 0

    def divpi(self, x):
        """Some y with (zeta - 1) y = x.  x must be divisible by pi; y is determined modulo
        pi^(P-1).  Uses sum c_i zeta^i = (zeta - 1) sum s_j zeta^j, s_j = -(c_0 + ... + c_j),
        after adding a multiple of (1,...,1) that makes the coefficient sum zero modulo q^r."""
        c = self.coeffs(x)
        Q = self.Q
        s = sum(c)
        if s % self.q:
            raise ArithmeticError('divpi: not divisible')
        t = (-(s // self.q)) % Q
        acc = 0
        out = []
        for v in c:
            acc += v + t
            out.append((-acc) % Q)
        return self.pack(out)

    def inv(self, x):
        """inverse of a unit, by Newton iteration"""
        c0 = (x % self.sdiv) % self.q
        y = pow(c0, -1, self.q)
        Q = self.Q
        for _ in range(self.newton):
            c = self.coeffs(self.red(x * y))
            t = self.pack([(2 - c[0]) % Q] + [(Q - v) % Q for v in c[1:]])
            y = self.red(y * t)
        return y

    def val(self, x, P=None):
        """valuation of x; None if x = 0 to the precision P"""
        if P is None:
            P = self.P
        v = 0
        while v < P:
            if self.is_unit(x):
                return v
            x = self.divpi(x)
            v += 1
        return None


_RINGS = {}


def ring(q, r):
    if (q, r) not in _RINGS:
        _RINGS[(q, r)] = Ring(q, r)
    return _RINGS[(q, r)]


def det_val(R, A, P=None, unit=False):
    """Valuation of det A for a square matrix A over R whose entries are known modulo pi^P.
    With unit=True returns (valuation, u, P') where det = pi^valuation * u and the unit u is known
    modulo pi^P'.  Raises PrecisionError(lower bound) if the precision runs out."""
    n = len(A)
    A = [row[:] for row in A]
    if P is None:
        P = R.P
    total = 0
    u = 1
    sdiv, q = R.sdiv, R.q
    red, neg, mul, dp = R.red, R.neg, R.mul, R.divpi
    while n:
        if P < 1:
            raise PrecisionError(total)
        piv = None
        for i in range(n):
            row = A[i]
            for j in range(n):
                if (row[j] % sdiv) % q:
                    piv = (i, j)
                    break
            if piv:
                break
        if piv is None:
            for row in A:
                for j in range(n):
                    row[j] = dp(row[j])
            total += n
            P -= 1
            continue
        i, j = piv
        prow = A.pop(i)
        p = prow.pop(j)
        if unit:
            u = mul(u, p)
            if (i + j) & 1:
                u = neg(u)
        pinv = R.inv(p)
        rng = range(n - 1)
        for row in A:
            a = row.pop(j)
            if a:
                m = neg(mul(a, pinv))
                for k in rng:
                    row[k] = red(m * prow[k] + row[k])
        n -= 1
    if unit:
        return total, u, P
    return total


# ----------------------------------------------------------------------------------------------
# 2. Z/q^R: roots of unity, valuations of the minors d_T of F_M, a division-free determinant
# ----------------------------------------------------------------------------------------------

def teichmuller_roots(M, q, RR):
    """the primitive M-th roots of unity in Z/q^RR (q = 1 mod M); one per chart"""
    QR = q ** RR
    out = []
    for g in range(1, q):
        o, x = 1, g
        while x != 1:
            x = x * g % q
            o += 1
        if o == M:
            t = pow(g, q ** (RR - 1), QR)
            assert pow(t, M, QR) == 1
            out.append(t)
    return out


def val_det_Zq(A, q, RR):
    """v_q(det A) for an integer matrix known modulo q^RR; None if it is not below the precision"""
    n = len(A)
    A = [row[:] for row in A]
    prec = RR
    QR = q ** RR
    total = 0
    while n:
        piv = None
        for i in range(n):
            for j in range(n):
                if A[i][j] % q:
                    piv = (i, j)
                    break
            if piv:
                break
        if piv is None:
            prec -= 1
            if prec < 1:
                return None
            for row in A:
                for j in range(n):
                    row[j] //= q
            total += n
            QR //= q
            continue
        i, j = piv
        prow = A.pop(i)
        p = prow.pop(j)
        pinv = pow(p, -1, QR)
        for row in A:
            a = row.pop(j)
            if a:
                m = a * pinv % QR
                for k in range(n - 1):
                    row[k] = (row[k] - m * prow[k]) % QR
        n -= 1
    return total


def det_dp(A, mod):
    """division-free determinant modulo mod (expansion along rows, memoised on column sets)"""
    n = len(A)
    f = [0] * (1 << n)
    f[0] = 1
    for mask in range(1, 1 << n):
        row = A[bin(mask).count('1') - 1]
        s = 0
        for j in range(n):
            if mask >> j & 1:
                t = row[j] * f[mask ^ (1 << j)]
                if bin(mask >> (j + 1)).count('1') & 1:
                    s -= t
                else:
                    s += t
        f[mask] = s % mod
    return f[-1]


class Chart:
    """A chart for base M above q with q = 1 (mod M): a primitive M-th root of unity eta in Z_q."""

    def __init__(self, M, q, eta, RR):
        self.M, self.q, self.eta, self.RR = M, q, eta, RR
        self.QR = q ** RR
        self.pw = [pow(eta, k, self.QR) for k in range(M)]
        self.memo = {0: 0}

    def v(self, T):
        """v_q(d_T); None if d_T = 0 modulo q^RR (treated as: d_T = 0)"""
        mask = 0
        for a in T:
            mask |= 1 << a
        if mask not in self.memo:
            S = sorted(T)
            A = [[self.pw[a * b % self.M] for b in S] for a in S]
            self.memo[mask] = val_det_Zq(A, self.q, self.RR)
        return self.memo[mask]


# ----------------------------------------------------------------------------------------------
# 3. Arithmetic modulo a prime l
# ----------------------------------------------------------------------------------------------

def is_prime(n):
    if n < 2:
        return False
    small = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small:
        if n % p == 0:
            return n == p
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in small:                     # deterministic below 3.3e24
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


def prime_1_mod(N, start):
    l = start - start % N + 1
    while l <= start or not is_prime(l):
        l += N
    return l


def root_of_unity(N, l):
    """an element of exact order N modulo the prime l = 1 (mod N)"""
    fac = [p for p in range(2, N + 1) if N % p == 0 and is_prime(p)]
    g = 2
    while True:
        w = pow(g, (l - 1) // N, l)
        if all(pow(w, N // p, l) != 1 for p in fac):
            return w
        g += 1


def det_mod(A, l):
    A = [row[:] for row in A]
    n = len(A)
    d = 1
    for i in range(n):
        p = None
        for k in range(i, n):
            if A[k][i]:
                p = k
                break
        if p is None:
            return 0
        if p != i:
            A[i], A[p] = A[p], A[i]
            d = -d
        ri = A[i]
        d = d * ri[i] % l
        inv = pow(ri[i], -1, l)
        for k in range(i + 1, n):
            rk = A[k]
            f = rk[i] * inv % l
            if f:
                for j in range(i + 1, n):
                    rk[j] = (rk[j] - f * ri[j]) % l
    return d % l


def inv_mod(A, l):
    n = len(A)
    A = [row[:] + [1 if i == j else 0 for j in range(n)] for i, row in enumerate(A)]
    for i in range(n):
        p = None
        for k in range(i, n):
            if A[k][i]:
                p = k
                break
        if p is None:
            return None
        A[i], A[p] = A[p], A[i]
        inv = pow(A[i][i], -1, l)
        A[i] = [x * inv % l for x in A[i]]
        for k in range(n):
            if k != i and A[k][i]:
                f = A[k][i]
                A[k] = [(x - f * y) % l for x, y in zip(A[k], A[i])]
    return [row[n:] for row in A]


def projector(Z, X, l):
    """P(x, x') = Z[x, X] Z[X, X]^(-1) Z[X, x'] for all x, x' (the definition in the Setting)"""
    n = len(Z)
    X = sorted(X)
    inv = inv_mod([[Z[x][y] for y in X] for x in X], l)
    if inv is None:
        return None
    left = [[sum(Z[x][X[s]] * inv[s][t] for s in range(len(X))) % l for t in range(len(X))]
            for x in range(n)]
    return [[sum(left[x][t] * Z[X[t]][y] for t in range(len(X))) % l for y in range(n)]
            for x in range(n)]


# ----------------------------------------------------------------------------------------------
# (0) self-test of the arithmetic
# ----------------------------------------------------------------------------------------------

def det_dp_ring(R, A):
    """division-free determinant over R (expansion along rows, memoised on column sets)"""
    n = len(A)
    f = [0] * (1 << n)
    f[0] = 1
    for mask in range(1, 1 << n):
        row = A[bin(mask).count('1') - 1]
        s = 0
        for j in range(n):
            if mask >> j & 1:
                t = R.mul(row[j], f[mask ^ (1 << j)])
                if bin(mask >> (j + 1)).count('1') & 1:
                    t = R.neg(t)
                s = R.add(s, t)
        f[mask] = s
    return f[-1]


def part_0():
    print('(0) Self-test: valuation by elimination against a division-free determinant')
    rnd = random.Random(7)
    n = bad = 0
    for q, r in [(2, 12), (3, 10), (5, 8), (7, 7), (11, 8), (13, 8), (19, 8)]:
        R = ring(q, r)
        x = R.pipow(q - 1)
        if R.val(x) != q - 1 or R.val(R.mono(q, 0)) != q - 1 or R.val(R.mono(q * q, 0)) != 2 * (q - 1):
            bad += 1
            fail('self-test: valuation of q, q=%d' % q)
        for _ in range(40):
            m = rnd.randint(1, 5)
            A = [[R.mul(R.pack([rnd.randrange(R.Q) for _ in range(q)]), R.pipow(rnd.choice([0, 0, 1, 2, 5])))
                  for _ in range(m)] for _ in range(m)]
            d = det_dp_ring(R, A)
            want = R.val(d)
            n += 1
            try:
                t, u, P = det_val(R, A, unit=True)
                diff = R.val(R.sub(d, R.mul(u, R.pipow(t))))
                good = want == t and (diff is None or diff >= min(R.P, t + P))
            except PrecisionError:
                good = want is None
            if not good:
                bad += 1
                fail('self-test: q=%d' % q)
    print('  %d random matrices over seven rings, valuation and value agree in %d' % (n, n - bad))


# ----------------------------------------------------------------------------------------------
# (a) Lemma 0(a) and 0(c), q-adically
# ----------------------------------------------------------------------------------------------

def explicit_PB(R, B):
    """The matrix P_B over O as explicit entries: P_B(b, b') = - det [[Z_BB, Z_Bb'], [Z_bB, 0]] / Delta_B.
    Returns (matrix, precision): entries are known modulo pi^precision.  Raises ArithmeticError if
    an entry is not integral."""
    q = R.q
    B = sorted(B)
    ZBB = [[R.mono(1, x * y) for y in B] for x in B]
    t0, u0, p0 = det_val(R, ZBB, unit=True)
    u0inv = R.inv(u0)
    prec = p0
    PB = [[0] * q for _ in range(q)]
    for b in range(q):
        for b2 in range(q):
            A = [ZBB[i] + [R.mono(1, B[i] * b2)] for i in range(len(B))]
            A.append([R.mono(1, b * y) for y in B] + [0])
            t1, u1, p1 = det_val(R, A, unit=True)
            if t1 < t0:
                raise ArithmeticError('P_B entry not integral')
            x = R.mul(R.mul(u1, u0inv), R.pipow(t1 - t0))
            PB[b][b2] = R.neg(x)
            prec = min(prec, t1 - t0 + min(p0, p1))
    return PB, prec


def part_a():
    print('(a) Lemma 0(a), 0(c): valuations of minors of F_q and of P_B in (Z/q^r)[zeta_q]')
    rnd = random.Random(1001)
    for q, r, exhaustive in [(2, 12, True), (3, 10, True), (5, 8, True), (7, 7, True),
                             (11, 8, False), (13, 8, False)]:
        R = ring(q, r)
        # ---- (a1) Lemma 0(a): every m x m minor of F_q has valuation C(m, 2)
        n = bad = 0
        if exhaustive:
            pairs = [(X, Y) for m in range(1, q + 1)
                     for X in combinations(range(q), m) for Y in combinations(range(q), m)]
        else:
            pairs = []
            for _ in range(400):
                m = rnd.randint(1, q)
                pairs.append((rnd.sample(range(q), m), rnd.sample(range(q), m)))
        for X, Y in pairs:
            v = det_val(R, [[R.mono(1, x * y) for y in Y] for x in X])
            n += 1
            if v != comb(len(X), 2):
                bad += 1
                fail('Lemma 0(a) q=%d X=%s Y=%s v=%d' % (q, list(X), list(Y), v))
        print('  q=%2d  (a1) minors of F_q%s: %d, valuation C(m,2) in %d'
              % (q, ' (all)' if exhaustive else ' (random)', n, n - bad))
        # ---- (a2) Lemma 0(c): det P_B[X, Y] = (-1)^m det [[Z_BB, Z_BY], [Z_XB, 0]] / Delta_B
        n = bad = 0
        if q <= 3:
            triples = [(B, X, Y) for be in range(1, q + 1) for B in combinations(range(q), be)
                       for m in range(1, be + 1)
                       for X in combinations(range(q), m) for Y in combinations(range(q), m)]
        else:
            triples = []
            for _ in range(300):
                be = rnd.randint(1, q)
                m = rnd.randint(1, be)
                triples.append((rnd.sample(range(q), be), rnd.sample(range(q), m),
                                rnd.sample(range(q), m)))
        for B, X, Y in triples:
            B, X, Y = list(B), list(X), list(Y)
            vB = det_val(R, [[R.mono(1, x * y) for y in B] for x in B])
            A = [[R.mono(1, x * y) for y in B + Y] for x in B]
            A += [[R.mono(1, x * y) for y in B] + [0] * len(Y) for x in X]
            v = det_val(R, A) - vB
            n += 1
            if v != comb(len(X), 2) or vB != comb(len(B), 2):
                bad += 1
                fail('Lemma 0(c) q=%d B=%s X=%s Y=%s v=%d' % (q, B, X, Y, v))
        print('         (a2) minors of P_B, m <= |B|, by the bordered determinant: %d, '
              'valuation C(m,2) in %d' % (n, n - bad))
        # ---- (a3) the same with P_B as an explicit matrix over O
        nB = n = bad = 0
        sizes = sorted(set([1, 2, min(3, q), (q + 1) // 2, q - 1, q]))
        for be in sizes:
            B = sorted(rnd.sample(range(q), be))
            try:
                PB, prec = explicit_PB(R, B)
            except ArithmeticError:
                fail('P_B not integral, q=%d B=%s' % (q, B))
                continue
            nB += 1
            # sanity of the construction: P_B(b, b') = zeta^(b b') for b' in B
            for b in range(q):
                for b2 in B:
                    if R.val(R.sub(PB[b][b2], R.mono(1, b * b2)), prec) is not None:
                        fail('P_B construction, q=%d B=%s' % (q, B))
            for _ in range(40):
                m = rnd.randint(1, be)
                X = rnd.sample(range(q), m)
                Y = rnd.sample(range(q), m)
                v = det_val(R, [[PB[x][y] for y in Y] for x in X], P=prec)
                n += 1
                if v != comb(m, 2):
                    bad += 1
                    fail('Lemma 0(c) explicit q=%d B=%s X=%s Y=%s v=%d' % (q, B, X, Y, v))
        print('         (a3) P_B built entrywise for %d sets B (integral in all): %d minors, '
              'valuation C(m,2) in %d' % (nB, n, n - bad))


# ----------------------------------------------------------------------------------------------
# (b0) Lemma 0(b) and (b1) Proposition 1, modulo a prime
# ----------------------------------------------------------------------------------------------

def part_b0():
    print('(b0) Lemma 0(b): Z = L D L^T in a random enumeration, the formula for L, and the '
          'partial sums against P_B and R_B from their definitions, modulo l')
    rnd = random.Random(2002)
    for q in (3, 5, 7, 11, 13):
        l = prime_1_mod(q, 10 ** 15)
        zeta = root_of_unity(q, l)
        Z = [[pow(zeta, b * b2 % q, l) for b2 in range(q)] for b in range(q)]
        nenum = nid = bad = 0
        for _ in range(4):
            order = list(range(q))
            rnd.shuffle(order)
            A = [[Z[x][y] for y in order] for x in order]
            # L D L^T by elimination in the given order
            L = [[0] * q for _ in range(q)]
            D = [0] * q
            W = [row[:] for row in A]
            ok = True
            for k in range(q):
                D[k] = W[k][k]
                if D[k] == 0:
                    ok = False
                    break
                inv = pow(D[k], -1, l)
                for j in range(k, q):
                    L[j][k] = W[j][k] * inv % l
                for i in range(k + 1, q):
                    for j in range(k + 1, q):
                        W[i][j] = (W[i][j] - L[i][k] * D[k] * L[j][k]) % l
            if not ok:
                fail('Lemma 0(b): a leading minor vanishes modulo l, q=%d' % q)
                continue
            nenum += 1
            lead = [1] + [det_mod([r[:k] for r in A[:k]], l) for k in range(1, q + 1)]
            for k in range(q):
                nid += 1
                if D[k] != lead[k + 1] * pow(lead[k], -1, l) % l:
                    bad += 1
                    fail('Lemma 0(b): D_k, q=%d' % q)
                for j in range(q):
                    nid += 1
                    if j < k:
                        good = L[j][k] == 0
                    else:
                        rows = list(range(k)) + [j]
                        num = det_mod([[A[x][y] for y in range(k + 1)] for x in rows], l)
                        good = L[j][k] == num * pow(lead[k + 1], -1, l) % l
                    if not good:
                        bad += 1
                        fail('Lemma 0(b): formula for L, q=%d' % q)
            for beta in range(q + 1):
                B = order[:beta]
                PB = projector(Z, B, l) if beta else [[0] * q for _ in range(q)]
                for jb in range(q):
                    for jb2 in range(q):
                        lo = sum(L[jb][k] * D[k] * L[jb2][k] for k in range(beta)) % l
                        hi = sum(L[jb][k] * D[k] * L[jb2][k] for k in range(beta, q)) % l
                        b, b2 = order[jb], order[jb2]
                        nid += 2
                        if lo != PB[b][b2] or hi != (Z[b][b2] - PB[b][b2]) % l:
                            bad += 1
                            fail('Lemma 0(b): partial sums, q=%d beta=%d' % (q, beta))
                        if (b in B or b2 in B) and hi != 0:
                            bad += 1
                            fail('Lemma 0(b): R_B does not vanish on B, q=%d' % q)
        print('  q=%2d  l=%d: %d enumerations, %d identities, %d hold' % (q, l, nenum, nid, nid - bad))


def part_b1():
    print('(b1) Proposition 1: D_K = D_(K_in) * det(R_S (x) P_B + rho) modulo l = 1 (mod N), '
          'all objects from their definitions')
    rnd = random.Random(3003)
    for M, q, ncase in [(15, 7, 30), (10, 11, 30), (6, 7, 30), (21, 5, 20)]:
        N = M * q
        l = prime_1_mod(N, 10 ** 15)
        w = root_of_unity(N, l)
        nu = next(x for x in range(N) if x % M == 1 and x % q == 0)
        nu2 = next(x for x in range(N) if x % M == 0 and x % q == 1)
        eta, zeta = pow(w, nu, l), pow(w, nu2, l)
        FM = [[pow(eta, a * a2 % M, l) for a2 in range(M)] for a in range(M)]
        Z = [[pow(zeta, b * b2 % q, l) for b2 in range(q)] for b in range(q)]
        # the entry of F_N at k <-> (a, b), k' <-> (a', b') is w^(k k') = eta^(a a') zeta^(b b')
        for _ in range(20):
            k, k2 = rnd.randrange(N), rnd.randrange(N)
            assert pow(w, k * k2 % N, l) == FM[k % M][k2 % M] * Z[k % q][k2 % q] % l
        done = hold = skipped = 0
        n_k1_empty = n_full_B = n_rows_in_B = n_out_empty = 0
        side = side_bad = 0
        while done < ncase:
            if done % 6 == 5:                    # B = Z_q (then R_B = 0 and K1 is empty)
                S = rnd.sample(range(M), rnd.randint(1, 3))
                beta = q
            else:
                S = rnd.sample(range(M), rnd.randint(1, M - 1))
                beta = rnd.randint(1, q - 1)
            B = rnd.sample(range(q), beta)
            p_in = rnd.choice([0.0, 0.15, 0.3, 0.6])
            p_out = rnd.choice([0.08, 0.15, 0.3])
            K = set((a, b) for a in S for b in B)
            for a in range(M):
                for b in range(q):
                    if a in S:
                        if b not in B and rnd.random() < p_in:
                            K.add((a, b))
                    elif rnd.random() < p_out:
                        K.add((a, b))
            K = sorted(K)
            Kin = [u for u in K if u[0] in S]
            Kout = [u for u in K if u[0] not in S]
            K1 = [u for u in Kin if u[1] not in B]
            if len(K1) > 16 or len(Kout) > 10 or len(K) > 60:
                continue
            PS = projector(FM, S, l)
            PB = projector(Z, B, l)
            if PS is None or PB is None:
                skipped += 1
                continue
            RS = [[(FM[a][a2] - PS[a][a2]) % l for a2 in range(M)] for a in range(M)]
            RB = [[(Z[b][b2] - PB[b][b2]) % l for b2 in range(q)] for b in range(q)]

            def minor_FN(R_, C_):
                return det_mod([[FM[a][a2] * Z[b][b2] % l for (a2, b2) in C_] for (a, b) in R_], l)

            def minor_KB(R_, C_):
                return det_mod([[FM[a][a2] * RB[b][b2] % l for (a2, b2) in C_] for (a, b) in R_], l)

            DK = minor_FN(K, K)
            DKin = minor_FN(Kin, Kin)
            if DKin == 0:
                skipped += 1                    # hypothesis D_(K_in) != 0 not available modulo l
                continue
            d1 = minor_KB(K1, K1)
            # side claims used in the proof
            Ss, Bs = sorted(S), sorted(B)
            dS = det_mod([[FM[a][a2] for a2 in Ss] for a in Ss], l)
            dB = det_mod([[Z[b][b2] for b2 in Bs] for b in Bs], l)
            side += 4
            if d1 == 0:
                side_bad += 1
                fail('Prop 1: det K_B[K1,K1] = 0 although D_(K_in) != 0, N=%d' % N)
                continue
            if DKin != pow(dS, len(B), l) * pow(dB, len(S), l) * d1 % l:
                side_bad += 1
                fail('Prop 1: D_(K_in) != d_S^|B| Delta_B^|S| det K_B[K1,K1], N=%d' % N)
            if any(RS[a][a2] for a in S for a2 in range(M)) or any(RS[a][a2] for a in range(M) for a2 in S):
                side_bad += 1
                fail('R_S does not vanish on S, N=%d' % N)
            if any(RB[b][b2] for b in B for b2 in range(q)):
                side_bad += 1
                fail('R_B does not vanish on B, N=%d' % N)
            d1inv = pow(d1, -1, l)
            rho = [[minor_KB(K1 + [u], K1 + [u2]) * d1inv % l for u2 in Kout] for u in Kout]
            Sigma = [[(RS[u[0]][u2[0]] * PB[u[1]][u2[1]] + rho[i][j]) % l
                      for j, u2 in enumerate(Kout)] for i, u in enumerate(Kout)]
            for i, u in enumerate(Kout):
                if u[1] in B:
                    n_rows_in_B += 1
                    side += 1
                    if any(rho[i]):
                        side_bad += 1
                        fail('rho(u, .) != 0 for u with b in B, N=%d' % N)
            done += 1
            n_k1_empty += not K1
            n_full_B += beta == q
            n_out_empty += not Kout
            if DK == DKin * det_mod(Sigma, l) % l:
                hold += 1
            else:
                fail('Proposition 1, N=%d S=%s B=%s K=%s' % (N, Ss, Bs, K))
        print('  N=%3d = %2d*%2d  l=%d: %d sets, identity holds in %d (skipped %d); K1 empty in %d, '
              'B = Z_q in %d, K_out empty in %d; rows of K_out with b in B: %d (rho = 0 there); '
              'side identities %d of %d'
              % (N, M, q, l, done, hold, skipped, n_k1_empty, n_full_B, n_out_empty, n_rows_in_B,
                 side - side_bad, side))


# ----------------------------------------------------------------------------------------------
# (c) Theorem 2
# ----------------------------------------------------------------------------------------------

def fibres(K):
    f = {}
    for a, b in K:
        f.setdefault(a, set()).add(b)
    return f


def level_sets(K, q):
    f = fibres(K)
    return [frozenset(a for a in f if len(f[a]) > k) for k in range(q)]


def e_of(K):
    return sum(comb(len(x), 2) for x in fibres(K).values())


def hypotheses(ch, K, S, B):
    """(H1), (H2), (H3) of Theorem 2 checked from the statement.
    Returns (H1, H2 incl. sigma <= beta, H3, sigma, description of the level sets correct)."""
    q = ch.q
    f = fibres(K)
    S = set(S)
    B = set(B)
    beta = len(B)
    h1 = all(B <= f.get(a, set()) for a in S)
    outs = [f[a] for a in f if a not in S]
    sigma = max([len(x) for x in outs]) if outs else 0
    h2 = (not outs) or any(all(y <= x for y in outs) for x in outs)
    T = level_sets(K, q)
    h3 = all(ch.v(T[k]) == 0 for k in range(q) if k < sigma or k >= beta)
    # the description of the level sets given after the statement
    desc = True
    for k in range(q):
        if k < sigma:
            desc &= T[k] == frozenset(S | set(a for a in f if a not in S and len(f[a]) > k))
        elif k < beta:
            desc &= T[k] == frozenset(S)
        else:
            desc &= T[k] <= S
    return h1, h2 and sigma <= beta, h3, sigma, desc


def v_minor(ch, K, r0):
    """v(D_K) in the chart, exactly; None if the precision is insufficient even at 4 r0"""
    K = sorted(K)
    M = ch.M
    for r in (r0, 2 * r0, 4 * r0):
        if r > ch.RR:
            break
        R = ring(ch.q, r)
        pw = [x % R.Q for x in ch.pw]
        A = [[R.mono(pw[a * a2 % M], b * b2) for (a2, b2) in K] for (a, b) in K]
        try:
            return det_val(R, A)
        except PrecisionError:
            continue
    return None


def make_K(rnd, ch, S, sigma, beta, nout, nested, extra, mode='double'):
    """A random K containing S x B.
    mode 'double': the fibres outside S lie in one of them, B', of size sigma.
    mode 'split' : two different fibres of size sigma outside S (so (H2) fails), the others inside
                   their union."""
    M, q = ch.M, ch.q
    if beta > q or sigma > q:
        return None
    B = rnd.sample(range(q), beta)
    Bc = [b for b in range(q) if b not in B]
    fib = {}
    for a in S:
        fib[a] = set(B) | set(rnd.sample(Bc, rnd.randint(0, min(extra, len(Bc)))))
    out = [a for a in range(M) if a not in S]
    if sigma > 0:
        if nout > len(out):
            return None
        for _ in range(60):
            if nested == 'in':
                if sigma > beta:
                    return None
                Bp = rnd.sample(B, sigma)
            elif nested == 'disjoint':
                if sigma > len(Bc):
                    return None
                Bp = rnd.sample(Bc, sigma)
            elif nested == 'super':               # B inside B' (only for sigma > beta)
                Bp = B + rnd.sample(Bc, sigma - beta)
            else:
                Bp = rnd.sample(range(q), sigma)
            if nested != 'mixed' or not set(Bp) <= set(B):
                break
        else:
            return None
        pts = rnd.sample(out, nout)
        fib[pts[0]] = set(Bp)
        if mode == 'split':
            if nout < 2 or sigma >= q:
                return None
            other = rnd.choice([b for b in range(q) if b not in Bp])
            Bp2 = set(Bp)
            Bp2.remove(rnd.choice(Bp))
            Bp2.add(other)
            fib[pts[1]] = Bp2
            union = sorted(set(Bp) | Bp2)
            for a in pts[2:]:
                fib[a] = set(rnd.sample(union, rnd.randint(1, sigma)))
        else:
            for a in pts[1:]:
                fib[a] = set(rnd.sample(Bp, rnd.randint(1, sigma)))
    K = sorted((a, b) for a in fib for b in fib[a])
    return K, sorted(B)


def singular_sets(ch):
    """all S with d_S != 0 and d_S in q, by brute force over the subsets of Z_M"""
    M = ch.M
    out = []
    for mask in range(1, 1 << M):
        S = [a for a in range(M) if mask >> a & 1]
        v = ch.v(S)
        if v:
            out.append(S)
    return out


def run_theorem2(rnd, label, charts, pools, combos, per, r0, extra_of, weight=None):
    """Draw sets with (H1)-(H3) for every parameter combination and compare v(D_K) with the
    formula.  pools[i] = list of admissible S for charts[i]."""
    n = ok = undet = 0
    nonnested = 0
    by_delta = {}
    by_sigma = {}
    by_nout = {}
    sizes_S = set()
    maxK = 0
    desc_bad = 0
    mult_other = 0
    for (sigma, delta, nout, nested) in combos:
        got = tries = 0
        while got < per and tries < 4000:
            tries += 1
            ci = rnd.randrange(len(charts))
            ch = charts[ci]
            S = rnd.choice(pools[ci])
            if weight and rnd.random() > weight(S):
                continue
            g = make_K(rnd, ch, S, sigma, sigma + delta, nout, nested, extra_of(S))
            if g is None:
                continue
            K, B = g
            h1, h2, h3, sg, desc = hypotheses(ch, K, S, B)
            if not (h1 and h2 and h3) or sg != sigma:
                continue
            vS = ch.v(S)
            if vS is None:
                continue
            got += 1
            n += 1
            desc_bad += not desc
            mult_other += sum(1 for T in level_sets(K, ch.q) if T == frozenset(S)) != delta
            pred = e_of(K) + (ch.q - 1) * delta * vS
            v = v_minor(ch, K, r0)
            f = fibres(K)
            Bp = max([f[a] for a in f if a not in S], key=len) if sigma else set()
            nonnested += bool(sigma) and not Bp <= set(B)
            by_delta[delta] = by_delta.get(delta, 0) + 1
            by_sigma[sigma] = by_sigma.get(sigma, 0) + 1
            by_nout[nout if sigma else 0] = by_nout.get(nout if sigma else 0, 0) + 1
            sizes_S.add(len(S))
            maxK = max(maxK, len(K))
            if v is None:
                undet += 1
                fail('%s: valuation not determined, S=%s B=%s K=%s' % (label, S, B, K))
            elif v == pred:
                ok += 1
            else:
                fail('%s: chart eta=%d mod %d, S=%s, B=%s, sigma=%d, K=%s: v(D_K)=%d, predicted %d (e=%d)'
                     % (label, ch.eta % ch.q, ch.q, S, B, sigma, K, v, pred, e_of(K)))
        if got < per:
            print('  note: only %d of %d sets found for sigma=%d delta=%d nout=%d %s'
                  % (got, per, sigma, delta, nout, nested))
    if desc_bad:
        fail('%s: description of the level sets wrong in %d sets' % (label, desc_bad))
    print('  %s: %d sets, formula holds in %d; %d not nested; by beta-sigma %s; by sigma %s; '
          'by number of fibres outside S %s; |S| in %s; |K| up to %d; S is a level set of '
          'multiplicity other than beta - sigma in %d'
          % (label, n, ok, nonnested, dict(sorted(by_delta.items())), dict(sorted(by_sigma.items())),
             dict(sorted(by_nout.items())), sorted(sizes_S), maxK, mult_other))
    return n, ok


def step_checks(rnd, charts, pools, ncase):
    """Steps A-D of the proof of Theorem 2, q-adically, with P_B, R_B, R_S, rho from the definitions.
    d_S R_S(a, a') = det F_M[S + a, S + a'] is used to stay integral."""
    q = charts[0].q
    R = ring(q, 8)
    Q = R.Q
    cnt = {'A': [0, 0], 'B': [0, 0], 'C': [0, 0], 'D': [0, 0], 'E': [0, 0]}
    done = 0
    undet = 0
    while done < ncase:
        ci = rnd.randrange(len(charts))
        ch = charts[ci]
        M = ch.M
        S = rnd.choice(pools[ci])
        if len(S) > 4:
            continue
        sigma = rnd.randint(1, 3)
        delta = rnd.randint(0, 2)
        nested = rnd.choice(['in', 'mixed', 'mixed', 'disjoint'])
        g = make_K(rnd, ch, S, sigma, sigma + delta, rnd.randint(1, 3), nested, 2)
        if g is None:
            continue
        K, B = g
        h1, h2, h3, sg, desc = hypotheses(ch, K, S, B)
        if not (h1 and h2 and h3) or sg != sigma:
            continue
        beta = len(B)
        f = fibres(K)
        Kin = [u for u in K if u[0] in S]
        Kout = [u for u in K if u[0] not in S]
        K1 = [u for u in Kin if u[1] not in B]
        if len(K1) > 7 or len(Kout) > 7:
            continue
        nu = (q - 1) * ch.v(S)
        e_in = sum(comb(len(f[a]), 2) for a in S)
        e_out = e_of(K) - e_in
        e1 = sum(i for a in S for i in range(beta, len(f[a])))
        pw = [x % Q for x in ch.pw]
        try:
            PB, pB = explicit_PB(R, B)
            RBm = [[R.sub(R.mono(1, b * b2), PB[b][b2]) for b2 in range(q)] for b in range(q)]

            def KB(R_, C_):
                return [[R.mul(RBm[b][b2], pw[a * a2 % M]) for (a2, b2) in C_] for (a, b) in R_]

            # Step A: v(det K_B[K1, K1]) = e1 and v(D_(K_in)) = e_in + beta nu
            if K1:
                t0, u0, p0 = det_val(R, KB(K1, K1), P=pB, unit=True)
            else:
                t0, u0, p0 = 0, 1, pB
            cnt['A'][0] += 1
            vin = v_minor(ch, Kin, 8)
            if t0 == e1 and vin == e_in + beta * nu:
                cnt['A'][1] += 1
            else:
                fail('Step A: S=%s B=%s K=%s: %d vs e1=%d; v(D_Kin)=%s vs %d'
                     % (S, B, K, t0, e1, vin, e_in + beta * nu))
            # Step B: v(rho(u, u')) >= beta
            u0inv = R.inv(u0)
            rho = {}
            prho = pB
            goodB = True
            for u in Kout:
                for u2 in Kout:
                    try:
                        t, u1, p1 = det_val(R, KB(K1 + [u], K1 + [u2]), P=pB, unit=True)
                        if t - e1 < beta:
                            goodB = False
                        rho[u, u2] = R.mul(R.mul(u1, u0inv), R.pipow(max(t - e1, 0)))
                        prho = min(prho, t - e1 + min(p0, p1))
                    except PrecisionError as ex:      # zero to the precision reached
                        if ex.args[0] - e1 < beta:
                            goodB = False
                        rho[u, u2] = 0
                        prho = min(prho, ex.args[0] - e1)
            cnt['B'][0] += 1
            if goodB:
                cnt['B'][1] += 1
            else:
                fail('Step B: S=%s B=%s K=%s' % (S, B, K))
            # Step C: v(det Pi) = e_out - nu sigma, Pi = (R_S (x) P_B)[K_out, K_out]
            Ss = sorted(S)
            dS = det_dp([[ch.pw[a * a2 % M] for a2 in Ss] for a in Ss], ch.QR)
            assert val_det_Zq([[dS]], q, ch.RR) == ch.v(S)
            outs = sorted(set(a for a, b in Kout))
            dR = {}
            for a in outs:
                for a2 in outs:
                    dR[a, a2] = det_dp([[ch.pw[x * y % M] for y in Ss + [a2]] for x in Ss + [a]],
                                       ch.QR) % Q
            Pi = [[R.mul(PB[b][b2], dR[a, a2]) for (a2, b2) in Kout] for (a, b) in Kout]
            target = e_out - nu * sigma + nu * len(Kout)
            cnt['C'][0] += 1
            vPi = det_val(R, Pi, P=pB)
            if vPi == target:
                cnt['C'][1] += 1
            else:
                fail('Step C: S=%s B=%s K=%s: v(det d_S Pi)=%d, expected %d' % (S, B, K, vPi, target))
            # Step D: v(det(Pi + rho)) = e_out - nu sigma
            dSq = dS % Q
            Sg = [[R.add(Pi[i][j], R.mul(rho[u, u2], dSq)) for j, u2 in enumerate(Kout)]
                  for i, u in enumerate(Kout)]
            cnt['D'][0] += 1
            vSg = det_val(R, Sg, P=min(pB, prho))
            if vSg == target:
                cnt['D'][1] += 1
            else:
                fail('Step D: S=%s B=%s K=%s: v(det d_S Sigma)=%d, expected %d' % (S, B, K, vSg, target))
            # Step E / Proposition 1 in valuations: v(D_K) = v(D_(K_in)) + v(det Sigma)
            cnt['E'][0] += 1
            vK = v_minor(ch, K, 8)
            if vK is not None and vin is not None and vK == vin + vSg - nu * len(Kout):
                cnt['E'][1] += 1
            else:
                fail('Step E: S=%s B=%s K=%s' % (S, B, K))
        except PrecisionError:
            undet += 1
            fail('steps: precision insufficient, S=%s B=%s K=%s' % (S, B, K))
        done += 1
    print('  (c6) Steps of the proof on %d sets (base 10 above 11; P_B, R_B, R_S, rho from the '
          'definitions): A (e1 and v(D_Kin)) %d/%d, B (v(rho) >= beta, all entries) %d/%d, '
          'C (v(det Pi) = e_out - nu sigma) %d/%d, D (same for Pi + rho) %d/%d, '
          'E (v(D_K) = v(D_Kin) + v(det Sigma)) %d/%d'
          % (done, cnt['A'][1], cnt['A'][0], cnt['B'][1], cnt['B'][0], cnt['C'][1], cnt['C'][0],
             cnt['D'][1], cnt['D'][0], cnt['E'][1], cnt['E'][0]))


def part_c():
    print('(c) Theorem 2: v(D_K) = e + (q-1)(beta - sigma) v_q(d_S), exact valuations')
    rnd = random.Random(4004)
    RR = 40
    # ---------------- base 10 above 11
    M, q = 10, 11
    charts = [Chart(M, q, eta, RR) for eta in teichmuller_roots(M, q, RR)]
    sing = [singular_sets(ch) for ch in charts]
    for ch, L in zip(charts, sing):
        by = {}
        for S in L:
            by[(len(S), ch.v(S))] = by.get((len(S), ch.v(S)), 0) + 1
        print('  base 10 above 11, chart eta = %d mod 11: %d singular sets with d_S != 0, '
              '(|S|, v_11(d_S)) -> count: %s' % (ch.eta % q, len(L), dict(sorted(by.items()))))
    zero = sum(1 for ch in charts for m, v in ch.memo.items() if v is None)
    print('  subsets of Z_10 with d_T = 0 modulo 11^%d in some chart: %d' % (RR, zero))

    combos = []
    for sigma in range(4):
        for delta in range(4):
            if sigma == 0:
                combos.append((0, delta, 0, 'in'))
                continue
            for nout in range(1, 5):
                for nested in ('in', 'mixed', 'disjoint'):
                    combos.append((sigma, delta, nout, nested))
    run_theorem2(rnd, '(c1) base 10 above 11, S singular, sigma <= 3, beta - sigma <= 3', charts, sing,
                 combos, 3, 8, lambda S: 3 if len(S) <= 4 else 2,
                 weight=lambda S: 1.0 if len(S) <= 4 else 0.35)
    # larger blocks: sigma up to 6, beta up to q, including B = Z_q
    combos2 = []
    for sigma, delta in [(4, 1), (5, 2), (6, 1), (4, 4), (2, 6), (1, 8), (3, 8), (1, 10), (0, 11),
                         (2, 9), (0, 7), (5, 5), (6, 5)]:
        for nested in ('in', 'mixed'):
            if nested == 'mixed' and sigma + delta == q:
                continue
            combos2.append((sigma, delta, 0 if sigma == 0 else 2, nested))
    run_theorem2(rnd, '(c2) base 10 above 11, S singular, larger blocks (sigma <= 6, beta <= 11)',
                 charts, [[S for S in L if len(S) <= 4] for L in sing], combos2, 1, 8, lambda S: 2)
    # S not singular
    nons = []
    for ch in charts:
        L = []
        while len(L) < 40:
            S = sorted(rnd.sample(range(M), rnd.randint(1, 5)))
            if ch.v(S) == 0:
                L.append(S)
        nons.append(L)
    combos3 = [(sigma, delta, nout, nested) for sigma in range(1, 4) for delta in range(3)
               for nout in (1, 3) for nested in ('in', 'mixed')]
    combos3 += [(0, delta, 0, 'in') for delta in range(1, 4)]
    run_theorem2(rnd, '(c3) base 10 above 11, S not singular (prediction v = e)', charts, nons,
                 combos3, 2, 8, lambda S: 3)
    # steps of the proof
    step_checks(rnd, charts, sing, 60)

    # ---------------- base 12 above 13 (M not square-free: some d_T vanish; (H3) excludes them)
    M2, q2 = 12, 13
    charts2 = [Chart(M2, q2, eta, RR) for eta in teichmuller_roots(M2, q2, RR)][:2]
    sing2 = [[S for S in singular_sets(ch) if len(S) <= 5] for ch in charts2]
    zero2 = sum(1 for ch in charts2 for m, v in ch.memo.items() if v is None)
    print('  base 12 above 13, two charts: singular S with d_S != 0 and |S| <= 5: %s; '
          'subsets with d_T = 0: %d (excluded by (H3))' % ([len(L) for L in sing2], zero2))
    combos4 = [(sigma, delta, nout, nested) for sigma in range(0, 3) for delta in range(0, 3)
               for nout in (1, 2) for nested in ('in', 'mixed') if sigma or (nout == 1 and nested == 'in')]
    combos4 = [(s, d, n if s else 0, ne) for (s, d, n, ne) in combos4]
    run_theorem2(rnd, '(c4) base 12 above 13, S singular', charts2, sing2, combos4, 2, 8, lambda S: 1)

    # ---------------- base 18 above 19: a set with v_19(d_S) = 2
    M3, q3 = 18, 19
    ch3 = Chart(M3, q3, teichmuller_roots(M3, q3, RR)[0], RR)
    deep = []
    for S in combinations(range(M3), 5):
        v = ch3.v(S)
        if v is not None and v >= 2:
            deep.append(list(S))
    print('  base 18 above 19, chart eta = %d mod 19: %d five-element S with v_19(d_S) >= 2 '
          '(values %s), e.g. %s'
          % (ch3.eta % q3, len(deep), sorted(set(ch3.v(S) for S in deep)), deep[:2]))
    if deep:
        combos5 = [(1, 1, 1, 'in'), (1, 1, 1, 'disjoint'), (1, 1, 2, 'mixed'), (2, 1, 1, 'mixed'),
                   (1, 2, 1, 'mixed'), (0, 1, 0, 'in'), (0, 2, 0, 'in'), (2, 2, 2, 'mixed'),
                   (1, 0, 1, 'mixed'), (2, 1, 2, 'in')]
        run_theorem2(rnd, '(c5) base 18 above 19, v_19(d_S) = 2', [ch3], [deep], combos5, 2, 8,
                     lambda S: 1)
    else:
        print('  (c5) not run: no such set')

    # ---------------- outside the hypotheses: report only
    print('(x) Outside the hypotheses of Theorem 2 (no claim is made there; reported only)')
    # (x1) (H2) fails in the mildest way: two different fibres of size sigma outside S, the
    # others inside their union U, |U| = sigma + 1
    hist = {}
    nx = blind = bound_ok = 0
    one = {}                      # beta - sigma = 1: (window-blind, some S + A singular) -> count
    for sigma in (1, 2, 3):
        for delta in (1, 2, 3):
            for nout in (2, 3, 4):
                for nested in ('in', 'mixed'):
                    got = tries = 0
                    while got < (20 if delta == 1 else 3) and tries < 6000:
                        tries += 1
                        ci = rnd.randrange(4)
                        ch = charts[ci]
                        S = rnd.choice(sing[ci])
                        if len(S) > 4:
                            continue
                        g = make_K(rnd, ch, S, sigma, sigma + delta, nout, nested, 2, mode='split')
                        if g is None:
                            continue
                        K, B = g
                        h1, h2, h3, sg, desc = hypotheses(ch, K, S, B)
                        if not (h1 and h3) or h2 or sg != sigma:
                            continue
                        v = v_minor(ch, K, 8)
                        if v is None:
                            continue
                        f = fibres(K)
                        outs = [a for a in f if a not in S]
                        U = set().union(*[f[a] for a in outs])
                        got += 1
                        nx += 1
                        x = v - e_of(K)
                        floor_ = (q - 1) * max(0, len(B) - len(U))
                        blind += x >= q - 1
                        bound_ok += x >= floor_
                        key = (delta, x - floor_)
                        hist[key] = hist.get(key, 0) + 1
                        if delta == 1:
                            hidden = any(ch.v(list(S) + list(A)) != 0
                                         for k in range(1, len(outs) + 1) for A in combinations(outs, k))
                            one[(x >= q - 1, hidden)] = one.get((x >= q - 1, hidden), 0) + 1
    print('  (x1) (H1), (H3) hold, sigma <= beta, S singular with v_11(d_S) = 1, but two different '
          'fibres of size sigma outside S; U = union of the fibres outside S, |U| = sigma + 1: %d sets' % nx)
    for delta in (1, 2, 3):
        row = sorted((k[1], c) for k, c in hist.items() if k[0] == delta)
        print('       beta - sigma = %d (beta - |U| = %d): v(D_K) - e - 10(beta - |U|) -> count: %s'
              % (delta, delta - 1, dict(row)))
    print('       v(D_K) - e >= 10(beta - |U|) in %d of %d; v(D_K) >= e + q - 1 (window-blind in the '
          'chart, although (H2) fails) in %d' % (bound_ok, nx, blind))
    print('       beta - sigma = 1 (S a level set of multiplicity one): window-blind and S + A singular '
          'for some set A of points outside S: %d; window-blind, no such A: %d; not blind, some such A: %d; '
          'not blind, no such A: %d'
          % (one.get((True, True), 0), one.get((True, False), 0), one.get((False, True), 0),
             one.get((False, False), 0)))
    # (x2) sigma > beta
    hist = {}
    nx = 0
    for beta in (1, 2, 3):
        for over in (1, 2):
            for nested in ('super', 'mixed'):
                got = tries = 0
                while got < 4 and tries < 3000:
                    tries += 1
                    ci = rnd.randrange(4)
                    ch = charts[ci]
                    S = rnd.choice(sing[ci])
                    if len(S) > 4:
                        continue
                    g = make_K(rnd, ch, S, beta + over, beta, rnd.randint(1, 3), nested, 2)
                    if g is None:
                        continue
                    K, B = g
                    f = fibres(K)
                    outs = [f[a] for a in f if a not in S]
                    sg = max(len(x) for x in outs)
                    one = any(all(y <= x for y in outs) for x in outs)
                    T = level_sets(K, q)
                    h3 = all(ch.v(T[k]) == 0 for k in range(q) if k < sg or k >= beta)
                    if sg != beta + over or not one or not h3:
                        continue
                    v = v_minor(ch, K, 8)
                    if v is None:
                        continue
                    got += 1
                    nx += 1
                    key = (over, v - e_of(K))
                    hist[key] = hist.get(key, 0) + 1
    print('  (x2) (H1), (H3) as stated, fibres outside S inside one of them, but sigma > beta '
          '(then (H3) covers every level; the formula would give e - 10(sigma - beta)): %d sets' % nx)
    for over in (1, 2):
        row = sorted((k[1], c) for k, c in hist.items() if k[0] == over)
        print('       sigma - beta = %d: v(D_K) - e -> count: %s' % (over, dict(row)))


def main():
    part_0()
    part_a()
    part_b0()
    part_b1()
    part_c()
    sys.stderr.write('elapsed %.1f s\n' % (time.time() - T_START))
    if FAILS:
        print('CHECKS FAILED: %d' % len(FAILS))
        sys.exit(1)
    print('all checks passed')


if __name__ == '__main__':
    main()
