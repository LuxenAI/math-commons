#!/usr/bin/env python3
"""Independent checker for certificate "degree45-counts"
(problem sig-u-goodman-k10-extremal, part (b)).

Claim: the number of simple graphs on the labelled vertex set {1..10} with
every degree in {4,5} is 26615510712, which equals sum_k C(10,k) N[k], where
N[k] = number of labelled graphs on {1..10} in which vertices 1..k have degree
exactly 5 and vertices k+1..10 have degree exactly 4.

Strongest precise reading checked here: every one of the eleven N[k] in the
data is the exact count, total is exactly sum C(10,k) N[k], total is the exact
number of labelled graphs with all degrees in {4,5} (recounted directly, not
via N[k]), total == 26615510712, and (bridge to the question) the minimum
number m of monochromatic triangles over all 2^45 colourings of K_10 is 20 and
the colourings attaining it are exactly those whose red graph has every degree
in {4,5}, so the number of extremal colourings equals total.

Checklist (derived from the statement and the claim, not from any generator):
  D1  data shape: n == 10, N has exactly keys "0".."10", all values and total
      are ints (no floats/bools/strings), no duplicate JSON keys, all >= 0.
  D2  handshake: N[k] == 0 for odd k (degree sum 40 + k odd).
  D3  complement symmetry N[k] == N[10-k] (complement + reversal relabelling).
  D4  every N[k] equals recount by method A (multiset-of-residual-degrees DP).
  D5  every N[k] equals recount by method B (labelled residual vector, explicit
      neighbour subsets, no symmetry reduction).  A and B share no code.
  D6  total == sum_{k} C(10,k) N[k] (binomials from Pascal's triangle).
  D7  total equals method C: direct count of graphs on 10 labelled vertices
      with every degree in {4,5} (histogram DP, no split by k).
  D8  total == 26615510712 (the claimed number).
  S1  methods A, B, C agree with brute force over all 2^C(n,2) graphs, n=4,5,6.
  G1  triangle lemma: for each of the 8 colourings of a triangle, number of
      vertices whose two triangle edges differ in colour is 0 if mono, else 2.
      Hence (double counting angles) #mono = C(n,3) - (1/2) sum_v r_v b_v for
      every colouring of K_n.
  G2  identity G1 confirmed by brute force on all colourings of K_4, K_5, K_6,
      and on 300 deterministic pseudo-random colourings of K_10.
  G3  n=10: r(9-r) <= 20 for r in 0..9 with equality iff r in {4,5}; Goodman
      bound C(10,3) - floor(5*floor((9/2)^2)) == 20, hence every colouring has
      >= 20 mono triangles with equality iff all red degrees lie in {4,5}.
  G4  attainment: explicit circulant colouring has exactly 20 mono triangles,
      so m = 20 and #extremal colourings == total.
  G5  small-n analogue: brute force over all colourings of K_4, K_5, K_6 gives
      min == Goodman formula and #minimisers == method-C count.
  NC  negative controls: corrupted copies of the data must be rejected.

Exact arithmetic only (int, Fraction).  Usage: python3 -I checker.py data.json
"""
import sys
import json
from fractions import Fraction
from itertools import combinations, product

CLAIMED_TOTAL = 26615510712
NV = 10


# ---------------------------------------------------------------- binomials
def _pascal(m):
    rows = [[1]]
    for i in range(1, m + 1):
        p = rows[-1]
        rows.append([1] + [p[j - 1] + p[j] for j in range(1, i)] + [1])
    return rows


PASCAL = _pascal(64)


def binom(a, b):
    if a < 0 or b < 0 or b > a:
        return 0
    return PASCAL[a][b]


