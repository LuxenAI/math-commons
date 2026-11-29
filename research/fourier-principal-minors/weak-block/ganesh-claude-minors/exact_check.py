#!/usr/bin/env python3
"""
exact_check.py -- independent exact check of Theorem W of the weak-block report
(research/fourier-principal-minors/weak-block/ganesh-claude-minors/README.md).

Written by a referee pass from the statement of the theorem alone.  It shares no
code with wb_check.py or with any script of the other reports (none of them was
opened).  Python 3.9, standard library only, fixed seeds.

Setting.  N = qM with q a prime, q = 1 (mod M).  Then the M-th roots of unity lie
in Z_q, a chart is a primitive M-th root of unity eta in Z_q (taken modulo q^r),
and the ring O of the report is Z_q[zeta_q].  It is modelled exactly as

    O_r = (Z/q^r)[pi] / E(pi),   E(X) = ((1+X)^q - 1)/X  (Eisenstein),  zeta = 1 + pi,

with the valuation v(pi) = 1, v(q) = q - 1.  For K in Z_M x Z_q the minor
D_K = det(eta^(aa') zeta^(bb')) is reduced by Gaussian elimination with FULL
pivoting (the pivot is an entry of least valuation of the remaining block).  All
multipliers are then integral and every entry of the pivot row is divisible by the
pivot, so no precision is lost: the reduced matrix stays correct modulo q^r, and
v(D_K) is the sum of the valuations of the pivots, exact as soon as each of them
is < (q-1) r.  The run aborts otherwise.

Statement tested (Theorem W).  S x B in K with |B| = beta, d_S = 0 mod q, d_S != 0;
the fibres of K outside S have at most sigma >= 1 elements, one has sigma, and
their union U has sigma + 1 < beta elements; d_(T_k) != 0 mod q for all k >= beta
and all k < sigma - 1.  L = {a not in S : c_a = sigma}, s_a = sum of K_a,

    Q = sum_(a,a' in L) s_a s_a' Cof_(a,a') E_(a,a')   (mod q),

Cof the cofactor of F_M[S+L, S+L] and E the bordered minor of F_M[S, S], with the
signs of Theorem 3 of the second-order report.  Then

    v(D_K) >= e + (q-1)(beta - sigma - 1) v_q(d_S) + 1,  equality  <=>  Q != 0 mod q.

Everything is computed from (K, S) by the definitions: the fibres, e, the level
sets and the hypotheses (W1)-(W3) are read off K, d_T modulo q and v_q(d_S) from
F_M in the chart, Q from cofactors and bordered minors of F_M modulo q.

Parts.
  0   arithmetic self-tests.
  1   base 10 above 11, the four charts: random K under the hypotheses, sigma in
      {1,2,3}, beta - sigma in {2,3}, two to five fibres outside S; with a single
      fibre of size sigma, with several of equal sum, with S + L singular.
  2   base 12 above 13, the four charts.
  3   base 18 above 19, two charts, S with v_19(d_S) = 2 (and 1).
  4   probes outside the hypotheses (reported, no verdict): |U| = sigma + 1 = beta;
      |U| = sigma + 2 < beta; (W3) violated at a level below sigma - 1.

Not covered: charts whose residue field is larger than F_q (base 15 above 7, the
case of order 105), the counts and the sample of the order-105 section, and the
intermediate statements of the proof, which are only tested through the result.

Run:  python3 exact_check.py > exact_check.txt      (about one minute)
"""
import sys
import time
import random
import itertools
from math import comb

BIG = 10 ** 9


class PrecisionError(Exception):
    pass


