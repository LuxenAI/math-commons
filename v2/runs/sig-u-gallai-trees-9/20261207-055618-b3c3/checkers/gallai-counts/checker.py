#!/usr/bin/env python3
"""Independent checker for certificate gallai-counts (problem sig-u-gallai-trees-9).

Usage: python3 -I checker.py data.json

Claim checked (strongest precise reading of the data format): for n = 1..9 the number of
connected graphs on {1..n} that are not degree-choosable equals connected_counts_c[n];
in particular the answer to (b) is answer_n9 = c_9.  The supporting block counts, rooted
counts, EGF relation and brute-force field must all be exactly right.  See VERIFIER.md.

Exact arithmetic only (int, fractions.Fraction).  Standard library only.
"""
import sys
import json
from fractions import Fraction
from itertools import combinations, permutations

NMAX = 9
BRUTE_GALLAI_MAX = 7     # exhaustive enumeration of all labelled graphs
BRUTE_CHOOSE_MAX = 4     # exhaustive degree-choosability from the definition
WITNESS_MAX = 7          # explicit bad list assignment for every Gallai tree

RESULTS = []


def record(name, ok, detail):
    RESULTS.append(bool(ok))
    print("[%s] %s: %s" % ("PASS" if ok else "FAIL", name, detail))


# --------------------------------------------------------------------------- data loading

def _reject_float(s):
    raise ValueError("non-integer number in data: %r" % s)


def load_data(path):
    with open(path, "r", encoding="utf-8") as fh:
        return json.load(fh, parse_float=_reject_float, parse_constant=_reject_float)


def int_map(obj, keys):
    """Return {int(k): v} if obj is a dict with exactly the given keys and int (non-bool) values."""
    if not isinstance(obj, dict):
        return None
    want = set(str(k) for k in keys)
    if set(obj.keys()) != want:
        return None
    out = {}
    for k, v in obj.items():
        if isinstance(v, bool) or not isinstance(v, int):
            return None
        out[int(k)] = v
    return out


# --------------------------------------------------------------------------- graph basics

def popcount(x):
    return bin(x).count("1")


def edge_pairs(n):
    return [(i, j) for i in range(n) for j in range(i + 1, n)]


def is_connected(n, adj):
    if n == 0:
        return False
    full = (1 << n) - 1
    seen = 1
    frontier = 1
    while frontier:
        nxt = 0
        f = frontier
        while f:
            b = f & -f
            f ^= b
            nxt |= adj[b.bit_length() - 1]
        frontier = nxt & ~seen
        seen |= frontier
    return seen == full


def blocks_of(n, adj):
    """Blocks (biconnected components, bridges included) of a connected graph via Tarjan.
    Returns a list of edge lists.  An isolated vertex (n == 1) has no blocks."""
    disc = [-1] * n
    low = [0] * n
    counter = [0]
    estack = []
    out = []

    def dfs(u, parent):
        disc[u] = low[u] = counter[0]
        counter[0] += 1
        nb = adj[u]
        while nb:
            b = nb & -nb
            nb ^= b
            v = b.bit_length() - 1
            if disc[v] == -1:
                estack.append((u, v))
                dfs(v, u)
                if low[v] < low[u]:
                    low[u] = low[v]
                if low[v] >= disc[u]:
                    blk = []
                    while True:
                        e = estack.pop()
                        blk.append(e)
                        if e == (u, v):
                            break
                    out.append(blk)
            elif v != parent and disc[v] < disc[u]:
                estack.append((u, v))
                if disc[v] < low[u]:
                    low[u] = disc[v]

    dfs(0, -1)
    return out


def block_kind(blk):
    """Return ('complete', k) or ('oddcycle', k) or None for a block given as an edge list."""
    deg = {}
    for a, c in blk:
        deg[a] = deg.get(a, 0) + 1
        deg[c] = deg.get(c, 0) + 1
    k = len(deg)
    e = len(blk)
    if e == k * (k - 1) // 2:
        return ("complete", k)
    # A block is connected; connected + every degree 2 means it is one cycle of length k.
    if k >= 3 and k % 2 == 1 and e == k and all(d == 2 for d in deg.values()):
        return ("oddcycle", k)
    return None


