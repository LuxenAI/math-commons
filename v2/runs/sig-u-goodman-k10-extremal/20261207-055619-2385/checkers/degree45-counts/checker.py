#!/usr/bin/env python3
"""Independent checker for certificate "degree45-counts" (sig-u-goodman-k10-extremal).

Claim (harness note): the number of simple graphs on the labelled vertex set
{1..10} with every degree in {4,5} is 26615510712, and this equals
sum_k C(10,k) N[k], where N[k] is the number of labelled graphs on {1..10}
in which vertices 1..k have degree exactly 5 and vertices k+1..10 have
degree exactly 4.

Checklist, derived from the claim and the data format only (not from the
author's generator):
  C1  shape: n == 10; N has exactly the keys "0".."10"; every N[k] and total
      are non-negative Python ints (bools rejected).
  C2  handshake: for odd k the degree sum 5k + 4(10-k) = 40 + k is odd, so
      N[k] must be 0.
  C3  every N[k] equals an exact recount by method A (dynamic programme on the
      multiset of residual degrees, choosing neighbours class by class with
      binomial coefficients).
  C4  every N[k] equals an exact recount by method B (labelled residual degree
      vector, neighbour sets enumerated explicitly as subsets, no symmetry
      reduction).  A and B share no code.
  C5  total == sum_{k=0}^{10} C(10,k) N[k], with C(10,k) from Pascal's triangle.
  C6  total equals a direct count of labelled graphs on {1..10} with every
      degree in {4,5} (method C: vertex-by-vertex construction allowing each
      final degree to be 4 or 5), which does not use the reduction to N[k].
  C7  total == 26615510712, the number stated in the claim.
  S1  (supporting) brute force over all 2^C(n,2) graphs for n = 4, 5, 6
      agrees with methods A, B, C on every degree sequence / degree set used,
      and, for n = 5, 6, the number of 2-colourings of K_n with the minimum
      number of monochromatic triangles equals the number of graphs whose
      degrees all lie in the maximisers of d(n-1-d).
  S2  (supporting) Goodman arithmetic for n = 10: C(10,3) - floor(5*floor(81/4))
      = 20; d(9-d) <= 20 with equality iff d in {4,5}; so via Goodman's
      identity  #mono = C(n,3) - (1/2) sum_v r_v (n-1-r_v)  the minimisers are
      exactly the colourings whose red graph has all degrees in {4,5}.  The
      identity itself is tested exactly on 300 deterministic pseudo-random
      colourings of K_10 (a sanity test, not a proof).
  NC  negative controls: several corrupted copies of the data must each be
      rejected by the same verification routine.

Exact integer arithmetic only.  No floats, no math module, no subprocesses.
Last printed line is JSON {"ok": ..., "checked": ...}; exit 0 only if all pass.
"""

import copy
import itertools
import json
import sys
from fractions import Fraction

CLAIMED_TOTAL = 26615510712


# ---------------------------------------------------------------- binomials
def pascal(nmax):
    rows = [[1]]
    for n in range(1, nmax + 1):
        prev = rows[-1]
        row = [1] * (n + 1)
        for k in range(1, n):
            row[k] = prev[k - 1] + prev[k]
        rows.append(row)
    return rows


PASCAL = pascal(64)


def binom(n, k):
    if k < 0 or n < 0 or k > n:
        return 0
    return PASCAL[n][k]


# ------------------------------------------------ method A: multiset DP
def count_graphs_A(degrees):
    """Number of labelled simple graphs with the given degree sequence.

    State: tuple c where c[v] = number of not-yet-processed vertices whose
    residual (still unmatched) degree is v.  Process one vertex of the largest
    residual degree d: choose j_v of the c'_v other vertices of residual v
    (v >= 1) as neighbours, sum j_v = d, in prod C(c'_v, j_v) ways; those
    j_v vertices drop to residual v-1.
    """
    if not degrees:
        return 1
    D = max(degrees)
    c0 = [0] * (D + 1)
    for d in degrees:
        if d < 0:
            return 0
        c0[d] += 1
    memo = {}

    def f(c):
        if c in memo:
            return memo[c]
        total_vertices = sum(c)
        if total_vertices == 0:
            return 1
        d = max(v for v in range(len(c)) if c[v] > 0)
        cl = list(c)
        cl[d] -= 1
        if d == 0:
            res = f(tuple(cl))
            memo[c] = res
            return res
        if d > total_vertices - 1:
            memo[c] = 0
            return 0
        res = 0
        classes = [v for v in range(1, len(cl)) if cl[v] > 0]

        def rec(idx, need, ways, newc):
            nonlocal res
            if need == 0:
                res += ways * f(tuple(newc))
                return
            if idx == len(classes):
                return
            v = classes[idx]
            for j in range(0, min(need, cl[v]) + 1):
                if j:
                    newc[v] -= j
                    newc[v - 1] += j
                rec(idx + 1, need - j, ways * binom(cl[v], j), newc)
                if j:
                    newc[v] += j
                    newc[v - 1] -= j

        rec(0, d, 1, list(cl))
        memo[c] = res
        return res

    return f(tuple(c0))


