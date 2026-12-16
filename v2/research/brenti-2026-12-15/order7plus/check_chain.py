r"""Independent checker for certs/chain_m{m}_a{a0}.json.  Shares no code with core.py / ect.py / hermite.py.

Different routes from the certifier:
  * B-spline pieces from the Cox-de Boor recursion on polynomial pieces (fmpq_poly), not truncated powers:
        P_1[0] = 1,   (q-1) P_q[j](t) = (j+t) P_{q-1}[j](t) + (q-j-t) P_{q-1}[j-1](t),   M_q(j+t) = P_q[j](t).
  * Wronskians: fraction-free Bareiss elimination over Q[t] (certifier: Laplace expansion over Z[t]).
  * Bernstein coefficients: b_j = sum_{k<=j} C(j,k)/C(n,k) a_k in Fractions, with a_k the Taylor coefficients of
    p(lo + h t), expanded with Fractions (certifier: integer reversal + Taylor shift).
  * Hermite items: NO projection.  Each leaf minor is the full (mu-1)x(mu-1) determinant
        det[ F | beta_{j_1}, ..., beta_{j_N} ],  F = (U_1(b), U_1'(b), ..., U_1^{(n0-2)}(b)) unscaled,
    computed column by column from the Pluecker coordinates of F (exterior-algebra route); the certifier used a
    projection to N x N minors and block Laplace by groups.
  * The domain decomposition (top cells) is re-enumerated from the definition of D and compared with the
    certificate; the subdivision trees are replayed from the certificate's codes.
The leaf acceptance rules are those stated in ect.py / hermite.py (Bernstein >= 0, a positive one, and the
strictness condition at non-integer left ends).

Usage: python3 -I -B check_chain.py certs/chain_m7_a11.json [--ect-only]
"""
import sys, json
from fractions import Fraction
from math import comb, factorial
from itertools import combinations, product
import numpy as np
import flint

T = flint.fmpq_poly([0, 1])
_P = {}


def piece(q, j):
    """M_q(j + t) as fmpq_poly (Cox-de Boor on pieces)."""
    key = (q, j)
    if key in _P:
        return _P[key]
    if j < 0 or j >= q:
        r = flint.fmpq_poly([])
    elif q == 1:
        r = flint.fmpq_poly([1])
    else:
        r = ((j + T) * piece(q - 1, j) + (q - j - T) * piece(q - 1, j - 1)) / (q - 1)
    _P[key] = r
    return r


def fr(v):
    return Fraction(int(v.p), int(v.q)) if isinstance(v, flint.fmpq) else Fraction(int(v))


def pdiff(p, k):
    for _ in range(k):
        p = p.derivative()
    return p


def peval(p, x):
    return fr(p(flint.fmpq(x.numerator, x.denominator)))


def bareiss_det(A):
    """Fraction-free determinant over Q[t] (entries fmpq_poly), with row pivoting."""
    A = [row[:] for row in A]
    n = len(A)
    sign = 1
    prev = flint.fmpq_poly([1])
    for p in range(n - 1):
        if A[p][p].is_zero():
            sw = next((i for i in range(p + 1, n) if not A[i][p].is_zero()), None)
            if sw is None:
                return flint.fmpq_poly([])
            A[p], A[sw] = A[sw], A[p]
            sign = -sign
        for i in range(p + 1, n):
            for j in range(p + 1, n):
                num = A[p][p] * A[i][j] - A[i][p] * A[p][j]
                qq, rr = divmod(num, prev)
                assert rr.is_zero()
                A[i][j] = qq
        prev = A[p][p]
    return sign * A[n - 1][n - 1]


def taylor_coeffs(p, lo, h):
    """Coefficients a_k (Fractions) of p(lo + h t) in powers of t."""
    c = [fr(v) for v in p.coeffs()]
    n = len(c) - 1
    out = [Fraction(0)] * (n + 1)
    # expand sum_i c_i (lo + h t)^i
    for i, ci in enumerate(c):
        if ci == 0:
            continue
        for k in range(i + 1):
            out[k] += ci * comb(i, k) * lo ** (i - k) * h ** k
    return out


