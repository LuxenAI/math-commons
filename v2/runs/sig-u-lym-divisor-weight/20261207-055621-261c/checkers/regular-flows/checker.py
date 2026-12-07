#!/usr/bin/env python3
"""Independent checker for certificate "regular-flows" (sig-u-lym-divisor-weight).

Run: python3 -I checker.py data.json

Exact arithmetic only (int, fractions.Fraction). Standard library only; no math module.
One printed line per check; "VERIFIED" then a final JSON line {"ok": ..., "checked": ...}.
See VERIFIER.md for the checklist this implements.
"""
import copy
import json
import sys
from fractions import Fraction

N_STATEMENT = 349272000
PRIMES_STATEMENT = [2, 3, 5, 7, 11]
EXPONENTS_STATEMENT = [6, 4, 3, 2, 1]
RMAX = sum(EXPONENTS_STATEMENT)  # 16


def is_int(v):
    return type(v) is int  # rejects bool and float


def is_prime(p):
    if not is_int(p) or p < 2:
        return False
    i = 2
    while i * i <= p:
        if p % i == 0:
            return False
        i += 1
    return True


def omega_trial(n):
    """Omega(n) by trial division, independent of the exponent model."""
    c = 0
    p = 2
    while p * p <= n:
        while n % p == 0:
            n //= p
            c += 1
        p += 1
    if n > 1:
        c += 1
    return c


def box_vectors(ex):
    vecs = [()]
    for a in ex:
        vecs = [v + (e,) for v in vecs for e in range(a + 1)]
    return vecs


def vec_value(v, primes):
    r = 1
    for p, e in zip(primes, v):
        r *= p ** e
    return r


VECS = box_vectors(EXPONENTS_STATEMENT)
BY_RANK = [[] for _ in range(RMAX + 1)]
for _v in VECS:
    BY_RANK[sum(_v)].append(_v)
RANK_SIZES = [len(b) for b in BY_RANK]


