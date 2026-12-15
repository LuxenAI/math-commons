r"""Join the K cell-parts of one (C) item produced by  run_leafc.py m a0 route mu,n0 --cells i/K  (i = 0..K-1)
into one item record, after checking that the parts' top cells are disjoint and together are exactly the cells
of D^{(mu,b)}_{n0} (recomputed here from hermite.py for route P, from check_chain.py for route F).

Usage: python3 -I -B merge_cells.py m a0 route mu n0 K
Reads  certs/leafc_m{m}_a{a0}_{route}_part{mu}-{n0}_cells{i}of{K}.json  for i < K
Writes certs/leafc_m{m}_a{a0}_{route}_part{mu}-{n0}.json  (same format as an unsplit run_leafc.py item file)
"""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import hermite
import check_chain


def main(m, a0, route, mu, n0, K):
    b = a0 + m - mu
    if route == 'P':
        cells = [list(t) for t in hermite.HermiteItem(mu, b, n0).cells()]
    else:
        cells = [list(t) for t in check_chain.FullRoute(mu, b, n0).cells()]
    by_top = {}
    for i in range(K):
        fn = os.path.join(here, 'certs', f'leafc_m{m}_a{a0}_{route}_part{mu}-{n0}_cells{i}of{K}.json')
        d = json.load(open(fn))
        assert d['target'] == [m, a0] and d['route'] == route and len(d['items']) == 1
        it = d['items'][0]
        assert (it['mu'], it['b'], it['n0'], it['cells_part']) == (mu, b, n0, [i, K])
        assert [r['top'] for r in it['leaf_results']] == it['tops']
        assert it['tops'] == [t for j, t in enumerate(cells) if j % K == i], f'part {i}: wrong cell set'
        for r in it['leaf_results']:
            key = tuple(r['top'])
            assert key not in by_top
            by_top[key] = r
    assert sorted(by_top) == sorted(tuple(t) for t in cells), 'parts do not cover D exactly'
    res = [by_top[tuple(t)] for t in cells]
    tot = {'leaves': len(res), 'minors': 0, 'zero_minors': 0, 'neg': 0, 'fallback': 0, 'fallback_zero': None,
           'pruned_zero': 0}
    # fallback_zero is only available as a per-part total
    fbz = 0
    for i in range(K):
        fn = os.path.join(here, 'certs', f'leafc_m{m}_a{a0}_{route}_part{mu}-{n0}_cells{i}of{K}.json')
        fbz += json.load(open(fn))['items'][0]['stats']['fallback_zero']
    tot['fallback_zero'] = fbz
    for r in res:
        tot['minors'] += r['minors']
        tot['zero_minors'] += r['zero']
        tot['neg'] += r['neg']
        tot['fallback'] += r['fallback']
        tot['pruned_zero'] += r['pruned']
    ok = all(r['pass'] and r['neg'] == 0 for r in res)
    item = {'item': 'C', 'mu': mu, 'b': b, 'n0': n0, 'N': mu - n0, 'route': route, 'pass': bool(ok),
            'tops': cells, 'trees': [[-1] for _ in cells], 'stats': tot, 'leaf_results': res,
            'merged_from_cell_parts': K}
    out = {'target': [m, a0], 'route': route, 'items': [item], 'pass': bool(ok)}
    fn = os.path.join(here, 'certs', f'leafc_m{m}_a{a0}_{route}_part{mu}-{n0}.json')
    with open(fn, 'w') as f:
        json.dump(out, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'[{route}] H^({mu},{b})_{n0 - 1} N={mu - n0}: merged {K} cell parts: {"PASS" if ok else "FAIL"} {tot}')
    return ok


if __name__ == '__main__':
    m, a0, route, mu, n0, K = sys.argv[1:7]
    sys.exit(0 if main(int(m), int(a0), route, int(mu), int(n0), int(K)) else 1)
