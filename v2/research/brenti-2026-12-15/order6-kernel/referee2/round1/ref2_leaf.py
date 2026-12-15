#!/usr/bin/env python3
"""referee2 round1: independent partial leaf check of cert_m6_a8.json (not a full verification).

Own tree parser, own Bernstein data (truncated-power pieces, power-to-Bernstein conversion),
own integer Bareiss minors. Written from MANUSCRIPT.md sections 4.2-4.4 only.
Run from the order6-kernel directory:  python3 -I -B referee2/round1/ref2_leaf.py [seed]
"""
import hashlib, itertools, json, math, random, sys, time
from fractions import Fraction as F

T0 = time.time()
FAIL = []
def check(name, ok, msg):
    print("%-4s %s : %s" % (name, "PASS" if ok else "FAIL", msg), flush=True)
    if not ok: FAIL.append(name)
seed = int(sys.argv[1]) if len(sys.argv) > 1 else 20261215
rng = random.Random(seed)

raw = open("cert_m6_a8.json", "rb").read()
sha = hashlib.sha256(raw).hexdigest()
cert = json.loads(raw)
m, th, D = cert["m"], cert["a"], cert["D"]
check("H0", sha == "8af0bc519faafbdd7e368386389293486bfd4c2bef7b05827c714607ed11748e" and (m, th, D) == (6, 8, 12),
      "sha256 %s..., m=%d a=%d D=%d" % (sha[:12], m, th, D))
tops = [tuple(t) for t in cert["tops"]]
check("H1", tops == list(itertools.combinations_with_replacement(range(D + 1), m)), "tops == all %d nondecreasing 6-tuples of {0..12}, in order" % len(tops))

# ---------------------------------------------------------------- tree parse
def groups_of(iv):
    g = []; st = 0
    for l in range(1, m + 1):
        if l == m or iv[l] != iv[st]:
            g.append((st, l - st)); st = l
    return g
def parse(codes, iv, pos, leaves, stat):
    c = codes[pos]; pos += 1
    if c == -1:
        leaves.append(tuple(iv)); return pos
    if not (0 <= c < m):
        raise ValueError("bad code")
    stat[0] += 1
    st, r = next((s, r) for s, r in groups_of(iv) if s <= c < s + r)
    cc, num, L = iv[c]
    for k in range(r, -1, -1):
        ch = list(iv)
        for q in range(r):
            ch[st + q] = (cc, 2 * num, L + 1) if q < k else (cc, 2 * num + 1, L + 1)
        pos = parse(codes, ch, pos, leaves, stat)
    return pos
leaves = []; leaf_top = []; stat = [0]; ok = len(cert["tree"]) == len(tops)
for ti, (t, codes) in enumerate(zip(tops, cert["tree"])):
    before = len(leaves)
    end = parse(codes, [(c, 0, 0) for c in t], 0, leaves, stat)
    ok &= end == len(codes)
    leaf_top += [ti] * (len(leaves) - before)
nmin = sum(math.prod(math.comb(D + 1, r) for _, r in groups_of(lf)) for lf in leaves)
subdiv = [ti for ti, codes in enumerate(cert["tree"]) if codes != [-1]]
check("H2", ok and len(leaves) == 18734 and stat[0] == 41 and nmin == 29615323530 and len(subdiv) == 26,
      "every code list consumed exactly; %d leaves, %d internal nodes, %d subdivided tops, %d leaf minors" % (len(leaves), stat[0], len(subdiv), nmin))

# ---------------------------------------------------------------- Bernstein data
def piece(q, c):  # power coefficients (in x) of M_q on [c, c+1), truncated powers
    co = [F(0)] * q
    for i in range(0, min(c, q) + 1):
        a = (-1) ** i * math.comb(q, i)
        for e in range(q):  # (x - i)^{q-1}
            co[e] += a * math.comb(q - 1, e) * (-i) ** (q - 1 - e)
    f = math.factorial(q - 1)
    return [v / f for v in co]
def M_tp(q, x):
    x = F(x); s = F(0)
    for i in range(q + 1):
        if x - i >= 0:
            s += (-1) ** i * math.comb(q, i) * ((x - i) ** (q - 1) if q > 1 else 1)
    return s / math.factorial(q - 1)
