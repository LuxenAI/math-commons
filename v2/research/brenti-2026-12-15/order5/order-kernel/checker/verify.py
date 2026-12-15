#!/usr/bin/env python3
"""Independent exact verifier for the order-kernel certificates K_{m,a} >= 0.

Written from the mathematical definitions and the certificate format documented in the
certifier's README.md (sections 2-3). The certifier's generator and checker code were not
read. Standard library only; integers and fractions.Fraction; no floats, no math, no numpy.

Usage:  python3 -I -B verify.py [--dir CERT_DIR] [--cases 2:1,3:4,4:5,5:7] [--jobs N]

See VERIFIER.md for the checklist (C0-C9, S1-S3).
"""
import hashlib
import itertools
import json
import os
import random
import sys
import time
from fractions import Fraction

DEFAULT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "certifier")
CLAIMED = [(2, 1), (3, 4), (4, 5), (5, 7)]

FAILURES = []


def report(ok, tag, msg):
    print(("PASS " if ok else "FAIL ") + tag + ": " + msg, flush=True)
    if not ok:
        FAILURES.append(tag)
    return ok


class CertError(Exception):
    pass


# ----------------------------------------------------------------------------------------
# Elementary exact arithmetic
# ----------------------------------------------------------------------------------------

def fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def comb(n, k):
    if k < 0 or k > n:
        return 0
    num = 1
    den = 1
    for i in range(k):
        num *= n - i
        den *= i + 1
    return num // den


def gcd(x, y):
    x, y = abs(x), abs(y)
    while y:
        x, y = y, x % y
    return x


def lcm(x, y):
    return x // gcd(x, y) * y


