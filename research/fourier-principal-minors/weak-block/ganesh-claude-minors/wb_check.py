#!/usr/bin/env python3
"""Exact checks of README.md (Theorem W).

  1. Base 10 above 11, 11-adically.  For K containing S x B (|B| = beta) whose
     fibres outside S have largest size sigma and a union U of sigma + 1 < beta
     elements: v(D_K) >= e + 10 (beta - sigma - 1) v_11(d_S) + 1, with equality
     exactly when Q = sum over the fibres a, a' of size sigma outside S of
     sigma_a sigma_a' Cof(a, a') E(a, a') is nonzero in the chart.
  2. Order 105.  Uniform sample of the index sets with C x B inside K,
     |B| = s + 2 the least fibre size over C, and fibres outside C of largest
     size s with a union of s + 1 elements (C of multiplicity two, window
     polynomial zero, no double block).  Decided when Q != 0 in one of the two
     charts above 7.  Minor of a subsample modulo a prime l = 1 (mod 105).

Usage: python3 wb_check.py [SAMPLES]      (default 20000; about two minutes)
Standard library only; the random seed is fixed.  No compiled program is used.
"""
import importlib.util
import itertools
import os
import random
import sys
from math import comb, log2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "higher-order", "ganesh-claude-minors"))
import ho_lib as ho          # noqa: E402
import padic_check as pc     # noqa: E402

so = ho.so
spec = importlib.util.spec_from_file_location(
    "so_apply105", os.path.join(HERE, "..", "..", "second-order", "ganesh-claude-minors", "apply105.py"))
so105 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(so105)


def outside_fibres(rng, points, U, sigma, n):
    """n fibres inside U (|U| = sigma + 1), sizes <= sigma, one of size sigma, union U."""
    while True:
        fib = {a: rng.sample(U, rng.randint(1, sigma)) for a in rng.sample(points, n)}
        if max(len(v) for v in fib.values()) == sigma and set().union(*fib.values()) == set(U):
            return {a: sorted(v) for a, v in fib.items()}


def part1(rng):
    M, Q = pc.M, pc.Q
    print("1. Theorem W on base 10 above 11, 11-adically (precision 11^%d)" % pc.R)
    data = []
    for ch in so.charts(M, Q):
        eta = pow((-ch.h[0]) % Q, Q ** (pc.R - 1), pc.MOD)
        sing = [list(S) for size in (3, 4) for S in itertools.combinations(range(M), size) if ch.minor(list(S), list(S)) < 0]
        data.append((ch, eta, sing))
    limit = (Q - 1) * pc.R
    n = eq = 0
    extra = {}
    tries = 0
    while n < 120 and tries < 20000:
        tries += 1
        ch, eta, sing = rng.choice(data)
        S = rng.choice(sing)
        sigma = rng.randint(1, 2)
        beta = sigma + rng.choice([2, 2, 3])
        B = rng.sample(range(Q), beta)
        rest = [b for b in range(Q) if b not in B]
        fib = {a: sorted(B + rng.sample(rest, 0 if i == 0 else rng.randint(0, 2))) for i, a in enumerate(S)}
        U = rng.sample(range(Q), sigma + 1)
        out = outside_fibres(rng, [a for a in range(M) if a not in S], U, sigma, rng.randint(2, 4))
        fib.update(out)
        T = so.level_sets(fib, Q)
        if [m for m in range(Q) if T[m] == sorted(S)] != list(range(sigma, beta)):
            continue
        if any(ch.minor(T[m], T[m]) < 0 for m in range(Q) if T[m] and (m >= beta or m < sigma - 1)):
            continue
        e = ho.excess(fib)
        vS = pc.level_minor_valuation(eta, S)
        bound = e + (Q - 1) * (beta - sigma - 1) * vS
        if bound + 3 * Q > limit or sum(len(v) for v in fib.values()) > 30:
            continue
        shell = sorted(a for a in out if len(out[a]) == sigma)
        sig = {a: ch.K.from_int(sum(out[a])) for a in shell}
        Qf = ho.q_form(ch, sorted(S + shell), sorted(S), shell, sig)
        v = pc.minor_valuation(eta, fib)
        assert v is None or v >= bound + 1
        assert (v == bound + 1) == (Qf >= 0)
        eq += Qf >= 0
        if Qf < 0:
            key = "not determined" if v is None else v - bound
            extra[key] = extra.get(key, 0) + 1
        n += 1
    print("   %d sets (sigma = 1, 2; beta - sigma = 2, 3; two to four fibres outside S): v(D_K) >= bound + 1 in all; Q != 0 in %d, and v(D_K) = bound + 1 exactly in those; Q = 0 in %d, with v(D_K) - bound = %s" % (
        n, eq, n - eq, ", ".join("%s in %d" % kv for kv in sorted(extra.items(), key=lambda kv: str(kv[0])))))


