#!/usr/bin/env python3
"""Referee's own leaf checker for cert_m6_a8.json (sample, exact, standard library only).

Built only from the leaf lemma (order-5 certifier README section 2) and the format of section 3.
Nothing is imported from the generator or from any checker.
 * B-spline pieces from refspline.py (convolution definition).
 * On a dyadic interval (c,num,L), t in [0,1): u = (num+t)/2^L; the power coefficients in t are
   converted to Bernstein degree D=12:  b_j = sum_{r<=j} C(j,r)/C(D,r) * coef_r.
 * Columns b_j in Q^6 (rows i -> M_{8+i}); each interval's columns are multiplied by one common
   positive integer (sign preserving).
 * Minors det[b^{I_0}_{j_0},...,b^{I_5}_{j_5}] with j strictly increasing inside each group,
   computed exactly by incremental wedge products (last-column Laplace), Python integers.
   A prefix whose wedge vanishes identically forces every completion to vanish (counted).
Modes:
   tree                       parse every tree, check grammar/coverage counts (no minors)
   subdivided                 all leaves of every subdivided top
   onegroup                   all leaves with all six points in one interval
   random K SEED              all leaves of K random tops (seeded)
   negctl                     each subdivided top checked as a single leaf must show a negative minor
   identity K SEED            leaf identity K(s) == sum_J det[b_J] prod_g det[B_J_g(t)] at random
                              points of K random small leaves
"""
import json, os, sys, time, random, hashlib
from fractions import Fraction as Fr
from math import comb, lcm, prod
from itertools import combinations, combinations_with_replacement
from operator import mul
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from refspline import pieces, M, fdet

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, '..', 'cert_m6_a8.json')
SHA = '8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e'
raw = open(CERT, 'rb').read()
assert hashlib.sha256(raw).hexdigest() == SHA
cert = json.loads(raw)
m, a, D = cert['m'], cert['a'], cert['D']
assert (m, a, D) == (6, 8, 12)
assert [tuple(t) for t in cert['tops']] == list(combinations_with_replacement(range(D + 1), m))
assert len(cert['tree']) == len(cert['tops'])


def groups(pat):
    g, start = [], 0
    for l in range(1, m + 1):
        if l == m or pat[l] != pat[start]:
            g.append((start, l))
            start = l
    return g


def leaves_of(top_idx):
    """parse the preorder code list; return the list of leaf patterns (and check consumption)."""
    codes = cert['tree'][top_idx]
    top = tuple((c, 0, 0) for c in cert['tops'][top_idx])
    out, pos = [], 0

    def rec(pat):
        nonlocal pos
        code = codes[pos]
        pos += 1
        if code == -1:
            out.append(pat)
            return
        assert 0 <= code < m
        s, e = next((s, e) for (s, e) in groups(pat) if s <= code < e)
        c, num, L = pat[code]
        left, right = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
        r = e - s
        for k in range(r, -1, -1):
            child = list(pat)
            for t in range(s, e):
                child[t] = left if t - s < k else right
            rec(tuple(child))

    rec(top)
    assert pos == len(codes), ('code list not consumed', top_idx)
    return out


_bcache = {}


def bern_cols(iv):
    """integer Bernstein columns V[j] (j=0..D) for interval iv, common positive scaling."""
    if iv in _bcache:
        return _bcache[iv]
    c, num, L = iv
    h = Fr(1, 2 ** L)
    rows = []
    for i in range(m):
        P = pieces(a + i).get(c, [Fr(0)])
        coef = [Fr(0)] * (D + 1)
        for k, ak in enumerate(P):          # ak * ((num + t) h)^k
            if ak:
                hk = ak * h ** k
                for r in range(k + 1):
                    coef[r] += hk * comb(k, r) * num ** (k - r)
        b = [sum((Fr(comb(j, r), comb(D, r)) * coef[r] for r in range(j + 1)), Fr(0)) for j in range(D + 1)]
        rows.append(b)
    den = 1
    for row in rows:
        for x in row:
            den = lcm(den, x.denominator)
    V = [[int(rows[i][j] * den) for i in range(m)] for j in range(D + 1)]
    _bcache[iv] = (V, den, rows)
    return _bcache[iv]


# wedge bookkeeping: k-subsets of rows {0..5}
SUBS = {k: list(combinations(range(m), k)) for k in range(m + 1)}
SIDX = {k: {s: n for n, s in enumerate(SUBS[k])} for k in range(m + 1)}
STEP = {}
for k in range(m):                       # level k -> k+1: new[S] = sum_r (-1)^(pos+k) v[r] w[S-r]
    tab = []
    for S in SUBS[k + 1]:
        terms = []
        for pos_, r in enumerate(S):
            rest = S[:pos_] + S[pos_ + 1:]
            terms.append((r, SIDX[k][rest], 1 if (pos_ + k) % 2 == 0 else -1))
        tab.append(terms)
    STEP[k] = tab
LASTSIGN = None