def det_frac(M):
    """Exact determinant of a square matrix of Fractions/ints (Gaussian elimination)."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    det = Fraction(1)
    for k in range(n):
        piv = None
        for r in range(k, n):
            if A[r][k] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        det *= A[k][k]
        for r in range(k + 1, n):
            if A[r][k] != 0:
                f = A[r][k] / A[k][k]
                for c in range(k, n):
                    A[r][c] -= f * A[k][c]
    return det


def det_int(M):
    """Exact determinant of an integer matrix (Bareiss fraction-free elimination)."""
    n = len(M)
    A = [list(row) for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


# ----------------------------------------------------------------------------------------
# Eulerian numbers and B-splines from the definitions
# ----------------------------------------------------------------------------------------

def eulerian_table(N):
    """E[n][k], 0<=k<=n<=N, from E(0,0)=1, E(n,k)=(k+1)E(n-1,k)+(n-k+1)E(n-1,k-1)."""
    E = [[1]]
    for n in range(1, N + 1):
        prev = E[-1]
        row = []
        for k in range(n + 1):
            a = (k + 1) * prev[k] if k <= n - 1 else 0
            b = (n - k + 1) * prev[k - 1] if k - 1 >= 0 else 0
            row.append(a + b)
        E.append(row)
    return E


def M_direct(q, x):
    """Truncated-power formula M_q(x) = sum_t (-1)^t C(q,t) (x-t)_+^{q-1} / (q-1)!,
    with (y)_+^0 = 1 for y >= 0 and 0 for y < 0 (so M_1 = indicator of [0,1))."""
    x = Fraction(x)
    tot = Fraction(0)
    for t in range(q + 1):
        y = x - t
        if y >= 0:
            term = comb(q, t) * (y ** (q - 1) if q >= 2 else Fraction(1))
            tot += term if t % 2 == 0 else -term
    return tot / fact(q - 1)


def M_rec(q, x):
    """Cox-de Boor style recurrence, used only as a self-test of M_direct."""
    x = Fraction(x)
    if q == 1:
        return Fraction(1) if 0 <= x < 1 else Fraction(0)
    return (x * M_rec(q - 1, x) + (q - x) * M_rec(q - 1, x - 1)) / (q - 1)


def bern(D, j, t):
    return comb(D, j) * Fraction(t) ** j * (1 - Fraction(t)) ** (D - j)


def local_power_coeffs(q, I):
    """Power coefficients a_k of P(t) = M_q(c + (num+t)/2^L), t in [0,1), using the
    piece of the truncated-power formula valid on the cell [c, c+1)."""
    c, num, L = I
    deg = q - 1
    beta = Fraction(1, 2 ** L)
    co = [Fraction(0)] * (deg + 1)
    for tau in range(0, min(c, q) + 1):   # (x - tau)_+ = x - tau >= 0 on the cell for tau <= c
        alpha = Fraction(c - tau) + Fraction(num, 2 ** L)
        w = comb(q, tau) * (1 if tau % 2 == 0 else -1)
        for k in range(deg + 1):
            co[k] += w * comb(deg, k) * alpha ** (deg - k) * beta ** k
    return [x / fact(deg) for x in co]


def bernstein_from_power(a_coeffs, D):
    """b_j = sum_{k<=j} C(j,k)/C(D,k) a_k  (t^k = sum_{j>=k} C(j,k)/C(D,k) B^D_j(t))."""
    assert len(a_coeffs) - 1 <= D
    out = []
    for j in range(D + 1):
        s = Fraction(0)
        for k in range(min(j, len(a_coeffs) - 1) + 1):
            s += Fraction(comb(j, k), comb(D, k)) * a_coeffs[k]
        out.append(s)
    return out


def interval_ends(I):
    c, num, L = I
    den = 2 ** L
    return Fraction(c * den + num, den), Fraction(c * den + num + 1, den)


class Kernel:
    """Bernstein data of f = (M_a, ..., M_{a+m-1}) on dyadic intervals."""

    def __init__(self, m, a):
        self.m, self.a = m, a
        self.D = a + m - 2
        self.rat = {}   # I -> list over j of tuple over i of Fraction
        self.intv = {}  # I -> (scale, list over j of tuple over i of int)

    def rational(self, I):
        if I not in self.rat:
            rows = [bernstein_from_power(local_power_coeffs(self.a + i, I), self.D)
                    for i in range(self.m)]
            self.rat[I] = [tuple(rows[i][j] for i in range(self.m)) for j in range(self.D + 1)]
        return self.rat[I]

    def integer(self, I):
        if I not in self.intv:
            R = self.rational(I)
            den = 1
            for v in R:
                for x in v:
                    den = lcm(den, x.denominator)
            V = [tuple(int(x * den) for x in v) for v in R]
            g = 0
            for v in V:
                for x in v:
                    g = gcd(g, x)
            if g > 1:
                V = [tuple(x // g for x in v) for v in V]
                scale = Fraction(den, g)
            else:
                scale = Fraction(den)
            assert scale > 0
            self.intv[I] = (scale, V)
        return self.intv[I]


# ----------------------------------------------------------------------------------------
# Certificate structure
# ----------------------------------------------------------------------------------------

def runs(pattern):
    """Maximal runs of equal consecutive intervals: list of (start, length)."""
    out = []
    i = 0
    m = len(pattern)
    while i < m:
        j = i
        while j + 1 < m and pattern[j + 1] == pattern[i]:
            j += 1
        out.append((i, j - i + 1))
        i = j + 1
    return out


def check_pattern_invariant(pattern, D):
    for (c, num, L) in pattern:
        if not (0 <= c <= D and 0 <= num < 2 ** L):
            raise CertError("interval outside [0,D+1): %r" % ((c, num, L),))
    for l in range(len(pattern) - 1):
        if pattern[l] == pattern[l + 1]:
            continue
        _, r0 = interval_ends(pattern[l])
        l1, _ = interval_ends(pattern[l + 1])
        if not r0 <= l1:
            raise CertError("intervals at positions %d,%d neither equal nor ordered: %r %r"
                            % (l, l + 1, pattern[l], pattern[l + 1]))


MAX_LEVEL = 40


def walk_tree(top, codes, m, D, leaf_cb):
    """Preorder walk per the documented format; calls leaf_cb(pattern) at each leaf."""
    if not isinstance(codes, list):
        raise CertError("code list is not a list")
    pos = [0]

    def rec(pattern):
        check_pattern_invariant(pattern, D)
        if pos[0] >= len(codes):
            raise CertError("code list exhausted")
        code = codes[pos[0]]
        pos[0] += 1
        if type(code) is not int:
            raise CertError("non-integer code %r" % (code,))
        if code == -1:
            leaf_cb(pattern)
            return
        if not 0 <= code < m:
            raise CertError("code out of range %r" % (code,))
        lo = code
        while lo > 0 and pattern[lo - 1] == pattern[code]:
            lo -= 1
        hi = code
        while hi < m - 1 and pattern[hi + 1] == pattern[code]:
            hi += 1
        r = hi - lo + 1
        c, num, L = pattern[code]
        if L + 1 > MAX_LEVEL:
            raise CertError("dyadic level exceeds %d" % MAX_LEVEL)
        left, right = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
        for k in range(r, -1, -1):
            child = list(pattern)
            for idx in range(lo, hi + 1):
                child[idx] = left if idx - lo < k else right
            rec(tuple(child))

    rec(tuple((c, 0, 0) for c in top))
    if pos[0] != len(codes):
        raise CertError("%d unconsumed codes" % (len(codes) - pos[0]))


# ----------------------------------------------------------------------------------------
# Leaf test: all minors det[b_J] >= 0, via incremental exterior products
# ----------------------------------------------------------------------------------------

_TABLES = {}


def wedge_tables(m):
    """tables[k][u] = terms (sign, row i, index of T\\{i} among k-subsets) expressing the
    (k+1)-minor on row set T (u-th (k+1)-subset) by Laplace expansion along the new
    (last) column: det = sum_idx (-1)^(idx+k) v[T[idx]] * minor_k(T minus T[idx])."""
    if m in _TABLES:
        return _TABLES[m]
    subsets = [list(itertools.combinations(range(m), k)) for k in range(m + 1)]
    index = [{S: u for u, S in enumerate(subsets[k])} for k in range(m + 1)]
    tables = []
    for k in range(m):
        tab = []
        for T in subsets[k + 1]:
            terms = []
            for idx, i in enumerate(T):
                S = T[:idx] + T[idx + 1:]
                terms.append((1 if (idx + k) % 2 == 0 else -1, i, index[k][S]))
            tab.append(tuple(terms))
        tables.append(tuple(tab))
    # cofactor rows: det = sum_i cof[i] * v[i], cof[i] = sign * w_{m-1}[index of rows\{i}]
    final = tables[m - 1][0]
    _TABLES[m] = (tables, final)
    return _TABLES[m]


def leaf_minors(groups, m, D):
    """groups: list of (V, r) with V = list of D+1 integer m-vectors. Enumerates every
    minor det[V_J] with J strictly increasing inside each group, columns in group order.
    Returns (count, min, sum, number of zero minors)."""
    tables, final = wedge_tables(m)
    specs = []
    for V, r in groups:
        for k in range(r):
            specs.append((V, k == 0, r - 1 - k))
    last = m - 1
    st = [0, None, 0, 0]  # count, min, sum, zeros

    def rec(p, w, prev):
        V, first, rem = specs[p]
        lo = 0 if first else prev + 1
        hi = D - rem
        if lo > hi:
            return
        if p == last:
            c = [0] * m
            for sign, i, x in final:
                c[i] = sign * w[x]
            vals = [sum(ci * vi for ci, vi in zip(c, v)) for v in V[lo:hi + 1]]
            mn = min(vals)
            st[0] += len(vals)
            st[1] = mn if st[1] is None or mn < st[1] else st[1]
            st[2] += sum(vals)
            st[3] += vals.count(0)
            return
        tab = tables[p]
        for j in range(lo, hi + 1):
            v = V[j]
            nw = [sum(s * v[i] * w[x] for s, i, x in terms) for terms in tab]
            rec(p + 1, nw, j)

    rec(0, [1], -1)
    return tuple(st)


def leaf_minors_fast(groups, m, D):
    """Same as leaf_minors, with the two innermost levels written out for m = 4, 5.
    Cross-checked against leaf_minors and against plain Bareiss determinants."""
    if m not in (4, 5):
        return leaf_minors(groups, m, D)
    tables, final = wedge_tables(m)
    specs = []
    for V, r in groups:
        for k in range(r):
            specs.append((V, k == 0, r - 1 - k))
    # cofactor of row i as a linear form in the (m-1)-th column v and the (m-2)-wedge w:
    # cof[i] = sign_i * sum_{(s,i',x) in tables[m-2][u_i]} s * v[i'] * w[x]
    cof_terms = [None] * m
    for sign, i, u in final:
        cof_terms[i] = tuple((sign * s, i2, x) for (s, i2, x) in tables[m - 2][u])
    st = [0, None, 0, 0]
    pen = m - 2

    def rec(p, w, prev):
        V, first, rem = specs[p]
        lo = 0 if first else prev + 1
        hi = D - rem
        if lo > hi:
            return
        if p == pen:
            Vn, firstn, remn = specs[p + 1]
            hin = D - remn
            # A[i][i'] such that cof[i] = sum_i' A[i][i'] v[i']
            A = [[0] * m for _ in range(m)]
            for i in range(m):
                for s, i2, x in cof_terms[i]:
                    A[i][i2] += s * w[x]
            A = [tuple(row) for row in A]
            cnt = 0
            mn = None
            sm = 0
            zc = 0
            if m == 5:
                (a00, a01, a02, a03, a04), (a10, a11, a12, a13, a14), \
                    (a20, a21, a22, a23, a24), (a30, a31, a32, a33, a34), \
                    (a40, a41, a42, a43, a44) = A
                for j in range(lo, hi + 1):
                    v0, v1, v2, v3, v4 = V[j]
                    c0 = a00 * v0 + a01 * v1 + a02 * v2 + a03 * v3 + a04 * v4
                    c1 = a10 * v0 + a11 * v1 + a12 * v2 + a13 * v3 + a14 * v4
                    c2 = a20 * v0 + a21 * v1 + a22 * v2 + a23 * v3 + a24 * v4
                    c3 = a30 * v0 + a31 * v1 + a32 * v2 + a33 * v3 + a34 * v4
                    c4 = a40 * v0 + a41 * v1 + a42 * v2 + a43 * v3 + a44 * v4
                    lon = 0 if firstn else j + 1
                    if lon > hin:
                        continue
                    vals = [c0 * x0 + c1 * x1 + c2 * x2 + c3 * x3 + c4 * x4
                            for (x0, x1, x2, x3, x4) in Vn[lon:hin + 1]]
                    q = min(vals)
                    if mn is None or q < mn:
                        mn = q
                    cnt += len(vals)
                    sm += sum(vals)
                    zc += vals.count(0)
            else:
                (a00, a01, a02, a03), (a10, a11, a12, a13), \
                    (a20, a21, a22, a23), (a30, a31, a32, a33) = A
                for j in range(lo, hi + 1):
                    v0, v1, v2, v3 = V[j]
                    c0 = a00 * v0 + a01 * v1 + a02 * v2 + a03 * v3
                    c1 = a10 * v0 + a11 * v1 + a12 * v2 + a13 * v3
                    c2 = a20 * v0 + a21 * v1 + a22 * v2 + a23 * v3
                    c3 = a30 * v0 + a31 * v1 + a32 * v2 + a33 * v3
                    lon = 0 if firstn else j + 1
                    if lon > hin:
                        continue
                    vals = [c0 * x0 + c1 * x1 + c2 * x2 + c3 * x3
                            for (x0, x1, x2, x3) in Vn[lon:hin + 1]]
                    q = min(vals)
                    if mn is None or q < mn:
                        mn = q
                    cnt += len(vals)
                    sm += sum(vals)
                    zc += vals.count(0)
            st[0] += cnt
            if mn is not None:
                st[1] = mn if st[1] is None or mn < st[1] else st[1]
            st[2] += sm
            st[3] += zc
            return
        tab = tables[p]
        for j in range(lo, hi + 1):
            v = V[j]
            nw = [sum(s * v[i] * w[x] for s, i, x in terms) for terms in tab]
            rec(p + 1, nw, j)

    rec(0, [1], -1)
    return tuple(st)


def leaf_minors_plain(groups, m, D):
    """Reference: itertools enumeration + Bareiss on each m x m integer matrix."""
    cnt, mn, sm, zc = 0, None, 0, 0
    for J in itertools.product(*[itertools.combinations(range(D + 1), r) for V, r in groups]):
        cols = []
        for (V, r), Jg in zip(groups, J):
            cols += [V[j] for j in Jg]
        d = det_int([[cols[l][i] for l in range(m)] for i in range(m)])
        cnt += 1
        mn = d if mn is None or d < mn else mn
        sm += d
        zc += (d == 0)
    return cnt, mn, sm, zc


def leaf_groups(kern, pattern):
    out = []
    for start, r in runs(pattern):
        I = pattern[start]
        out.append((I, r))
    return out


def expected_minor_count(groups, D):
    n = 1
    for _, r in groups:
        n *= comb(D + 1, r)
    return n


def check_top(kern, top, codes, minor_fn=None):
    """Walk one top pattern; leaf test at every leaf. Returns stats dict; raises CertError
    on a structural problem or on a negative minor."""
    m, D = kern.m, kern.D
    fn = minor_fn or leaf_minors_fast
    st = {"leaves": 0, "minors": 0, "zero_leaves": 0, "sum": 0, "maxL": 0}

    def on_leaf(pattern):
        gs = leaf_groups(kern, pattern)
        groups = [(kern.integer(I)[1], r) for I, r in gs]
        cnt, mn, sm, zc = fn(groups, m, D)
        if cnt != expected_minor_count(gs, D):
            raise CertError("minor count %d != expected %d at leaf %r"
                            % (cnt, expected_minor_count(gs, D), pattern))
        if mn < 0:
            raise CertError("negative minor %d at leaf %r" % (mn, pattern))
        st["leaves"] += 1
        st["minors"] += cnt
        st["sum"] += sm
        st["zero_leaves"] += (zc == cnt)
        st["maxL"] = max(st["maxL"], max(I[2] for I in pattern))

    walk_tree(top, codes, m, D, on_leaf)
    return st


# ----------------------------------------------------------------------------------------
# Parallel driver (at most --jobs worker processes, fork start method)
# ----------------------------------------------------------------------------------------

_G = {}


def _worker(chunk):
    kern = _G["kern"]
    tops, tree = _G["tops"], _G["tree"]
    tot = {"leaves": 0, "minors": 0, "zero_leaves": 0, "sum": 0, "maxL": 0}
    for t in chunk:
        try:
            st = check_top(kern, tuple(tops[t]), tree[t])
        except CertError as e:
            return ("fail", t, str(e))
        except RecursionError:
            return ("fail", t, "recursion too deep")
        for k in tot:
            tot[k] = max(tot[k], st[k]) if k == "maxL" else tot[k] + st[k]
    return ("ok", chunk, tot)


def check_all_tops(kern, tops, tree, jobs):
    _G["kern"], _G["tops"], _G["tree"] = kern, tops, tree
    # warm the interval cache before forking (top-level cells and their halves)
    for c in range(kern.D + 1):
        kern.integer((c, 0, 0))
    idx = list(range(len(tops)))
    chunks = [idx[i::max(1, 8 * jobs)] for i in range(max(1, 8 * jobs))]
    chunks = [c for c in chunks if c]
    tot = {"leaves": 0, "minors": 0, "zero_leaves": 0, "sum": 0, "maxL": 0}
    results = []
    if jobs <= 1:
        results = [_worker(c) for c in chunks]
    else:
        import multiprocessing
        ctx = multiprocessing.get_context("fork")
        with ctx.Pool(jobs) as pool:
            for res in pool.imap_unordered(_worker, chunks):
                results.append(res)
                if res[0] == "fail":
                    pool.terminate()
                    break
    for res in results:
        if res[0] == "fail":
            return False, res
        for k in tot:
            tot[k] = max(tot[k], res[2][k]) if k == "maxL" else tot[k] + res[2][k]
    return True, tot


# ----------------------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------------------

def check_C0():
    rng = random.Random(20261215)
    ok = True
    pts = [Fraction(rng.randrange(-30, 16 * 14), 16) for _ in range(40)]
    pts += [Fraction(k) for k in range(-1, 15)] + [Fraction(1, 3), Fraction(22, 7)]
    for q in range(1, 14):
        for x in pts:
            if M_direct(q, x) != M_rec(q, x):
                ok = False
    report(ok, "C0a", "truncated-power M_q equals the recurrence at %d points, q=1..13" % len(pts))
    E = eulerian_table(12)
    ok_rows = E[:4] == [[1], [1, 1], [1, 4, 1], [1, 11, 11, 1]]
    ok_b = ok_rows and all(E[N][k] == fact(N + 1) * M_direct(N + 2, k + 1)
                           for N in range(13) for k in range(N + 1))
    report(ok_b, "C0b", "E rows (1),(1,1),(1,4,1),(1,11,11,1) and E(N,k)=(N+1)! M_{N+2}(k+1), N<=12")
    ok_c = True
    for q in range(1, 14):
        for x in pts:
            v = M_direct(q, x)
            if (x < 0 or x >= q) and v != 0:
                ok_c = False
            if q >= 2 and v != M_direct(q, q - x):
                ok_c = False
            if v < 0:
                ok_c = False
        if q >= 2 and M_direct(q, q) != 0:
            ok_c = False
    ok_c = ok_c and M_direct(1, 0) == 1 and M_direct(1, 1) == 0
    report(ok_c, "C0c", "support [0,q) (half-open), M_q>=0, symmetry M_q(x)=M_q(q-x) at test points")


def check_C6(kern, intervals, tag):
    """Bernstein form on every used interval equals directly evaluated M_q."""
    ts = [Fraction(0), Fraction(1, 7), Fraction(1, 2), Fraction(5, 6), Fraction(99, 100)]
    ok = True
    for I in sorted(intervals):
        R = kern.rational(I)
        scale, V = kern.integer(I)
        lft, rgt = interval_ends(I)
        for t in ts:
            x = lft + t * (rgt - lft)
            B = [bern(kern.D, j, t) for j in range(kern.D + 1)]
            for i in range(kern.m):
                val = sum(R[j][i] * B[j] for j in range(kern.D + 1))
                vali = sum(V[j][i] * B[j] for j in range(kern.D + 1))
                if val != M_direct(kern.a + i, x) or vali != scale * val:
                    ok = False
    return report(ok, "C6 " + tag, "Bernstein coefficients on all %d used intervals reproduce "
                  "M_q (truncated-power formula) at 5 points each, and integer scaling > 0"
                  % len(intervals))


def collect_leaves(kern, tops, tree, sel):
    leaves = []
    for t in sel:
        walk_tree(tuple(tops[t]), tree[t], kern.m, kern.D, lambda p: leaves.append(p))
    return leaves


def check_C7(kern, leaves, tag, rng, max_minors):
    """Exact check of K(s) = sum_J det[b_J] prod_g det[B_j(t_l)] at rational points."""
    m, D, a = kern.m, kern.D, kern.a
    nchk = 0
    ok = True
    for pattern in leaves:
        gs = leaf_groups(kern, pattern)
        if expected_minor_count(gs, D) > max_minors:
            continue
        s = []
        tg = []
        for I, r in gs:
            vals = sorted(rng.sample(range(0, 1009), r))
            tl = [Fraction(v, 1009) for v in vals]
            lft, rgt = interval_ends(I)
            s += [lft + t * (rgt - lft) for t in tl]
            tg.append(tl)
        Kd = det_frac([[M_direct(a + i, sl) for sl in s] for i in range(m)])
        total = Fraction(0)
        scl = Fraction(1)
        for I, r in gs:
            scl *= kern.integer(I)[0] ** r
        for J in itertools.product(*[itertools.combinations(range(D + 1), r) for I, r in gs]):
            cols = []
            for (I, r), Jg in zip(gs, J):
                V = kern.integer(I)[1]
                cols += [V[j] for j in Jg]
            d = det_int([[cols[l][i] for l in range(m)] for i in range(m)])
            if d == 0:
                continue
            G = Fraction(1)
            for (I, r), Jg, tl in zip(gs, J, tg):
                g = det_frac([[bern(D, j, t) for j in Jg] for t in tl])
                if g < 0:          # C7(a): Bernstein collocation minors are >= 0
                    ok = False
                G *= g
            total += d * G
        if total != scl * Kd:
            ok = False
        nchk += 1
    return report(ok and nchk > 0, "C7 " + tag,
                  "leaf expansion identity K(s)=sum_J det[b_J]*prod_g Bernstein-minor holds "
                  "exactly, and every Bernstein collocation minor used is >= 0, at a random "
                  "rational point of %d leaves" % nchk)


def check_R(m, a, rng, npts):
    """Sanity only (not part of the proof): K_{m,a} >= 0 at random rational ordered points."""
    D = a + m - 2
    mn = None
    for _ in range(npts):
        s = sorted(set(Fraction(rng.randrange(-8, (D + 2) * 1024), 1024) for _ in range(m)))
        if len(s) < m:
            continue
        K = det_frac([[M_direct(a + i, x) for x in s] for i in range(m)])
        mn = K if mn is None or K < mn else mn
    return report(mn is not None and mn >= 0, "R (%d,%d)" % (m, a),
                  "sanity: K >= 0 at %d random rational ordered points (direct evaluation)" % npts)


def header_ok(cert, m, a):
    return cert.get("m") == m and cert.get("a") == a and cert.get("D") == a + m - 2


def tops_ok(cert, m, a):
    D = a + m - 2
    tops, tree = cert.get("tops"), cert.get("tree")
    expect = [list(t) for t in itertools.combinations_with_replacement(range(D + 1), m)]
    return (tops == expect and len(expect) == comb(D + m, m) and isinstance(tree, list)
            and len(tree) == len(tops))


def main():
    args = sys.argv[1:]
    cdir = DEFAULT_DIR
    cases = list(CLAIMED)
    jobs = 2
    i = 0
    while i < len(args):
        if args[i] == "--dir":
            cdir = args[i + 1]
            i += 2
        elif args[i] == "--cases":
            cases = [tuple(int(x) for x in c.split(":")) for c in args[i + 1].split(",")]
            i += 2
        elif args[i] == "--jobs":
            jobs = max(1, min(2, int(args[i + 1])))
            i += 2
        else:
            print("unknown argument %r" % args[i])
            return 2
    t0 = time.time()
    print("verify.py: certificate dir %s, cases %s, jobs %d" % (cdir, cases, jobs), flush=True)
    rng = random.Random(485887180201)

    check_C0()

    # --- cross-check of the fast minor enumerator against plain Bareiss ------------------
    ok = True
    for (m, a) in [(3, 3), (4, 5), (5, 7), (4, 4)]:
        kern = Kernel(m, a)
        D = kern.D
        for trial in range(6 if m < 5 else 3):
            cells = sorted(rng.randrange(0, D + 1) for _ in range(m))
            if trial == 0:
                cells = [1] * m
            pattern = tuple((c, 0, 0) for c in cells)
            if trial == 1:
                pattern = tuple((c, 1, 1) for c in cells)
            gs = leaf_groups(kern, pattern)
            groups = [(kern.integer(I)[1], r) for I, r in gs]
            r1 = leaf_minors_plain(groups, m, D)
            r2 = leaf_minors(groups, m, D)
            r3 = leaf_minors_fast(groups, m, D)
            if not (r1 == r2 == r3 and r1[0] == expected_minor_count(gs, D)):
                ok = False
                print("   mismatch", (m, a), pattern, r1, r2, r3)
    report(ok, "E0", "fast exterior-product minor enumeration agrees with itertools+Bareiss "
           "(count, min, sum, zeros) on random patterns of (3,3),(4,4),(4,5),(5,7)")

    verdicts = {}
    loaded = {}
    for (m, a) in cases:
        tag = "(%d,%d)" % (m, a)
        fn = os.path.join(cdir, "cert_m%d_a%d.json" % (m, a))
        case_ok = True
        try:
            raw = open(fn, "rb").read()
            cert = json.loads(raw.decode("utf-8"))
        except Exception as e:  # noqa
            report(False, "C1 " + tag, "cannot load %s: %s" % (fn, e))
            verdicts[(m, a)] = "incomplete"
            continue
        print("     %s sha256 %s" % (fn, hashlib.sha256(raw).hexdigest()), flush=True)
        D = a + m - 2
        case_ok &= report(header_ok(cert, m, a), "C1 " + tag,
                          "header m=%r a=%r D=%r (expected %d,%d,%d)"
                          % (cert.get("m"), cert.get("a"), cert.get("D"), m, a, D))
        tops = cert.get("tops")
        tree = cert.get("tree")
        case_ok &= report(tops_ok(cert, m, a), "C3 " + tag,
                          "tops = all %d nondecreasing cell tuples in {0..%d}^%d, "
                          "one code list each" % (comb(D + m, m), D, m))
        if not case_ok:
            verdicts[(m, a)] = "fail"
            continue
        kern = Kernel(m, a)
        try:
            leaves = collect_leaves(kern, tops, tree, range(len(tops)))
            structure_ok = True
        except (CertError, RecursionError) as e:
            structure_ok = False
            leaves = []
            print("     structural error:", e)
        case_ok &= report(structure_ok, "C4 " + tag,
                          "all %d code lists parse in preorder, consumed exactly; interval order "
                          "invariant holds at every node; %d leaves" % (len(tree), len(leaves)))
        if not structure_ok:
            verdicts[(m, a)] = "fail"
            continue
        used = set()
        for p in leaves:
            used.update(p)
        case_ok &= check_C6(kern, used, tag)
        # C7 spot check: all leaves for small cases, a sample of leaves otherwise
        if m <= 3:
            sample = leaves
            cap = 10 ** 6
        else:
            cap = 4000 if m == 4 else 10000
            small = [p for p in leaves
                     if expected_minor_count(leaf_groups(kern, p), kern.D) <= cap]
            split_leaves = [p for p in small if any(I[2] > 0 for I in p)]
            others = [p for p in small if all(I[2] == 0 for I in p)]
            sample = rng.sample(split_leaves, min(8, len(split_leaves))) + \
                rng.sample(others, min(10, len(others)))
        case_ok &= check_C7(kern, sample, tag, rng, cap)
        case_ok &= check_R(m, a, rng, 300)
        # E1: second, plain method (itertools + Bareiss) on all leaves of the small cases and
        # on a random sample of 12 leaves of larger ones; must agree exactly with the fast one
        e1 = leaves if m <= 4 else rng.sample(leaves, min(12, len(leaves)))
        ok_e1 = True
        for p in e1:
            gs = leaf_groups(kern, p)
            groups = [(kern.integer(I)[1], r) for I, r in gs]
            if leaf_minors_plain(groups, m, kern.D) != leaf_minors_fast(groups, m, kern.D):
                ok_e1 = False
        case_ok &= report(ok_e1, "E1 " + tag, "plain itertools+Bareiss minors agree exactly "
                          "with the fast enumerator on %d leaves" % len(e1))
        t1 = time.time()
        ok_all, res = check_all_tops(kern, tops, tree, jobs if m >= 5 else 1)
        if ok_all:
            case_ok &= report(True, "C8 " + tag,
                              "every minor det[b_J] >= 0 on every leaf: %d leaves, %d minors "
                              "(count = prod C(D+1,r_g) at each leaf), %d leaves with all minors "
                              "zero, max dyadic level %d, sum of minors %d [%.0fs]"
                              % (res["leaves"], res["minors"], res["zero_leaves"], res["maxL"],
                                 res["sum"] % 10 ** 12, time.time() - t1))
        else:
            case_ok &= report(False, "C8 " + tag, "top %r: %s" % (res[1], res[2]))
        verdicts[(m, a)] = "pass" if case_ok else "fail"
        loaded[(m, a)] = (kern, tops, tree)

    # --- C9 negative controls -----------------------------------------------------------
    for (m, a), (kern, tops, tree) in loaded.items():
        tag = "(%d,%d)" % (m, a)
        split = [t for t in range(len(tops)) if tree[t] != [-1]]
        if split:
            rejected = 0
            for t in split:
                try:
                    check_top(kern, tuple(tops[t]), [-1])
                except CertError:
                    rejected += 1
            report(rejected == len(split), "C9a " + tag,
                   "replacing each of the %d split nodes at top level by a leaf is rejected "
                   "(%d/%d rejected by a negative minor)" % (len(split), rejected, len(split)))
        # (b) dropped top, (d) truncated / extended code list
        rej_b = not tops_ok({"m": m, "a": a, "D": kern.D, "tops": tops[:-1], "tree": tree[:-1]},
                            m, a)
        rej_d = True
        for t in (split[:1] if split else [0]):
            for codes in (tree[t][:-1], tree[t] + [-1]):
                try:
                    walk_tree(tuple(tops[t]), codes, m, kern.D, lambda p: None)
                    rej_d = False
                except CertError:
                    pass
        # (c) header a changed: tops/D no longer match the claimed pair
        rej_c = not header_ok({"m": m, "a": a + 1, "D": a + m - 2, "tops": tops, "tree": tree},
                              m, a)
        report(rej_b and rej_c and rej_d, "C9bcd " + tag,
               "dropped top, changed header a, truncated and extended code list all rejected")

    # (e) known-bad kernel (3,3): exact negative point and all-leaf certificate rejected
    # witness located by an exact search on the (1/16)Z grid of cells 0..1 (explore33.py)
    wit = (Fraction(15, 16), Fraction(1), Fraction(9, 8))
    kw = det_frac([[M_direct(3 + i, x) for x in wit] for i in range(3)])
    best = (kw, tuple(x * 16 for x in wit)) if kw < 0 else None
    kern33 = Kernel(3, 3)
    tops33 = [list(t) for t in itertools.combinations_with_replacement(range(kern33.D + 1), 3)]
    rej = 0
    for t in tops33:
        try:
            check_top(kern33, tuple(t), [-1])
        except CertError:
            rej += 1
    ok_e = best is not None and best[0] < 0 and rej > 0
    report(ok_e, "C9e (3,3)", "exact K_{3,3}(s) = %s < 0 at s = %s; the all-leaf (3,3) "
           "certificate is rejected at %d of %d top patterns"
           % (best[0] if best else None,
              [str(Fraction(x, 16)) for x in best[1]] if best else None, rej, len(tops33)))

    # --- Supplementary strictness checks -------------------------------------------------
    for (m, a) in cases:
        tag = "(%d,%d)" % (m, a)
        vals = []
        for h in range(a):
            sig = Fraction(2 * h + 1, 2)
            vals.append(det_frac([[M_direct(a + i, sig + l) for l in range(m)]
                                  for i in range(m)]))
        report(all(v > 0 for v in vals), "S1 " + tag,
               "K(sigma,...,sigma+m-1) > 0 for sigma = 1/2..%d/2 (min %s)"
               % (2 * a - 1, min(vals)))
    NMAX = 30
    E = eulerian_table(NMAX + 6)
    for m in range(1, 6):
        ok = True
        for n in range(0, NMAX + 1):
            for k in range(0, n + 1):
                Mx = [[E[n + i][k + j] if k + j <= n + i else 0 for j in range(m)]
                      for i in range(m)]
                if det_int(Mx) <= 0:
                    ok = False
        report(ok, "S2 m=%d" % m, "D_m(n,k) > 0 exactly for 0<=k<=n<=%d" % NMAX)
    ok = True
    for p in range(1, 21):
        for m in range(1, 6):
            for h in range(p):
                delta = Fraction(2 * h + 1, 2)
                if det_frac([[M_direct(p, delta + l - j) for j in range(m)]
                             for l in range(m)]) <= 0:
                    ok = False
    report(ok, "S3", "collocation factor det[M_p(delta+l-j)] > 0 for half-integer delta in (0,p), "
           "p<=20, m<=5 (sanity for Schoenberg-Whitney step)")

    print("per-case verdicts: " + ", ".join("(%d,%d): %s" % (k[0], k[1], v)
                                            for k, v in verdicts.items()))
    print("elapsed %.0fs" % (time.time() - t0))
    if FAILURES or any(v != "pass" for v in verdicts.values()):
        print("NOT VERIFIED: failed checks: %s" % FAILURES)
        return 1
    print("VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
