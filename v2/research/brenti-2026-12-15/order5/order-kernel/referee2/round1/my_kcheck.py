#!/usr/bin/env python3
"""Referee-2 independent checker for the order-kernel certificates (Theorem A).

Written by the referee from the mathematical definitions in MANUSCRIPT.md sections 1.4, 4.2-4.5
and the JSON format.  It does not import or copy any code from certifier/, checker/ or checker-c/.

Independent choices:
  * B-spline pieces from the truncated-power formula (F1), not from Cox-de Boor;
  * Bernstein coefficients on a dyadic interval by direct substitution u = (num+t)/2^L and the
    power-to-Bernstein formula, not by de Casteljau halving;
  * every Bernstein vector is checked against direct evaluation of M_q at 2 random rational t;
  * tree parsed recursively;
  * leaf minors by an exterior-algebra (wedge) recursion on numpy object arrays of Python ints,
    with the group constraint (strictly increasing indices inside each run of equal intervals)
    applied during the recursion; a random sample of minors per leaf is recomputed by a
    Fraction Gaussian elimination on the unscaled vectors.

Usage: python3 my_kcheck.py CERT.json [--part P/NP] [--identity N]
"""
import sys, json, random
from fractions import Fraction as Fr
from math import comb, factorial, gcd
from itertools import combinations, combinations_with_replacement
import numpy as np


def tp_piece(q, c):
    """Power coefficients in u of M_q(c+u), u in [0,1), from (F1)."""
    deg = q - 1
    coef = [Fr(0)] * q
    if c < 0 or c >= q:
        return coef
    for i in range(0, min(c, q) + 1):          # (x-i)_+^{q-1} with x=c+u>=i  <=> i<=c
        sgn = -1 if i % 2 else 1
        w = Fr(sgn * comb(q, i), factorial(q - 1))
        # (c-i+u)^deg = sum_k C(deg,k) (c-i)^(deg-k) u^k ; for deg=0 this is 1
        for k in range(deg + 1):
            coef[k] += w * comb(deg, k) * (c - i) ** (deg - k)
    return coef


def M_direct(q, x):
    """M_q(x) by (F1) at a rational x, with (y)_+^0 = [y>=0]."""
    s = Fr(0)
    for i in range(q + 1):
        y = x - i
        if y >= 0:
            s += (-1) ** i * comb(q, i) * (y ** (q - 1) if q > 1 else 1)
    return s / factorial(q - 1)


def eulerian_table(N):
    E = {(0, 0): 1}
    for n in range(1, N + 1):
        for k in range(n + 1):
            E[(n, k)] = (k + 1) * E.get((n - 1, k), 0) + (n - k + 1) * E.get((n - 1, k - 1), 0)
    return E


def selftests():
    from itertools import permutations
    E = eulerian_table(16)
    for n in range(0, 8):                       # brute force descents
        cnt = [0] * (n + 1)
        for w in permutations(range(n + 1)):
            cnt[sum(1 for i in range(n) if w[i] > w[i + 1])] += 1
        assert cnt == [E[(n, k)] for k in range(n + 1)], n
    for N in range(0, 16):                      # L1 from the pieces
        for k in range(-2, N + 3):
            val = M_direct(N + 2, Fr(k + 1))
            pc = tp_piece(N + 2, k + 1)[0]      # left end of cell k+1
            assert val == pc
            assert factorial(N + 1) * val == E.get((N, k), 0), (N, k)
    rng = random.Random(7)
    for q in range(1, 14):                      # pieces agree with direct (F1)
        for c in range(-1, q + 1):
            p = tp_piece(q, c)
            for _ in range(3):
                u = Fr(rng.randrange(0, 997), 997)
                assert sum(a * u ** k for k, a in enumerate(p)) == M_direct(q, c + u)
    return 'selftests: descents n<=7, L1 N<=15 (k=-2..N+2), pieces q<=13 OK'


