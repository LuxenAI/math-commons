r"""Exact primitives for the G-chain certificates (order7plus/).

Conventions (as in ../gluing/GLUING.md):
  M_1 = 1_[0,1),  M_{q+1} = M_q * M_1  (cardinal B-spline of order q, knots 0..q).
  On the unit piece [j, j+1] we use the local variable t = x - j in [0,1] and the integer polynomial
      mt(q, j)(t) := (q-1)! * M_q(j + t) = sum_{nu=0}^{j} (-1)^nu C(q,nu) (t + j - nu)^{q-1}   (0 <= j <= q-1),
  and 0 for j < 0 or j >= q (truncated-power formula, MANUSCRIPT (F1)).

Everything here is exact (python-flint fmpz/fmpq, or Python int / Fraction).  No floating point is used
in any decision.
"""
from fractions import Fraction
from math import comb, factorial
from functools import lru_cache
import flint

X = flint.fmpz_poly([0, 1])
ZERO = flint.fmpz_poly([])


# ----------------------------------------------------------------------------------------- B-splines
@lru_cache(maxsize=None)
def mt(q, j):
    """(q-1)! * M_q(j + t) as an fmpz_poly in t (piece [j, j+1])."""
    if q < 1:
        raise ValueError(q)
    if j < 0 or j >= q:
        return ZERO
    p = ZERO
    for nu in range(0, j + 1):
        p += (-1) ** nu * comb(q, nu) * (X + (j - nu)) ** (q - 1)
    return p


def M_exact(q, x):
    """M_q(x) as a Fraction, x rational (right-continuous convention at knots)."""
    x = Fraction(x)
    if x < 0 or x >= q:
        return Fraction(0)
    j = x.numerator // x.denominator
    t = x - j
    c = mt(q, j).coeffs()
    v = Fraction(0)
    for k in reversed(range(len(c))):
        v = v * t + int(c[k])
    return v / factorial(q - 1)


def M_exact_cdb(q, x):
    """Independent evaluator: Cox-de Boor recursion (q-1)M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1)."""
    return _cdb(q, Fraction(x))


@lru_cache(maxsize=None)
def _cdb(q, x):
    # memoised recursion (the plain recursion makes ~2^q calls)
    if q == 1:
        return Fraction(1) if 0 <= x < 1 else Fraction(0)
    if x < 0 or x >= q:
        return Fraction(0)
    return (x * _cdb(q - 1, x) + (q - x) * _cdb(q - 1, x - 1)) / (q - 1)


def poly_eval(p, t):
    """Evaluate fmpz_poly / fmpq_poly at a Fraction exactly (Horner in Fractions)."""
    c = p.coeffs()
    v = Fraction(0)
    for k in reversed(range(len(c))):
        ck = c[k]
        if isinstance(ck, flint.fmpq):
            ck = Fraction(int(ck.p), int(ck.q))
        else:
            ck = int(ck)
        v = v * t + ck
    return v


def deriv(p, k):
    for _ in range(k):
        p = p.derivative()
    return p


# ----------------------------------------------------------------------------------------- Bernstein
def scaled_leaf_poly(p, n, num, L):
    """Integer polynomial Q(t) = 2^{L n} p((num + t)/2^L), for p in Z[t] of degree <= n."""
    c = [int(a) for a in p.coeffs()]
    if not c:
        return ZERO
    P = flint.fmpz_poly([a << (L * (n - k)) for k, a in enumerate(c)])   # 2^{Ln} p(s/2^L)
    if num == 0:
        return P
    return P(flint.fmpz_poly([num, 1]))


def bern_int(Q, n):
    """Scaled Bernstein coefficients beta_j = C(n,j) b_j (integers) of Q in Z[t], deg Q <= n, on [0,1].
    Q(t) = sum_j b_j C(n,j) t^j (1-t)^{n-j}.  beta_j = [u^j] sum_k a_k u^k (1+u)^{n-k}."""
    c = [int(a) for a in Q.coeffs()]
    if len(c) > n + 1:
        raise ValueError('degree exceeds n')
    c = c + [0] * (n + 1 - len(c))
    r = flint.fmpz_poly(c[::-1])                 # r(y) = y^n Q(1/y)
    s = r(flint.fmpz_poly([1, 1]))               # r(1+y)
    sc = [int(a) for a in s.coeffs()]
    sc = sc + [0] * (n + 1 - len(sc))
    return [sc[n - j] for j in range(n + 1)]


