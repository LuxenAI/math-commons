r"""Cross-compare the (C)-item censuses of all available routes for a target (m, a0):

  python certifier   certs/chain_m{m}_a{a0}.json          (hermite.py, projected N x N minors)
  leafc route P       certs/chain_m{m}_a{a0}_leafc.json    or certs/leafc_m{m}_a{a0}_P.json
  leafc route F       certs/leafc_m{m}_a{a0}_F.json        (full (mu-1) x (mu-1) minors, checker data)

For every (C) item: the same set of top cells, every route PASS, and identical totals of leaf minors and of
zero minors (the minors of the routes differ by positive factors only, so their zero patterns coincide).
For leafc routes also per top cell.  Prints COMPARE: CONSISTENT at the end.
"""
import sys, os, json
here = os.path.dirname(os.path.abspath(__file__))


def load(fn):
    p = os.path.join(here, 'certs', fn)
    return json.load(open(p)) if os.path.exists(p) else None


def main(m, a0, partial=False):
    """partial=True (for a partially attempted target): items present in only one route are listed as not
    compared instead of counting as an inconsistency; items present in two or more routes are compared."""
    routes = {}
    c = load(f'chain_m{m}_a{a0}.json')
    if c:
        routes['python'] = {(it['mu'], it['n0']): it for it in c['items']
                            if it['item'] == 'C' and not it.get('not_attempted')}
    c = load(f'chain_m{m}_a{a0}_leafc.json')
    if c:
        routes['leafcP(chain)'] = {(it['mu'], it['n0']): it for it in c['items']
                                   if it['item'] == 'C' and not it.get('not_attempted')}
    for r in ('P', 'F'):
        files = sorted(fn for fn in os.listdir(os.path.join(here, 'certs'))
                       if (fn == f'leafc_m{m}_a{a0}_{r}.json' or fn.startswith(f'leafc_m{m}_a{a0}_{r}_')) and '_cells' not in fn)
        d = {}
        for fn in files:
            for it in load(fn)['items']:
                k = (it['mu'], it['n0'])
                assert k not in d or d[k] == it, f'conflicting duplicate {k} in {fn}'
                d[k] = it
        if d:
            routes['leafc' + r] = d
    names = sorted(routes)
    print('routes:', names)
    keys = sorted(set().union(*[set(v) for v in routes.values()]))
    ok = len(names) >= 2
    ncompared = 0
    for k in keys:
        present = [n for n in names if k in routes[n]]
        label = f'H^({k[0]},{a0 + m - k[0]})_{k[1] - 1}'
        if len(present) != len(names):
            if partial and len(present) == 1:
                passed = routes[present[0]][k]['pass']
                ok &= passed
                print(f'{label}: only in route {present[0]} (PASS {passed}); not compared')
                continue
            if not partial:
                print(f'item {k}: missing in some route ({present})')
                ok = False
                continue
        its = [routes[n][k] for n in present]
        tops = {n: sorted(map(tuple, routes[n][k]['tops'])) for n in present}
        same_tops = len({tuple(v) for v in tops.values()}) == 1
        tot = {n: (routes[n][k]['stats']['minors'], routes[n][k]['stats']['zero_minors']) for n in present}
        same_tot = len(set(tot.values())) == 1
        allpass = all(it['pass'] for it in its)
        per_top = True
        lr = [routes[n][k].get('leaf_results') for n in present if routes[n][k].get('leaf_results')]
        if len(lr) >= 2:
            a = {tuple(x['top']): (x['minors'], x['zero'], x['neg']) for x in lr[0]}
            for other in lr[1:]:
                b = {tuple(x['top']): (x['minors'], x['zero'], x['neg']) for x in other}
                per_top &= (a == b)
        good = same_tops and same_tot and allpass and per_top
        ok &= good
        ncompared += 1
        print(f'{label}: routes {present}: tops equal {same_tops}, totals {list(tot.values())[0]} '
              f'equal {same_tot}, all PASS {allpass}, per-top equal {per_top}')
    print(f'{ncompared} items compared')
    print('COMPARE:', 'CONSISTENT' if ok else 'INCONSISTENT')
    return ok


if __name__ == '__main__':
    sys.exit(0 if main(int(sys.argv[1]), int(sys.argv[2]), partial='--partial' in sys.argv) else 1)
