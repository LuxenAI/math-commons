r"""Exact sampling of the multi-variable Hermite hypotheses (C) of Theorem G, N = m'-n0 >= 2.
  H_{n0-1}(x) = det[U(a'), ..., U^{(n0-2)}(a'), U(x_1..x_N)],  U = (M_{a'+1}..M_{a'+m'-1}),
  region: a' < x_1 < ... < x_N, x_r < a'+n0+r-1, x_r non-integer.
Sampling modes (all exact rationals): uniform-sequential, full cluster at random y (spacing 10^-1..10^-4),
partial clusters, x_1 hugging a', x_r hugging its upper bound, points hugging integer knots,
and a float Nelder-Mead minimisation of the column-normalised determinant (Hadamard ratio)
whose end points are rechecked exactly.  Every reported value is exact (flint fmpq_mat det of
exact Fraction entries).  Usage: python3 c_sample.py OUT.json SEED NSAMP m,a [m,a ...]"""
import sys, json, random, math, time
from fractions import Fraction as F
import numpy as np
from scipy.optimize import minimize
from bsp import Mval, hermite


def log10abs(fr):
    if fr == 0:
        return -math.inf
    return math.log10(abs(fr.numerator)) - math.log10(fr.denominator)


def had_ratio_log(mp, ap, n0, xs, Hv):
    # log10 |H| - sum log10 ||col||
    cols = [[Mval(ap + 1 + i, ap, d) for i in range(mp - 1)] for d in range(n0 - 1)]
    cols += [[Mval(ap + 1 + i, x) for i in range(mp - 1)] for x in xs]
    s = 0.0
    for c in cols:
        ss = sum(v * v for v in c)
        s += 0.5 * log10abs(ss)
    return log10abs(Hv) - s


def rq(lo, hi, den):
    while True:
        v = lo + (hi - lo) * F(random.randint(1, den - 1), den)
        if lo < v < hi and v.denominator != 1:
            return v


def sample_x(mp, ap, n0, mode):
    N = mp - n0
    ub = [F(ap + n0 + r - 1) for r in range(1, N + 1)]
    den = random.choice([101, 1009, 10007, 100003])
    for _ in range(1000):
        if mode == 'uniform':
            xs = []
            lo = F(ap)
            for r in range(N):
                xs.append(rq(lo, ub[r], den)); lo = xs[-1]
        elif mode == 'cube':
            xs = sorted(rq(F(ap), ub[-1], den) for _ in range(N))
        elif mode == 'cluster':
            y = rq(F(ap), F(ap + n0), den)
            eps = F(1, random.choice([10, 100, 1000, 10000]))
            xs = [y + eps * r for r in range(N)]
        elif mode == 'partial':
            g = random.randint(1, N - 1)
            y1 = rq(F(ap), F(ap + n0), den)
            eps = F(1, random.choice([10, 100, 1000]))
            first = [y1 + eps * r for r in range(g)]
            y2 = rq(first[-1], ub[-1], den)
            xs = first + [y2 + eps * r for r in range(N - g)]
        elif mode == 'hug_a':
            eps = F(1, random.choice([10, 100, 1000, 10000]))
            xs = [ap + eps * F(random.randint(1, 9), 10)]
            lo = xs[0]
            for r in range(1, N):
                xs.append(rq(lo, ub[r], den)); lo = xs[-1]
        elif mode == 'hug_ub':
            xs = []
            lo = F(ap)
            for r in range(N):
                xs.append(rq(lo, ub[r], den)); lo = xs[-1]
            r = random.randrange(N)
            eps = F(1, random.choice([10, 100, 1000, 10000]))
            xs[r] = ub[r] - eps * F(random.randint(1, 9), 10)
            xs = sorted(xs)
        elif mode == 'hug_knot':
            xs = []
            lo = F(ap)
            for r in range(N):
                xs.append(rq(lo, ub[r], den)); lo = xs[-1]
            r = random.randrange(N)
            kn = random.randint(ap + 1, ap + n0 + r - 1) if ap + n0 + r - 1 >= ap + 1 else ap + 1
            eps = F(1, random.choice([100, 10000])) * random.choice([-1, 1])
            xs[r] = kn + eps
            xs = sorted(xs)
        else:
            raise ValueError(mode)
        ok = (xs[0] > ap and all(xs[i] < xs[i + 1] for i in range(N - 1))
              and all(xs[r] < ub[r] for r in range(N)) and all(x.denominator != 1 for x in xs))
        if ok:
            return xs
    return None


