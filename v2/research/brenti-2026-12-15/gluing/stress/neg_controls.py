r"""Item 4 (negative controls), extended.  Exact arithmetic throughout.

For every (m,a) with a >= m+1 at which K_{m,a} has a KNOWN EXACT NEGATIVE we
  (i)  recompute the witness value exactly with two evaluators (truncated powers + flint det;
       Cox-de Boor + Fraction Gaussian elimination) and record how many points lie below a (n0) and
       beyond a (N);
  (ii) locate a failing hypothesis of Theorem G exactly: an x in an open unit piece of (0,a) with
       W_k(M_a..M_{a+k-1})(x) < 0 for some 2 <= k <= m, i.e. (A) = ECT(m,a) fails at the top level.
Sources of exact negatives:
  - hunter witnesses (../../order5/order-kernel/hunter/witnesses_final.json), pairs with a >= m+1;
  - counterex.txt line for (8,12) (../../order5/order-kernel/theory/counterex.txt);
  - NEW, constructed here for (8,9),(8,10),(8,11),(9,10..14),(10,11..16): a cluster of k points at the
    exact W_k-negative point x with spacing h (K_{k,a} = h^{k(k-1)/2} V W_k(x)/prod r! + O(h^...)),
    then closure (i): append s_k in (a+k-1,a+k), ..., which multiplies K by M_{a+k}(s_k) > 0.
    Every constructed witness is re-evaluated exactly; nothing relies on the asymptotics.
Usage: python3 neg_controls.py OUT.json"""
import sys, json, os, time
from fractions import Fraction as F
from math import factorial
from bsp import K, K_cdb, Mval, det_flint

HERE = os.path.dirname(os.path.abspath(__file__))
OK = os.path.join(HERE, '..', '..', 'order5', 'order-kernel')


def wk(k, b, x):
    return det_flint([[Mval(b + i, x, r) for i in range(k)] for r in range(k)])


def find_neg_wronskian(k, b, grid=64):
    """smallest-valued exact grid point x = j + i/grid (open pieces only) with W_k < 0 (scaled by
    prod M_{b+i}(x)^? not needed: we only need the sign).  Returns (x, W) of the most negative
    scale-free ratio W/prod M_{b+i}(x), or None."""
    best = None
    for j in range(b):
        for i in range(1, grid):
            x = F(j * grid + i, grid)
            w = wk(k, b, x)
            if w < 0:
                den = 1
                for t in range(k):
                    den *= Mval(b + t, x)
                r = w / den
                if best is None or r < best[2]:
                    best = (x, w, r)
    return best


def cluster_witness(k, a, x):
    for e in range(2, 9):
        for base in (1, 2, 5):
            h = F(1, base * 10 ** e)
            s = [x + h * (2 * l - (k - 1)) / 2 for l in range(k)]
            if int(s[0]) != int(s[-1]) or s[0] <= 0:
                continue
            v = K(k, a, s)
            if v < 0:
                return s, v, h
    return None


def extend_closure(s, k, a, m):
    s = list(s)
    for t in range(k, m):
        s.append(F(2 * (a + t) - 1, 2))  # midpoint of (a+t-1, a+t)
    return s


def nsplit(s, a):
    return sum(1 for x in s if x < a), sum(1 for x in s if x > a)


if __name__ == '__main__':
    out = sys.argv[1]
    rep = {'witnesses': [], 'notes': []}
    wit = []
    for w in json.load(open(os.path.join(OK, 'hunter', 'witnesses_final.json'))):
        if w['a'] >= w['m'] + 1:
            wit.append((w['m'], w['a'], [F(v) for v in w['s']], 'hunter/witnesses_final.json'))
    for line in open(os.path.join(OK, 'theory', 'counterex.txt')):
        if line.startswith('K_{8,12}'):
            pts = line.split('s = ')[1].strip().strip('[]').replace("'", '').split(',')
            wit.append((8, 12, [F(p.strip()) for p in pts], 'theory/counterex.txt'))
    # constructed witnesses
    targets = [(8, 9), (8, 10), (8, 11), (9, 10), (9, 11), (9, 12), (9, 13), (9, 14),
               (10, 11), (10, 12), (10, 13), (10, 14), (10, 15), (10, 16)]
    negW = {}
    for (m, a) in targets:
        t0 = time.time()
        built = None
        for k in range(2, m + 1):
            key = (k, a)
            if key not in negW:
                negW[key] = find_neg_wronskian(k, a)
            if negW[key] is not None:
                x, wv, r = negW[key]
                cw = cluster_witness(k, a, x)
                if cw:
                    s, v, h = cw
                    built = (extend_closure(s, k, a, m), k, x, h)
                    break
        if built is None:
            rep['notes'].append(f'({m},{a}): no exact negative constructed'); continue
        s, k, x, h = built
        wit.append((m, a, s, f'constructed here: cluster of {k} points at x={x} spacing h={h}, closure (i) to m={m}'))
        print(f'constructed ({m},{a}) from W_{k} at x={x} in {time.time()-t0:.1f}s', flush=True)
    for (m, a, s, src) in wit:
        t0 = time.time()
        assert all(s[i] < s[i + 1] for i in range(m - 1)) and s[0] > 0
        v1 = K(m, a, s)
        v2 = K_cdb(m, a, s) if m <= 9 else None
        n0, N = nsplit(s, a)
        rec = {'m': m, 'a': a, 'source': src, 's': [str(x) for x in s], 'K': str(v1), 'K_float': float(v1),
               'K_negative': v1 < 0, 'second_evaluator_agrees': (v2 == v1) if v2 is not None else 'skipped(m=10)',
               'n0_below_a': n0, 'N_beyond_a': N}
        # failing hypothesis: top-level ECT(m,a)
        fails = []
        for k in range(2, m + 1):
            key = (k, a)
            if key not in negW:
                negW[key] = find_neg_wronskian(k, a)
            if negW[key] is not None:
                x, wv, r = negW[key]
                assert wk(k, a, x) == wv and wv < 0
                fails.append({'hypothesis': f'(A) ECT({m},{a}): W_{k}(M_{a}..M_{a+k-1}) > 0 on (0,{a})',
                              'k': k, 'x': str(x), 'W_k(x)': str(wv), 'W_k_float': float(wv),
                              'scale_free_ratio_float': float(r)})
        rec['failing_hypotheses_found'] = fails
        rec['some_hypothesis_fails'] = len(fails) > 0
        rec['seconds'] = round(time.time() - t0, 1)
        rep['witnesses'].append(rec)
        print(f"({m},{a}) K<0:{v1<0} 2nd-eval:{rec['second_evaluator_agrees']} n0={n0} N={N} "
              f"ECT fails at k={[f['k'] for f in fails]} e.g. x={fails[0]['x'] if fails else None}", flush=True)
        json.dump(rep, open(out, 'w'), indent=1)
    rep['all_consistent'] = all(r['K_negative'] and r['some_hypothesis_fails'] for r in rep['witnesses'])
    json.dump(rep, open(out, 'w'), indent=1)
    print('ALL NEGATIVE CONTROLS CONSISTENT:', rep['all_consistent'])
