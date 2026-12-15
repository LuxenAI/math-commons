"""Second referee's own exact check of the finite inputs of GLUING.md Theorem 6.1 and of the key
identities of Theorem G.  Pure Python Fractions only (no sympy, no flint), own B-spline code.

usage: python3 -I -B my_check.py     -> prints a log; last line 'MY_CHECK: ALL OK' iff everything passes.
"""
from fractions import Fraction as Fr
from itertools import permutations, combinations
from math import comb, factorial
import random
import sys

# ---------------------------------------------------------------- univariate polys (lists, low -> high)
def trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p

def padd(p, q):
    n = max(len(p), len(q))
    return trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])

def pscale(p, c):
    return trim([c * a for a in p])

def pmul(p, q):
    if not p or not q:
        return []
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                r[i + j] += a * b
    return trim(r)

def pder(p, k=1):
    for _ in range(k):
        p = trim([i * p[i] for i in range(1, len(p))])
    return p

def pev(p, x):
    v = Fr(0)
    for a in reversed(p):
        v = v * x + a
    return v

def pdivmod(p, q):
    p = trim(p); q = trim(q)
    out = [Fr(0)] * max(len(p) - len(q) + 1, 1)
    r = list(p)
    while len(r) >= len(q) and r:
        c = r[-1] / q[-1]
        d = len(r) - len(q)
        out[d] = c
        for i, b in enumerate(q):
            r[i + d] -= c * b
        r = trim(r)
    return trim(out), r

def ppow_lin(c0, c1, n):  # (c0 + c1 x)^n
    return trim([Fr(comb(n, k)) * c0 ** (n - k) * c1 ** k for k in range(n + 1)])

def pdet(M):  # Leibniz determinant of a square matrix of univariate polys
    n = len(M)
    tot = []
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n) if perm[i] > perm[j])
        t = [Fr(1)]
        for i in range(n):
            t = pmul(t, M[i][perm[i]])
            if not t:
                break
        if t:
            tot = padd(tot, t if inv % 2 == 0 else pscale(t, -1))
    return tot

# ---------------------------------------------------------------- B-spline pieces, two constructions
def piece_tp(q, j):
    """M_q on [j, j+1] by the truncated-power formula (1/(q-1)!) sum_{k<=j} (-1)^k C(q,k) (x-k)^{q-1}."""
    if j < 0 or j >= q:
        return []
    p = []
    for k in range(0, j + 1):
        p = padd(p, pscale(ppow_lin(Fr(-k), Fr(1), q - 1), Fr((-1) ** k * comb(q, k))))
    return pscale(p, Fr(1, factorial(q - 1)))

_cdb = {}
def piece_cdb(q, j):
    """Cox-de Boor: M_q(x) = (x M_{q-1}(x) + (q-x) M_{q-1}(x-1))/(q-1); M_1 = 1 on [0,1)."""
    key = (q, j)
    if key in _cdb:
        return _cdb[key]
    if j < 0 or j >= q:
        r = []
    elif q == 1:
        r = [Fr(1)]
    else:
        a = pmul([Fr(0), Fr(1)], piece_cdb(q - 1, j))
        prev = piece_cdb(q - 1, j - 1)          # polynomial in y = x-1
        shifted = []
        for k, c in enumerate(prev):            # prev(x-1)
            shifted = padd(shifted, pscale(ppow_lin(Fr(-1), Fr(1), k), c))
        b = pmul([Fr(q), Fr(-1)], shifted)
        r = pscale(padd(a, b), Fr(1, q - 1))
    _cdb[key] = r
    return r

LOG = []
FAIL = []
def say(s):
    print(s, flush=True)

def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        say("  FAIL: " + msg)

# B-spline self-test
say("== B-spline pieces: truncated power vs Cox-de Boor, smoothness, end pieces, Eulerian link")
for q in range(1, 16):
    for j in range(-1, q + 1):
        check(piece_tp(q, j) == piece_cdb(q, j), f"tp vs cdb q={q} j={j}")
    if q >= 2:
        for knot in range(0, q + 1):
            L, R = piece_tp(q, knot - 1), piece_tp(q, knot)
            for k in range(0, q - 1):
                check(pev(pder(L, k), Fr(knot)) == pev(pder(R, k), Fr(knot)), f"C^{k} at {knot}, q={q}")
            jump = pev(pder(L, q - 1), Fr(knot)) != pev(pder(R, q - 1), Fr(knot))
            check(jump, f"order q-1 derivative should jump at knot {knot}, q={q}")
        check(piece_tp(q, 0) == pscale([Fr(0)] * (q - 1) + [Fr(1)], Fr(1, factorial(q - 1))), f"end piece 0, q={q}")
        check(piece_tp(q, q - 1) == pscale(ppow_lin(Fr(q), Fr(-1), q - 1), Fr(1, factorial(q - 1))), f"end piece q-1, q={q}")
