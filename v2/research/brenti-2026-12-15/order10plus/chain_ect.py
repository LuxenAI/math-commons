r"""(A_mu), mu = 2..r, for the a.e. chain (r, theta) of GLUING-AE Corollary 5.1 / Theorem 7.3:
stage mu has b(mu) = theta + r - mu, and (A_mu) = ECT(mu, b(mu)).

Usage: python3 -I -B chain_ect.py r theta [--out FILE]
Writes certs/ect_r{r}_t{theta}.json (deterministic: sorted keys, no timings) unless --out is given;
timings go to stdout only.  Every item is evaluated (no early stop), so a failing chain lists every
failing item with an exact witness.
"""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ectc

HERE = os.path.dirname(os.path.abspath(__file__))


def run(r, theta, log=print):
    assert theta >= r + 1, 'the chain needs theta >= r+1'
    out = {'kind': 'ECT items (A_mu) of the a.e. chain', 'r': r, 'theta': theta,
           'stages': [{'mu': mu, 'b': theta + r - mu} for mu in range(2, r + 1)],
           'certifier': 'order10plus/ectc.py (Bareiss leading minors over Z[t]; integer Bernstein leaves; '
                        'exact two-sided knot values)', 'maxlevel': ectc.MAXLEVEL, 'items': []}
    allpass = True
    for mu in range(2, r + 1):
        b = theta + r - mu
        t0 = time.time()
        it = ectc.ect_item(mu, b)
        allpass &= it['pass']
        out['items'].append(it)
        bad = [(w['k'], p['j'], (p.get('witness') or {}).get('x'))
               for w in it['wronskians'] for p in w['pieces'] if not p['piece_ok']]
        split = sum(p['bernstein_code'].count('1') for w in it['wronskians'] for p in w['pieces']
                    if 'bernstein_code' in p)
        maxdeg = max(p['degree'] for w in it['wronskians'] for p in w['pieces'])
        log(f'(A) ECT({mu},{b}): {"PASS" if it["pass"] else "FAIL"} leaves={it["leaves"]} splits={split} '
            f'maxdeg={maxdeg} bad={bad[:3]} [{time.time() - t0:.1f}s]', flush=True)
    out['pass'] = allpass
    return out


if __name__ == '__main__':
    r, theta = int(sys.argv[1]), int(sys.argv[2])
    fn = os.path.join(HERE, 'certs', f'ect_r{r}_t{theta}.json')
    if '--out' in sys.argv:
        fn = sys.argv[sys.argv.index('--out') + 1]
    t0 = time.time()
    res = run(r, theta)
    with open(fn, 'w') as f:
        json.dump(res, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'ECT chain (r={r}, theta={theta}): {"ALL ITEMS PASS" if res["pass"] else "FAIL"} '
          f'-> {os.path.relpath(fn, HERE)} [{time.time() - t0:.1f}s]', flush=True)
    sys.exit(0 if res['pass'] else 1)
