r"""C-accelerated leaf census for the (C) items of a chain, by two routes, both through leafc.c:

  route P (projected):  N x N minors det[beta^g_J] of the projected system g = G U~_1 (hermite.py data);
  route F (full):       (mu-1) x (mu-1) minors det[F | beta_J] of the unprojected U_1 (check_chain.py data:
                        Cox-de Boor pieces, Fraction Bernstein coefficients, exact F).
Every top cell of D is one leaf (no subdivision); a leaf passes iff it has no negative minor and a positive
one (top cells have integer left ends, so no first-index condition applies).  If a leaf failed, the item
would be reported as not certified by this route (the Python certifier would then be needed to subdivide).

Usage: python3 -I -B run_leafc.py m a0 route [item filter mu,n0 ...] [--maxN K] [--cells i/K]
Writes certs/leafc_m{m}_a{a0}_{route}.json (deterministic) and prints one line per item.  With an item filter
the file name gets the suffix _part{mu}-{n0}_..., with --maxN K (only items with N <= K) the suffix _Nle{K},
with --cells i/K (only top cells with index = i mod K; join the parts with merge_cells.py) the suffix _cells{i}of{K}.
"""
import sys, os, json, subprocess, time
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import hermite
import check_chain

LEAFC = os.path.join(here, 'leafc')


def job_text(R, Fint, groups):
    k0 = len(Fint[0]) if Fint else 0
    parts = [f'{R} {k0} {len(groups)}']
    for i in range(R):
        for c in range(k0):
            parts.append(str(Fint[i][c]))
    for (vecs, r, need0) in groups:
        parts.append(f'{r} {len(vecs)} {need0}')
        for v in vecs:
            parts.append(' '.join(str(x) for x in v))
    return '\n'.join(parts) + '\n'


def groups_of(top):
    out = []
    for c in top:
        if out and out[-1][0] == c:
            out[-1][1] += 1
        else:
            out.append([c, 1])
    return out


def run_item(mu, b, n0, route, cells=None):
    """cells = (i, K): only the top cells with index = i mod K (in the canonical order of cells()); the
    record then carries 'cells_part': [i, K], and merge_cells.py joins the K parts into one item."""
    if route == 'P':
        it = hermite.HermiteItem(mu, b, n0)
        tops = [list(t) for t in it.cells()]
        R, Fint = it.N, []
        vec = lambda c: [list(v) for v in it.bern_vectors((c, 0, 0))]
    else:
        fr_ = check_chain.FullRoute(mu, b, n0)
        tops = fr_.cells()
        R, Fint = fr_.R, fr_.Fint
        vec = lambda c: fr_.vectors((c, 0, 0))
    if cells is not None:
        tops = [t for j, t in enumerate(tops) if j % cells[1] == cells[0]]
    proc = subprocess.Popen([LEAFC], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    res = []
    tot = {'leaves': 0, 'minors': 0, 'zero_minors': 0, 'neg': 0, 'fallback': 0, 'fallback_zero': 0, 'pruned_zero': 0}
    ok = True
    for top in tops:
        gr = [(vec(c), r, 0) for (c, r) in groups_of(top)]
        proc.stdin.write(job_text(R, Fint, gr))
        proc.stdin.flush()
        line = proc.stdout.readline().split()
        assert line[0] == 'RES', line
        total, zero, neg, pos, posm, fb, fbz, pruned = map(int, line[1:])
        leaf_ok = (neg == 0 and posm > 0)
        ok &= leaf_ok
        tot['leaves'] += 1
        tot['minors'] += total
        tot['zero_minors'] += zero
        tot['neg'] += neg
        tot['fallback'] += fb
        tot['fallback_zero'] += fbz
        tot['pruned_zero'] += pruned
        res.append({'top': top, 'minors': total, 'zero': zero, 'neg': neg, 'pos': pos, 'fallback': fb, 'pruned': pruned,
                    'pass': leaf_ok})
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0
    out = {'item': 'C', 'mu': mu, 'b': b, 'n0': n0, 'N': mu - n0, 'route': route, 'pass': bool(ok),
           'tops': tops, 'trees': [[-1] for _ in tops], 'stats': tot, 'leaf_results': res}
    if cells is not None:
        out['cells_part'] = list(cells)
    return out


if __name__ == '__main__':
    m, a0, route = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    assert route in ('P', 'F')
    args = sys.argv[4:]
    maxN = None
    cells = None
    if '--cells' in args:
        i = args.index('--cells')
        cells = tuple(map(int, args[i + 1].split('/')))
        args = args[:i] + args[i + 2:]
    if '--maxN' in args:
        i = args.index('--maxN')
        maxN = int(args[i + 1])
        args = args[:i] + args[i + 2:]
    want = {tuple(map(int, s.split(','))) for s in args} or None
    t0 = time.time()
    items = []
    for mu in range(m, 3, -1):
        b = a0 + m - mu
        for n0 in range(3, mu):
            if want and (mu, n0) not in want:
                continue
            if maxN is not None and mu - n0 > maxN:
                continue
            t = time.time()
            r = run_item(mu, b, n0, route, cells)
            items.append(r)
            print(f'[{route}] H^({mu},{b})_{n0 - 1} N={mu - n0}: {"PASS" if r["pass"] else "FAIL"} {r["stats"]} '
                  f'[{time.time() - t:.1f}s]', flush=True)
    out = {'target': [m, a0], 'route': route, 'items': items, 'pass': all(r['pass'] for r in items)}
    suffix = '' if not want else '_part' + '_'.join(f'{a}-{c}' for a, c in sorted(want))
    suffix += '' if maxN is None else f'_Nle{maxN}'
    suffix += '' if cells is None else f'_cells{cells[0]}of{cells[1]}'
    fn = os.path.join(here, 'certs', f'leafc_m{m}_a{a0}_{route}{suffix}.json')
    with open(fn, 'w') as f:
        json.dump(out, f, sort_keys=True, separators=(',', ':'))
        f.write('\n')
    print(f'LEAFC route {route} ({m},{a0}): {"ALL (C) ITEMS PASS" if out["pass"] else "NOT ALL PASS"} '
          f'[{time.time() - t0:.0f}s]', flush=True)
