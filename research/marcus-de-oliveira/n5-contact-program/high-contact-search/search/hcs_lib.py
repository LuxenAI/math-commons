"""Core library of the n = 5 high-contact search (SPEC.md, sections 1-2 and 5).

Conventions (SPEC.md 1.1): permutations are 0-based tuples in lexicographic order, s[i] is the
image of i, z_s = prod_i (a_i + b_s(i)), d = det(D_a + U D_b U^*) = sum_s mu_s(U) z_s with
mu_s = Re(sgn s prod_i U[i, s(i)] conj det U).  For a unit theta: r_s = Re(theta z_s), m = min r,
p = r - m, N = Re(theta d) - m = <mu, p>, S = <1, p>, Gamma = N / S.  Gamma* = min over theta
= min over counterclockwise hull-edge normals theta_e = -i conj(e) (Lemma M).

Search variables (SPEC.md 2.2): theta is absorbed (= 1) by the complex scaling symmetry, so the
supporting line is vertical, {Re w = m}.  v = (Re a, Im a, Re b, Im b, m [, X]) where X is the real
5x5 Cayley parameter of U = U0 (I + K)^{-1} (I - K), K = (X - X^T)/2 + i (X + X^T)/2.
The nonlinear program solved by SLSQP is

    minimize  Gamma(v) = (sum_s mu_s Re z_s - m) / (sum_s Re z_s - 120 m)
    s.t.      Re z_s - m >= 0                    (120 support inequalities; '=' on a stratum T)
              sum a - sum b = 0, |a|^2 + |b|^2 = 10      (translation and scale gauge)
              optional guards: chordal separations >= delta, hull-shape ratio >= kappa,
              all squared minors of U <= 1 - delta_U (distance from block-reducible U).

Every reported value is re-evaluated from (U, a, b) alone by the hull-edge formula (gamma_star),
independently of the NLP variable m.  Float values only guide the search (SPEC.md 4.2, 5).
"""
import itertools
import json
import math
import os
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import linprog, minimize, linear_sum_assignment

HERE = Path(__file__).resolve().parent
n = 5
P = list(itertools.permutations(range(n)))
NP = len(P)
PA = np.array(P, dtype=np.int64)
IDX = {s: k for k, s in enumerate(P)}
ROWS = np.arange(NP)[:, None]
COLS = np.arange(n)[None, :]
PINV = np.argsort(PA, axis=1)          # PINV[s, j] = s^{-1}(j)


def _sgn(s):
    s = list(s)
    out = 1
    for i in range(len(s)):
        while s[i] != i:
            j = s[i]
            s[i], s[j] = s[j], s[i]
            out = -out
    return out


SG = np.array([_sgn(s) for s in P], float)

# ------------------------------------------------------------------ minor coordinates and L
PAIRS = [(K, J) for k in (1, 2) for K in itertools.combinations(range(n), k)
         for J in itertools.combinations(range(n), k)]
VMIN = np.array([[1 if tuple(sorted(s[i] for i in K)) == J else 0 for (K, J) in PAIRS] for s in P],
                dtype=np.int64)                      # 120 x 125: v_s (squared-minor incidence)
VH = np.hstack([VMIN, np.ones((NP, 1), dtype=np.int64)])   # columns span L (dim 42)
NKJ = VMIN.T.astype(float)                           # squared minors m_KJ(U) = NKJ @ mu(U)
_u, _sv, _ = np.linalg.svd(VH.astype(float), full_matrices=False)
RANK_L = int(np.sum(_sv > 1e-9 * _sv[0]))
BL = _u[:, :RANK_L]                                  # orthonormal basis of L (120 x 42)


def prefix_suffix(F):
    """F (N, k) -> (prod over columns (N,), prod over all columns but i (N, k))."""
    N_, k = F.shape
    pre = np.ones((N_, k + 1), F.dtype)
    suf = np.ones((N_, k + 1), F.dtype)
    for i in range(k):
        pre[:, i + 1] = pre[:, i] * F[:, i]
    for i in range(k - 1, -1, -1):
        suf[:, i] = suf[:, i + 1] * F[:, i]
    return pre[:, k], pre[:, :k] * suf[:, 1:]


# ------------------------------------------------------------------ products, weights, determinant
def z_all(a, b):
    return np.prod(np.asarray(a)[None, :] + np.asarray(b)[PA], axis=1)


def z_and_jac(a, b):
    """z (120,), dz/da (120, 5), dz/db (120, 5) (holomorphic derivatives)."""
    F = a[None, :] + b[PA]
    z, Q = prefix_suffix(F)
    return z, Q, Q[ROWS, PINV]


def lam(U):
    U = np.asarray(U, complex)
    return SG * np.prod(U[COLS, PA], axis=1) * np.conj(np.linalg.det(U))


def mu(U):
    return lam(U).real


def d_det(a, b, U):
    U = np.asarray(U, complex)
    return np.linalg.det(np.diag(a) + U @ np.diag(b) @ U.conj().T)


def skew(X):
    return 0.5 * (X - X.T) + 0.5j * (X + X.T)


def cayley(X):
    K = skew(X)
    I = np.eye(n)
    A = np.linalg.inv(I + K)
    return A @ (I - K), K, A


DK = np.zeros((n * n, n, n), complex)
for _p in range(n):
    for _q in range(n):
        _E = np.zeros((n, n))
        _E[_p, _q] = 1.0
        DK[_p * n + _q] = skew(_E)


