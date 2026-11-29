"""Exact checks for the seven- and eight-root conductor bounds (README.md of this folder).

The upper bounds d(7) <= 24 and d(8) <= 36 are proved in the README from four lemmas.
This script supplies the finite inputs of that proof and then tries to break it.

Inputs of the proof
  1. The class-structure bounds MC(7) and MC(8) from B(1..7) = 1, 2, 4, 6, 12, 12, 24,
     over every orbit structure with at least two classes.
  2. The facts behind the 5+3 refinement, read from ../claude/core_results.json:
     every five-term configuration with |PG| = 12 has ratio conductor 70, and every
     three-term configuration with |PG| = 4 has ratio conductor 30 and acts faithfully
     on Q(zeta_5).
  3. The enumeration required by the sigma-lemma: X = {zeta_11^j : j a square mod 11}
     together with n - 5 roots of mu_30, for n = 6, 7, 8.
  4. The two witnesses: conductor, index and exact length.

Attempts to break it (none of these is used by the proof)
  5. Lemma Q on every multiset of at most five roots in mu_30 and mu_42.
  6. Seven-term halves of the weight-14 relations with 11, exact |PG|.
  7. Eight-term halves of every weight-16 relation with largest prime 11: those that
     admit the order-5 symmetry at 11 are listed, with exact |PG| and their shape.
  8. A half of (R11:R3) plus one arbitrary root (the column lemma predicts no growth).
  9. Halves of (R13:R3) and (R13:R5).

Arithmetic: ../claude/cyclo.py (roots of order dividing 2310, exact tensor-basis zero
test, modular filter) and ../claude/witness.py (Z[x]/Phi_N).  Every |PG| that is
reported as exact was confirmed in exact arithmetic.

Usage: python3 seven_eight.py > seven_eight_output.txt     (about ten minutes)
"""

import json
import os
import random
import sys
from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
CLAUDE = os.path.join(HERE, "..", "claude")
sys.path.insert(0, CLAUDE)
_cwd = os.getcwd()
os.chdir(CLAUDE)          # core.py reads relations.json from its own folder
import core               # noqa: E402
import cyclo              # noqa: E402
from least_conductors import exact_invariants, is_shortest  # noqa: E402
from witness import Field  # noqa: E402
os.chdir(_cwd)

L0 = cyclo.L0
QR11 = (1, 3, 4, 5, 9)
B_KNOWN = {1: 1, 2: 2, 3: 4, 4: 6, 5: 12, 6: 12}   # ../claude/README.md


def say(*a):
    print(*a, flush=True)


# ------------------------------------------------------------------ 1. structures

def structures(n):
    """Multisets of (orbit size s, class size m) with sum s*m = n."""
    pairs = sorted(((s, m) for s in range(1, n + 1) for m in range(1, n + 1) if s * m <= n), reverse=True)

    def rec(rem, start):
        if rem == 0:
            yield ()
            return
        for i in range(start, len(pairs)):
            s, m = pairs[i]
            if s * m <= rem:
                for rest in rec(rem - s * m, i):
                    yield ((s, m),) + rest
    yield from rec(n, 0)


def multi_class_table(n, B):
    rows = []
    for st in structures(n):
        if sum(s for s, m in st) < 2:
            continue
        val = 1
        for s, m in st:
            val *= s * B[m]
        rows.append((val, st))
    rows.sort(reverse=True)
    return rows


def part1():
    say("1. class-structure bounds")
    B = dict(B_KNOWN)
    rows7 = multi_class_table(7, B)
    say("   n = 7: largest products", [(v, st) for v, st in rows7[:5]])
    mc7 = rows7[0][0]
    assert mc7 == 24
    B[7] = 24
    rows8 = multi_class_table(8, B)
    say("   n = 8: largest products", [(v, st) for v, st in rows8[:6]])
    above = [(v, st) for v, st in rows8 if v > 36]
    say("   n = 8: structures above 36:", above)
    assert above == [(48, ((1, 5), (1, 3)))]
    say("   n = 8: after the 5+3 refinement (README, Lemma 8.2: at most 36) the bound is 36")
    return True


