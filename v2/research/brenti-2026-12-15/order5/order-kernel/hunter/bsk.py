"""Core routines for the order kernel K_{m,a}(s) = det[M_{a+i}(s_l)]_{i,l<m}.

M_q = cardinal B-spline of order q with knots 0..q (M_1 = indicator of [0,1)).
Local pieces: L[q][j](u) = M_q(j+u), u in [0,1), stored as power-basis coefficient
lists (lowest degree first).  Exact pieces use fractions.Fraction.
"""
from fractions import Fraction
from functools import lru_cache
import itertools, math
import numpy as np

QMAX = 24


def _integrate(c):
    # antiderivative coefficients with zero constant term
    return [Fraction(0)] + [ci / (k + 1) for k, ci in enumerate(c)]


def _evalpoly(c, u):
    r = 0
    for ci in reversed(c):
        r = r * u + ci
    return r


@lru_cache(maxsize=None)
def pieces_exact(q):
    """tuple of q tuples of Fractions: L[q][j] for j=0..q-1"""
    if q == 1:
        return ((Fraction(1),),)
    prev = pieces_exact(q - 1)
    out = []
    for j in range(q):
        # int_u^1 L_{q-1,j-1}(v) dv + int_0^u L_{q-1,j}(v) dv
        res = [Fraction(0)] * (q)  # degree q-1
        if j - 1 >= 0:
            A = _integrate(list(prev[j - 1]))
            tot = sum(A)  # A(1)
            res[0] += tot
            for k, ak in enumerate(A):
                res[k] -= ak
        if j <= q - 2:
            B = _integrate(list(prev[j]))
            for k, bk in enumerate(B):
                res[k] += bk
        # trim to length q
        res = res[:q]
        out.append(tuple(res))
    return tuple(out)


def M_exact(q, x):
    x = Fraction(x)
    if x < 0 or x >= q:
        return Fraction(0)
    j = int(math.floor(x))
    return _evalpoly(pieces_exact(q)[j], x - j)


def K_exact(m, a, s):
    """exact determinant det[M_{a+i}(s_l)] for rational s (list)."""
    A = [[M_exact(a + i, sl) for sl in s] for i in range(m)]
    return det_fraction(A)


def det_fraction(A):
    A = [row[:] for row in A]
    n = len(A)
    det = Fraction(1)
    for c in range(n):
        p = None
        for r in range(c, n):
            if A[r][c] != 0:
                p = r
                break
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            det = -det
        piv = A[c][c]
        det *= piv
        for r in range(c + 1, n):
            if A[r][c] != 0:
                f = A[r][c] / piv
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return det


# ---------------- float machinery ----------------
@lru_cache(maxsize=None)
def pieces_float(q):
    return [np.array([float(c) for c in p]) for p in pieces_exact(q)]


def M_float(q, x):
    """Cox-de Boor style, vectorised, accurate (positive terms)."""
    x = np.asarray(x, dtype=float)
    # table T[r][j] = M_r(x-j)
    T = [None] * (q + 1)
    T1 = [((x - j >= 0) & (x - j < 1)).astype(float) for j in range(q + 1)]
    T[1] = T1
    for r in range(2, q + 1):
        prevr = T[r - 1]
        cur = []
        for j in range(q + 1 - r + 1):
            y = x - j
            nxt = prevr[j + 1] if j + 1 < len(prevr) else 0.0
            cur.append((y * prevr[j] + (r - y) * nxt) / (r - 1))
        T[r] = cur
    return T[q][0]


def K_float(m, a, s):
    s = np.asarray(s, dtype=float)
    A = np.stack([M_float(a + i, s) for i in range(m)], axis=-2)
    return np.linalg.det(A)


def hpolys(U, D):
    """U: array (N, r) of points; returns H with H[t][d] = h_d(U[:, :t+1]) for t<r, d<=D,
    shape (r, D+1, N)."""
    N, r = U.shape
    H = np.zeros((r, D + 1, N))
    # t = 0: h_d(u1) = u1^d
    H[0, 0] = 1.0
    for d in range(1, D + 1):
        H[0, d] = H[0, d - 1] * U[:, 0]
    for t in range(1, r):
        H[t, 0] = 1.0
        for d in range(1, D + 1):
            H[t, d] = H[t - 1, d] + U[:, t] * H[t, d - 1]
    return H