def bern_frac(coeffs_t, n):
    """Independent route: Bernstein coefficients b_j = sum_{k<=j} C(j,k)/C(n,k) a_k (Fractions)."""
    a = [Fraction(x) for x in coeffs_t] + [Fraction(0)] * (n + 1 - len(coeffs_t))
    return [sum(Fraction(comb(j, k), comb(n, k)) * a[k] for k in range(j + 1)) for j in range(n + 1)]


# ----------------------------------------------------------------------------------------- determinants
def poly_det(entry, k):
    """det[entry(r, i)]_{r,i<k} for fmpz_poly entries, by Laplace expansion along rows with memo on
    column subsets (exact)."""
    dp = {(): flint.fmpz_poly([1])}
    from itertools import combinations
    for r in range(k):
        new = {}
        for S in combinations(range(k), r + 1):
            acc = ZERO
            for pidx, col in enumerate(S):
                sub = S[:pidx] + S[pidx + 1:]
                term = entry(r, col) * dp[sub]
                if (r + pidx) % 2:
                    acc -= term
                else:
                    acc += term
            new[S] = acc
        dp = new
    return dp[tuple(range(k))]


def frac_det(rows):
    """Exact determinant of a square matrix of Fractions/ints via flint.fmpq_mat."""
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


# ----------------------------------------------------------------------------------------- Wronskians
@lru_cache(maxsize=None)
def wronsk_piece(b, k, j):
    """prod_i (b+i-1)! * W(M_b, ..., M_{b+k-1})(j + t) as an fmpz_poly in t (piece [j, j+1])."""
    ent = {}

    def entry(r, i):
        key = (r, i)
        if key not in ent:
            ent[key] = deriv(mt(b + i, j), r)
        return ent[key]
    return poly_det(entry, k)


def wronsk_exact(b, k, x):
    """Independent exact value of W(M_b..M_{b+k-1})(x) (unscaled) from derivatives of the pieces of the
    Cox-de Boor-free truncated-power formula evaluated directly in Fractions."""
    x = Fraction(x)
    rows = []
    for r in range(k):
        row = []
        for i in range(k):
            q = b + i
            # r-th derivative of (q-1)!^{-1} sum_nu (-1)^nu C(q,nu) (x-nu)_+^{q-1}
            if q - 1 - r < 0:
                row.append(Fraction(0))
                continue
            s = Fraction(0)
            for nu in range(q + 1):
                y = x - nu
                if y > 0 or (y == 0 and q - 1 - r == 0):
                    s += (-1) ** nu * comb(q, nu) * Fraction(factorial(q - 1), factorial(q - 1 - r)) * y ** (q - 1 - r)
            row.append(s / factorial(q - 1))
        rows.append(row)
    return frac_det(rows)


# ----------------------------------------------------------------------------------------- Sturm
def sturm_distinct_roots_open01(p):
    """Number of distinct real roots of p (fmpz_poly, nonzero) in the open interval (0,1), exactly.
    Endpoint roots are first divided out."""
    p = flint.fmpq_poly(p)
    t = flint.fmpq_poly([0, 1])
    one_minus_t = flint.fmpq_poly([1, -1])
    while p(0) == 0:
        p, r = divmod(p, t)
        assert r == 0
    while p(1) == 0:
        p, r = divmod(p, one_minus_t)
        assert r == 0
    if p.degree() <= 0:
        return 0

    def prim(f):
        # positive rescaling to a primitive integer polynomial (signs at every point unchanged)
        g = f.numer()                     # f = g / den with den > 0
        c = g.content()
        return flint.fmpq_poly(g // c if c > 1 else g)
    seq = [prim(p), prim(p.derivative())]
    while not seq[-1].is_zero() and seq[-1].degree() > 0:
        q, r = divmod(seq[-2], seq[-1])
        if r.is_zero():
            break
        seq.append(prim(-r))

    def changes(x):
        vals = [s(x) for s in seq]
        vals = [v for v in vals if v != 0]
        return sum(1 for a, b in zip(vals, vals[1:]) if (a > 0) != (b > 0))
    return changes(flint.fmpq(0)) - changes(flint.fmpq(1))
