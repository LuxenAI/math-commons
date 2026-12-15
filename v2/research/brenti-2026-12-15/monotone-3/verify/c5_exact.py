"""Critic check of claim C5 (weakest step: cited, not re-proved, previously
exactly certified only for r=n-1<=6).

Statement checked, for each order r in R_RANGE:
    D_r(t) := det[ M_r(t_k - j) ]_{j,k=0..2} >= 0   for all real t0 <= t1 <= t2.
Since D_{n,c}(t) = det[M_r(x_j - t_k)] = det[M_r(t_k - s_j)] with s_j = s_0 + j
(symmetry M_r(y)=M_r(r-y), r>=2), D_{n,c}(t) = D_r(t - s_0); so this covers
every c for n = r+1.

Method (independent of the run's code and of the other checkers):
 * M_r pieces built by repeated exact integration from M_1 = 1_[0,1)
   (not the Irwin-Hall formula); scaled by (r-1)! to integers.
 * Pieces cross-checked against the Irwin-Hall closed form at random rationals.
 * Support: t_k < 0 or t_k > r+2 gives a zero column. Remaining region is the
   union of closed cells a+[0,1]^3, 0<=a0<=a1<=a2<=r+1 (M_r continuous, r>=2).
 * On each cell D is a polynomial; divide exactly by (u_j-u_i) for a_i=a_j
   (antisymmetry; remainder checked 0). Quotient is symmetric in the tied
   variables, so Q>=0 on [0,1]^3 suffices.
 * Q>=0 on [0,1]^3 by exact integer tensor-Bernstein coefficients with
   adaptive dyadic bisection. A negative Bernstein coefficient at a box vertex
   is a genuine negative value (reported as FAIL).
 * Negative controls: row-reversed D (det negated) must be rejected for every r;
   a polynomial positive at all corners but negative inside must be rejected.
"""
import sys, time, random
from fractions import Fraction as F
from math import comb, factorial
import numpy as np

def bspline_pieces(rmax):
    # piece[q][a] = list of Fraction coeffs (low->high) of u -> M_q(a+u), u in [0,1]
    piece = {1: {0: [F(1)]}}
    for q in range(2, rmax + 1):
        piece[q] = {}
        for a in range(q):
            # M_q(a+u) = int_{a+u-1}^{a+u} M_{q-1} = int_u^1 P_{a-1}(s)ds + int_0^u P_a(s)ds
            res = [F(0)] * (q)
            if a - 1 >= 0 and a - 1 < q - 1:
                p = piece[q - 1][a - 1]
                # int_u^1 p = I(1) - I(u)
                I = [F(0)] + [c / (m + 1) for m, c in enumerate(p)]
                tot = sum(I)
                res[0] += tot
                for m, c in enumerate(I):
                    res[m] -= c
            if a < q - 1:
                p = piece[q - 1][a]
                I = [F(0)] + [c / (m + 1) for m, c in enumerate(p)]
                for m, c in enumerate(I):
                    res[m] += c
            piece[q][a] = res
    return piece

def irwin_hall(q, x):
    if x < 0 or x >= q:
        return F(0)
    s = F(0)
    for j in range(int(x) + 1):
        s += (-1) ** j * comb(q, j) * (x - j) ** (q - 1)
    return s / factorial(q - 1)

def peval(p, x):
    s = F(0)
    for c in reversed(p):
        s = s * x + c
    return s

def divide_pair(T, i, j):
    """Exactly divide trivariate tensor T (numpy object array) by (u_j - u_i)."""
    # move axes so that j is axis 0 and i is axis 1
    order = [j, i] + [k for k in range(3) if k not in (i, j)]
    A = np.transpose(T, order).copy()
    dj = A.shape[0] - 1
    if dj < 1:
        raise ValueError("cannot divide")
    # polynomial in u_j with coefficients polys in (u_i, u_other): A[m] (shape di+1, do+1)
    # root u_j = u_i : synthetic division. q_{m-1} = A[m] + u_i*q_m
    di1, do1 = A.shape[1], A.shape[2]
    Q = [None] * dj
    cur = np.zeros((di1 + dj, do1), dtype=object); cur[:] = 0
    prev = None
    for m in range(dj, 0, -1):
        c = np.zeros((di1 + dj, do1), dtype=object); c[:] = 0
        c[:di1, :] += A[m]
        if prev is not None:
            c[1:, :] += prev[:-1, :]
            if any(v != 0 for v in prev[-1, :]):
                raise ValueError("overflow in division")
        Q[m - 1] = c
        prev = c
    # remainder = A[0] + u_i*q_0 must be 0
    rem = np.zeros((di1 + dj, do1), dtype=object); rem[:] = 0
    rem[:di1, :] += A[0]
    rem[1:, :] += prev[:-1, :]
    if any(v != 0 for v in rem.flat) or any(v != 0 for v in prev[-1, :]):
        raise ValueError("nonzero remainder")
    Qa = np.array(Q, dtype=object)  # shape (dj, di1+dj, do1)
    # trim trailing zero layers in axis 1
    while Qa.shape[1] > 1 and all(v == 0 for v in Qa[:, -1, :].flat):
        Qa = Qa[:, :-1, :]
    inv = np.argsort(order)
    return np.transpose(Qa, inv).copy()

