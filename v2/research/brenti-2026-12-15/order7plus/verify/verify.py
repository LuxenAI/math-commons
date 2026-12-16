#!/usr/bin/env python3
"""Independent exact verifier for the order-7/8/9 chain certificates (GLUING.md Corollary 5.1).

Standard library only.  Arithmetic is int and fractions.Fraction; no floats, no math, no numpy.
The (C) census of the large items is delegated to census.c (compiled at run time with gcc and GMP);
that helper is cross-validated cell by cell against the pure-Python census below.

Usage (from this directory):  python3 -I -B verify.py [--jobs 2] [--pylimit N] [--filter]
  --jobs J     at most J (1 or 2) census.c processes at once (default 2)
  --pylimit N  run the pure-Python full-route census on every (C) item with at most N leaf minors
               (default 4e8), in addition to census.c, and require cell-by-cell agreement
  --filter     run census.c with its double filter (faster) instead of pure GMP (default)
See VERIFIER.md for the checklist and README.md for the verdict.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
CERTS = os.path.normpath(os.path.join(HERE, "..", "certs"))
TARGETS = [(7, 11), (8, 13), (9, 15)]

# ----------------------------------------------------------------------------------------------
# reporting
# ----------------------------------------------------------------------------------------------
FAILURES = []
NCHECK = [0]


def check(name, ok, detail=""):
    NCHECK[0] += 1
    status = "PASS" if ok else "FAIL"
    line = "[%s] %s" % (status, name)
    if detail:
        line += " -- " + detail
    print(line, flush=True)
    if not ok:
        FAILURES.append(name)
    return ok


class Reject(Exception):
    """Raised by the certificate checker when a certificate is rejected."""


def need(cond, msg):
    if not cond:
        raise Reject(msg)


# ----------------------------------------------------------------------------------------------
# integer helpers and integer polynomials (lists of ints, index = power of t)
# ----------------------------------------------------------------------------------------------
_FACT = [1]


def fact(n):
    while len(_FACT) <= n:
        _FACT.append(_FACT[-1] * len(_FACT))
    return _FACT[n]


def binom(n, k):
    if k < 0 or k > n:
        return 0
    return fact(n) // (fact(k) * fact(n - k))


def gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def ptrim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def padd(p, q):
    n = max(len(p), len(q))
    return ptrim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def psub(p, q):
    n = max(len(p), len(q))
    return ptrim([(p[i] if i < len(p) else 0) - (q[i] if i < len(q) else 0) for i in range(n)])


def pmul(p, q):
    if not p or not q:
        return []
    r = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                r[i + j] += a * b
    return ptrim(r)


def pderiv(p):
    return ptrim([i * p[i] for i in range(1, len(p))])


def pdiv_exact(num, den):
    """Exact division of integer polynomials; raises if not exact."""
    num = ptrim(num)
    den = ptrim(den)
    if not num:
        return []
    assert den, "division by zero polynomial"
    dn = len(den) - 1
    lc = den[-1]
    num = list(num)
    q = [0] * (len(num) - dn) if len(num) - dn > 0 else []
    for i in range(len(num) - 1, dn - 1, -1):
        c = num[i]
        if c == 0:
            continue
        qq, rr = divmod(c, lc)
        assert rr == 0, "inexact polynomial division"
        q[i - dn] = qq
        for j in range(dn + 1):
            num[i - dn + j] -= qq * den[j]
    assert not any(num), "inexact polynomial division (remainder)"
    return ptrim(q)


def peval(p, x):
    r = Fraction(0) if isinstance(x, Fraction) else 0
    for c in reversed(p):
        r = r * x + c
    return r


def pcompose_affine(p, num, den, shift):
    """Return den^D * p((shift + num*t)/den) as an integer polynomial in t, D = deg p.

    Used for exact dyadic subdivision: [0,1/2] is (shift,num,den)=(0,1,2), [1/2,1] is (1,1,2)."""
    D = len(p) - 1
    if D < 0:
        return []
    # p(y) with y = (shift + num t)/den ; den^D p(y) = sum_i p_i (shift+num t)^i den^(D-i)
    res = [0] * (D + 1)
    lin = [1]
    for i in range(D + 1):
        if i > 0:
            lin = pmul(lin, [shift, num])
        c = p[i] * den ** (D - i)
        if c:
            for k, a in enumerate(lin):
                res[k] += c * a
    return ptrim(res)


def bernstein_scaled(p, D=None):
    """Bernstein coefficients of p on [0,1] in degree D (default deg p), multiplied by D! > 0."""
    p = ptrim(p)
    if D is None:
        D = len(p) - 1
    assert D >= len(p) - 1
    out = []
    for j in range(D + 1):
        s = 0
        fj = fact(j)
        for i in range(min(j, len(p) - 1) + 1):
            if p[i]:
                s += p[i] * (fj // fact(j - i)) * fact(D - i)
        out.append(s)
    return out


def det_fraction(M):
    """Exact determinant of a square matrix of Fractions/ints (Gaussian elimination)."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    det = Fraction(1)
    for c in range(n):
        piv = None
        for r in range(c, n):
            if A[r][c] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        det *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return det