def Q_matrix(m, a, cells, U, return_floor=False):
    """cells: tuple of nondecreasing ints of length m (one cell per point);
    U: array (N, m) of fractional parts in [0,1].  Returns (N, m, m) matrix of
    divided differences: within each group of equal cells, column t holds the
    divided difference over the first t+1 points of that group.
    Each column is evaluated in the power basis about the nearer cell end
    (u=0 or u=1) of the points it uses, to limit cancellation.
    If return_floor, also return (N, m) rounding-noise scale for each column."""
    from math import comb
    N = U.shape[0]
    A = np.zeros((N, m, m))
    FL = np.zeros((N, m))
    groups = []
    l = 0
    while l < m:
        l2 = l
        while l2 + 1 < m and cells[l2 + 1] == cells[l]:
            l2 += 1
        groups.append((cells[l], l, l2 + 1))
        l = l2 + 1
    Dmax = a + m - 2
    for (c, l0, l1) in groups:
        r = l1 - l0
        Ug = U[:, l0:l1]
        Hl = hpolys(Ug, Dmax)
        Hr = hpolys(1.0 - Ug, Dmax)
        for t in range(r):
            right = Ug[:, :t + 1].mean(axis=1) > 0.5
            fl2 = 0.0
            for i in range(m):
                q = a + i
                if c >= q:
                    continue
                cl = pieces_float(q)[c]          # in u
                cr = pieces_float(q)[q - 1 - c]  # in w = 1-u (symmetry M_q(x)=M_q(q-x))
                vl = np.zeros(N)
                vr = np.zeros(N)
                for k in range(t, len(cl)):
                    vl += cl[k] * Hl[t, k - t]
                    vr += cr[k] * Hr[t, k - t]
                if t % 2:
                    vr = -vr
                A[:, i, l0 + t] = np.where(right, vr, vl)
                sc = sum(abs(cl[k]) * comb(k, t) for k in range(t, len(cl)))
                sc = max(sc, sum(abs(cr[k]) * comb(k, t) for k in range(t, len(cr))))
                fl2 += sc * sc
            FL[:, l0 + t] = np.sqrt(fl2)
    if return_floor:
        return A, FL
    return A


def Q_normalised(m, a, cells, U, floor_factor=1e-9):
    A, FL = Q_matrix(m, a, cells, U, return_floor=True)
    norms = np.linalg.norm(A, axis=1)  # (N, m) column norms
    d = np.linalg.det(A)
    pn = np.prod(np.maximum(norms, floor_factor * FL), axis=1)
    with np.errstate(divide='ignore', invalid='ignore'):
        out = np.where(pn > 0, d / pn, 0.0)
    return out, d


def patterns(m, a):
    """all nondecreasing cell sequences c_0<=..<=c_{m-1} with c_l <= a+l-1
    (otherwise K == 0 identically)."""
    res = []

    def rec(prefix, lo):
        l = len(prefix)
        if l == m:
            res.append(tuple(prefix))
            return
        for c in range(lo, a + l):
            prefix.append(c)
            rec(prefix, c)
            prefix.pop()
    rec([], 0)
    return res


# exact divided-difference matrix (Fractions), for confirming Q sign at rational u
def Q_exact(m, a, cells, u):
    u = [Fraction(x) for x in u]
    groups = []
    l = 0
    while l < m:
        l2 = l
        while l2 + 1 < m and cells[l2 + 1] == cells[l]:
            l2 += 1
        groups.append((cells[l], l, l2 + 1))
        l = l2 + 1
    A = [[Fraction(0)] * m for _ in range(m)]
    for (c, l0, l1) in groups:
        pts = u[l0:l1]
        for i in range(m):
            q = a + i
            if c >= q:
                continue
            co = pieces_exact(q)[c]
            for t in range(l1 - l0):
                # h_d of first t+1 pts
                sub = pts[:t + 1]
                val = Fraction(0)
                for k in range(t, len(co)):
                    val += co[k] * h_exact(sub, k - t)
                A[i][l0 + t] = val
    return det_fraction(A), A


def h_exact(pts, d):
    # complete homogeneous symmetric polynomial
    H = [Fraction(1)] + [Fraction(0)] * d
    for x in pts:
        for k in range(1, d + 1):
            H[k] = H[k] + x * H[k - 1]
    return H[d]
