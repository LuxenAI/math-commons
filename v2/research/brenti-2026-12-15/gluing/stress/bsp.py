"""Exact cardinal B-spline toolkit for the Theorem G stress test (written from scratch).

Conventions (match PROOF-DRAFT.md section 1):
  M_1 = indicator of [0,1); M_{q+1} = M_q * M_1; knots 0..q; integral 1.
  K_{m,a}(s) = det[ M_{a+i}(s_l) ]_{i,l=0..m-1}  (rows = orders a..a+m-1, columns = points, s increasing).
  W(f_0..f_{k-1}) = det[ f_i^{(r)} ]_{r,i}  (Wronskian, rows = derivative order).
All arithmetic is exact (Python ints / fractions.Fraction / python-flint fmpq, fmpq_poly).
"""
from fractions import Fraction as F
from math import comb, factorial
import functools
import flint

Qp = flint.fmpq_poly
T = Qp([0, 1])


def fq(x):
    x = F(x)
    return flint.fmpq(x.numerator, x.denominator)


def tofrac(v):
    return F(int(v.p), int(v.q))


# ---------------------------------------------------------------- point evaluation
def Mval(q, x, d=0):
    """d-th derivative of M_q at the rational x (truncated-power formula, integer arithmetic).
    For d <= q-2 this is the (continuous) derivative everywhere.  For d = q-1 the value is the
    right-continuous one (only used at non-knots)."""
    x = F(x)
    deg = q - 1 - d
    if deg < 0:
        return F(0)
    if x <= 0 or x >= q:
        if deg == 0 and x == 0:
            return F(1)  # right limit of the piecewise-constant top derivative at 0
        return F(0)
    p, r = x.numerator, x.denominator
    s = 0
    for i in range(q + 1):
        if i * r < p or (deg == 0 and i * r == p):
            s += (-1) ** i * comb(q, i) * (p - i * r) ** deg
    return F(s, r ** deg * factorial(deg))


@functools.lru_cache(maxsize=None)
def _cdb(q, x):
    # Cox-de Boor recurrence (independent second evaluator), x a Fraction
    if q == 1:
        return F(1) if 0 <= x < 1 else F(0)
    return (x * _cdb(q - 1, x) + (q - x) * _cdb(q - 1, x - 1)) / (q - 1)


def Mval_cdb(q, x):
    return _cdb(q, F(x))


# ---------------------------------------------------------------- piecewise polynomials
@functools.lru_cache(maxsize=None)
def piece(q, j, d=0):
    """fmpq_poly P(t) with M_q^{(d)}(j+t) = P(t) for t in (0,1) (local variable t)."""
    deg = q - 1 - d
    if j < 0 or j >= q or deg < 0:
        return Qp([])
    p = Qp([])
    for i in range(j + 1):
        p += (-1) ** i * comb(q, i) * (T + (j - i)) ** deg
    return p / factorial(deg)


@functools.lru_cache(maxsize=None)
def piece_x(q, j, d=0):
    """Same piece but in the global variable x (P(x) = M_q^{(d)}(x) on (j, j+1))."""
    return piece(q, j, d)(T - j)