class Net:
    def __init__(self, m, a):
        self.m, self.a, self.D = m, a, a + m - 2
        self.piece = {(i, c): tp_piece(a + i, c) for i in range(m) for c in range(self.D + 1)}
        self.rat = {}
        self.intv = {}
        self.rng = random.Random(2026)

    def rational(self, iv):
        """(D+1) x m matrix of rational Bernstein coefficients on interval iv."""
        if iv in self.rat:
            return self.rat[iv]
        c, num, L = iv
        assert 0 <= num < 2 ** L and 0 <= c <= self.D
        D, m = self.D, self.m
        h = Fr(1, 2 ** L)
        off = Fr(num, 2 ** L)
        cols = [[None] * m for _ in range(D + 1)]
        for i in range(m):
            p = self.piece[(i, c)]
            # q(t) = p(off + h t), power coefficients in t
            qt = [Fr(0)] * (D + 1)
            for k, a in enumerate(p):
                if a == 0:
                    continue
                for r in range(k + 1):
                    qt[r] += a * comb(k, r) * off ** (k - r) * h ** r
            for j in range(D + 1):
                cols[j][i] = sum((Fr(comb(j, r), comb(D, r)) * qt[r] for r in range(j + 1)), Fr(0))
            # check against direct evaluation at two random rational t in [0,1)
            for _ in range(2):
                t = Fr(self.rng.randrange(0, 1009), 1009)
                bv = sum((comb(D, j) * t ** j * (1 - t) ** (D - j) * cols[j][i] for j in range(D + 1)), Fr(0))
                assert bv == M_direct(self.a + i, c + off + h * t), ('bernstein', iv, i, t)
        self.rat[iv] = cols
        return cols

    def ints(self, iv):
        if iv in self.intv:
            return self.intv[iv]
        out = []
        for v in self.rational(iv):
            den = 1
            for x in v:
                den = den * x.denominator // gcd(den, x.denominator)
            out.append([int(x * den) for x in v])        # den > 0
        arr = np.empty((self.D + 1, self.m), dtype=object)
        for j in range(self.D + 1):
            for i in range(self.m):
                arr[j, i] = out[j][i]
        self.intv[iv] = (arr, out)
        return self.intv[iv]


def wedge_minors(net, pat):
    """All det[b_J] for J strictly increasing inside groups; returns (values, Jlist-generator info)."""
    m, D = net.m, net.D
    subsets = {k: list(combinations(range(m), k)) for k in range(m + 1)}
    pos = {k: {S: n for n, S in enumerate(subsets[k])} for k in range(m + 1)}
    V0 = net.ints(pat[0])[0]
    W = [V0[:, r] for r in range(m)]                 # list over 1-subsets, each array (N,)
    lastj = np.arange(D + 1)
    tup = np.arange(D + 1).reshape(-1, 1)
    for l in range(1, m):
        V = net.ints(pat[l])[0]
        k = l + 1
        same = pat[l] == pat[l - 1]
        js = np.arange(D + 1)
        valid = (js[None, :] > lastj[:, None]) if same else np.ones((len(lastj), D + 1), dtype=bool)
        newW = []
        for S in subsets[k]:
            acc = None
            for r in S:
                sgn = -1 if sum(1 for s in S if s > r) % 2 else 1
                term = np.multiply.outer(W[pos[k - 1][tuple(x for x in S if x != r)]], V[:, r])
                if sgn < 0:
                    term = -term
                acc = term if acc is None else acc + term
            newW.append(acc[valid])
        W = newW
        jj = np.broadcast_to(js[None, :], valid.shape)[valid]
        oi = np.broadcast_to(np.arange(len(lastj))[:, None], valid.shape)[valid]
        tup = np.concatenate([tup[oi], jj.reshape(-1, 1)], axis=1)
        lastj = jj
    return W[0], tup


def det_fr(A):
    A = [list(r) for r in A]
    n = len(A)
    d = Fr(1)
    for i in range(n):
        p = next((r for r in range(i, n) if A[r][i] != 0), None)
        if p is None:
            return Fr(0)
        if p != i:
            A[i], A[p] = A[p], A[i]
            d = -d
        d *= A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            if f:
                for cc in range(i, n):
                    A[r][cc] -= f * A[i][cc]
    return d


