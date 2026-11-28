#!/usr/bin/env python3
"""Exact checks of README.md (double blocks).

  1. Proposition 1 (the Schur complement on the part of K outside S), as an
     identity modulo a prime l = 1 (mod N):
         D_K = D_(K_in) * det( R_S(a,a') P_B(b,b') + rho(u,u') )  over K_out.
  2. Theorem 2 on base 10 above 11, 11-adically: for double blocks, nested and
     not, of multiplicity delta = beta - sigma = 1, 2, 3, the valuation of D_K
     is e + 10 * delta * v_11(d_S).  As a contrast, sets that satisfy every
     hypothesis except that the fibres outside S lie in one of them: with
     |U| = beta (U the union of these fibres) the theorem says nothing; with
     |U| < beta part (ii) gives a lower bound and Proposition 3 a zero window
     polynomial.
  3. Order 105: the exact number of index sets with a double block, by
     multiplicity, and a sample of them with the minor evaluated modulo a
     prime l = 1 (mod 105).

Usage: python3 db_check.py PATH_TO_window_BINARY
The window binary is that of the higher-order report (cc -O2 -o window window.c
in its folder); it is used only in part 2, to report where the window
polynomial is blind.  Standard library only; random seeds are fixed.
"""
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


def part1(rng):
    print("1. Proposition 1 modulo a prime l = 1 (mod N)")
    for M, q in [(15, 7), (10, 11), (21, 5)]:
        mod = ho.ModN(M, q)
        l = mod.l
        ok = 0
        while ok < 20:
            S = sorted(rng.sample(range(M), rng.randint(1, 4)))
            B = sorted(rng.sample(range(q), rng.randint(1, min(3, q - 2))))
            fib = {a: sorted(set(B) | {b for b in range(q) if rng.random() < 0.25}) for a in S}
            for a in rng.sample([a for a in range(M) if a not in S], rng.randint(1, 3)):
                fib[a] = sorted(rng.sample(range(q), rng.randint(1, 2)))
            K = [(a, b) for a in sorted(fib) for b in fib[a]]
            K_in = [u for u in K if u[0] in S]
            K_out = [u for u in K if u[0] not in S]
            K1 = [u for u in K_in if u[1] not in B]
            FS = ho.inv_mod([[mod.ep[a * a2 % M] for a2 in S] for a in S], l)
            ZB = ho.inv_mod([[mod.zp[b * b2 % q] for b2 in B] for b in B], l)

            def PS(a, a2):
                return sum(mod.ep[a * S[i] % M] * FS[i][j] % l * mod.ep[S[j] * a2 % M] for i in range(len(S)) for j in range(len(S))) % l

            def PB(b, b2):
                return sum(mod.zp[b * B[i] % q] * ZB[i][j] % l * mod.zp[B[j] * b2 % q] for i in range(len(B)) for j in range(len(B))) % l

            def kern(u, u2):                      # the deflated kernel F_M (x) R_B
                return mod.ep[u[0] * u2[0] % M] * (mod.zp[u[1] * u2[1] % q] - PB(u[1], u2[1])) % l

            d1 = ho.det_mod([[kern(u, u2) for u2 in K1] for u in K1], l) if K1 else 1
            if d1 == 0 or mod.minor(K_in) == 0:
                continue
            inv1 = pow(d1, l - 2, l)
            sigma = []
            for u in K_out:
                row = []
                for u2 in K_out:
                    rho = ho.det_mod([[kern(x, y) for y in K1 + [u2]] for x in K1 + [u]], l) * inv1 % l
                    rs = (mod.ep[u[0] * u2[0] % M] - PS(u[0], u2[0])) % l
                    row.append((rs * PB(u[1], u2[1]) + rho) % l)
                sigma.append(row)
            assert mod.minor(K) == mod.minor(K_in) * ho.det_mod(sigma, l) % l
            ok += 1
        print("   Z_%d x Z_%d: identity holds modulo %d in %d of 20 random sets" % (M, q, l, ok))


def sample_double(rng, M, q, S, sigma, beta, nested, n_out, spoil=False):
    """Fibres over S contain B (|B| = beta, one fibre equal to B); n_out fibres
    outside S inside B' (|B'| = sigma, one fibre equal to B').  With spoil, one
    more element is added outside S and outside B', so the union of the fibres
    outside S has sigma + 1 elements."""
    B = rng.sample(range(q), beta)
    if nested:
        Bp = rng.sample(B, sigma)
    else:
        while True:
            Bp = rng.sample(range(q), sigma)
            if not set(Bp) <= set(B):
                break
    rest = [b for b in range(q) if b not in B]
    fib = {}
    for i, a in enumerate(S):
        extra = 0 if i == 0 else rng.randint(0, min(2, len(rest)))
        fib[a] = sorted(B + rng.sample(rest, extra))
    outs = rng.sample([a for a in range(M) if a not in S], n_out) if sigma else []
    for i, a in enumerate(outs):
        fib[a] = sorted(Bp if i == 0 else rng.sample(Bp, rng.randint(1, sigma)))
    if spoil and outs:
        a = outs[-1]
        extra = rng.choice([b for b in range(q) if b not in Bp])
        fib[a] = sorted(set(fib[a][:max(len(fib[a]) - 1, 0)]) | {extra}) if len(fib[a]) == sigma else sorted(set(fib[a]) | {extra})
    return fib, B, Bp