def mu_jac(U0, X):
    """U = U0 C(X), mu(U) and d mu / d X (120 x 25)."""
    C, K, A = cayley(X)
    U = U0 @ C
    E = U[COLS, PA]
    prod, R = prefix_suffix(E)
    cdet = np.conj(np.linalg.det(U))
    lm = SG * prod * cdet
    W = (SG * cdet)[:, None] * R
    IC = np.eye(n) + C
    dC = -np.einsum('ij,rjk,kl->ril', A, DK, IC)
    dU = np.einsum('ij,rjk->rik', U0, dC)
    G = dU[:, COLS, PA]                                  # (25, 120, 5)
    tr = np.einsum('ij,rij->r', U.conj(), dU)
    dlam = np.einsum('sk,rsk->rs', W, G) + lm[None, :] * np.conj(tr)[:, None]
    return U, lm.real, dlam.real.T


def haar_qr(rng, phase_fix=True):
    """Haar unitary: Q of the QR decomposition of a complex Ginibre matrix, Q diag(R_ii/|R_ii|)."""
    Z = (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))) / math.sqrt(2)
    Qm, R = np.linalg.qr(Z)
    if phase_fix:
        Qm = Qm * (np.diag(R) / np.abs(np.diag(R)))[None, :]
    return Qm


def cayley_param(U):
    """(w, X) with w U = C(X) exactly in real arithmetic up to rounding; w from the 64th roots of
    unity maximizing min_k |w eig_k + 1|.  mu and d do not see w."""
    ev = np.linalg.eigvals(U)
    grid = np.exp(2j * np.pi * np.arange(64) / 64)
    w = max(grid, key=lambda p: np.min(np.abs(p * ev + 1)))
    W = w * U
    I = np.eye(n)
    K = np.linalg.solve(I + W, I - W)
    K = (K - K.conj().T) / 2
    return w, K.real + K.imag


def polar_unitary(M):
    u, _, vh = np.linalg.svd(M)
    return u @ vh


# ------------------------------------------------------------------ hull, Gamma*, toolkit margin
def hull_ccw_idx(x, y):
    """Monotone chain on float points; returns indices of the ccw hull (no collinear points);
    duplicate points are merged (first index kept)."""
    order = np.lexsort((y, x))
    pts = []
    last = None
    for k in order:
        pt = (x[k], y[k])
        if pt != last:
            pts.append((pt[0], pt[1], int(k)))
            last = pt
    if len(pts) <= 2:
        return [p[2] for p in pts]

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return [p[2] for p in lo[:-1] + up[:-1]]


def gamma_theta(z, d, theta):
    r = np.real(theta * z)
    m = r.min()
    p = r - m
    S = p.sum()
    N = np.real(theta * d) - m
    return (N / S if S > 0 else np.nan), N, S, p


def gamma_star(z, d):
    """Gamma* = min over hull-edge normals of Gamma(theta).  For every candidate theta the value uses
    m = min over all 120 products, so each candidate is a valid Gamma(theta) even if the float hull
    is imperfect.  Returns dict with value, theta, edge (s, t), N, S, p."""
    H = hull_ccw_idx(z.real, z.imag)
    best = None
    k = len(H)
    if k < 2:
        return dict(value=np.nan, theta=1.0, edge=None, N=0.0, S=0.0, p=np.zeros(NP), hull=H)
    for i in range(k if k > 2 else 1):
        s, t = H[i], H[(i + 1) % k]
        e = z[t] - z[s]
        if e == 0:
            continue
        theta = -1j * np.conj(e) / abs(e)
        for th in ((theta,) if k > 2 else (theta, -theta)):
            g, N, S, p = gamma_theta(z, d, th)
            if np.isfinite(g) and (best is None or g < best['value']):
                best = dict(value=g, theta=th, edge=(int(s), int(t)), N=N, S=S, p=p, hull=H)
    if best is None:
        return dict(value=np.nan, theta=1.0, edge=None, N=0.0, S=0.0, p=np.zeros(NP), hull=H)
    return best


def toolkit_margin(z, d):
    """m_tk = signed distance(d, hull)/diam(hull), positive outside (optimizer-search convention)."""
    H = hull_ccw_idx(z.real, z.imag)
    pts = z[H]
    diam = np.max(np.abs(z[:, None] - z[None, :]))
    if len(H) < 3:
        return np.nan
    best = -np.inf
    for i in range(len(H)):
        u, v = pts[i], pts[(i + 1) % len(H)]
        e = v - u
        nrm = -1j * e / abs(e)          # outward normal of a ccw polygon
        best = max(best, np.real(np.conj(nrm) * (d - u)))
    if best <= 0:
        return best / diam
    # outside: distance to polygon
    dist = min(_seg_dist(d, pts[i], pts[(i + 1) % len(H)]) for i in range(len(H)))
    return dist / diam


def _seg_dist(p, u, v):
    e = v - u
    t = np.clip(np.real(np.conj(e) * (p - u)) / abs(e) ** 2, 0, 1)
    return abs(p - (u + t * e))


# ------------------------------------------------------------------ LP filters, faces, ranks
def rho(mu_vec, T=()):
    """rho_T(U) = min{<mu, q> : q in L, q >= 0, q_T = 0, sum q = 1} (HiGHS).  Returns (value, q)."""
    c = BL.T @ mu_vec
    A_eq = [BL.sum(axis=0)] + [BL[t] for t in T]
    b_eq = [1.0] + [0.0] * len(T)
    r = linprog(c, A_ub=-BL, b_ub=np.zeros(NP), A_eq=np.array(A_eq), b_eq=np.array(b_eq),
                bounds=[(None, None)] * BL.shape[1], method="highs")
    if r.status != 0:
        return np.nan, None
    return float(r.fun), BL @ r.x