def bernstein(p, n, lo, h):
    a = taylor_coeffs(p, lo, h)
    a = a + [Fraction(0)] * (n + 1 - len(a))
    assert len(a) == n + 1
    return [sum(Fraction(comb(j, k), comb(n, k)) * a[k] for k in range(j + 1)) for j in range(n + 1)]


# ------------------------------------------------------------------------------------------ ECT
def check_ect(item):
    mu, b = item['mu'], item['b']
    assert b >= mu + 1
    ks = [w['k'] for w in item['wronskians']]
    assert ks == list(range(1, mu + 1))
    leaves = 0
    for w in item['wronskians']:
        k = w['k']
        js = [p['j'] for p in w['pieces']]
        assert js == list(range(b))
        for prec in w['pieces']:
            j = prec['j']
            A = [[pdiff(piece(b + i, j), r) for i in range(k)] for r in range(k)]
            W = bareiss_det(A)
            n = W.degree()
            assert n == prec['degree'], (mu, b, k, j)
            code = prec['bernstein_code']
            pos = [0]

            def rec(lo, h):
                c = code[pos[0]]
                pos[0] += 1
                if c == '1':
                    return rec(lo, h / 2) and rec(lo + h / 2, h / 2)
                assert c == '0'
                bc = bernstein(W, n, lo, h)
                internal = (j + lo) > 0
                ok = all(v >= 0 for v in bc) and any(v > 0 for v in bc) and (not internal or bc[0] > 0)
                return ok
            ok = rec(Fraction(0), Fraction(1))
            assert pos[0] == len(code)
            if not ok:
                return False, f'W_{k} piece {j} leaf rejected'
            leaves += code.count('0')
    assert leaves == item['leaves']
    return True, f'{leaves} leaves'


# ------------------------------------------------------------------------------------------ Hermite
def wedge_minors(Fint, R, columns):
    """All minors det[F | columns] where columns is a list of (vectors, group_id); inside a group indices
    increase.  Returns (vals, idx) with idx[i] the index tuple of minor i (as numpy int array)."""
    k0 = len(Fint[0]) if Fint else 0
    subsets = list(combinations(range(R), k0))
    st = np.empty((1, len(subsets)), dtype=object)
    for si, S in enumerate(subsets):
        if k0 == 0:
            st[0, si] = 1
        else:
            m = flint.fmpz_mat(k0, k0, [Fint[r][c] for r in S for c in range(k0)])
            st[0, si] = int(m.det())
    idx = np.zeros((1, 0), dtype=np.int64)
    k = k0
    prev_group = None
    for (vecs, gid) in columns:
        D1 = len(vecs)
        Us = list(combinations(range(R), k + 1))
        sidx = {S: i for i, S in enumerate(subsets)}
        P = st.shape[0]
        # candidate pairs (state row, new index)
        rows = np.repeat(np.arange(P), D1)
        newj = np.tile(np.arange(D1), P)
        if gid == prev_group:
            keep = newj > idx[rows, -1]
            rows, newj = rows[keep], newj[keep]
        V = np.empty((D1, R), dtype=object)
        for j in range(D1):
            for r in range(R):
                V[j, r] = vecs[j][r]
        new = np.empty((len(rows), len(Us)), dtype=object)
        for ui, U in enumerate(Us):
            acc = None
            for pp, r in enumerate(U):
                S = U[:pp] + U[pp + 1:]
                term = V[newj, r] * st[rows, sidx[S]]
                if (pp + k) % 2:
                    term = -term
                acc = term if acc is None else acc + term
            new[:, ui] = acc
        idx = np.concatenate([idx[rows], newj[:, None]], axis=1)
        st, subsets, k, prev_group = new, Us, k + 1, gid
    assert k == R
    return st[:, 0], idx