def is_gallai_tree(n, adj):
    """Connected graph whose every block is complete or an odd cycle."""
    if not is_connected(n, adj):
        return False
    if n == 1:
        return True
    return all(block_kind(b) is not None for b in blocks_of(n, adj))


def adj_from_mask(n, pairs, mask):
    adj = [0] * n
    i = 0
    while mask:
        if mask & 1:
            a, c = pairs[i]
            adj[a] |= 1 << c
            adj[c] |= 1 << a
        mask >>= 1
        i += 1
    return adj


# --------------------------------------------------------------------------- check 2: b_n

def block_counts_first_principles():
    """b_n = #distinct edge sets on [n] that are K_n, or (n odd >= 3) a Hamiltonian cycle."""
    b = {}
    for n in range(2, NMAX + 1):
        sets = set()
        sets.add(frozenset(edge_pairs(n)))
        if n >= 3 and n % 2 == 1:
            for perm in permutations(range(1, n)):
                cyc = (0,) + perm
                es = frozenset(tuple(sorted((cyc[i], cyc[(i + 1) % n]))) for i in range(n))
                assert len(es) == n
                sets.add(es)
        b[n] = len(sets)
    return b


# --------------------------------------------------------------------------- check 3: brute force

def brute_force_gallai(nmax):
    """For each n <= nmax: (count of labelled Gallai trees, count of single-block allowed graphs,
    set of Gallai-tree edge masks for small n)."""
    counts, single, masks = {}, {}, {}
    for n in range(1, nmax + 1):
        pairs = edge_pairs(n)
        m = len(pairs)
        lo_bits = m // 2
        hi_bits = m - lo_bits
        lo_tab = [adj_from_mask(n, pairs[:lo_bits], x) for x in range(1 << lo_bits)]
        hi_tab = [adj_from_mask(n, pairs[lo_bits:], x) for x in range(1 << hi_bits)]
        lo_mask = (1 << lo_bits) - 1
        cnt = 0
        sgl = 0
        keep = n <= max(BRUTE_CHOOSE_MAX, WITNESS_MAX)
        gm = set()
        for mask in range(1 << m):
            la = lo_tab[mask & lo_mask]
            ha = hi_tab[mask >> lo_bits]
            adj = [x | y for x, y in zip(la, ha)]
            if not is_connected(n, adj):
                continue
            if n == 1:
                cnt += 1
                if keep:
                    gm.add(mask)
                continue
            bl = blocks_of(n, adj)
            good = True
            for blk in bl:
                if block_kind(blk) is None:
                    good = False
                    break
            if good:
                cnt += 1
                if keep:
                    gm.add(mask)
                if len(bl) == 1:
                    sgl += 1
        counts[n] = cnt
        single[n] = sgl
        if keep:
            masks[n] = gm
    return counts, single, masks


# --------------------------------------------------------------------------- colouring helpers

def has_colouring(n, nbrs, lists):
    """Exhaustive backtracking: is there c with c(v) in lists[v] and c(u) != c(v) on edges?"""
    order = sorted(range(n), key=lambda v: len(lists[v]))
    pos = {v: i for i, v in enumerate(order)}
    earlier = [[u for u in nbrs[v] if pos[u] < pos[v]] for v in order]
    col = {}

    def bt(i):
        if i == n:
            return True
        v = order[i]
        for c in lists[v]:
            ok = True
            for u in earlier[i]:
                if col[u] == c:
                    ok = False
                    break
            if ok:
                col[v] = c
                if bt(i + 1):
                    return True
                del col[v]
        return False

    return bt(0)


def nbr_lists(n, adj):
    return [[u for u in range(n) if adj[v] >> u & 1] for v in range(n)]


# --------------------------------------------------------------------------- check 4: definition

