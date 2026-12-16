#!/usr/bin/env python3
"""
replay_points.py -- replay the recorded (C_ae) one-point certificates of GLUING-AE.md section 6.

Input: a JSON file written by ae_checks.py --points-json, mapping "m,a" -> "mu,b,n0" -> list of
[cell, point]. For every chain and every item of Corollary 5.1_ae (stages mu = 3..m, b = a+m-mu,
2 <= n0 <= mu-1) this program checks, independently of ae_checks.py:

  1. the item list of the chain is exactly the list of Corollary 5.1_ae;
  2. the recorded cells of each item are exactly the cells of D^{(mu,b)}_{n0}, enumerated here by
     filtering itertools.combinations_with_replacement (a different enumeration from ae_checks.py);
  3. every recorded point is rational, lies in D^{(mu,b)}_{n0} and in its own open cell;
  4. H^{(mu,b)}_{n0-1}(point) > 0, computed with Fractions only: truncated-power values and
     two-sided derivatives at b, and Gaussian elimination over Q (no integer scaling, no Bareiss).

By GLUING-AE Lemma 3.4, 2-4 certify (C_ae) for the item. Stdlib only.

Run: nice python3 -I -B replay_points.py logs/cae_points_m5-9.json [logs/cae_points_m10_a17.json ...]
"""
import itertools
import json
import sys
import time
from fractions import Fraction as Fr
from math import comb, factorial


def M(q, x):
    if x <= 0 or x >= q:
        return Fr(0)
    fl = x.numerator // x.denominator
    return sum((-1) ** l * comb(q, l) * (x - l) ** (q - 1) for l in range(0, min(fl, q) + 1)) / factorial(q - 1)


def Mder_at_int(q, k, b):
    assert k <= q - 2
    return Fr(sum((-1) ** l * comb(q, l) * (b - l) ** (q - 1 - k) for l in range(0, min(b, q) + 1)),
              factorial(q - 1 - k))


def det_frac(A):
    A = [list(r) for r in A]
    n = len(A)
    d = Fr(1)
    for k in range(n):
        piv = next((r for r in range(k, n) if A[r][k] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            d = -d
        d *= A[k][k]
        inv = 1 / A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] * inv
            if f:
                for j in range(k + 1, n):
                    A[i][j] -= f * A[k][j]
    return d


def D_cells(b, n0, N):
    out = set()
    for c in itertools.combinations_with_replacement(range(b, b + n0 + N - 1), N):
        if all(c[r] <= b + n0 + (r + 1) - 2 for r in range(N)):
            out.add(tuple(c))
    return out


def main(paths):
    t0 = time.time()
    fails = 0
    for path in paths:
        data = json.load(open(path))
        for chain, items in sorted(data.items()):
            m, a = (int(v) for v in chain.split(','))
            expected = {(mu, a + m - mu, n0) for mu in range(3, m + 1) for n0 in range(2, mu)}
            got = {tuple(int(v) for v in k.split(',')) for k in items}
            ok_items = (expected == got)
            ncells = 0
            bad = 0
            for key in sorted(items):
                mu, b, n0 = (int(v) for v in key.split(','))
                N = mu - n0
                recs = items[key]
                cells_rec = [tuple(c) for c, _ in recs]
                if set(cells_rec) != D_cells(b, n0, N) or len(cells_rec) != len(set(cells_rec)):
                    bad += 1
                    print('  [bad cells] %s %s' % (chain, key))
                qs = [b + 1 + i for i in range(mu - 1)]
                F = [[Mder_at_int(q, k, b) for k in range(n0 - 1)] for q in qs]
                for c, pt in recs:
                    x = [Fr(v) for v in pt]
                    ok = len(x) == N and b < x[0]
                    for r in range(N):
                        ok = ok and x[r].denominator != 1 and x[r] < b + n0 + r and c[r] < x[r] < c[r] + 1
                        ok = ok and (r == 0 or x[r - 1] < x[r])
                    if ok:
                        rows = [F[i] + [M(q, xr) for xr in x] for i, q in enumerate(qs)]
                        ok = det_frac(rows) > 0
                    if not ok:
                        bad += 1
                        print('  [bad point] %s %s cell %s' % (chain, key, c))
                    ncells += 1
            status = ok_items and bad == 0
            fails += 0 if status else 1
            print('[%s] replay chain (%d,%d): items = Corollary 5.1_ae list: %s; %d items, %d cells, every '
                  'recorded point in D and in its cell with H > 0 (Fractions): %s' %
                  ('PASS' if status else 'FAIL', m, a, ok_items, len(items), ncells, bad == 0), flush=True)
    print('time %.1f s' % (time.time() - t0))
    print('REPLAY: ' + ('ALL PASS' if fails == 0 else 'FAIL'))
    return 0 if fails == 0 else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
