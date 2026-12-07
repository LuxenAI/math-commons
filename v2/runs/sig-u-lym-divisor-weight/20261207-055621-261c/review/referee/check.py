# Independent referee check (exact integer / Fraction arithmetic only).
import itertools, sys
from fractions import Fraction
from collections import deque, defaultdict
from math import factorial

E = [6, 4, 3, 2, 1]
P = [2, 3, 5, 7, 11]
R = sum(E)
divs = list(itertools.product(*[range(e + 1) for e in E]))
assert len(divs) == 840
def val(v):
    n = 1
    for p, a in zip(P, v): n *= p ** a
    return n
Nval = val(E)
assert Nval == 349272000
# check by brute force the divisor set and Omega
def Omega(n):
    c = 0; d = 2
    while d * d <= n:
        while n % d == 0: n //= d; c += 1
        d += 1
    return c + (1 if n > 1 else 0)
bf = [d for d in range(1, 1) ]
# direct check: all divisors of N via exponent vectors equal the trial-division Omega
for v in divs:
    assert Omega(val(v)) == sum(v)
Nk = [0] * (R + 1)
for v in divs: Nk[sum(v)] += 1
print("N_k =", Nk, "total", sum(Nk))
kN = [k * Nk[k] for k in range(R + 1)]
print("k*N_k =", kN, "max", max(kN), "at", [k for k in range(R+1) if kN[k] == max(kN)])

# ---------- Dinic max flow ----------
class Dinic:
    def __init__(s, n):
        s.n = n; s.g = [[] for _ in range(n)]
    def add(s, u, v, c):
        s.g[u].append([v, c, len(s.g[v])]); s.g[v].append([u, 0, len(s.g[u]) - 1])
    def bfs(s, S, T):
        s.lv = [-1] * s.n; s.lv[S] = 0; q = deque([S])
        while q:
            u = q.popleft()
            for v, c, r in s.g[u]:
                if c > 0 and s.lv[v] < 0: s.lv[v] = s.lv[u] + 1; q.append(v)
        return s.lv[T] >= 0
    def dfs(s, u, T, f):
        if u == T: return f
        while s.it[u] < len(s.g[u]):
            e = s.g[u][s.it[u]]; v, c, r = e
            if c > 0 and s.lv[v] == s.lv[u] + 1:
                d = s.dfs(v, T, min(f, c))
                if d > 0:
                    e[1] -= d; s.g[v][r][1] += d; return d
            s.it[u] += 1
        return 0
    def maxflow(s, S, T):
        F = 0
        while s.bfs(S, T):
            s.it = [0] * s.n
            while True:
                f = s.dfs(S, T, 10**18)
                if f == 0: break
                F += f
        return F

sys.setrecursionlimit(10000)
# ---------- (1) regular flows between consecutive levels ----------
levels = [[v for v in divs if sum(v) == k] for k in range(R + 1)]
flows = []
for k in range(R):
    A, B = levels[k], levels[k + 1]
    ia = {v: i for i, v in enumerate(A)}; ib = {v: i for i, v in enumerate(B)}
    S = 0; T = 1; off = 2
    D = Dinic(off + len(A) + len(B))
    edges = []
    for v in A:
        D.add(S, off + ia[v], Nk[k + 1])
        for i in range(5):
            if v[i] < E[i]:
                w = list(v); w[i] += 1; w = tuple(w)
                D.add(off + ia[v], off + len(A) + ib[w], 10**9)
                edges.append((v, w, len(D.g[off + ia[v]]) - 1))
    for w in B:
        D.add(off + len(A) + ib[w], T, Nk[k])
    F = D.maxflow(S, T)
    need = Nk[k] * Nk[k + 1]
    assert F == need, (k, F, need)
    wt = {}
    for v, w, idx in edges:
        used = 10**9 - D.g[off + ia[v]][idx][1]
        if used: wt[(v, w)] = used
    flows.append(wt)
# independent verification of the extracted integer weights
for k, wt in enumerate(flows):
    rs = defaultdict(int); cs = defaultdict(int)
    for (v, w), x in wt.items():
        assert x > 0 and sum(v) == k and sum(w) == k + 1
        diff = [b - a for a, b in zip(v, w)]
        assert sorted(diff) == [0, 0, 0, 0, 1]
        assert all(0 <= a <= e for a, e in zip(w, E))
        rs[v] += x; cs[w] += x
    assert all(rs[v] == Nk[k + 1] for v in levels[k]), k
    assert all(cs[w] == Nk[k] for w in levels[k + 1]), k
