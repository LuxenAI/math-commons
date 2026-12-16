r"""Certify every hypothesis of Corollary 5.1 (GLUING.md) for the chain of a target (m, a0):

    (m, a0) <- (m-1, a0+1) <- ... <- (2, a0+m-2) <- (1, a0+m-1),   stage mu has b(mu) = a0 + m - mu.

  (A_mu)  ECT(mu, b(mu))                                       for mu = 2..m        (ect.py)
  (C_mu)  H^{(mu,b(mu))}_{n0-1} > 0 on D^{(mu,b(mu))}_{n0}       for mu = 4..m, 3 <= n0 <= mu-1   (hermite.py)

Every item is evaluated (the run does not stop at the first failure), so a failing chain reports all failing
hypotheses.  Output: certs/chain_m{m}_a{a0}.json (deterministic: sorted keys, no timings) and a log line per
item on stdout.

Usage:  python3 -I -B chain.py m a0 [--maxlevel L] [--samples S] [--engine python|leafc] [--skip mu,n0 ...]
"""
import sys, os, json, random, time
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ect
import hermite


def sample_points(item, n, seed):
    """Deterministic random rational points of D (one cell chosen at random, coordinates sorted)."""
    rng = random.Random(seed)
    cells = item.cells()
    pts = []
    for _ in range(n):
        cs = rng.choice(cells)
        x = sorted(Fraction(c) + Fraction(rng.randint(1, 4095), 4096) for c in cs)
        # within one cell several coordinates may coincide after sorting only if equal draws: redraw then
        if len(set(x)) < len(x):
            continue
        pts.append(x)
    return pts


def run_chain(m, a0, maxlevel=hermite.MAXLEVEL, samples=40, log=print, engine='python', skip=()):
    out = {'target': [m, a0], 'stages': [], 'items': [], 'convention':
           'GLUING.md Corollary 5.1: stage (mu, b) with b = a0 + m - mu; (A) ECT(mu,b) for mu>=2; '
           '(C) H^{(mu,b)}_{n0-1} > 0 on D^{(mu,b)}_{n0} for 3 <= n0 <= mu-1'}
    allpass = True
    for mu in range(m, 0, -1):
        b = a0 + m - mu
        out['stages'].append({'mu': mu, 'b': b, 'b_ge_mu_plus_1': b >= mu + 1})
        if b < mu + 1:
            allpass = False
    for mu in range(2, m + 1):
        b = a0 + m - mu
        t = time.time()
        r = ect.ect_item(mu, b)
        allpass &= r['pass']
        out['items'].append(r)
        bad = [(w['k'], p['j'], p.get('min_scan_x'), p.get('min_scan_value'))
               for w in r['wronskians'] for p in w['pieces'] if not (p.get('bernstein_ok') and p.get('sturm_ok'))]
        log(f'(A) ECT({mu},{b}): {"PASS" if r["pass"] else "FAIL"} leaves={r["leaves"]} '
            f'bad={bad[:3]} [{time.time() - t:.1f}s]')
    for mu in range(4, m + 1):
        b = a0 + m - mu
        for n0 in range(3, mu):
            t = time.time()
            if (mu, n0) in skip:
                out['items'].append({'item': 'C', 'mu': mu, 'b': b, 'n0': n0, 'N': mu - n0, 'pass': False,
                                     'not_attempted': True})
                allpass = False
                log(f'(C) H^({mu},{b})_{n0 - 1}, N={mu - n0}: NOT ATTEMPTED (skipped by request)')
                continue
            it = hermite.HermiteItem(mu, b, n0)
            if engine == 'python':
                r = hermite.certify_item(it, maxlevel=maxlevel)
            else:
                # leafc.c census of the same projected leaf minors (route P of run_leafc.py), top cells only
                import run_leafc
                rc = run_leafc.run_item(mu, b, n0, 'P')
                r = {'item': 'C', 'mu': mu, 'b': b, 'n0': n0, 'N': it.N, 'd': it.d, 'G': it.G,
                     'pivot_rows': it.P, 'kappa_sign': it.kappa_sign, 'F': it.F, 'tops': rc['tops'],
                     'trees': rc['trees'], 'pass': rc['pass'], 'engine': 'leafc route P',
                     'stats': {'leaves': rc['stats']['leaves'], 'minors': rc['stats']['minors'],
                               'zero_minors': rc['stats']['zero_minors'], 'split_nodes': 0, 'maxlevel': 0,
                               'fallback': rc['stats']['fallback'], 'pruned_zero': rc['stats']['pruned_zero']},
                     'failures': [x for x in rc['leaf_results'] if not x['pass']]}
            # exact sampling cross-check (not part of the proof)
            pts = sample_points(it, samples, seed=1000 * mu + 10 * b + n0)
            neg = []
            for x in pts:
                h = it.H_exact(x)
                if h <= 0:
                    neg.append([str(v) for v in x])
            r['sample_check'] = {'points': len(pts), 'H_le_0': len(neg), 'examples': neg[:3]}
            allpass &= r['pass']
            out['items'].append(r)
            log(f'(C) H^({mu},{b})_{n0 - 1}, N={mu - n0}: {"PASS" if r["pass"] else "FAIL"} '
                f'tops={len(r["tops"])} stats={r["stats"]} samples<=0: {len(neg)}/{len(pts)} '
                f'fail={r["failures"][:1]} [{time.time() - t:.1f}s]')
    out['pass'] = bool(allpass)
    out['hermite_engine'] = engine
    out['summary'] = [
        ({'item': 'ECT', 'mu': r['mu'], 'b': r['b'], 'pass': r['pass'], 'leaves': r['leaves']}
         if r['item'] == 'ECT' else
         ({'item': 'C', 'mu': r['mu'], 'b': r['b'], 'n0': r['n0'], 'N': r['N'], 'pass': False,
           'not_attempted': True} if r.get('not_attempted') else
          {'item': 'C', 'mu': r['mu'], 'b': r['b'], 'n0': r['n0'], 'N': r['N'], 'pass': r['pass'],
           'tops': len(r['tops']), **r['stats']}))
        for r in out['items']]
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    m, a0 = int(args[0]), int(args[1])
    maxlevel = int(args[args.index('--maxlevel') + 1]) if '--maxlevel' in args else hermite.MAXLEVEL
    samples = int(args[args.index('--samples') + 1]) if '--samples' in args else 40
    engine = args[args.index('--engine') + 1] if '--engine' in args else 'python'
    skip = {tuple(map(int, args[i + 1].split(','))) for i, a in enumerate(args) if a == '--skip'}
    t0 = time.time()
    res = run_chain(m, a0, maxlevel=maxlevel, samples=samples, log=lambda s: print(s, flush=True), engine=engine, skip=skip)
    here = os.path.dirname(os.path.abspath(__file__))
    tag = '' if engine == 'python' else '_leafc'
    fn = os.path.join(here, 'certs', f'chain_m{m}_a{a0}{tag}.json')
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'CHAIN ({m},{a0}): {"ALL HYPOTHESES CERTIFIED" if res["pass"] else "NOT CERTIFIED"} '
          f'-> certs/chain_m{m}_a{a0}{tag}.json [{time.time() - t0:.0f}s]', flush=True)