def rank_h(T):
    if len(T) == 0:
        return 0
    from flint import fmpz_mat
    return fmpz_mat(VH[list(T)].tolist()).rank()


def face_closure(T):
    """Smallest face of Q5 containing T (LP, as in spec-checks/check_strata.py)."""
    T = sorted(set(int(t) for t in T))
    out = [k for k in range(NP) if k not in T]
    m_ = len(out)
    nb = BL.shape[1]
    c = np.concatenate([np.zeros(nb), -np.ones(m_)])
    A1 = np.hstack([-BL, np.zeros((NP, m_))])
    A2 = np.hstack([-BL[out], np.eye(m_)])
    A_ub = np.vstack([A1, A2])
    A_eq = np.hstack([BL[T], np.zeros((len(T), m_))])
    r = linprog(c, A_ub=A_ub, b_ub=np.zeros(NP + m_), A_eq=A_eq, b_eq=np.zeros(len(T)),
                bounds=[(None, None)] * nb + [(0, 1)] * m_, method="highs")
    if r.status != 0:
        return None
    s = r.x[nb:]
    return sorted(set(T) | {out[i] for i in range(m_) if s[i] < 0.5})


_GM = None


def group_maps():
    """(28800, 120) int16 array of the induced action of G on S5 (cached under search/cache/)."""
    global _GM
    if _GM is not None:
        return _GM
    path = HERE / "cache" / "group_maps.npy"
    if path.exists():
        _GM = np.load(path)
        return _GM
    def comp(a, b):
        return tuple(a[b[i]] for i in range(n))
    def inv(a):
        r = [0] * n
        for i, x in enumerate(a):
            r[x] = i
        return tuple(r)
    invs = [inv(s) for s in P]
    rows = []
    for eps in (0, 1):
        for al in P:
            ai = inv(al)
            for be in P:
                rows.append([IDX[comp(be, comp(invs[k] if eps else s, ai))] for k, s in enumerate(P)])
    _GM = np.array(rows, dtype=np.int16)
    path.parent.mkdir(exist_ok=True)
    tmp = path.with_suffix(".tmp.npy")
    np.save(tmp, _GM)
    os.replace(tmp, path)
    return _GM


def canon(T):
    """G-canonical form of a set T of permutation indices (lexicographically least sorted image)."""
    if len(T) == 0:
        return []
    GM = group_maps()
    imgs = np.sort(GM[:, list(T)], axis=1)
    k = np.lexsort(imgs.T[::-1])[0]
    return [int(x) for x in imgs[k]]


# ------------------------------------------------------------------ diagnostics (SPEC.md 2.5)
def chordal(x, y):
    return abs(x - y) / math.sqrt((1 + abs(x) ** 2) * (1 + abs(y) ** 2))


def balance(a, b):
    """Gauge used everywhere: translate so that the ten points a_i, -b_j have centroid 0 and scale so
    that sum |a|^2 + |b|^2 = 10.  Gamma is unchanged (translation; positive scaling)."""
    c = (a.sum() - b.sum()) / 10
    a2, b2 = a - c, b + c
    s = math.sqrt(10 / (np.sum(np.abs(a2) ** 2) + np.sum(np.abs(b2) ** 2)))
    return a2 * s, b2 * s


def circ_residual(pts):
    """Relative smallest singular value of rows (|w|^2, Re w, Im w, 1): 0 iff concyclic/collinear."""
    w = np.asarray(pts)
    w = (w - w.mean()) / max(np.abs(w - w.mean()).max(), 1e-300)
    M = np.stack([np.abs(w) ** 2, w.real, w.imag, np.ones(len(w))], axis=1)
    sv = np.linalg.svd(M, compute_uv=False)
    return float(sv[-1] / sv[0])


def width_ratio(z):
    """min width / diameter of the product cloud (thin hull, D3)."""
    H = hull_ccw_idx(z.real, z.imag)
    pts = z[H]
    diam = np.max(np.abs(z[:, None] - z[None, :]))
    if len(H) < 3 or diam == 0:
        return 0.0
    w = np.inf
    for i in range(len(H)):
        u, v = pts[i], pts[(i + 1) % len(H)]
        e = (v - u) / abs(v - u)
        w = min(w, np.max(np.abs(np.imag(np.conj(e) * (pts - u)))))
    return float(w / diam)


def dist_genperm(U):
    """min over generalized permutation matrices P D of ||U - P D||_F."""
    A = np.abs(U)
    r, c = linear_sum_assignment(-A)
    return float(math.sqrt(max(0.0, 2 * n - 2 * A[r, c].sum())))


def max_sq_minor(U):
    """max over |K| = |J| in {1, 2} of |det U[K, J]|^2 (= 1 iff U is block-reducible)."""
    return float(np.max(NKJ @ mu(U)))


def rigidity_rank(a, b, T):
    """First-order rigidity at x = z(a, b) (theta = 1): rank of the Lambda functionals
    {x_s - x_pi : s in T} and sum_s (x_s - x_pi) restricted to T_x X (complex dim 8)."""
    z, Qa, Qb = z_and_jac(a, b)
    J = np.hstack([Qa, Qb])                       # 120 x 10 complex, rank 8 generically
    u, sv, _ = np.linalg.svd(J, full_matrices=False)
    rk = int(np.sum(sv > 1e-9 * sv[0]))
    Ub = u[:, :rk]
    T = list(T)
    if len(T) == 0:
        return 0, rk
    pi = T[0]
    C = np.zeros((len(T), NP), complex)
    for r_, s in enumerate(T[1:]):
        C[r_, s], C[r_, pi] = 1, -1
    C[-1, :] = 1
    C[-1, pi] -= NP
    svC = np.linalg.svd(C @ Ub, compute_uv=False)
    return int(np.sum(svC > 1e-8 * svC[0])), rk


