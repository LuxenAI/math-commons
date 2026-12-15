r"""(C) stress test on every confluent FACE of the Hermite region, plus an exact lattice scan.

For an item (level (m',a'), n0, N>=2) and a composition N = c_1+...+c_g, the face function is
   F(y) = det[ U^{(0..n0-2)}(a'), U^{(0..c_1-1)}(y_1), ..., U^{(0..c_g-1)}(y_g) ],  a'<y_1<...<y_g,
   y_g' < a' + n0 + r_g' - 1  where r_g' = 1 + c_1 + ... + c_{g'-1}  (first index in the cluster),
which is the limit of H/(prod of Vandermonde factors / factorials) when each cluster collapses.
(C) with ">=" forces F >= 0 on every face (necessary condition), so a negative face value refutes (C)
and, via Step 3 'Necessity', would give K_{m',a'} < 0 somewhere.  The full composition (all c_r = 1)
is H itself.  The lattice scan evaluates H exactly at every point of an offset lattice in the region.
Usage: python3 c_faces.py OUT.json SEED NFACE m,a [m,a ...]"""
import sys, json, random, itertools, time
from fractions import Fraction as F
from bsp import Mval, det_flint, hermite


def compositions(N):
    for cuts in itertools.product([0, 1], repeat=N - 1):
        comp, c = [], 1
        for cut in cuts:
            if cut:
                comp.append(c); c = 1
            else:
                c += 1
        comp.append(c)
        yield comp


def face_val(mp, ap, n0, comp, ys):
    cols = [[Mval(ap + 1 + i, ap, d) for i in range(mp - 1)] for d in range(n0 - 1)]
    for c, y in zip(comp, ys):
        cols += [[Mval(ap + 1 + i, y, d) for i in range(mp - 1)] for d in range(c)]
    return det_flint([[cols[c][i] for c in range(mp - 1)] for i in range(mp - 1)])


def rq(lo, hi):
    den = random.choice([101, 1009, 100003])
    while True:
        v = lo + (hi - lo) * F(random.randint(1, den - 1), den)
        if lo < v < hi and v.denominator != 1:
            return v


def lattice(mp, ap, n0, step):
    N = mp - n0
    ub = [ap + n0 + r - 1 for r in range(1, N + 1)]
    grid = [ap + step / 2 + step * k for k in range(int((ub[-1] - ap) / step))]

    def rec(prefix, r):
        if r == N:
            yield list(prefix); return
        lo = prefix[-1] if prefix else ap
        for x in grid:
            if x > lo and x < ub[r]:
                prefix.append(x)
                yield from rec(prefix, r + 1)
                prefix.pop()
    yield from rec([], 0)


if __name__ == '__main__':
    out, seed, nface = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    random.seed(seed)
    pairs = [tuple(map(int, s.split(','))) for s in sys.argv[4:]]
    rep = []
    for (m, a) in pairs:
        for t in range(m - 1):
            mp, ap = m - t, a + t
            for n0 in range(3, mp):
                N = mp - n0
                if N < 2:
                    continue
                t0 = time.time()
                rec = {'chain': [m, a], 'level': [mp, ap], 'n0': n0, 'N': N, 'faces': [], 'lattice': None}
                for comp in compositions(N):
                    g = len(comp)
                    firsts = [1 + sum(comp[:k]) for k in range(g)]
                    neg, cnt = [], 0
                    for _ in range(nface):
                        ys, lo, ok = [], F(ap), True
                        for k in range(g):
                            hi = F(ap + n0 + firsts[k] - 1)
                            if hi <= lo:
                                ok = False; break
                            ys.append(rq(lo, hi)); lo = ys[-1]
                        if not ok:
                            continue
                        v = face_val(mp, ap, n0, comp, ys)
                        cnt += 1
                        if v <= 0:
                            neg.append({'y': [str(y) for y in ys], 'value': str(v)})
                    rec['faces'].append({'composition': comp, 'samples': cnt, 'nonpositive': len(neg), 'examples': neg[:3]})
                step = {2: F(1, 32), 3: F(1, 8), 4: F(1, 4), 5: F(1, 2)}[N]
                lat_n, lat_neg = 0, []
                for xs in lattice(mp, ap, n0, step):
                    v = hermite(mp, ap, n0, xs)
                    lat_n += 1
                    if v <= 0:
                        lat_neg.append({'x': [str(x) for x in xs], 'H': str(v)})
                rec['lattice'] = {'step': str(step), 'offset': str(step / 2), 'points': lat_n,
                                  'nonpositive': len(lat_neg), 'examples': lat_neg[:3]}
                rec['seconds'] = round(time.time() - t0, 1)
                rep.append(rec)
                nf = sum(f['nonpositive'] for f in rec['faces'])
                print(f"chain ({m},{a}) level ({mp},{ap}) n0={n0} N={N}: faces={len(rec['faces'])} "
                      f"face_samples={sum(f['samples'] for f in rec['faces'])} face_nonpos={nf} "
                      f"lattice(step {step})={lat_n} pts, nonpos={len(lat_neg)} [{rec['seconds']}s]", flush=True)
                json.dump(rep, open(out, 'w'), indent=1)