# -------------------------------------- method B: labelled explicit subsets
def count_graphs_B(degrees):
    """Same quantity, by a different route: the first remaining vertex picks
    an explicit subset of the later vertices as neighbours; the memo key is
    the labelled (unsorted) residual vector of the remaining vertices."""
    memo = {}

    def g(res):
        if res in memo:
            return memo[res]
        if not res:
            return 1
        r0 = res[0]
        rest = res[1:]
        if r0 < 0:
            memo[res] = 0
            return 0
        if sum(res) % 2 == 1:
            memo[res] = 0
            return 0
        avail = [i for i in range(len(rest)) if rest[i] >= 1]
        if r0 > len(avail):
            memo[res] = 0
            return 0
        total = 0
        for S in itertools.combinations(avail, r0):
            new = list(rest)
            for i in S:
                new[i] -= 1
            total += g(tuple(new))
        memo[res] = total
        return total

    return g(tuple(degrees))


# ------------------------- method C: direct count with degree set allowed
def count_graphs_degree_set(n, allowed):
    """Number of labelled simple graphs on n vertices in which every vertex
    degree lies in the set `allowed`.  Vertices are processed 0..n-1; the
    state is the labelled tuple of degrees already acquired (from earlier
    vertices) by the vertices not yet processed.  Vertex i chooses an
    explicit subset of later vertices; its final degree must be allowed and
    no later vertex may exceed max(allowed)."""
    allowed = frozenset(allowed)
    cap = max(allowed)
    memo = {}

    def h(state):
        if state in memo:
            return memo[state]
        if not state:
            return 1
        a = state[0]
        rest = state[1:]
        m = len(rest)
        total = 0
        for s in range(0, m + 1):
            if a + s not in allowed:
                continue
            for S in itertools.combinations(range(m), s):
                new = list(rest)
                ok = True
                for i in S:
                    new[i] += 1
                    if new[i] > cap:
                        ok = False
                        break
                if ok:
                    total += h(tuple(new))
        memo[state] = total
        return total

    return h(tuple([0] * n))