def contact_set(p, S, rel=1e-9):
    """T = {s : p_s <= rel * (S / 120)} (relative to the mean gap)."""
    return [int(k) for k in np.nonzero(p <= rel * S / NP)[0]]


def diagnose(U, a, b, gs=None):
    """All per-minimum diagnostics of SPEC.md 2.4-2.5 (float)."""
    a, b = balance(np.asarray(a, complex), np.asarray(b, complex))
    z = z_all(a, b)
    mu_v = mu(U)
    d = complex(np.sum(mu_v * z))
    if gs is None:
        gs = gamma_star(z, d)
    pts = list(a) + list(-b)
    saa = min(chordal(a[i], a[k]) for i in range(n) for k in range(i + 1, n))
    sbb = min(chordal(b[i], b[k]) for i in range(n) for k in range(i + 1, n))
    sab = min(chordal(a[i], -b[j]) for i in range(n) for j in range(n))
    out = dict(sep_aa=saa, sep_bb=sbb, sep_ab=sab, circ_res=circ_residual(pts),
               width_ratio=width_ratio(z), dist_genperm=dist_genperm(U), max_sq_minor=max_sq_minor(U),
               min_mu=float(mu_v.min()), unitarity_defect=float(np.abs(U @ U.conj().T - np.eye(n)).max()))
    if gs['edge'] is not None and gs['S'] > 0:
        T = contact_set(gs['p'], gs['S'], 1e-9)
        T6 = contact_set(gs['p'], gs['S'], 1e-6)
        out.update(T=T, nT=len(T), nT_1e6=len(T6), rank_h=rank_h(T), rank_h_1e6=rank_h(T6))
        th = gs['theta']
        # rotate so that theta = 1: (a, b) -> (t a, t b) with t^5 = theta
        t = complex(th) ** 0.2
        if abs(t ** 5 - th) > 1e-12:
            t = None
        if t is not None:
            out['lambda_rank'], out['rank_dPhi'] = rigidity_rank(t * a, t * b, T)
    out['class'] = classify(out)
    return out


def classify(dg, tol_sep=1e-4, tol_circ=1e-6, tol_width=1e-4, tol_perm=1e-3, tol_block=1e-4):
    """Degeneracy labels (SPEC.md 2.5): C1 generalized permutation, C2 block-reducible U, D1 eigenvalue
    collision, D2 zero factor, D3 concyclic/collinear (or thin hull); 'nondegenerate' otherwise."""
    lab = []
    if dg['dist_genperm'] < tol_perm:
        lab.append('C1-genperm')
    elif 1 - dg['max_sq_minor'] < tol_block:
        lab.append('C2-block')
    if min(dg['sep_aa'], dg['sep_bb']) < tol_sep:
        lab.append('D1-collision')
    if dg['sep_ab'] < tol_sep:
        lab.append('D2-zero-factor')
    if dg['circ_res'] < tol_circ or dg['width_ratio'] < tol_width:
        lab.append('D3-concyclic/thin')
    return '+'.join(lab) if lab else 'nondegenerate'