def hermite_float(mp, ap, n0, xs, cache):
    # float64 column-normalised determinant, for the optimiser only
    key = (mp, ap, n0)
    if key not in cache:
        cache[key] = np.array([[float(Mval(ap + 1 + i, ap, d)) for i in range(mp - 1)] for d in range(n0 - 1)])
    C = cache[key]
    X = np.array([[float(Mval(ap + 1 + i, F(x))) for i in range(mp - 1)] for x in xs]) if len(xs) else np.zeros((0, mp - 1))
    A = np.vstack([C, X])
    A = A / np.linalg.norm(A, axis=1, keepdims=True)
    return np.linalg.det(A)


def optimise(mp, ap, n0, starts, cache):
    """Nelder-Mead on the Hadamard ratio over an unconstrained parametrisation of the region."""
    N = mp - n0
    ub = [ap + n0 + r - 1 for r in range(1, N + 1)]

    def unpack(u):
        xs = []
        lo = ap
        for r in range(N):
            sgm = 1 / (1 + math.exp(-max(-40, min(40, u[r]))))
            x = lo + (ub[r] - lo) * sgm
            xs.append(x); lo = x
        return xs

    best = []
    for _ in range(starts):
        u0 = np.random.randn(N) * 1.5
        f = lambda u: hermite_float(mp, ap, n0, unpack(u), cache)
        r = minimize(f, u0, method='Nelder-Mead', options={'maxiter': 400, 'xatol': 1e-9, 'fatol': 1e-14})
        xs = unpack(r.x)
        best.append((r.fun, xs))
    best.sort()
    return best


def run(mp, ap, n0, nsamp, report):
    modes = ['uniform', 'cube', 'cluster', 'partial', 'hug_a', 'hug_ub', 'hug_knot']
    counts = {md: 0 for md in modes}
    nonpos = []
    best_interior = None  # smallest Hadamard log-ratio among samples at distance >= 1/20 from all walls
    t0 = time.time()
    for it in range(nsamp):
        md = modes[it % len(modes)]
        xs = sample_x(mp, ap, n0, md)
        if xs is None:
            continue
        Hv = hermite(mp, ap, n0, xs)
        counts[md] += 1
        if Hv <= 0:
            nonpos.append({'x': [str(x) for x in xs], 'H': str(Hv), 'mode': md})
            continue
        N = len(xs)
        ub = [ap + n0 + r - 1 for r in range(1, N + 1)]
        dist = min([xs[0] - ap] + [xs[i + 1] - xs[i] for i in range(N - 1)] + [ub[r] - xs[r] for r in range(N)])
        if dist >= F(1, 20):
            lr = had_ratio_log(mp, ap, n0, xs, Hv)
            if best_interior is None or lr < best_interior[0]:
                best_interior = (lr, [str(x) for x in xs])
    # optimiser
    cache = {}
    opt = optimise(mp, ap, n0, 12, cache)
    opt_checked = []
    for fv, xsf in opt[:6]:
        xs = [F(x).limit_denominator(10 ** 9) for x in xsf]
        xs = sorted(set(x if x.denominator != 1 else x + F(1, 10 ** 9) for x in xs))
        N = mp - n0
        ub = [ap + n0 + r - 1 for r in range(1, N + 1)]
        if len(xs) != N or not (xs[0] > ap and all(xs[r] < ub[r] for r in range(N))):
            continue
        Hv = hermite(mp, ap, n0, xs)
        opt_checked.append({'float_ratio': fv, 'x': [str(x) for x in xs], 'H_exact_sign': (Hv > 0) - (Hv < 0)})
        if Hv <= 0:
            nonpos.append({'x': [str(x) for x in xs], 'H': str(Hv), 'mode': 'optimiser'})
    rec = {'level': [mp, ap], 'n0': n0, 'N': mp - n0, 'samples': sum(counts.values()), 'per_mode': counts,
           'nonpositive_found': len(nonpos), 'nonpositive_examples': nonpos[:5],
           'best_interior_log10_hadamard_ratio': best_interior,
           'optimiser_endpoints_exact': opt_checked, 'seconds': round(time.time() - t0, 1)}
    report.append(rec)
    print(f"  level ({mp},{ap}) n0={n0} N={mp-n0}: samples={rec['samples']} nonpositive={len(nonpos)} "
          f"best_interior_log10ratio={None if best_interior is None else round(best_interior[0],2)} "
          f"opt_min_float={opt[0][0]:.3e} [{rec['seconds']}s]", flush=True)


if __name__ == '__main__':
    out, seed, nsamp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    random.seed(seed); np.random.seed(seed)
    pairs = [tuple(map(int, s.split(','))) for s in sys.argv[4:]]
    report = []
    for (m, a) in pairs:
        print(f'(C) sampling along chain of ({m},{a}), seed {seed}', flush=True)
        for t in range(m - 1):
            mp, ap = m - t, a + t
            for n0 in range(3, mp):
                if mp - n0 >= 2:
                    run(mp, ap, n0, nsamp, report)
                    json.dump({'seed': seed, 'nsamp_per_item': nsamp, 'items': report}, open(out, 'w'), indent=1)