class FullRoute:
    """Unprojected data of one (C) item: integer F (positive column scaling of the exact derivative columns)
    and integer Bernstein vectors of the full U_1 (positive scaling per vector) on dyadic intervals."""

    def __init__(self, mu, b, n0):
        from math import gcd
        self.mu, self.b, self.n0 = mu, b, n0
        self.N, self.R, self.d = mu - n0, mu - 1, b + mu - 2
        R = self.R
        Fq = []
        for i in range(R):
            q = b + 1 + i
            row = []
            for kk in range(n0 - 1):
                lft = peval(pdiff(piece(q, b - 1), kk), Fraction(1))
                rgt = peval(pdiff(piece(q, b), kk), Fraction(0))
                assert lft == rgt
                row.append(lft)
            Fq.append(row)
        Fint = [[None] * (n0 - 1) for _ in range(R)]
        for c in range(n0 - 1):
            den = 1
            for i in range(R):
                den = den * Fq[i][c].denominator // gcd(den, Fq[i][c].denominator)
            for i in range(R):
                Fint[i][c] = int(Fq[i][c] * den)
        self.Fint = Fint
        self._vec = {}

    def cells(self):
        b, n0, N, mu = self.b, self.n0, self.N, self.mu
        cells = []
        for cs in product(range(b, b + mu - 1), repeat=N):
            if all(cs[r] <= cs[r + 1] for r in range(N - 1)) and all(cs[r] + 1 <= b + n0 + (r + 1) - 1 for r in range(N)):
                cells.append(list(cs))
        return cells

    def vectors(self, iv):
        from math import gcd
        if iv not in self._vec:
            c, num, L = iv
            lo, h = Fraction(num, 2 ** L), Fraction(1, 2 ** L)
            comps = [bernstein(piece(self.b + 1 + i, c), self.d, lo, h) for i in range(self.R)]
            vecs = []
            for j in range(self.d + 1):
                v = [comps[i][j] for i in range(self.R)]
                den = 1
                for x in v:
                    den = den * x.denominator // gcd(den, x.denominator)
                vecs.append([int(x * den) for x in v])
            self._vec[iv] = vecs
        return self._vec[iv]


def check_hermite(item):
    mu, b, n0 = item['mu'], item['b'], item['n0']
    N = mu - n0
    R = mu - 1
    d = b + mu - 2
    assert b >= mu + 1 and 3 <= n0 <= mu - 1 and item['N'] == N
    fr_ = FullRoute(mu, b, n0)
    Fint = fr_.Fint
    cells = fr_.cells()
    tops = item['tops']
    assert sorted(map(tuple, tops)) == sorted(map(tuple, cells)) and len(set(map(tuple, tops))) == len(tops)
    assert len(item['trees']) == len(tops)
    vectors = fr_.vectors

    stats = {'leaves': 0, 'minors': 0, 'zero_minors': 0}

    def leaf_ok(pat):
        # groups
        grs = []
        for pos, iv in enumerate(pat):
            if grs and grs[-1][0] == iv:
                grs[-1][2] += 1
            else:
                grs.append([iv, pos, 1])
        cols = []
        for gi, (iv, st, r) in enumerate(grs):
            for _ in range(r):
                cols.append((vectors(iv), gi))
        vals, idx = wedge_minors(Fint, R, cols)
        stats['leaves'] += 1
        stats['minors'] += len(vals)
        stats['zero_minors'] += int(np.count_nonzero(vals == 0))
        if np.count_nonzero(vals < 0):
            return False
        mask = np.ones(len(vals), dtype=bool)
        for (iv, st, r) in grs:
            if iv[1] != 0:                        # left end not an integer: strictness at t_1 = 0
                mask &= idx[:, st] == 0
        return bool(np.count_nonzero((vals > 0) & mask))

    for top, code in zip(tops, item['trees']):
        pos = [0]

        def rec(pat):
            c = code[pos[0]]
            pos[0] += 1
            if c == -1:
                return leaf_ok(pat)
            # split the group containing position c; children k = r..0
            st = c
            while st > 0 and pat[st - 1] == pat[c]:
                st -= 1
            en = c
            while en + 1 < len(pat) and pat[en + 1] == pat[c]:
                en += 1
            r = en - st + 1
            cc, num, L = pat[c]
            lft, rgt = (cc, 2 * num, L + 1), (cc, 2 * num + 1, L + 1)
            for kk in range(r, -1, -1):
                kid = pat[:st] + (lft,) * kk + (rgt,) * (r - kk) + pat[en + 1:]
                if not rec(kid):
                    return False
            return True
        ok = rec(tuple((c, 0, 0) for c in top))
        assert pos[0] == len(code)
        if not ok:
            return False, f'top {top} rejected'
    for key in stats:
        assert stats[key] == item['stats'][key], (key, stats[key], item['stats'][key])
    return True, f'{stats}'