print("regular integer flows exist and verified for k=0..15")

# ---------- (2) Markov chain marginals exact ----------
dist = {(0,) * 5: Fraction(1)}
for k in range(R):
    nd = defaultdict(Fraction)
    for (v, w), x in flows[k].items():
        nd[w] += dist.get(v, 0) * Fraction(x, Nk[k + 1])
    # transition probabilities from each v sum to 1
    for v in levels[k]:
        assert sum(Fraction(x, Nk[k+1]) for (a, b), x in flows[k].items() if a == v) == 1
    dist = dict(nd)
    assert len(dist) == Nk[k + 1] and all(p == Fraction(1, Nk[k + 1]) for p in dist.values()), k
print("Markov chain marginals = 1/N_k at every rank: verified")

# ---------- (3) chain-count formula and rank-1 probabilities in part (a) ----------
M = factorial(R)
for e in E: M //= factorial(e)
def through(v):
    a = factorial(sum(v)); b = factorial(R - sum(v))
    for x, e in zip(v, E): a //= factorial(x); b //= factorial(e - x)
    return a * b
# brute force count chains through each element via DP
up = {}; down = {}
for v in sorted(divs, key=sum):
    if sum(v) == 0: down[v] = 1
    else:
        down[v] = sum(down[tuple(v[j] - (j == i) for j in range(5))] for i in range(5) if v[i] > 0)
for v in sorted(divs, key=sum, reverse=True):
    if v == tuple(E): up[v] = 1
    else:
        up[v] = sum(up[tuple(v[j] + (j == i) for j in range(5))] for i in range(5) if v[i] < E[i])
assert down[tuple(E)] == M
assert all(through(v) == down[v] * up[v] for v in divs)
print("M =", M, "; rank-1 uniform probs:", [str(Fraction(through(tuple(int(j == i) for j in range(5))), M)) for i in range(5)])

# ---------- (4) LYM-free check: max weight antichain via weighted Dilworth ----------
idx = {v: i for i, v in enumerate(divs)}
n = len(divs); S = 0; T = 1; off = 2
D = Dinic(off + 2 * n)
tot = 0
for v in divs:
    w = sum(v); tot += w
    if w: D.add(S, off + idx[v], w); D.add(off + n + idx[v], T, w)
for v in divs:
    for u in divs:
        if u != v and all(a <= b for a, b in zip(v, u)):
            D.add(off + idx[v], off + n + idx[u], 10**9)
F = D.maxflow(S, T)
print("weighted Dilworth: total weight", tot, "maxflow", F, "=> max W(S) =", tot - F)
# explicit antichain
lvl9 = levels[9]
assert len(lvl9) == 105 and sum(sum(v) for v in lvl9) == 945
print("level 9 size", len(lvl9), "W =", 9 * len(lvl9))

# ---------- (5) explicit chain multicover of size 945 (weak-duality certificate) ----------
# Extract integer flow on middle edges, check feasibility, then build chains explicitly.
succ = defaultdict(list)   # v -> list of (u, multiplicity)
outv = defaultdict(int); inu = defaultdict(int)
for v in divs:
    for e in D.g[off + idx[v]]:
        tgt, cap, r = e
        if tgt >= off + n:
            used = 10**9 - cap
            if used > 0:
                u = divs[tgt - off - n]
                assert u != v and all(a <= b for a, b in zip(v, u))
                succ[v].append([u, used]); outv[v] += used; inu[u] += used
for v in divs:
    assert outv[v] <= sum(v) and inu[v] <= sum(v)
assert sum(outv.values()) == F
# Build chains: each element v has w(v) copies; inu[v] copies are continuations, w(v)-inu[v] are chain starts.
remaining_out = {v: [list(x) for x in succ[v]] for v in divs}
chains = []
for v in sorted(divs, key=sum):
    starts = sum(v) - inu[v]
    for _ in range(starts):
        ch = [v]; cur = v
        while True:
            nxt = None
            for item in remaining_out[cur]:
                if item[1] > 0:
                    item[1] -= 1; nxt = item[0]; break
            if nxt is None: break
            ch.append(nxt); cur = nxt
        chains.append(ch)
cover = defaultdict(int)
for ch in chains:
    for a, b in zip(ch, ch[1:]):
        assert a != b and all(x <= y for x, y in zip(a, b))
    for x in ch: cover[x] += 1
assert all(cover[v] == sum(v) for v in divs), "multicover mismatch"
print("explicit chain multicover: #chains =", len(chains), "(each x covered exactly Omega(x) times)")