def degree_choosable(n, adj):
    """Directly from the definition.  Shrinking lists only makes colouring harder, so it suffices
    to take |L(v)| = deg(v); colourability is invariant under injective renaming of colours, so it
    suffices to enumerate assignments in canonical form (colours 1..m used so far; each new list
    = some old colours plus the next fresh colours in increasing order)."""
    nbrs = nbr_lists(n, adj)
    deg = [len(nbrs[v]) for v in range(n)]

    def rec(i, m, lists):
        if i == n:
            return has_colouring(n, nbrs, lists)
        d = deg[i]
        for a in range(min(d, m), -1, -1):
            fresh = tuple(range(m + 1, m + 1 + d - a))
            for old in combinations(range(1, m + 1), a):
                if not rec(i + 1, m + d - a, lists + [old + fresh]):
                    return False
        return True

    return rec(0, 0, [])


def choosability_brute(nmax, gallai_masks):
    """For n <= nmax: compare the set of connected non-degree-choosable graphs to Gallai trees."""
    res = {}
    for n in range(1, nmax + 1):
        pairs = edge_pairs(n)
        nondc = set()
        for mask in range(1 << len(pairs)):
            adj = adj_from_mask(n, pairs, mask)
            if not is_connected(n, adj):
                continue
            if not degree_choosable(n, adj):
                nondc.add(mask)
        res[n] = (len(nondc), nondc == gallai_masks[n])
    return res


# --------------------------------------------------------------------------- check 5: witnesses

def gallai_witness_ok(n, adj):
    """Block-palette list assignment: |L(v)| = deg(v) and no L-colouring exists."""
    nbrs = nbr_lists(n, adj)
    if n == 1:
        return not has_colouring(1, nbrs, [()])
    lists = [[] for _ in range(n)]
    nxt = 1
    for blk in blocks_of(n, adj):
        kind, k = block_kind(blk)
        r = k - 1 if kind == "complete" else 2
        pal = list(range(nxt, nxt + r))
        nxt += r
        verts = set()
        for a, c in blk:
            verts.add(a)
            verts.add(c)
        for v in verts:
            lists[v].extend(pal)
    for v in range(n):
        if len(lists[v]) != len(nbrs[v]) or len(set(lists[v])) != len(lists[v]):
            return False
    return not has_colouring(n, nbrs, [tuple(x) for x in lists])


def witness_check(nmax, gallai_masks):
    out = {}
    for n in range(1, nmax + 1):
        pairs = edge_pairs(n)
        good = 0
        for mask in gallai_masks[n]:
            if gallai_witness_ok(n, adj_from_mask(n, pairs, mask)):
                good += 1
        out[n] = (good, len(gallai_masks[n]))
    return out


# --------------------------------------------------------------------------- check 6: recursion

def binom(a, b):
    if b < 0 or b > a:
        return 0
    num = 1
    den = 1
    for i in range(b):
        num *= a - i
        den *= i + 1
    return num // den


def recursion_counts(b, nmax):
    """c[n] = # connected graphs on an n-set with all blocks from the class counted by b.
    Root v.  The blocks at v split the other vertices into branches; a branch on m vertices is
    one block at v (k vertices, k-1 of them in the branch) plus, at each of those k-1 vertices u,
    a connected class graph containing u hanging off u."""
    c = {1: 1}
    P = {}

    def W(j, r):  # attach r labelled vertices to j labelled anchors
        table = [[0] * (r + 1) for _ in range(j + 1)]
        table[0][0] = 1
        for jj in range(1, j + 1):
            for rr in range(r + 1):
                s_tot = 0
                for s in range(rr + 1):
                    s_tot += binom(rr, s) * c[s + 1] * table[jj - 1][rr - s]
                table[jj][rr] = s_tot
        return table[j][r]

    for n in range(2, nmax + 1):
        mnew = n - 1
        tot = 0
        for k in range(2, mnew + 2):
            tot += b.get(k, 0) * binom(mnew, k - 1) * W(k - 1, mnew - (k - 1))
        P[mnew] = tot
        F = [1] + [0] * (n - 1)  # F[t]: set partitions of a t-set into branches
        for t in range(1, n):
            F[t] = sum(binom(t - 1, s - 1) * P[s] * F[t - s] for s in range(1, t + 1))
        c[n] = F[n - 1]
    return c