# ------------------------------------------------------------------ the nonlinear program
class Problem:
    """SLSQP problem at fixed U (joint=False) or jointly with the Cayley parameter X (joint=True).

    obj = 'gamma' (minimize Gamma) or 'contact' (phase 1 of Mode S: minimize the squared spread of
    the T-products from the line).  T_eq: permutations held on the line (Mode S phase 2).
    """

    def __init__(self, U0, joint=False, T_eq=(), obj='gamma', T_obj=(), sep=0.0, kappa=0.0,
                 delta_U=None, zscale=1.0):
        self.U0 = np.asarray(U0, complex)
        self.joint = joint
        self.T_eq = list(T_eq)
        self.T_obj = list(T_obj)
        self.obj = obj
        self.sep = sep
        self.kappa = kappa
        self.delta_U = delta_U
        self.zs = zscale
        self.nv = 21 + (25 if joint else 0)
        self.ineq_idx = [k for k in range(NP) if k not in set(self.T_eq)]
        self._key = None
        self.nev = 0
        if not joint:
            self.U = self.U0
            self.mu = mu(self.U0)
            self.Jmu = None
        self.all_pairs = [(i, k) for i in range(10) for k in range(i + 1, 10)] if sep > 0 else []
        self.pairs = list(self.all_pairs)

    def restrict(self, v, k_support=40, pair_factor=4.0):
        """Active-set prefilter: keep the k_support smallest support slacks and the separation pairs
        with chordal distance < pair_factor * sep.  local_min re-adds any violated constraint."""
        a, b, m, X = self.unpack(v)
        rz = z_all(a, b).real
        Teq = set(self.T_eq)
        order = [int(k) for k in np.argsort(rz) if int(k) not in Teq]
        self.ineq_idx = sorted(order[:k_support])
        if self.sep > 0:
            pts = np.concatenate([a, -b])
            self.pairs = [(i, k) for (i, k) in self.all_pairs if chordal(pts[i], pts[k]) < pair_factor * self.sep]
        self._key = None

    def full_violation(self, v):
        """Worst violation of the support inequalities and separation guards not currently imposed."""
        a, b, m, X = self.unpack(v)
        rz = z_all(a, b).real
        Teq = set(self.T_eq)
        sup_v = [k for k in range(NP) if k not in Teq and (rz[k] - m) / self.zs < -1e-12]
        pv = []
        if self.sep > 0:
            pts = np.concatenate([a, -b])
            pv = [(i, k) for (i, k) in self.all_pairs if chordal(pts[i], pts[k]) < self.sep * (1 - 1e-9)]
        return sup_v, pv

    def unpack(self, v):
        a = v[0:5] + 1j * v[5:10]
        b = v[10:15] + 1j * v[15:20]
        m = v[20]
        X = v[21:46].reshape(n, n) if self.joint else None
        return a, b, m, X

    @staticmethod
    def pack(a, b, m, X=None):
        v = np.concatenate([a.real, a.imag, b.real, b.imag, [m]])
        if X is not None:
            v = np.concatenate([v, X.ravel()])
        return v

    def ev(self, v):
        key = v.tobytes()
        if key == self._key:
            return self._c
        self.nev += 1
        a, b, m, X = self.unpack(v)
        z, Qa, Qb = z_and_jac(a, b)
        if self.joint:
            U, mu_v, Jmu = mu_jac(self.U0, X)
        else:
            U, mu_v, Jmu = self.U, self.mu, None
        rz = z.real
        JR = np.hstack([Qa.real, -Qa.imag, Qb.real, -Qb.imag])       # d Re z / d spec (120 x 20)
        c = {}
        nv = self.nv
        S = rz.sum() - NP * m
        N = mu_v @ rz - m
        if self.obj == 'gamma':
            f = N / S
            dN = np.zeros(nv)
            dS = np.zeros(nv)
            dN[:20] = mu_v @ JR
            dS[:20] = JR.sum(axis=0)
            dN[20] = -1.0
            dS[20] = -NP
            if self.joint:
                dN[21:] = rz @ Jmu
            g = (dN - f * dS) / S
        else:
            T = self.T_obj
            r = (rz[T] - m) / self.zs
            f = float(r @ r)
            g = np.zeros(nv)
            g[:20] = 2 * (r @ JR[T]) / self.zs
            g[20] = -2 * r.sum() / self.zs
        c['f'], c['g'] = f, g
        # support inequalities
        I = self.ineq_idx
        ci = [(rz[I] - m) / self.zs]
        Ji = np.zeros((len(I), nv))
        Ji[:, :20] = JR[I] / self.zs
        Ji[:, 20] = -1.0 / self.zs
        Js = [Ji]
        # separation guards (chordal, in the balanced frame)
        if self.pairs:
            pts = np.concatenate([a, -b])
            sgnp = np.array([1.0] * 5 + [-1.0] * 5)
            vals, rows = [], []
            d2 = self.sep ** 2
            for (i, k) in self.pairs:
                x, y = pts[i], pts[k]
                ax2, ay2 = abs(x) ** 2, abs(y) ** 2
                vals.append(abs(x - y) ** 2 - d2 * (1 + ax2) * (1 + ay2))
                gx = 2 * (x - y) - d2 * 2 * x * (1 + ay2)        # complex gradient (d/dRe + i d/dIm)
                gy = -2 * (x - y) - d2 * 2 * y * (1 + ax2)
                row = np.zeros(nv)
                for (j, gg) in ((i, gx), (k, gy)):
                    gg = gg * sgnp[j]
                    jj = j if j < 5 else j - 5
                    off = 0 if j < 5 else 10
                    row[off + jj] += gg.real
                    row[off + 5 + jj] += gg.imag
                rows.append(row)
            ci.append(np.array(vals))
            Js.append(np.array(rows))
        # hull-shape guard: det(Cov)/tr(Cov)^2 >= kappa
        if self.kappa > 0:
            JI = np.hstack([Qa.imag, Qa.real, Qb.imag, Qb.real])
            x, y = rz - rz.mean(), z.imag - z.imag.mean()
            C11, C22, C12 = np.mean(x * x), np.mean(y * y), np.mean(x * y)
            dC11 = 2 * (x @ JR) / NP
            dC22 = 2 * (y @ JI) / NP
            dC12 = (x @ JI + y @ JR) / NP
            tr = C11 + C22
            det = C11 * C22 - C12 ** 2
            val = det / tr ** 2 - self.kappa
            ddet = dC11 * C22 + C11 * dC22 - 2 * C12 * dC12
            dtr = dC11 + dC22
            row = np.zeros(nv)
            row[:20] = ddet / tr ** 2 - 2 * det * dtr / tr ** 3
            ci.append(np.array([val]))
            Js.append(row[None, :])
        # U guard: all squared minors <= 1 - delta_U
        if self.joint and self.delta_U is not None:
            ci.append((1 - self.delta_U) - NKJ @ mu_v)
            row = np.zeros((NKJ.shape[0], nv))
            row[:, 21:] = -NKJ @ Jmu
            Js.append(row)
        c['ci'] = np.concatenate(ci)
        c['Ji'] = np.vstack(Js)
        # equalities: gauge (+ contacts)
        ce = [np.array([a.real.sum() - b.real.sum(), a.imag.sum() - b.imag.sum(),
                        (np.sum(np.abs(a) ** 2) + np.sum(np.abs(b) ** 2) - 10) / 10])]
        Je = np.zeros((3, nv))
        Je[0, 0:5], Je[0, 10:15] = 1, -1
        Je[1, 5:10], Je[1, 15:20] = 1, -1
        Je[2, :20] = 2 * v[:20] / 10
        Jes = [Je]
        if self.T_eq:
            T = self.T_eq
            ce.append((rz[T] - m) / self.zs)
            Jt = np.zeros((len(T), nv))
            Jt[:, :20] = JR[T] / self.zs
            Jt[:, 20] = -1.0 / self.zs
            Jes.append(Jt)
        c['ce'] = np.concatenate(ce)
        c['Je'] = np.vstack(Jes)
        c['U'] = U
        self._key, self._c = key, c
        return c

    def solve(self, v0, maxiter=300, ftol=1e-13, fscale=1e3):
        """SLSQP in scaled variables w = v / D (m scaled by zscale) with objective fscale * f."""
        D = np.ones(self.nv)
        D[20] = self.zs
        cons = [dict(type='ineq', fun=lambda w: self.ev(w * D)['ci'], jac=lambda w: self.ev(w * D)['Ji'] * D),
                dict(type='eq', fun=lambda w: self.ev(w * D)['ce'], jac=lambda w: self.ev(w * D)['Je'] * D)]
        with np.errstate(all='ignore'):
            r = minimize(lambda w: fscale * self.ev(w * D)['f'], v0 / D,
                         jac=lambda w: fscale * self.ev(w * D)['g'] * D, method='SLSQP',
                         constraints=cons, options=dict(maxiter=maxiter, ftol=ftol))
        r.x = r.x * D
        return r


