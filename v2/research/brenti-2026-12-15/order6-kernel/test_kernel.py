#!/usr/bin/env python3
"""Validation of the C kernel against exact Python integer determinants.

(1) Real patterns: for each pattern the kernel is run without early exit and its counts of
    positive / zero / negative minors are compared with an exact enumeration in Python
    (fraction-free Bareiss elimination on the primitive integer vectors).
(2) Synthetic near-singular 6x6 integer matrices (D = 0, one column per position), built so
    that |det| is far below the float threshold; this forces the multimodular path and checks
    both signs and zero.  Also random generic matrices.
Usage: python3 test_kernel.py
"""
import random, sys, time
from itertools import combinations, product
from math import comb
import numpy as np
from bern import Net, pack_cols, NJ
from gen6 import Scanner, groups, Stats, PRIMES_ARR, INV_ARR, load_lib
import ctypes


def bareiss(M):
    M = [row[:] for row in M]
    n = len(M)
    sign, prev = 1, 1
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None:
                return 0
            M[k], M[sw] = M[sw], M[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]


def exact_counts(net, pat):
    m, D = net.m, net.D
    cols = [net.int_cols(iv) for iv in pat]
    gs = groups(pat)
    choices = [list(combinations(range(D + 1), e - s)) for (s, e) in gs]
    pos = zero = neg = 0
    for combo in product(*choices):
        J = [j for g in combo for j in g]
        M = [[cols[l][J[l]][t] for l in range(m)] for t in range(m)]
        d = bareiss(M)
        if d > 0:
            pos += 1
        elif d == 0:
            zero += 1
        else:
            neg += 1
    return pos, zero, neg


def kernel_counts(S, pat):
    rc, st, exp = S.scan(pat, early=False)
    assert st.nminors == exp
    return (st.npos_float + st.npos_mod, st.nzero_struct + st.nzero_mod,
            st.nneg_float + st.nneg_mod), st


def test_patterns(m, a, pats):
    S = Scanner(m, a)
    for pat in pats:
        t0 = time.time()
        k, st = kernel_counts(S, pat)
        e = exact_counts(S.net, pat)
        ok = k == e
        print('(%d,%d) %r: kernel %r exact %r %s  [mod-path minors %d, maxR %d] %.1fs'
              % (m, a, pat, k, e, 'OK' if ok else 'MISMATCH', st.nzero_mod + st.npos_mod + st.nneg_mod,
                 st.maxR, time.time() - t0), flush=True)
        assert ok


def run_single(f, cols):
    """kernel on a 6x6 matrix given as 6 column vectors (m=6, D=0)."""
    m = len(cols)
    packs = [pack_cols([c], m) for c in cols]
    X = np.ascontiguousarray(np.stack([p[0] for p in packs]))
    XA = np.ascontiguousarray(np.stack([p[1] for p in packs]))
    W = np.ascontiguousarray(np.stack([p[2] for p in packs]))
    HB = np.ascontiguousarray(np.stack([p[3] for p in packs]))
    same = np.zeros(m, dtype=np.int32)
    st = Stats()
    exp = ctypes.c_int64()
    rc = f(m, 0, X.ctypes.data, XA.ctypes.data, W.ctypes.data, HB.ctypes.data,
           PRIMES_ARR.ctypes.data, INV_ARR.ctypes.data, same.ctypes.data, 0, ctypes.byref(st),
           ctypes.byref(exp))
    assert rc in (0, 1) and st.nminors == 1
    s = 1 if (st.npos_float + st.npos_mod) else (-1 if (st.nneg_float + st.nneg_mod) else 0)
    path = 'mod' if (st.npos_mod + st.nneg_mod + st.nzero_mod) else 'float'
    return s, path, st.maxR


def test_synthetic(ntrials=3000, seed=7):
    f = load_lib()
    rng = random.Random(seed)
    npath = {'mod': 0, 'float': 0}
    signs = {1: 0, 0: 0, -1: 0}
    maxR = 0
    for trial in range(ntrials):
        m = 6
        bits = rng.choice([10, 30, 60, 100, 140])
        cols = [[rng.randint(-2 ** bits, 2 ** bits) for _ in range(m)] for _ in range(m - 1)]
        kind = trial % 3
        if kind == 0:      # exact dependence: last column a combination -> det 0
            co = [rng.randint(-5, 5) for _ in range(m - 1)]
            last = [sum(co[i] * cols[i][t] for i in range(m - 1)) for t in range(m)]
        elif kind == 1:    # dependence + tiny perturbation -> |det| tiny relative to the scale
            co = [rng.randint(-5, 5) for _ in range(m - 1)]
            last = [sum(co[i] * cols[i][t] for i in range(m - 1)) for t in range(m)]
            last[rng.randrange(m)] += rng.choice([-1, 1])
        else:              # generic
            last = [rng.randint(-2 ** bits, 2 ** bits) for _ in range(m)]
        cols.append(last)
        if rng.random() < 0.3:   # random sparsity
            for _ in range(rng.randint(1, 8)):
                cols[rng.randrange(m)][rng.randrange(m)] = 0
        M = [[cols[l][t] for l in range(m)] for t in range(m)]
        d = bareiss(M)
        ex = (d > 0) - (d < 0)
        s, path, R = run_single(f, cols)
        maxR = max(maxR, R)
        assert s == ex, ('synthetic mismatch', cols, d, s)
        npath[path] += 1
        signs[ex] += 1
    print('synthetic: %d trials OK; paths %r; exact signs %r; max primes %d'
          % (ntrials, npath, signs, maxR))


if __name__ == '__main__':
    test_synthetic()
    test_patterns(4, 5, [((0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 0)),
                         ((0, 0, 0), (1, 0, 0), (1, 0, 0), (1, 0, 0)),
                         ((1, 0, 1), (1, 1, 1), (2, 0, 0), (3, 0, 0))])
    test_patterns(5, 7, [((1, 0, 0), (1, 0, 0), (1, 0, 0), (1, 0, 0), (2, 0, 0)),
                         ((0, 0, 0), (0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 0))])
    test_patterns(6, 7, [((0, 0, 0), (2, 0, 0), (2, 0, 0), (2, 0, 0), (2, 0, 0), (2, 0, 0)),
                         ((1, 0, 0), (1, 0, 0), (1, 0, 0), (1, 0, 0), (2, 0, 0), (2, 0, 0)),
                         ((1, 1, 2), (1, 1, 2), (1, 2, 2), (1, 2, 2), (1, 3, 2), (2, 0, 2))])
    test_patterns(6, 8, [((1, 0, 0),) * 6,
                         ((0, 0, 0), (0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 0), (1, 0, 0)),
                         ((1, 0, 0), (1, 0, 0), (1, 0, 0), (2, 0, 0), (2, 0, 0), (2, 0, 0)),
                         ((3, 5, 3),) * 3 + ((3, 6, 3),) * 3,
                         ((1, 3, 2),) * 2 + ((1, 1, 1),) * 2 + ((2, 0, 1),) * 2,
                         ((0, 15, 4),) * 3 + ((1, 0, 4),) * 3])
    print('ALL KERNEL TESTS PASSED')