def check_leaf(pat, stop_at_negative=False):
    """returns (npos, nzero, nneg, ntotal, first_negative)"""
    cols = [bern_cols(iv)[0] for iv in pat]
    gid = []
    for gi, (s, e) in enumerate(groups(pat)):
        gid += [gi] * (e - s)
    expected = prod(comb(D + 1, e - s) for (s, e) in groups(pat))
    # number of completions from position l with minimum index jmin
    def ncompl(l, jmin):
        if l == m:
            return 1
        e = next(e for (s, e) in groups(pat) if s <= l < e)
        rest = prod(comb(D + 1, e2 - s2) for (s2, e2) in groups(pat) if s2 >= e)
        return comb(D + 1 - jmin, e - l) * rest
    cnt = [0, 0, 0, 0]  # pos, zero, neg, pruned-zero
    first_neg = [None]

    def rec(l, w, jprev, J):
        if first_neg[0] is not None and stop_at_negative:
            return
        jmin = jprev + 1 if (l > 0 and gid[l] == gid[l - 1]) else 0
        V = cols[l]
        if l == m - 1:
            # det = sum_r (-1)^(r+5) v[r] w[all - r]
            cvec = [(1 if (r + m - 1) % 2 == 0 else -1) * w[SIDX[m - 1][tuple(x for x in range(m) if x != r)]] for r in range(m)]
            for j in range(jmin, D + 1):
                d = sum(map(mul, cvec, V[j]))
                if d > 0:
                    cnt[0] += 1
                elif d == 0:
                    cnt[1] += 1
                else:
                    cnt[2] += 1
                    if first_neg[0] is None:
                        first_neg[0] = (J + [j], d)
                        if stop_at_negative:
                            return
            return
        tab = STEP[l]
        for j in range(jmin, D + 1):
            v = V[j]
            nw = [sum(sg * v[r] * w[ix] for (r, ix, sg) in terms) for terms in tab]
            if not any(nw):
                cnt[3] += ncompl(l + 1, j + 1 if (l + 1 < m and gid[l + 1] == gid[l]) else 0)
                continue
            rec(l + 1, nw, j, J + [j])

    rec(0, [1], -1, [])
    tot = cnt[0] + cnt[1] + cnt[2] + cnt[3]
    if not (stop_at_negative and first_neg[0] is not None):
        assert tot == expected, ('count mismatch', pat, tot, expected)
    return cnt[0], cnt[1] + cnt[3], cnt[2], tot, first_neg[0]


def bcoll(js, ts):
    """det[B^D_{j_k}(t_l)]_{k,l}"""
    return fdet([[comb(D, j) * t ** j * (1 - t) ** (D - j) for t in ts] for j in js])


def identity_check(pat, rng):
    """K(s) == sum over J of det[b_J] prod_g det[B_{J_g}(t_g)]  (with rational b, unscaled)."""
    grs = groups(pat)
    ts, ss = [], []
    for (s, e) in grs:
        c, num, L = pat[s]
        tt = sorted({Fr(rng.randint(0, 997), 998) for _ in range(4 * (e - s))})[:e - s]
        assert len(tt) == e - s
        ts.append(tt)
        for t in tt:
            ss.append(c + (num + t) / 2 ** L)
    assert all(ss[i] < ss[i + 1] for i in range(m - 1))
    Kdir = fdet([[M(a + i, x) for x in ss] for i in range(m)])
    cols = [bern_cols(iv)[0] for iv in pat]       # integer columns V[j] = den_I * b^I_j
    scale = prod(bern_cols(iv)[1] for iv in pat)  # det[b_J] = det[V_J] / scale
    total = Fr(0)
    choices = [list(combinations(range(D + 1), e - s)) for (s, e) in grs]

    def rec(gi, J, w):
        nonlocal total
        if gi == len(grs):
            A = [[cols[l][J[l]][i] for l in range(m)] for i in range(m)]
            d = ibareiss(A)
            if d:
                total += d * w
            return
        for js in choices[gi]:
            rec(gi + 1, J + list(js), w * bcoll(js, ts[gi]))

    rec(0, [], Fr(1))
    total /= scale
    assert total == Kdir, ('identity fails', pat, total, Kdir)
    return Kdir


def ibareiss(A):
    A = [list(r) for r in A]
    n, sign, prev = len(A), 1, 1
    for i in range(n - 1):
        if A[i][i] == 0:
            sw = next((r for r in range(i + 1, n) if A[r][i] != 0), None)
            if sw is None:
                return 0
            A[i], A[sw] = A[sw], A[i]
            sign = -sign
        for r in range(i + 1, n):
            for c in range(i + 1, n):
                A[r][c] = (A[r][c] * A[i][i] - A[r][i] * A[i][c]) // prev
        prev = A[i][i]
    return sign * A[n - 1][n - 1]


