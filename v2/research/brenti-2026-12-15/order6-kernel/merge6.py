#!/usr/bin/env python3
"""Join generator parts into one certificate JSON.

Usage: python3 merge6.py OUT.json PART0.json PART1.json ...
Output fields: m, a, D, tops (all nondecreasing cell tuples in combinations_with_replacement
order), tree (preorder code lists, one per top), stats (summed generator statistics; no wall
time, so the file is deterministic).
"""
import sys, json
from itertools import combinations_with_replacement


def main():
    out, parts = sys.argv[1], sys.argv[2:]
    P = [json.load(open(p)) for p in parts]
    m, a, D = P[0]['m'], P[0]['a'], P[0]['D']
    nparts = P[0]['nparts']
    assert sorted(p['part'] for p in P) == list(range(nparts))
    assert all((p['m'], p['a'], p['D'], p['nparts']) == (m, a, D, nparts) for p in P)
    tops = [list(t) for t in combinations_with_replacement(range(D + 1), m)]
    tree = [None] * len(tops)
    for p in P:
        for k, v in p['trees'].items():
            k = int(k)
            assert k % nparts == p['part'] and tree[k] is None
            tree[k] = v
    assert all(t is not None for t in tree)
    stats = {}
    for p in P:
        for k, v in p['stats'].items():
            if k in ('maxL', 'maxR'):
                stats[k] = max(stats.get(k, 0), v)
            else:
                stats[k] = stats.get(k, 0) + v
    with open(out, 'w') as fh:
        json.dump(dict(m=m, a=a, D=D, tops=tops, tree=tree, stats=stats), fh)
    print('merged', out, json.dumps(stats))


if __name__ == '__main__':
    main()