def part2(rng, binary):
    M, Q = pc.M, pc.Q
    print("2. Theorem 2 on base 10 above 11, 11-adically (precision 11^%d)" % pc.R)
    data = []
    for ch in so.charts(M, Q):
        res = (-ch.h[0]) % Q
        eta = pow(res, Q ** (pc.R - 1), pc.MOD)
        sing = [list(S) for size in (3, 4) for S in itertools.combinations(range(M), size) if ch.minor(list(S), list(S)) < 0]
        data.append((ch, eta, sing))
    limit = (Q - 1) * pc.R

    def hypotheses(ch, fib, S, sigma, beta):
        T = so.level_sets(fib, Q)
        if [m for m in range(Q) if T[m] == sorted(S)] != list(range(sigma, beta)):
            return False
        return all(ch.minor(T[m], T[m]) >= 0 for m in range(Q) if T[m] and not sigma <= m < beta)

    total = 0
    for delta in (1, 2, 3):
        for nested in (True, False):
            n = blind = 0
            tries = 0
            while n < 30 and tries < 3000:
                tries += 1
                ch, eta, sing = rng.choice(data)
                S = rng.choice(sing)
                sigma = rng.randint(0 if nested else 1, 3)
                beta = sigma + delta
                fib, B, Bp = sample_double(rng, M, Q, S, sigma, beta, nested, rng.randint(1, 3))
                e = ho.excess(fib)
                vS = pc.level_minor_valuation(eta, S)
                if not hypotheses(ch, fib, S, sigma, beta) or e + 10 * delta * vS + 2 * Q > limit or sum(len(v) for v in fib.values()) > 30:
                    continue
                assert pc.minor_valuation(eta, fib) == e + (Q - 1) * delta * vS
                lam = ho.window_c(binary, ch, [fib], Q - 1)[0]
                blind += all(x < 0 for x in lam)
                n += 1
            total += n
            print("   delta = %d, %s: %d sets, v(D_K) = e + 10 * delta * v_11(d_S) in all; window coefficients of order <= 9 all zero in this chart for %d" % (
                delta, "nested (B' inside B)" if nested else "not nested", n, blind))
    print("   total %d double blocks" % total)
    dist = {}
    n = tries = 0
    while n < 40 and tries < 4000:
        tries += 1
        ch, eta, sing = rng.choice(data)
        S = rng.choice(sing)
        sigma = rng.randint(1, 3)
        fib, B, Bp = sample_double(rng, M, Q, S, sigma, sigma + 1, False, rng.randint(2, 3), spoil=True)
        union = set()
        for a in fib:
            if a not in S:
                union |= set(fib[a])
        e = ho.excess(fib)
        if len(union) != sigma + 1 or max(len(fib[a]) for a in fib if a not in S) != sigma or not hypotheses(ch, fib, S, sigma, sigma + 1) or e + 3 * Q > limit:
            continue
        v = pc.minor_valuation(eta, fib)
        dist[v - e] = dist.get(v - e, 0) + 1
        n += 1
    print("   contrast, %d sets with S x B inside K and |B| = sigma + 1, but the fibres outside S not inside one of them (their union has sigma + 1 elements): v(D_K) - e = %s" % (
        n, ", ".join("%d in %d sets" % kv for kv in sorted(dist.items()))))


    # part (ii) and Proposition 3: union U of the fibres outside S with sigma < |U| < beta
    dist = {}
    n = tries = 0
    while n < 40 and tries < 6000:
        tries += 1
        ch, eta, sing = rng.choice(data)
        S = rng.choice(sing)
        sigma = rng.randint(1, 2)
        beta = sigma + rng.choice([2, 3])
        fib, B, Bp = sample_double(rng, M, Q, S, sigma, beta, rng.random() < 0.5, rng.randint(2, 3), spoil=True)
        union = set()
        for a in fib:
            if a not in S:
                union |= set(fib[a])
        e = ho.excess(fib)
        vS = pc.level_minor_valuation(eta, S)
        bound = e + (Q - 1) * (beta - len(union)) * vS
        if len(union) != sigma + 1 or max(len(fib[a]) for a in fib if a not in S) != sigma or not hypotheses(ch, fib, S, sigma, beta) or bound + 3 * Q > limit:
            continue
        v = pc.minor_valuation(eta, fib)
        assert v is None or v >= bound
        assert all(x < 0 for x in ho.window_c(binary, ch, [fib], Q - 1)[0])
        key = "not determined" if v is None else v - bound
        dist[key] = dist.get(key, 0) + 1
        n += 1
    print("   Theorem 2(ii) and Proposition 3, %d sets with S x B inside K, multiplicity beta - sigma = 2 or 3, and union U of the fibres outside S of sigma + 1 < beta elements: window coefficients of order <= 9 all zero, v(D_K) >= e + 10 (beta - |U|) v_11(d_S) in all; excess over this bound: %s" % (
        n, ", ".join("%s in %d sets" % kv for kv in sorted(dist.items(), key=lambda kv: str(kv[0])))))


