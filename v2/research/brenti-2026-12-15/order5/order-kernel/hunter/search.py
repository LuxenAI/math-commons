"""Structured search for negative values of the order kernel K_{m,a}.

For every admissible cell pattern (c_0<=...<=c_{m-1}, c_l<=a+l-1) the kernel on the
cell equals Q(u) * prod_{same-cell pairs}(u_l'-u_l) with Q a polynomial on the closed
cube [0,1]^m (divided-difference / confluent form).  sign K = sign Q at distinct
points.  We minimise the column-normalised Q over the cube for every pattern.

usage: python3 search.py m a N seed [nopt]
"""
import sys, time, json
import numpy as np
from scipy.optimize import minimize
from bsk import patterns, Q_normalised

def sample(rng, N, m):
    k = N // 6
    parts = []
    parts.append(rng.random((k, m)))                       # uniform
    parts.append(rng.beta(0.15, 0.15, (k, m)))              # near 0/1 (knots)
    parts.append(rng.random((k, m)) ** 6)                   # near 0 (left knot)
    parts.append(1 - rng.random((k, m)) ** 6)               # near 1 (right knot)
    # clusters: all coordinates near a common centre
    c = rng.random((k, 1))
    parts.append(np.clip(c + 0.02 * rng.standard_normal((k, m)), 0, 1))
    # corners: each coordinate in {0,1} or random
    r = N - 5 * k
    cor = rng.random((r, m))
    mask = rng.random((r, m))
    cor = np.where(mask < 0.33, 0.0, np.where(mask < 0.66, 1.0, cor))
    parts.append(cor)
    return np.vstack(parts)

def run(m, a, N, seed, nopt=2, opt_thresh=0.05):
    rng = np.random.default_rng(seed)
    pats = patterns(m, a)
    results = []
    gmin = (np.inf, None, None)
    for pat in pats:
        U = sample(rng, N, m)
        val, d = Q_normalised(m, a, pat, U)
        # ignore exact-zero patterns (identically zero Q)
        order = np.argsort(val)
        best = val[order[0]]
        bestu = U[order[0]]
        if best < opt_thresh:
            f = lambda x: Q_normalised(m, a, pat, x[None, :])[0][0]
            for idx in order[:nopt]:
                try:
                    r = minimize(f, U[idx], method='L-BFGS-B', bounds=[(0, 1)] * m,
                                 options={'maxiter': 200})
                    if r.fun < best:
                        best, bestu = r.fun, r.x
                except Exception:
                    pass
        maxabs = np.max(np.abs(val))
        results.append((pat, float(best), bestu.tolist(), float(maxabs)))
        if best < gmin[0]:
            gmin = (best, pat, bestu)
    return results, gmin

if __name__ == '__main__':
    m, a, N, seed = map(int, sys.argv[1:5])
    nopt = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    t = time.time()
    results, gmin = run(m, a, N, seed, nopt)
    neg = [r for r in results if r[1] < -1e-12]
    out = {'m': m, 'a': a, 'N': N, 'seed': seed, 'npatterns': len(results),
           'n_neg_patterns': len(neg), 'gmin': gmin[0], 'gmin_pattern': gmin[1],
           'gmin_u': list(map(float, gmin[2])) if gmin[2] is not None else None,
           'zero_patterns': sum(1 for r in results if r[3] == 0),
           'time': time.time() - t,
           'neg_examples': sorted(neg, key=lambda r: r[1])[:10],
           'min_nonzero_pattern_best': sorted([r for r in results if r[3] > 0], key=lambda r: r[1])[:5]}
    print(json.dumps(out))
