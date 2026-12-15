r"""Exact primitives for order10plus/ (written for this directory; no code imported from elsewhere).

Conventions (../gluing/GLUING.md section 1, ../gluing-ae/GLUING-AE.md):
  M_1 = 1_[0,1),  M_{q+1}(x) = int_{x-1}^{x} M_q  (cardinal B-spline of order q, knots 0..q).
  Truncated-power form:  (q-1)! M_q(x) = sum_{nu=0}^{q} (-1)^nu C(q,nu) (x-nu)_+^{q-1}.
  On the unit piece [j, j+1] (0 <= j <= q-1), with local variable t = x - j,
      piece(q, j)(t) := (q-1)! M_q(j+t) = sum_{nu=0}^{j} (-1)^nu C(q,nu) (t + j - nu)^{q-1}   (an integer polynomial),
  and piece(q, j) = 0 for j < 0 or j >= q.

Two evaluators of M_q that share no code:
  * M_tp(q, x):   truncated powers through piece(q, floor(x)), Fractions;
  * M_cdb(q, x):  Cox-de Boor recursion (q-1) M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1), memoised, Fractions.
  * dM_cdb(q, r, x): r-th derivative from M_q^{(r)}(x) = sum_{nu<=r} (-1)^nu C(r,nu) M_{q-r}(x-nu)
    (valid at every x when q-r >= 2, since M_{q-r} is then continuous).

Everything is exact (python-flint fmpz/fmpq, Python int/Fraction).  No floating point decides anything.
"""
from fractions import Fraction
from functools import lru_cache
from math import comb, factorial
import flint

X = flint.fmpz_poly([0, 1])
ZERO = flint.fmpz_poly([])


# ------------------------------------------------------------------------------------- B-spline pieces
@lru_cache(maxsize=None)
def piece(q, j):
    """(q-1)! * M_q(j + t) as an fmpz_poly in t."""
    if q < 1:
        raise ValueError(q)
    if j < 0 or j >= q:
        return ZERO
    p = ZERO
    for nu in range(j + 1):
        term = comb(q, nu) * (X + (j - nu)) ** (q - 1)
        p = p - term if nu % 2 else p + term
    return p


@lru_cache(maxsize=None)
def dpiece(q, j, r):
    p = piece(q, j)
    for _ in range(r):
        p = p.derivative()
    return p


def peval(p, t):
    """Exact value of an fmpz_poly at a rational t (Horner over Fractions)."""
    t = Fraction(t)
    v = Fraction(0)
    for c in reversed(p.coeffs()):
        v = v * t + int(c)
    return v


def peval_scaled(p, u, w, n):
    """w^n * p(u/w) as a Python int, for deg p <= n (exact; u, w ints, w > 0)."""
    c = [int(a) for a in p.coeffs()]
    if len(c) - 1 > n:
        raise ValueError('degree exceeds n')
    # sum_k c_k u^k w^(n-k)
    v = 0
    uk = 1
    for k, ck in enumerate(c):
        if ck:
            v += ck * uk * w ** (n - k)
        uk *= u
    return v


def M_tp(q, x):
    """M_q(x) by truncated powers (right-continuous at knots, as M_1 = 1_[0,1))."""
    x = Fraction(x)
    if x < 0 or x >= q:
        return Fraction(0)
    j = x.numerator // x.denominator
    return peval(piece(q, j), x - j) / factorial(q - 1)


@lru_cache(maxsize=None)
def M_cdb(q, x):
    """M_q(x) by the Cox-de Boor recursion (independent of piece())."""
    x = Fraction(x)
    if q == 1:
        return Fraction(1) if 0 <= x < 1 else Fraction(0)
    if x <= 0 or x >= q:
        return Fraction(0)
    return (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)


def dM_cdb(q, r, x):
    """r-th derivative of M_q at x from the B-spline derivative formula and Cox-de Boor values.
    Requires q - r >= 2 (then M_{q-r} is continuous and the formula holds at every x)."""
    if q - r < 2:
        raise ValueError('needs q - r >= 2')
    x = Fraction(x)
    s = Fraction(0)
    for nu in range(r + 1):
        v = comb(r, nu) * M_cdb(q - r, x - nu)
        s = s - v if nu % 2 else s + v
    return s


# ------------------------------------------------------------------------------------- determinants
def bareiss_leading_minors(A):
    """Fraction-free Bareiss elimination over Z[t] WITHOUT pivoting.  A: n x n list of fmpz_poly.
    Returns [D_1, ..., D_n], D_k = det of the leading k x k submatrix, or None if a zero pivot occurs
    before the end (the caller then falls back to Laplace).  Every division is checked to be exact."""
    A = [row[:] for row in A]
    n = len(A)
    out = []
    prev = flint.fmpz_poly([1])
    for p in range(n):
        piv = A[p][p]
        out.append(piv)
        if p == n - 1:
            break
        if piv.is_zero():
            return None
        for i in range(p + 1, n):
            aip = A[i][p]
            for j in range(p + 1, n):
                num = piv * A[i][j] - aip * A[p][j]
                qq, rr = divmod(num, prev)
                if not rr.is_zero():
                    raise ArithmeticError('inexact Bareiss division')
                A[i][j] = qq
        prev = piv
    return out