BCACHE = {}
def bern_frac(iv, theta=th, Dg=D):
    key = (iv, theta, Dg)
    if key in BCACHE:
        return BCACHE[key]
    c, num, L = iv
    lam = c + F(num, 2 ** L); w = F(1, 2 ** L)
    rows = []
    for i in range(m):
        q = theta + i
        pc = piece(q, c)
        a = [F(0)] * (Dg + 1)  # coefficients in t, x = lam + w t
        for e, pe in enumerate(pc):
            if pe:
                for r_ in range(e + 1):
                    a[r_] += pe * math.comb(e, r_) * lam ** (e - r_) * w ** r_
        b = [sum((F(math.comb(j, i2), math.comb(Dg, i2)) * a[i2] for i2 in range(j + 1)), F(0)) for j in range(Dg + 1)]
        rows.append(b)
    BCACHE[key] = rows
    return rows
def prim_cols(rows, Dg=D):  # integer primitive column vectors b_j (entries indexed by order i)
    cols = []
    for j in range(Dg + 1):
        v = [rows[i][j] for i in range(m)]
        den = math.lcm(*[x.denominator for x in v])
        iv_ = [int(x * den) for x in v]
        g = math.gcd(*iv_)
        cols.append([x // g for x in iv_] if g else iv_)
    return cols
def bern_eval(rows, t, Dg=D):
    return [sum(rows[i][j] * math.comb(Dg, j) * t ** j * (1 - t) ** (Dg - j) for j in range(Dg + 1)) for i in range(m)]

ok = True; nb = 0
for _ in range(60):
    L = rng.randint(0, 3); c = rng.randint(0, D); num = rng.randrange(2 ** L)
    rows = bern_frac((c, num, L))
    for t in (F(0), F(rng.randint(1, 999), 1000), F(1, 3)):
        x = c + F(num, 2 ** L) + t / 2 ** L
        ok &= bern_eval(rows, t) == [M_tp(th + i, x) for i in range(m)]; nb += 1
check("H3", ok, "Bernstein form == direct M_{8+i} at %d (interval, point) pairs, levels 0..3" % nb)

def det_int(A):
    A = [row[:] for row in A]; n = len(A); sg = 1; prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = next((i for i in range(k + 1, n) if A[i][k] != 0), None)
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]; sg = -sg
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sg * A[n - 1][n - 1]
def leaf_cols(lf, theta=th, Dg=D):
    return [prim_cols(bern_frac(iv, theta, Dg), Dg) for iv in lf]
def minor(cols, J):  # J[l] = Bernstein index at position l; matrix rows = orders, columns = positions
    return det_int([[cols[l][J[l]][i] for l in range(m)] for i in range(m)])
def all_J(lf, Dg=D):
    gs = groups_of(lf)
    for parts in itertools.product(*[itertools.combinations(range(Dg + 1), r) for _, r in gs]):
        yield tuple(x for p in parts for x in p)
def rand_J(lf, Dg=D):
    return tuple(x for _, r in groups_of(lf) for x in sorted(rng.sample(range(Dg + 1), r)))

# ---------------------------------------------------------------- negative control (6,7)
lf67 = ((0, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0), (1, 0, 0), (1, 0, 0))
cols67 = leaf_cols(lf67, 7, 11)
v = minor(cols67, (8, 9, 10, 11, 6, 7))
neg = sum(1 for J in all_J(lf67, 11) if minor(cols67, J) < 0)
check("N", v == -24660 and neg > 0, "(6,7) top (0,0,0,0,1,1) as a leaf: J=(8,9,10,11,6,7) gives %d; %d negative minors in total" % (v, neg))

# ---------------------------------------------------------------- leaf identity on small leaves
def kdirect(s):
    A = [[M_tp(th + i, s[l]) for l in range(m)] for i in range(m)]
    n = m; d = F(1)
    for cix in range(n):
        piv = next((r for r in range(cix, n) if A[r][cix] != 0), None)
        if piv is None: return F(0)
        if piv != cix: A[cix], A[piv] = A[piv], A[cix]; d = -d
        d *= A[cix][cix]
        for r in range(cix + 1, n):
            f = A[r][cix] / A[cix][cix]
            for cc in range(cix, n): A[r][cc] -= f * A[cix][cc]
    return d
def detF(A):
    A = [row[:] for row in A]; n = len(A); d = F(1)
    for cix in range(n):
        piv = next((r for r in range(cix, n) if A[r][cix] != 0), None)
        if piv is None: return F(0)
        if piv != cix: A[cix], A[piv] = A[piv], A[cix]; d = -d
        d *= A[cix][cix]
        for r in range(cix + 1, n):
            f = A[r][cix] / A[cix][cix]
            for cc in range(cix, n): A[r][cc] -= f * A[cix][cc]
    return d
ok = True; nid = 0
small = [lf for lf in leaves if math.prod(math.comb(D + 1, r) for _, r in groups_of(lf)) <= 20000]
for lf in rng.sample(small, 4):
    fr = [bern_frac(iv) for iv in lf]
    gs = groups_of(lf)
    ts = []
    for st, r in gs:
        ts += sorted(rng.sample([F(x, 997) for x in range(997)], r))
    s = [lf[l][0] + F(lf[l][1], 2 ** lf[l][2]) + ts[l] / 2 ** lf[l][2] for l in range(m)]
    tot = F(0)
    for J in all_J(lf):
        dj = detF([[fr[l][i][J[l]] for l in range(m)] for i in range(m)])
        if dj:
            prod = F(1)
            for st, r in gs:
                prod *= detF([[math.comb(D, J[st + a]) * ts[st + b] ** J[st + a] * (1 - ts[st + b]) ** (D - J[st + a]) for b in range(r)] for a in range(r)])
            tot += dj * prod
    ok &= tot == kdirect(s); nid += 1
check("H4", ok, "leaf identity (4.1) exact at %d random points of random small leaves" % nid)

# ---------------------------------------------------------------- exhaustive small leaves
cnt = dict(pos=0, zero=0, neg=0)
onegroup = [lf for lf in leaves if len(groups_of(lf)) == 1]
og = dict(pos=0, zero=0, neg=0)
for lf in onegroup:
    cols = leaf_cols(lf)
    for J in all_J(lf):
        d = minor(cols, J)
        og["pos" if d > 0 else "zero" if d == 0 else "neg"] += 1
check("H5", og["neg"] == 0 and len(onegroup) == 18, "all minors of the %d one-group leaves: %d positive, %d zero, %d negative" % (len(onegroup), og["pos"], og["zero"], og["neg"]))
mid = [lf for lf in leaves if 20000 < math.prod(math.comb(D + 1, r) for _, r in groups_of(lf)) <= 130000]
sel = rng.sample(mid, 12)
ex = dict(pos=0, zero=0, neg=0)
for lf in sel:
    cols = leaf_cols(lf)
    for J in all_J(lf):
        d = minor(cols, J)
        ex["pos" if d > 0 else "zero" if d == 0 else "neg"] += 1
check("H6", ex["neg"] == 0, "all minors of 12 random leaves with 20k-130k minors: %d positive, %d zero, %d negative" % (ex["pos"], ex["zero"], ex["neg"]))

# ---------------------------------------------------------------- random minors
sub_leaves = [lf for lf, ti in zip(leaves, leaf_top) if ti in set(subdiv)]
rs = dict(pos=0, zero=0, neg=0)
for lf in sub_leaves:
    cols = leaf_cols(lf)
    for _ in range(800):
        d = minor(cols, rand_J(lf))
        rs["pos" if d > 0 else "zero" if d == 0 else "neg"] += 1
check("H7", rs["neg"] == 0 and len(sub_leaves) == 196, "800 random minors at each of the %d leaves of the subdivided tops: %d pos, %d zero, %d neg" % (len(sub_leaves), rs["pos"], rs["zero"], rs["neg"]))
rr = dict(pos=0, zero=0, neg=0)
for lf in rng.sample(leaves, 1200):
    cols = leaf_cols(lf)
    for _ in range(250):
        d = minor(cols, rand_J(lf))
        rr["pos" if d > 0 else "zero" if d == 0 else "neg"] += 1
check("H8", rr["neg"] == 0, "250 random minors at each of 1200 random leaves: %d pos, %d zero, %d neg" % (rr["pos"], rr["zero"], rr["neg"]))
print("seed %d, wall %.1f s" % (seed, time.time() - T0))
print("ALL PASS" if not FAIL else "FAILED: %s" % FAIL)
sys.exit(1 if FAIL else 0)