def count_outside(q, n_fibres, s, usize):
    bits = [bin(m).count("1") for m in range(1 << q)]
    subsets = [m for m in range(1 << q) if bits[m] <= s]
    state = {(0, False): 1}
    for _ in range(n_fibres):
        nxt = {}
        for (u, top), c in state.items():
            for m in subsets:
                key = (u | m, top or bits[m] == s)
                nxt[key] = nxt.get(key, 0) + c
        state = nxt
    return sum(c for (u, top), c in state.items() if top and bits[u] == usize)


def part2(rng, n_samples):
    M, Q = 15, 7
    C, OUT = so105.C, so105.OUT
    print("2. Order 105: C x B inside K with |B| = s + 2, fibres outside C of largest size s and union of s + 1 elements")
    weights = {}
    for s in range(1, 6):
        over = comb(Q, s + 2) * ((2 ** (5 - s)) ** 6 - (2 ** (5 - s) - 1) ** 6)
        weights[s] = over * count_outside(Q, 9, s, s + 1)
    total = sum(weights.values())
    print("   exact number: %d (2^%.2f); by level s: %s" % (total, log2(total), ", ".join("%d: 2^%.2f" % (s, log2(w)) for s, w in weights.items())))
    charts = so.charts(M, Q)
    tabs = [so105.Tables(ch) for ch in charts]
    mod = ho.ModN(M, Q)
    ss, ws = list(weights), list(weights.values())
    decided = one = equal = other = zeros = checked = 0
    for it in range(n_samples):
        s = rng.choices(ss, weights=ws)[0]
        B = rng.sample(range(Q), s + 2)
        rest = [b for b in range(Q) if b not in B]
        while True:
            over = {a: sorted(B + [b for b in rest if rng.random() < 0.5]) for a in C}
            if any(len(v) == s + 2 for v in over.values()):
                break
        U = rng.sample(range(Q), s + 1)
        proper = [list(x) for r in range(0, s + 1) for x in itertools.combinations(U, r)]
        while True:
            out = {a: rng.choice(proper) for a in OUT}
            if max(len(v) for v in out.values()) == s and set().union(*out.values()) == set(U):
                break
        L = tuple(a for a in OUT if len(out[a]) == s)
        sig = {a: sum(out[a]) % Q for a in L}
        if any(tab.form(tab.QL[L], sig) >= 0 for tab in tabs):
            decided += 1
        elif len(L) == 1:
            one += 1
        elif len(set(sig.values())) == 1:
            equal += 1
        else:
            other += 1
        if it < 400:
            fib = dict(over)
            fib.update({a: v for a, v in out.items() if v})
            zeros += mod.minor([(a, b) for a in sorted(fib) for b in fib[a]]) == 0
            checked += 1
    print("   uniform sample of %d: Q != 0 in one of the two charts, hence minor nonzero by Theorem W: %d (%.2f%%); not decided: %d with a single fibre of size s outside C, %d with all fibres of size s outside C of equal sum, %d other" % (
        n_samples, decided, 100.0 * decided / n_samples, one, equal, other))
    print("   minor modulo %d for the first %d sampled sets: zero in %d" % (mod.l, checked, zeros))
    assert zeros == 0


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    rng = random.Random(20261130)
    part1(rng)
    part2(rng, n)
    print("all checks passed")


if __name__ == "__main__":
    main()
