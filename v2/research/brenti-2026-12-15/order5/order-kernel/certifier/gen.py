"""Generator: adaptive Bernstein/BB-net minor certificate for K_{m,a} >= 0.

Usage: python3 gen.py m a [strategy] [maxnodes]
Writes cert_m{m}_a{a}.json (tree in preorder) and prints statistics.
"""
import sys, json, time
from itertools import combinations_with_replacement
import numpy as np
from bbcore import Kernel, pattern_minors


def groups(pattern):
    g = []
    start = 0
    for l in range(1, len(pattern) + 1):
        if l == len(pattern) or pattern[l] != pattern[start]:
            g.append((start, l))
            start = l
    return g


def children(pattern, l):
    """Split the interval at position l (and its whole group)."""
    iv = pattern[l]
    c, num, L = iv
    left = (c, 2 * num, L + 1)
    right = (c, 2 * num + 1, L + 1)
    for (s, e) in groups(pattern):
        if s <= l < e:
            break
    r = e - s
    out = []
    for k in range(r, -1, -1):  # k points in left half
        ch = pattern[:s] + (left,) * k + (right,) * (r - k) + pattern[e:]
        out.append(ch)
    return out


def choose_split(K, pattern, minors, idxs, strategy):
    """'widest': split the coarsest interval of the pattern (leftmost on ties)."""
    gs = groups(pattern)
    if strategy == 'widest':
        best = None
        for (s, e) in gs:
            L = pattern[s][2]
            key = (L, s)
            if best is None or key < best[0]:
                best = (key, s)
        return best[1]
    raise ValueError(strategy)


def certify(m, a, strategy='widest', maxnodes=10 ** 7, maxdepth=40, verbose=True):
    K = Kernel(m, a)
    D = K.D
    tops = [tuple((c, 0, 0) for c in cs)
            for cs in combinations_with_replacement(range(D + 1), m)]
    tree = []  # preorder list of codes per top pattern
    stats = dict(nodes=0, leaves=0, maxL=0, minors=0, zero_leaves=0)
    t0 = time.time()
    for ti, top in enumerate(tops):
        stack = [top]
        codes = []
        while stack:
            pat = stack.pop()
            stats['nodes'] += 1
            if stats['nodes'] > maxnodes:
                raise RuntimeError('too many nodes')
            mins, idxs = pattern_minors(K, pat)
            stats['minors'] += len(mins)
            ok = all(x >= 0 for x in mins)
            if ok:
                codes.append(-1)
                stats['leaves'] += 1
                if all(x == 0 for x in mins):
                    stats['zero_leaves'] += 1
                continue
            maxL = max(iv[2] for iv in pat)
            if maxL >= maxdepth:
                raise RuntimeError('depth exceeded at %r' % (pat,))
            l = choose_split(K, pat, mins, idxs, strategy)
            codes.append(l)
            ch = children(pat, l)
            stats['maxL'] = max(stats['maxL'], pat[l][2] + 1)
            for c in reversed(ch):
                stack.append(c)
        tree.append(codes)
        if verbose and (ti % 50 == 0 or len(codes) > 1):
            print(ti, [iv[0] for iv in top], 'nodes', len(codes),
                  't=%.1f' % (time.time() - t0), flush=True)
    stats['time'] = time.time() - t0
    return tops, tree, stats


if __name__ == '__main__':
    m, a = int(sys.argv[1]), int(sys.argv[2])
    strategy = sys.argv[3] if len(sys.argv) > 3 else 'widest'
    tops, tree, stats = certify(m, a, strategy)
    print(stats)
    with open('cert_m%d_a%d.json' % (m, a), 'w') as fh:
        json.dump(dict(m=m, a=a, D=a + m - 2, tops=[[iv[0] for iv in t] for t in tops],
                       tree=tree, stats=stats), fh)