def laplace_det(entry, k):
    """det[entry(r, i)]_{r,i<k} of fmpz_poly entries by Laplace expansion along rows with memo on column
    subsets (used as a fallback and as a cross-check of bareiss_leading_minors)."""
    from itertools import combinations
    dp = {(): flint.fmpz_poly([1])}
    for r in range(k):
        new = {}
        for S in combinations(range(k), r + 1):
            acc = ZERO
            for pidx, col in enumerate(S):
                term = entry(r, col) * dp[S[:pidx] + S[pidx + 1:]]
                acc = acc - term if (r + pidx) % 2 else acc + term
            new[S] = acc
        dp = new
    return dp[tuple(range(k))]


def int_bareiss_det(A):
    """Determinant of a square integer matrix (Python ints) by fraction-free Bareiss with row pivoting."""
    A = [list(r) for r in A]
    n = len(A)
    if n == 0:
        return 1
    sign, prev = 1, 1
    for p in range(n - 1):
        if A[p][p] == 0:
            sw = next((i for i in range(p + 1, n) if A[i][p] != 0), None)
            if sw is None:
                return 0
            A[p], A[sw] = A[sw], A[p]
            sign = -sign
        app = A[p][p]
        for i in range(p + 1, n):
            aip = A[i][p]
            Ai, Ap = A[i], A[p]
            for j in range(p + 1, n):
                v = app * Ai[j] - aip * Ap[j]
                qv, rv = divmod(v, prev)
                if rv:
                    raise ArithmeticError('inexact integer Bareiss division')
                Ai[j] = qv
        prev = app
    return sign * A[n - 1][n - 1]


def frac_gauss_det(rows):
    """Determinant of a square matrix of Fractions by Gaussian elimination over Q (row pivoting)."""
    A = [[Fraction(v) for v in r] for r in rows]
    n = len(A)
    det = Fraction(1)
    for p in range(n):
        piv = next((i for i in range(p, n) if A[i][p] != 0), None)
        if piv is None:
            return Fraction(0)
        if piv != p:
            A[p], A[piv] = A[piv], A[p]
            det = -det
        det *= A[p][p]
        inv = 1 / A[p][p]
        for i in range(p + 1, n):
            f = A[i][p] * inv
            if f:
                Ai, Ap = A[i], A[p]
                for j in range(p + 1, n):
                    Ai[j] -= f * Ap[j]
    return det


def fmpq_det(rows):
    """Determinant of a square matrix of Fractions via flint.fmpq_mat (exact)."""
    n = len(rows)
    if n == 0:
        return Fraction(1)
    vals = []
    for r in rows:
        for v in r:
            v = Fraction(v)
            vals.append(flint.fmpq(v.numerator, v.denominator))
    d = flint.fmpq_mat(n, n, vals).det()
    return Fraction(int(d.p), int(d.q))


# ------------------------------------------------------------------------------------- Bernstein
def scaled_interval_poly(p, n, num, L):
    """Integer polynomial Q(t) = 2^{L n} p((num + t)/2^L) for p in Z[t] of degree <= n: p on the dyadic
    interval [num/2^L, (num+1)/2^L] reparametrised to t in [0,1], times a positive constant."""
    c = [int(a) for a in p.coeffs()]
    if not c:
        return ZERO
    if len(c) - 1 > n:
        raise ValueError('degree exceeds n')
    P = flint.fmpz_poly([a << (L * (n - k)) for k, a in enumerate(c)])      # 2^{Ln} p(s / 2^L)
    return P if num == 0 else P(flint.fmpz_poly([num, 1]))                  # s = num + t


def bernstein_scaled(Q, n):
    """Integer coefficients beta_i = C(n,i) b_i where Q(t) = sum_i b_i C(n,i) t^i (1-t)^(n-i), deg Q <= n.
    sign(beta_i) = sign(b_i).  Route: sum_i beta_i u^i = (1+u)^n Q(u/(1+u)); with u = 1/y this is
    y^{-n} s(y), s(y) := r(y+1), r(y) := y^n Q(1/y)  (coefficient reversal and one Taylor shift)."""
    c = [int(a) for a in Q.coeffs()]
    c = c + [0] * (n + 1 - len(c))
    if len(c) != n + 1:
        raise ValueError('degree exceeds n')
    r = flint.fmpz_poly(c[::-1])
    s = r(flint.fmpz_poly([1, 1]))
    sc = [int(a) for a in s.coeffs()]
    sc = sc + [0] * (n + 1 - len(sc))
    return [sc[n - i] for i in range(n + 1)]


def bernstein_frac(p, n, lo, h):
    """Independent route (Fractions): Bernstein coefficients b_i of p(lo + h t) on [0,1], degree n:
    b_i = sum_{k<=i} C(i,k)/C(n,k) a_k with a_k the Taylor coefficients of p(lo + h t)."""
    c = [Fraction(int(v)) for v in p.coeffs()]
    a = [Fraction(0)] * (n + 1)
    for i, ci in enumerate(c):
        if ci:
            for k in range(i + 1):
                a[k] += ci * comb(i, k) * lo ** (i - k) * h ** k
    return [sum(Fraction(comb(i, k), comb(n, k)) * a[k] for k in range(i + 1)) for i in range(n + 1)]
