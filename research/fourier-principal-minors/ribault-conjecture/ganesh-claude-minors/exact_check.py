#!/usr/bin/env python3
"""
exact_check.py -- independent exact check of README.md in this folder (claimed proof of the
conjecture of MathOverflow question 55007, S. Ribault).

Written by a referee who did not open check.py or check.txt; no code is shared with them.
Python 3.9, standard library only.     python3 exact_check.py > exact_check.txt

Arithmetic.  Characteristic 0 throughout: the cyclotomic field Q(zeta_M) = Q[x]/(Phi_M(x)).
An element is the tuple of its coefficients on 1, x, ..., x^(phi(M)-1); the coefficients are
Python ints while everything is integral and fractions.Fraction as soon as the factors s_E enter.
zeta = x, and complex conjugation is the field automorphism x -> x^(-1) = x^(M-1).
No finite field is used.

Three models of Ribault's space F_N are used and compared.
 (P) polynomial model: the antisymmetric elements of Z[z_1..z_N]/(z_i^M - 1), stored as
     {exponent tuple in (Z/M)^N: coefficient}; products are convolutions.  This is the definition
     in the question, taken literally; no root of unity is needed for the structure constants.
 (F) function model: functions on ALL M^N points of mu_M^N (not only increasing tuples).
 (S) subset model: values f[K] on increasing tuples only -- the model of the README.

Notation of the README:  f_E[K] = det(zeta^(k_i e_j)),  -K = {-k mod M},  rho(K) = sign of the
permutation sorting (-k_1,..,-k_N) (residues in 0..M-1),  eps(K) = (-1)^(sum K) rho(K),
s_E = (-1)^(sum E) conj(det Phi) / M^(M-N),   (*)  s_E f_{E^c}[K^c] = eps(K) f_E[-K].
"""
import sys
import time
import random
import cmath
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product

T0 = time.time()
random.seed(55007)
ALL_OK = True


def report(tag, passed, text):
    global ALL_OK
    if not passed:
        ALL_OK = False
    print("[%s] %-4s %s" % ("ok" if passed else "FAIL", tag, text))
    sys.stdout.flush()


def info(tag, text):
    print("[note] %-4s %s" % (tag, text))
    sys.stdout.flush()


# ----------------------------------------------------------------------------- basic combinatorics

def sort_sign(seq):
    """Sign of the permutation that sorts seq (distinct entries): (-1)^(number of inversions)."""
    s = 1
    n = len(seq)
    for i in range(n):
        si = seq[i]
        for j in range(i + 1, n):
            if si > seq[j]:
                s = -s
    return s


PERMS = {n: [(p, sort_sign(p)) for p in permutations(range(n))] for n in range(0, 7)}


def comp(M, E):
    return tuple(x for x in range(M) if x not in E)


def negset(M, K):
    return tuple(sorted((-k) % M for k in K))


def rho(M, K):
    return sort_sign([(-k) % M for k in K])


def eps(M, K):
    return (-1 if sum(K) & 1 else 1) * rho(M, K)


# ----------------------------------------------------------------------------- cyclotomic field

def poly_divexact(num, den):
    num = num[:]
    dd = len(den) - 1
    q = [0] * (len(num) - dd)
    for i in range(len(num) - 1, dd - 1, -1):
        c = num[i]
        q[i - dd] = c
        if c:
            for j in range(dd + 1):
                num[i - dd + j] -= c * den[j]
    assert not any(num)
    return q


_CYC = {}


def cyclotomic(n):
    """Phi_n as an integer coefficient list, low degree first: (x^n - 1) / prod_{d|n, d<n} Phi_d."""
    if n not in _CYC:
        p = [-1] + [0] * (n - 1) + [1]
        for d in range(1, n):
            if n % d == 0:
                p = poly_divexact(p, cyclotomic(d))
        _CYC[n] = p
    return _CYC[n]


class Ring:
    """Q[x]/(Phi_M(x)); elements are tuples of length d = phi(M) of ints or Fractions."""

    def __init__(self, M):
        self.M = M
        phi = cyclotomic(M)
        assert phi[-1] == 1
        self.d = d = len(phi) - 1
        self.low = phi[:d]
        self.zero = (0,) * d
        self.one = (1,) + (0,) * (d - 1)
        zp = [self.one]
        for _ in range(1, M):
            zp.append(self._mulx(zp[-1]))
        assert self._mulx(zp[-1]) == self.one                 # x^M = 1
        assert all(zp[k] != self.one for k in range(1, M))    # x has order exactly M
        self.z = zp                                           # z[k] = zeta^k

    def _mulx(self, a):
        d = self.d
        top = a[d - 1]
        res = [0] * d
        for i in range(d - 1):
            res[i + 1] = a[i]
        if top:
            for i in range(d):
                res[i] -= top * self.low[i]
        return tuple(res)

    def mul(self, a, b):
        d = self.d
        c = [0] * (2 * d - 1)
        for i in range(d):
            ai = a[i]
            if ai:
                for j in range(d):
                    bj = b[j]
                    if bj:
                        c[i + j] += ai * bj
        low = self.low
        for j in range(2 * d - 2, d - 1, -1):
            cj = c[j]
            if cj:
                base = j - d
                for i in range(d):
                    li = low[i]
                    if li:
                        c[base + i] -= cj * li
        return tuple(c[:d])

    @staticmethod
    def add(a, b):
        return tuple(x + y for x, y in zip(a, b))

    @staticmethod
    def sub(a, b):
        return tuple(x - y for x, y in zip(a, b))

    @staticmethod
    def neg(a):
        return tuple(-x for x in a)

    @staticmethod
    def scal(a, c):
        return tuple(c * x for x in a)

    def conj(self, a):
        """Complex conjugation x -> x^(M-1)."""
        d, M = self.d, self.M
        res = [0] * d
        for j in range(d):
            aj = a[j]
            if aj:
                zj = self.z[(-j) % M]
                for i in range(d):
                    if zj[i]:
                        res[i] += aj * zj[i]
        return tuple(res)

    def inv(self, a):
        """Inverse by solving (multiplication by a) v = 1 over Q."""
        d = self.d
        cols = [self.mul(a, self.z[j]) if j else tuple(a) for j in range(d)]
        A = [[Fraction(cols[j][i]) for j in range(d)] + [Fraction(1 if i == 0 else 0)] for i in range(d)]
        for c in range(d):
            piv = next(r for r in range(c, d) if A[r][c] != 0)
            A[c], A[piv] = A[piv], A[c]
            pv = A[c][c]
            A[c] = [x / pv for x in A[c]]
            for r in range(d):
                if r != c and A[r][c] != 0:
                    f = A[r][c]
                    A[r] = [x - f * y for x, y in zip(A[r], A[c])]
        v = tuple(A[i][d] for i in range(d))
        assert self.mul(a, v) == self.one
        return v

    def embed(self, a):
        """Image in C under x -> exp(2 pi i / M)."""
        w = cmath.exp(2j * cmath.pi / self.M)
        return sum(complex(float(c)) * w ** j for j, c in enumerate(a))


def mat_inverse(R, A):
    n = len(A)
    aug = [list(row) + [R.one if i == j else R.zero for j in range(n)] for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if any(aug[r][c]))
        aug[c], aug[piv] = aug[piv], aug[c]
        iv = R.inv(aug[c][c])
        aug[c] = [R.mul(iv, x) if any(x) else x for x in aug[c]]
        for r in range(n):
            if r != c and any(aug[r][c]):
                f = aug[r][c]
                aug[r] = [R.sub(x, R.mul(f, y)) if any(y) else x for x, y in zip(aug[r], aug[c])]
    return [row[n:] for row in aug]


