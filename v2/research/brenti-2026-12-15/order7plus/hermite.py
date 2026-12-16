r"""Hypothesis (C) of Theorem G (GLUING.md Section 1.5 and Theorem 4.0):

    H^{(mu,b)}_{n0-1}(x) = det[ U_1(b), U_1'(b), ..., U_1^{(n0-2)}(b), U_1(x_1), ..., U_1(x_N) ] > 0
    on D^{(mu,b)}_{n0} = { b < x_1 < ... < x_N, x_r not an integer, x_r < b + n0 + r - 1 },

with U_1 = (M_{b+1}, ..., M_{b+mu-1}), N = mu - n0, 3 <= n0 <= mu-1, b >= mu+1.

Reduction used by the certifier (all exact):
  1. Row scaling.  Row i of the matrix (function M_{b+1+i}) is multiplied by (b+i)! > 0, so the entries are
     the integer piece polynomials mt(b+1+i, c) of core.py.  This multiplies H by a positive constant.
  2. Projection.  F~ (the n0-1 derivative columns, an integer (mu-1)x(n0-1) matrix) has full column rank
     (checked).  With pivot rows P (det F~_P != 0) and the other rows Q, block elimination gives
         det[F~ | V] = sgn(P,Q) det(F~_P) det(L V),   L := [ I_Q  -F~_Q F~_P^{-1} ]  (an N x (mu-1) matrix),
     for every (mu-1) x N matrix V.  Rows of L are rescaled by positive integers to an integer matrix G, and the
     first row of G is negated if sgn(P,Q) det(F~_P) < 0.  Hence
         sign H(x) = sign det[ g(x_1), ..., g(x_N) ],   g := G (M~_{b+1}, ..., M~_{b+mu-1})^T,
     an N x N kernel determinant of exactly the shape treated by the leaf lemma of Theorem A
     (MANUSCRIPT Section 4.4).
  3. Domain.  D is the disjoint union, over integer cell tuples b <= c_1 <= ... <= c_N with c_r <= b+n0+r-2,
     of the ordered points with x_r in the OPEN cell (c_r, c_r+1).  On each cell every g_i is one polynomial
     of degree <= d := b+mu-2 (Lemma 2.1(ii)).
  4. Leaf lemma (MANUSCRIPT Section 4.3-4.4, Lemma V, applied to g instead of (M_theta..)).  Patterns of
     half-open dyadic intervals, groups = runs of equal intervals, the cover lemma for group splits, and
         det[g(x_1)..g(x_N)] = sum_J det[beta_J] prod_groups det[B^d_{iota_k}(t_{l_q})],
     every group factor being > 0 when the group's local coordinates satisfy 0 < t_1 < ... < t_r < 1
     (Lemma V with x_1 > 0), and, when t_1 = 0 < t_2 < ..., equal to [iota_1 = 0] times a positive number.
  5. Strict leaf test.  A leaf passes iff (i) every minor det[beta_J] >= 0 and (ii) some minor with
     iota_1(g) = 0 for EVERY group g whose interval's left end is not an integer is > 0.
     Then H > 0 at every point of the leaf region that lies in D: a point of D in the leaf region has, for
     each group, either t_1 > 0, or t_1 = 0 at a non-integer left end; the minors allowed in (ii) all
     appear (with a positive weight) in the expansion at that point, and all other terms are >= 0.
The certificate lists, for every top cell, the preorder split tree; `check_chain.py` (check_hermite) re-checks it by an
independent route (no projection; full (mu-1)x(mu-1) determinants; Fraction Bernstein coefficients).
"""
from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from math import comb, factorial, gcd
import numpy as np
import flint
from core import mt, deriv, poly_eval, scaled_leaf_poly, bern_int, frac_det, M_exact

MAXLEVEL = 9


def perm_sign(seq):
    s = 1
    seq = list(seq)
    for i in range(len(seq)):
        for j in range(i + 1, len(seq)):
            if seq[i] > seq[j]:
                s = -s
    return s