def main(fn, ect_only=False):
    cert = json.load(open(fn))
    m, a0 = cert['target']
    # the item list must be exactly the hypotheses of Corollary 5.1
    want = [('ECT', mu, a0 + m - mu, None) for mu in range(2, m + 1)] + \
           [('C', mu, a0 + m - mu, n0) for mu in range(4, m + 1) for n0 in range(3, mu)]
    have = [(it['item'], it['mu'], it['b'], it.get('n0')) for it in cert['items']]
    assert sorted(have, key=str) == sorted(want, key=str), 'item list differs from Corollary 5.1'
    assert all(a0 + m - mu >= mu + 1 for mu in range(1, m + 1))
    allok = True
    nchecked = {'ECT': 0, 'C': 0}
    for it in cert['items']:
        if it['item'] == 'C' and ect_only:
            state = 'NOT ATTEMPTED in this certificate' if it.get('not_attempted') else 'certificate says PASS'
            print(f'H^({it["mu"]},{it["b"]})_{it["n0"] - 1}: {state}; skipped here (see run_leafc.py route F)')
            continue
        if it.get('not_attempted'):
            name = f'ECT({it["mu"]},{it["b"]})' if it['item'] == 'ECT' else f'H^({it["mu"]},{it["b"]})_{it["n0"] - 1}'
            print(f'{name}: NOT ATTEMPTED in this certificate')
            allok = False
            continue
        if not it['pass']:
            print(f'item {it["item"]} mu={it["mu"]} b={it["b"]} n0={it.get("n0")}: certificate says FAIL')
            allok = False
            continue
        if it['item'] == 'ECT':
            try:
                ok, msg = check_ect(it)
            except (AssertionError, IndexError, KeyError) as e:
                ok, msg = False, f'malformed certificate ({type(e).__name__})'
            print(f'ECT({it["mu"]},{it["b"]}): {"OK" if ok else "REJECTED"} {msg}', flush=True)
            nchecked['ECT'] += ok
        else:
            try:
                ok, msg = check_hermite(it)
            except (AssertionError, IndexError, KeyError) as e:
                ok, msg = False, f'malformed certificate ({type(e).__name__})'
            print(f'H^({it["mu"]},{it["b"]})_{it["n0"] - 1}: {"OK" if ok else "REJECTED"} {msg}', flush=True)
            nchecked['C'] += ok
        allok &= ok
    nect = sum(1 for it in cert['items'] if it['item'] == 'ECT')
    nc = len(cert['items']) - nect
    verdict = ('ALL ECT ITEMS VERIFIED; (C) ITEMS NOT CHECKED BY THIS PROGRAM' if ect_only else 'ALL ITEMS VERIFIED') \
        if allok else 'NOT VERIFIED'
    print(f'verified here: {nchecked["ECT"]}/{nect} ECT items, {nchecked["C"]}/{nc} (C) items')
    print(f'CHECK chain ({m},{a0}): {verdict}')
    return allok


if __name__ == '__main__':
    sys.exit(0 if main(sys.argv[1], ect_only='--ect-only' in sys.argv) else 1)
