"""Shared primitives for the SPEC.md sanity checks (n = 5 unless stated).

Written for this task; shares no code with the other lanes.

Conventions (as in SPEC.md):
  * permutations are 0-based tuples in lexicographic order (itertools.permutations),
    s[i] is the image of i; P_s has (P_s)[i, s[i]] = 1;
  * z_s(a, b) = prod_i (a_i + b_{s(i)});  d_U(a, b) = det(D_a + U D_b U^*);
  * lambda_s(U) = sgn(s) prod_i U[i, s(i)] conj(det U);  mu_s(U) = Re lambda_s(U);
  * for theta != 0:  m = min_s Re(theta z_s),  p_s = Re(theta z_s) - m,
    N = Re(theta d) - m,  S = sum_s p_s,  Gamma = N / S  (defined when S > 0).
    Gamma < 0 for some theta  <=>  d is outside conv{z_s}.
"""
import itertools
import math
from fractions import Fraction as Fr

import numpy as np


# ------------------------------------------------------------------ permutations and the group
def perms(n):
    return list(itertools.permutations(range(n)))


def sgn(s):
    s = list(s)
    sign = 1
    for i in range(len(s)):
        while s[i] != i:
            j = s[i]
            s[i], s[j] = s[j], s[i]
            sign = -sign
    return sign


def compose(a, b):
    """(a o b)(i) = a[b[i]]."""
    return tuple(a[b[i]] for i in range(len(b)))


def inverse(a):
    r = [0] * len(a)
    for i, x in enumerate(a):
        r[x] = i
    return tuple(r)


def group_maps(n):
    """All maps s -> beta o s o alpha^{-1} and s -> beta o s^{-1} o alpha^{-1}, as index arrays
    (shape (2 n!^2, n!)). Returns (maps, labels) with labels (alpha, beta, eps)."""
    P = perms(n)
    idx = {s: k for k, s in enumerate(P)}
    inv = [inverse(s) for s in P]
    maps, labels = [], []
    for eps in (0, 1):
        for alpha in P:
            ai = inverse(alpha)
            for beta in P:
                row = []
                for k, s in enumerate(P):
                    t = inv[k] if eps else s
                    row.append(idx[compose(beta, compose(t, ai))])
                maps.append(row)
                labels.append((alpha, beta, eps))
    return np.array(maps, dtype=np.int32), labels


# ------------------------------------------------------------------ exact Gaussian rationals
class Q:
    """Gaussian rational re + i im (Fractions)."""
    __slots__ = ("re", "im")

    def __init__(self, re=0, im=0):
        self.re = re if type(re) is Fr else Fr(re)
        self.im = im if type(im) is Fr else Fr(im)

    def __add__(self, o):
        o = q(o)
        return Q(self.re + o.re, self.im + o.im)
    __radd__ = __add__

    def __sub__(self, o):
        o = q(o)
        return Q(self.re - o.re, self.im - o.im)

    def __rsub__(self, o):
        return q(o) - self

    def __neg__(self):
        return Q(-self.re, -self.im)

    def __mul__(self, o):
        o = q(o)
        return Q(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)
    __rmul__ = __mul__

    def __truediv__(self, o):
        o = q(o)
        d = o.re * o.re + o.im * o.im
        return Q((self.re * o.re + self.im * o.im) / d, (self.im * o.re - self.re * o.im) / d)

    def conj(self):
        return Q(self.re, -self.im)

    def abs2(self):
        return self.re * self.re + self.im * self.im

    def iszero(self):
        return self.re == 0 and self.im == 0

    def __eq__(self, o):
        o = q(o)
        return self.re == o.re and self.im == o.im

    def __hash__(self):
        return hash((self.re, self.im))

    def __complex__(self):
        return complex(float(self.re), float(self.im))

    def __repr__(self):
        return f"({self.re})+({self.im})i"


def q(v):
    if isinstance(v, Q):
        return v
    if isinstance(v, complex):
        return Q(Fr(v.real), Fr(v.imag))
    return Q(v)


ZERO, ONE = Q(0), Q(1)


def eye(n):
    return [[ONE if i == j else ZERO for j in range(n)] for i in range(n)]


def matmul(A, B):
    return [[sum((A[i][t] * B[t][j] for t in range(len(B))), ZERO) for j in range(len(B[0]))]
            for i in range(len(A))]