def main():
    mode = sys.argv[1]
    T0 = time.time()
    if mode == 'tree':
        nleaf = nmin = 0
        lv = 0
        for t in range(len(cert['tops'])):
            ls = leaves_of(t)
            nleaf += len(ls)
            for p in ls:
                nmin += prod(comb(D + 1, e - s) for (s, e) in groups(p))
                lv = max(lv, max(iv[2] for iv in p))
        print('[OK] tree: all %d code lists consumed exactly; leaves=%d, sum of prod C(13,r_g)=%d, max level %d'
              % (len(cert['tops']), nleaf, nmin, lv))
        # coverage of each top by its leaves: grid count of strictly increasing tuples
        G = 64
        bad = 0
        nsub = 0

        def cnt_pat(pat):
            """number of strictly increasing tuples of grid points c+(2g+1)/(2G) with s_l in I_l (DP)."""
            cand = []
            for (c, num, L) in pat:
                lo, hi = Fr(num, 2 ** L), Fr(num + 1, 2 ** L)
                cand.append([c + Fr(2 * g + 1, 2 * G) for g in range(G) if lo <= Fr(2 * g + 1, 2 * G) < hi])
            f = {x: 1 for x in cand[0]}
            for l in range(1, m):
                f = {x: sum(v for y, v in f.items() if y < x) for x in cand[l]}
            return sum(f.values())

        for t in range(len(cert['tops'])):
            if cert['tree'][t] == [-1]:
                continue
            nsub += 1
            top = cert['tops'][t]
            whole = cnt_pat(tuple((c, 0, 0) for c in top))
            parts = sum(cnt_pat(p) for p in leaves_of(t))
            if whole != parts or whole == 0:
                bad += 1
        assert bad == 0
        print('[OK] cover: for each of the %d subdivided tops, the leaf regions partition the strictly increasing grid tuples (G=%d points per cell)' % (nsub, G))
        return
    if mode in ('subdivided', 'onegroup', 'random'):
        if mode == 'subdivided':
            tops = [t for t in range(len(cert['tops'])) if cert['tree'][t] != [-1]]
            pats = [(t, p) for t in tops for p in leaves_of(t)]
        elif mode == 'onegroup':
            pats = [(t, p) for t in range(len(cert['tops'])) for p in leaves_of(t) if len(groups(p)) == 1]
        else:
            K, seed = int(sys.argv[2]), int(sys.argv[3])
            rng = random.Random(seed)
            tops = rng.sample([t for t in range(len(cert['tops'])) if cert['tree'][t] == [-1]], K)
            pats = [(t, p) for t in tops for p in leaves_of(t)]
        P = Z = N = T = 0
        for n_, (t, p) in enumerate(pats):
            npos, nzero, nneg, tot, fn = check_leaf(p)
            assert nneg == 0, ('NEGATIVE MINOR', t, p, fn)
            P += npos; Z += nzero; T += tot
            if mode == 'random':
                print('  top %d %s: minors %d (pos %d, zero %d)  %.0f s' % (t, cert['tops'][t], tot, npos, nzero, time.time() - T0), flush=True)
        print('[OK] %s: %d leaves, %d minors, all >= 0 (positive %d, zero %d), counts = prod C(13,r_g)  wall %.1f s'
              % (' '.join(sys.argv[1:]), len(pats), T, P, Z, time.time() - T0))
        return
    if mode == 'negctl':
        tops = [t for t in range(len(cert['tops'])) if cert['tree'][t] != [-1]]
        for t in tops:
            pat = tuple((c, 0, 0) for c in cert['tops'][t])
            npos, nzero, nneg, tot, fn = check_leaf(pat, stop_at_negative=True)
            assert fn is not None, ('top-level leaf test unexpectedly passes', t)
            print('  top %d %s as a single leaf: negative minor J=%s value %d' % (t, cert['tops'][t], fn[0], fn[1]))
        print('[OK] negctl: all %d subdivided tops fail the leaf test as single leaves  wall %.1f s' % (len(tops), time.time() - T0))
        return
    if mode == 'identity':
        K, seed = int(sys.argv[2]), int(sys.argv[3])
        rng = random.Random(seed)
        small = []
        for t in range(len(cert['tops'])):
            for p in leaves_of(t):
                if prod(comb(D + 1, e - s) for (s, e) in groups(p)) <= 20000:
                    small.append(p)
        one = [p for p in small if len(groups(p)) == 1]
        two = [p for p in small if len(groups(p)) == 2]
        sample = rng.sample(one, min(K // 2, len(one))) + rng.sample(two, K - min(K // 2, len(one)))
        for p in sample:
            Kv = identity_check(p, rng)
            print('  leaf %s: K(s) = %.4e  identity exact  %.0f s' % (p, float(Kv), time.time() - T0), flush=True)
        print('[OK] identity: K(s) by direct determinant == Bernstein leaf expansion at %d random points of %d random leaves '
              'with <= 20000 minors (of %d such leaves)  wall %.1f s' % (K, K, len(small), time.time() - T0))
        return


if __name__ == '__main__':
    main()