# Eulerian numbers E(n,k) = (n+1)! M_{n+2}(k+1)
def eul(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    if k < 0 or k > n:
        return 0
    return (k + 1) * eul(n - 1, k) + (n - k + 1) * eul(n - 1, k - 1)
for n in range(0, 12):
    for k in range(-1, n + 2):
        v = factorial(n + 1) * (pev(piece_tp(n + 2, k + 1), Fr(k + 1)) if 0 <= k + 1 < n + 2 else 0)
        check(v == eul(n, k), f"Eulerian n={n} k={k}")
say("  done")

def M(q, x):
    x = Fr(x)
    if q >= 2 and (x <= 0 or x >= q):
        return Fr(0)
    j = int(x // 1)
    return pev(piece_tp(q, j), x)

# ---------------------------------------------------------------- Sturm: distinct roots in open (lo,hi)
def sturm_count_open(p, lo, hi):
    p = trim(p)
    assert p, "zero polynomial"
    for e in (lo, hi):
        while pev(p, e) == 0:
            p, r = pdivmod(p, [-e, Fr(1)])
            assert not r
    if len(p) == 1:
        return 0
    seq = [p, pder(p)]
    while True:
        _, r = pdivmod(seq[-2], seq[-1])
        if not r:
            break
        seq.append(pscale(r, -1))
    def var(x):
        s = [pev(f, x) for f in seq]
        s = [v for v in s if v != 0]
        return sum(1 for a, b in zip(s, s[1:]) if (a > 0) != (b > 0))
    return var(lo) - var(hi)

def pos_open_piece(p, lo, hi):
    return bool(trim(p)) and sturm_count_open(p, Fr(lo), Fr(hi)) == 0 and pev(p, (Fr(lo) + Fr(hi)) / 2) > 0

# ---------------------------------------------------------------- (A): ECT at the four stages
say("== (A) ECT(mu,b) for (5,7),(4,8),(3,9),(2,10): W_k>0 on each open piece (Sturm) and at each knot")
for (mu, b) in [(5, 7), (4, 8), (3, 9), (2, 10)]:
    for k in range(1, mu + 1):
        Ws = []
        for j in range(0, b):
            Mat = [[pder(piece_tp(b + i, j), r) for i in range(k)] for r in range(k)]
            W = pdet(Mat)
            Ws.append(W)
            check(pos_open_piece(W, j, j + 1), f"W_{k} for ({mu},{b}) on ({j},{j+1})")
        for kn in range(1, b):
            vl, vr = pev(Ws[kn - 1], Fr(kn)), pev(Ws[kn], Fr(kn))
            check(vl == vr and vl > 0, f"W_{k} for ({mu},{b}) at knot {kn}: left {vl} right {vr}")
    say(f"  ECT({mu},{b}) checked: {mu} Wronskians x {b} pieces + {b-1} knots")

# ---------------------------------------------------------------- (C): Hermite determinants
def U1_derivs_at(m, a, nder):
    """columns U_1^{(k)}(a), k < nder, from the left piece and from the right piece; assert equal."""
    cols = []
    for k in range(nder):
        left = [pev(pder(piece_tp(a + 1 + i, a - 1), k), Fr(a)) for i in range(m - 1)]
        right = [pev(pder(piece_tp(a + 1 + i, a), k), Fr(a)) for i in range(m - 1)]
        check(left == right, f"two-sided derivative k={k} at a={a} (m={m})")
        cols.append(left)
    return cols

say("== (C) one-variable Hermite items H_2^(4,8) on (8,11)\\Z and H_3^(5,7) on (7,11)\\Z")
for (m, a, n0) in [(4, 8, 3), (5, 7, 4)]:
    cols = U1_derivs_at(m, a, n0 - 1)
    lo, hi = a, a + n0 + 1 - 1          # x_1 < a + n0 + 1 - 1
    for c in range(lo, hi):
        Mat = [[[v[i]] if v[i] else [] for v in cols] + [piece_tp(a + 1 + i, c)] for i in range(m - 1)]
        H = pdet(Mat)
        check(pos_open_piece(H, c, c + 1), f"H_{n0-1}^({m},{a}) on ({c},{c+1})")
    say(f"  H_{n0-1}^({m},{a}) checked on pieces {list(range(lo, hi))}")

# bivariate polys: dict {(i,j): Fr}
def badd(P, Q):
    R = dict(P)
    for k, v in Q.items():
        R[k] = R.get(k, 0) + v
        if R[k] == 0:
            del R[k]
    return R

def bmul(P, Q):
    R = {}
    for (i, j), a in P.items():
        for (k, l), b in Q.items():
            R[(i + k, j + l)] = R.get((i + k, j + l), 0) + a * b
    return {k: v for k, v in R.items() if v != 0}

def bdet(Mx):
    n = len(Mx)
    tot = {}
    for perm in permutations(range(n)):
        inv = sum(1 for i in range(n) for j in range(i + 1, n) if perm[i] > perm[j])
        t = {(0, 0): Fr(1)}
        for i in range(n):
            t = bmul(t, Mx[i][perm[i]])
            if not t:
                break
        if t:
            tot = badd(tot, t if inv % 2 == 0 else {k: -v for k, v in t.items()})
    return tot

def to_unit_box(P, l1, w1, l2, w2):
    R = {}
    for (i, j), c in P.items():
        for p in range(i + 1):
            cp = c * comb(i, p) * l1 ** (i - p) * w1 ** p
            for q in range(j + 1):
                key = (p, q)
                R[key] = R.get(key, 0) + cp * comb(j, q) * l2 ** (j - q) * w2 ** q
    return {k: v for k, v in R.items() if v != 0}

def bernstein2(P):
    n1 = max((i for i, _ in P), default=0)
    n2 = max((j for _, j in P), default=0)
    B = [[Fr(0)] * (n2 + 1) for _ in range(n1 + 1)]
    for k in range(n1 + 1):
        for l in range(n2 + 1):
            s = Fr(0)
            for (i, j), a in P.items():
                if i <= k and j <= l:
                    s += Fr(comb(k, i), comb(n1, i)) * Fr(comb(l, j), comb(n2, j)) * a
            B[k][l] = s
    return B

def cert_box(P, box, outer, depth=0, stats=None):
    """certify P>0 on (closed sub-box) ∩ (open outer box)."""
    (s1, e1), (s2, e2) = box
    U = to_unit_box(P, s1, e1 - s1, s2, e2 - s2)
    B = bernstein2(U)
    n1, n2 = len(B) - 1, len(B[0]) - 1
    flat = [v for row in B for v in row]
    ok = min(flat) >= 0 and max(flat) > 0
    if ok:
        (o1, f1), (o2, f2) = outer
        in1 = {0: o1 < s1, n1: e1 < f1}   # side t=0 / t=1 is interior to outer
        in2 = {0: o2 < s2, n2: e2 < f2}
        # interior sides: edge row must be >=0 and not all zero
        if in1[0] and max(B[0]) == 0: ok = False
        if in1[n1] and max(B[n1]) == 0: ok = False
        if in2[0] and max(B[k][0] for k in range(n1 + 1)) == 0: ok = False
        if in2[n2] and max(B[k][n2] for k in range(n1 + 1)) == 0: ok = False
        for kk in (0, n1):
            for ll in (0, n2):
                if in1[kk] and in2[ll] and B[kk][ll] <= 0:
                    ok = False
    if stats is not None:
        stats['boxes'] += 1
    if ok:
        return True
    if depth >= 6 or min(flat) < 0 and all(v < 0 for v in [B[0][0], B[0][n2], B[n1][0], B[n1][n2]]):
        return False
    m1, m2 = (s1 + e1) / 2, (s2 + e2) / 2
    return all(cert_box(P, bx, outer, depth + 1, stats) for bx in
               [((s1, m1), (s2, m2)), ((m1, e1), (s2, m2)), ((s1, m1), (m2, e2)), ((m1, e1), (m2, e2))])

say("== (C) two-variable Hermite item H_2^(5,7) on its cells (own tensor Bernstein; diagonal cells via divided difference)")
m, a, n0 = 5, 7, 3
cols = U1_derivs_at(m, a, 2)
ncell = 0
for c1 in range(7, 10):            # x_1 < 10
    for c2 in range(c1, 11):       # x_2 < 11
        P1 = [piece_tp(a + 1 + i, c1) for i in range(m - 1)]
        P2 = [piece_tp(a + 1 + i, c2) for i in range(m - 1)]
        rows = []
        for i in range(m - 1):
            r = [{(0, 0): cols[0][i]} if cols[0][i] else {}, {(0, 0): cols[1][i]} if cols[1][i] else {}]
            r.append({(d, 0): v for d, v in enumerate(P1[i]) if v})
            if c1 != c2:
                r.append({(0, d): v for d, v in enumerate(P2[i]) if v})
            else:   # divided difference (P(x2)-P(x1))/(x2-x1) = sum_k c_k sum_{s+t=k-1} x1^s x2^t
                dd = {}
                for k, v in enumerate(P1[i]):
                    for s in range(k):
                        dd[(s, k - 1 - s)] = dd.get((s, k - 1 - s), 0) + v
                r.append({kk: vv for kk, vv in dd.items() if vv})
            rows.append(r)
        F = bdet(rows)
        stats = {'boxes': 0}
        box = ((Fr(c1), Fr(c1 + 1)), (Fr(c2), Fr(c2 + 1)))
        ok = cert_box(F, box, box, 0, stats)
        check(ok, f"H_2^(5,7) cell ({c1},{c2})")
        # sanity: the diagonal-cell factorisation reproduces H at a sample point
        if c1 == c2:
            x1, x2 = Fr(c1) + Fr(1, 3), Fr(c1) + Fr(5, 7)
            Hd = [[cols[0][i], cols[1][i], M(a + 1 + i, x1), M(a + 1 + i, x2)] for i in range(m - 1)]
            Hv = bdet([[{(0, 0): e} if e else {} for e in row] for row in Hd]).get((0, 0), Fr(0))
            Qv = sum(v * x1 ** i * x2 ** j for (i, j), v in F.items())
            check(Hv == (x2 - x1) * Qv, f"divided-difference factorisation at cell ({c1},{c1})")
        ncell += 1
        say(f"  cell ({c1},{c2}): {'certified' if ok else 'NOT certified'} ({stats['boxes']} boxes)")
check(ncell == 9, "number of H_2^(5,7) cells")

# ---------------------------------------------------------------- identities of Theorem G, exact spot checks
def K(mm, aa, s):
    rows = [[M(aa + i, sl) for sl in s] for i in range(mm)]
    return fdet(rows)

def fdet(A):
    A = [list(map(Fr, r)) for r in A]
    n = len(A); d = Fr(1)
    for c in range(n):
        p = next((r for r in range(c, n) if A[r][c] != 0), None)
        if p is None:
            return Fr(0)
        if p != c:
            A[c], A[p] = A[p], A[c]; d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return d

def in_Omega_o(s, mu, b):
    if not all(s[i] < s[i + 1] for i in range(len(s) - 1)) or s[0] <= 0:
        return False
    if any(s[l] >= b + l for l in range(mu)):
        return False
    return not any(s[l] == b + t for l in range(mu) for t in range(mu))

say("== Lemma 4.2: six-bracket Plucker identity and memberships at random exact configurations")
rng = random.Random(20261215)
def rand_conf(mm, aa, n0):
    N = mm - n0
    while True:
        q = sorted(Fr(rng.randint(1, 1000 * aa - 1), 1000) for _ in range(n0))
        if rng.random() < 0.3:
            q[0] = Fr(rng.randint(1, aa - 1))
        xs = []
        for r in range(1, N + 1):
            lo = xs[-1] if xs else Fr(aa)
            hi = Fr(aa + n0 + r - 1)
            xs.append(lo + (hi - lo) * Fr(rng.randint(1, 997), 1000))
        s = q + xs
        if len(set(s)) == mm and in_Omega_o(s, mm, aa) and all(x.denominator != 1 for x in xs):
            return q, xs

npl = 0
for (mm, aa) in [(3, 9), (4, 8), (5, 7), (6, 8)]:
    for n0 in range(1, mm):
        for _ in range(6):
            q, xs = rand_conf(mm, aa, n0)
            j = q[-1] + (Fr(aa) - q[-1]) * Fr(rng.randint(1, 99), 100)
            i_, l_ = q[0], xs[0]
            omega = q[1:] + xs[1:]
            srt = lambda S: sorted(S)
            t1 = K(mm, aa, srt(omega + [i_, l_])); t2 = K(mm - 1, aa + 1, srt(omega + [j]))
            t3 = K(mm, aa, srt(omega + [i_, j]));  t4 = K(mm - 1, aa + 1, srt(omega + [l_]))
            t5 = K(mm, aa, srt(omega + [j, l_]));  t6 = K(mm - 1, aa + 1, srt(omega + [i_]))
            check(t1 * t2 == t3 * t4 + t5 * t6, f"Plucker ({mm},{aa}) n0={n0}")
            check(in_Omega_o(srt(omega + [j]), mm - 1, aa + 1) and in_Omega_o(srt(omega + [l_]), mm - 1, aa + 1)
                  and in_Omega_o(srt(omega + [i_]), mm - 1, aa + 1) and in_Omega_o(srt(omega + [i_, j]), mm, aa)
                  and in_Omega_o(srt(omega + [j, l_]), mm, aa), f"memberships ({mm},{aa}) n0={n0}")
            if (mm, aa) != (6, 8):
                check(min(t2, t3, t4, t6) > 0, f"signs ({mm},{aa}) n0={n0}")
            npl += 1
say(f"  {npl} configurations checked")

say("== Lemma 4.6: exact h-expansion of the cluster determinant vs h^e S(tau) H(x)/((a-1)! prod k!)")
def hdet_cluster(mm, aa, n0, tau, xs):
    # entries as polys in h: M_{aa+i}(aa - h tau_c) via piece aa-1; x-columns constants
    rows = []
    for i in range(mm):
        P = piece_tp(aa + i, aa - 1)
        r = []
        for tc in tau:
            # P(aa - tc h) as poly in h
            ph = []
            for k, cf in enumerate(P):
                ph = padd(ph, pscale(ppow_lin(Fr(aa), -Fr(tc), k), cf))
            r.append(ph)
        for x in xs:
            v = M(aa + i, x)
            r.append([v] if v else [])
        rows.append(r)
    return pdet(rows)

def hcomplete(r, tau):
    tot = Fr(0)
    def rec(idx, rem, prod):
        nonlocal tot
        if idx == len(tau) - 1:
            tot += prod * Fr(tau[idx]) ** rem
            return
        for e in range(rem + 1):
            rec(idx + 1, rem - e, prod * Fr(tau[idx]) ** e)
    rec(0, r, Fr(1))
    return tot

nlt = 0
for (mm, aa) in [(4, 8), (5, 7), (6, 8), (5, 6)]:
    for n0 in range(1, mm):
        q, xs = rand_conf(mm, aa, n0)
        tau = [Fr(n0 + 1 - c) for c in range(1, n0 + 1)] if n0 % 2 else [Fr(2 * (n0 + 1 - c)) + Fr(1, 3) for c in range(1, n0 + 1)]
        kap = hdet_cluster(mm, aa, n0, tau, xs)
        e = aa - 1 + comb(n0 - 1, 2)
        check(all(c == 0 for c in kap[:e]), f"low coefficients vanish ({mm},{aa}) n0={n0}")
        z = [-t for t in tau]
        V = Fr(1)
        for t in range(n0):
            for t2 in range(t + 1, n0):
                V *= z[t2] - z[t]
        S = V * hcomplete(aa - n0, tau)
        # S via its definition sum_c (-1)^{c-1} tau_c^{a-1} V(z_{!=c})
        S2 = Fr(0)
        for c in range(n0):
            zz = z[:c] + z[c + 1:]
            Vc = Fr(1)
            for t in range(len(zz)):
                for t2 in range(t + 1, len(zz)):
                    Vc *= zz[t2] - zz[t]
            S2 += (-1) ** c * tau[c] ** (aa - 1) * Vc
        check(S == S2 and S > 0, f"S identity ({mm},{aa}) n0={n0}")
        dcols = U1_derivs_at(mm, aa, n0 - 1)
        Hm = [[dcols[k][i] for k in range(n0 - 1)] + [M(aa + 1 + i, x) for x in xs] for i in range(mm - 1)]
        Hv = fdet(Hm)
        pk = 1
        for k in range(n0 - 1):
            pk *= factorial(k)
        pred = S * Hv / (factorial(aa - 1) * pk)
        check(len(kap) > e and kap[e] == pred, f"h^e coefficient ({mm},{aa}) n0={n0}: {kap[e] if len(kap)>e else None} vs {pred}")
        nlt += 1
say(f"  {nlt} cluster expansions checked (incl. (5,6), where a = m+1)")

say("== G*(5,7) spot check: exact K_{5,7} at random points of Omega° (incl. integer below-points)")
nneg = 0; ntest = 0
for _ in range(400):
    n0 = rng.randint(1, 5)
    q, xs = rand_conf(5, 7, n0) if n0 < 5 else (sorted(set(Fr(rng.randint(1, 6999), 1000) for _ in range(5))), [])
    s = q + xs
    if len(s) != 5 or not in_Omega_o(s, 5, 7):
        continue
    ntest += 1
    if K(5, 7, s) <= 0:
        nneg += 1
check(nneg == 0, "K_{5,7} <= 0 found")
say(f"  {ntest} points, K<=0 at {nneg}")

say("")
if FAIL:
    say(f"MY_CHECK: {len(FAIL)} FAILURES")
    sys.exit(1)
say("MY_CHECK: ALL OK")