def groups(pat):
    out, l = [], 0
    while l < len(pat):
        e = l
        while e < len(pat) and pat[e] == pat[l]:
            e += 1
        out.append((l, e))
        l = e
    return out


def split(pat, l):
    s, e = next((s, e) for s, e in groups(pat) if s <= l < e)
    c, num, L = pat[l]
    left, right = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
    r = e - s
    return [pat[:s] + (left,) * k + (right,) * (r - k) + pat[e:] for k in range(r, -1, -1)]


def ordered_ok(pat):
    for x, y in zip(pat, pat[1:]):
        if x == y:
            continue
        (c1, n1, L1), (c2, n2, L2) = x, y
        if Fr(c1) + Fr(n1 + 1, 2 ** L1) > Fr(c2) + Fr(n2, 2 ** L2):
            return False
    return True


def main():
    path = sys.argv[1]
    part, npart, nid = 0, 1, 0
    a = sys.argv[2:]
    while a:
        if a[0] == '--part':
            part, npart = map(int, a[1].split('/')); a = a[2:]
        elif a[0] == '--identity':
            nid = int(a[1]); a = a[2:]
        else:
            raise SystemExit('bad arg')
    print(selftests(), flush=True)
    cert = json.load(open(path))
    m, aa, D = cert['m'], cert['a'], cert['D']
    assert isinstance(m, int) and isinstance(aa, int) and D == aa + m - 2 and m >= 1 and aa >= 1
    tops = [tuple(t) for t in cert['tops']]
    assert tops == list(combinations_with_replacement(range(D + 1), m)), 'tops'
    assert len(tops) == comb(D + m, m) and len(cert['tree']) == len(tops)
    net = Net(m, aa)
    rng = random.Random(99 + part)
    stats = dict(leaves=0, minors=0, zero=0, allzero=0, maxL=0, splits=0, neg=0, spot=0, ident=0)
    minpos = None
    for ti, (cells, codes) in enumerate(zip(tops, cert['tree'])):
        if ti % npart != part:
            continue
        assert all(isinstance(x, int) and -1 <= x < m for x in codes)
        it = iter(codes)

        def visit(pat):
            code = next(it)
            assert ordered_ok(pat)
            if code >= 0:
                stats['splits'] += 1
                for ch in split(pat, code):
                    visit(ch)
                return
            vals, tup = wedge_minors(net, pat)
            expect = 1
            for s, e in groups(pat):
                expect *= comb(D + 1, e - s)
            assert len(vals) == expect == len(tup)
            nz = int(np.count_nonzero(vals == 0))
            nneg = int(np.count_nonzero(vals < 0))
            stats['leaves'] += 1
            stats['minors'] += len(vals)
            stats['zero'] += nz
            stats['neg'] += nneg
            stats['allzero'] += (nz == len(vals))
            stats['maxL'] = max(stats['maxL'], max(iv[2] for iv in pat))
            if nneg:
                print('NEGATIVE at', pat, flush=True)
            # spot checks: 4 random minors by Fraction elimination on unscaled vectors
            for _ in range(4):
                n = rng.randrange(len(vals))
                J = [int(x) for x in tup[n]]
                rows = [net.rational(pat[l])[J[l]] for l in range(m)]
                d = det_fr(rows)
                sc = Fr(1)
                for l in range(m):
                    iv_int = net.ints(pat[l])[1][J[l]]
                    rv = rows[l]
                    nzi = next((i for i in range(m) if rv[i] != 0), None)
                    if nzi is not None:
                        sc *= Fr(iv_int[nzi]) / rv[nzi]
                assert d * sc == vals[n], ('spot', pat, J)
                stats['spot'] += 1
        visit(tuple((c, 0, 0) for c in cells))
        rest = list(it)
        assert not rest, 'unconsumed codes in top %d' % ti
    print('m=%d a=%d part %d/%d: %s' % (m, aa, part, npart, stats), flush=True)
    print('RESULT', 'PASS' if stats['neg'] == 0 else 'FAIL', flush=True)


if __name__ == '__main__':
    main()