# ------------------------------------------------------------------ 2. 5+3 inputs

def part2():
    say("2. inputs of the 5+3 refinement (from ../claude/core_results.json)")
    with open(os.path.join(CLAUDE, "core_results.json")) as f:
        data = json.load(f)
    five = [r for r in data["at_threshold"] if r["n"] == 5 and r["order"] == 12]
    three = [r for r in data["at_threshold"] if r["n"] == 3 and r["order"] == 4]
    ok = data["thresholds"]["5"] == 12 and data["thresholds"]["3"] == 4
    ok &= len(five) > 0 and all(r["M"] == 70 for r in five)
    ok &= len(three) > 0 and all(r["M"] == 30 for r in three)
    faithful = all(len({t % 5 for t, _ in r["members"]}) == 4 for r in three)
    ok &= faithful
    say(f"   five-term configurations with |PG| = 12: {len(five)} rotation classes, ratio conductors {sorted({r['M'] for r in five})}")
    say(f"   three-term configurations with |PG| = 4: {len(three)} rotation classes, ratio conductors {sorted({r['M'] for r in three})}, "
        f"restriction to Q(zeta_5) injective: {faithful}")
    return ok


# ------------------------------------------------------------------ helpers

def pg_exact(X):
    """(|PG|, M) with every member confirmed exactly; None if the sum vanishes."""
    if cyclo.exact_zero(X):
        return None
    order, M, _ = core.pg_order(list(X))
    return order, M


MU30 = [e for e in range(L0) if e % 7 == 0 and e % 11 == 0]
MU66 = [e for e in range(L0) if e % 5 == 0 and e % 7 == 0]
SIGMA = cyclo.from_comp((1, 1, 1, 1, 4))       # zeta_11 -> zeta_11^4, identity on mu_210


# ------------------------------------------------------------------ 3. sigma-lemma enumeration

def has_cancelling_pair(X):
    return any((a - b) % L0 == cyclo.MINUS_ONE for a in X for b in X)


def part3():
    say("3. X = {zeta_11^j : j in (1,3,4,5,9)} plus n-5 roots of mu_30")
    base = [cyclo.root_p(11, j) for j in QR11]
    ok = True
    for n in (6, 7, 8):
        bound = {6: 12, 7: 24, 8: 36}[n]
        hist, hist_short = Counter(), Counter()
        above = above_pair = above_triple = above_bad = 0
        for extra in combinations_with_replacement(MU30, n - 5):
            X = base + list(extra)
            r = pg_exact(X)
            if r is None:
                continue
            hist[r[0]] += 1
            if r[0] > bound:
                above += 1
                # the extra terms alone (at most three roots): the pattern test is complete here
                if has_cancelling_pair(extra):
                    above_pair += 1
                elif cyclo.exact_zero(list(extra)):
                    above_triple += 1
                elif not core.is_minimal(list(extra)):
                    above_bad += 1
            if core.is_minimal(X):
                hist_short[r[0]] += 1
        say(f"   n = {n}: {sum(hist.values())} multisets with nonzero sum, |PG| histogram {dict(sorted(hist.items()))}")
        say(f"          with |PG| > {bound}: {above}; the extra terms contain a pair w, -w in {above_pair} cases, "
            f"sum to zero in {above_triple}, are otherwise not shortest in {above_bad}")
        say(f"          among multisets that pass the pattern test for shortness: {dict(sorted(hist_short.items()))}")
        ok &= above == above_pair + above_triple + above_bad and (not hist_short or max(hist_short) <= bound)
    return ok


# ------------------------------------------------------------------ 4. witnesses

def squarefree_smooth(order):
    for p in (2, 3, 5, 7, 11, 13):
        if order % p == 0:
            order //= p
    return order == 1


