"""Exact multiset-grid scan of Q for one (m,a): for every admissible cell pattern, every group
of r points in the same cell takes all multisets of size r from the uniform grid
{0,1/n,...,1}; n is chosen per pattern as the largest value (<= nmax) such that the number of
configurations is <= budget.  Includes all confluent (Hermite-type) configurations on the grid.
usage: exact_grid.py m a budget nmax [maxcell]
"""
import sys, json, math, itertools
from fractions import Fraction as F
from exact_scan import IntKernel, bareiss, normalised_true, group_slices
from bsk import patterns

def count(n, rs):
    c = 1
    for r in rs:
        c *= math.comb(n + r, r)
    return c

def run(m, a, budget, nmax, maxcell=None):
    pats = patterns(m, a)
    if maxcell is not None:
        pats = [p for p in pats if p[-1] <= maxcell]
    kers = {}
    negs = []
    near = (math.inf, None, None)
    nev = 0
    res_used = {}
    for pat in pats:
        gs = group_slices(pat)
        rs = [l1 - l0 for l0, l1 in gs]
        n = 1
        while n < nmax and count(n + 1, rs) <= budget:
            n += 1
        # use a power-of-two-free denominator: D = n (exact rationals k/n), kernel with bits=0 needs integer u,
        # so scale: use IntKernel with D=n via bits trick -> build kernel per n
        if n not in kers:
            k = IntKernel(m, a, 0)
            k.D = n
            # rebuild row coefficients with D = n
            from bsk import pieces_exact
            rows = []
            for i in range(m):
                q = a + i
                P = pieces_exact(q)
                L = 1
                for pc in P:
                    for c in pc:
                        L = L * c.denominator // math.gcd(L, c.denominator)
                rows.append((q, [[int(c * L) * n ** (q - 1 - kk) for kk, c in enumerate(pc)] for pc in P]))
            k.rows = rows
            k.Ls = [None] * m
            for i in range(m):
                P = pieces_exact(a + i)
                L = 1
                for pc in P:
                    for c in pc:
                        L = L * c.denominator // math.gcd(L, c.denominator)
                k.Ls[i] = L
            kers[n] = k
        ker = kers[n]
        res_used[n] = res_used.get(n, 0) + 1
        choices = [list(itertools.combinations_with_replacement(range(n + 1), r)) for r in rs]
        for comb in itertools.product(*choices):
            Kv = [x for g in comb for x in g]
            A = ker.matrix(pat, Kv)
            d = bareiss(A)
            nev += 1
            if d < 0:
                negs.append((pat, [str(F(x, n)) for x in Kv], normalised_true(ker, pat, A, d)))
            elif d > 0:
                v = normalised_true(ker, pat, A, d)
                if v < near[0]:
                    near = (v, pat, [str(F(x, n)) for x in Kv])
    return {'m': m, 'a': a, 'budget': budget, 'nmax': nmax, 'maxcell': maxcell, 'npatterns': len(pats),
            'nevals': nev, 'grid_resolutions_used': res_used, 'n_neg': len(negs),
            'neg_patterns': sorted(set(tuple(x[0]) for x in negs))[:40],
            'worst_neg': sorted(negs, key=lambda x: x[2])[:3],
            'smallest_neg': sorted(negs, key=lambda x: -x[2])[:3],
            'near_miss_positive': near}

if __name__ == '__main__':
    m, a, budget, nmax = map(int, sys.argv[1:5])
    maxcell = int(sys.argv[5]) if len(sys.argv) > 5 else None
    print(json.dumps(run(m, a, budget, nmax, maxcell)))