# ----------------------------------------------------------------------------
# the ring O_r
# ----------------------------------------------------------------------------
class Ring:
    def __init__(self, q, r):
        self.q = q
        self.r = r
        n = self.n = q - 1
        MOD = self.MOD = q ** r
        self.P = n * r                      # precision in units of v
        self.EC = [comb(q, j + 1) for j in range(n)]   # pi^n = -sum EC[j] pi^j
        self.G = [comb(q, j + 2) for j in range(n)]    # q = -pi * sum G[j] pi^j
        s = self.s = 3 * MOD.bit_length() + 2 * n.bit_length() + 2
        self.mask = (1 << s) - 1
        self.shift = s * n
        self.lowmask = (1 << (s * n)) - 1
        cur = [(-c) % MOD for c in self.EC]            # pi^n
        self.RED = []
        for _ in range(n - 1):                          # pi^(n+i), i < n-1
            self.RED.append(cur)
            top = cur[n - 1]
            nxt = [0] + cur[:n - 1]
            cur = [(nxt[j] - top * self.EC[j]) % MOD for j in range(n)]
        self.REDP = [self.pack(v) for v in self.RED]
        self.one = [1] + [0] * (n - 1)
        z = [1, 1] + [0] * (n - 2)
        self.zeta = [self.one]
        for _ in range(1, q):
            self.zeta.append(self.mul(self.zeta[-1], z))

    def pack(self, a):
        s = self.s
        x = 0
        for c in reversed(a):
            x = (x << s) | c
        return x

    def mulp(self, ap, bp):
        """product of two packed elements, packed, coefficients not reduced mod q^r"""
        C = ap * bp
        res = C & self.lowmask
        H = C >> self.shift
        mask = self.mask
        s = self.s
        REDP = self.REDP
        t = 0
        while H:
            res += (H & mask) * REDP[t]
            H >>= s
            t += 1
        return res

    def unpack(self, x):
        mask = self.mask
        s = self.s
        MOD = self.MOD
        out = []
        for _ in range(self.n):
            out.append((x & mask) % MOD)
            x >>= s
        return out

    def mul(self, a, b):
        return self.unpack(self.mulp(self.pack(a), self.pack(b)))

    def mul_ref(self, a, b):
        """schoolbook product, used only to test mul"""
        n = self.n
        MOD = self.MOD
        c = [0] * (2 * n - 1)
        for i in range(n):
            for j in range(n):
                c[i + j] += a[i] * b[j]
        for k in range(2 * n - 2, n - 1, -1):
            ck = c[k] % MOD
            for j in range(n):
                c[k - n + j] -= ck * self.EC[j]
        return [x % MOD for x in c[:n]]

    def add(self, a, b):
        MOD = self.MOD
        return [(x + y) % MOD for x, y in zip(a, b)]

    def sub(self, a, b):
        MOD = self.MOD
        return [(x - y) % MOD for x, y in zip(a, b)]

    def scal(self, c, a):
        MOD = self.MOD
        return [(c * x) % MOD for x in a]

    def val(self, a):
        """v(sum a_j pi^j) = min_j ((q-1) v_q(a_j) + j); BIG for 0"""
        q = self.q
        n = self.n
        t = 0
        while True:
            for j in range(n):
                if a[j] % q:
                    return t + j
            if not any(a):
                return BIG
            a = [c // q for c in a]
            t += n

    def divpi(self, a):
        """a / pi for a with v(a) >= 1 (exact on the representative)"""
        q = self.q
        MOD = self.MOD
        n = self.n
        G = self.G
        a0 = a[0]
        if a0 % q:
            raise ValueError("divpi of a unit")
        t = a0 // q
        out = [(a[j + 1] - t * G[j]) % MOD for j in range(n - 1)]
        out.append((-t * G[n - 1]) % MOD)
        return out

    def inv_unit(self, u):
        x = [pow(u[0] % self.q, -1, self.q)] + [0] * (self.n - 1)
        two = [2] + [0] * (self.n - 1)
        prec = 1
        while prec < self.P:
            x = self.mul(x, self.sub(two, self.mul(u, x)))
            prec *= 2
        return x

    def det_val(self, A):
        """v(det A) by elimination with full pivoting; also the pivot valuations"""
        N = len(A)
        A = [row[:] for row in A]
        val = self.val
        V = [[val(x) for x in row] for row in A]
        P = self.P
        MOD = self.MOD
        mask = self.mask
        s = self.s
        lowmask = self.lowmask
        shift = self.shift
        REDP = self.REDP
        pack = self.pack
        total = 0
        pivs = []
        for k in range(N):
            best = BIG
            bi = bj = -1
            for i in range(k, N):
                Vi = V[i]
                for j in range(k, N):
                    w = Vi[j]
                    if w < best:
                        best = w
                        bi = i
                        bj = j
                        if w == 0:
                            break
                if best == 0:
                    break
            if best >= P:
                raise PrecisionError("pivot %d not determined modulo q^r" % k)
            if bi != k:
                A[k], A[bi] = A[bi], A[k]
                V[k], V[bi] = V[bi], V[k]
            if bj != k:
                for i in range(k, N):
                    Ai = A[i]
                    Ai[k], Ai[bj] = Ai[bj], Ai[k]
                    Vi = V[i]
                    Vi[k], Vi[bj] = Vi[bj], Vi[k]
            total += best
            pivs.append(best)
            rowk = A[k]
            Vk = V[k]
            u = rowk[k]
            for _ in range(best):
                u = self.divpi(u)
            x = self.inv_unit(u)
            cols = [j for j in range(k + 1, N) if Vk[j] < BIG]
            packed = [pack(rowk[j]) for j in cols]
            for i in range(k + 1, N):
                if V[i][k] >= BIG:
                    continue
                a = A[i][k]
                for _ in range(best):
                    a = self.divpi(a)
                mp = pack(self.mul(a, x))
                row = A[i]
                Vi = V[i]
                for j, rp in zip(cols, packed):
                    C = mp * rp
                    res = C & lowmask
                    H = C >> shift
                    t = 0
                    while H:
                        res += (H & mask) * REDP[t]
                        H >>= s
                        t += 1
                    new = []
                    for c in row[j]:
                        new.append((c - (res & mask)) % MOD)
                        res >>= s
                    row[j] = new
                    Vi[j] = val(new)
        return total, pivs

    def det_bird(self, A):
        """determinant by Bird's division-free algorithm, O(n^4) products (test only):
        det A = (-1)^(n-1) (F^(n-1)(A))_11, F(X) = mu(X) A, mu(X) the strict upper
        triangle of X with the diagonal entries -sum_(k>i) X_kk"""
        n = len(A)
        zero = [0] * self.n
        MOD = self.MOD
        Ap = [[self.pack(y) for y in row] for row in A]
        X = A
        for _ in range(n - 1):
            Mu = [[zero] * n for _ in range(n)]
            acc = zero
            for i in range(n - 1, -1, -1):
                for j in range(i + 1, n):
                    Mu[i][j] = X[i][j]
                Mu[i][i] = [(-c) % MOD for c in acc]
                acc = self.add(acc, X[i][i])
            new = []
            for i in range(n):
                Mi = [(k, self.pack(Mu[i][k])) for k in range(i, n)]
                row = []
                for j in range(n):
                    acc2 = zero
                    for k, mp in Mi:
                        acc2 = self.add(acc2, self.unpack(self.mulp(mp, Ap[k][j])))
                    row.append(acc2)
                new.append(row)
            X = new
        d = X[0][0]
        return d if (n - 1) % 2 == 0 else [(-c) % MOD for c in d]

    def det_laplace(self, A):
        """determinant by expansion along the first row (tiny matrices; test only)"""
        N = len(A)
        if N == 1:
            return A[0][0]
        acc = [0] * self.n
        for j in range(N):
            minor = [row[:j] + row[j + 1:] for row in A[1:]]
            term = self.mul(A[0][j], self.det_laplace(minor))
            acc = self.add(acc, term) if j % 2 == 0 else self.sub(acc, term)
        return acc


# ----------------------------------------------------------------------------
# integer helpers
# ----------------------------------------------------------------------------
def det_mod(mat, p):
    """determinant of an integer matrix modulo the prime p"""
    m = [[x % p for x in row] for row in mat]
    n = len(m)
    d = 1
    for c in range(n):
        piv = None
        for i in range(c, n):
            if m[i][c]:
                piv = i
                break
        if piv is None:
            return 0
        if piv != c:
            m[c], m[piv] = m[piv], m[c]
            d = -d
        d = d * m[c][c] % p
        inv = pow(m[c][c], -1, p)
        for i in range(c + 1, n):
            f = m[i][c] * inv % p
            if f:
                rc = m[c]
                ri = m[i]
                for k in range(c, n):
                    ri[k] = (ri[k] - f * rc[k]) % p
    return d % p


def vq_int(x, q):
    if x == 0:
        return BIG
    t = 0
    while x % q == 0:
        x //= q
        t += 1
    return t


def vq_det(mat, q, r):
    """q-adic valuation of the determinant of a matrix given modulo q^r
    (full pivoting; None if not determined)"""
    MOD = q ** r
    m = [[x % MOD for x in row] for row in mat]
    n = len(m)
    tot = 0
    for c in range(n):
        best = BIG
        bi = bj = -1
        for i in range(c, n):
            for j in range(c, n):
                w = vq_int(m[i][j], q)
                if w < best:
                    best, bi, bj = w, i, j
        if best >= r:
            return None
        tot += best
        m[c], m[bi] = m[bi], m[c]
        for row in m:
            row[c], row[bj] = row[bj], row[c]
        ui = pow(m[c][c] // q ** best, -1, MOD)
        for i in range(c + 1, n):
            a = m[i][c]
            if a:
                f = (a // q ** best) * ui % MOD
                for k in range(c, n):
                    m[i][k] = (m[i][k] - f * m[c][k]) % MOD
    return tot


def primitive_roots_of_unity(M, q):
    out = []
    for g in range(1, q):
        if pow(g, M, q) == 1 and all(pow(g, d, q) != 1 for d in range(1, M)):
            out.append(g)
    return out


class Base:
    """a pair (M, q) with q = 1 mod M, one chart eta, and its singular subsets"""

    def __init__(self, M, q, r, g, maxsize=None):
        assert (q - 1) % M == 0
        self.M = M
        self.q = q
        self.r = r
        self.g = g
        self.ring = Ring(q, r)
        MOD = q ** r
        self.eta = pow(g, q ** (r - 1), MOD)        # Teichmueller lift of g
        assert pow(self.eta, M, MOD) == 1 and self.eta % q == g
        self.etap = [pow(self.eta, t, MOD) for t in range(M)]
        self.Fq = [[pow(g, a * b % M, q) for b in range(M)] for a in range(M)]
        self._dcache = {}
        self.sing = {}                              # frozenset -> v_q(d_S) >= 1
        for k in range(1, (maxsize or M - 1) + 1):
            for S in itertools.combinations(range(M), k):
                if self.dmod(S) == 0:
                    v = vq_det([[self.etap[a * b % M] for b in S] for a in S], q, r)
                    if v is not None:               # d_S != 0
                        self.sing[frozenset(S)] = v

    def dmod(self, T):
        """d_T modulo q (the chart), d_empty = 1"""
        T = tuple(sorted(T))
        if T not in self._dcache:
            if not T:
                self._dcache[T] = 1
            else:
                self._dcache[T] = det_mod([[self.Fq[a][b] for b in T] for a in T], self.q)
        return self._dcache[T]

    def minor_mod(self, rows, cols):
        return det_mod([[self.Fq[a][b] for b in cols] for a in rows], self.q)

    def matrix(self, K):
        """the matrix (eta^(aa') zeta^(bb')) on K, K a dict a -> fibre"""
        R = self.ring
        M = self.M
        q = self.q
        MOD = R.MOD
        pts = [(a, b) for a in sorted(K) for b in sorted(K[a])]
        cache = {}
        A = []
        for (a, b) in pts:
            row = []
            for (a2, b2) in pts:
                key = (a * a2 % M, b * b2 % q)
                if key not in cache:
                    c = self.etap[key[0]]
                    cache[key] = [x * c % MOD for x in R.zeta[key[1]]]
                row.append(cache[key])
            A.append(row)
        return A

    def vD(self, K):
        return self.ring.det_val(self.matrix(K))


# ----------------------------------------------------------------------------
# the objects of the statement, computed from K and S alone
# ----------------------------------------------------------------------------
def analyse(base, K, S):
    """returns a dict with the data of the statement, computed from (K, S)"""
    q = base.q
    S = sorted(S)
    Sset = set(S)
    c = {a: len(K[a]) for a in K if K[a]}
    e = sum(comb(x, 2) for x in c.values())
    B = None
    for a in S:
        fa = set(K.get(a, ()))
        B = fa if B is None else (B & fa)
    out_pts = sorted(a for a in c if a not in Sset)
    sigma = max((c[a] for a in out_pts), default=0)
    U = set()
    for a in out_pts:
        U |= set(K[a])
    L = [a for a in out_pts if c[a] == sigma]
    top = max(c.values())
    levels = [frozenset(a for a in c if c[a] > k) for k in range(top)]
    return dict(S=S, c=c, e=e, Bmax=B, out=out_pts, sigma=sigma, U=U, L=L, levels=levels,
                vS=base.sing.get(frozenset(S)))


def hypotheses(base, K, S, beta):
    """(W1)-(W3) for (K, S) with a block of size beta; returns (ok, info)"""
    info = analyse(base, K, S)
    if info['vS'] is None:                       # d_S = 0 mod q and d_S != 0
        return False, info
    if info['Bmax'] is None or len(info['Bmax']) < beta:
        return False, info
    sigma = info['sigma']
    if sigma < 1 or len(info['U']) != sigma + 1 or not sigma + 1 < beta:
        return False, info
    lv = info['levels']
    for k in range(len(lv)):
        if k >= beta or k < sigma - 1:
            if base.dmod(lv[k]) == 0:
                return False, info
    # consistency of the level sets with the description in the report
    Sf = frozenset(S)
    assert lv[sigma - 1] == Sf | frozenset(info['L'])
    assert all(lv[k] == Sf for k in range(sigma, beta))
    return True, info


def Qform(base, K, S, L):
    """Q mod q from the definitions (second-order report, Theorem 3), the row sums
    sum_a' Cof E, and the 'differences' form -1/2 sum Cof E (s_a - s_a')^2"""
    q = base.q
    S = sorted(S)
    L = sorted(L)
    T = sorted(set(S) | set(L))
    sig = {a: sum(K[a]) % q for a in L}
    Qv = 0
    Qd = 0
    rows_ok = True
    target = base.dmod(T) * base.dmod(S) % q
    for a in L:
        rs = 0
        for a2 in L:
            Ta = [x for x in T if x != a]
            Ta2 = [x for x in T if x != a2]
            cof = base.minor_mod(Ta, Ta2)
            if (T.index(a) + T.index(a2)) % 2:
                cof = -cof
            Sa = sorted(S + [a])
            Sa2 = sorted(S + [a2])
            E = base.minor_mod(Sa, Sa2)
            if (Sa.index(a) + Sa2.index(a2)) % 2:
                E = -E
            w = cof * E % q
            rs += w
            Qv += sig[a] * sig[a2] * w
            Qd += w * (sig[a] - sig[a2]) ** 2
        if rs % q != target:
            rows_ok = False
    Qd = (-Qd * pow(2, -1, q)) % q
    return Qv % q, Qd, rows_ok, target, sig


# ----------------------------------------------------------------------------
# random index sets
# ----------------------------------------------------------------------------
def gen(rng, base, S, sigma, beta, usize, f, kind, extras=None, Lforce=None, Aforce=None, lowfree=False):
    """a random K with S x B in K, |B| = beta, f nonempty fibres outside S of size
    <= sigma whose union has usize elements; kind in generic / single / equal.
    Lforce: the fibres of size sigma are exactly at these points.  Level sets at
    the levels >= beta are made nonsingular; unless lowfree, also those < sigma-1."""
    M = base.M
    q = base.q
    S = sorted(S)
    outside = [a for a in range(M) if a not in S]
    if f > len(outside):
        return None
    for _ in range(400):
        B = sorted(rng.sample(range(q), beta))
        U = sorted(rng.sample(range(q), usize))
        if Lforce is not None:
            rest = [a for a in outside if a not in Lforce]
            if f - len(Lforce) > len(rest) or f < len(Lforce):
                return None
            A = sorted(list(Lforce) + rng.sample(rest, f - len(Lforce)))
        elif Aforce is not None:
            A = sorted(Aforce)
        else:
            A = sorted(rng.sample(outside, f))
        fib = {}
        if Lforce is not None:
            if kind == 'equal':
                topset = sorted(rng.sample(U, sigma))
            for a in A:
                if a in Lforce:
                    fib[a] = topset if kind == 'equal' else sorted(rng.sample(U, sigma))
                else:
                    if sigma == 1:
                        fib = None
                        break
                    fib[a] = sorted(rng.sample(U, rng.randint(1, sigma - 1)))
            if fib is None:
                return None
        elif kind == 'generic':
            for a in A:
                cc = sigma if rng.random() < 0.6 else rng.randint(1, sigma)
                fib[a] = sorted(rng.sample(U, cc))
        elif kind == 'single':
            if sigma < 2:
                return None
            a0 = rng.choice(A)
            for a in A:
                cc = sigma if a == a0 else rng.randint(1, sigma - 1)
                fib[a] = sorted(rng.sample(U, cc))
        elif kind == 'equal':
            if sigma < 2 or f < 3:
                return None
            topset = sorted(rng.sample(U, sigma))
            Ls = rng.sample(A, rng.randint(2, f - 1))
            for a in A:
                if a in Ls:
                    fib[a] = topset
                else:
                    fib[a] = sorted(rng.sample(U, rng.randint(1, sigma - 1)))
        if max(len(x) for x in fib.values()) != sigma:
            continue
        un = set()
        for x in fib.values():
            un |= set(x)
        if len(un) != usize:
            continue
        K = dict(fib)
        for a in S:
            K[a] = list(B)
        ex = rng.random() < 0.5 if extras is None else extras
        if ex and len(S) >= 2 and beta < q:
            Sp = rng.sample(S, rng.randint(1, len(S) - 1))
            free = [b for b in range(q) if b not in B]
            for a in Sp:
                K[a] = sorted(B + rng.sample(free, min(len(free), rng.randint(1, 2))))
        info = analyse(base, K, S)
        lv = info['levels']
        ok = True
        for k in range(len(lv)):
            if k >= beta or (k < sigma - 1 and not lowfree):
                if base.dmod(lv[k]) == 0:
                    ok = False
                    break
        if ok:
            return K
    return None


def describe(K):
    return "{" + ", ".join("%d:%s" % (a, "".join("%x" % b if b < 16 else "(%d)" % b for b in sorted(K[a])))
                           for a in sorted(K)) + "}"


# ----------------------------------------------------------------------------
# self tests of the arithmetic
# ----------------------------------------------------------------------------
def self_test(q, r, seed):
    rng = random.Random(seed)
    R = Ring(q, r)
    n = R.n
    MOD = R.MOD
    cnt = 0
    # zeta^q = 1, 1 + zeta + ... = 0, v(zeta - 1) = 1, v(q) = q - 1
    assert R.mul(R.zeta[q - 1], R.zeta[1]) == R.one
    acc = [0] * n
    for t in range(q):
        acc = R.add(acc, R.zeta[t])
    assert not any(acc)
    assert R.val(R.sub(R.zeta[1], R.one)) == 1 and R.val([q] + [0] * (n - 1)) == q - 1
    cnt += 4
    rnd = lambda: [rng.randrange(MOD) for _ in range(n)]
    pi = [0, 1] + [0] * (n - 2)
    for _ in range(200):
        a, b = rnd(), rnd()
        assert R.mul(a, b) == R.mul_ref(a, b)
        ap = R.mul(a, pi)
        assert R.divpi(ap) == a or R.val(R.sub(R.divpi(ap), a)) >= R.P - 1
        assert R.val(R.mul(a, b)) == R.val(a) + R.val(b) or R.val(a) + R.val(b) >= R.P
        cnt += 3
    for _ in range(40):
        u = rnd()
        if u[0] % q == 0:
            u[0] += 1
        assert R.mul(u, R.inv_unit(u)) == R.one
        cnt += 1
    # det_val against the determinant itself (Laplace expansion) on small matrices
    # whose entries have random valuations
    for _ in range(60):
        N = rng.randint(2, 5)
        A = []
        for i in range(N):
            row = []
            for j in range(N):
                x = rnd()
                for _k in range(rng.choice([0, 0, 1, 2, 3, 7, n, n + 3])):
                    x = R.mul(x, pi)
                row.append(x)
            A.append(row)
        d = R.det_laplace(A)
        try:
            v, _p = R.det_val(A)
        except PrecisionError:
            v = None
        vd = R.val(d)
        assert (v is None and vd >= R.P) or v == vd, (v, vd)
        cnt += 1
    # Lemma 0(a): minors of F_q have valuation C(m, 2)
    for _ in range(40):
        m = rng.randint(1, min(q, 6))
        X = rng.sample(range(q), m)
        Y = rng.sample(range(q), m)
        v, _p = R.det_val([[R.zeta[x * y % q] for y in Y] for x in X])
        assert v == comb(m, 2)
        cnt += 1
    return cnt


# ----------------------------------------------------------------------------
# the checks
# ----------------------------------------------------------------------------
class Tally:
    def __init__(self):
        self.n = 0
        self.hyp = 0
        self.bound_ok = 0
        self.iff_ok = 0
        self.q_nonzero = 0
        self.q_nonzero_eq = 0
        self.excess_q0 = {}
        self.single = 0
        self.equal = 0
        self.accidental = 0
        self.singT = 0
        self.singT_qnz = 0
        self.Unotin = 0
        self.extras = 0
        self.rows_ok = 0
        self.diff_ok = 0
        self.fail = []
        self.maxpiv = 0
        self.P = 0
        self.byparam = {}
        self.byfib = {}
        self.vS = {}
        self.Ssizes = {}
        self.skipped = 0

    def ok(self):
        return (self.n > 0 and self.hyp == self.n and self.bound_ok == self.n
                and self.iff_ok == self.n and self.rows_ok == self.n
                and self.diff_ok == self.n and not self.fail)


def run_case(base, K, S, beta, t, strict=True):
    """one index set; the bound is that of Theorem W.  With strict=False the set
    may violate the hypotheses (probes)."""
    q = base.q
    ok, info = hypotheses(base, K, S, beta)
    if strict and not ok:
        raise AssertionError("generator produced a set outside the hypotheses")
    sigma = info['sigma']
    vS = info['vS']
    v, pivs = base.vD(K)
    Qv, Qd, rows_ok, target, sig = Qform(base, K, S, info['L'])
    bound = info['e'] + (q - 1) * (beta - sigma - 1) * vS + 1
    exc = v - bound
    t.n += 1
    t.hyp += ok
    t.maxpiv = max(t.maxpiv, max(pivs))
    t.P = base.ring.P
    t.rows_ok += (rows_ok and target == 0)
    t.diff_ok += (Qv == Qd)
    t.bound_ok += (exc >= 0)
    if exc >= 0 and (exc == 0) == (Qv != 0):
        t.iff_ok += 1
    else:
        t.fail.append((base.M, q, base.g, describe(K), sorted(S), beta, sigma, v, bound, Qv))
    if Qv:
        t.q_nonzero += 1
        t.q_nonzero_eq += (exc == 0)
    else:
        t.excess_q0[exc] = t.excess_q0.get(exc, 0) + 1
    nL = len(info['L'])
    if nL == 1:
        t.single += 1
    elif len(set(sig.values())) == 1:
        t.equal += 1
    elif Qv == 0:
        t.accidental += 1
    if base.dmod(set(S) | set(info['L'])) == 0:
        t.singT += 1
        t.singT_qnz += (Qv != 0)
    t.Unotin += (not info['U'] <= info['Bmax'])
    t.extras += any(len(K[a]) > beta for a in S)
    d = t.byparam.setdefault((sigma, beta - sigma), [0, 0])
    d[0] += 1
    d[1] += (Qv != 0)
    nf = len(info['out'])
    t.byfib[nf] = t.byfib.get(nf, 0) + 1
    t.vS[vS] = t.vS.get(vS, 0) + 1
    t.Ssizes[len(S)] = t.Ssizes.get(len(S), 0) + 1
    return exc, Qv, info


def report(t, out, probe=False):
    out("  sets: %d  (hypotheses (W1)-(W3) verified from K: %d)" % (t.n, t.hyp))
    out("  (sigma, beta-sigma): sets/Q!=0 -> " +
        ", ".join("(%d,%d): %d/%d" % (k[0], k[1], v[0], v[1]) for k, v in sorted(t.byparam.items())))
    out("  fibres outside S -> sets: " + ", ".join("%d: %d" % kv for kv in sorted(t.byfib.items())) +
        ";  |S| -> sets: " + ", ".join("%d: %d" % kv for kv in sorted(t.Ssizes.items())) +
        ";  v_q(d_S) -> sets: " + ", ".join("%d: %d" % kv for kv in sorted(t.vS.items())))
    out("  single fibre of size sigma: %d;  several, all of equal sum: %d;  different sums but Q = 0: %d"
        % (t.single, t.equal, t.accidental))
    out("  U not inside B: %d;  some fibre over S larger than B: %d;  S+L singular in the chart: %d (Q != 0 in %d)"
        % (t.Unotin, t.extras, t.singT, t.singT_qnz))
    out("  row sums of Cof.E = d_(S+L) d_S = 0 mod q: %d/%d;  Q = -1/2 sum Cof E (s_a - s_a')^2 mod q: %d/%d"
        % (t.rows_ok, t.n, t.diff_ok, t.n))
    out("  largest pivot valuation %d, precision (q-1) r = %d" % (t.maxpiv, t.P))
    out("  v(D_K) >= e + (q-1)(beta-sigma-1) v_q(d_S) + 1: %d/%d" % (t.bound_ok, t.n))
    out("  Q != 0: %d sets, equality in %d;   Q = 0: %d sets, equality in %d"
        % (t.q_nonzero, t.q_nonzero_eq, t.n - t.q_nonzero, t.excess_q0.get(0, 0)))
    out("  Q = 0, excess over the bound -> sets: " +
        (", ".join("%d: %d" % kv for kv in sorted(t.excess_q0.items())) or "none"))
    out("  equality <=> Q != 0: %d/%d" % (t.iff_ok, t.n))
    if not probe:
        for f in t.fail:
            out("  FAIL M=%d q=%d chart=%d K=%s S=%s beta=%d sigma=%d v=%d bound=%d Q=%d" % f)


def sing_of_size(base, sizes, vS=None):
    return sorted(tuple(sorted(S)) for S, v in base.sing.items()
                  if len(S) in sizes and (vS is None or v == vS))


def nested_pairs(base, maxL):
    sets = sorted(base.sing, key=lambda s: (len(s), sorted(s)))
    out = []
    for S in sets:
        for T in sets:
            if S < T and len(T) - len(S) <= maxL:
                out.append((tuple(sorted(S)), tuple(sorted(T - S))))
    return out


def main():
    t0 = time.time()

    def out(s=""):
        print(s)
        sys.stdout.flush()

    verdicts = []
    out("exact_check.py -- Theorem W of the weak-block report; exact valuations in (Z/q^r)[zeta_q]")
    out("bound = e + (q-1)(beta-sigma-1) v_q(d_S) + 1; 'equality' means v(D_K) = bound")
    out()

    # ---- 0. arithmetic ------------------------------------------------------
    c = self_test(11, 12, 101) + self_test(13, 8, 102) + self_test(19, 6, 103) + self_test(3, 10, 104)
    out("0. arithmetic: ring identities, product against schoolbook, inverses, det_val against a Laplace")
    out("   expansion on matrices with entries of mixed valuation, Lemma 0(a): %d tests passed" % c)
    # the elimination against a division-free determinant on index sets of the kind tested below
    rng = random.Random(20261127)
    nb = 0
    nagree = 0
    for (M, q, r, g) in ((10, 11, 12, 2), (10, 11, 12, 7), (12, 13, 8, 7)):
        base = Base(M, q, r, g)
        cs = sing_of_size(base, [min(len(S) for S in base.sing)])
        done = 0
        while done < 5:
            sigma = rng.choice((1, 2))
            S = list(rng.choice(cs))
            K = gen(rng, base, S, sigma, sigma + 2, sigma + 1, rng.choice((2, 3)), 'generic', extras=False)
            if K is None or sum(len(x) for x in K.values()) > 17:
                continue
            A = base.matrix(K)
            v, _p = base.ring.det_val(A)
            nb += 1
            nagree += (v == base.ring.val(base.ring.det_bird(A)))
            done += 1
    out("   v(D_K) by elimination against the valuation of Bird's division-free determinant, index sets")
    out("   with 11 to 17 elements on bases 10/11 and 12/13: %d/%d agree" % (nagree, nb))
    verdicts.append(nagree == nb)
    out()

    # ---- 1. base 10 above 11, all four charts --------------------------------
    rng = random.Random(20261128)
    T1 = Tally()
    T1n = Tally()
    charts10 = primitive_roots_of_unity(10, 11)
    bases10 = {}
    for g in charts10:
        base = bases10[g] = Base(10, 11, 12, g)
        small = min(len(S) for S in base.sing)
        large = max(len(S) for S in base.sing)
        cs = sing_of_size(base, [small])
        cl = sing_of_size(base, [large])
        for sigma in (1, 2, 3):
            for delta in (2, 3):
                for f in (2, 3, 4, 5):
                    for kind, reps in (('generic', 3), ('single', 1), ('equal', 1)):
                        for _ in range(reps):
                            S = list(rng.choice(cs))
                            K = gen(rng, base, S, sigma, sigma + delta, sigma + 1, f, kind)
                            if K is None:
                                T1.skipped += 1
                                continue
                            run_case(base, K, S, sigma + delta, T1)
        for sigma in (1, 2):                      # the larger singular sets
            for f in (2, 3):
                for _ in range(2):
                    S = list(rng.choice(cl))
                    K = gen(rng, base, S, sigma, sigma + 2, sigma + 1, f, 'generic')
                    if K is None:
                        T1.skipped += 1
                        continue
                    run_case(base, K, S, sigma + 2, T1)
        # S + L singular as well: nested pairs of singular sets, L = T minus S
        pairs = nested_pairs(base, 5)
        for sigma in (1, 2, 3):
            for delta in (2, 3):
                for kind in (('generic', 'generic') if sigma == 1 else ('generic', 'generic', 'equal')):
                    S, Lf = rng.choice(pairs)
                    f = len(Lf) if sigma == 1 else len(Lf) + 1
                    K = gen(rng, base, list(S), sigma, sigma + delta, sigma + 1, f, kind, Lforce=list(Lf))
                    if K is None:
                        T1n.skipped += 1
                        continue
                    run_case(base, K, list(S), sigma + delta, T1n)
    out("1. base 10 above 11, charts eta = %s mod 11, r = 12; S x B in K, random B, U, fibres"
        % ", ".join(map(str, charts10)))
    out(" 1a. random sets under (W1)-(W3), S among the singular sets of the chart (sizes 3, 7 or 4, 6)")
    report(T1, out)
    out(" 1b. the same with S + L singular in the chart too (L = T minus S for singular S < T)")
    report(T1n, out)
    verdicts += [T1.ok(), T1n.ok()]
    out("   time so far %.0f s" % (time.time() - t0))
    out()

    # ---- 2. base 12 above 13 -------------------------------------------------
    rng = random.Random(20261129)
    T2 = Tally()
    charts12 = primitive_roots_of_unity(12, 13)
    for g in charts12:
        base = Base(12, 13, 8, g)
        small = min(len(S) for S in base.sing)
        cs = sing_of_size(base, [small, small + 1])
        pairs = nested_pairs(base, 3)
        for i in range(40):
            sigma = rng.choice((1, 2, 3))
            delta = rng.choice((2, 3))
            f = rng.choice((2, 3, 4, 5))
            kind = rng.choice(('generic', 'generic', 'generic', 'single', 'equal'))
            if i < 32:
                S = list(rng.choice(cs))
                K = gen(rng, base, S, sigma, sigma + delta, sigma + 1, f, kind)
                if K is None and kind != 'generic':
                    K = gen(rng, base, S, sigma, sigma + delta, sigma + 1, f, 'generic')
            else:
                S, Lf = rng.choice(pairs)
                S = list(S)
                f = len(Lf) if sigma == 1 else len(Lf) + 1
                if sigma == 1 and len(Lf) < 2:
                    sigma = 2
                    f = len(Lf) + 1
                K = gen(rng, base, S, sigma, sigma + delta, sigma + 1, f,
                        'generic' if kind == 'single' else kind, Lforce=list(Lf))
            if K is None:
                T2.skipped += 1
                continue
            run_case(base, K, S, sigma + delta, T2)
    out("2. base 12 above 13, charts eta = %s mod 13, r = 8" % ", ".join(map(str, charts12)))
    report(T2, out)
    verdicts.append(T2.ok())
    out("   time so far %.0f s" % (time.time() - t0))
    out()

    # ---- 3. base 18 above 19: v_19(d_S) = 2 ----------------------------------
    rng = random.Random(20261130)
    T3 = Tally()
    for g in (2, 3):
        base = Base(18, 19, 6, g, maxsize=6)
        c2 = sing_of_size(base, [5, 6], vS=2)
        c1 = sing_of_size(base, [4], vS=1)
        for i in range(26):
            sigma = rng.choice((1, 1, 2, 2, 3))
            delta = rng.choice((2, 3))
            f = rng.choice((2, 3, 4))
            kind = rng.choice(('generic', 'generic', 'generic', 'single', 'equal'))
            S = list(rng.choice(c2 if i < 20 else c1))
            K = gen(rng, base, S, sigma, sigma + delta, sigma + 1, f, kind)
            if K is None and kind != 'generic':
                K = gen(rng, base, S, sigma, sigma + delta, sigma + 1, f, 'generic')
            if K is None:
                T3.skipped += 1
                continue
            run_case(base, K, S, sigma + delta, T3)
    out("3. base 18 above 19, charts eta = 2, 3 mod 19, r = 6; S of size 5, 6 with v_19(d_S) = 2, and of size 4")
    report(T3, out)
    verdicts.append(T3.ok())
    out("   time so far %.0f s" % (time.time() - t0))
    out()

    # ---- 4. probes outside the hypotheses (no claim is made there) -----------
    out("4. probes outside the hypotheses, base 10 above 11 (reported only; they do not enter the verdict)")
    rng = random.Random(20261201)
    # 4a. |U| = sigma + 1 = beta
    Ta = Tally()
    for g in charts10:
        base = bases10[g]
        small = min(len(S) for S in base.sing)
        cs = sing_of_size(base, [small])
        for sigma in (1, 2, 3):
            for f in (2, 3, 4, 5):
                for kind, reps in (('generic', 3), ('single', 1), ('equal', 1)):
                    for _ in range(reps):
                        S = list(rng.choice(cs))
                        K = gen(rng, base, S, sigma, sigma + 1, sigma + 1, f, kind)
                        if K is None:
                            continue
                        run_case(base, K, S, sigma + 1, Ta, strict=False)
    out(" 4a. |U| = sigma + 1 = beta (S of multiplicity one), levels k >= beta and k < sigma - 1 not singular;")
    out("     the formula of Theorem W then reads v(D_K) >= e + 1, equality <=> Q != 0")
    report(Ta, out, probe=True)
    # 4b. |U| = sigma + 2 < beta
    stat = {}
    nb = 0
    low = 0
    for g in charts10:
        base = bases10[g]
        small = min(len(S) for S in base.sing)
        cs = sing_of_size(base, [small])
        for sigma in (1, 2, 3):
            for delta in ((3, 4) if sigma < 3 else (3,)):
                for f in (2, 3, 4, 5):
                    for _ in range(3):
                        S = list(rng.choice(cs))
                        beta = sigma + delta
                        K = gen(rng, base, S, sigma, beta, sigma + 2, f, 'generic')
                        if K is None:
                            continue
                        info = analyse(base, K, S)
                        v, pivs = base.vD(K)
                        b2 = info['e'] + 10 * (beta - sigma - 2) * info['vS']
                        nb += 1
                        low += (v >= b2)
                        key = min(len(info['L']), 3)
                        d = stat.setdefault(key, {})
                        d[v - b2] = d.get(v - b2, 0) + 1
    out(" 4b. |U| = sigma + 2 < beta: %d sets; lower bound of part (ii) of the double-block report," % nb)
    out("     v(D_K) >= e + 10 (beta - sigma - 2) v_11(d_S): %d/%d; excess over it, by the number of fibres of size sigma:" % (low, nb))
    for key in sorted(stat):
        out("       %s fibre(s) of size sigma -> excess: count  %s"
            % (("%d" % key) if key < 3 else ">= 3",
               ", ".join("%d: %d" % kv for kv in sorted(stat[key].items()))))
    # 4c. (W3) violated at a level k < sigma - 1
    Tc = Tally()
    for g in charts10:
        base = bases10[g]
        pairs = nested_pairs(base, 5)
        for sigma in (2, 3):
            for delta in (2, 3):
                for _ in range(4):
                    S, Lf = rng.choice(pairs)
                    K = gen(rng, base, list(S), sigma, sigma + delta, sigma + 1, len(Lf), 'generic',
                            Aforce=list(Lf), lowfree=True)
                    if K is None:
                        continue
                    info = analyse(base, K, list(S))
                    if base.dmod(info['levels'][0]) != 0:
                        continue
                    run_case(base, K, list(S), sigma + delta, Tc, strict=False)
    out(" 4c. (W3) violated below: T_0 = S + (all points outside S) singular, sigma >= 2")
    report(Tc, out, probe=True)
    out()

    ok = all(verdicts)
    out("summary: 0 %s, 1a %s, 1b %s, 2 %s, 3 %s;  sets under the hypotheses: %d;  run time %.0f s"
        % tuple(["ok" if x else "FAILED" for x in verdicts] +
                [T1.n + T1n.n + T2.n + T3.n, time.time() - t0]))
    if ok:
        out("all checks passed")
    else:
        out("SOME CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
