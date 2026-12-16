#!/usr/bin/env python3
"""Generator: adaptive Bernstein-subdivision certificate for K_{m,a} >= 0 (C kernel).

Usage:
  python3 gen6.py m a [--part P/NP] [--out FILE] [--maxdepth L] [--maxnodes N] [--quiet]
                      [--only c0,...,c_{m-1}]   (process a single top pattern; for controls)

Same subdivision scheme, splitting rule ('widest': split the group whose interval has the
smallest level L, leftmost on ties) and preorder tree encoding as
order5/order-kernel/certifier/gen.py.  The minor signs are decided exactly by the C kernel
minors.c (float filter with a proven error bound, exact multimodular fallback).
With --part P/NP only the top patterns with index = P mod NP are processed; merge6.py joins
the parts into the certificate JSON (fields m, a, D, tops, tree, stats; no wall time).
"""
import sys, os, json, ctypes, time
from itertools import combinations_with_replacement
import numpy as np
from bern import Net, PRIMES, RMAX, NJ

HERE = os.path.dirname(os.path.abspath(__file__))


class Stats(ctypes.Structure):
    _fields_ = [('nminors', ctypes.c_int64), ('npos_float', ctypes.c_int64),
                ('nneg_float', ctypes.c_int64), ('nzero_struct', ctypes.c_int64),
                ('nzero_mod', ctypes.c_int64), ('npos_mod', ctypes.c_int64),
                ('nneg_mod', ctypes.c_int64), ('nmodprimes', ctypes.c_int64),
                ('maxR', ctypes.c_int64), ('has_neg', ctypes.c_int32),
                ('negJ', ctypes.c_int32 * 6), ('err', ctypes.c_int32)]


def load_lib():
    lib = ctypes.CDLL(os.path.join(HERE, 'libminors.so'))
    f = lib.scan_pattern
    P = ctypes.c_void_p
    f.argtypes = [ctypes.c_int, ctypes.c_int, P, P, P, P, P, P, P, ctypes.c_int,
                  ctypes.POINTER(Stats), ctypes.POINTER(ctypes.c_int64)]
    f.restype = ctypes.c_int
    return f


PRIMES_ARR = np.array(PRIMES, dtype=np.uint64)
INV_ARR = np.zeros((RMAX, RMAX), dtype=np.uint64)
for i, p in enumerate(PRIMES):
    for k, q in enumerate(PRIMES):
        if k != i:
            INV_ARR[i, k] = pow(q, -1, p)


def groups(pattern):
    g, start = [], 0
    for l in range(1, len(pattern) + 1):
        if l == len(pattern) or pattern[l] != pattern[start]:
            g.append((start, l))
            start = l
    return g


def children(pattern, l):
    c, num, L = pattern[l]
    left, right = (c, 2 * num, L + 1), (c, 2 * num + 1, L + 1)
    for (s, e) in groups(pattern):
        if s <= l < e:
            break
    r = e - s
    return [pattern[:s] + (left,) * k + (right,) * (r - k) + pattern[e:] for k in range(r, -1, -1)]


def choose_split(pattern):
    best = None
    for (s, e) in groups(pattern):
        key = (pattern[s][2], s)
        if best is None or key < best:
            best = key
    return best[1]


class Scanner:
    def __init__(self, m, a):
        self.net = Net(m, a)
        self.m, self.a, self.D = m, a, a + m - 2
        self.f = load_lib()

    def scan(self, pat, early=True):
        m = self.m
        packs = [self.net.packed(iv) for iv in pat]
        X = np.ascontiguousarray(np.stack([p[0] for p in packs]))
        XA = np.ascontiguousarray(np.stack([p[1] for p in packs]))
        W = np.ascontiguousarray(np.stack([p[2] for p in packs]))
        HB = np.ascontiguousarray(np.stack([p[3] for p in packs]))
        same = np.array([0] + [1 if pat[l] == pat[l - 1] else 0 for l in range(1, m)], dtype=np.int32)
        st = Stats()
        exp = ctypes.c_int64()
        rc = self.f(m, self.D, X.ctypes.data, XA.ctypes.data, W.ctypes.data, HB.ctypes.data,
                    PRIMES_ARR.ctypes.data, INV_ARR.ctypes.data, same.ctypes.data,
                    1 if early else 0, ctypes.byref(st), ctypes.byref(exp))
        if rc == 2:
            raise RuntimeError('kernel error (R > RMAX?) at %r' % (pat,))
        return rc, st, exp.value


