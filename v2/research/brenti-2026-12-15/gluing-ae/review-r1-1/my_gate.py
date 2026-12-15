#!/usr/bin/env python3
"""Referee's independent replay of the (C_ae) gate of GLUING-AE.md (Lemma 3.4).

Written from the definitions only (GLUING section 1, GLUING-AE Lemma 3.3); it does not import or read the
author's scripts.  Exact arithmetic only (python-flint fmpq / fmpq_mat); no floating point anywhere.

Independent choices compared with the author's programs:
  * B-spline values by the Cox-de Boor recursion M_q(x) = (x M_{q-1}(x) + (q-x) M_{q-1}(x-1))/(q-1),
    base M_1 = 1_[0,1)  (the author uses truncated powers);
  * derivatives at the integer b by the exact difference formula
    M_q^{(k)} = sum_i (-1)^i C(k,i) M_{q-k}(. - i), valid everywhere for q-k >= 2;
  * cells enumerated by a recursive generator from the inequalities of Lemma 3.3;
  * determinants by flint's exact fmpq_mat.det.

For every chain in the points files it checks:
  (1) item list = {(mu, b(mu), n0): 3 <= mu <= m, 2 <= n0 <= mu-1};
  (2) recorded cell set of each item = the referee's enumeration of the cells of D, one point per cell;
  (3) every recorded point lies in the OPEN cell C_c (c_r < x_r < c_r+1, strictly increasing);
  (4) H^{(mu,b)}_{n0-1}(point) > 0 exactly.
"""
import json
import sys
from math import comb
import flint

fmpq = flint.fmpq


def bspline_values(x, qmax):
    """Return list V with V[q] = M_q(x) for 1 <= q <= qmax (exact, Cox-de Boor)."""
    # B[i] holds M_r(x - i) for the current r, i = 0..qmax-r
    B = [fmpq(1) if (0 <= x - i < 1) else fmpq(0) for i in range(qmax)]
    out = [None, B[0]]
    for r in range(2, qmax + 1):
        nb = []
        for i in range(qmax - r + 1):
            y = x - i
            nb.append((y * B[i] + (r - y) * B[i + 1]) / (r - 1))
        B = nb
        out.append(B[0])
    return out


def deriv_at_int(q, k, b):
    """M_q^{(k)}(b) for integer b, via k-fold backward differences of M_{q-k}; needs q-k >= 2."""
    assert q - k >= 2
    tot = fmpq(0)
    for i in range(k + 1):
        tot += (-1) ** i * comb(k, i) * bspline_values(fmpq(b - i), q - k)[q - k]
    return tot


def cells(b, n0, N):
    """Nondecreasing integer tuples c with b <= c_1, c_r <= b + n0 + r - 2 (r = 1..N)."""
    out = []

    def rec(prefix, lo):
        r = len(prefix) + 1
        if r > N:
            out.append(tuple(prefix))
            return
        for c in range(lo, b + n0 + r - 2 + 1):
            rec(prefix + [c], c)

    rec([], b)
    return out


def H_value(mu, b, n0, x, fixed_cache):
    key = (mu, b, n0)
    if key not in fixed_cache:
        cols = []
        for k in range(n0 - 1):
            cols.append([deriv_at_int(b + 1 + i, k, b) for i in range(mu - 1)])
        fixed_cache[key] = cols
    cols = list(fixed_cache[key])
    qmax = b + mu - 1
    for xr in x:
        V = bspline_values(xr, qmax)
        cols.append([V[b + 1 + i] for i in range(mu - 1)])
    d = mu - 1
    M = flint.fmpq_mat(d, d, [cols[l][i] for i in range(d) for l in range(d)])
    return M.det()


def check_chain(m, a, items, log):
    expected = {}
    for mu in range(3, m + 1):
        b = a + m - mu
        for n0 in range(2, mu):
            expected[(mu, b, n0)] = None
    got = {tuple(int(t) for t in k.split(',')): v for k, v in items.items()}
    ok = set(got) == set(expected)
    log(f"chain ({m},{a}): item list matches Corollary 5.1 (a.e.): {ok}; items {len(got)}")
    cache = {}
    ncell = 0
    bad = 0
    minpos = None
    for (mu, b, n0) in sorted(expected):
        N = mu - n0
        mine = cells(b, n0, N)
        recs = got.get((mu, b, n0), [])
        recd = [tuple(c) for c, _ in recs]
        if sorted(recd) != sorted(mine) or len(set(recd)) != len(recd):
            log(f"  item {(mu, b, n0)}: CELL SET MISMATCH ({len(recd)} recorded, {len(mine)} expected)")
            bad += 1
            continue
        for c, pt in recs:
            x = [fmpq(*map(int, s.split('/'))) if '/' in s else fmpq(int(s)) for s in pt]
            inside = all(c[r] < x[r] < c[r] + 1 for r in range(N)) and all(x[r] < x[r + 1] for r in range(N - 1))
            if not inside:
                log(f"  item {(mu, b, n0)} cell {c}: point {pt} NOT in open cell")
                bad += 1
                continue
            h = H_value(mu, b, n0, x, cache)
            ncell += 1
            if h <= 0:
                log(f"  item {(mu, b, n0)} cell {c}: H = {h} <= 0")
                bad += 1
    log(f"chain ({m},{a}): {ncell} cells evaluated, failures {bad}")
    return ok and bad == 0, ncell


def main():
    files = sys.argv[1:]
    lines = []

    def log(s):
        print(s, flush=True)
        lines.append(s)

    # self-test of the evaluator: Cox-de Boor vs truncated powers at a few rationals, and the
    # derivative formula vs a truncated-power derivative at integers.
    def tp(q, x, k=0):
        # k-th derivative of M_q at x from truncated powers (two-sided when q-1-k >= 1)
        tot = fmpq(0)
        from math import factorial
        for i in range(q + 1):
            y = x - i
            if y > 0:
                e = q - 1 - k
                tot += (-1) ** i * comb(q, i) * fmpq(factorial(q - 1), factorial(e)) * y ** e
        from math import factorial as f
        return tot / f(q - 1)
    st_bad = 0
    for q in range(2, 28):
        for x in [fmpq(1, 3), fmpq(7, 2), fmpq(q, 1) - fmpq(1, 7), fmpq(5, 1), fmpq(q + 1, 2)]:
            if bspline_values(x, q)[q] != tp(q, x):
                st_bad += 1
    for q in range(6, 28):
        for k in range(0, 4):
            for b in range(1, q):
                if deriv_at_int(q, k, b) != tp(q, fmpq(b), k):
                    st_bad += 1
    log(f"self-test (Cox-de Boor vs truncated powers; difference-derivative vs truncated-power derivative): bad = {st_bad}")
    allok = st_bad == 0
    total = 0
    for fn in files:
        d = json.load(open(fn))
        for key, items in d.items():
            m, a = map(int, key.split(','))
            ok, n = check_chain(m, a, items, log)
            allok &= ok
            total += n
    log(f"total cells: {total}")
    log("MY GATE REPLAY: " + ("ALL PASS" if allok else "FAILURES"))


if __name__ == '__main__':
    main()