# --------------------------------------------------------------------------- check 7: EGF

def ser_mul(a, b):
    out = [Fraction(0)] * (NMAX + 1)
    for i, ai in enumerate(a):
        if ai:
            for j in range(NMAX + 1 - i):
                if b[j]:
                    out[i + j] += ai * b[j]
    return out


def ser_exp(s):
    assert s[0] == 0
    res = [Fraction(0)] * (NMAX + 1)
    res[0] = Fraction(1)
    term = list(res)
    for j in range(1, NMAX + 1):
        term = [x / j for x in ser_mul(term, s)]
        res = [x + y for x, y in zip(res, term)]
    return res


def factorial(n):
    f = 1
    for i in range(2, n + 1):
        f *= i
    return f


def egf_rhs(bmap, R):
    """x * exp(Bp(R)) truncated mod x^(NMAX+1), Bp(y) = sum_{n>=2} b_n y^(n-1)/(n-1)!."""
    bp = [Fraction(0)] * (NMAX + 1)
    power = [Fraction(0)] * (NMAX + 1)
    power[0] = Fraction(1)
    for n in range(2, NMAX + 1):
        power = ser_mul(power, R)  # R^(n-1)
        coef = Fraction(bmap[n], factorial(n - 1))
        bp = [x + coef * y for x, y in zip(bp, power)]
    e = ser_exp(bp)
    return [Fraction(0)] + e[:NMAX]


# --------------------------------------------------------------------------- validation

def validate(data, ind, emit):
    """Compare data against independently computed results.  emit(name, ok, detail)."""
    ok_all = True

    def chk(name, ok, detail):
        nonlocal ok_all
        ok_all = ok_all and bool(ok)
        emit(name, ok, detail)

    b = int_map(data.get("block_counts_b"), range(2, NMAX + 1))
    r = int_map(data.get("rooted_counts_r"), range(1, NMAX + 1))
    c = int_map(data.get("connected_counts_c"), range(1, NMAX + 1))
    bf = int_map(data.get("bruteforce_c_n_le_8"), range(1, 9))
    ans = data.get("answer_n9")
    fmt = (b is not None and r is not None and c is not None and bf is not None
           and isinstance(ans, int) and not isinstance(ans, bool))
    chk("format", fmt, "integer maps b[2..9], r[1..9], c[1..9], bruteforce[1..8], integer answer_n9")
    if not fmt:
        return False

    chk("b_n first principles", b == ind["b"],
        "K_n or odd Hamiltonian cycle edge sets on [n], n=2..9: %s" % [ind["b"][n] for n in range(2, NMAX + 1)])

    bc, bs = ind["brute_counts"], ind["brute_single"]
    chk("brute-force Gallai count n<=%d" % BRUTE_GALLAI_MAX,
        all(c[n] == bc[n] for n in bc),
        "all 2^C(n,2) labelled graphs, Tarjan blocks: %s" % [bc[n] for n in sorted(bc)])
    chk("brute-force single-block count = b_n, n<=%d" % BRUTE_GALLAI_MAX,
        all(b[n] == bs[n] for n in bs if n >= 2),
        "single-block allowed graphs: %s" % [bs[n] for n in sorted(bs) if n >= 2])

    ch = ind["choose"]
    chk("degree-choosability from definition n<=%d" % BRUTE_CHOOSE_MAX,
        all(same and cnt == c[n] for n, (cnt, same) in ch.items()),
        "connected non-degree-choosable counts %s; set equals Gallai trees graph-by-graph: %s"
        % ([ch[n][0] for n in sorted(ch)], all(s for _, s in ch.values())))

    wt = ind["witness"]
    chk("Gallai tree => not degree-choosable n<=%d" % WITNESS_MAX,
        all(g == t and t == c[n] for n, (g, t) in wt.items()),
        "explicit bad block-palette lists verified uncolourable: %s"
        % ["%d/%d" % wt[n] for n in sorted(wt)])

    rc = ind["rec"]
    chk("independent recursion c_n n<=9", all(c[n] == rc[n] for n in range(1, NMAX + 1)),
        "root-branch recurrence with own b_n: %s" % [rc[n] for n in range(1, NMAX + 1)])
    chk("answer_n9 = c_9 = recursion", ans == c[NMAX] == rc[NMAX],
        "answer_n9=%d, c_9=%d, recomputed=%d" % (ans, c[NMAX], rc[NMAX]))

    chk("r_n = n*c_n", all(r[n] == n * c[n] for n in range(1, NMAX + 1)), "n=1..9")
    R = [Fraction(0)] + [Fraction(r[n], factorial(n)) for n in range(1, NMAX + 1)]
    rhs = egf_rhs(b, R)
    chk("EGF relation R = x exp(Bp(R)) mod x^10", rhs == R,
        "exact Fraction series with data b_n and data r_n")

    chk("bruteforce_c_n_le_8 = c_n", all(bf[n] == c[n] for n in range(1, 9)), "n=1..8")
    return ok_all