def adj(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def det(A):
    """Exact determinant by elimination with nonzero pivots."""
    n = len(A)
    M = [list(r) for r in A]
    out = ONE
    for c in range(n):
        p = next((r for r in range(c, n) if not M[r][c].iszero()), None)
        if p is None:
            return ZERO
        if p != c:
            M[c], M[p] = M[p], M[c]
            out = -out
        out = out * M[c][c]
        inv = ONE / M[c][c]
        for r in range(c + 1, n):
            if not M[r][c].iszero():
                f = M[r][c] * inv
                M[r] = [M[r][j] - f * M[c][j] for j in range(n)]
    return out


def solve(A, B):
    """A^{-1} B by Gauss-Jordan."""
    n = len(A)
    M = [list(A[i]) + list(B[i]) for i in range(n)]
    w = len(M[0])
    for c in range(n):
        p = next(r for r in range(c, n) if not M[r][c].iszero())
        M[c], M[p] = M[p], M[c]
        inv = ONE / M[c][c]
        M[c] = [x * inv for x in M[c]]
        for r in range(n):
            if r != c and not M[r][c].iszero():
                f = M[r][c]
                M[r] = [M[r][j] - f * M[c][j] for j in range(w)]
    return [row[n:] for row in M]


def cayley_exact(K):
    """U = (I + K)^{-1}(I - K): exactly unitary when K is exactly skew-Hermitian."""
    n = len(K)
    I = eye(n)
    IpK = [[I[i][j] + K[i][j] for j in range(n)] for i in range(n)]
    ImK = [[I[i][j] - K[i][j] for j in range(n)] for i in range(n)]
    return solve(IpK, ImK)


def skew_from_rationals(X):
    """Real rational matrix X -> skew-Hermitian K = (X - X^T)/2 + i (X + X^T)/2."""
    n = len(X)
    h = Fr(1, 2)
    return [[Q(h * (X[i][j] - X[j][i]), h * (X[i][j] + X[j][i])) for j in range(n)] for i in range(n)]


def random_cayley_exact(n, rng, num=3, den=4):
    X = [[Fr(int(rng.integers(-num, num + 1)), int(rng.integers(1, den + 1))) for _ in range(n)]
         for _ in range(n)]
    return cayley_exact(skew_from_rationals(X))


def is_unitary_exact(U):
    n = len(U)
    I = eye(n)
    return matmul(U, adj(U)) == I and matmul(adj(U), U) == I


def z_exact(a, b, P):
    out = []
    for s in P:
        v = ONE
        for i in range(len(a)):
            v = v * (a[i] + b[s[i]])
        out.append(v)
    return out


def lam_exact(U, P):
    cd = det(U).conj()
    out = []
    for s in P:
        v = Q(sgn(s))
        for i in range(len(U)):
            v = v * U[i][s[i]]
        out.append(v * cd)
    return out


def d_exact(a, b, U):
    n = len(a)
    Ub = [[U[i][k] * b[k] for k in range(n)] for i in range(n)]
    B = matmul(Ub, adj(U))
    M = [[(a[i] if i == j else ZERO) + B[i][j] for j in range(n)] for i in range(n)]
    return det(M)


def gap_exact(z, d, theta):
    """Exact (m, p, N, S, T) for direction theta (any nonzero Gaussian rational)."""
    t = q(theta)
    r = [(t * w).re for w in z]
    m = min(r)
    p = [x - m for x in r]
    N = (t * d).re - m
    S = sum(p)
    T = [k for k, x in enumerate(p) if x == 0]
    return m, p, N, S, T


# ------------------------------------------------------------------ floating point
def z_np(a, b, PA):
    """PA: (n!, n) int array of permutations."""
    return np.prod(np.asarray(a)[None, :] + np.asarray(b)[PA], axis=1)


def lam_np(U, PA, SG):
    U = np.asarray(U, complex)
    n = U.shape[0]
    prod = np.prod(U[np.arange(n)[None, :], PA], axis=1)
    return SG * prod * np.conj(np.linalg.det(U))


def d_np(a, b, U):
    U = np.asarray(U, complex)
    return np.linalg.det(np.diag(a) + U @ np.diag(b) @ U.conj().T)


def haar_qr(n, rng, phase_fix=True):
    """Haar unitary by QR of a complex Ginibre matrix (Mezzadri's phase fix if requested).
    Without the fix, Q = (Haar) x (diagonal unitary); mu(U) is the same either way."""
    Z = (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))) / math.sqrt(2)
    Qm, R = np.linalg.qr(Z)
    if phase_fix:
        Qm = Qm * (np.diag(R) / np.abs(np.diag(R)))[None, :]
    return Qm


def hull_ccw(pts, tol=0.0):
    """Monotone chain on a list of (x, y) tuples (floats or mpf); counterclockwise, no collinear points."""
    P = sorted(set(pts))
    if len(P) <= 2:
        return P

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in P:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= tol:
            lo.pop()
        lo.append(p)
    for p in reversed(P):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= tol:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def gamma_theta(z, d, theta):
    """Float Gamma(theta) and contact set at relative tolerance 1e-12."""
    r = np.real(theta * z)
    m = r.min()
    p = r - m
    S = p.sum()
    N = np.real(theta * d) - m
    scale = max(np.abs(r).max(), 1e-300)
    T = np.nonzero(p <= 1e-12 * scale)[0]
    return N / S, N, S, T


def gamma_min_edges(z, d):
    """min over theta of Gamma = min over hull edges (SPEC.md, Lemma M). Returns (value, theta, edge)."""
    pts = [(float(w.real), float(w.imag)) for w in z]
    H = hull_ccw(pts)
    best = None
    for k in range(len(H)):
        u, v = H[k], H[(k + 1) % len(H)]
        e = complex(v[0] - u[0], v[1] - u[1])
        theta = -1j * np.conj(e)          # Re(theta w) = <inward normal, w> for a ccw hull
        theta /= abs(theta)
        g = gamma_theta(z, d, theta)[0]
        if best is None or g < best[0]:
            best = (g, theta, (u, v))
    return best