def mann_classes(N, exps):
    """Classes of terms whose ratios have squarefree order dividing 30030."""
    classes = []
    for k in exps:
        for c in classes:
            if squarefree_smooth(N // gcd((k - c[0]) % N, N)):
                c.append(k)
                break
        else:
            classes.append([k])
    return classes


def exact_length_ok(N, exps):
    """True if the presentation is shortest.  For at most 8 terms, X is shortest iff
    each Mann class is (README, Lemma 9.1); a class with a <= 6 terms is tested
    completely by the patterns of weight <= 2a - 1 <= 11."""
    assert len(exps) <= 8
    for c in mann_classes(N, exps):
        assert len(c) <= 6
        if not is_shortest(N, c):
            return False
    return True


def part4():
    say("4. witnesses")
    ok = True
    rows = [("y + zeta_11 + zeta_11^-1", 1540, [55, 77, 495, 693, 1375, 140, 1400], 24),
            ("y + zeta_13 + zeta_13^3 + zeta_13^9", 1820, [65, 91, 585, 819, 1625, 140, 420, 1260], 36)]
    for name, N, exps, want in rows:
        cond, index = exact_invariants(N, exps)
        classes = mann_classes(N, exps)
        shortest = exact_length_ok(N, exps)
        good = cond == N and index == want and shortest
        ok &= good
        say(f"   {name}: {len(exps)} terms, conductor {cond}, index {index}, Mann classes of sizes "
            f"{sorted(len(c) for c in classes)}, shortest: {shortest}  [{'ok' if good else 'FAIL'}]")
    return ok


# ------------------------------------------------------------------ 5. Lemma Q, brute force

def phi(m):
    out = 1
    for p in (2, 3, 5, 7, 11, 13):
        if m % p == 0:
            out *= p - 1
    return out


def part5():
    say("5. Lemma Q (full projective stabilizer forces n >= phi(M)), brute force")
    ok = True
    for name, level, nmax in (("mu_30", 30, 5), ("mu_42", 42, 5)):
        roots = [e for e in range(L0) if all(e % p == 0 for p in (2, 3, 5, 7, 11) if level % p)]
        bad = 0
        full = Counter()
        for n in range(1, nmax + 1):
            for rest in combinations_with_replacement(roots, n - 1):
                X = [0] + list(rest)
                r = pg_exact(X)
                if r is None:
                    continue
                order, M = r
                if order == phi(M) and core.is_minimal(X):
                    full[(n, M)] += 1
                    if n < phi(M):
                        bad += 1
        say(f"   {name}, n <= {nmax}: shortest multisets with full stabilizer, by (n, M): {dict(sorted(full.items()))}; violations: {bad}")
        ok &= bad == 0
    return ok


# ------------------------------------------------------------------ relations with 11

def cost_sets(c):
    """Multisets T of roots in mu_210 with sum 1 such that T + {-1} is a minimal
    vanishing sum of weight c + 2."""
    out = set()
    for W in core.RELS.get(c + 2, []):
        if 11 in cyclo.primes_used(W):
            continue
        for w in set(W):
            rest = list(W)
            rest.remove(w)
            T = tuple(sorted((e - w + cyclo.MINUS_ONE) % L0 for e in rest))
            assert cyclo.exact_equal(T, [0])
            out.add(T)
    return sorted(out)


def relation(columns):
    """columns: dict j -> T; every other 11-column holds the single root 1."""
    terms = []
    for j in range(11):
        for t in columns.get(j, (0,)):
            terms.append((cyclo.root_p(11, j) + t) % L0)
    assert cyclo.exact_zero(terms)
    return terms


def relations_weight14():
    c1, c3 = cost_sets(1), cost_sets(3)
    assert len(c1) == 1 and len(c3) == 1
    out = [("(R11:R5)", relation({0: c3[0]}))]
    for a, b in combinations(range(1, 11), 2):
        out.append((f"(R11:3R3) columns 0,{a},{b}", relation({0: c1[0], a: c1[0], b: c1[0]})))
    return out


def relations_weight16():
    c1, c3, c4, c5 = cost_sets(1), cost_sets(3), cost_sets(4), cost_sets(5)
    out = []
    for cols in combinations(range(1, 11), 4):
        out.append(("5R3", relation({j: c1[0] for j in (0,) + cols})))
    for a, b in combinations(range(1, 11), 2):
        out.append(("R5+2R3", relation({0: c3[0], a: c1[0], b: c1[0]})))
    for T in c4:
        for a in range(1, 11):
            out.append(("cost4+R3", relation({0: T, a: c1[0]})))
    for T in c5:
        out.append(("cost5", relation({0: T})))
    return out, (len(c4), len(c5))


def part6():
    say("6. seven-term halves of the weight-14 relations with 11 (exact |PG|)")
    hist = Counter()
    count = 0
    for name, V in relations_weight14():
        assert len(V) == 14
        for idx in combinations(range(14), 7):
            X = [V[i] for i in idx]
            r = pg_exact(X)
            count += 1
            hist[r[0]] += 1
    say(f"   {count} halves of 46 relations; |PG| histogram {dict(sorted(hist.items()))}")
    return max(hist) <= 24


def sigma_shape(X):
    """True if five terms are omega * zeta_11^(u + c*j), j in QR11, for some omega, u and c in {1, 2}."""
    by_rest = {}
    for e in X:
        j = e % 11
        rest = (e - cyclo.root_p(11, j)) % L0
        by_rest.setdefault(rest, []).append(j)
    for rest, js in by_rest.items():
        for u in range(11):
            for c in (1, 2):
                want = sorted((u + c * j) % 11 for j in QR11)
                if all(js.count(w) >= 1 for w in want) and len(set(want)) == 5:
                    return True
    return False


def part7():
    say("7. eight-term halves of the weight-16 relations with largest prime 11")
    rels, sizes = relations_weight16()
    say(f"   cost-4 sets: {sizes[0]}, cost-5 sets: {sizes[1]}; relations with the special column at 0: {len(rels)} "
        f"({dict(Counter(name for name, _ in rels))})")
    ELL, PW = cyclo.ELL1, cyclo.PW1
    survivors = []
    total = 0
    for name, V in rels:
        assert len(V) == 16
        p = [PW[e] for e in V]
        ps = [PW[(SIGMA * e) % L0] for e in V]
        for idx in combinations(range(16), 8):
            total += 1
            s = st = 0
            for i in idx:
                s += p[i]
                st += ps[i]
            s %= ELL
            if s == 0:
                continue
            if (st % ELL) * pow(s, ELL - 2, ELL) % ELL in cyclo.DLOG1:
                survivors.append((name, [V[i] for i in idx]))
    say(f"   halves examined: {total}; halves whose sum is fixed projectively by sigma (modular test): {len(survivors)}")
    seen = {}
    for name, X in survivors:
        seen.setdefault(cyclo.canon(X), X)
    table = Counter()
    for X in seen.values():
        order, M = pg_exact(X)
        table[(order, M, sigma_shape(X), core.is_minimal(list(X)))] += 1
    say(f"   distinct survivors up to rotation: {len(seen)}")
    say("   (|PG|, M, has the shape of Lemma sigma, passes the pattern test for shortness): count")
    for key in sorted(table):
        say(f"      {key}: {table[key]}")
    passing = [k for k in table if k[3]]
    ok = all(k[2] for k in passing) and all(k[0] <= 36 for k in passing)
    say(f"   every survivor that passes the shortness test has the predicted shape and |PG| <= 36: {ok}; "
        f"largest |PG| among them: {max(k[0] for k in passing)}")
    return ok


def part8():
    say("8. a six-term half of (R11:R3) plus one root delta")
    with open(os.path.join(CLAUDE, "core_results.json")) as f:
        halves = [tuple(h) for h in json.load(f)["halves"]["A"]]
    rng = random.Random(20261129)
    worst_in, worst_out, tested = 0, 0, 0
    growth = 0
    for D in halves:
        oD, _ = pg_exact(list(D))
        pool = list(range(L0)) if oD >= 2 else list(MU66) + rng.sample(range(L0), 40)
        for delta in pool:
            X = list(D) + [delta]
            r = pg_exact(X)
            if r is None:
                continue
            tested += 1
            inside = delta % 5 == 0 and delta % 7 == 0
            if inside:
                worst_in = max(worst_in, r[0])
            else:
                worst_out = max(worst_out, r[0])
                growth += r[0] > oD
    say(f"   {len(halves)} halves; {tested} configurations (all delta for halves with |PG| >= 2, all of mu_66 plus 40 random delta otherwise)")
    say(f"   largest |PG| with delta in mu_66: {worst_in}; with delta outside mu_66: {worst_out}; cases with |PG(D + delta)| > |PG(D)| and delta outside mu_66: {growth}")
    return worst_in <= 20 and worst_out <= 12 and growth == 0


# ------------------------------------------------------------------ 9. relations with 13

class Mod:
    """Roots of unity of order N modulo a prime l = 1 (mod N): a one-sided filter."""

    def __init__(self, N):
        ell = (2 ** 61 // N) * N + 1
        while not cyclo._is_prime(ell):
            ell += N
        primes = [p for p in range(2, N + 1) if N % p == 0 and all(p % q for q in range(2, p))]
        for h in range(2, 10 ** 6):
            g = pow(h, (ell - 1) // N, ell)
            if all(pow(g, N // p, ell) != 1 for p in primes):
                break
        self.N, self.ell = N, ell
        self.pw = [pow(g, e, ell) for e in range(N)]
        self.roots = set(self.pw)
        self.units = [t for t in range(1, N) if gcd(t, N) == 1]

    def count(self, exps):
        """Number of units t with t(S)/S a root of unity modulo l (an upper bound for the
        number of exact ones)."""
        s = sum(self.pw[e] for e in exps) % self.ell
        if s == 0:
            return None
        inv = pow(s, self.ell - 2, self.ell)
        c = 0
        for t in self.units:
            if sum(self.pw[(t * e) % self.N] for e in exps) % self.ell * inv % self.ell in self.roots:
                c += 1
        return c


def pg_field(N, exps, F):
    """Exact number of units t of Z/N with t(S) = zeta_N^k S for some k."""
    target = {F.vec([(k + e) % N for e in exps]): k for k in range(N)}
    return sum(1 for t in range(1, N) if gcd(t, N) == 1 and F.vec([(t * e) % N for e in exps]) in target)


def part9():
    say("9. halves of (R13:R3) and (R13:R5)")
    ok = True
    # (R13:R3) in mu_78: zeta_13^j = 6j, zeta_6^{+-1} = +-13
    N = 78
    V = [(6 * j) % N for j in range(1, 13)] + [13, N - 13]
    F, Mo = Field(N), Mod(N)
    assert not any(F.vec(V))
    hist = Counter()
    for idx in combinations(range(14), 7):
        hist[Mo.count([V[i] for i in idx])] += 1
    top = max(hist)
    ex = next([V[i] for i in idx] for idx in combinations(range(14), 7) if Mo.count([V[i] for i in idx]) == top)
    exact = pg_field(N, ex, F)
    say(f"   (R13:R3): 3432 halves; modular counts of projective symmetries in Gal(Q_78) {dict(sorted(hist.items()))}; "
        f"exact count for one half with the largest modular count: {exact}")
    ok &= top <= 24
    # (R13:R5) in mu_130: zeta_13^j = 10j (j = 1..12), -zeta_5^a = 65 + 26a (a = 1..4)
    N = 130
    V = [(10 * j) % N for j in range(1, 13)] + [(65 + 26 * a) % N for a in range(1, 5)]
    F, Mo = Field(N), Mod(N)
    assert not any(F.vec(V))
    hist = Counter()
    best = None
    for idx in combinations(range(16), 8):
        X = [V[i] for i in idx]
        c = Mo.count(X)
        hist[c] += 1
        if best is None or c > best[0]:
            best = (c, X)
    exact = pg_field(N, best[1], F)
    say(f"   (R13:R5): 12870 halves; modular counts in Gal(Q_130) {dict(sorted(hist.items()))}; "
        f"exact count for one half with the largest modular count: {exact}")
    ok &= max(hist) <= 24
    return ok


def main():
    parts = [part1, part2, part3, part4, part5, part6, part7, part8, part9]
    results = []
    for f in parts:
        results.append(bool(f()))
    say("results:", results)
    say("ALL PASS" if all(results) else "SOME CHECK FAILED")
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
