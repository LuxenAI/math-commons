"""Exact check of the leaf expansion identity
   K(s) = sum_J det[b_J] prod_groups det[B^D_{j}(t_l)]
at random rational points of random leaves (unscaled rational Bernstein vectors)."""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fractions import Fraction as Fr
from itertools import combinations, product
from math import comb
from refcore import K, det_bareiss, PIECE, M
from ref_cert import leaves_of, ivbounds


def bern_rational(m, a, D, iv):
    c, num, L = iv
    h = Fr(1, 2 ** L); x0 = Fr(num, 2 ** L)
    rows = []
    for i in range(m):
        p = PIECE[a + i].get(c, [Fr(0)])
        g = [Fr(0)] * (D + 1)
        for k, ck in enumerate(p):
            for r in range(k + 1):
                g[r] += ck * comb(k, r) * x0 ** (k - r) * h ** r
        rows.append([sum((Fr(comb(j, r), comb(D, r)) * g[r] for r in range(j + 1)), Fr(0)) for j in range(D + 1)])
    return [[rows[i][j] for i in range(m)] for j in range(D + 1)]


def B(D, j, t):
    return comb(D, j) * t ** j * (1 - t) ** (D - j)


def main(path, nleaf, seed):
    cert = json.load(open(path))
    m, a, D = cert['m'], cert['a'], cert['D']
    rng = random.Random(seed)
    leaves = []
    for top, codes in zip(cert['tops'], cert['tree']):
        leaves.extend(leaves_of(m, tuple(top), codes))
    # prefer leaves with at least one group of size >= 2, plus some fully split ones
    cand = [p for p in leaves if len(set(p)) < m and all(iv[0] < a + 2 for iv in p)]
    picks = rng.sample(cand, min(nleaf, len(cand)))
    for pat in picks:
        groups = []
        l = 0
        while l < m:
            e = l
            while e < m and pat[e] == pat[l]:
                e += 1
            groups.append(list(range(l, e)))
            l = e
        # random ordered point in the leaf region
        s = [None] * m
        for g in groups:
            lo, hi = ivbounds(pat[g[0]])
            ts = sorted(set(Fr(rng.randrange(1, 997), 997) for _ in range(len(g) + 3)))[:len(g)]
            while len(ts) < len(g):
                ts = sorted(set(Fr(rng.randrange(1, 997), 997) for _ in range(len(g) + 5)))[:len(g)]
            for l, t in zip(g, ts):
                s[l] = lo + (hi - lo) * t
        direct = K(m, a, s)
        cols = {iv: bern_rational(m, a, D, iv) for iv in set(pat)}
        tot = Fr(0)
        for Js in product(*[list(combinations(range(D + 1), len(g))) for g in groups]):
            fac = Fr(1)
            for g, J in zip(groups, Js):
                lo, hi = ivbounds(pat[g[0]])
                ts = [(s[l] - lo) / (hi - lo) for l in g]
                bm = det_bareiss([[B(D, j, t) for t in ts] for j in J])
                assert bm >= 0
                fac *= bm
            if fac == 0:
                continue
            colsJ = []
            for g, J in zip(groups, Js):
                for l, j in zip(g, J):
                    colsJ.append(cols[pat[l]][j])
            tot += det_bareiss([[colsJ[l][i] for l in range(m)] for i in range(m)]) * fac
        print(pat, 'direct K =', float(direct), 'expansion == direct:', tot == direct)
        assert tot == direct


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