def det_int(M):
    """Exact determinant of a square integer matrix (Bareiss)."""
    n = len(M)
    if n == 0:
        return 1
    A = [list(r) for r in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    sw = r
                    break
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


# ----------------------------------------------------------------------------------------------
# K0: cardinal B-spline pieces from the definition
# ----------------------------------------------------------------------------------------------
class Splines:
    """S[q][k] = (q-1)! * M_q(k + t), t in [0,1], as an integer polynomial in t (k = 0..q-1)."""

    def __init__(self, qmax):
        self.qmax = qmax
        P = {1: [[Fraction(1)]]}  # Fraction pieces of M_q from M_{q+1}(x) = int_{x-1}^{x} M_q
        for q in range(1, qmax):
            new = []
            for k in range(q + 1):
                cur = P[q][k] if k < q else []
                prv = P[q][k - 1] if k >= 1 else []
                Icur = [Fraction(0)] + [c / (i + 1) for i, c in enumerate(cur)]
                Iprv = [Fraction(0)] + [c / (i + 1) for i, c in enumerate(prv)]
                n = max(len(Icur), len(Iprv))
                poly = [(Icur[i] if i < len(Icur) else 0) - (Iprv[i] if i < len(Iprv) else 0)
                        for i in range(n)]
                poly[0] += sum(Iprv, Fraction(0))  # int_s^1 prv = Iprv(1) - Iprv(s)
                new.append(poly)
            P[q + 1] = new
        self.P = P
        S = {}
        for q in range(1, qmax + 1):
            S[q] = []
            for k in range(q):
                sc = [c * fact(q - 1) for c in P[q][k]]
                assert all(c.denominator == 1 for c in sc), "non-integer scaled piece"
                S[q].append(ptrim([int(c) for c in sc]))
        self.S = S

    def piece(self, q, k):
        if 0 <= k < q:
            return self.S[q][k]
        return []

    def value(self, q, x):
        """M_q(x) exactly (x Fraction), from the pieces."""
        x = Fraction(x)
        k = x.numerator // x.denominator
        if k < 0 or k >= q:
            return Fraction(0)
        return peval(self.S[q][k], x - k) / fact(q - 1)


def trunc_power_scaled(q, k):
    """(q-1)! M_q(k+t) by the truncated-power formula (independent of the recursion)."""
    res = []
    for i in range(k + 1):
        # (-1)^i C(q,i) (t + k - i)^{q-1}
        c = (-1) ** i * binom(q, i)
        s = k - i
        term = [binom(q - 1, e) * s ** (q - 1 - e) for e in range(q)]
        res = padd(res, [c * a for a in term])
    return ptrim(res)


def trunc_power_value(q, x):
    x = Fraction(x)
    s = Fraction(0)
    for i in range(q + 1):
        if x - i > 0:
            s += (-1) ** i * binom(q, i) * (x - i) ** (q - 1)
    return s / fact(q - 1)


def check_K0(spl, qmax):
    ok = True
    for q in range(1, qmax + 1):
        for k in range(q):
            if spl.S[q][k] != trunc_power_scaled(q, k):
                ok = False
    check("K0b pieces of M_q (q<=%d) from the integral recursion equal the truncated-power formula"
          % qmax, ok)
    # support / positivity / partition of unity at sample points
    ok = True
    for q in range(2, qmax + 1):
        for k in range(q):
            v = peval(spl.S[q][k], Fraction(1, 2))
            if not v > 0:
                ok = False
        for x in (Fraction(1, 3), Fraction(5, 7), Fraction(0)):
            tot = sum(spl.value(q, x + k) for k in range(-1, q + 2))
            if tot != 1:
                ok = False
        if spl.value(q, Fraction(-1, 3)) != 0 or spl.value(q, Fraction(q) + Fraction(1, 3)) != 0:
            ok = False
        if spl.value(q, Fraction(7, 3)) != trunc_power_value(q, Fraction(7, 3)):
            ok = False
    check("K0c M_q > 0 at piece midpoints, vanishes off [0,q], partition of unity at sample points", ok)
    # smoothness C^{q-2}
    ok = True
    for q in range(2, qmax + 1):
        for k in range(1, q):
            L = spl.S[q][k - 1]
            R = spl.S[q][k]
            for r in range(q - 1):
                if peval(L, 1) != peval(R, 0):
                    ok = False
                L = pderiv(L)
                R = pderiv(R)
        # at the ends 0 and q as well (zero to order q-2)
        L0 = spl.S[q][0]
        Rq = spl.S[q][q - 1]
        for r in range(q - 1):
            if peval(L0, 0) != 0 or peval(Rq, 1) != 0:
                ok = False
            L0 = pderiv(L0)
            Rq = pderiv(Rq)
    check("K0d M_q in C^{q-2}: adjacent pieces agree to order q-2 at every knot (q<=%d)" % qmax, ok)


# ----------------------------------------------------------------------------------------------
# K2: ECT(mu,b) -- Wronskian pieces and exact positivity
# ----------------------------------------------------------------------------------------------
def wronskian_pieces(spl, mu, b, j):
    """Leading principal minors W_1..W_mu of [d^r/dt^r S_{b+i}(j+t)]_{r,i<mu} (Bareiss over Z[t]).

    Column i is (b+i-1)! M_{b+i}; the scaling is positive, so the signs are those of W_k."""
    A = []
    for r in range(mu):
        row = []
        for i in range(mu):
            p = spl.piece(b + i, j)
            for _ in range(r):
                p = pderiv(p)
            row.append(p)
        A.append(row)
    n = mu
    M = [row[:] for row in A]
    prev = [1]
    minors = []
    for k in range(n):
        piv = M[k][k]
        if not piv:
            raise Reject("zero leading minor W_%d on piece %d of ECT(%d,%d)" % (k + 1, j, mu, b))
        minors.append(piv)
        for i in range(k + 1, n):
            for c in range(k + 1, n):
                M[i][c] = pdiv_exact(psub(pmul(piv, M[i][c]), pmul(M[i][k], M[k][c])), prev)
        prev = piv
    return minors


def wronskian_value_direct(mu_k, b, x, spl):
    """W(M_b..M_{b+k-1})(x) at a non-knot rational x by a Fraction determinant (values from the
    truncated-power derivatives, independent of the Bareiss route)."""
    k = mu_k
    M = []
    for r in range(k):
        row = []
        for i in range(k):
            q = b + i
            # r-th derivative of M_q at x from truncated powers
            s = Fraction(0)
            for t in range(q + 1):
                if x - t > 0 and q - 1 - r >= 0:
                    s += (-1) ** t * binom(q, t) * (fact(q - 1) // fact(q - 1 - r)) * (x - t) ** (q - 1 - r)
            row.append(s / fact(q - 1))
        M.append(row)
    return det_fraction(M)


def positive_on_open_unit(p, maxdepth=10):
    """Prove p(t) > 0 for all t in (0,1) by exact Bernstein coefficients with dyadic subdivision.

    Returns (ok, code, leaves, maxlevel) with code the preorder split code ('1' split, '0' leaf)."""
    code = []
    stats = {"leaves": 0, "maxlevel": 0}

    def rec(poly, depth):
        bc = bernstein_scaled(poly)
        if bc and all(c >= 0 for c in bc) and any(c > 0 for c in bc):
            code.append("0")
            stats["leaves"] += 1
            stats["maxlevel"] = max(stats["maxlevel"], depth)
            return True
        if depth >= maxdepth or not poly:
            return False
        code.append("1")
        left = pcompose_affine(poly, 1, 2, 0)
        right = pcompose_affine(poly, 1, 2, 1)
        if not peval(right, 0) > 0:  # value at the split point, which is interior
            return False
        return rec(left, depth + 1) and rec(right, depth + 1)

    ok = rec(ptrim(p), 0)
    return ok, "".join(code), stats["leaves"], stats["maxlevel"]


def find_negative_point(piece_j, poly):
    """Search an exact rational point of (j, j+1) where the piece poly is < 0 (for controls)."""
    for den in (2, 4, 8, 16, 32, 64, 128, 256):
        for num in range(1, den):
            t = Fraction(num, den)
            v = peval(poly, t)
            if v < 0:
                return piece_j + t, v
    return None, None


def verify_ect(spl, mu, b):
    """Check ECT(mu,b).  Returns (ok, info).  info has per-k data and, on failure, a witness."""
    need(b >= mu + 1, "ECT(%d,%d) undefined (b < mu+1)" % (mu, b))
    per_k = {k: [] for k in range(1, mu + 1)}
    for j in range(b):
        Ws = wronskian_pieces(spl, mu, b, j)
        for k in range(1, mu + 1):
            per_k[k].append(Ws[k - 1])
    ok = True
    info = {"pieces": {}, "witness": None}
    for k in range(1, mu + 1):
        pieces = per_k[k]
        recs = []
        for j, p in enumerate(pieces):
            okp, code, leaves, lvl = positive_on_open_unit(p)
            rec = {"j": j, "degree": len(p) - 1, "ok": okp, "code": code, "leaves": leaves,
                   "mid_sign": sign(peval(p, Fraction(1, 2)))}
            if j >= 1:
                left_val = peval(pieces[j - 1], 1)
                right_val = peval(p, 0)
                rec["knot_equal"] = (left_val == right_val)
                rec["knot_pos"] = right_val > 0
                if not (rec["knot_equal"] and rec["knot_pos"]):
                    okp = False
                    rec["ok"] = False
                    if info["witness"] is None and right_val <= 0:
                        info["witness"] = (k, Fraction(j), Fraction(right_val, 1))
            if not okp:
                ok = False
                if info["witness"] is None:
                    x, v = find_negative_point(j, p)
                    if x is not None:
                        info["witness"] = (k, x, v)
            recs.append(rec)
        info["pieces"][k] = recs
    info["polys"] = per_k
    return ok, info


# ----------------------------------------------------------------------------------------------
# K3: Hermite items (C)
# ----------------------------------------------------------------------------------------------
class HermiteItem:
    """Exact data for H^{(mu,b)}_{n0-1} on D^{(mu,b)}_{n0}, built from the definitions."""

    def __init__(self, spl, mu, b, n0, negate_F_col=None):
        need(b >= mu + 1 and 3 <= n0 <= mu - 1, "bad (C) item (%d,%d,%d)" % (mu, b, n0))
        self.mu, self.b, self.n0 = mu, b, n0
        self.n = mu - 1                 # rows: U_1 = (M_{b+1},...,M_{b+mu-1})
        self.p = n0 - 1                 # fixed derivative columns
        self.N = mu - n0                # variable columns
        self.d = b + mu - 2             # max degree of the U_1 pieces
        self.rows = [b + 1 + i for i in range(self.n)]
        # F: right derivatives (piece [b,b+1] at t=0) and left derivatives (piece [b-1,b] at t=1)
        F = []
        two_sided = True
        for q in self.rows:
            R = spl.piece(q, b)
            L = spl.piece(q, b - 1)
            row = []
            for r in range(self.p):
                vr = peval(R, 0)
                vl = peval(L, 1)
                if vr != vl:
                    two_sided = False
                row.append(vr)
                R = pderiv(R)
                L = pderiv(L)
            F.append(row)
        if negate_F_col is not None:
            for row in F:
                row[negate_F_col] = -row[negate_F_col]
        self.F = F
        self.two_sided = two_sided
        # intervals and Bernstein columns (rows scaled by (q-1)!, column j scaled by d!)
        self.cmax = b + n0 + self.N - 2  # = b + mu - 2
        self.intervals = list(range(b, self.cmax + 1))
        self.cols = {}
        for c in self.intervals:
            per_row = []
            for q in self.rows:
                per_row.append(bernstein_scaled(spl.piece(q, c), self.d) if spl.piece(q, c)
                               else [0] * (self.d + 1))
            colsc = []
            for j in range(self.d + 1):
                v = [per_row[i][j] for i in range(self.n)]
                g = 0
                for x in v:
                    g = gcd(g, x)
                if g > 1:
                    v = [x // g for x in v]
                colsc.append(v)
            self.cols[c] = colsc
        # cells of D
        self.cells = []

        def gen(prefix):
            r = len(prefix) + 1           # 1-based coordinate index
            if r > self.N:
                self.cells.append(tuple(prefix))
                return
            lo = prefix[-1] if prefix else b
            hi = b + n0 + r - 2
            for c in range(lo, hi + 1):
                gen(prefix + [c])
        gen([])

    def rank_F(self):
        A = [[Fraction(x) for x in row] for row in self.F]
        rank = 0
        ncol = self.p
        r0 = 0
        for c in range(ncol):
            piv = None
            for r in range(r0, len(A)):
                if A[r][c] != 0:
                    piv = r
                    break
            if piv is None:
                continue
            A[r0], A[piv] = A[piv], A[r0]
            for r in range(len(A)):
                if r != r0 and A[r][c] != 0:
                    f = A[r][c] / A[r0][c]
                    for k in range(ncol):
                        A[r][k] -= f * A[r0][k]
            r0 += 1
            rank += 1
        return rank

    @staticmethod
    def groups_of(cell):
        gs = []
        for r, c in enumerate(cell):
            if r > 0 and c == cell[r - 1]:
                gs[-1][1] += 1
            else:
                gs.append([c, 1])
        return gs

    def cell_total(self, cell):
        t = 1
        for c, s in self.groups_of(cell):
            t *= binom(self.d + 1, s)
        return t

    def total_minors(self):
        return sum(self.cell_total(c) for c in self.cells)

    # ------------------------------------------------------------------ pure-Python full route
    def census_python(self, cell):
        """Exact signs of all det[F | b_J] for the cell (no projection).  Returns dict of counts."""
        n, p, N, d = self.n, self.p, self.N, self.d
        full = (1 << n) - 1
        # wedge of F: all p x p row-minors of F
        w0 = {}

        def subsets(k, start=0, cur=()):
            if len(cur) == k:
                yield cur
                return
            for i in range(start, n):
                yield from subsets(k, i + 1, cur + (i,))
        for S in subsets(p):
            v = det_int([[self.F[i][c] for c in range(p)] for i in S])
            if v:
                m = 0
                for i in S:
                    m |= 1 << i
                w0[m] = v
        gl = []                           # per position: (interval c, same_group_as_previous)
        for r, c in enumerate(cell):
            gl.append((c, r > 0 and c == cell[r - 1]))
        res = {"total": 0, "zero": 0, "pos": 0, "neg": 0, "first_neg": None}
        # remaining positions in the same group after position r
        rem_in_group = [0] * N
        for r in range(N - 1, -1, -1):
            rem_in_group[r] = (rem_in_group[r + 1] + 1) if (r + 1 < N and gl[r + 1][1]) else 0
        sgn_cache = {}

        def ext(w, v):
            new = {}
            for m, val in w.items():
                for i in range(n):
                    vi = v[i]
                    if vi and not (m >> i) & 1:
                        key = (m, i)
                        s = sgn_cache.get(key)
                        if s is None:
                            above = m >> (i + 1)
                            s = -1 if bin(above).count("1") % 2 else 1
                            sgn_cache[key] = s
                        nm = m | (1 << i)
                        new[nm] = new.get(nm, 0) + s * val * vi
            return {k: x for k, x in new.items() if x}

        def completions(r, jprev):
            # number of ways to fill positions r..N-1
            tot = 1
            rr = r
            if rr < N and gl[rr][1]:
                k = rem_in_group[rr - 1]
                tot *= binom(d - jprev, k)
                rr += k
            while rr < N:
                k = 1 + rem_in_group[rr]
                tot *= binom(d + 1, k)
                rr += k
            return tot

        def rec(r, w, jprev, J):
            c, same = gl[r]
            jlo = jprev + 1 if same else 0
            jhi = d - rem_in_group[r]
            colsc = self.cols[c]
            if r == N - 1:
                # leaf level: w has masks with one row missing
                coef = [0] * n
                for i in range(n):
                    m = full ^ (1 << i)
                    val = w.get(m, 0)
                    if val:
                        above = full >> (i + 1)
                        s = -1 if bin(above).count("1") % 2 else 1
                        coef[i] = s * val
                for j in range(jlo, jhi + 1):
                    v = colsc[j]
                    D = 0
                    for i in range(n):
                        if coef[i] and v[i]:
                            D += coef[i] * v[i]
                    res["total"] += 1
                    if D > 0:
                        res["pos"] += 1
                    elif D < 0:
                        res["neg"] += 1
                        if res["first_neg"] is None:
                            res["first_neg"] = (tuple(J) + (j,), D)
                    else:
                        res["zero"] += 1
                return
            for j in range(jlo, jhi + 1):
                nw = ext(w, colsc[j])
                if not nw:
                    k = completions(r + 1, j)
                    res["total"] += k
                    res["zero"] += k
                    continue
                rec(r + 1, nw, j, J + [j])

        if not w0:
            k = self.cell_total(cell)
            res["total"] += k
            res["zero"] += k
        else:
            rec(0, w0, -1, [])
        return res

    # ------------------------------------------------------------------ projection for the C helper
    def projection(self):
        """Integer L (N x n) with L F = 0, rank N, and sign det[F|V] = sign det(L V) for all V."""
        n, p, N = self.n, self.p, self.N
        P = None
        # pivot rows: first lexicographic p-subset with det F_P != 0
        def subsets(k, start=0, cur=()):
            if len(cur) == k:
                yield cur
                return
            for i in range(start, n):
                yield from subsets(k, i + 1, cur + (i,))
        for S in subsets(p):
            if det_int([[self.F[i][c] for c in range(p)] for i in S]) != 0:
                P = S
                break
        need(P is not None, "F has rank < n0-1")
        Q = [i for i in range(n) if i not in P]
        FP = [[Fraction(self.F[i][c]) for c in range(p)] for i in P]
        dP = det_int([[self.F[i][c] for c in range(p)] for i in P])
        # inverse of FP
        inv = []
        for col in range(p):
            e = [Fraction(1 if k == col else 0) for k in range(p)]
            # solve FP x = e via Cramer (small p)
            x = []
            for k in range(p):
                M = [row[:] for row in FP]
                for r in range(p):
                    M[r][k] = e[r]
                x.append(det_fraction(M) / dP)
            inv.append(x)          # inv[col] is column col of FP^{-1}
        FPinv = [[inv[c][r] for c in range(p)] for r in range(p)]
        L = []
        for qi, qrow in enumerate(Q):
            row = [Fraction(0)] * n
            # -F_q FP^{-1}
            for k in range(p):
                s = Fraction(0)
                for c in range(p):
                    s += self.F[qrow][c] * FPinv[c][k]
                row[P[k]] = -s
            row[qrow] = Fraction(1)
            den = 1
            for x in row:
                den = den * x.denominator // gcd(den, x.denominator)
            row = [int(x * den) for x in row]
            g = 0
            for x in row:
                g = gcd(g, x)
            row = [x // g for x in row]
            L.append(row)
        # L F = 0
        for row in L:
            for c in range(p):
                need(sum(row[i] * self.F[i][c] for i in range(n)) == 0, "L F != 0")
        # kappa: det[F|V] = kappa det(L V); test on V = e_Q and two more integer matrices
        tests = [[[1 if i == Q[k] else 0 for k in range(N)] for i in range(n)]]
        tests.append([[(i * 7 + k * 3 + 1) % 5 - 2 for k in range(N)] for i in range(n)])
        tests.append([[(i * i + 2 * k + 3) % 7 - 3 for k in range(N)] for i in range(n)])
        ratio = None
        for V in tests:
            big = [self.F[i] + V[i] for i in range(n)]
            dfull = det_int(big)
            LV = [[sum(L[a][i] * V[i][k] for i in range(n)) for k in range(N)] for a in range(N)]
            dl = det_int(LV)
            if dl == 0:
                need(dfull == 0, "projection identity fails (det(LV)=0, det[F|V]!=0)")
                continue
            rt = Fraction(dfull, dl)
            need(ratio is None or rt == ratio, "projection ratio not constant")
            ratio = rt
        need(ratio is not None and ratio != 0, "projection ratio undetermined")
        if ratio < 0:
            L[0] = [-x for x in L[0]]
        return L, P, (1 if ratio > 0 else -1)

    def projected_columns(self, L):
        out = {}
        for c in self.intervals:
            lst = []
            for v in self.cols[c]:
                g = [sum(L[a][i] * v[i] for i in range(self.n)) for a in range(self.N)]
                gg = 0
                for x in g:
                    gg = gcd(gg, x)
                if gg > 1:
                    g = [x // gg for x in g]
                lst.append(g)
            out[c] = lst
        return out

    def c_input(self, L, cell_ids):
        cols = self.projected_columns(L)
        lines = ["%d %d %d %d" % (self.N, self.d + 1, len(self.intervals), len(cell_ids))]
        for c in self.intervals:
            lines.append("I %d" % c)
            for v in cols[c]:
                lines.append(" ".join(str(x) for x in v))
        for ci in cell_ids:
            lines.append("C %d %s" % (ci, " ".join(str(x) for x in self.cells[ci])))
        return "\n".join(lines) + "\n"


# ----------------------------------------------------------------------------------------------
# C helper
# ----------------------------------------------------------------------------------------------
class CHelper:
    def __init__(self, workdir):
        self.src = os.path.join(HERE, "census.c")
        self.bin = os.path.join(workdir, "census")
        gcc = shutil.which("gcc") or shutil.which("cc")
        need(gcc is not None, "no C compiler found for census.c")
        cmd = [gcc, "-O2", "-std=c99", "-fno-fast-math", "-ffp-contract=off", "-o", self.bin,
               self.src, "-lgmp"]
        r = subprocess.run(cmd, capture_output=True, text=True)
        need(r.returncode == 0, "census.c failed to compile: " + r.stderr[-500:])

    def start(self, item, L, cell_ids, path):
        inp = item.c_input(L, cell_ids)
        with open(path + ".in", "w") as f:
            f.write(inp)
        fin = open(path + ".in")
        fout = open(path + ".out", "w")
        args = ["nice", "-n", "10", self.bin] + ([] if FILTER_MODE[0] else ["--exact"])
        pr = subprocess.Popen(args, stdin=fin, stdout=fout,
                              stderr=subprocess.PIPE, text=True)
        return (pr, fin, fout, path)

    @staticmethod
    def finish(handle):
        pr, fin, fout, path = handle
        _, err = pr.communicate()
        fin.close()
        fout.close()
        need(pr.returncode == 0, "census helper failed (%s): %s" % (pr.returncode, err[-300:]))
        res = {}
        negs = {}
        with open(path + ".out") as f:
            for line in f:
                fs = line.split()
                if fs and fs[0] == "CELL":
                    v = [int(x) for x in fs[2:]]
                    res[int(fs[1])] = {"total": v[0], "zero": v[1], "pos": v[2], "neg": v[3],
                                       "fallback": v[4], "pruned": v[5]}
                elif fs and fs[0] == "NEG":
                    negs[int(fs[1])] = [int(x) for x in fs[2:]]
        return res, negs


def run_c_jobs(jobs, nproc):
    """jobs: list of (key, item, L, cell_ids, path).  At most nproc concurrent processes."""
    results = {}
    pending = list(jobs)
    running = []
    while pending or running:
        while pending and len(running) < nproc:
            key, item, L, ids, path = pending.pop(0)
            running.append((key, CHELPER.start(item, L, ids, path)))
        key, h = running.pop(0)
        results.setdefault(key, []).append(CHelper.finish(h))
    return results


CHELPER = None
FILTER_MODE = [False]   # False: census.c --exact (pure GMP); True: double filter + GMP fallback


# ----------------------------------------------------------------------------------------------
# independent recomputation ("truth") per target, and comparison with certificates
# ----------------------------------------------------------------------------------------------
def expected_items(m, a0):
    ect = [(mu, a0 + m - mu) for mu in range(2, m + 1)]
    herm = [(mu, a0 + m - mu, n0) for mu in range(4, m + 1) for n0 in range(3, mu)]
    return ect, herm


def sign(x):
    return (x > 0) - (x < 0)


def compare_chain_cert(cert, m, a0, truth):
    """Raise Reject unless the chain certificate matches the corollary and my recomputation."""
    ect_exp, herm_exp = expected_items(m, a0)
    need(cert.get("target") == [m, a0], "target is %r, expected %r" % (cert.get("target"), [m, a0]))
    need(cert.get("pass") is True, "certificate does not claim pass")
    st = [(s["mu"], s["b"]) for s in cert["stages"]]
    need(st == [(mu, a0 + m - mu) for mu in range(m, 0, -1)], "stages differ from b(mu)=a0+m-mu")
    need(all(s["b"] >= s["mu"] + 1 and s.get("b_ge_mu_plus_1") is True for s in cert["stages"]),
         "some stage has b < mu+1")
    ects = [it for it in cert["items"] if it["item"] == "ECT"]
    hs = [it for it in cert["items"] if it["item"] == "C"]
    need(len(ects) + len(hs) == len(cert["items"]), "unknown item kinds")
    need(sorted((it["mu"], it["b"]) for it in ects) == sorted(ect_exp), "ECT item list differs")
    need(len(set((it["mu"], it["b"]) for it in ects)) == len(ects), "duplicate ECT items")
    need(sorted((it["mu"], it["b"], it["n0"]) for it in hs) == sorted(herm_exp),
         "(C) item list differs from Corollary 5.1")
    need(len(set((it["mu"], it["b"], it["n0"]) for it in hs)) == len(hs), "duplicate (C) items")
    nw = 0
    for it in ects:
        mu, b = it["mu"], it["b"]
        need(it["pass"] is True, "ECT(%d,%d) not claimed" % (mu, b))
        tr = truth["ect"][(mu, b)]
        need(tr["ok"], "ECT(%d,%d) fails in my recomputation" % (mu, b))
        need([w["k"] for w in it["wronskians"]] == list(range(1, mu + 1)), "Wronskian indices")
        tot_leaves = 0
        for w in it["wronskians"]:
            k = w["k"]
            nw += 1
            need(w["pass"] is True, "W_%d of ECT(%d,%d) not claimed" % (k, mu, b))
            mine = tr["info"]["pieces"][k]
            need(len(w["pieces"]) == b == len(mine), "piece count of W_%d ECT(%d,%d)" % (k, mu, b))
            wl = 0
            for pc, my in zip(w["pieces"], mine):
                need(pc["j"] == my["j"], "piece index")
                need(pc["degree"] == my["degree"], "degree W_%d piece %d" % (k, pc["j"]))
                need(pc["bernstein_ok"] is True and pc["sturm_ok"] is True, "piece not claimed")
                need(pc["bernstein_code"] == my["code"], "Bernstein code W_%d piece %d" % (k, pc["j"]))
                need(pc["bernstein_leaves"] == my["leaves"], "leaf count")
                need(pc["mid_sign"] == my["mid_sign"], "mid sign")
                if pc["j"] >= 1:
                    need(pc.get("knot_sign") == 1 and my["knot_pos"], "knot sign")
                    need(pc.get("knot_continuous") is True and my["knot_equal"], "knot continuity")
                wl += pc["bernstein_leaves"]
            need(w["leaves"] == wl, "Wronskian leaf total")
            tot_leaves += wl
        need(it["leaves"] == tot_leaves, "ECT item leaf total")
    need(nw == m * (m + 1) // 2 - 1, "number of Wronskians")
    for it in hs:
        key = (it["mu"], it["b"], it["n0"])
        tr = truth["herm"][key]
        need(it["pass"] is True and not it.get("failures"), "(C) item %r not claimed" % (key,))
        need(it["N"] == it["mu"] - it["n0"] and it["d"] == it["b"] + it["mu"] - 2, "N or d")
        need(it["F"] == tr["F"], "F differs from my derivative columns for %r" % (key,))
        need(it["tops"] == tr["cells"], "cells (tops) differ from the cells of D for %r" % (key,))
        need(it["trees"] == [[-1]] * len(tr["cells"]), "a tree is not a single leaf for %r" % (key,))
        st = it["stats"]
        need(st["minors"] == tr["total"], "minor total for %r" % (key,))
        need(st["zero_minors"] == tr["zero"], "zero-minor total for %r" % (key,))
        need(st["leaves"] == len(tr["cells"]) and st["maxlevel"] == 0, "leaf stats for %r" % (key,))
        need(tr["ok"], "my census rejects %r" % (key,))
        # the certificate's projection data (not used by my census)
        G = it["G"]
        need(len(G) == it["N"] and all(len(r) == it["mu"] - 1 for r in G), "G shape")
        for r in G:
            for c in range(it["n0"] - 1):
                need(sum(r[i] * it["F"][i][c] for i in range(len(r))) == 0, "G F != 0")
        for V in tr["testV"]:
            n = it["mu"] - 1
            dfull = det_int([it["F"][i] + V[i] for i in range(n)])
            GV = [[sum(G[a][i] * V[i][k] for i in range(n)) for k in range(it["N"])]
                  for a in range(it["N"])]
            need(sign(dfull) == it["kappa_sign"] * sign(det_int(GV)), "G sign convention")


def compare_census_file(cen, m, a0, truth, keys_required):
    need(cen.get("target") == [m, a0] and cen.get("pass") is True, "census file target/pass")
    seen = set()
    for it in cen["items"]:
        key = (it["mu"], it["b"], it["n0"])
        need(key in truth["herm"], "census item %r not in the corollary list" % (key,))
        seen.add(key)
        tr = truth["herm"][key]
        need(it["N"] == it["mu"] - it["n0"], "N")
        need(it["tops"] == tr["cells"], "census cells for %r" % (key,))
        need(len(it["leaf_results"]) == len(tr["cells"]), "leaf_results length %r" % (key,))
        for lr, cell, mine in zip(it["leaf_results"], tr["cells"], tr["per_cell"]):
            need(lr["top"] == cell, "leaf_results order")
            got = (lr["minors"], lr["zero"], lr["pos"], lr["neg"])
            exp = (mine["total"], mine["zero"], mine["pos"], mine["neg"])
            need(got == exp, "per-cell census differs for %r cell %r: cert %r, mine %r"
                 % (key, cell, got, exp))
            need(lr["pass"] is True and lr["neg"] == 0, "cell not passing in census file")
        need(it["stats"]["minors"] == tr["total"] and it["stats"]["zero_minors"] == tr["zero"]
             and it["stats"]["neg"] == 0, "census stats for %r" % (key,))
    need(seen >= set(keys_required), "census file misses items")


def spot_check_wronskians(spl, mu, b, info):
    """K2b: piece values vs a Fraction determinant from truncated-power derivatives."""
    ok = True
    for k in range(1, mu + 1):
        scale = 1
        for i in range(k):
            scale *= fact(b + i - 1)
        for j in sorted(set([0, b // 2, b - 1])):
            t = Fraction(1, 3)
            v_piece = peval(info["polys"][k][j], t) / scale
            v_direct = wronskian_value_direct(k, b, j + t, spl)
            if v_piece != v_direct:
                ok = False
    return ok


def item_verdict(res_cells):
    neg = sum(r["neg"] for r in res_cells)
    minpos = min(r["pos"] for r in res_cells)
    return neg == 0 and minpos > 0, neg, minpos


def load(name):
    with open(os.path.join(CERTS, name)) as f:
        return json.load(f)


def sha_check(names):
    sums = {}
    with open(os.path.join(CERTS, "..", "SHA256SUMS")) as f:
        for line in f:
            fs = line.split()
            if len(fs) == 2:
                sums[fs[1]] = fs[0]
    ok = True
    for nm in names:
        with open(os.path.join(CERTS, nm), "rb") as f:
            h = hashlib.sha256(f.read()).hexdigest()
        if sums.get("certs/" + nm) != h:
            ok = False
            print("    sha256 mismatch or missing: certs/" + nm)
    return ok


def main(argv):
    global CHELPER
    nproc = 2
    pylimit = 400_000_000
    i = 0
    while i < len(argv):
        if argv[i] == "--jobs":
            nproc = max(1, min(2, int(argv[i + 1])))
            i += 2
        elif argv[i] == "--pylimit":
            pylimit = int(argv[i + 1])
            i += 2
        elif argv[i] == "--filter":
            FILTER_MODE[0] = True
            i += 1
        else:
            raise SystemExit("unknown argument " + argv[i])
    print("verify.py: independent exact verifier, targets %r, C jobs <= %d, Python census limit %d, "
          "census.c mode %s" % (TARGETS, nproc, pylimit, "filter" if FILTER_MODE[0] else "exact"),
          flush=True)
    work = tempfile.mkdtemp(prefix=".census_work_", dir=HERE)   # removed at the end
    try:
        return run(nproc, pylimit, work)
    finally:
        shutil.rmtree(work, ignore_errors=True)


def run(nproc, pylimit, work):
    global CHELPER
    qmax = max(a0 + m - 1 for m, a0 in TARGETS)
    spl = Splines(qmax)
    check_K0(spl, qmax)

    chain_files = {(7, 11): "chain_m7_a11.json", (8, 13): "chain_m8_a13.json",
                   (9, 15): "chain_m9_a15_leafc.json"}
    census_files = {(7, 11): ["leafc_m7_a11_P.json", "leafc_m7_a11_F.json"],
                    (8, 13): ["leafc_m8_a13_P.json", "leafc_m8_a13_F.json"],
                    (9, 15): ["leafc_m9_a15_F.json"]}
    allnames = list(chain_files.values()) + [x for v in census_files.values() for x in v]
    check("K-data sha256 of the certificate files equals ../SHA256SUMS", sha_check(allnames))
    certs = {t: load(chain_files[t]) for t in TARGETS}

    try:
        CHELPER = CHelper(work)
        check("K3d census.c compiled (gcc -O2 -fno-fast-math -ffp-contract=off, GMP)", True)
    except Reject as e:
        check("K3d census.c compiled", False, str(e))
        return finish()

    truth = {}
    # ---------------------------------------------------------------- (A) items
    for (m, a0) in TARGETS:
        ect_exp, herm_exp = expected_items(m, a0)
        T = {"ect": {}, "herm": {}}
        truth[(m, a0)] = T
        check("K1a chain (%d,%d): b(mu)=%d+%d-mu >= mu+1 for mu=1..%d" % (m, a0, a0, m, m),
              all(a0 + m - mu >= mu + 1 for mu in range(1, m + 1)))
        for (mu, b) in ect_exp:
            try:
                ok, info = verify_ect(spl, mu, b)
            except Reject as e:
                ok, info = False, {"witness": str(e), "pieces": {}, "polys": {}}
            sp = ok and spot_check_wronskians(spl, mu, b, info)
            T["ect"][(mu, b)] = {"ok": ok and sp, "info": info}
            nleaves = sum(r["leaves"] for k in info["pieces"] for r in info["pieces"][k])
            check("K2 ECT(%d,%d) [chain (%d,%d)]: W_1..W_%d > 0 on (0,%d)" % (mu, b, m, a0, mu, b),
                  ok and sp, "%d pieces x %d Wronskians, %d Bernstein leaves, spot checks %s%s"
                  % (b, mu, nleaves, "ok" if sp else "FAILED",
                     "" if ok else ", witness %r" % (info["witness"],)))

    # ---------------------------------------------------------------- (C) items: data + C jobs
    items = {}
    jobs = []
    for (m, a0) in TARGETS:
        _, herm_exp = expected_items(m, a0)
        for key in herm_exp:
            h = HermiteItem(spl, *key)
            L, P, ks = h.projection()
            items[(m, a0, key)] = (h, L)
            ids = list(range(len(h.cells)))
            tot = h.total_minors()
            if tot > 5 * 10 ** 9 and nproc > 1:
                parts = [ids[0::2], ids[1::2]]
            else:
                parts = [ids]
            for pi, part in enumerate(parts):
                jobs.append(((m, a0, key), h, L, part,
                             os.path.join(work, "m%d_a%d_%d_%d_%d_p%d" % ((m, a0) + key + (pi,)))))
    # largest first, so the two halves of the top item run in parallel
    jobs.sort(key=lambda j: -sum(j[1].cell_total(j[1].cells[c]) for c in j[3]))
    print("    running census.c on %d jobs (%d processes at most) ..." % (len(jobs), nproc), flush=True)
    try:
        cres = run_c_jobs(jobs, nproc)
    except Reject as e:
        check("K3d census.c ran", False, str(e))
        return finish()

    for (m, a0) in TARGETS:
        _, herm_exp = expected_items(m, a0)
        T = truth[(m, a0)]
        for key in herm_exp:
            h, L = items[(m, a0, key)]
            per = {}
            negs = {}
            for res, ng in cres[(m, a0, key)]:
                per.update(res)
                negs.update(ng)
            cper = [per.get(ci) for ci in range(len(h.cells))]
            okC = all(r is not None for r in cper)
            okC = okC and all(r["total"] == h.cell_total(cell) for r, cell in zip(cper, h.cells))
            engine = "C(projected, %s)" % ("filter+GMP" if FILTER_MODE[0] else "pure GMP")
            final = cper
            agree = None
            if okC and h.total_minors() <= pylimit:
                pper = [h.census_python(cell) for cell in h.cells]
                agree = all((p["total"], p["zero"], p["pos"], p["neg"]) ==
                            (c["total"], c["zero"], c["pos"], c["neg"]) for p, c in zip(pper, cper))
                engine = "Python(full route) + C(projected), agree=%s" % agree
                final = pper
            okv, neg, minpos = item_verdict(final) if okC else (False, -1, -1)
            ok = okC and okv and (agree is not False) and h.two_sided and h.rank_F() == h.p
            nV = h.n
            testV = [[[(i * 7 + k * 3 + 1) % 5 - 2 for k in range(h.N)] for i in range(nV)],
                     [[(i * i + 2 * k + 3) % 7 - 3 for k in range(h.N)] for i in range(nV)]]
            T["herm"][key] = {"ok": ok, "F": h.F, "cells": [list(c) for c in h.cells],
                              "per_cell": final, "total": sum(r["total"] for r in final),
                              "zero": sum(r["zero"] for r in final), "testV": testV}
            check("K3 (C) item H^(%d,%d)_%d [n0=%d, N=%d, chain (%d,%d)] > 0 on D"
                  % (key[0], key[1], key[2] - 1, key[2], h.N, m, a0), ok,
                  "F two-sided=%s rank=%d, %d cells, %d minors, %d zero, %d negative, min positive per "
                  "cell %d, C GMP leaf evaluations %d; %s"
                  % (h.two_sided, h.rank_F(), len(h.cells), T["herm"][key]["total"],
                     T["herm"][key]["zero"], neg, minpos,
                     sum(r["fallback"] for r in cper if r), engine))

    # ---------------------------------------------------------------- certificate comparison
    for (m, a0) in TARGETS:
        try:
            compare_chain_cert(certs[(m, a0)], m, a0, truth[(m, a0)])
            check("K1/K2e/K3a-b,f-g chain certificate %s matches Corollary 5.1 and the recomputation"
                  % chain_files[(m, a0)], True)
        except Reject as e:
            check("K1/K2e/K3 chain certificate %s" % chain_files[(m, a0)], False, str(e))
        for nm in census_files[(m, a0)]:
            try:
                compare_census_file(load(nm), m, a0, truth[(m, a0)], expected_items(m, a0)[1])
                check("K3f census file %s: every per-cell (total, zero, pos, neg) equals mine" % nm,
                      True)
            except Reject as e:
                check("K3f census file %s" % nm, False, str(e))

    # ---------------------------------------------------------------- negative controls
    negative_controls(spl, truth, certs, work)
    return finish()


def chain_holds_ect(spl, m, a0):
    """Recompute all (A) items of a chain; returns (all_ok, first failing item, witness)."""
    for (mu, b) in sorted(expected_items(m, a0)[0], key=lambda x: x[0]):
        ok, info = verify_ect(spl, mu, b)
        if not ok:
            return False, (mu, b), info["witness"]
    return True, None, None


def negative_controls(spl, truth, certs, work):
    # K4a/K4b: known-bad chains must fail, with an exact negative Wronskian value
    for (m, a0) in [(7, 10), (6, 7)]:
        allok, bad, wit = chain_holds_ect(spl, m, a0)
        conf = False
        detail = ""
        if not allok and wit is not None:
            k, x, _ = wit
            mu, b = bad
            v = wronskian_value_direct(k, b, x, spl)
            conf = v < 0
            detail = ("ECT(%d,%d) fails: W_%d(%s) < 0, confirmed by a direct Fraction determinant "
                      "(value -p/q with p of %d digits, q of %d digits)"
                      % (mu, b, k, x, len(str(-v.numerator)), len(str(v.denominator))))
        check("K4%s control chain (%d,%d) is rejected" % ("a" if m == 7 else "b", m, a0),
              (not allok) and conf, detail)

    # K4c: tampered copies of the (7,11) certificate must be rejected
    base = certs[(7, 11)]
    T = truth[(7, 11)]

    def tampered(fn):
        c = json.loads(json.dumps(base))
        fn(c)
        try:
            compare_chain_cert(c, 7, 11, T)
            return False
        except Reject:
            return True
        except (KeyError, TypeError, IndexError, ValueError):
            return True

    def first_C(c, N=None):
        return [it for it in c["items"] if it["item"] == "C" and (N is None or it["N"] == N)][0]

    def t_cell(c):
        it = first_C(c, 4)
        it["tops"].pop(17)
        it["trees"].pop(17)

    def t_F(c):
        first_C(c, 2)["F"][3][1] += 1

    def t_ect(c):
        c["items"] = [it for it in c["items"] if not (it["item"] == "ECT" and it["mu"] == 5)]

    def t_count(c):
        first_C(c, 3)["stats"]["zero_minors"] -= 1

    def t_n0(c):
        it = first_C(c, 1)
        it["n0"] = it["n0"] - 1

    def t_code(c):
        it = [x for x in c["items"] if x["item"] == "ECT" and x["mu"] == 7][0]
        it["wronskians"][6]["pieces"][3]["bernstein_code"] = "100"

    def t_target(c):
        c["target"] = [7, 10]

    tams = [("cell removed", t_cell), ("F entry changed", t_F), ("ECT item removed", t_ect),
            ("zero count changed", t_count), ("n0 changed", t_n0), ("split code changed", t_code),
            ("target changed", t_target)]
    rej = [(nm, tampered(fn)) for nm, fn in tams]
    try:
        compare_chain_cert(json.loads(json.dumps(base)), 7, 11, T)
        untouched = True
    except Reject:
        untouched = False
    check("K4c tampered copies of chain_m7_a11.json rejected (untampered copy accepted)",
          untouched and all(r for _, r in rej), ", ".join("%s:%s" % (nm, "rejected" if r else
                                                                    "ACCEPTED") for nm, r in rej))
    cen = load("leafc_m7_a11_F.json")
    cen["items"][3]["leaf_results"][5]["zero"] += 1
    try:
        compare_census_file(cen, 7, 11, T, expected_items(7, 11)[1])
        r2 = False
    except Reject:
        r2 = True
    check("K4c tampered census file (one per-cell zero count) rejected", r2)

    # K4d: F column negated -> negative minors seen by both census engines
    key = (6, 12, 3)
    h = HermiteItem(spl, *key, negate_F_col=1)
    L, P, ks = h.projection()
    py = [h.census_python(cell) for cell in h.cells]
    okp, negp, _ = item_verdict(py)
    res = run_c_jobs([(("neg",), h, L, list(range(len(h.cells))), os.path.join(work, "negctl"))], 1)
    per = {}
    for r, _ in res[("neg",)]:
        per.update(r)
    okc, negc, _ = item_verdict([per[i] for i in range(len(h.cells))])
    check("K4d census with one F column negated rejects H^(6,12)_2 in Python and in C",
          (not okp) and (not okc) and negp > 0 and negc == negp,
          "negative minors: Python %d, C %d" % (negp, negc))
    # K4e: a single Bernstein column negated (a local defect) must be caught by both engines
    h = HermiteItem(spl, *key)
    h.cols[13] = [list(v) for v in h.cols[13]]
    h.cols[13][7] = [-x for x in h.cols[13][7]]
    L, P, ks = h.projection()
    py = [h.census_python(cell) for cell in h.cells]
    okp, negp, _ = item_verdict(py)
    res = run_c_jobs([(("neg2",), h, L, list(range(len(h.cells))), os.path.join(work, "negctl2"))], 1)
    per = {}
    for r, _ in res[("neg2",)]:
        per.update(r)
    cl = [per[i] for i in range(len(h.cells))]
    okc, negc, _ = item_verdict(cl)
    same = all((p["total"], p["zero"], p["pos"], p["neg"]) == (c["total"], c["zero"], c["pos"], c["neg"])
               for p, c in zip(py, cl))
    check("K4e census with one Bernstein column of H^(6,12)_2 negated (interval [13,14], j=7) is "
          "rejected by both engines, with identical per-cell counts", (not okp) and (not okc) and same
          and negp > 0, "negative minors: Python %d, C %d" % (negp, negc))


T_START = time.time()


def finish():
    print("checks run: %d, failed: %d (wall time %d s)" % (NCHECK[0], len(FAILURES),
                                                           int(time.time() - T_START)))
    if FAILURES:
        print("NOT VERIFIED; failed checks:")
        for f in FAILURES:
            print("  - " + f)
        return 1
    print("VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