# ----------------------------------------------------- brute force (small n)
def all_edges(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def brute_force(n):
    """Enumerate all 2^C(n,2) graphs / 2-colourings of K_n.  Returns
    (degree-sequence histogram, histogram of #monochromatic triangles,
     map from #mono -> list of sorted-degree multisets is not needed)."""
    E = all_edges(n)
    idx = {e: t for t, e in enumerate(E)}
    tris = [(idx[(a, b)], idx[(a, c)], idx[(b, c)])
            for a, b, c in itertools.combinations(range(n), 3)]
    deg_hist = {}
    mono_hist = {}
    mono_min_degsets = {}
    for mask in range(1 << len(E)):
        deg = [0] * n
        for t, (i, j) in enumerate(E):
            if (mask >> t) & 1:
                deg[i] += 1
                deg[j] += 1
        key = tuple(deg)
        deg_hist[key] = deg_hist.get(key, 0) + 1
        mono = 0
        for x, y, z in tris:
            bx = (mask >> x) & 1
            if bx == ((mask >> y) & 1) and bx == ((mask >> z) & 1):
                mono += 1
        mono_hist[mono] = mono_hist.get(mono, 0) + 1
        mono_min_degsets.setdefault(mono, set()).update(deg)
    return deg_hist, mono_hist, mono_min_degsets


def goodman_min(n):
    # C(n,3) - floor((n/2) * floor(((n-1)/2)^2)), exactly with Fractions.
    inner = Fraction(n - 1, 2) ** 2
    inner_floor = inner.numerator // inner.denominator
    outer = Fraction(n, 2) * inner_floor
    outer_floor = outer.numerator // outer.denominator
    return binom(n, 3) - outer_floor


def maximisers(n):
    vals = [d * (n - 1 - d) for d in range(n)]
    best = max(vals)
    return frozenset(d for d in range(n) if vals[d] == best)


# ----------------------------------------------- core verification of data
def recompute_N(n):
    """Return dict k -> (A, B) recounts of N[k]."""
    out = {}
    for k in range(n + 1):
        degs = [5] * k + [4] * (n - k)
        out[k] = (count_graphs_A(degs), count_graphs_B(degs))
    return out


def verify(data, recount, direct_total, emit):
    """Run checks C1..C7 on `data`.  `recount` and `direct_total` are the
    independent recomputations (computed once).  `emit(name, ok, detail)`
    reports each check.  Returns True iff all pass."""
    all_ok = True

    def rep(name, ok, detail):
        nonlocal all_ok
        all_ok = all_ok and ok
        emit(name, ok, detail)

    def is_int(x):
        return isinstance(x, int) and not isinstance(x, bool)

    # C1 shape
    shape_ok = isinstance(data, dict)
    shape_detail = []
    if shape_ok:
        if not (is_int(data.get("n")) and data.get("n") == 10):
            shape_ok = False
            shape_detail.append("n != 10")
        N = data.get("N")
        want_keys = {str(k) for k in range(11)}
        if not isinstance(N, dict) or set(N.keys()) != want_keys:
            shape_ok = False
            shape_detail.append("N keys are not exactly '0'..'10'")
        else:
            for k in want_keys:
                if not is_int(N[k]) or N[k] < 0:
                    shape_ok = False
                    shape_detail.append("N[%s] not a non-negative int" % k)
        if not is_int(data.get("total")) or data.get("total") < 0:
            shape_ok = False
            shape_detail.append("total not a non-negative int")
    else:
        shape_detail.append("data is not an object")
    rep("C1 shape (n=10, N keys 0..10, non-negative ints, int total)",
        shape_ok, "; ".join(shape_detail) or "ok")
    if not shape_ok:
        return False
    N = {k: data["N"][str(k)] for k in range(11)}
    total = data["total"]

    # C2 handshake parity
    bad = [k for k in range(11) if (40 + k) % 2 == 1 and N[k] != 0]
    rep("C2 N[k] = 0 for odd k (degree sum 40+k odd)", not bad,
        "violations at k=%s" % bad if bad else "ok")

    # C3 / C4 per-k recounts
    for k in range(11):
        a, b = recount[k]
        rep("C3 N[%d] = %d matches method A recount %d" % (k, N[k], a),
            N[k] == a, "")
        rep("C4 N[%d] = %d matches method B recount %d" % (k, N[k], b),
            N[k] == b, "")

    # C5 weighted sum
    wsum = sum(binom(10, k) * N[k] for k in range(11))
    rep("C5 total = %d equals sum_k C(10,k) N[k] = %d" % (total, wsum),
        total == wsum, "")

    # C6 direct count
    rep("C6 total = %d equals direct count of {4,5}-degree graphs %d"
        % (total, direct_total), total == direct_total, "")

    # C7 claimed number
    rep("C7 total = %d equals claimed 26615510712" % total,
        total == CLAIMED_TOTAL, "")

    return all_ok


# ---------------------------------------------------------------- main
def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py data.json")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        return 1
    with open(sys.argv[1], "r", encoding="utf-8") as fh:
        data = json.load(fh)

    results = []

    def emit(name, ok, detail):
        results.append(ok)
        line = ("PASS " if ok else "FAIL ") + name
        if detail and detail != "ok":
            line += " -- " + detail
        print(line)

    # ---- S1: validate the counting methods and the Goodman link on small n
    for n in (4, 5, 6):
        deg_hist, mono_hist, _ = brute_force(n)
        # every degree sequence that occurs, plus a few that do not
        seqs = set(deg_hist.keys())
        seqs.update({tuple([n - 1] * n), tuple([1] * n), tuple([n] + [1] * (n - 1))})
        mismatches = []
        for s in sorted(seqs):
            bf = deg_hist.get(s, 0)
            a = count_graphs_A(list(s))
            b = count_graphs_B(list(s))
            if not (a == b == bf):
                mismatches.append((s, bf, a, b))
        emit("S1 n=%d: methods A and B equal brute force on %d degree sequences"
             % (n, len(seqs)), not mismatches,
             "mismatch %s" % (mismatches[:3],) if mismatches else "ok")
        # method C against brute force for several degree sets
        csets = [maximisers(n), frozenset({1, 2}), frozenset({0, n - 1}),
                 frozenset(range(n))]
        cbad = []
        for A in csets:
            bf = sum(v for s, v in deg_hist.items() if all(d in A for d in s))
            c = count_graphs_degree_set(n, A)
            if bf != c:
                cbad.append((sorted(A), bf, c))
        emit("S1 n=%d: method C equals brute force on degree sets %s"
             % (n, [sorted(A) for A in csets]), not cbad,
             "mismatch %s" % (cbad,) if cbad else "ok")
        if n >= 5:
            m = min(mono_hist)
            gm = goodman_min(n)
            cnt = mono_hist[m]
            viaC = count_graphs_degree_set(n, maximisers(n))
            emit("S1 n=%d: brute-force min #mono = %d equals Goodman bound %d; "
                 "#minimisers %d equals #graphs with degrees in %s = %d"
                 % (n, m, gm, cnt, sorted(maximisers(n)), viaC),
                 m == gm and cnt == viaC, "")

    # ---- S2: Goodman arithmetic for n = 10
    n = 10
    gm = goodman_min(n)
    mx = maximisers(n)
    best = max(d * (n - 1 - d) for d in range(n))
    # if every red degree r_v attains d(9-d)=20 then #mono = 120 - 10*20/2 = 20
    attained = binom(n, 3) - Fraction(n * best, 2)
    emit("S2 n=10: Goodman bound m = %d; d(9-d) max %d attained exactly at d in %s; "
         "C(10,3) - 10*%d/2 = %s" % (gm, best, sorted(mx), best, attained),
         gm == 20 and mx == frozenset({4, 5}) and attained == gm, "")

    # Goodman identity on deterministic pseudo-random colourings of K_10
    E = all_edges(n)
    tris = list(itertools.combinations(range(n), 3))
    state = 0x2545F4914F6CDD1D
    ident_ok = True
    samples = 300
    for t in range(samples):
        state = (state * 6364136223846793005 + 1442695040888963407) % (1 << 64)
        bits = state >> 19  # 45 bits
        red = set()
        for i, e in enumerate(E):
            if (bits >> i) & 1:
                red.add(e)
        deg = [0] * n
        for (i, j) in red:
            deg[i] += 1
            deg[j] += 1
        mono = 0
        for a, b, c in tris:
            x = (a, b) in red
            if x == ((a, c) in red) and x == ((b, c) in red):
                mono += 1
        formula = Fraction(binom(n, 3)) - Fraction(sum(r * (n - 1 - r) for r in deg), 2)
        if formula != mono:
            ident_ok = False
            break
    emit("S2 n=10: Goodman identity #mono = C(10,3) - (1/2) sum r_v(9-r_v) "
         "holds on %d deterministic sample colourings" % samples, ident_ok, "")

    # ---- independent recomputation for n = 10
    recount = recompute_N(10)
    direct_total = count_graphs_degree_set(10, frozenset({4, 5}))
    ab_agree = all(recount[k][0] == recount[k][1] for k in range(11))
    emit("R  methods A and B agree for every k = 0..10: %s"
         % [recount[k][0] for k in range(11)], ab_agree, "")
    sym_ok = all(recount[k][0] == recount[10 - k][0] for k in range(11))
    emit("R  recount satisfies complement symmetry N[k] = N[10-k]", sym_ok, "")

    # ---- C1..C7 on the supplied data
    data_ok = verify(data, recount, direct_total, emit)

    # ---- NC: negative controls (corrupted copies must be rejected)
    def silent(name, ok, detail):
        pass

    corruptions = []
    c1 = copy.deepcopy(data)
    c1["N"]["4"] = c1["N"]["4"] + 1
    c1["total"] = c1["total"] + binom(10, 4)  # keep the weighted sum consistent
    corruptions.append(("N[4]+1 with total adjusted consistently", c1))
    c2 = copy.deepcopy(data)
    c2["total"] = c2["total"] + 2
    corruptions.append(("total+2", c2))
    c3 = copy.deepcopy(data)
    c3["N"]["3"] = 7
    c3["total"] = c3["total"] + 7 * binom(10, 3)
    corruptions.append(("N[3]=7 (odd k) with total adjusted", c3))
    c4 = copy.deepcopy(data)
    c4["N"]["0"], c4["N"]["2"] = c4["N"]["2"], c4["N"]["0"]
    c4["total"] = sum(binom(10, k) * c4["N"][str(k)] for k in range(11))
    corruptions.append(("N[0] and N[2] swapped, total recomputed", c4))
    c5 = copy.deepcopy(data)
    del c5["N"]["10"]
    corruptions.append(("N[10] removed", c5))
    c6 = copy.deepcopy(data)
    c6["N"]["6"] = str(c6["N"]["6"])
    corruptions.append(("N[6] given as a string", c6))
    for label, bad in corruptions:
        rejected = not verify(bad, recount, direct_total, silent)
        emit("NC corrupted copy (%s) is rejected" % label, rejected, "")

    ok = all(results) and data_ok
    if ok:
        print("VERIFIED")
    checked = ("N[k] for k=0..10 recomputed exactly by two independent DPs "
               "(multiset/binomial and labelled explicit-subset), odd-k zeros, "
               "total = sum C(10,k)N[k] = direct count of labelled graphs on "
               "{1..10} with all degrees in {4,5} = 26615510712; DP methods "
               "validated against brute force for n=4,5,6; Goodman link "
               "(min m=20 iff all red degrees in {4,5}) checked arithmetically "
               "and on n=5,6 by brute force; %d negative controls rejected"
               % len(corruptions))
    print(json.dumps({"ok": bool(ok), "checked": checked if ok else
                      "FAILED: " + checked}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