def start_m(a, b, mu_v=None):
    z = z_all(a, b)
    return float(z.real.min())


def rotate_to_edge(U, a, b):
    """Rotate (a, b) -> (t a, t b), t^5 = theta*, so that theta = 1 is the optimal hull-edge normal
    of Gamma* (the start of every local minimization).  Returns (a, b, m, Gamma*)."""
    a, b = balance(np.asarray(a, complex), np.asarray(b, complex))
    z = z_all(a, b)
    d = complex(np.sum(mu(U) * z))
    gs = gamma_star(z, d)
    t = complex(gs['theta']) ** 0.2
    a, b = t * a, t * b
    return a, b, start_m(a, b), float(gs['value'])


def random_spectra(rng, kind='gauss'):
    if kind == 'gauss':
        a = rng.standard_normal(n) + 1j * rng.standard_normal(n)
        b = rng.standard_normal(n) + 1j * rng.standard_normal(n)
    elif kind == 'circle':          # near-concyclic start, perturbed
        a = np.exp(2j * np.pi * rng.random(n)) * (1 + 0.2 * rng.standard_normal(n))
        b = np.exp(2j * np.pi * rng.random(n)) * (1 + 0.2 * rng.standard_normal(n))
    elif kind == 'mixed':
        a = rng.standard_normal(n) + 1j * rng.standard_normal(n)
        b = 2 * np.exp(2j * np.pi * rng.random(n)) + 0.3 * (rng.standard_normal(n) + 1j * rng.standard_normal(n))
    else:
        raise ValueError(kind)
    phi = 2 * np.pi * rng.random()
    return balance(a * np.exp(1j * phi), b * np.exp(1j * phi))


def evaluate(U, a, b):
    """Independent float evaluation of Gamma* at (U, a, b), plus toolkit margin."""
    a, b = balance(np.asarray(a, complex), np.asarray(b, complex))
    z = z_all(a, b)
    mu_v = mu(U)
    d = complex(np.sum(mu_v * z))
    gs = gamma_star(z, d)
    return gs, z, d, a, b


def local_min(prob, v0, maxiter=300, recentre_rounds=3):
    """Run SLSQP; for joint problems recentre the Cayley chart and repeat.  Returns (U, a, b, info)."""
    info = dict(status=[], nit=0, rounds=0)
    v = v0
    U0 = prob.U0
    for rnd in range(recentre_rounds if prob.joint else 1):
        prob.restrict(v)
        for act in range(6):
            r = prob.solve(v, maxiter=maxiter)
            info['status'].append(int(r.status))
            info['nit'] += int(r.nit)
            info['rounds'] += 1
            if not np.all(np.isfinite(r.x)):
                return None
            v = r.x
            sup_v, pv = prob.full_violation(v)
            if not sup_v and not pv:
                break
            prob.ineq_idx = sorted(set(prob.ineq_idx) | set(sup_v))
            prob.pairs = sorted(set(prob.pairs) | set(pv))
            prob._key = None
        if not prob.joint:
            break
        a, b, m, X = prob.unpack(v)
        K = skew(X)
        if np.linalg.norm(K, 2) <= 0.5 and r.status == 0:
            break
        U0 = polar_unitary(prob.U0 @ cayley(X)[0])
        prob.U0 = U0
        prob._key = None
        v = Problem.pack(a, b, m, np.zeros((n, n)))
    prob.ineq_idx = [k for k in range(NP) if k not in set(prob.T_eq)]
    prob.pairs = list(prob.all_pairs)
    prob._key = None
    a, b, m, X = prob.unpack(v)
    U = prob.U0 @ cayley(X)[0] if prob.joint else prob.U0
    U = polar_unitary(U)
    c = prob.ev(v)
    info['nlp_obj'] = float(c['f'])
    info['min_ineq'] = float(c['ci'].min()) if len(c['ci']) else 0.0
    info['max_eq'] = float(np.abs(c['ce']).max())
    info['nev'] = prob.nev
    return U, a, b, info