# ----------------------------------------------------------------------------- minors of Phi

def minors_table(R, M):
    """tab[N][iK][iE] = det(zeta^(k e))_{k in K, e in E} for all N-subsets K, E (increasing order),
    N = 0..M, by Laplace expansion along the last row.  Integer coefficients."""
    d, mul, z = R.d, R.mul, R.z
    ent = [[z[(k * e) % M] for e in range(M)] for k in range(M)]
    subs = [list(combinations(range(M), N)) for N in range(M + 1)]
    idx = [dict((S, i) for i, S in enumerate(L)) for L in subs]
    tab = [[[R.one]]]
    rng = range(d)
    for N in range(1, M + 1):
        prev, pidx = tab[N - 1], idx[N - 1]
        plan = [[(E[j], pidx[E[:j] + E[j + 1:]], (N - 1 + j) & 1) for j in range(N)] for E in subs[N]]
        cur = []
        for K in subs[N]:
            prow = prev[pidx[K[:-1]]]
            erow = ent[K[-1]]
            row = []
            for terms in plan:
                acc = [0] * d
                for e, pi, odd in terms:
                    t = mul(erow[e], prow[pi])
                    if odd:
                        for i in rng:
                            acc[i] -= t[i]
                    else:
                        for i in rng:
                            acc[i] += t[i]
                row.append(tuple(acc))
            cur.append(row)
        tab.append(cur)
    return subs, idx, tab


def leibniz_minor(R, M, K, E):
    acc = [0] * R.d
    n = len(K)
    for p, sg in PERMS[n]:
        t = R.z[sum(K[i] * E[p[i]] for i in range(n)) % M]
        for i in range(R.d):
            acc[i] += sg * t[i]
    return tuple(acc)


def s_factors(R, M, N, cdet):
    """README's factors s_E = (-1)^(sum E) conj(det Phi) / M^(M-N), as Fraction tuples."""
    s0 = tuple(Fraction(c, M ** (M - N)) for c in cdet)
    return {E: (R.neg(s0) if sum(E) & 1 else s0) for E in combinations(range(M), N)}


# ----------------------------------------------------------------------------- integer determinant

def det_int(A):
    """Bareiss fraction-free determinant of an integer matrix (list of lists)."""
    n = len(A)
    if n == 0:
        return 1
    A = [row[:] for row in A]
    sign, prev = 1, 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


# =============================================================================== section J: Jacobi

def section_jacobi():
    """Step 3, general statement: det A[I,J] = (-1)^(sum I + sum J) det A det (A^-1)[J^c, I^c].
    Tested on random integer matrices in the denominator-free form
       det A[I,J] * (det A)^(n-|I|-1) = (-1)^(sum I + sum J) det adj(A)[J^c, I^c],
    (A^-1 = adj(A)/det A), with 0-based and with 1-based index sums."""
    count = 0
    good = True
    for n in (2, 3, 4, 5, 6):
        for _ in range(2):
            while True:
                A = [[random.randint(-4, 4) for _ in range(n)] for _ in range(n)]
                dA = det_int(A)
                if dA != 0:
                    break
            adj = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(n):
                    minor = [[A[r][c] for c in range(n) if c != j] for r in range(n) if r != i]
                    adj[j][i] = (-1) ** (i + j) * det_int(minor)
            for i in range(n):          # A adj = det A * 1
                for j in range(n):
                    assert sum(A[i][k] * adj[k][j] for k in range(n)) == (dA if i == j else 0)
            for size in range(1, n):
                for I in combinations(range(n), size):
                    for J in combinations(range(n), size):
                        Ic, Jc = comp(n, I), comp(n, J)
                        lhs = det_int([[A[i][j] for j in J] for i in I]) * dA ** (n - size)
                        m = det_int([[adj[j][i] for i in Ic] for j in Jc])   # adj[J^c, I^c]
                        for base in (0, 1):
                            sg = (-1) ** (sum(I) + sum(J) + 2 * base * size)
                            if lhs != sg * dA * m:
                                good = False
                        count += 1
    report("J", good, "Jacobi complementary-minor identity in the README's form (rows I, columns J, inverse on "
                      "[J^c, I^c], sign (-1)^(sum I + sum J), 0- and 1-based): %d (A, I, J) cases on random "
                      "integer matrices of size 2..6" % count)


# =============================================================================== section A: (*)

