r"""Hypothesis (A_mu) of the a.e. chain: ECT(mu, b), b >= mu+1 (GLUING.md Definition 1.4):
    W_k := W(M_b, ..., M_{b+k-1}) > 0 at every point of (0, b),  k = 1..mu.

Certifier (this file).  For every unit piece [j, j+1], j = 0..b-1, with t = x - j:
  * piece polynomials: S_k(t) := prod_{i<k} (b+i-1)! * W_k(j+t) in Z[t]; all k = 1..mu at once as the
    leading principal minors of the mu x mu matrix [d^r/dt^r piece(b+i, j)]_{r,i}, by fraction-free Bareiss
    over Z[t] without pivoting (Laplace expansion as fallback when a pivot vanishes identically).
  * Bernstein positivity: the scaled integer Bernstein coefficients of S_k on a dyadic interval
    [l, r) of [0,1] (degree n = deg S_k).  A leaf is accepted iff all coefficients are >= 0, one is > 0
    (=> S_k > 0 on the open (l, r)), and, if the left end l is a point of (0, b), the first coefficient,
    which is a positive multiple of W_k(l), is > 0.  A rejected leaf is split in halves (up to MAXLEVEL).
    The leaves of all pieces partition (0, b) (the piece [0,1) contributes (0, r) for its first leaf).
  * exact knot values: for every interior knot x = j (1 <= j <= b-1), the value from the left piece at
    t = 1 equals the value from the right piece at t = 0, and it is > 0 (continuity of W_k: b >= mu+1).
  W_k is continuous on R because b >= mu+1, so accepted leaves + knot values give W_k > 0 on (0, b).

Failure handling: an exact rational point x in (0, b) with W_k(x) <= 0 is searched for on the failing
piece (grid t = i/1024) and its value is recomputed by an independent evaluator (Cox-de Boor values and the
B-spline derivative formula, Fraction Gaussian elimination), which must agree exactly.

The certificate format of one item is the one read by ../order7plus/check_chain.py (check_ect):
  {'item': 'ECT', 'mu', 'b', 'pass', 'leaves', 'wronskians': [{'k', 'leaves', 'pass', 'pieces': [
      {'j', 'degree', 'bernstein_code' ('1' = split, '0' = leaf, preorder), 'bernstein_ok', ...}]}]}
"""
from fractions import Fraction
from math import factorial
import flint
from bsp import (dpiece, bareiss_leading_minors, laplace_det, scaled_interval_poly, bernstein_scaled,
                 peval, dM_cdb, frac_gauss_det)

MAXLEVEL = 12


def wronsk_pieces(b, mu, j):
    """[S_1, ..., S_mu] on piece j (see module docstring)."""
    A = [[dpiece(b + i, j, r) for i in range(mu)] for r in range(mu)]
    mins = bareiss_leading_minors(A)
    if mins is None:
        mins = [laplace_det(lambda r, i: A[r][i], k) for k in range(1, mu + 1)]
    return mins


def scale(b, k):
    s = 1
    for i in range(k):
        s *= factorial(b + i - 1)
    return s


def W_indep(b, k, x):
    """Independent exact W_k(x) = det[M_{b+i}^{(r)}(x)]_{r,i<k} (Cox-de Boor + derivative formula)."""
    rows = [[dM_cdb(b + i, r, x) for i in range(k)] for r in range(k)]
    return frac_gauss_det(rows)


def bern_tree(p, n, need_left0, maxlevel=MAXLEVEL):
    """Certify p > 0 on (0,1) (and p(0) > 0 if need_left0) by dyadic Bernstein leaves.
    Returns (ok, code, leaves, maxlevel_used, witness) where witness is a Fraction t in [0,1) with
    p(t) <= 0 when one was met exactly at a leaf's left end, else None."""
    code = []
    st = {'leaves': 0, 'maxL': 0}
    wit = []

    def rec(num, L):
        Q = scaled_interval_poly(p, n, num, L)
        beta = bernstein_scaled(Q, n)
        need0 = num > 0 or need_left0
        if all(c >= 0 for c in beta) and any(c > 0 for c in beta) and (not need0 or beta[0] > 0):
            code.append('0')
            st['leaves'] += 1
            st['maxL'] = max(st['maxL'], L)
            return True
        if need0 and beta[0] <= 0:                    # beta[0] = 2^{Ln} p(num/2^L): exact value at the left end
            wit.append(Fraction(num, 2 ** L))
            return False
        if L >= maxlevel:
            return False
        code.append('1')
        return rec(2 * num, L + 1) and rec(2 * num + 1, L + 1)
    ok = rec(0, 0)
    return ok, ''.join(code), st['leaves'], st['maxL'], (wit[0] if wit else None)