def trim(T):
    for ax in range(3):
        while T.shape[ax] > 1:
            sl = [slice(None)] * 3; sl[ax] = -1
            if all(v == 0 for v in T[tuple(sl)].flat):
                sl[ax] = slice(0, T.shape[ax] - 1)
                T = T[tuple(sl)]
            else:
                break
    return T

_bern_cache = {}
def bern_matrix(d):
    if d not in _bern_cache:
        M = np.zeros((d + 1, d + 1), dtype=object); M[:] = 0
        for J in range(d + 1):
            for I in range(J + 1):
                M[J, I] = (factorial(J) // factorial(J - I)) * factorial(d - I)
        _bern_cache[d] = M
    return _bern_cache[d]

def shift_matrix(d, p, L):
    # coefficients of g(v) = sum_I c_I (p+v)^I 2^{L(d-I)}  (u = (p+v)/2^L)
    S = np.zeros((d + 1, d + 1), dtype=object); S[:] = 0
    for I in range(d + 1):
        for m in range(I + 1):
            S[m, I] = comb(I, m) * p ** (I - m) * 2 ** (L * (d - I))
    return S

def apply_axis(T, M, ax):
    R = np.tensordot(M, T, axes=([1], [ax]))
    return np.moveaxis(R, 0, ax)

def bernstein(T, box):
    # box: tuple of (p, L) per axis: interval [p/2^L, (p+1)/2^L]
    for ax in range(3):
        d = T.shape[ax] - 1
        p, L = box[ax]
        if L > 0 or p != 0:
            T = apply_axis(T, shift_matrix(d, p, L), ax)
        T = apply_axis(T, bern_matrix(d), ax)
    return T

def certify(T, maxdepth=10):
    """Return ('ok', nboxes, depth) or ('neg', box) or ('undecided', box)."""
    stack = [((0, 0), (0, 0), (0, 0))]
    nboxes, maxd = 0, 0
    while stack:
        box = stack.pop()
        B = bernstein(T, box)
        mn = min(B.flat)
        if mn >= 0:
            nboxes += 1
            maxd = max(maxd, max(L for _, L in box))
            continue
        # vertex coefficients are exact values at box corners
        d = [s - 1 for s in B.shape]
        for c0 in (0, d[0]):
            for c1 in (0, d[1]):
                for c2 in (0, d[2]):
                    if B[c0, c1, c2] < 0:
                        return ('neg', box)
        # split widest axis
        ax = min(range(3), key=lambda k: (box[k][1], -d[k]))
        p, L = box[ax]
        if L >= maxdepth:
            return ('undecided', box)
        for h in (0, 1):
            nb = list(box); nb[ax] = (2 * p + h, L + 1)
            stack.append(tuple(nb))
    return ('ok', nboxes, maxd)

def cell_poly(P, r, a, rowperm=(0, 1, 2)):
    # f_j on cell a_k: P[r][a_k - j] if 0 <= a_k - j <= r-1 else 0
    def f(j, ak):
        idx = ak - j
        if 0 <= idx <= r - 1:
            return P[idx]
        return None
    T = np.zeros((r, r, r), dtype=object); T[:] = 0
    from itertools import permutations
    for perm in permutations(range(3)):
        # term prod_k f_{perm(k)}(u_k), sign(perm)
        sgn = 1
        for x in range(3):
            for y in range(x + 1, 3):
                if perm[x] > perm[y]:
                    sgn = -sgn
        fs = [f(rowperm[perm[k]], a[k]) for k in range(3)]
        if any(x is None for x in fs):
            continue
        o = np.multiply.outer(np.multiply.outer(np.array(fs[0], dtype=object),
                                                np.array(fs[1], dtype=object)),
                              np.array(fs[2], dtype=object))
        T = T + sgn * o
    return T

_rng = random.Random(7)
npts = [0]
def run_r(r, pieces, rowperm=(0, 1, 2), verbose=True):
    sc = factorial(r - 1)
    P = []
    for a in range(r):
        coeffs = [c * sc for c in pieces[r][a]]
        assert all(c.denominator == 1 for c in coeffs)
        P.append([int(c) for c in coeffs])
    cells = [(a0, a1, a2) for a0 in range(r + 2) for a1 in range(a0, r + 2) for a2 in range(a1, r + 2)]
    nzero = nbox = maxdep = 0
    sw_viol = 0
    for a in cells:
        T = cell_poly(P, r, a, rowperm)
        if all(v == 0 for v in T.flat):
            nzero += 1
            continue
        # Schoenberg-Whitney sanity: nonzero cell should satisfy 0 <= a_k - k <= r-1
        if not all(0 <= a[k] - k <= r - 1 for k in range(3)):
            sw_viol += 1
        divs = []
        for (i, j) in [(0, 1), (0, 2), (1, 2)]:
            if a[i] == a[j]:
                T = trim(divide_pair(T, i, j)); divs.append((i, j))
        T = trim(T)
        if rowperm == (0, 1, 2):
            # end-to-end check at a random ordered interior point of the cell:
            # (r-1)!^3 * det[M_r(t_k - j)] (Irwin-Hall, direct) == Q(u) * prod(u_j-u_i)
            u = [F(_rng.randrange(1, 1000), 1000) for _ in range(3)]
            for (i, j) in divs:
                if u[i] > u[j]:
                    u[i], u[j] = u[j], u[i]
            if a[0] == a[1] == a[2]:
                u.sort()
            tt = [a[k] + u[k] for k in range(3)]
            m = [[irwin_hall(r, tt[k] - j) * sc for k in range(3)] for j in range(3)]
            dd = (m[0][0]*(m[1][1]*m[2][2]-m[1][2]*m[2][1]) - m[0][1]*(m[1][0]*m[2][2]-m[1][2]*m[2][0])
                  + m[0][2]*(m[1][0]*m[2][1]-m[1][1]*m[2][0]))
            qv = F(0)
            for idx, c in np.ndenumerate(T):
                if c:
                    qv += c * u[0] ** idx[0] * u[1] ** idx[1] * u[2] ** idx[2]
            for (i, j) in divs:
                qv *= (u[j] - u[i])
            assert qv == dd, ("end-to-end mismatch", r, a)
            npts[0] += 1
        res = certify(T)
        if res[0] != 'ok':
            return ('FAIL', a, res)
        nbox += res[1]; maxdep = max(maxdep, res[2])
    return ('PASS', len(cells), nzero, nbox, maxdep, sw_viol)

def main():
    rmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    t0 = time.time()
    pieces = bspline_pieces(rmax)
    # cross-check pieces vs Irwin-Hall at random rationals
    rng = random.Random(20261215)
    for q in range(2, rmax + 1):
        for _ in range(40):
            x = F(rng.randrange(0, q * 997), 997)
            a = int(x)
            assert peval(pieces[q][a], x - a) == irwin_hall(q, x), (q, x)
    print(f"pieces vs Irwin-Hall: OK for q<=  {rmax}", flush=True)
    # cross-check cell polynomial against direct evaluation at random points
    for r in range(2, min(rmax, 9) + 1):
        sc = factorial(r - 1)
        for _ in range(30):
            ts = sorted(F(rng.randrange(-200, (r + 3) * 200), 200) for _ in range(3))
            direct = np.array([[irwin_hall(r, ts[k] - j) for k in range(3)] for j in range(3)], dtype=object)
            dd = (direct[0,0]*(direct[1,1]*direct[2,2]-direct[1,2]*direct[2,1])
                  - direct[0,1]*(direct[1,0]*direct[2,2]-direct[1,2]*direct[2,0])
                  + direct[0,2]*(direct[1,0]*direct[2,1]-direct[1,1]*direct[2,0]))
            assert dd >= 0, (r, ts, dd)
    print("random direct evaluations of D (r<=9): all >= 0", flush=True)
    # soundness control for the prover
    T = np.zeros((3, 1, 1), dtype=object); T[:] = 0
    # (v-1/3)^2 - 1/100 scaled by 900: 900v^2 - 600v + 91
    T[0, 0, 0], T[1, 0, 0], T[2, 0, 0] = 91, -600, 900
    res = certify(T)
    print("prover control (v-1/3)^2-1/100:", res[0], "(must not be ok)", flush=True)
    assert res[0] != 'ok'
    T2 = np.zeros((1, 3, 1), dtype=object); T2[:] = 0
    T2[0, 0, 0], T2[0, 1, 0], T2[0, 2, 0] = 26, -100, 100   # 100[(v-1/2)^2+1/100]
    res2 = certify(T2)
    print("prover control (v-1/2)^2+1/100 (needs subdivision):", res2, flush=True)
    assert res2[0] == 'ok' and res2[2] > 0
    allok = True
    for r in range(2, rmax + 1):
        ts = time.time()
        out = run_r(r, pieces)
        neg = run_r(r, pieces, rowperm=(2, 1, 0))
        print(f"r={r:2d} (n={r+1:2d}): {out}  | row-reversed control: {neg[0]} {neg[2][0] if neg[0]=='FAIL' else ''}  [{time.time()-ts:.1f}s]", flush=True)
        if out[0] != 'PASS' or neg[0] != 'FAIL':
            allok = False
    print("end-to-end point checks passed:", npts[0])
    print("ALL PASS" if allok else "SOME FAILURE", f"total {time.time()-t0:.1f}s")

if __name__ == '__main__':
    main()
