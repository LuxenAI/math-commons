"""Referee's own exact re-check of an order-kernel certificate (standard library only).

python3 -I -B ref_cert.py CERT.json [--part P/NP]

Independent of check.py / verify.py: B-spline pieces by exact integration (refcore),
Bernstein coefficients by substitution + power->Bernstein, validated by interpolation at
D+1 points (which proves equality of the degree-<=D polynomials), minors by a prefix
exterior recursion over row bitmasks.  Also checks: tops == all nondecreasing cell tuples,
preorder parse consumed exactly, intervals ordered/equal at every node, and leaf coverage by
random point location (each random ordered point lies in exactly one leaf region).
"""
import sys, json, random
from fractions import Fraction as Fr
from math import comb, gcd
from itertools import combinations_with_replacement
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from refcore import PIECE, peval, M, det_bareiss


def bern_vectors(m, a, D, iv):
    """integer column vectors b_j (j=0..D), each a positive multiple of the Bernstein
    coefficient vector of f=(M_a..M_{a+m-1}) on interval iv=(c,num,L)."""
    c, num, L = iv
    h = Fr(1, 2 ** L)
    x0 = Fr(num, 2 ** L)
    rows = []
    for i in range(m):
        p = PIECE[a + i].get(c, [Fr(0)])
        # g(t) = p(x0 + h t): power coeffs in t
        g = [Fr(0)] * (D + 1)
        for k, ck in enumerate(p):
            for r in range(k + 1):
                g[r] += ck * comb(k, r) * x0 ** (k - r) * h ** r
        b = [sum((Fr(comb(j, r), comb(D, r)) * g[r] for r in range(j + 1)), Fr(0)) for j in range(D + 1)]
        # validate: Bernstein form == g at D+1 distinct points  => identical polynomials
        for z in range(D + 1):
            t = Fr(z, D + 1) + Fr(1, 7 * (D + 1))
            bv = sum((comb(D, j) * t ** j * (1 - t) ** (D - j) * b[j] for j in range(D + 1)), Fr(0))
            assert bv == peval(g, t)
            # and g is really M_{a+i} at x = c + x0 + h t
            assert peval(g, t) == M(a + i, c + x0 + h * t)
        rows.append(b)
    cols = []
    for j in range(D + 1):
        v = [rows[i][j] for i in range(m)]
        den = 1
        for x in v:
            den = den * x.denominator // gcd(den, x.denominator)
        w = [int(x * den) for x in v]
        g = 0
        for x in w:
            g = gcd(g, abs(x))
        if g > 1:
            w = [x // g for x in w]
        cols.append(tuple(w))
    return cols


def leaf_minors(m, D, pat, colsof):
    """enumerate det[b_J] for J strictly increasing inside groups; return (count, nneg, nzero, min)"""
    full = (1 << m) - 1
    # states: list of (lastj, dict mask->minor) after k columns
    states = [(-1, {0: 1})]
    for l in range(m - 1):
        cols = colsof[pat[l]]
        same = l > 0 and pat[l] == pat[l - 1]
        new = []
        for (lj, dm) in states:
            for j in range(lj + 1 if same else 0, D + 1):
                v = cols[j]
                nd = {}
                for mask, val in dm.items():
                    if val == 0:
                        continue
                    # add row t not in mask; new col is the (l)-th column (0-based), Laplace along it
                    for t in range(m):
                        bit = 1 << t
                        if mask & bit or v[t] == 0:
                            continue
                        T = mask | bit
                        pos = bin(T & (bit - 1)).count('1')   # position of row t in sorted T
                        sgn = -1 if (pos + l) & 1 else 1
                        nd[T] = nd.get(T, 0) + sgn * v[t] * val
                new.append((j, nd))
        states = new
    lastcols = colsof[pat[m - 1]]
    lsame = m > 1 and pat[m - 1] == pat[m - 2]
    cnt = nneg = nzero = 0
    mn = None
    for (lj, dm) in states:
        w = []
        for t in range(m):
            pos = t
            sgn = -1 if (pos + m - 1) & 1 else 1
            w.append(sgn * dm.get(full & ~(1 << t), 0))
        start = lj + 1 if lsame else 0
        if m == 1:
            start = 0
        for j in range(start, D + 1):
            v = lastcols[j]
            d = sum(w[t] * v[t] for t in range(m))
            cnt += 1
            if d < 0:
                nneg += 1
            elif d == 0:
                nzero += 1
            if mn is None or d < mn:
                mn = d
    return cnt, nneg, nzero, mn


def children(pat, l):
    c, num, L = pat[l]
    lo, hi = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
    s = l
    while s > 0 and pat[s - 1] == pat[l]:
        s -= 1
    e = l + 1
    while e < len(pat) and pat[e] == pat[l]:
        e += 1
    r = e - s
    return [pat[:s] + (lo,) * k + (hi,) * (r - k) + pat[e:] for k in range(r, -1, -1)]


def ivbounds(iv):
    c, num, L = iv
    return Fr(c) + Fr(num, 2 ** L), Fr(c) + Fr(num + 1, 2 ** L)


def ordered_ok(pat):
    for x, y in zip(pat, pat[1:]):
        if x != y and not ivbounds(x)[1] <= ivbounds(y)[0]:
            return False
    return True


def leaves_of(m, top, codes):
    stack = [tuple((c, 0, 0) for c in top)]
    pos = 0
    out = []
    while stack:
        pat = stack.pop()
        assert ordered_ok(pat)
        code = codes[pos]
        pos += 1
        if code == -1:
            out.append(pat)
        else:
            assert isinstance(code, int) and 0 <= code < m
            for ch in reversed(children(pat, code)):
                stack.append(ch)
    assert pos == len(codes)
    return out


def main():
    path = sys.argv[1]
    part, npart = 0, 1
    if len(sys.argv) > 3 and sys.argv[2] == '--part':
        part, npart = map(int, sys.argv[3].split('/'))
    cert = json.load(open(path))
    m, a, D = cert['m'], cert['a'], cert['D']
    assert D == a + m - 2
    tops = [tuple(t) for t in cert['tops']]
    assert tops == list(combinations_with_replacement(range(D + 1), m))
    assert len(cert['tree']) == len(tops)
    colsof = {}
    allleaves = []
    for ti, (top, codes) in enumerate(zip(tops, cert['tree'])):
        lv = leaves_of(m, top, codes)
        if ti % npart == part:
            allleaves.extend(lv)
    # coverage sanity by random point location (only partition property; exactness of cover
    # is the structural argument).  Use the leaves of this part only on their tops.
    rng = random.Random(2026 + part)
    tops_part = set(tuple(t) for i, t in enumerate(tops) if i % npart == part)
    bylead = {}
    for pat in allleaves:
        bylead.setdefault(tuple(iv[0] for iv in pat), []).append(pat)
    nloc = 0
    for _ in range(3000):
        s = sorted(Fr(rng.randrange(0, (D + 1) * 2 ** 12), 2 ** 12) for _ in range(m))
        if len(set(s)) < m:
            continue
        cells = tuple(int(x) for x in s)
        if cells not in tops_part:
            continue
        hits = 0
        for pat in bylead[cells]:
            if all(ivbounds(iv)[0] <= x < ivbounds(iv)[1] for iv, x in zip(pat, s)):
                hits += 1
        assert hits == 1, (s, hits)
        nloc += 1
    tot = neg = zer = 0
    zero_leaves = 0
    for pat in allleaves:
        for iv in set(pat):
            if iv not in colsof:
                colsof[iv] = bern_vectors(m, a, D, iv)
        cnt, nneg, nzero, mn = leaf_minors(m, D, pat, colsof)
        exp = 1
        l = 0
        while l < m:
            e = l
            while e < m and pat[e] == pat[l]:
                e += 1
            exp *= comb(D + 1, e - l)
            l = e
        assert cnt == exp, (pat, cnt, exp)
        tot += cnt
        neg += nneg
        zer += nzero
        if nzero == cnt:
            zero_leaves += 1
        if nneg:
            print('NEGATIVE minor at leaf', pat, 'min', mn)
    print('m=%d a=%d part %d/%d: leaves=%d minors=%d negative=%d zero=%d all-zero-leaves=%d '
          'intervals=%d located=%d -> %s'
          % (m, a, part, npart, len(allleaves), tot, neg, zer, zero_leaves, len(colsof), nloc,
             'OK' if neg == 0 else 'FAIL'))


if __name__ == '__main__':
    main()