# ---------------------------------------------------------------- determinants
def det_frac(A):
    """Exact determinant of a square matrix of Fractions (Gaussian elimination, Fraction only)."""
    A = [[F(v) for v in row] for row in A]
    n = len(A)
    sign = 1
    det = F(1)
    for k in range(n):
        piv = None
        for r in range(k, n):
            if A[r][k] != 0:
                piv = r
                break
        if piv is None:
            return F(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        det *= A[k][k]
        for r in range(k + 1, n):
            if A[r][k] != 0:
                f = A[r][k] / A[k][k]
                for c in range(k, n):
                    A[r][c] -= f * A[k][c]
    return sign * det


def det_flint(A):
    n = len(A)
    return tofrac(flint.fmpq_mat(n, n, [fq(v) for row in A for v in row]).det())


def polydet(Mat):
    """Bareiss fraction-free determinant over Q[t] (exact divisions checked)."""
    n = len(Mat)
    A = [list(r) for r in Mat]
    sign = 1
    prev = Qp([1])
    for k in range(n - 1):
        if A[k][k].is_zero():
            for r in range(k + 1, n):
                if not A[r][k].is_zero():
                    A[k], A[r] = A[r], A[k]
                    sign = -sign
                    break
            else:
                return Qp([])
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = A[k][k] * A[i][j] - A[i][k] * A[k][j]
                qq, rr = divmod(num, prev)
                assert rr.is_zero(), "Bareiss division not exact"
                A[i][j] = qq
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


# ---------------------------------------------------------------- kernel objects
def Kmat(m, a, s):
    return [[Mval(a + i, sl) for sl in s] for i in range(m)]


def K(m, a, s, evaluator="flint"):
    A = Kmat(m, a, s)
    return det_flint(A) if evaluator == "flint" else det_frac(A)


def K_cdb(m, a, s):
    return det_frac([[Mval_cdb(a + i, sl) for sl in s] for i in range(m)])


def K1(m, a, pts):
    """U_1-system kernel: det[M_{a+1+i}(pts_l)], i < m-1 (= K_{m-1,a+1})."""
    return K(m - 1, a + 1, pts)


@functools.lru_cache(maxsize=None)
def wronsk_piece(k, b, j):
    """W(M_b..M_{b+k-1}) on (j, j+1), as fmpq_poly in local t."""
    Mat = [[piece(b + i, j, r) for i in range(k)] for r in range(k)]
    return polydet(Mat)


def wronsk_val(k, b, x):
    return det_frac([[Mval(b + i, x, r) for i in range(k)] for r in range(k)])


def hermite(m, a, n0, xs):
    """H_{n0-1}(x) = det[U_1(a), U_1'(a), ..., U_1^{(n0-2)}(a), U_1(x_1), ..., U_1(x_N)],
    U_1 = (M_{a+1}, ..., M_{a+m-1}); N = m - n0 = len(xs)."""
    assert len(xs) == m - n0
    cols = [[Mval(a + 1 + i, a, d) for i in range(m - 1)] for d in range(n0 - 1)]
    cols += [[Mval(a + 1 + i, x) for i in range(m - 1)] for x in xs]
    A = [[cols[c][i] for c in range(m - 1)] for i in range(m - 1)]
    return det_flint(A)


# ---------------------------------------------------------------- 1-D sign analysis
def sturm_count_open01(p):
    """Number of distinct real roots of p in the open interval (0,1). p must be nonzero."""
    assert not p.is_zero()
    # strip roots at the endpoints
    while p(flint.fmpq(0)) == 0:
        p = divmod(p, T)[0]
    one = T - 1
    while p(flint.fmpq(1)) == 0:
        p = divmod(p, one)[0]
    if p.degree() <= 0:
        return 0
    g = p.gcd(p.derivative())
    if g.degree() > 0:
        p = divmod(p, g)[0]
    seq = [p, p.derivative()]
    while not seq[-1].is_zero() and seq[-1].degree() > 0:
        r = divmod(seq[-2], seq[-1])[1]
        if r.is_zero():
            break
        seq.append(-r)

    def var(x):
        vals = [s(x) for s in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for u, v in zip(vals, vals[1:]) if (u > 0) != (v > 0))

    return var(flint.fmpq(0)) - var(flint.fmpq(1))


def bernstein_coeffs(p):
    """Bernstein coefficients of p on [0,1] (degree = deg p)."""
    n = max(p.degree(), 0)
    c = [p.coeffs()[i] if i < len(p.coeffs()) else flint.fmpq(0) for i in range(n + 1)]
    return [sum((flint.fmpq(comb(k, i), comb(n, i)) * c[i] for i in range(k + 1)), flint.fmpq(0))
            for k in range(n + 1)]


def bernstein_positive_open01(p, maxdepth=30):
    """Try to certify p > 0 on (0,1) by Bernstein coefficients >= 0 (not all 0) with
    de Casteljau-style subdivision (implemented by re-parametrisation). Returns (ok, leaves)."""
    stack = [(p, flint.fmpq(0), flint.fmpq(1), 0)]
    leaves = 0
    while stack:
        q, lo, hi, dep = stack.pop()
        b = bernstein_coeffs(q)
        if all(v >= 0 for v in b) and any(v > 0 for v in b):
            leaves += 1
            continue
        if dep >= maxdepth or any(v < 0 for v in b) and (b[0] < 0 or b[-1] < 0):
            return False, leaves
        half = flint.fmpq(1, 2)
        ql = q(T * half)
        qr = q(T * half + half)
        mid = (lo + hi) / 2
        if q(half) <= 0:
            return False, leaves
        stack.append((ql, lo, mid, dep + 1))
        stack.append((qr, mid, hi, dep + 1))
    return True, leaves


def sign_scan(p, n=64):
    """Exact values of p at t = k/n, k = 1..n-1; returns min value and argmin t."""
    best = None
    for k in range(1, n):
        t = flint.fmpq(k, n)
        v = p(t)
        if best is None or v < best[0]:
            best = (v, t)
    return best


def negative_point(p, n=64, depth=12):
    """Find a rational t in (0,1) with p(t) < 0 if one is found by grid + refinement."""
    for nn in (n, 4 * n, 16 * n, 64 * n):
        v, t = sign_scan(p, nn)
        if v < 0:
            return t, v
    return None