# ---------------------------------------------------------------- method A
def count_A(degs):
    """Labelled simple graphs with degree sequence degs (vertex i has degs[i]).
    State: multiset (sorted tuple) of residual degrees of unprocessed vertices;
    valid because the completion count is invariant under relabelling."""
    memo = {}

    def f(state):
        if not state:
            return 1
        if state in memo:
            return memo[state]
        d = state[0]
        rest = state[1:]
        vals = sorted(set(rest), reverse=True)
        groups = [(v, rest.count(v)) for v in vals]
        acc = [0]

        def rec(gi, need, weight, chosen):
            if gi == len(groups):
                if need == 0:
                    new = []
                    for (v, m), c in zip(groups, chosen):
                        new.extend([v - 1] * c)
                        new.extend([v] * (m - c))
                    acc[0] += weight * f(tuple(sorted(new, reverse=True)))
                return
            v, m = groups[gi]
            top = min(m, need) if v >= 1 else 0
            for c in range(top + 1):
                rec(gi + 1, need - c, weight * binom(m, c), chosen + [c])

        rec(0, d, 1, [])
        memo[state] = acc[0]
        return acc[0]

    if any(x < 0 for x in degs):
        return 0
    return f(tuple(sorted(degs, reverse=True)))


# ---------------------------------------------------------------- method B
def count_B(degs):
    """Same count, labelled residual vector, explicit neighbour subsets."""
    memo = {}

    def g(res):
        if not res:
            return 1
        hit = memo.get(res)
        if hit is not None:
            return hit
        d = res[0]
        rest = res[1:]
        out = 0
        if 0 <= d <= len(rest):
            for S in combinations(range(len(rest)), d):
                nxt = list(rest)
                good = True
                for j in S:
                    if nxt[j] <= 0:
                        good = False
                        break
                    nxt[j] -= 1
                if good:
                    out += g(tuple(nxt))
        memo[res] = out
        return out

    if any(x < 0 for x in degs):
        return 0
    return g(tuple(degs))


# ---------------------------------------------------------------- method C
def count_C(n, allowed):
    """Labelled simple graphs on n vertices with every degree in `allowed`.
    State: histogram h[a] = number of unprocessed vertices whose degree so far
    (edges to processed vertices) is a, a = 0..top.  Process one vertex of the
    largest present a; choose how many neighbours from each bucket."""
    allowed = frozenset(allowed)
    if not allowed:
        return 0 if n > 0 else 1
    top = max(allowed)
    memo = {}

    def h(hist):
        if sum(hist) == 0:
            return 1
        if hist in memo:
            return memo[hist]
        a = max(i for i in range(top + 1) if hist[i] > 0)
        others = list(hist)
        others[a] -= 1
        total = 0
        # enumerate c[b] for b = 0..top-1 (bucket top cannot gain an edge)
        stack = [(0, [], 1)]
        while stack:
            b, cs, w = stack.pop()
            if b == top:
                s = sum(cs)
                if (a + s) in allowed:
                    nh = list(others)
                    for bb, c in enumerate(cs):
                        nh[bb] -= c
                        nh[bb + 1] += c
                    total += w * h(tuple(nh))
                continue
            for c in range(others[b] + 1):
                stack.append((b + 1, cs + [c], w * binom(others[b], c)))
        memo[hist] = total
        return total

    start = [0] * (top + 1)
    start[0] = n
    return h(tuple(start))