# ---------------------------------------------------------------------------
# 1. Model check (independent of the data)
# ---------------------------------------------------------------------------
def check_model():
    msgs = []
    ok = all(is_prime(p) for p in PRIMES_STATEMENT)
    prod = vec_value(EXPONENTS_STATEMENT, PRIMES_STATEMENT)
    ok = ok and prod == N_STATEMENT
    # all divisors of N by trial division
    divs = []
    i = 1
    while i * i <= N_STATEMENT:
        if N_STATEMENT % i == 0:
            divs.append(i)
            if i * i != N_STATEMENT:
                divs.append(N_STATEMENT // i)
        i += 1
    divs.sort()
    vals = sorted(vec_value(v, PRIMES_STATEMENT) for v in VECS)
    ok = ok and divs == vals and len(divs) == 840
    # Omega via independent factorisation equals coordinate sum
    om_ok = all(omega_trial(vec_value(v, PRIMES_STATEMENT)) == sum(v) for v in VECS)
    ok = ok and om_ok
    # rank sizes from the enumeration of divisors
    cnt = [0] * (RMAX + 1)
    for d in divs:
        cnt[omega_trial(d)] += 1
    ok = ok and cnt == RANK_SIZES
    # divisibility <=> componentwise <= ; cover (b/a prime) <=> unit-vector difference
    val = {v: vec_value(v, PRIMES_STATEMENT) for v in VECS}
    div_ok = True
    cover_ok = True
    ncover = 0
    for a in VECS:
        va = val[a]
        for b in VECS:
            vb = val[b]
            divides = vb % va == 0
            le = all(x <= y for x, y in zip(a, b))
            if divides != le:
                div_ok = False
            if divides and va != vb:
                q = vb // va
                is_cover = is_prime(q)  # a<c<b exists iff b/a has >=2 prime factors
                diff = [y - x for x, y in zip(a, b)]
                unit = sorted(diff) == [0, 0, 0, 0, 1]
                if is_cover != unit:
                    cover_ok = False
                if is_cover:
                    ncover += 1
    ok = ok and div_ok and cover_ok
    msgs.append(
        "N=%d=prod p^a with primes prime; %d divisors by trial division match exponent box; "
        "Omega=coord sum; a|b <=> componentwise <= (%s); cover <=> b/a prime <=> unit step (%s, %d covers); "
        "rank sizes %s" % (prod, len(divs), div_ok, cover_ok, ncover, RANK_SIZES)
    )
    return ok, msgs[0]


# ---------------------------------------------------------------------------
# 2-10. Data validation (used for the real data and for negative controls)
# ---------------------------------------------------------------------------
def validate(data):
    """Return list of (name, ok, detail). Never raises."""
    res = []

    def add(name, ok, detail):
        res.append((name, bool(ok), detail))
        return ok

    try:
        if not isinstance(data, dict):
            add("header", False, "data is not a JSON object")
            return res
        ex = data.get("exponents")
        pr = data.get("primes")
        hdr = (
            isinstance(ex, list)
            and isinstance(pr, list)
            and len(ex) == 5
            and len(pr) == 5
            and all(is_int(a) for a in ex)
            and all(is_int(p) for p in pr)
            and ex == EXPONENTS_STATEMENT
            and pr == PRIMES_STATEMENT
            and vec_value(ex, pr) == N_STATEMENT
        )
        if not add("header", hdr, "exponents=%r primes=%r (statement: %r %r, N=%d)"
                   % (ex, pr, EXPONENTS_STATEMENT, PRIMES_STATEMENT, N_STATEMENT)):
            return res

        rs = data.get("rank_sizes")
        rs_ok = isinstance(rs, list) and len(rs) == RMAX + 1 and all(is_int(x) for x in rs) and rs == RANK_SIZES
        if not add("rank_sizes", rs_ok, "data rank_sizes=%r, recomputed=%r" % (rs, RANK_SIZES)):
            return res
        Nk = RANK_SIZES  # use recomputed values

        levels = data.get("levels")
        lv_ok = isinstance(levels, list) and len(levels) == RMAX
        ks = []
        if lv_ok:
            for L in levels:
                if not isinstance(L, dict) or not is_int(L.get("k")) or not isinstance(L.get("edges"), list):
                    lv_ok = False
                    break
                ks.append(L["k"])
            lv_ok = lv_ok and sorted(ks) == list(range(RMAX))
        if not add("levels-structure", lv_ok, "%s level objects, k values %s (need exactly 0..15 once each)"
                   % (len(levels) if isinstance(levels, list) else "no", sorted(ks))):
            return res

        box = set(VECS)
        weights = {}  # (x, y) -> w
        bad = []
        dup = []
        nedges = 0
        for L in levels:
            k = L["k"]
            for e in L["edges"]:
                nedges += 1
                if not (isinstance(e, list) and len(e) == 3):
                    bad.append(("shape", e))
                    continue
                x, y, w = e
                if not (isinstance(x, list) and isinstance(y, list) and len(x) == 5 and len(y) == 5
                        and all(is_int(c) for c in x) and all(is_int(c) for c in y)):
                    bad.append(("vector", e))
                    continue
                tx, ty = tuple(x), tuple(y)
                if tx not in box or ty not in box:
                    bad.append(("outside box", e))
                    continue
                if sum(tx) != k:
                    bad.append(("rank(x)!=k", e))
                    continue
                diff = sorted(b - a for a, b in zip(tx, ty))
                if diff != [0, 0, 0, 0, 1]:
                    bad.append(("not a cover", e))
                    continue
                if not is_int(w) or w < 1:
                    bad.append(("weight not positive int", e))
                    continue
                if (tx, ty) in weights:
                    dup.append(e)
                    continue
                weights[(tx, ty)] = w
        if not add("edges-wellformed", not bad,
                   "%d edges; malformed: %d%s" % (nedges, len(bad), (" first=%r" % (bad[0],)) if bad else "")):
            return res
        if not add("edges-unique", not dup,
                   "%d distinct pairs; duplicates: %d%s" % (len(weights), len(dup), (" first=%r" % (dup[0],)) if dup else "")):
            return res

        out_sum = {v: 0 for v in VECS}
        in_sum = {v: 0 for v in VECS}
        for (x, y), w in weights.items():
            out_sum[x] += w
            in_sum[y] += w
        low_bad = [(v, out_sum[v], Nk[sum(v) + 1]) for v in VECS if sum(v) <= RMAX - 1 and out_sum[v] != Nk[sum(v) + 1]]
        up_bad = [(v, in_sum[v], Nk[sum(v) - 1]) for v in VECS if sum(v) >= 1 and in_sum[v] != Nk[sum(v) - 1]]
        add("lower-regular", not low_bad,
            "all %d divisors of rank 0..15 have out-weight N_{k+1}; failures: %d%s"
            % (sum(Nk[:RMAX]), len(low_bad), (" first=%r" % (low_bad[0],)) if low_bad else ""))
        add("upper-regular", not up_bad,
            "all %d divisors of rank 1..16 have in-weight N_k; failures: %d%s"
            % (sum(Nk[1:]), len(up_bad), (" first=%r" % (up_bad[0],)) if up_bad else ""))
        if low_bad or up_bad:
            return res

        # 9. Lubell-type chain measure, exact
        prob = {v: Fraction(0) for v in VECS}
        prob[(0, 0, 0, 0, 0)] = Fraction(1)
        trans_ok = True
        for k in range(RMAX):
            for x in BY_RANK[k]:
                tot = Fraction(0)
                for i in range(5):
                    y = list(x)
                    y[i] += 1
                    y = tuple(y)
                    w = weights.get((x, y), 0)
                    if w:
                        t = Fraction(w, Nk[k + 1])
                        tot += t
                        prob[y] += prob[x] * t
                if tot != 1:
                    trans_ok = False
        marg_ok = all(prob[v] == Fraction(1, Nk[sum(v)]) for v in VECS)
        rank_tot = all(sum(prob[v] for v in BY_RANK[k]) == 1 for k in range(RMAX + 1))
        if not add("chain-measure", trans_ok and marg_ok and rank_tot,
                   "random maximal chain (step prob w/N_{k+1}) hits every rank-k divisor with prob exactly 1/N_k: "
                   "transitions stochastic=%s, marginals=%s => LYM: sum_{d in S} 1/N_{Omega(d)} <= 1 for every antichain S"
                   % (trans_ok, marg_ok)):
            return res

        # 10. bound
        kN = [k * Nk[k] for k in range(RMAX + 1)]
        M = max(kN)
        arg = [k for k in range(RMAX + 1) if kN[k] == M]
        add("lym-bound", True,
            "W(S)=sum Omega(d)*N_{Omega(d)}*(1/N_{Omega(d)}) <= max_k k*N_k = %d (k*N_k=%r, argmax k=%r)" % (M, kN, arg))
    except Exception as exc:  # malformed data must be rejected, not crash
        add("exception", False, "validation raised %s: %s" % (type(exc).__name__, exc))
    return res


# ---------------------------------------------------------------------------
# 11. attainment, 12. independent max-flow cross-check
# ---------------------------------------------------------------------------
def check_attain(M, k):
    vals = [vec_value(v, PRIMES_STATEMENT) for v in BY_RANK[k]]
    anti = all(a == b or (b % a != 0 and a % b != 0) for a in vals for b in vals)
    W = sum(omega_trial(d) for d in vals)
    return anti and W == M, "rank-%d level: %d divisors, pairwise non-dividing=%s, W=%d (need %d)" % (k, len(vals), anti, W, M)


def max_weight_antichain_flow():
    """Weighted Dilworth: max weight antichain = sum w - maxflow in split bipartite network
    (s->out_x cap w(x); out_x->in_y cap INF for x<y strictly; in_y->t cap w(y)). Dinic, integers only."""
    n = len(VECS)
    idx = {v: i for i, v in enumerate(VECS)}
    wt = [sum(v) for v in VECS]
    S, T = 0, 1
    V = 2 + 2 * n
    to, cap, adj = [], [], [[] for _ in range(V)]

    def edge(u, v, c):
        adj[u].append(len(to)); to.append(v); cap.append(c)
        adj[v].append(len(to)); to.append(u); cap.append(0)

    INF = sum(wt) + 1
    for v in VECS:
        i = idx[v]
        if wt[i]:
            edge(S, 2 + i, wt[i])
            edge(2 + n + i, T, wt[i])
    for a in VECS:
        for b in VECS:
            if a != b and all(x <= y for x, y in zip(a, b)):
                edge(2 + idx[a], 2 + n + idx[b], INF)
    flow = 0
    while True:
        level = [-1] * V
        level[S] = 0
        q = [S]
        h = 0
        while h < len(q):
            u = q[h]; h += 1
            for e in adj[u]:
                if cap[e] > 0 and level[to[e]] < 0:
                    level[to[e]] = level[u] + 1
                    q.append(to[e])
        if level[T] < 0:
            break
        it = [0] * V
        while True:
            path = []
            u = S
            found = False
            while True:
                if u == T:
                    found = True
                    break
                adv = False
                while it[u] < len(adj[u]):
                    e = adj[u][it[u]]
                    if cap[e] > 0 and level[to[e]] == level[u] + 1:
                        path.append(e)
                        u = to[e]
                        adv = True
                        break
                    it[u] += 1
                if not adv:
                    if not path:
                        break
                    level[u] = -1
                    e = path.pop()
                    u = to[e ^ 1]
                    it[u] += 1
            if not found:
                break
            f = min(cap[e] for e in path)
            for e in path:
                cap[e] -= f
                cap[e ^ 1] += f
            flow += f
    return sum(wt) - flow, sum(wt), flow


# ---------------------------------------------------------------------------
# 13. negative controls
# ---------------------------------------------------------------------------
def corruptions(data):
    out = []

    def lvl(d, k):
        for L in d["levels"]:
            if L["k"] == k:
                return L
        raise KeyError(k)

    d = copy.deepcopy(data); lvl(d, 5)["edges"][0][2] += 1
    out.append(("weight+1", d))

    d = copy.deepcopy(data); lvl(d, 8)["edges"].pop()
    out.append(("edge-deleted", d))

    # alternating 6-cycle shift: preserves every vertex sum, makes one weight negative
    d = copy.deepcopy(data)
    k = 8
    L = lvl(d, k)
    wmap = {(tuple(x), tuple(y)): w for x, y, w in L["edges"]}
    done = False
    for a in BY_RANK[k - 1]:
        for i in range(5):
            for j in range(i + 1, 5):
                for l in range(j + 1, 5):
                    def plus(v, *cs):
                        v = list(v)
                        for c in cs:
                            v[c] += 1
                        return tuple(v)
                    x1, x2, x3 = plus(a, i), plus(a, j), plus(a, l)
                    y1, y2, y3 = plus(a, i, j), plus(a, j, l), plus(a, i, l)
                    if not all(t in set(VECS) for t in (x1, x2, x3, y1, y2, y3)):
                        continue
                    c = wmap.get((x2, y1), 0) + 1
                    for (p, s) in (((x1, y1), +1), ((x2, y1), -1), ((x2, y2), +1),
                                   ((x3, y2), -1), ((x3, y3), +1), ((x1, y3), -1)):
                        wmap[p] = wmap.get(p, 0) + s * c
                    done = True
                    break
                if done: break
            if done: break
        if done: break
    L["edges"] = [[list(x), list(y), w] for (x, y), w in wmap.items() if w != 0]
    out.append(("6-cycle-negative-weight", d))

    d = copy.deepcopy(data)
    L = lvl(d, 7)
    for n_, e in enumerate(L["edges"]):
        if e[2] >= 2:
            L["edges"][n_] = [e[0], e[1], 1]
            L["edges"].append([list(e[0]), list(e[1]), e[2] - 1])
            break
    out.append(("duplicate-split-edge", d))

    d = copy.deepcopy(data); d["rank_sizes"][8] += 1
    out.append(("rank_sizes-altered", d))

    d = copy.deepcopy(data)
    L = lvl(d, 3)
    for e in L["edges"]:
        x, y = e[0], e[1]
        i = [t for t in range(5) if y[t] != x[t]][0]
        alt = [t for t in range(5) if t != i and x[t] >= 1]
        if alt and y[i] + 1 <= EXPONENTS_STATEMENT[i]:
            ny = list(y); ny[i] += 1; ny[alt[0]] -= 1  # same rank k+1, not above x
            e[1] = ny
            break
    out.append(("non-cover-edge", d))

    d = copy.deepcopy(data); lvl(d, 10)["edges"][0][2] = float(lvl(d, 10)["edges"][0][2])
    out.append(("float-weight", d))

    d = copy.deepcopy(data); d["levels"] = [L for L in d["levels"] if L["k"] != 15]
    out.append(("level-removed", d))

    d = copy.deepcopy(data); d["exponents"] = [6, 4, 3, 2, 2]
    out.append(("exponents-altered", d))
    return out


def main():
    if len(sys.argv) != 2:
        print("usage: python3 -I checker.py data.json")
        print(json.dumps({"ok": False, "checked": "no data file given"}))
        sys.exit(2)
    all_ok = True

    def line(name, ok, detail):
        nonlocal all_ok
        all_ok = all_ok and ok
        print("[%s] %s: %s" % ("PASS" if ok else "FAIL", name, detail))

    ok, det = check_model()
    line("model", ok, det)

    try:
        with open(sys.argv[1], "r") as fh:
            data = json.load(fh)
    except Exception as exc:
        line("load", False, "cannot parse JSON: %s" % exc)
        data = None
    res = validate(data) if data is not None else []
    for name, ok, det in res:
        line(name, ok, det)
    names = [r[0] for r in res]
    data_ok = bool(res) and all(r[1] for r in res) and "lym-bound" in names
    if not data_ok:
        line("data", False, "certificate checks incomplete or failed")

    Nk = RANK_SIZES
    kN = [k * Nk[k] for k in range(RMAX + 1)]
    M = max(kN)
    kstar = kN.index(M)
    ok, det = check_attain(M, kstar)
    line("attainment", ok, det)

    mwa, tot, fl = max_weight_antichain_flow()
    line("independent-maxflow", mwa == M,
         "weighted Dilworth (exact integer Dinic, no certificate used): sum w=%d, maxflow=%d, max W(S)=%d (bound %d)"
         % (tot, fl, mwa, M))

    if data is not None:
        for name, bad in corruptions(data):
            r = validate(bad)
            rejected = (not r) or any(not x[1] for x in r)
            first = next((x for x in r if not x[1]), None)
            line("negative-control:" + name, rejected,
                 "corrupted copy rejected at %s" % (first[0] if first else "?") if rejected
                 else "corrupted copy was ACCEPTED (checker too weak)")
    else:
        line("negative-control", False, "no data to corrupt")

    if all_ok:
        print("VERIFIED")
        checked = ("regular flows on all 16 consecutive rank pairs of the divisor lattice of N=349272000 "
                   "(cover edges, positive integer weights, no duplicates, every rank-k divisor sums to N_{k+1}, "
                   "every rank-(k+1) divisor sums to N_k, rank sizes recomputed); exact chain measure gives LYM, "
                   "so max W(S) = max_k k*N_k = %d at k=%d, attained by the rank-%d level and confirmed by an "
                   "independent max-flow; 9 corrupted copies rejected" % (M, kstar, kstar))
    else:
        print("NOT VERIFIED")
        checked = "one or more checks failed; see lines above"
    print(json.dumps({"ok": all_ok, "checked": checked}))
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