def count_outside(q, n_fibres, s, usize):
    """Number of n_fibres-tuples of subsets of Z_q, all of size <= s, at least one of
    size s, whose union has exactly usize elements."""
    subsets = [m for m in range(1 << q) if bin(m).count("1") <= s]
    state = {(0, False): 1}
    for _ in range(n_fibres):
        nxt = {}
        for (u, top), c in state.items():
            for m in subsets:
                key = (u | m, top or bin(m).count("1") == s)
                nxt[key] = nxt.get(key, 0) + c
        state = nxt
    return sum(c for (u, top), c in state.items() if top and bin(u).count("1") == usize)


def part3(rng):
    M, Q = 15, 7
    C = [3, 5, 6, 9, 10, 12]
    OUT = [a for a in range(M) if a not in C]
    print("3. Order 105: index sets with a double block for C (C x B inside K, |B| = s + delta = least fibre size over C; fibres outside C inside one of them, of size s)")
    by_delta = {}
    for s in range(0, Q + 1):
        for delta in range(1, Q - s + 1):
            over = comb(Q, s + delta) * ((2 ** (Q - s - delta)) ** 6 - (2 ** (Q - s - delta) - 1) ** 6)
            outside = comb(Q, s) * ((2 ** s) ** 9 - (2 ** s - 1) ** 9) if s else 1
            by_delta[delta] = by_delta.get(delta, 0) + over * outside
    tot = sum(by_delta.values())
    print("   exact number by multiplicity delta of C: %s" % "; ".join("%d: %d (2^%.2f)" % (d, by_delta[d], log2(by_delta[d])) for d in sorted(by_delta)))
    print("   total %d (2^%.2f); every one of them satisfies the hypotheses of Theorem 2, so its minor is nonzero" % (tot, log2(tot)))
    weak = {}
    for s in range(1, Q):
        cache = {u: count_outside(Q, 9, s, u) for u in range(s, Q + 1)}
        assert cache[s] == comb(Q, s) * ((2 ** s) ** 9 - (2 ** s - 1) ** 9)
        for delta in range(2, Q - s + 1):
            over = comb(Q, s + delta) * ((2 ** (Q - s - delta)) ** 6 - (2 ** (Q - s - delta) - 1) ** 6)
            weak[delta] = weak.get(delta, 0) + over * sum(cache[u] for u in range(s + 1, s + delta))
    wtot = sum(weak.values())
    print("   index sets with C x B inside K, |B| = s + delta, whose fibres outside C are not inside one of them but have a union of fewer than s + delta elements (window polynomial zero by Proposition 3, minor not decided): %s; total %d (2^%.2f)" % (
        "; ".join("delta = %d: %d (2^%.2f)" % (d, weak[d], log2(weak[d])) for d in sorted(weak)), wtot, log2(wtot)))
    mod = ho.ModN(M, Q)
    charts = so.charts(M, Q)
    n = zero = 0
    while n < 2000:
        delta = rng.choice([1, 1, 1, 2, 3])
        s = rng.randint(1, Q - delta - 1)
        fib, B, Bp = sample_double(rng, M, Q, C, s, s + delta, False, rng.randint(1, 9))
        for a in C:                                   # fibres over C: any superset of B
            fib[a] = sorted(set(fib[a]) | {b for b in range(Q) if rng.random() < 0.3}) if a != C[0] else fib[a]
        T = so.level_sets(fib, Q)
        assert [m for m in range(Q) if T[m] == C] == list(range(s, s + delta))
        if n < 200:
            assert all(ch.minor(T[m], T[m]) >= 0 for ch in charts for m in range(Q) if T[m] and T[m] != C)
        zero += mod.minor([(a, b) for a in sorted(fib) for b in fib[a]]) == 0
        n += 1
    print("   %d random double blocks that are not nested (multiplicity 1, 2, 3; levels 1..5): minor zero modulo %d in %d" % (n, mod.l, zero))
    assert zero == 0


def main():
    binary = sys.argv[1]
    rng = random.Random(20261129)
    part1(rng)
    part2(rng, binary)
    part3(rng)
    print("all checks passed")


if __name__ == "__main__":
    main()