# ---------------------------------------------------------------- brute force
def all_edges(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def brute_degree_tally(n):
    E = all_edges(n)
    tally = {}
    for mask in range(1 << len(E)):
        deg = [0] * n
        for t, (i, j) in enumerate(E):
            if (mask >> t) & 1:
                deg[i] += 1
                deg[j] += 1
        key = tuple(deg)
        tally[key] = tally.get(key, 0) + 1
    return tally


def mono_triangles(n, red):
    """red: set of frozenset edges coloured red; others blue."""
    cnt = 0
    for a, b, c in combinations(range(n), 3):
        x = frozenset((a, b)) in red
        y = frozenset((a, c)) in red
        z = frozenset((b, c)) in red
        if x == y == z:
            cnt += 1
    return cnt


def goodman_formula(n):
    inner = Fraction(n - 1, 2) ** 2
    inner_floor = inner.numerator // inner.denominator
    outer = Fraction(n, 2) * inner_floor
    outer_floor = outer.numerator // outer.denominator
    return binom(n, 3) - outer_floor


def identity_rhs(n, red):
    r = [0] * n
    for e in red:
        for v in e:
            r[v] += 1
    s = sum(Fraction(r[v] * (n - 1 - r[v])) for v in range(n))
    return Fraction(binom(n, 3)) - s / 2, r


# ---------------------------------------------------------------- data checks
def _no_dup_hook(pairs):
    seen = {}
    for k, v in pairs:
        if k in seen:
            raise ValueError("duplicate key %r" % (k,))
        seen[k] = v
    return seen


def is_int(x):
    return type(x) is int


def validate(data, ref):
    """Return list of (name, ok, detail).  ref holds recomputed values."""
    res = []
    keys = [str(k) for k in range(NV + 1)]
    shape_ok = (isinstance(data, dict) and is_int(data.get("n"))
                and data.get("n") == NV and isinstance(data.get("N"), dict)
                and sorted(data["N"].keys(), key=lambda s: (len(s), s)) == keys
                and all(is_int(data["N"][k]) and data["N"][k] >= 0 for k in keys)
                and is_int(data.get("total")) and data["total"] >= 0)
    res.append(("D1 shape: n==10, N keys 0..10, nonneg ints, int total",
                shape_ok, ""))
    if not shape_ok:
        for nm in ("D2", "D3", "D4", "D5", "D6", "D7", "D8"):
            res.append((nm + " skipped (bad shape)", False, ""))
        return res
    N = [data["N"][k] for k in keys]
    tot = data["total"]

    bad = [k for k in range(NV + 1) if k % 2 == 1 and N[k] != 0]
    res.append(("D2 handshake: N[k]==0 for odd k", not bad,
                "violations at k=%s" % bad if bad else ""))

    bad = [k for k in range(NV + 1) if N[k] != N[NV - k]]
    res.append(("D3 complement symmetry N[k]==N[10-k]", not bad,
                "violations at k=%s" % bad if bad else ""))

    bad = [k for k in range(NV + 1) if N[k] != ref["A"][k]]
    res.append(("D4 N[k] == method A recount for all k", not bad,
                "mismatch at k=%s" % bad if bad else ""))

    bad = [k for k in range(NV + 1) if N[k] != ref["B"][k]]
    res.append(("D5 N[k] == method B recount for all k", not bad,
                "mismatch at k=%s" % bad if bad else ""))

    s = sum(binom(NV, k) * N[k] for k in range(NV + 1))
    res.append(("D6 total == sum C(10,k) N[k]", s == tot,
                "sum=%d total=%d" % (s, tot)))

    res.append(("D7 total == method C direct count (degrees in {4,5})",
                tot == ref["C"], "C=%d total=%d" % (ref["C"], tot)))

    res.append(("D8 total == claimed 26615510712", tot == CLAIMED_TOTAL,
                "total=%d" % tot))
    return res


def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py data.json")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        sys.exit(2)
    lines = []  # (name, ok, detail)

    try:
        with open(sys.argv[1], "r", encoding="utf-8") as fh:
            data = json.load(fh, object_pairs_hook=_no_dup_hook)
        parsed = True
        perr = ""
    except Exception as exc:  # noqa
        data = None
        parsed = False
        perr = str(exc)
    lines.append(("D0 data parses as JSON without duplicate keys", parsed, perr))

    # ---- independent recomputation (does not read the data)
    patt = [[5] * k + [4] * (NV - k) for k in range(NV + 1)]
    refA = [count_A(p) for p in patt]
    refB = [count_B(p) for p in patt]
    refC = count_C(NV, {4, 5})
    ref = {"A": refA, "B": refB, "C": refC}
    lines.append(("R1 methods A and B agree on all 11 patterns", refA == refB,
                  "A=%s B=%s" % (refA, refB)))
    sA = sum(binom(NV, k) * refA[k] for k in range(NV + 1))
    lines.append(("R2 sum C(10,k) A[k] == method C direct count", sA == refC,
                  "sum=%d C=%d" % (sA, refC)))

    # ---- S1: brute force validation of the counting methods
    s1_ok = True
    s1_detail = []
    for n in (4, 5, 6):
        tally = brute_degree_tally(n)
        tuples = product(range(n + 1), repeat=n) if n <= 5 else \
            list(tally.keys()) + [t for t in product(range(n), repeat=n)
                                  if sum(t) % 2 == 0 and t not in tally][:4000]
        cnt = 0
        for t in tuples:
            t = tuple(t)
            want = tally.get(t, 0)
            a = count_A(list(t))
            b = count_B(list(t))
            if a != want or b != want:
                s1_ok = False
                s1_detail.append("n=%d deg=%s brute=%d A=%d B=%d" % (n, t, want, a, b))
            cnt += 1
        for r in range(1, n + 1):
            for D in combinations(range(n), r):
                want = sum(v for t, v in tally.items() if all(x in D for x in t))
                c = count_C(n, set(D))
                if c != want:
                    s1_ok = False
                    s1_detail.append("n=%d D=%s brute=%d C=%d" % (n, D, want, c))
                cnt += 1
        if s1_ok:
            s1_detail.append("n=%d: %d cases" % (n, cnt))
    lines.append(("S1 methods A,B,C == brute force over all graphs, n=4,5,6",
                  s1_ok, "; ".join(x for x in s1_detail if x)[:300]))

    # ---- G1: triangle lemma (complete finite check)
    g1_ok = True
    for cols in product((0, 1), repeat=3):
        # edges: e0 = {u,v}, e1 = {u,w}, e2 = {v,w}
        u_bi = cols[0] != cols[1]
        v_bi = cols[0] != cols[2]
        w_bi = cols[1] != cols[2]
        angles = int(u_bi) + int(v_bi) + int(w_bi)
        mono = cols[0] == cols[1] == cols[2]
        if angles != (0 if mono else 2):
            g1_ok = False
    lines.append(("G1 triangle lemma: bichromatic angles = 0 (mono) or 2 (else)",
                  g1_ok, "all 8 triangle colourings"))

    # ---- G2: identity by brute force (small n) and sampled (n = 10)
    g2_ok = True
    g5_ok = True
    g5_detail = []
    for n in (4, 5, 6):
        E = all_edges(n)
        counts = {}
        for mask in range(1 << len(E)):
            red = {frozenset(E[t]) for t in range(len(E)) if (mask >> t) & 1}
            T = mono_triangles(n, red)
            rhs, r = identity_rhs(n, red)
            if Fraction(T) != rhs:
                g2_ok = False
            counts[T] = counts.get(T, 0) + 1
        m = min(counts)
        # degree set maximising r(n-1-r)
        best = max(r * (n - 1 - r) for r in range(n))
        D = {r for r in range(n) if r * (n - 1 - r) == best}
        expect = count_C(n, D)
        gf = goodman_formula(n)
        # for these n the formula bound is attained by all-degrees-in-D graphs
        ok_n = (m == gf) and (counts[m] == expect)
        g5_ok = g5_ok and ok_n
        g5_detail.append("n=%d min=%d formula=%d #min=%d countC=%d"
                         % (n, m, gf, counts[m], expect))
    E10 = all_edges(NV)
    seed = 123456789
    for _ in range(300):
        red = set()
        for e in E10:
            seed = (seed * 6364136223846793005 + 1442695040888963407) % (1 << 64)
            if (seed >> 33) & 1:
                red.add(frozenset(e))
        T = mono_triangles(NV, red)
        rhs, r = identity_rhs(NV, red)
        if Fraction(T) != rhs:
            g2_ok = False
    lines.append(("G2 #mono == C(n,3) - (1/2)sum r_v b_v (all colourings n=4..6, "
                  "300 colourings n=10)", g2_ok, ""))

    # ---- G3: extremal analysis for n = 10
    vals = {r: r * (NV - 1 - r) for r in range(NV)}
    g3a = max(vals.values()) == 20 and \
        {r for r in vals if vals[r] == 20} == {4, 5}
    gf10 = goodman_formula(NV)
    lower = binom(NV, 3) - Fraction(NV * 20, 2)
    g3 = g3a and gf10 == 20 and lower == 20
    lines.append(("G3 n=10: max r(9-r)=20 iff r in {4,5}; Goodman bound = "
                  "120-100 = 20", g3, "formula=%d" % gf10))

    # ---- G4: attainment by explicit circulant colourings
    g4_ok = True
    for conn in ({1, 2, 8, 9}, {1, 2, 5, 8, 9}, {1, 3, 7, 9}):
        red = {frozenset((i, j)) for i, j in E10 if (j - i) % NV in conn}
        T = mono_triangles(NV, red)
        _, r = identity_rhs(NV, red)
        if not (T == 20 and all(x in (4, 5) for x in r)):
            g4_ok = False
    lines.append(("G4 explicit circulant colourings of K_10 have exactly 20 "
                  "mono triangles (m = 20 attained)", g4_ok, ""))
    lines.append(("G5 small n: brute-force min == Goodman formula and "
                  "#minimisers == method C", g5_ok, "; ".join(g5_detail)))

    # ---- validate the actual data
    if parsed:
        vres = validate(data, ref)
    else:
        vres = [("D1..D8 skipped (unparseable data)", False, "")]
    lines.extend(vres)

    # ---- negative controls
    def corrupt_variants(d):
        import copy
        out = []
        c = copy.deepcopy(d); c["N"]["4"] += 1
        out.append(("N[4] += 1", c))
        c = copy.deepcopy(d); c["N"]["4"] += 1; c["total"] += binom(NV, 4)
        out.append(("N[4] += 1 and total adjusted consistently", c))
        c = copy.deepcopy(d); c["total"] += 1
        out.append(("total += 1", c))
        c = copy.deepcopy(d); c["N"]["1"] = 1; c["total"] += binom(NV, 1)
        out.append(("N[1] = 1, total adjusted", c))
        c = copy.deepcopy(d); c["N"]["0"], c["N"]["2"] = c["N"]["2"], c["N"]["0"]
        c["N"]["10"], c["N"]["8"] = c["N"]["8"], c["N"]["10"]
        c["total"] = sum(binom(NV, k) * c["N"][str(k)] for k in range(NV + 1))
        out.append(("swap N[0]<->N[2] and N[10]<->N[8], total recomputed", c))
        c = copy.deepcopy(d); c["N"]["6"] = float(c["N"]["6"])
        out.append(("N[6] as float", c))
        c = copy.deepcopy(d); del c["N"]["10"]
        out.append(("missing key 10", c))
        c = copy.deepcopy(d)
        for k in range(NV + 1):
            c["N"][str(k)] *= 2
        c["total"] *= 2
        out.append(("all counts doubled consistently", c))
        return out

    nc_ok = True
    if parsed and isinstance(data, dict) and isinstance(data.get("N"), dict) \
            and all(str(k) in data["N"] for k in range(NV + 1)) \
            and "total" in data:
        for name, cdata in corrupt_variants(data):
            try:
                cres = validate(cdata, ref)
                rejected = not all(ok for _, ok, _ in cres)
            except Exception:
                rejected = True
            nc_ok = nc_ok and rejected
            lines.append(("NC corrupted copy rejected: " + name, rejected, ""))
    else:
        nc_ok = False
        lines.append(("NC negative controls skipped (bad data)", False, ""))

    all_ok = all(ok for _, ok, _ in lines)
    for name, ok, detail in lines:
        print("[%s] %s%s" % ("PASS" if ok else "FAIL", name,
                             (" -- " + detail) if detail else ""))
    print("recomputed N[k] = %s" % refA)
    print("recomputed total = %d" % refC)
    if all_ok:
        print("VERIFIED")
    else:
        print("NOT VERIFIED")
    checked = ("N[k] for k=0..10 recounted exactly by two independent DPs "
               "(A multiset, B labelled subsets), total == sum C(10,k)N[k] == "
               "direct count of labelled graphs on 10 vertices with all degrees "
               "in {4,5} == 26615510712; methods validated by brute force n<=6; "
               "Goodman bridge: m=20 and extremal colourings of K_10 are exactly "
               "red graphs with all degrees in {4,5}; %d corrupted copies rejected"
               % sum(1 for n_, _, _ in lines if n_.startswith("NC ")))
    print(json.dumps({"ok": bool(all_ok), "checked": checked if all_ok else
                      "FAILED: " + "; ".join(n_ for n_, ok, _ in lines if not ok)}))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