def record(U, a, b, extra=None, diag=True):
    gs, z, d, a, b = evaluate(U, a, b)
    rec = dict(gamma=float(gs['value']), edge=gs['edge'], N=float(gs['N']), S=float(gs['S']),
               theta=[float(np.real(gs['theta'])), float(np.imag(gs['theta']))],
               m_tk=float(toolkit_margin(z, d)),
               a=[[float(x.real), float(x.imag)] for x in a], b=[[float(x.real), float(x.imag)] for x in b],
               U_re=U.real.tolist(), U_im=U.imag.tolist())
    if diag and gs['edge'] is not None:
        rec['diag'] = diagnose(U, a, b, gs)
    if extra:
        rec.update(extra)
    return rec


def from_record(rec):
    U = np.array(rec['U_re']) + 1j * np.array(rec['U_im'])
    a = np.array([complex(x, y) for x, y in rec['a']])
    b = np.array([complex(x, y) for x, y in rec['b']])
    return U, a, b


def write_atomic(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp%d" % os.getpid())
    tmp.write_text(json.dumps(obj, indent=None, separators=(',', ':')) + "\n")
    os.replace(tmp, path)


# ------------------------------------------------------------------ smoothed problem (L-BFGS-B)
class Smooth:
    """Smoothed minimization of Gamma at theta = 1 (absorbed), solved by L-BFGS-B with continuation.

    mode 'F': m = soft-min_tau(Re z) (log-sum-exp, tau relative to zscale);
    mode 'S': m = mean of Re z over the stratum T, with quadratic penalties holding the T-products on
              the line (equalities) and every other product behind it (support).
    Guards and the gauge are quadratic penalties.  Variables v = (Re a, Im a, Re b, Im b [, X]).
    The returned point is re-evaluated by the exact hull-edge formula (gamma_star) in record().
    """

    def __init__(self, U0, joint=False, mode='F', T=(), sep=0.0, kappa=0.0, delta_U=None, zscale=1.0):
        self.U0 = np.asarray(U0, complex)
        self.joint = joint
        self.mode = mode
        self.T = list(T)
        self.notT = [k for k in range(NP) if k not in set(self.T)]
        self.sep = sep
        self.kappa = kappa
        self.delta_U = delta_U
        self.zs = zscale
        self.tau = 1e-3
        self.w = 1e2
        self.nv = 20 + (25 if joint else 0)
        self.nev = 0
        if not joint:
            self.mu0 = mu(self.U0)
        self.pairs = [(i, k) for i in range(10) for k in range(i + 1, 10)] if sep > 0 else []

    def unpack(self, v):
        a = v[0:5] + 1j * v[5:10]
        b = v[10:15] + 1j * v[15:20]
        X = v[20:45].reshape(n, n) if self.joint else None
        return a, b, X

    @staticmethod
    def pack(a, b, X=None):
        v = np.concatenate([a.real, a.imag, b.real, b.imag])
        return v if X is None else np.concatenate([v, X.ravel()])

    def fg(self, v):
        self.nev += 1
        a, b, X = self.unpack(v)
        z, Qa, Qb = z_and_jac(a, b)
        if self.joint:
            U, mu_v, Jmu = mu_jac(self.U0, X)
        else:
            mu_v, Jmu = self.mu0, None
        r = z.real
        JR = np.hstack([Qa.real, -Qa.imag, Qb.real, -Qb.imag])
        nv = self.nv
        zs = self.zs
        pen = 0.0
        gp = np.zeros(nv)
        if self.mode == 'F':
            ta = self.tau * zs
            rmin = r.min()
            e = np.exp(-(r - rmin) / ta)
            se = e.sum()
            m = rmin - ta * math.log(se)
            wsm = e / se
            dm = wsm @ JR
        else:
            T = self.T
            m = r[T].mean()
            dm = JR[T].mean(axis=0)
            res = (r[T] - m) / zs
            pen += self.w * float(res @ res)
            gp[:20] += self.w * 2 * (res @ (JR[T] - dm[None, :])) / zs
            sl = (r[self.notT] - m) / zs
            viol = np.minimum(sl, 0.0)
            pen += self.w * float(viol @ viol)
            gp[:20] += self.w * 2 * (viol @ (JR[self.notT] - dm[None, :])) / zs
        S = r.sum() - NP * m
        N = mu_v @ r - m
        f = N / S
        dN = np.zeros(nv)
        dS = np.zeros(nv)
        dN[:20] = mu_v @ JR - dm
        dS[:20] = JR.sum(axis=0) - NP * dm
        if self.joint:
            dN[20:] = r @ Jmu
        g = (dN - f * dS) / S
        # gauge: centroid 0, sum |a|^2 + |b|^2 = 10
        wg = 1e-2
        c1 = a.sum() - b.sum()
        c2 = (np.sum(np.abs(a) ** 2) + np.sum(np.abs(b) ** 2) - 10) / 10
        pen += wg * (abs(c1) ** 2 + c2 ** 2)
        gp[0:5] += wg * 2 * c1.real
        gp[5:10] += wg * 2 * c1.imag
        gp[10:15] -= wg * 2 * c1.real
        gp[15:20] -= wg * 2 * c1.imag
        gp[:20] += wg * 2 * c2 * 2 * v[:20] / 10
        # separation guards
        if self.pairs:
            pts = np.concatenate([a, -b])
            sgnp = np.array([1.0] * 5 + [-1.0] * 5)
            d2 = self.sep ** 2
            for (i, k) in self.pairs:
                x, y = pts[i], pts[k]
                ax2, ay2 = abs(x) ** 2, abs(y) ** 2
                den = (1 + ax2) * (1 + ay2)
                val = abs(x - y) ** 2 / den - d2          # chordal^2 - delta^2
                if val >= 0:
                    continue
                gx = (2 * (x - y) - abs(x - y) ** 2 * 2 * x / (1 + ax2)) / den
                gy = (-2 * (x - y) - abs(x - y) ** 2 * 2 * y / (1 + ay2)) / den
                vv = val / d2
                pen += self.w * vv * vv
                for (j, gg) in ((i, gx), (k, gy)):
                    gg = gg * sgnp[j] * self.w * 2 * vv / d2
                    jj = j if j < 5 else j - 5
                    off = 0 if j < 5 else 10
                    gp[off + jj] += gg.real
                    gp[off + 5 + jj] += gg.imag
        if self.kappa > 0:
            JI = np.hstack([Qa.imag, Qa.real, Qb.imag, Qb.real])
            x, y = r - r.mean(), z.imag - z.imag.mean()
            C11, C22, C12 = np.mean(x * x), np.mean(y * y), np.mean(x * y)
            tr = C11 + C22
            det = C11 * C22 - C12 ** 2
            val = det / tr ** 2 - self.kappa
            if val < 0:
                dC11 = 2 * (x @ JR) / NP
                dC22 = 2 * (y @ JI) / NP
                dC12 = (x @ JI + y @ JR) / NP
                ddet = dC11 * C22 + C11 * dC22 - 2 * C12 * dC12
                dtr = dC11 + dC22
                vv = val / self.kappa
                pen += self.w * vv * vv
                gp[:20] += self.w * 2 * vv * (ddet / tr ** 2 - 2 * det * dtr / tr ** 3) / self.kappa
        if self.joint and self.delta_U is not None:
            val = (1 - self.delta_U) - NKJ @ mu_v
            neg = np.minimum(val, 0.0) / self.delta_U
            if np.any(neg < 0):
                pen += self.w * float(neg @ neg)
                gp[20:] += self.w * 2 * (neg @ (-NKJ @ Jmu)) / self.delta_U
        return f + pen, g + gp

    def run(self, v0, taus=(1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7), ws=(1e1, 1e2, 1e3, 1e4, 1e5, 1e6),
            maxiter=400):
        v = np.array(v0, float)
        nit = 0
        for tau, w in zip(taus, ws):
            self.tau, self.w = tau, w
            if self.joint:            # recentre the Cayley chart at every stage
                a, b, X = self.unpack(v)
                self.U0 = polar_unitary(self.U0 @ cayley(X)[0])
                v = self.pack(a, b, np.zeros((n, n)))
            a, b, _ = self.unpack(v)
            a, b = balance(a, b)       # exact gauge between stages (Gamma unchanged)
            v[:20] = self.pack(a, b)
            self.zs = float(np.mean(np.abs(z_all(a, b))))
            with np.errstate(all='ignore'):
                r = minimize(self.fg, v, jac=True, method='L-BFGS-B',
                             options=dict(maxiter=maxiter, ftol=1e-15, gtol=1e-12, maxcor=20))
            if np.all(np.isfinite(r.x)):
                v = r.x
            nit += int(r.nit)
        a, b, X = self.unpack(v)
        U = polar_unitary(self.U0 @ cayley(X)[0]) if self.joint else self.U0
        a, b = balance(a, b)
        return U, a, b, dict(nit=nit, nev=self.nev)


def stratum_residuals(a, b, T):
    """Float residuals of a Mode S endpoint: max |Re z_s - mean_T| / zs over T and the worst support
    violation over the others (theta = 1 frame)."""
    r = z_all(a, b).real
    zs = float(np.mean(np.abs(z_all(a, b))))
    m = r[list(T)].mean()
    eq = float(np.max(np.abs(r[list(T)] - m)) / zs)
    others = [k for k in range(NP) if k not in set(T)]
    sup = float(min(0.0, (r[others] - m).min()) / zs)
    return eq, sup


def polish(U, a, b, sep=0.0, kappa=0.0, T_fix=None, joint=False, delta_U=None, rounds=3, maxiter=200):
    """SLSQP polish from a nearby point with m tied to a pivot product (equality), so that m cannot leave
    the hull; T_fix (Mode S) holds a whole stratum on the line.  Guards are hard inequalities.
    Returns (U, a, b, info) or None."""
    a, b, m0, g0 = rotate_to_edge(U, a, b) if T_fix is None else (*balance(a, b), None, None)
    if T_fix is None:
        r = z_all(a, b).real
        piv = [int(np.argmin(r))]
    else:
        piv = list(T_fix)
    zs = float(np.mean(np.abs(z_all(a, b))))
    m = float(z_all(a, b).real[piv].mean())
    prob = Problem(U, joint=joint, T_eq=piv, sep=sep, kappa=kappa, delta_U=delta_U, zscale=zs)
    v0 = Problem.pack(a, b, m, np.zeros((n, n)) if joint else None)
    out = None
    for rd in range(rounds):
        out = local_min(prob, v0, maxiter=maxiter, recentre_rounds=2)
        if out is None or T_fix is not None:
            break
        U2, a2, b2, info = out
        r = z_all(a2, b2).real
        newpiv = int(np.argmin(r))
        if newpiv == prob.T_eq[0] or (r[prob.T_eq[0]] - r[newpiv]) <= 1e-12 * zs:
            break
        prob = Problem(prob.U0, joint=joint, T_eq=[newpiv], sep=sep, kappa=kappa, delta_U=delta_U, zscale=zs)
        v0 = Problem.pack(a2, b2, float(r[newpiv]), np.zeros((n, n)) if joint else None)
        if joint:
            prob.U0 = U2
    return out
