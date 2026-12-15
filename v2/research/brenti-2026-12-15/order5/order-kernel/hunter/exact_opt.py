"""Local minimisation of the column-normalised divided-difference kernel Q with EXACT
evaluation (integer arithmetic at dyadic points u = k/2^bits), for selected patterns.
Objective = sign-exact normalised value (float magnitude from exact det).
Starts: best of nsamp exact random samples (mixed distributions) + the Wronskian diagonal.
usage: exact_opt.py m a which nstarts nsamp seed
  which = 'cluster' : patterns with at most 2 distinct cells, both <= a+m-2 (single/two-cell)
          'all'     : every admissible pattern
          'left:J'  : patterns with all cells <= J
"""
import sys, json, math, random
import numpy as np
from scipy.optimize import minimize
from fractions import Fraction as F
from exact_scan import IntKernel, bareiss, normalised_true, group_slices
from bsk import patterns

BITS = 30

def make_obj(ker, pat):
    D = ker.D
    def f(x):
        x = np.clip(x, 0.0, 1.0)
        Kv = [int(round(v * D)) for v in x]
        # keep within-group order irrelevant (Q symmetric); exact
        A = ker.matrix(pat, Kv)
        d = bareiss(A)
        return normalised_true(ker, pat, A, d), d, Kv
    return f

def run(m, a, which, nstarts, nsamp, seed):
    rng = random.Random(seed)
    ker = IntKernel(m, a, BITS)
    pats = patterns(m, a)
    if which == 'cluster':
        pats = [p for p in pats if len(set(p)) <= 2]
    elif which == 'midcluster':
        # away from natural zeros: no point in cell 0, no point in the top cell of its row bound
        pats = [p for p in pats if len(set(p)) <= 2 and p[0] >= 1 and all(p[l] <= a + l - 2 for l in range(m))]
    elif which.startswith('left:'):
        J = int(which.split(':')[1])
        pats = [p for p in pats if p[-1] <= J]
    out = {'m': m, 'a': a, 'which': which, 'npatterns': len(pats), 'nstarts': nstarts,
           'nsamp': nsamp, 'seed': seed, 'negatives': [], 'best_positive': None}
    bestpos = (math.inf, None, None)
    for pat in pats:
        f = make_obj(ker, pat)
        gs = group_slices(pat)
        starts = []
        for _ in range(nsamp):
            mode = rng.random()
            x = []
            for (l0, l1) in gs:
                r = l1 - l0
                if mode < 0.3:
                    g = [rng.random() for _ in range(r)]
                elif mode < 0.6:
                    c = rng.random()
                    g = [min(1, max(0, c + 0.03 * rng.gauss(0, 1))) for _ in range(r)]
                else:
                    c = rng.random()
                    g = [c] * r
                x += g
            v = f(np.array(x))[0]
            starts.append((v, x))
        starts.sort(key=lambda t: t[0])
        found = None
        for v0, x0 in starts[:nstarts]:
            r = minimize(lambda x: f(x)[0], np.array(x0), method='Nelder-Mead',
                         options={'xatol': 1e-9, 'fatol': 1e-30, 'maxfev': 1500})
            v, d, Kv = f(r.x)
            for cand in [(v0, x0), (v, list(r.x))]:
                vv, dd, KK = f(np.array(cand[1]))
                if dd < 0:
                    found = (vv, pat, [str(F(k, ker.D)) for k in KK])
                    break
                if dd > 0 and vv < bestpos[0]:
                    bestpos = (vv, pat, [str(F(k, ker.D)) for k in KK])
            if found:
                break
        if found:
            out['negatives'].append(found)
    out['best_positive'] = bestpos
    out['n_neg_patterns'] = len(out['negatives'])
    return out

if __name__ == '__main__':
    m, a = int(sys.argv[1]), int(sys.argv[2])
    which = sys.argv[3]
    nstarts, nsamp, seed = map(int, sys.argv[4:7])
    print(json.dumps(run(m, a, which, nstarts, nsamp, seed)))