def section_a(MMAX, MLIT):
    ctx = {}
    pairs_total = 0
    pairs_literal = 0
    steps34 = 0
    good_star = good_3 = good_4 = good_det = good_unit = good_eps = good_leib = good_cc = True
    leib_count = 0
    cc_count = 0
    variants = {"unconjugated (-1)^(sum E) det Phi / M^(M-N)": [],
                "reciprocal (-1)^(sum E) M^(M-N) / conj(det Phi)": [],
                "no sign conj(det Phi) / M^(M-N)": [],
                "opposite sign -s_E": []}
    det_real = []
    good_rho = True
    naive_bad = set()
    for M in range(2, MMAX + 1):
        R = Ring(M)
        subs, idx, tab = minors_table(R, M)
        det = tab[M][0][0]
        cdet = R.conj(det)
        mul, conj, z, d = R.mul, R.conj, R.z, R.d
        MM = R.scal(R.one, M ** M)
        # Phi conj(Phi)^T = M 1, hence Phi^-1 = conj(Phi)^T / M with entry (e,k) = zeta^(-ek)/M
        for k in range(M):
            for k2 in range(M):
                acc = R.zero
                for e in range(M):
                    acc = R.add(acc, mul(z[(k * e) % M], z[(-k2 * e) % M]))
                if acc != R.scal(R.one, M if k == k2 else 0):
                    good_unit = False
        # |det Phi|^2 = M^M and det Phi^2 = (-1)^floor((M-1)/2) M^M (so det Phi is real or imaginary)
        if mul(det, cdet) != MM:
            good_det = False
        if mul(det, det) != R.scal(MM, (-1) ** ((M - 1) // 2)):
            good_det = False
        det_real.append((M, det == cdet))
        # the table against the Leibniz formula
        if M <= 6:
            for N in range(1, M + 1):
                for iK, K in enumerate(subs[N]):
                    for iE, E in enumerate(subs[N]):
                        if tab[N][iK][iE] != leibniz_minor(R, M, K, E):
                            good_leib = False
                        leib_count += 1
        # numerical sanity of the model: x -> exp(2 pi i/M)
        if M in (5, 6, 7):
            N = M // 2
            w = cmath.exp(2j * cmath.pi / M)
            K, E = subs[N][3], subs[N][-2]
            num = sum(sg * w ** sum(K[i] * E[p[i]] for i in range(N)) for p, sg in PERMS[N])
            if abs(num - R.embed(tab[N][idx[N][K]][idx[N][E]])) > 1e-9:
                good_leib = False
        for N in range(1, M):
            SN, iN, im = subs[N], idx[N], idx[M - N]
            CN, Cm = tab[N], tab[M - N]
            n = len(SN)
            pw = M ** (M - N)
            literal = M <= MLIT
            s0 = tuple(Fraction(c, pw) for c in cdet)
            s0neg = R.neg(s0)
            Kinfo = [(im[comp(M, K)], iN[negset(M, K)], eps(M, K), rho(M, K), sum(K) & 1) for K in SN]
            Einfo = [(im[comp(M, E)], sum(E) & 1) for E in SN]
            if len(set(k[2] for k in Kinfo)) != 2:
                good_eps = False
            if N == 1 and any(Kinfo[k][2] != (-1) ** k for k in range(M)):
                good_eps = False
            for K, kin in zip(SN, Kinfo):
                # closed form: rho(K) = (-1)^binom(N,2) if 0 is not in K, (-1)^binom(N-1,2) if 0 is in K;
                # the 'naive' sign of sorting the integers -k_i is (-1)^binom(N,2) for every K
                if kin[3] != (-1) ** ((N - 1) * (N - 2) // 2 if 0 in K else N * (N - 1) // 2):
                    good_rho = False
                if kin[3] != (-1) ** (N * (N - 1) // 2):
                    naive_bad.add((M, N))
            for iK in range(n):
                iKc, inK, e, r, pK = Kinfo[iK]
                rowc, rown, rowK = Cm[iKc], CN[inK], CN[iK]
                for iE in range(n):
                    iEc, pE = Einfo[iE]
                    X = rowc[iEc]          # f_{E^c}[K^c]
                    Y = rown[iE]           # f_E[-K]
                    if literal:
                        lhs = mul(s0neg if pE else s0, X)          # s_E f_{E^c}[K^c], Fractions
                        if lhs != tuple(e * y for y in Y):
                            good_star = False
                        pairs_literal += 1
                        # step 3:  f_E[K] = (-1)^(sum K + sum E) (det Phi / M^(M-N)) conj(f_{E^c}[K^c])
                        t = mul(det, conj(X))
                        sg = -1 if (pK ^ pE) else 1
                        if tuple(pw * v for v in rowK[iE]) != tuple(sg * v for v in t):
                            good_3 = False
                        # step 4:  conj(f_E[K]) = rho(K) f_E[-K]
                        if conj(rowK[iE]) != tuple(r * y for y in Y):
                            good_4 = False
                        steps34 += 1
                    else:
                        # (*) with the denominator cleared
                        t = mul(cdet, X)
                        sg = -e if pE else e
                        if t != tuple(sg * pw * y for y in Y):
                            good_star = False
                    pairs_total += 1
            # which variants of the constant also satisfy (*) for all (K, E)?  A constant c_E satisfies
            # (*) for all K iff c_E = s_E, because f_{E^c}[K^c] != 0 for some K (the compound is invertible).
            sE = lambda E: (s0neg if sum(E) & 1 else s0)
            v_unc = lambda E: tuple(Fraction((-1) ** sum(E) * c, pw) for c in det)
            rec0 = R.scal(R.inv(cdet), pw)
            v_rec = lambda E: R.scal(rec0, (-1) ** sum(E))
            for name, fn in (("unconjugated (-1)^(sum E) det Phi / M^(M-N)", v_unc),
                             ("reciprocal (-1)^(sum E) M^(M-N) / conj(det Phi)", v_rec),
                             ("no sign conj(det Phi) / M^(M-N)", lambda E: s0),
                             ("opposite sign -s_E", lambda E: R.neg(sE(E)))):
                if all(tuple(fn(E)) == sE(E) for E in SN):
                    variants[name].append((M, N))
            # step 2: the N-th compound C of Phi satisfies C conj(C)^T = M^N 1, so it is invertible
            if M <= MLIT:
                Cc = [[conj(v) for v in row] for row in CN]
                target = R.scal(R.one, M ** N)
                for a in range(n):
                    ra = CN[a]
                    for b in range(a, n):
                        rb = Cc[b]
                        acc = [0] * d
                        for c in range(n):
                            t = mul(ra[c], rb[c])
                            for i in range(d):
                                acc[i] += t[i]
                        if tuple(acc) != (target if a == b else R.zero):
                            good_cc = False
                cc_count += 1
        ctx[M] = {"R": R, "det": det, "cdet": cdet}
        if M <= MLIT:
            ctx[M].update({"subs": subs, "idx": idx, "tab": tab})
        del tab
    report("A1", good_unit and good_det,
           "Phi conj(Phi)^T = M*1, det Phi conj(det Phi) = M^M and (det Phi)^2 = (-1)^floor((M-1)/2) M^M, "
           "M = 2..%d (det Phi real for M = %s, purely imaginary otherwise)"
           % (MMAX, ",".join(str(m) for m, r in det_real if r)))
    report("A2", good_leib, "minors by Laplace recursion agree with the Leibniz formula: %d minors, M <= 6; "
                            "numerical embedding x -> exp(2 pi i/M) agrees" % leib_count)
    report("A3", good_cc, "step 2: C_N(Phi) conj(C_N(Phi))^T = M^N * 1, so the f_E are a basis: "
                          "%d cases (M <= %d, all N)" % (cc_count, MLIT))
    report("A4", good_3 and good_4,
           "step 3 (Jacobi for Phi, with det Phi / M^(M-N)) and step 4 (conj f_E[K] = rho(K) f_E[-K]): "
           "%d pairs (K,E) each, M <= %d, all N" % (steps34, MLIT))
    report("A5", good_star,
           "(*) s_E f_{E^c}[K^c] = eps(K) f_E[-K] with the README's s_E: %d pairs (K,E), all 2 <= M <= %d, "
           "all 1 <= N <= M-1 (%d of them with s_E as explicit Fractions, the rest with M^(M-N) cleared)"
           % (pairs_total, MMAX, pairs_literal))
    report("A6", good_eps, "eps takes both values for every (M,N), 2 <= M <= %d, and eps({k}) = (-1)^k for N = 1"
           % MMAX)
    exp_naive = set((M, N) for M in range(2, MMAX + 1) for N in range(1, M) if N % 2 == 0)
    report("A6'", good_rho and naive_bad == exp_naive,
           "step 4, the case 0 in K: rho(K) = (-1)^binom(N,2) if 0 is not in K and (-1)^binom(N-1,2) if 0 is in K; "
           "reading 'the permutation sorting (-k_1..-k_N)' with integers instead of residues in 0..M-1 gives the "
           "wrong sign for K containing 0 exactly when N is even (%d of the (M,N))" % len(naive_bad))
    for name, lst in variants.items():
        if not lst:
            where = "no (M,N)"
        elif len(lst) > 12:
            where = "%d of the (M,N): M in {%s}" % (len(lst), ",".join(str(m) for m in sorted(set(m for m, _ in lst))))
        else:
            where = " ".join("(%d,%d)" % mn for mn in lst)
        info("A7", "variant constant '%s' satisfies (*) for: %s" % (name, where))
    exp_unc = [(M, N) for M in range(2, MMAX + 1) for N in range(1, M) if M % 4 in (1, 2)]
    exp_rec = [(M, N) for M in range(2, MMAX + 1) for N in range(1, M) if M % 4 == 2 and 2 * N == M]
    report("A7", variants["unconjugated (-1)^(sum E) det Phi / M^(M-N)"] == exp_unc
           and variants["reciprocal (-1)^(sum E) M^(M-N) / conj(det Phi)"] == exp_rec
           and not variants["no sign conj(det Phi) / M^(M-N)"] and not variants["opposite sign -s_E"],
           "so the constant in (*) is pinned down: conj matters exactly when det Phi is imaginary (M = 0,3 mod 4), "
           "the reciprocal is wrong unless M = 2N = 2 mod 4, and the sign (-1)^(sum E) is needed in (*)")
    return ctx, pairs_total


# =============================================================================== polynomial model (P)

_FP = {}


def fpoly(E):
    """f_E = det(z_i^(e_j)) = sum_sigma sgn(sigma) prod_i z_i^(e_sigma(i)) as {exponent tuple: +-1}."""
    if E not in _FP:
        n = len(E)
        _FP[E] = {tuple(E[p[i]] for i in range(n)): sg for p, sg in PERMS[n]}
    return _FP[E]


def pmul(a, b, M):
    out = {}
    for ea, ca in a.items():
        for eb, cb in b.items():
            k = tuple((x + y) % M for x, y in zip(ea, eb))
            out[k] = out.get(k, 0) + ca * cb
    return {k: c for k, c in out.items() if c}


def expand_antisym(p, n):
    """Check that p (an element of Z[(Z/M)^n]) is antisymmetric and equals sum_E a_E f_E with
    a_E = coefficient of the increasing monomial z^E.  Returns (ok, a)."""
    ok = True
    for e, c in p.items():
        for i in range(n - 1):
            sw = e[:i] + (e[i + 1], e[i]) + e[i + 2:]
            if p.get(sw, 0) != -c:
                ok = False
    a = {E: c for E, c in p.items() if all(E[i] < E[i + 1] for i in range(n - 1))}
    recon = {}
    for E, c in a.items():
        for e, sg in fpoly(E).items():
            recon[e] = recon.get(e, 0) + c * sg
    if recon != p:
        ok = False
    return ok, a


def honest_poly_triple(M, N, R, s, E1, E2, E3):
    """phi(f_E1 f_E2 f_E3) = phi(f_E1) phi(f_E2) phi(f_E3) in Q(zeta)[z_1..z_(M-N)]/(z_i^M - 1), comparing
    the coefficients of ALL monomials.  Returns (ok, T, Tc)."""
    p = pmul(pmul(fpoly(E1), fpoly(E2), M), fpoly(E3), M)
    ok, a = expand_antisym(p, N)
    lhs = {}
    for E, c in a.items():
        coef = R.scal(s[E], c)
        for e, sg in fpoly(comp(M, E)).items():
            assert e not in lhs
            lhs[e] = coef if sg > 0 else R.neg(coef)
    q = pmul(pmul(fpoly(comp(M, E1)), fpoly(comp(M, E2)), M), fpoly(comp(M, E3)), M)
    okq, ac = expand_antisym(q, M - N)
    s123 = R.mul(R.mul(s[E1], s[E2]), s[E3])
    rhs = {e: R.scal(s123, c) for e, c in q.items()}
    return (ok and okq and lhs == rhs), a, ac


_SORT = {}


def struct_consts(M, E1, E2, E3):
    """Coefficients T^E of f_E in f_E1 f_E2 f_E3 (polynomial model), without expanding the full product:
    f_E1 f_E2 f_E3 = sum_{tau,ups} sgn(tau ups) Alt(z^(E1 + tau E2 + ups E3)),  Alt(z^v) = sgn(sort v) f_sort(v)
    or 0 if v has a repeated entry (exponents mod M)."""
    N = len(E1)
    cache = _SORT.setdefault((M, N), {})
    perms = PERMS[N]
    p3 = [(tuple(E3[u[i]] for i in range(N)), su) for u, su in perms]
    res = {}
    for t, st in perms:
        base = tuple(E1[i] + E2[t[i]] for i in range(N))
        for pe3, su in p3:
            v = tuple((b + c) % M for b, c in zip(base, pe3))
            hit = cache.get(v)
            if hit is None:
                hit = (tuple(sorted(v)), sort_sign(v)) if len(set(v)) == N else (None, 0)
                cache[v] = hit
            key, sg = hit
            if sg:
                res[key] = res.get(key, 0) + st * su * sg
    return {k: c for k, c in res.items() if c}


def check_T(R, M, s, T, Tc, E1, E2, E3):
    """Morphism property for one basis triple in terms of structure constants:
    T^E s_E = s_E1 s_E2 s_E3 T'^(E^c) for every E, where T' are the structure constants of F_(M-N)."""
    s123 = R.mul(R.mul(s[E1], s[E2]), s[E3])
    Tc2 = {comp(M, Ec): c for Ec, c in Tc.items()}
    for E in set(T) | set(Tc2):
        if R.scal(s[E], T.get(E, 0)) != R.scal(s123, Tc2.get(E, 0)):
            return False
    return True


def section_b_poly(ctx):
    """(b), polynomial model."""
    Tcache = {}
    # --- honest: full products, all monomials, all multisets {E1,E2,E3} (products are commutative)
    cases = [(M, N) for M in range(2, 6) for N in range(1, M)] + [(6, 3)]
    total = 0
    good = True
    fastgood = True
    per_case = []
    for M, N in cases:
        R = ctx[M]["R"]
        s = s_factors(R, M, N, ctx[M]["cdet"])
        basis = list(combinations(range(M), N))
        cnt = 0
        for E1, E2, E3 in combinations_with_replacement(basis, 3):
            ok, T, Tc = honest_poly_triple(M, N, R, s, E1, E2, E3)
            if not ok:
                good = False
            if (T != struct_consts(M, E1, E2, E3) or
                    Tc != struct_consts(M, comp(M, E1), comp(M, E2), comp(M, E3))):
                fastgood = False
            Tcache[(M, N, E1, E2, E3)] = (T, Tc)
            cnt += 1
        per_case.append("(%d,%d):%d" % (M, N, cnt))
        total += cnt
    report("B1", good,
           "conjecture from the definition, polynomial model, phi(f_E1 f_E2 f_E3) = phi(f_E1)phi(f_E2)phi(f_E3) "
           "compared on every monomial of (Z/M)^(M-N), products checked antisymmetric and expanded in the f_E: "
           "all %d unordered triples {E1,E2,E3} [%s]" % (total, " ".join(per_case)))
    report("B1'", fastgood, "the short formula for the structure constants agrees with the full products on "
                            "these %d triples" % total)
    # --- structure constants only: all unordered triples
    total2 = 0
    good2 = True
    per_case = []
    for M, N in [(6, 1), (6, 2), (6, 4), (6, 5), (7, 3)]:
        R = ctx[M]["R"]
        s = s_factors(R, M, N, ctx[M]["cdet"])
        basis = list(combinations(range(M), N))
        cb = {E: comp(M, E) for E in basis}
        cnt = 0
        for E1, E2, E3 in combinations_with_replacement(basis, 3):
            T = struct_consts(M, E1, E2, E3)
            Tc = struct_consts(M, cb[E1], cb[E2], cb[E3])
            if not check_T(R, M, s, T, Tc, E1, E2, E3):
                good2 = False
            cnt += 1
        per_case.append("(%d,%d):%d" % (M, N, cnt))
        total2 += cnt
    report("B2", good2, "same property through the structure constants (T^E s_E = s_E1 s_E2 s_E3 T'^(E^c) for all E): "
                        "all %d unordered triples [%s]" % (total2, " ".join(per_case)))
    # --- structure constants: random ordered triples in larger cases
    total3 = 0
    good3 = True
    per_case = []
    for M, N, ntr in [(7, 2, 80), (7, 4, 300), (7, 5, 80), (8, 2, 4), (8, 3, 80), (8, 4, 600), (8, 5, 80),
                      (8, 6, 4), (9, 3, 4), (9, 4, 80), (9, 5, 80), (10, 4, 3), (10, 5, 50)]:
        R = ctx[M]["R"]
        s = s_factors(R, M, N, ctx[M]["cdet"])
        basis = list(combinations(range(M), N))
        for _ in range(ntr):
            E1, E2, E3 = (random.choice(basis) for _ in range(3))
            T = struct_consts(M, E1, E2, E3)
            Tc = struct_consts(M, comp(M, E1), comp(M, E2), comp(M, E3))
            if not check_T(R, M, s, T, Tc, E1, E2, E3):
                good3 = False
        per_case.append("(%d,%d):%d" % (M, N, ntr))
        total3 += ntr
    report("B3", good3, "same, %d random triples in larger cases [%s]" % (total3, " ".join(per_case)))
    # --- odd products of five factors, full polynomial products
    cnt5 = 0
    good5 = True
    for M, N, ntr in [(4, 2, 40), (5, 2, 25), (5, 3, 25), (4, 1, 20), (4, 3, 20)]:
        R = ctx[M]["R"]
        s = s_factors(R, M, N, ctx[M]["cdet"])
        basis = list(combinations(range(M), N))
        for _ in range(ntr):
            Es = [random.choice(basis) for _ in range(5)]
            p = fpoly(Es[0])
            q = fpoly(comp(M, Es[0]))
            sc = s[Es[0]]
            for E in Es[1:]:
                p = pmul(p, fpoly(E), M)
                q = pmul(q, fpoly(comp(M, E)), M)
                sc = R.mul(sc, s[E])
            ok, a = expand_antisym(p, N)
            lhs = {}
            for E, c in a.items():
                coef = R.scal(s[E], c)
                for e, sg in fpoly(comp(M, E)).items():
                    lhs[e] = coef if sg > 0 else R.neg(coef)
            if not ok or lhs != {e: R.scal(sc, c) for e, c in q.items()}:
                good5 = False
            cnt5 += 1
    report("B4", good5, "remark 3, odd products: phi(f_1...f_5) = phi(f_1)...phi(f_5) on %d random 5-tuples of "
                        "basis elements, (M,N) = (4,1) (4,2) (4,3) (5,2) (5,3), full polynomial products" % cnt5)
    return Tcache


# =============================================================================== function model (F)

def antisym_dimension(M, N):
    """dim of the antisymmetric functions on mu_M^N = trace of the antisymmetrizer
    (1/N!) sum_sigma sgn(sigma) #{points fixed by sigma}."""
    tot = 0
    for p, sg in PERMS[N]:
        fixed = sum(1 for t in product(range(M), repeat=N) if all(t[p[i]] == t[i] for i in range(N)))
        tot += sg * fixed
    q, r = divmod(tot, len(PERMS[N]))
    assert r == 0
    return q


def binom(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def section_step1():
    good = True
    cnt = 0
    for M in range(1, 7):
        for N in range(1, min(M + 2, 6) + 1):
            if M ** N > 50000:
                continue
            if antisym_dimension(M, N) != binom(M, N):
                good = False
            cnt += 1
    report("S1", good, "step 1: dim{antisymmetric functions on mu_M^N} = binom(M,N), by the trace of the "
                       "antisymmetrizer on all M^N points, %d cases with M <= 6 including N = 1, N = M-1, N = M "
                       "(dim 1) and N = M+1 (dim 0, so M >= N is needed)" % cnt)


def function_model(M, N, ctx, triples, Tcache):
    """Everything on all points of mu_M^N and of mu_M^(M-N).  Returns dict of results."""
    R = ctx[M]["R"]
    d, z, mul = R.d, R.z, R.mul
    m = M - N
    s = s_factors(R, M, N, ctx[M]["cdet"])
    basis = list(combinations(range(M), N))
    cb = {E: comp(M, E) for E in basis}
    tupN = list(product(range(M), repeat=N))
    tupm = list(product(range(M), repeat=m))

    def ev(E, ks):
        n = len(E)
        acc = [0] * d
        for p, sg in PERMS[n]:
            t = z[sum(ks[i] * E[p[i]] for i in range(n)) % M]
            for i in range(d):
                acc[i] += sg * t[i]
        return tuple(acc)

    F = {E: {ks: ev(E, ks) for ks in tupN} for E in basis}             # f_E on mu_M^N
    G = {E: {ws: ev(cb[E], ws) for ws in tupm} for E in basis}         # f_{E^c} on mu_M^(M-N)
    res = {"anti": True, "dft": True, "expand": True, "intT": True, "morph": True, "rot": True, "even": True,
           "ntr": 0}
    # antisymmetry (hence vanishing on coinciding arguments) of f_E as a function on all points
    for table, n, tups in ((F, N, tupN), (G, m, tupm)):
        for E in basis:
            fE = table[E]
            for ks in tups:
                for i in range(n - 1):
                    sw = ks[:i] + (ks[i + 1], ks[i]) + ks[i + 2:]
                    if fE[sw] != R.neg(fE[ks]):
                        res["anti"] = False
                if len(set(ks)) < n and fE[ks] != R.zero:
                    res["anti"] = False
    # polynomials mod z_i^M = 1 are exactly the functions on mu_M^N: V = (zeta^(a.k)) has V conj(V)^T = M^N
    for ks in tupN:
        for ks2 in tupN:
            acc = [0] * d
            for a in tupN:
                t = z[sum(ai * (k - k2) for ai, k, k2 in zip(a, ks, ks2)) % M]
                for i in range(d):
                    acc[i] += t[i]
            if tuple(acc) != R.scal(R.one, M ** N if ks == ks2 else 0):
                res["dft"] = False
    # rotation z -> zeta^t z multiplies f_E by zeta^(t sum E)
    for E in basis:
        for t in range(M):
            for ks in tupN:
                if F[E][tuple((k + t) % M for k in ks)] != mul(z[(t * sum(E)) % M], F[E][ks]):
                    res["rot"] = False
    # exact linear algebra: coefficients from the increasing tuples, then verified on all points
    A = [[F[E][K] for E in basis] for K in basis]
    Ainv = mat_inverse(R, A)
    SG = {E: {ws: mul(s[E], G[E][ws]) for ws in tupm} for E in basis}  # phi(f_E) as a function
    nb = len(basis)
    for E1, E2, E3 in triples:
        p = {ks: mul(mul(F[E1][ks], F[E2][ks]), F[E3][ks]) for ks in tupN}
        pv = [p[K] for K in basis]
        a = {}
        for i in range(nb):
            acc = R.zero
            for j in range(nb):
                if any(pv[j]) and any(Ainv[i][j]):
                    acc = R.add(acc, mul(Ainv[i][j], pv[j]))
            if any(acc[1:]) or Fraction(acc[0]).denominator != 1:
                res["intT"] = False
            if any(acc):
                a[basis[i]] = int(acc[0])
        if (M, N, E1, E2, E3) in Tcache and a != Tcache[(M, N, E1, E2, E3)][0]:
            res["intT"] = False
        for ks in tupN:                      # p = sum_E a_E f_E at every point of mu_M^N
            acc = [0] * d
            for E, c in a.items():
                v = F[E][ks]
                for i in range(d):
                    acc[i] += c * v[i]
            if tuple(acc) != p[ks]:
                res["expand"] = False
        s123 = mul(mul(s[E1], s[E2]), s[E3])
        for ws in tupm:                      # phi(p) = phi(f_E1)phi(f_E2)phi(f_E3) at every point of mu_M^(M-N)
            acc = [0] * d
            for E, c in a.items():
                v = SG[E][ws]
                for i in range(d):
                    acc[i] += c * v[i]
            rhs = mul(s123, mul(mul(G[E1][ws], G[E2][ws]), G[E3][ws]))
            if tuple(acc) != rhs:
                res["morph"] = False
        res["ntr"] += 1
    # products of TWO: phi(f)phi(g) at w equals (fg) at the conjugates of the complementary roots (no sign),
    # and vanishes when two arguments coincide
    for E1, E2 in combinations_with_replacement(basis, 2):
        for ws in tupm:
            lhs = mul(SG[E1][ws], SG[E2][ws])
            if len(set(ws)) < m:
                if any(lhs):
                    res["even"] = False
            else:
                nk = negset(M, comp(M, tuple(sorted(ws))))
                if lhs != mul(F[E1][nk], F[E2][nk]):
                    res["even"] = False
    return res


def section_b_function(ctx, Tcache):
    plans = []
    for M, N in [(2, 1), (3, 1), (3, 2), (4, 1), (4, 2), (4, 3), (5, 2), (5, 3)]:
        basis = list(combinations(range(M), N))
        plans.append((M, N, list(combinations_with_replacement(basis, 3))))
    agg = {"anti": True, "dft": True, "expand": True, "intT": True, "morph": True, "rot": True, "even": True}
    per_case = []
    total = 0
    for M, N, triples in plans:
        res = function_model(M, N, ctx, triples, Tcache)
        for k in agg:
            agg[k] = agg[k] and res[k]
        per_case.append("(%d,%d):%d" % (M, N, res["ntr"]))
        total += res["ntr"]
    cases = " ".join("(%d,%d)" % (M, N) for M, N, _ in plans)
    report("F1", agg["anti"] and agg["dft"],
           "step 1 on all points: the monomials z^a, a in (Z/M)^N, evaluate to a basis of the functions on mu_M^N "
           "(V conj(V)^T = M^N), and every f_E, f_{E^c} is antisymmetric and vanishes on coinciding arguments; "
           + cases)
    report("F2", agg["expand"] and agg["intT"],
           "products f_E1 f_E2 f_E3 as functions on all of mu_M^N: coefficients solved from the increasing tuples by "
           "exact Gaussian elimination over Q(zeta) reproduce the product at EVERY point, are integers, and equal "
           "the polynomial-model structure constants")
    report("F3", agg["morph"],
           "conjecture from the definition, function model, compared at every point of mu_M^(M-N): all %d unordered "
           "triples [%s]" % (total, " ".join(per_case)))
    report("F4", agg["rot"], "remark 2: f_E(zeta^t z) = zeta^(t sum E) f_E(z) at every point, all t; " + cases)
    return agg["even"], cases


# =============================================================================== subset model (S)

def section_b_subset(ctx, MLIT):
    """The README's model: values on increasing tuples, expansion by exact linear algebra
    a = conj(C)^T p / M^N (C conj(C)^T = M^N was verified in A3), re-verified by C a = p."""
    total = 0
    good = True
    full_cases = []
    rnd_cases = []
    for M in range(2, MLIT + 1):
        R = ctx[M]["R"]
        mul, conj, d = R.mul, R.conj, R.d
        subs, idx, tab = ctx[M]["subs"], ctx[M]["idx"], ctx[M]["tab"]
        for N in range(1, M):
            SN = subs[N]
            n = len(SN)
            C = tab[N]
            Cc = [[conj(v) for v in row] for row in C]
            D = tab[M - N]                      # D[iL][iE'] = f_{E'}[L]
            ic = [idx[M - N][comp(M, E)] for E in SN]
            pw = M ** N
            s = s_factors(R, M, N, ctx[M]["cdet"])
            sv = [s[E] for E in SN]
            if n <= 10:
                triples = list(combinations_with_replacement(range(n), 3))
                full_cases.append("(%d,%d)" % (M, N))
            else:
                triples = [tuple(random.randrange(n) for _ in range(3)) for _ in range(40)]
                rnd_cases.append("(%d,%d)" % (M, N))
            for i1, i2, i3 in triples:
                p = [mul(mul(C[k][i1], C[k][i2]), C[k][i3]) for k in range(n)]
                a = {}
                for e in range(n):
                    acc = [0] * d
                    for k in range(n):
                        t = mul(Cc[k][e], p[k])
                        for i in range(d):
                            acc[i] += t[i]
                    if any(acc[1:]) or acc[0] % pw:
                        good = False
                    if acc[0]:
                        a[e] = acc[0] // pw
                for k in range(n):               # C a = p
                    acc = [0] * d
                    for e, c in a.items():
                        v = C[k][e]
                        for i in range(d):
                            acc[i] += c * v[i]
                    if tuple(acc) != p[k]:
                        good = False
                s123 = mul(mul(sv[i1], sv[i2]), sv[i3])
                for L in range(len(D)):          # phi(p)[L] = phi(f1)[L] phi(f2)[L] phi(f3)[L]
                    acc = [0] * d
                    row = D[L]
                    for e, c in a.items():
                        v = mul(sv[e], row[ic[e]])
                        for i in range(d):
                            acc[i] += c * v[i]
                    rhs = mul(s123, mul(mul(row[ic[i1]], row[ic[i2]]), row[ic[i3]]))
                    if tuple(acc) != rhs:
                        good = False
                total += 1
    report("S2", good,
           "conjecture from the definition, subset model with exact linear algebra in Q(zeta_M): %d triples; all "
           "unordered triples for %s; 40 random ordered triples for each of %s"
           % (total, " ".join(full_cases), " ".join(rnd_cases)))


# =============================================================================== section C

class Lattice:
    """Sublattice of Z^n generated by integer vectors, kept in echelon form."""

    def __init__(self, n):
        self.n = n
        self.rows = {}

    def add(self, v):
        v = list(v)
        for c in range(self.n):
            if v[c] == 0:
                continue
            r = self.rows.get(c)
            if r is None:
                self.rows[c] = v if v[c] > 0 else [-x for x in v]
                return
            while v[c] != 0:
                q = r[c] // v[c]
                if q:
                    r = [x - q * y for x, y in zip(r, v)]
                r, v = v, r
            self.rows[c] = r if r[c] > 0 else [-x for x in r]

    def index(self):
        """Index in Z^n (None if the rank is not n)."""
        if len(self.rows) < self.n:
            return None
        out = 1
        for c in range(self.n):
            out *= self.rows[c][c]
        return out


def solution_lattice(M, N, triples_iter, stop_at=None):
    """Any solution is s_E = c_E s0_E with s0 the README's factors (a verified solution).  Then phi_s is a
    morphism iff  c_E = c_E1 c_E2 c_E3 whenever f_E occurs in f_E1 f_E2 f_E3  (T^E != 0), i.e. iff c is a
    character of A = Z^basis / L, L spanned by e_E - e_E1 - e_E2 - e_E3.  Number of solutions = |A| = index of L
    (infinite if rank L < n).  Returns (index or None, number of triples used, weight_ok) where weight_ok says
    every relation is killed by E -> (1, sum E) in Z/2 x Z/M, so that the 2M factors +-zeta^(t sum E) are
    solutions and the index is >= 2M."""
    basis = list(combinations(range(M), N))
    pos = {E: i for i, E in enumerate(basis)}
    n = len(basis)
    lat = Lattice(n)
    weight_ok = True
    used = 0
    seen = set()
    for E1, E2, E3 in triples_iter:
        used += 1
        T = struct_consts(M, E1, E2, E3)
        for E in T:
            if (sum(E) - sum(E1) - sum(E2) - sum(E3)) % M:
                weight_ok = False
            v = [0] * n
            v[pos[E]] += 1
            for X in (E1, E2, E3):
                v[pos[X]] -= 1
            tv = tuple(v)
            if tv not in seen:
                seen.add(tv)
                lat.add(v)
        if stop_at is not None and lat.index() == stop_at:
            break
    return lat.index(), used, weight_ok


def section_c(ctx, Tcache, MMAX):
    # ---- remark 4
    good = True
    cnt = 0
    for M in range(2, MMAX + 1):
        R = ctx[M]["R"]
        for N in range(1, M):
            s = s_factors(R, M, N, ctx[M]["cdet"])
            target = (Fraction(M) ** (2 * N - M),) + (0,) * (R.d - 1)
            s0 = s[tuple(range(N))]
            for E, v in s.items():
                if R.mul(v, R.conj(v)) != target:
                    good = False
                if v != (R.neg(s0) if (sum(E) - sum(range(N))) & 1 else s0):
                    good = False
                cnt += 1
    report("C1", good, "remark 4: s_E conj(s_E) = M^(2N-M), i.e. |s_E| = M^(N-M/2), and s_E depends on E only "
                       "through (-1)^(sum E): %d factors, all 2 <= M <= %d, all N" % (cnt, MMAX))
    # ---- remark 2: the 2M families are solutions (direct, all triples) and pairwise distinct
    good = True
    cnt = 0
    per_case = []
    for M, N in [(4, 2), (5, 2), (5, 3), (6, 3)]:
        R = ctx[M]["R"]
        s = s_factors(R, M, N, ctx[M]["cdet"])
        basis = list(combinations(range(M), N))
        keys = [k for k in Tcache if k[0] == M and k[1] == N]
        if len(keys) > 300:
            keys = random.sample(keys, 300)
        for t in range(M):
            for sgn in (1, -1):
                s2 = {E: R.scal(R.mul(R.z[(t * sum(E)) % M], s[E]), sgn) for E in basis}
                for k in keys:
                    T, Tc = Tcache[k]
                    if not check_T(R, M, s2, T, Tc, k[2], k[3], k[4]):
                        good = False
                    cnt += 1
        per_case.append("(%d,%d):%dx%d" % (M, N, 2 * M, len(keys)))
    report("C2", good, "remark 2: each of the 2M choices +-zeta^(t sum E) s_E satisfies the morphism property "
                       "(structure-constant form): %d (choice, triple) checks [%s]" % (cnt, " ".join(per_case)))
    good = True
    cnt = 0
    for M in range(2, MMAX + 1):
        R = ctx[M]["R"]
        for N in range(1, M):
            basis = list(combinations(range(M), N))
            fam = set()
            for t in range(M):
                for sgn in (1, -1):
                    fam.add(tuple(R.scal(R.z[(t * sum(E)) % M], sgn) for E in basis))
            if len(fam) != 2 * M:
                good = False
            cnt += 1
    report("C3", good, "remark 2: the 2M choices are pairwise distinct for every (M,N), 2 <= M <= %d (%d cases)"
           % (MMAX, cnt))
    # ---- negative controls on the direct check
    ctl = []
    good = True
    for M, N in [(5, 2), (4, 2), (6, 3), (7, 3)]:
        R = ctx[M]["R"]
        s = s_factors(R, M, N, ctx[M]["cdet"])
        basis = list(combinations(range(M), N))
        triples = list(combinations_with_replacement(basis, 3))
        if len(triples) > 400:
            triples = random.sample(triples, 400)
        TT = [(E1, E2, E3, struct_consts(M, E1, E2, E3),
               struct_consts(M, comp(M, E1), comp(M, E2), comp(M, E3))) for E1, E2, E3 in triples]

        def passes(s2):
            return all(check_T(R, M, s2, T, Tc, E1, E2, E3) for E1, E2, E3, T, Tc in TT)
        E0 = basis[1]
        flip = dict(s)
        flip[E0] = R.neg(s[E0])
        dbl = dict(s)
        dbl[E0] = R.scal(s[E0], 2)
        nosign = {E: s[basis[0]] for E in basis}          # the E-independent factor conj(det Phi)/M^(M-N)
        unconj = {E: R.conj(s[E]) for E in basis}         # (-1)^(sum E) det Phi / M^(M-N)
        r = (passes(s), passes(flip), passes(dbl), passes(nosign), passes(unconj))
        ctl.append("(%d,%d): s %s, one sign flipped %s, one factor doubled %s, sign (-1)^(sum E) dropped %s, "
                   "det Phi not conjugated %s" % ((M, N) + tuple("passes" if x else "fails" for x in r)))
        expect = (True, False, False, M % 2 == 0, True)
        if r != expect:
            good = False
    report("C4", good, "controls (the direct check can fail; expected pattern: only s, the unconjugated variant "
                       "(= +-s) and, for even M, the sign-free variant (= the rotation t = M/2) pass): "
           + "; ".join(ctl))
    # ---- the full solution set
    lines = []
    good = True
    for M, N in [(4, 2), (5, 2)]:
        basis = list(combinations(range(M), N))
        index, used, wok = solution_lattice(M, N, combinations_with_replacement(basis, 3))
        lines.append("(%d,%d): |A| = %s from all %d triples" % (M, N, index, used))
        if index != 2 * M or not wok:
            good = False
    report("C5", good, "full solution set for (4,2) and (5,2), by solving the constraints c_E = c_E1 c_E2 c_E3 "
                       "(T^E != 0) for c = s/s_README as characters of A = Z^basis/L: " + "; ".join(lines)
           + " -- exactly 2M solutions, so the solution set is {+-zeta^(t sum E) s_E} and nothing else")
    good = True
    lines = []
    todo = [(M, N) for M in range(2, 7) for N in range(1, M)] + [(7, 2), (7, 3), (7, 4), (8, 2), (8, 3), (8, 4)]
    for M, N in todo:
        if (M, N) in ((4, 2), (5, 2)):
            continue
        basis = list(combinations(range(M), N))
        if M <= 6 and len(basis) <= 20 and N <= 4:
            it = combinations_with_replacement(basis, 3)
            index, used, wok = solution_lattice(M, N, it)
            lines.append("(%d,%d):%s" % (M, N, index))
        else:
            trip = list(combinations_with_replacement(basis, 3))
            random.shuffle(trip)
            index, used, wok = solution_lattice(M, N, trip[:4000], stop_at=2 * M)
            lines.append("(%d,%d):%s[%d triples]" % (M, N, index, used))
        if index != 2 * M or not wok:
            good = False
    report("C6", good, "same for further cases: number of solutions |A| (must be >= 2M; = 2M means the 2M choices of "
                       "remark 2 are all; entries with [k triples] stop as soon as the index reaches the lower "
                       "bound 2M): " + " ".join(lines))
    # ---- cross-check through the structure of three-algebra morphisms
    # A linear map between function algebras with phi(fgh) = phi(f)phi(g)phi(h) is (phi f)(y) = eta(y) f(sigma(y))
    # with eta in {0,+1,-1}.  So c is a solution iff P = C diag(c) C^-1 is a signed permutation matrix on the
    # N-subsets; looking at the row K0 = {0..N-1} (all f_E[K0] != 0) gives c_E = eta f_E[K1] / f_E[K0] for some K1.
    good = True
    lines = []
    for M, N in [(4, 2), (5, 2)]:
        R = ctx[M]["R"]
        mul = R.mul
        subs, idx, tab = ctx[M]["subs"], ctx[M]["idx"], ctx[M]["tab"]
        SN, C = subs[N], tab[N]
        n = len(SN)
        den = C[0]
        assert SN[0] == tuple(range(N)) and all(any(v) for v in den)
        rel = []
        for k in [k for k in Tcache if k[0] == M and k[1] == N]:
            for E in Tcache[k][0]:
                rel.append((idx[N][E], idx[N][k[2]], idx[N][k[3]], idx[N][k[4]]))
        found = []
        for i1, K1 in enumerate(SN):
            num = C[i1]
            if not all(any(v) for v in num):
                continue
            okc = all(mul(mul(num[e], den[a]), mul(den[b], den[c])) == mul(mul(num[a], num[b]), mul(num[c], den[e]))
                      for e, a, b, c in rel)
            if okc:           # eta = -1 gives the same equations (odd number of factors on both sides)
                found.append(K1)
        rot = []
        for K1 in found:      # is c_E = +-zeta^(t sum E)?
            i1 = idx[N][K1]
            hit = [(t, sg) for t in range(M) for sg in (1, -1)
                   if all(C[i1][e] == R.scal(mul(R.z[(t * sum(SN[e])) % M], den[e]), sg) for e in range(n))]
            rot.append(len(hit) == 1)
        lines.append("(%d,%d): %d admissible K1 = %s, each with eta = +-1 -> %d solutions, all of the form "
                     "+-zeta^(t sum E) s_E: %s" % (M, N, len(found), [list(K) for K in found], 2 * len(found),
                                                   all(rot)))
        if 2 * len(found) != 2 * M or not all(rot):
            good = False
    report("C7", good, "second determination (every three-algebra morphism of function spaces is a signed "
                       "pull-back): " + "; ".join(lines))


def section_c8():
    """Referee's addition (not in the README): why the 2M choices are all, for every M > N >= 1.
    If s is a solution then alpha: f_E -> (s_E/s0_E) f_E is an automorphism of the three-algebra F_N, hence a
    signed pull-back f -> eta * (f o pi) (C7).  With u = z_1 + .. + z_N one has the 'bump' identity
        u f_E = sum_j f_(E + e_j)     (exponent e_j -> e_j + 1 mod M; a term with a repeated exponent is 0),
    whose non-zero terms are, up to sign, distinct basis elements.  So u = f_E1/f_E0 with E0 = {0..N-1},
    E1 = {0..N-2, N}; u o pi = gamma u with gamma = c_E1/c_E0; comparing alpha(u f_E) = gamma c_E u f_E with the
    bump identity gives c_E' = gamma c_E for every bump E -> E', hence c_E = gamma^(sum E - sum E0) c_E0, and the
    wrap-around bump M-1 -> 0 gives gamma^M = 1.  Then pi is the rotation K -> K + t and c_E0 = +-zeta^(t sum E0).
    Checked here: the bump identity, and that every E is reached from E0 by bumps."""
    good = True
    cnt = 0
    for M in range(2, 8):
        for N in range(1, M):
            if N > 5:
                continue
            basis = list(combinations(range(M), N))
            u = {tuple(1 if i == j else 0 for i in range(N)): 1 for j in range(N)}
            reach = {tuple(range(N))}
            frontier = [tuple(range(N))]
            wrap = False
            for E in basis:
                ok, a = expand_antisym(pmul(u, fpoly(E), M), N)
                exp = {}
                for j in range(N):
                    v = list(E)
                    v[j] = (v[j] + 1) % M
                    if len(set(v)) == N:
                        key = tuple(sorted(v))
                        assert key not in exp
                        exp[key] = sort_sign(v)
                        if v[j] == 0:
                            wrap = True
                if not ok or a != exp:
                    good = False
                cnt += 1
            while frontier:
                E = frontier.pop()
                for j in range(N):
                    v = list(E)
                    v[j] += 1
                    if v[j] < M and len(set(v)) == N:
                        key = tuple(sorted(v))
                        if key not in reach:
                            reach.add(key)
                            frontier.append(key)
            if len(reach) != len(basis) or not wrap:
                good = False
    report("C8", good, "referee's addition, ingredients of a proof that the 2M choices are all for every M > N >= 1: "
                       "(z_1+..+z_N) f_E = sum_j f_(E+e_j) with distinct non-zero terms, every E is reached from "
                       "{0..N-1} by non-wrapping bumps, and a wrap-around bump exists: %d basis elements, "
                       "M <= 7, N <= 5" % cnt)


# =============================================================================== float sanity of the statement

def section_float():
    """The Theorem's formula with honest complex numbers zeta = exp(2 pi i/M) (floating point, 1e-9)."""
    def cdet(A):
        A = [row[:] for row in A]
        n = len(A)
        dt = 1 + 0j
        for c in range(n):
            piv = max(range(c, n), key=lambda r: abs(A[r][c]))
            if abs(A[piv][c]) < 1e-13:
                return 0j
            if piv != c:
                A[c], A[piv] = A[piv], A[c]
                dt = -dt
            dt *= A[c][c]
            for r in range(c + 1, n):
                f = A[r][c] / A[c][c]
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
        return dt
    worst = 0.0
    cnt = 0
    for M, N in [(3, 1), (4, 2), (5, 2), (6, 3), (7, 3), (7, 5)]:
        w = cmath.exp(2j * cmath.pi / M)
        Phi = [[w ** (k * e) for e in range(M)] for k in range(M)]
        dPhi = cdet(Phi)
        for E in combinations(range(M), N):
            sE = (-1) ** sum(E) * dPhi.conjugate() / M ** (M - N)
            Ec = comp(M, E)
            for K in combinations(range(M), N):
                Kc = comp(M, K)
                lhs = sE * cdet([[w ** (k * e) for e in Ec] for k in Kc])
                rhs = eps(M, K) * cdet([[w ** (k * e) for e in E] for k in negset(M, K)])
                worst = max(worst, abs(lhs - rhs))
                cnt += 1
    report("N", worst < 1e-9, "(*) with complex floating point zeta = exp(2 pi i/M), s_E literally as in the "
                              "Theorem: %d pairs, largest deviation %.1e" % (cnt, worst))


# =============================================================================== main

def main():
    MMAX, MLIT = 10, 8
    print("exact_check.py -- independent check of README.md (Ribault's conjecture, MO 55007); "
          "exact arithmetic in Q(zeta_M) = Q[x]/(Phi_M), Python %d.%d" % sys.version_info[:2])
    section_jacobi()
    ctx, pairs = section_a(MMAX, MLIT)
    sys.stderr.write("section A done %.1fs\n" % (time.time() - T0))
    section_float()
    section_step1()
    Tcache = section_b_poly(ctx)
    sys.stderr.write("section B poly done %.1fs\n" % (time.time() - T0))
    even_ok, cases = section_b_function(ctx, Tcache)
    sys.stderr.write("section B function done %.1fs\n" % (time.time() - T0))
    section_b_subset(ctx, MLIT)
    sys.stderr.write("section B subset done %.1fs\n" % (time.time() - T0))
    section_c(ctx, Tcache, MMAX)
    section_c8()
    sys.stderr.write("section C done %.1fs\n" % (time.time() - T0))
    info("R3", "products of two: phi(f)(w) phi(g)(w) = (fg)(conjugates of the complementary roots) with NO sign, and 0 "
               "when two arguments coincide -- %s at every point for all pairs of basis elements, %s.  So for N >= 2 "
               "(where fg is symmetric and not in F_N) phi together with the unsigned pull-back on symmetric functions "
               "IS multiplicative on S_N + F_N; remark 3's 'fails for even k' is literally meaningful only for N = 1."
         % ("verified" if even_ok else "NOT verified", cases))
    if not even_ok:
        global ALL_OK
        ALL_OK = False
    if ALL_OK:
        print("all checks passed")
    else:
        print("DISCREPANCY: at least one check failed, see the lines marked FAIL")
    sys.stderr.write("total %.1fs\n" % (time.time() - T0))


if __name__ == "__main__":
    main()