class HermiteItem:
    def __init__(self, mu, b, n0, control=False):
        # control=True admits b <= mu (outside Theorem G's range; used only for negative controls).  The
        # derivative columns still need n0-2 <= b-1 so that they are two-sided derivatives.
        assert 3 <= n0 <= mu - 1
        assert (b >= mu + 1) or (control and n0 - 2 <= b - 1)
        self.mu, self.b, self.n0 = mu, b, n0
        self.N = mu - n0
        self.R = mu - 1                    # rows
        self.d = b + mu - 2                # max piece degree
        R = self.R
        # 1. fixed columns: k-th derivative of M~_{b+1+i} at x = b, from the left piece (c = b-1, t = 1)
        #    and the right piece (c = b, t = 0); they must agree (two-sided derivatives, k <= n0-2 <= b-4).
        F = []
        for i in range(R):
            row = []
            for k in range(n0 - 1):
                lft = poly_eval(deriv(mt(b + 1 + i, b - 1), k), Fraction(1))
                rgt = poly_eval(deriv(mt(b + 1 + i, b), k), Fraction(0))
                assert lft == rgt and lft.denominator == 1
                row.append(int(lft))
            F.append(row)
        self.F = F
        # 2. pivot rows
        P = []
        for i in range(R):
            cand = P + [i]
            m = flint.fmpq_mat(len(cand), n0 - 1, [F[r][k] for r in cand for k in range(n0 - 1)])
            if m.rank() == len(cand):
                P = cand
            if len(P) == n0 - 1:
                break
        assert len(P) == n0 - 1, 'F~ does not have full column rank'
        Q = [i for i in range(R) if i not in P]
        FP = flint.fmpq_mat(n0 - 1, n0 - 1, [F[r][k] for r in P for k in range(n0 - 1)])
        detFP = FP.det()
        FPinv = FP.inv()
        FQ = flint.fmpq_mat(len(Q), n0 - 1, [F[r][k] for r in Q for k in range(n0 - 1)])
        Xm = FQ * FPinv                     # N x (n0-1)
        kappa_sign = perm_sign(P + Q) * (1 if detFP > 0 else -1)
        G = []
        for qi, q in enumerate(Q):
            row = [flint.fmpq(0)] * R
            row[q] = flint.fmpq(1)
            for pi, p in enumerate(P):
                row[p] = -Xm[qi, pi]
            den = 1
            for v in row:
                den = den * int(v.q) // gcd(den, int(v.q))
            irow = [int(v * den) for v in row]
            g = 0
            for v in irow:
                g = gcd(g, v)
            irow = [v // g for v in irow]
            G.append(irow)
        if kappa_sign < 0:
            G[0] = [-v for v in G[0]]
        self.P, self.Q, self.G, self.kappa_sign = P, Q, G, kappa_sign
        self._cellpoly = {}
        self._vec = {}

    # ---------------------------------------------------------------------------- domain
    def cells(self):
        b, n0, N = self.b, self.n0, self.N
        out = []
        for cs in combinations_with_replacement(range(b, b + n0 + N - 1), N):
            if all(cs[r] <= b + n0 + r - 1 for r in range(N)):     # r is 0-based: c_{r+1} <= b+n0+r-1
                out.append(cs)
        return out

    # ---------------------------------------------------------------------------- polynomials
    def cell_polys(self, c):
        if c not in self._cellpoly:
            pieces = [mt(self.b + 1 + i, c) for i in range(self.R)]
            gs = []
            for row in self.G:
                p = flint.fmpz_poly([])
                for coef, piece in zip(row, pieces):
                    if coef:
                        p += coef * piece
                gs.append(p)
            self._cellpoly[c] = gs
        return self._cellpoly[c]

    def bern_vectors(self, iv):
        """Primitive integer Bernstein coefficient vectors (j = 0..d) of g on the interval iv=(c,num,L)."""
        if iv not in self._vec:
            c, num, L = iv
            d = self.d
            cols = [bern_int(scaled_leaf_poly(p, d, num, L), d) for p in self.cell_polys(c)]
            vecs = []
            for j in range(d + 1):
                v = [cols[i][j] for i in range(self.N)]
                g = 0
                for x in v:
                    g = gcd(g, x)
                if g > 1:
                    v = [x // g for x in v]
                vecs.append(tuple(v))
            self._vec[iv] = vecs
        return self._vec[iv]

    # ---------------------------------------------------------------------------- exact value
    def H_exact(self, x):
        """Unscaled H^{(mu,b)}_{n0-1}(x) at rational x (Fractions), straight from the definition."""
        b, R, n0 = self.b, self.R, self.n0
        rows = []
        for i in range(R):
            q = b + 1 + i
            row = []
            for k in range(n0 - 1):
                row.append(poly_eval(deriv(mt(q, b), k), Fraction(0)) / factorial(q - 1))
            for xr in x:
                row.append(M_exact(q, xr))
            rows.append(row)
        return frac_det(rows)

    def reduced_exact(self, x):
        """det[g(x_1)..g(x_N)] at rational x (scaled rows)."""
        cols = []
        for xr in x:
            xr = Fraction(xr)
            c = xr.numerator // xr.denominator
            t = xr - c
            cols.append([poly_eval(p, t) for p in self.cell_polys(c)])
        return frac_det([[cols[l][i] for l in range(self.N)] for i in range(self.N)])


# ---------------------------------------------------------------------------- leaf minors
def group_wedge(V, r, N):
    """All r x r minors det[V[j_1..j_r] restricted to rows T], j increasing, T an r-subset of rows.
    Returns (Js, Ts, W) with W an object array of shape (len(Js), len(Ts))."""
    D1 = len(V)
    Js = [(j,) for j in range(D1)]
    Ts = [(i,) for i in range(N)]
    W = np.empty((D1, N), dtype=object)
    for j in range(D1):
        for i in range(N):
            W[j, i] = V[j][i]
    for s in range(1, r):
        newTs = list(combinations(range(N), s + 1))
        tidx = {T: i for i, T in enumerate(Ts)}
        newJs = []
        rows = []
        for a, J in enumerate(Js):
            for j2 in range(J[-1] + 1, D1):
                v = V[j2]
                row = []
                for U in newTs:
                    acc = 0
                    for p, u in enumerate(U):
                        term = v[u] * W[a, tidx[U[:p] + U[p + 1:]]]
                        acc = acc + term if (p + s) % 2 == 0 else acc - term
                    row.append(acc)
                newJs.append(J + (j2,))
                rows.append(row)
        Js, Ts = newJs, newTs
        W = np.empty((len(rows), len(Ts)), dtype=object)
        for a, row in enumerate(rows):
            for i, v in enumerate(row):
                W[a, i] = v
    return Js, Ts, W


def leaf_minors(groups, N):
    """groups: list of (V, r) in column order.  Returns (vals, first0_masks) with vals a flat object
    array of all leaf minors det[beta_J] and first0_masks[g] a flat bool array (iota_1(g) == 0)."""
    state = np.empty((1, 1), dtype=object)
    state[0, 0] = 1
    Ss = [()]
    k = 0
    masks = []
    for (V, r) in groups:
        Js, Ts, W = group_wedge(V, r, N)
        gmask = np.array([J[0] == 0 for J in Js], dtype=bool)
        Us = list(combinations(range(N), k + r))
        sidx = {S: i for i, S in enumerate(Ss)}
        tidx = {T: i for i, T in enumerate(Ts)}
        P, Qn = state.shape[0], W.shape[0]
        new = np.empty((P * Qn, len(Us)), dtype=object)
        colsum = sum(range(k, k + r))
        for ui, U in enumerate(Us):
            acc = None
            for T in combinations(U, r):
                S = tuple(u for u in U if u not in T)
                if S not in sidx:
                    continue
                pos = sum(U.index(t) for t in T)
                term = np.multiply.outer(state[:, sidx[S]], W[:, tidx[T]]).reshape(-1)
                if (pos + colsum) % 2:
                    term = -term
                acc = term if acc is None else acc + term
            new[:, ui] = acc
        # masks: previous masks expand by Qn, new group mask tiles by P
        masks = [np.repeat(m, Qn) for m in masks] + [np.tile(gmask, P)]
        state, Ss, k = new, Us, k + r
    return state[:, 0], masks


def pattern_groups(pattern):
    """Split a pattern (tuple of intervals) into groups: list of (interval, start, size)."""
    out = []
    i = 0
    while i < len(pattern):
        j = i
        while j + 1 < len(pattern) and pattern[j + 1] == pattern[i]:
            j += 1
        out.append((pattern[i], i, j - i + 1))
        i = j + 1
    return out


def split_children(pattern, pos):
    """Children of splitting the group containing position pos (Theorem A order: k = r, ..., 0)."""
    grs = pattern_groups(pattern)
    for (iv, st, r) in grs:
        if st <= pos < st + r:
            c, num, L = iv
            left, right = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
            kids = []
            for kk in range(r, -1, -1):
                kids.append(pattern[:st] + (left,) * kk + (right,) * (r - kk) + pattern[st + r:])
            return kids
    raise ValueError


def center_point(pattern):
    x = []
    for (iv, st, r) in pattern_groups(pattern):
        c, num, L = iv
        a0 = Fraction(c) + Fraction(num, 2 ** L)
        h = Fraction(1, 2 ** L)
        for i in range(r):
            x.append(a0 + h * Fraction(i + 1, r + 1))
    return x


def test_leaf(item, pattern):
    """Returns (status, info): status in {'pass', 'neg', 'zero_face'}."""
    grs = pattern_groups(pattern)
    groups = [(item.bern_vectors(iv), r) for (iv, st, r) in grs]
    vals, masks = leaf_minors(groups, item.N)
    nneg = int(np.count_nonzero(vals < 0))
    nzero = int(np.count_nonzero(vals == 0))
    info = {'minors': int(vals.shape[0]), 'zero': nzero, 'neg': nneg}
    if nneg:
        return 'neg', info
    need = [gi for gi, (iv, st, r) in enumerate(grs) if iv[1] != 0]     # left end not an integer
    m = np.ones(vals.shape[0], dtype=bool)
    for gi in need:
        m &= masks[gi]
    if np.count_nonzero((vals > 0) & m):
        return 'pass', info
    return 'zero_face', info


def certify_item(item, maxlevel=MAXLEVEL, log=None):
    """Bernstein-subdivision certificate for one (C) item.  Returns a JSON-able dict."""
    tops = item.cells()
    trees = []
    tot = {'leaves': 0, 'minors': 0, 'zero_minors': 0, 'split_nodes': 0, 'maxlevel': 0}
    failures = []
    for top in tops:
        pattern = tuple((c, 0, 0) for c in top)
        code = []

        def rec(pat):
            st, info = test_leaf(item, pat)
            lvl = max(iv[2] for iv in pat)
            if st == 'pass':
                code.append(-1)
                tot['leaves'] += 1
                tot['minors'] += info['minors']
                tot['zero_minors'] += info['zero']
                tot['maxlevel'] = max(tot['maxlevel'], lvl)
                return True
            x = center_point(pat)
            h = item.H_exact(x)
            if h <= 0 or st == 'zero_face' or lvl >= maxlevel:
                failures.append({'top': list(top), 'pattern': [list(iv) for iv in pat], 'status': st,
                                 'center': [str(v) for v in x], 'H_center_sign': (h > 0) - (h < 0),
                                 'H_center': str(h) if h <= 0 else None})
                return False
            # split the group of lowest level (largest interval); ties: leftmost
            grs = pattern_groups(pat)
            best = min(grs, key=lambda g: (g[0][2], g[1]))
            code.append(best[1])
            tot['split_nodes'] += 1
            for kid in split_children(pat, best[1]):
                if not rec(kid):
                    return False
            return True
        ok = rec(pattern)
        trees.append(code)
        if log:
            log(f'  top {top}: {"ok" if ok else "FAIL"} nodes={len(code)}')
        if not ok:
            break
    return {'item': 'C', 'mu': item.mu, 'b': item.b, 'n0': item.n0, 'N': item.N, 'd': item.d,
            'G': item.G, 'pivot_rows': item.P, 'kappa_sign': item.kappa_sign, 'F': item.F,
            'tops': [list(t) for t in tops], 'trees': trees, 'pass': not failures and len(trees) == len(tops),
            'stats': tot, 'failures': failures}
