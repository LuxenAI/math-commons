"""Independent checker for certificate "check-n1" of fc-erdos-24 (Erdos Problem 24).

Statement: does every triangle-free graph on 5n vertices contain at most n^5
copies of C5?  This certificate treats only n = 1: on 5 vertices the bound is
1^5 = 1.

Claim: over all 2^10 labelled graphs on 5 vertices, the triangle-free ones
contain at most one 5-cycle.  Data: one line giving the number of distinct
5-cycles in K5 (12) and the maximum C5 count over triangle-free graphs (1).

A "copy of C5" is read as a subgraph isomorphic to C5.  The checklist is in
VERIFIER.md.  Arithmetic is exact (int and fractions.Fraction only).

Run: python3 -I checker.py data.txt
"""

import json
import re
import sys
from fractions import Fraction
from itertools import combinations, permutations

N = 5
EDGES = [(i, j) for i in range(N) for j in range(i + 1, N)]  # the 10 pairs
assert len(EDGES) == 10
EIDX = {e: k for k, e in enumerate(EDGES)}

LINE_RE = re.compile(
    r"distinct 5-cycles in K5: (0|[1-9][0-9]*) "
    r"max C5 count over triangle-free graphs on 5 vertices: (0|[1-9][0-9]*)"
)

RESULTS = []


def report(name, ok, detail):
    ok = bool(ok)
    RESULTS.append((name, ok))
    print("%s %s: %s" % ("PASS" if ok else "FAIL", name, detail))
    return ok


# ---------------------------------------------------------------- helpers

def emask(u, v):
    if u > v:
        u, v = v, u
    return 1 << EIDX[(u, v)]


def adjacent(g, u, v):
    return u != v and (g & emask(u, v)) != 0


def nbr_masks(g):
    nb = [0] * N
    for k, (i, j) in enumerate(EDGES):
        if (g >> k) & 1:
            nb[i] |= 1 << j
            nb[j] |= 1 << i
    return nb


def popcount(x):
    c = 0
    while x:
        x &= x - 1
        c += 1
    return c


def factorial(n):
    r = 1
    for k in range(2, n + 1):
        r *= k
    return r