def expected_count(pat, D):
    from math import comb
    n = 1
    for (s, e) in groups(pat):
        n *= comb(D + 1, e - s)
    return n


STAT_KEYS = ['nminors', 'npos_float', 'nneg_float', 'nzero_struct', 'nzero_mod', 'npos_mod',
             'nneg_mod', 'nmodprimes']


def certify(m, a, part=0, nparts=1, maxdepth=40, maxnodes=10 ** 7, verbose=True, only=None):
    S = Scanner(m, a)
    D = S.D
    tops = list(combinations_with_replacement(range(D + 1), m))
    trees = {}
    stats = dict(nodes=0, leaves=0, maxL=0, leaf_minors=0, zero_leaves=0,
                 internal_nodes=0, maxR=0)
    for k in STAT_KEYS:
        stats['leaf_' + k] = 0
    t0 = time.time()
    for ti, cells in enumerate(tops):
        if ti % nparts != part or (only is not None and ti not in only):
            continue
        stack = [tuple((c, 0, 0) for c in cells)]
        codes = []
        while stack:
            pat = stack.pop()
            stats['nodes'] += 1
            if stats['nodes'] > maxnodes:
                raise RuntimeError('too many nodes')
            rc, st, exp = S.scan(pat, early=True)
            stats['maxR'] = max(stats['maxR'], st.maxR)
            if rc == 0:
                assert st.nminors == exp == expected_count(pat, D), (pat, st.nminors, exp)
                codes.append(-1)
                stats['leaves'] += 1
                stats['leaf_minors'] += st.nminors
                for k in STAT_KEYS:
                    stats['leaf_' + k] += getattr(st, k)
                if st.nzero_struct + st.nzero_mod == st.nminors:
                    stats['zero_leaves'] += 1
                stats['maxL'] = max(stats['maxL'], max(iv[2] for iv in pat))
                continue
            stats['internal_nodes'] += 1
            maxL = max(iv[2] for iv in pat)
            if maxL >= maxdepth:
                raise RuntimeError('depth exceeded at %r (negative minor J=%r)'
                                   % (pat, list(st.negJ)[:m]))
            l = choose_split(pat)
            codes.append(l)
            if verbose:
                print('  split top %d %r at pos %d (neg J=%r)' % (ti, pat, l, list(st.negJ)[:m]),
                      flush=True)
            for c in reversed(children(pat, l)):
                stack.append(c)
        trees[ti] = codes
        if verbose and (ti % 500 == part or len(codes) > 1):
            print(ti, list(cells), 'nodes', len(codes), 't=%.1f' % (time.time() - t0), flush=True)
    return tops, trees, stats


def main():
    args = sys.argv[1:]
    m, a = int(args[0]), int(args[1])
    args = args[2:]
    part, nparts, out, maxdepth, maxnodes, verbose, only = 0, 1, None, 40, 10 ** 7, True, None
    while args:
        if args[0] == '--part':
            part, nparts = map(int, args[1].split('/')); args = args[2:]
        elif args[0] == '--out':
            out = args[1]; args = args[2:]
        elif args[0] == '--maxdepth':
            maxdepth = int(args[1]); args = args[2:]
        elif args[0] == '--maxnodes':
            maxnodes = int(args[1]); args = args[2:]
        elif args[0] == '--only':   # comma-separated cell tuples, e.g. 1,1,1,1,2,2 (testing)
            cells = tuple(int(x) for x in args[1].split(','))
            only = {list(combinations_with_replacement(range(a + m - 1), m)).index(cells)}
            args = args[2:]
        elif args[0] == '--quiet':
            verbose = False; args = args[1:]
        else:
            raise SystemExit('bad arg ' + args[0])
    t0 = time.time()
    tops, trees, stats = certify(m, a, part, nparts, maxdepth, maxnodes, verbose, only)
    print('STATS', json.dumps(stats), flush=True)
    print('wall %.1f s' % (time.time() - t0), flush=True)
    if out is None:
        out = 'part_m%d_a%d_%dof%d.json' % (m, a, part, nparts)
    with open(out, 'w') as fh:
        json.dump(dict(m=m, a=a, D=a + m - 2, part=part, nparts=nparts,
                       trees={str(k): v for k, v in trees.items()}, stats=stats), fh)


if __name__ == '__main__':
    main()