def ect_item(mu, b, maxlevel=MAXLEVEL, find_witness=True):
    assert b >= mu + 1, 'ECT(mu,b) is defined only for b >= mu+1'
    polys = [wronsk_pieces(b, mu, j) for j in range(b)]          # polys[j][k-1]
    out = {'item': 'ECT', 'mu': mu, 'b': b, 'wronskians': [], 'pass': True}
    for k in range(1, mu + 1):
        wk = {'k': k, 'pieces': [], 'pass': True}
        for j in range(b):
            p = polys[j][k - 1]
            rec = {'j': j}
            if p.is_zero():
                rec.update(degree=-1, bernstein_ok=False, note='zero polynomial')
                wk['pass'] = False
                wk['pieces'].append(rec)
                continue
            n = p.degree()
            ok, code, leaves, maxL, wit = bern_tree(p, n, need_left0=(j >= 1), maxlevel=maxlevel)
            rec.update(degree=n, bernstein_code=code, bernstein_ok=ok, bernstein_leaves=leaves,
                       bernstein_maxlevel=maxL)
            if j >= 1:
                left = peval(polys[j - 1][k - 1], 1)
                right = peval(p, 0)
                rec['knot_equal'] = (left == right)
                rec['knot_sign'] = (right > 0) - (right < 0)
                ok = ok and left == right and right > 0
            rec['piece_ok'] = ok
            if not ok:
                wk['pass'] = False
                if find_witness:
                    rec['witness'] = witness(b, k, j, p, wit)
            wk['pieces'].append(rec)
        wk['leaves'] = sum(r.get('bernstein_leaves', 0) for r in wk['pieces'])
        out['pass'] &= wk['pass']
        out['wronskians'].append(wk)
    out['leaves'] = sum(w['leaves'] for w in out['wronskians'])
    return out


def witness(b, k, j, p, wit=None):
    """An exact rational x in (0, b) on piece j with W_k(x) <= 0, recomputed independently; or None."""
    cands = []
    if wit is not None:
        cands.append(wit)
    best = None
    for den in (64, 1024):
        for num in range(0 if j >= 1 else 1, den):
            t = Fraction(num, den)
            v = peval(p, t)
            if best is None or v < best[0]:
                best = (v, t)
        if best[0] <= 0:
            break
    cands.append(best[1])
    for t in cands:
        v = peval(p, t)
        if v <= 0:
            x = j + t
            val = W_indep(b, k, x)
            assert val * scale(b, k) == v, 'independent evaluator disagrees'
            return {'x': str(x), 'W_k(x)': str(val), 'sign': (val > 0) - (val < 0),
                    'independent_evaluator_agrees': True}
    return None


def sample_item(mu, b, den=64):
    """Exact sampling (no certification): min over the grid x = j + i/den in (0,b) of each W_k, scaled.
    Returns list of (k, sign_of_min, x_at_min) and the independent value at the first nonpositive point."""
    polys = [wronsk_pieces(b, mu, j) for j in range(b)]
    grid = [flint.fmpq(i, den) for i in range(den)]
    res = []
    for k in range(1, mu + 1):
        best = None
        for j in range(b):
            p = polys[j][k - 1]
            for i in range(0 if j >= 1 else 1, den):
                v = p(grid[i])                                   # exact (fmpq)
                if best is None or v < best[0]:
                    best = (v, j + Fraction(i, den))
        res.append((k, (best[0] > 0) - (best[0] < 0), best[1]))
    return res


if __name__ == '__main__':
    import sys, json
    mu, b = int(sys.argv[1]), int(sys.argv[2])
    r = ect_item(mu, b)
    fails = [(w['k'], p['j'], p.get('witness')) for w in r['wronskians'] for p in w['pieces'] if not p['piece_ok']]
    print(json.dumps({'mu': mu, 'b': b, 'pass': r['pass'], 'leaves': r['leaves'], 'fails': fails[:3]}))