def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py data.json")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        return 1
    try:
        data = load_data(sys.argv[1])
        if not isinstance(data, dict):
            raise ValueError("top level is not an object")
    except Exception as exc:  # malformed data is a failure, not a crash
        record("load", False, str(exc))
        print("NOT VERIFIED")
        print(json.dumps({"ok": False, "checked": "data could not be parsed"}))
        return 1

    ind = {}
    ind["b"] = block_counts_first_principles()
    ind["brute_counts"], ind["brute_single"], masks = brute_force_gallai(BRUTE_GALLAI_MAX)
    ind["choose"] = choosability_brute(BRUTE_CHOOSE_MAX, masks)
    ind["witness"] = witness_check(WITNESS_MAX, masks)
    ind["rec"] = recursion_counts(ind["b"], NMAX)

    validate(data, ind, record)

    # Negative controls: corrupted copies must be rejected.
    def corrupt(path, delta):
        d = json.loads(json.dumps(data))
        if len(path) == 1:
            d[path[0]] = d[path[0]] + delta
        else:
            d[path[0]][path[1]] = d[path[0]][path[1]] + delta
        return d

    controls = [
        ("answer_n9 + 1", corrupt(("answer_n9",), 1)),
        ("c_9 - 1", corrupt(("connected_counts_c", "9"), -1)),
        ("b_5 - 1", corrupt(("block_counts_b", "5"), -1)),
        ("r_7 + 7", corrupt(("rooted_counts_r", "7"), 7)),
        ("bruteforce[8] + 1", corrupt(("bruteforce_c_n_le_8", "8"), 1)),
    ]
    both = json.loads(json.dumps(data))
    both["answer_n9"] += 1
    both["connected_counts_c"]["9"] += 1
    both["rooted_counts_r"]["9"] += 9
    controls.append(("answer, c_9, r_9 consistently shifted", both))
    for name, bad in controls:
        rejected = not validate(bad, ind, lambda *a: None)
        record("negative control: %s" % name, rejected, "corrupted copy rejected" if rejected else "corrupted copy ACCEPTED")

    ok = all(RESULTS)
    checked = ("connected not-degree-choosable labelled graphs on [9] = %s; c_n (n<=9), b_n, r_n, EGF relation, "
               "brute force n<=%d, definition-level choosability n<=%d, witnesses n<=%d, independent recursion, "
               "negative controls" % (data.get("answer_n9"), BRUTE_GALLAI_MAX, BRUTE_CHOOSE_MAX, WITNESS_MAX))
    print("VERIFIED" if ok else "NOT VERIFIED")
    print(json.dumps({"ok": ok, "checked": checked}))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