def matmul(a, b):
    n = len(a)
    return [[sum(a[i][k] * b[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


# ------------------------------------------------------- 5-cycles of K5

def k5_cycles_by_sequences():
    """Canonical Hamiltonian sequences 0,a,b,c,d with a < d (fixes rotation and reflection)."""
    out = []
    for p in permutations(range(1, N)):
        if p[0] < p[-1]:
            seq = (0,) + p
            m = 0
            for k in range(N):
                m |= emask(seq[k], seq[(k + 1) % N])
            out.append(m)
    return out


def k5_cycles_by_edge_subsets():
    """All 5-edge subsets of K5 that are 2-regular and connected."""
    out = []
    for combo in combinations(range(len(EDGES)), N):
        m = 0
        for k in combo:
            m |= 1 << k
        nb = nbr_masks(m)
        if any(popcount(nb[v]) != 2 for v in range(N)):
            continue
        seen, stack = 1, [0]
        while stack:
            v = stack.pop()
            new = nb[v] & ~seen
            seen |= new
            for w in range(N):
                if (new >> w) & 1:
                    stack.append(w)
        if seen == (1 << N) - 1:
            out.append(m)
    return out


# ------------------------------------------------- per-graph quantities

def triangle_free_triples(g):
    for a, b, c in combinations(range(N), 3):
        if adjacent(g, a, b) and adjacent(g, b, c) and adjacent(g, a, c):
            return False
    return True


def triangle_free_common_nbrs(g):
    nb = nbr_masks(g)
    for k, (i, j) in enumerate(EDGES):
        if (g >> k) & 1 and (nb[i] & nb[j]) != 0:
            return False
    return True


def c5_by_subset(g, cycles):
    return sum(1 for c in cycles if (g & c) == c)


def c5_by_dfs(g):
    """Directed Hamiltonian cycles through vertex 0, counted from start 0; each undirected cycle twice."""
    nb = nbr_masks(g)
    full = (1 << N) - 1
    count = 0
    stack = [(0, 1)]
    while stack:
        v, used = stack.pop()
        if used == full:
            if (nb[v] >> 0) & 1:
                count += 1
            continue
        for w in range(N):
            if (nb[v] >> w) & 1 and not (used >> w) & 1:
                stack.append((w, used | (1 << w)))
    return count  # caller halves it, after checking it is even


def c5_embeddings(g):
    """Injective maps C5 -> g (vertex sequences, all starts and both directions)."""
    return sum(
        1 for p in permutations(range(N))
        if all(adjacent(g, p[k], p[(k + 1) % N]) for k in range(N))
    )


def c5_by_trace_formula(g):
    """Harary-Manvel: c5 = (tr A^5 - 5 tr A^3 - 5 sum_i (d_i - 2) (A^3)_ii) / 10, as an exact Fraction."""
    a = [[1 if adjacent(g, i, j) else 0 for j in range(N)] for i in range(N)]
    a2 = matmul(a, a)
    a3 = matmul(a2, a)
    a5 = matmul(a3, a2)
    tr3 = sum(a3[i][i] for i in range(N))
    tr5 = sum(a5[i][i] for i in range(N))
    deg = [sum(a[i]) for i in range(N)]
    corr = sum((deg[i] - 2) * a3[i][i] for i in range(N))
    return Fraction(tr5 - 5 * tr3 - 5 * corr, 10)


def triangle_free_count_by_recursion(n_max):
    """T(n) = sum over triangle-free H on n-1 vertices of #independent sets of H (new vertex's neighbourhood)."""
    counts = {}
    graphs = [tuple()]  # each graph is a tuple of neighbour bitmasks; start with 0 vertices
    for n in range(1, n_max + 1):
        new_graphs = []
        for nb in graphs:
            m = len(nb)
            for s in range(1 << m):
                # s must be independent in H
                ok = all(not ((s >> u) & 1 and (nb[u] & s)) for u in range(m))
                if not ok:
                    continue
                nb2 = list(nb)
                for u in range(m):
                    if (s >> u) & 1:
                        nb2[u] |= 1 << m
                nb2.append(s)
                new_graphs.append(tuple(nb2))
        graphs = new_graphs
        counts[n] = len(graphs)
    return counts


# ------------------------------------------------ the mathematical facts

def compute_facts():
    seq = k5_cycles_by_sequences()
    sub = k5_cycles_by_edge_subsets()
    cycles = sorted(set(seq))
    f = {
        "seq_count": len(seq),
        "seq_distinct": len(set(seq)),
        "sub_count": len(sub),
        "same_cycle_set": set(seq) == set(sub),
        "cycles": cycles,
        "k5_cycles": len(cycles),
        "graphs_enumerated": 0,
        "graphs_distinct": 0,
        "tf_disagree": 0,
        "c5_disagree": [],
        "tf_count": 0,
        "max_tf": None,
        "max_any": None,
        "argmax_any": None,
        "maximisers_tf": [],
        "tf_noninduced": 0,
        "emb_max_tf": None,
    }
    seen = set()
    for g in range(1 << len(EDGES)):
        f["graphs_enumerated"] += 1
        seen.add(g)
        tf1 = triangle_free_triples(g)
        tf2 = triangle_free_common_nbrs(g)
        if tf1 != tf2:
            f["tf_disagree"] += 1
        c_sub = c5_by_subset(g, cycles)
        d = c5_by_dfs(g)
        emb = c5_embeddings(g)
        tr = c5_by_trace_formula(g)
        agree = (
            d % 2 == 0 and d // 2 == c_sub
            and emb % 10 == 0 and emb // 10 == c_sub
            and tr.denominator == 1 and tr.numerator == c_sub
        )
        if not agree:
            f["c5_disagree"].append(g)
        if f["max_any"] is None or c_sub > f["max_any"]:
            f["max_any"], f["argmax_any"] = c_sub, g
        if tf1 and tf2:
            f["tf_count"] += 1
            if f["max_tf"] is None or c_sub > f["max_tf"]:
                f["max_tf"] = c_sub
                f["maximisers_tf"] = [g]
            elif c_sub == f["max_tf"]:
                f["maximisers_tf"].append(g)
            # on 5 vertices an induced C5 means g is exactly a 5-cycle
            induced = 1 if g in set(cycles) else 0
            if induced != c_sub:
                f["tf_noninduced"] += 1
            if f["emb_max_tf"] is None or emb > f["emb_max_tf"]:
                f["emb_max_tf"] = emb
    f["graphs_distinct"] = len(seen)
    f["tf_rec"] = triangle_free_count_by_recursion(N)
    return f


# ----------------------------------------------------- data validation

def parse(text):
    """(k5_cycles, max_tf) if text is exactly one line in the stated format, else None."""
    if text.endswith("\n"):
        text = text[:-1]
    if "\n" in text or "\r" in text:
        return None
    m = LINE_RE.fullmatch(text)
    if m is None:
        return None
    return int(m.group(1)), int(m.group(2))


def data_checks(text, f):
    """List of (name, ok, detail) comparing the data text with the recomputed facts."""
    out = []
    p = parse(text)
    out.append(("D1 parse", p is not None,
                "one line, two labelled canonical integers" if p else "does not match the stated format"))
    k5_d, mx_d = p if p else (None, None)
    out.append(("D2 K5 cycle count matches data", p is not None and k5_d == f["k5_cycles"],
                "recomputed %d, data %s" % (f["k5_cycles"], k5_d)))
    out.append(("D3 triangle-free max matches data", p is not None and mx_d == f["max_tf"],
                "recomputed %s, data %s" % (f["max_tf"], mx_d)))
    n = 1
    out.append(("D4 data max within n^5 at n=1", p is not None and mx_d <= n ** 5,
                "data %s <= %d" % (mx_d, n ** 5)))
    return out


def accepts(text, f):
    return all(ok for (_, ok, _) in data_checks(text, f))


def corruptions(text):
    body = text[:-1] if text.endswith("\n") else text
    cs = []
    # every single-digit substitution anywhere in the line
    for i, ch in enumerate(text):
        if ch.isdigit():
            for d in "0123456789":
                if d != ch:
                    cs.append(("digit@%d %s->%s" % (i, ch, d), text[:i] + d + text[i + 1:]))
    m = LINE_RE.fullmatch(body)
    if m:
        a, b = m.group(1), m.group(2)
        pre1 = body[:m.start(1)]
        mid = body[m.end(1):m.start(2)]
        cs += [
            ("swap values", pre1 + b + mid + a + "\n"),
            ("labelled-embedding max 10", pre1 + a + mid + "10\n"),
            ("leading zero", pre1 + "0" + a + mid + b + "\n"),
            ("plus sign", pre1 + a + mid + "+" + b + "\n"),
            ("missing second field", pre1 + a + "\n"),
        ]
    cs += [
        ("empty", ""),
        ("extra line", body + "\nmax C5 count: 1\n"),
        ("duplicated line", body + "\n" + body + "\n"),
        ("CRLF", body + "\r\n"),
        ("label K5->K6", text.replace("K5", "K6", 1)),
        ("label triangle-free removed", text.replace("triangle-free ", "", 1)),
        ("trailing space", body + " \n"),
    ]
    return [(name, c) for (name, c) in cs if c != text]


# -------------------------------------------------------------- main

def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py <data>")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        sys.exit(1)
    try:
        with open(sys.argv[1], "rb") as fh:
            text = fh.read().decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print("FAIL read: %s" % exc)
        print(json.dumps({"ok": False, "checked": "could not read data"}))
        sys.exit(1)

    f = compute_facts()

    for name, ok, detail in data_checks(text, f):
        report(name, ok, detail)

    report("C2 K5 has 12 distinct 5-cycles, two ways",
           f["seq_count"] == f["seq_distinct"] == f["sub_count"] == f["k5_cycles"] == factorial(N - 1) // 2 == 12
           and f["same_cycle_set"],
           "canonical sequences %d (distinct %d), 2-regular connected 5-edge sets %d, same set %s, 4!/2 = %d"
           % (f["seq_count"], f["seq_distinct"], f["sub_count"], f["same_cycle_set"], factorial(N - 1) // 2))
    report("C3 all 2^10 labelled graphs enumerated once",
           f["graphs_enumerated"] == f["graphs_distinct"] == 2 ** 10 == 1 << len(EDGES),
           "%d enumerated, %d distinct" % (f["graphs_enumerated"], f["graphs_distinct"]))
    report("C4 triangle-freeness two ways agree",
           f["tf_disagree"] == 0,
           "triples vs common-neighbour test: %d disagreements over 1024 graphs" % f["tf_disagree"])
    report("C5 C5 subgraph count four ways agree on all 1024 graphs",
           not f["c5_disagree"],
           "subset / DFS/2 / embeddings/10 / Harary-Manvel trace formula: %d disagreements"
           % len(f["c5_disagree"]))
    report("C6 max C5 over triangle-free graphs",
           f["max_tf"] == 1,
           "max = %s over %d triangle-free graphs" % (f["max_tf"], f["tf_count"]))
    n = 1
    maxset = set(f["maximisers_tf"])
    report("C7 bound n^5 at n=1 holds and is sharp; maximisers are the 12 labelled C5s",
           f["max_tf"] is not None and f["max_tf"] <= n ** 5 and f["max_tf"] == n ** 5
           and maxset == set(f["cycles"]) and len(f["maximisers_tf"]) == 12
           and f["tf_noninduced"] == 0,
           "max %s <= %d; %d maximisers, equal to the 12 cycle graphs: %s; non-induced copies in triangle-free graphs: %d"
           % (f["max_tf"], n ** 5, len(f["maximisers_tf"]), maxset == set(f["cycles"]), f["tf_noninduced"]))
    report("C8 triangle-free labelled graph count is 388 (A006785), two ways",
           f["tf_count"] == f["tf_rec"][5] == 388
           and [f["tf_rec"][k] for k in range(1, 6)] == [1, 2, 7, 41, 388],
           "brute force %d, recursion T(1..5) = %s" % (f["tf_count"], [f["tf_rec"][k] for k in range(1, 6)]))
    report("C9 triangle-freeness is load-bearing",
           f["max_any"] == 12 and f["argmax_any"] == (1 << len(EDGES)) - 1 and f["max_any"] != f["max_tf"],
           "without it the max is %s (graph mask %s = K5); labelled-embedding max over triangle-free graphs is %s"
           % (f["max_any"], f["argmax_any"], f["emb_max_tf"]))

    cs = corruptions(text)
    rejected = [name for (name, c) in cs if not accepts(c, f)]
    not_rejected = [name for (name, c) in cs if accepts(c, f)]
    report("C10 negative controls",
           accepts(text, f) and len(cs) > 0 and not not_rejected,
           "original accepted %s; %d/%d corrupted copies rejected%s"
           % (accepts(text, f), len(rejected), len(cs),
              "" if not not_rejected else "; ACCEPTED: " + ", ".join(not_rejected[:5])))

    ok = all(o for (_, o) in RESULTS)
    if ok:
        print("VERIFIED")
        checked = (
            "n=1 case only: data line parsed strictly; K5 has exactly 12 distinct 5-cycles (two methods); "
            "over all 1024 labelled graphs on 5 vertices (388 triangle-free, two methods) the max number of "
            "C5 subgraphs in a triangle-free graph is exactly 1 = 1^5, attained only by the 12 labelled C5s "
            "(C5 counts cross-checked four ways incl. Harary-Manvel trace formula); without triangle-freeness "
            "the max is 12; %d corrupted data copies rejected" % len(cs)
        )
    else:
        checked = "FAILED: " + ", ".join(nm for (nm, o) in RESULTS if not o)
    print(json.dumps({"ok": ok, "checked": checked}))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
