#!/usr/bin/env python3
"""Independent checker for certificate "bspline-V" (C6) of brenti-monotone-3.

Claim checked (as described by the data format):
  For every cell a = (a0<=a1<=a2) in {0..5}^3 and u in [0,1]^3, with x_k = a_k + u_k,
    V_a(u) = det[M_{4+i}(x_k)]_{i,k} - (1/6) det[x_k M_{3+i}(x_k)/(3+i)]_{i,k}
  is (exactly) divisible by prod_{(i,j) in divisors} (u_j - u_i), divisors = all i<j with
  a_i = a_j, and the quotient Q_a is >= 0 on [0,1]^3 (or V_a == 0 identically).
  Nonnegativity is certified by a tiling of [0,1]^3 into boxes on each of which all
  tensor Bernstein coefficients of Q_a are >= 0.

Everything is recomputed from first principles with exact rational arithmetic:
  * cardinal B-splines M_q (support [0,q], integral 1) via the Cox-de Boor/Curry-Schoenberg
    recurrence starting from M_1 = 1_[0,1), as local polynomials on each unit interval;
    the data's tables are compared against them, but only recomputed ones are used;
  * V_a as a trivariate polynomial; exact division by the (u_j - u_i) factors;
  * box tiling of [0,1]^3 (containment, pairwise disjoint interiors, volume sum = 1);
  * Bernstein coefficients on every box and their minimum (== min_bernstein, >= 0).
As an independent sanity check (not part of the certificate), S(n,c) <= S(n+1,c) is also
tested directly for small n, c using the Eulerian recurrence from the statement.
"""
import sys, json, re
from fractions import Fraction
from itertools import product, permutations

FAILS = []


def fail(msg):
    FAILS.append(msg)


RAT_RE = re.compile(r'^-?[0-9]+(/[0-9]+)?$')


def rat(s):
    if isinstance(s, bool):
        raise ValueError("bool not rational")
    if isinstance(s, int):
        return Fraction(s)
    if not isinstance(s, str) or not RAT_RE.match(s):
        raise ValueError("bad rational %r" % (s,))
    f = Fraction(s)
    return f


def comb(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


# ---------------- univariate polynomials (list low->high of Fraction) ----------------
def upoly_trim(p):
    p = list(p)
    while p and p[-1] == 0:
        p.pop()
    return p


def upoly_add(p, q):
    n = max(len(p), len(q))
    return upoly_trim([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def upoly_mul(p, q):
    if not p or not q:
        return []
    r = [Fraction(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                r[i + j] += a * b
    return upoly_trim(r)


def upoly_scale(p, c):
    return upoly_trim([c * a for a in p])


def upoly_shift(p, s):
    """return polynomial t -> p(t + s)"""
    r = []
    for k, a in enumerate(p):
        # (t+s)^k
        term = [Fraction(comb(k, m)) * Fraction(s) ** (k - m) for m in range(k + 1)]
        r = upoly_add(r, upoly_scale(term, a))
    return r


# ---------------- cardinal B-splines ----------------
def bspline_pieces(qmax):
    """pieces[q][a] = polynomial in t (global variable x = t) valid on [a, a+1], for M_q.
    M_1 = 1 on [0,1); M_q(x) = (x M_{q-1}(x) + (q-x) M_{q-1}(x-1)) / (q-1)."""
    pieces = {1: {0: [Fraction(1)]}}
    for q in range(2, qmax + 1):
        prev = pieces[q - 1]
        cur = {}
        for a in range(q):
            p1 = prev.get(a, [])                      # M_{q-1}(x) on [a,a+1]
            p2 = upoly_shift(prev.get(a - 1, []), -1)  # M_{q-1}(x-1) on [a,a+1], in x
            term = upoly_add(upoly_mul([Fraction(0), Fraction(1)], p1),
                             upoly_mul([Fraction(q), Fraction(-1)], p2))
            cur[a] = upoly_scale(term, Fraction(1, q - 1))
        pieces[q] = cur
    return pieces


# ---------------- trivariate polynomials: dict {(e0,e1,e2): Fraction} ----------------
def padd(p, q, c=1):
    r = dict(p)
    for k, v in q.items():
        r[k] = r.get(k, 0) + c * v
        if r[k] == 0:
            del r[k]
    return r


def pmul(p, q):
    r = {}
    for k1, v1 in p.items():
        for k2, v2 in q.items():
            k = (k1[0] + k2[0], k1[1] + k2[1], k1[2] + k2[2])
            r[k] = r.get(k, 0) + v1 * v2
    return {k: v for k, v in r.items() if v != 0}


def univar(p, var):
    r = {}
    for e, c in enumerate(p):
        if c:
            k = [0, 0, 0]
            k[var] = e
            r[tuple(k)] = Fraction(c)
    return r


def det3(m):
    """m[i][k] trivariate polys; Leibniz expansion."""
    r = {}
    for perm in permutations(range(3)):
        # sign
        s = 1
        pl = list(perm)
        for i in range(3):
            for j in range(i + 1, 3):
                if pl[i] > pl[j]:
                    s = -s
        t = {(0, 0, 0): Fraction(s)}
        for i in range(3):
            t = pmul(t, m[i][perm[i]])
        r = padd(r, t)
    return r


def pdiv_linear(P, i, j):
    """Divide P by (u_j - u_i) exactly. Returns quotient or None if not divisible."""
    # Treat as polynomial in u_j: P = sum_m p_m u_j^m, p_m polys in other vars.
    coeffs = {}
    for k, v in P.items():
        m = k[j]
        kk = list(k)
        kk[j] = 0
        coeffs.setdefault(m, {})[tuple(kk)] = v
    if not coeffs:
        return {}
    deg = max(coeffs)
    ui = [0, 0, 0]
    ui[i] = 1
    ui = {tuple(ui): Fraction(1)}
    # synthetic division by (u_j - r), r = u_i
    q = {}
    carry = {}
    for m in range(deg, 0, -1):
        carry = padd(coeffs.get(m, {}), pmul(ui, carry))  # q_{m-1}
        q[m - 1] = carry
    rem = padd(coeffs.get(0, {}), pmul(ui, carry))
    if rem:
        return None
    Q = {}
    for m, poly in q.items():
        for k, v in poly.items():
            kk = list(k)
            kk[j] += m
            Q[tuple(kk)] = Q.get(tuple(kk), 0) + v
    Q = {k: v for k, v in Q.items() if v != 0}
    # verify by multiplication
    uj = [0, 0, 0]
    uj[j] = 1
    lin = padd({tuple(uj): Fraction(1)}, ui, -1)
    if padd(pmul(lin, Q), P, -1):
        return None
    return Q


def pdegs(P):
    d = [0, 0, 0]
    for k in P:
        for t in range(3):
            d[t] = max(d[t], k[t])
    return d


def substitute_box(P, box):
    """u_k = lo_k + w_k v_k; returns polynomial in v."""
    # precompute powers (lo + w v)^e as univariate lists
    cache = {}

    def powlin(t, e):
        key = (t, e)
        if key not in cache:
            lo, hi = box[t]
            w = hi - lo
            cache[key] = [Fraction(comb(e, m)) * lo ** (e - m) * w ** m for m in range(e + 1)]
        return cache[key]

    R = {}
    for k, c in P.items():
        a0 = powlin(0, k[0])
        a1 = powlin(1, k[1])
        a2 = powlin(2, k[2])
        for i0, x0 in enumerate(a0):
            if not x0:
                continue
            for i1, x1 in enumerate(a1):
                if not x1:
                    continue
                c01 = c * x0 * x1
                for i2, x2 in enumerate(a2):
                    if not x2:
                        continue
                    key = (i0, i1, i2)
                    R[key] = R.get(key, 0) + c01 * x2
    return {k: v for k, v in R.items() if v != 0}


def bernstein_min(C, d):
    """tensor Bernstein coefficients of degree d (per variable) for monomial coeffs C."""
    for k in C:
        if any(k[t] > d[t] for t in range(3)):
            raise ValueError("degree exceeds declared degree")
    # do it one variable at a time (separable transform)
    cur = dict(C)
    for t in range(3):
        nxt = {}
        for k, v in cur.items():
            It = k[t]
            denom = comb(d[t], It)
            for J in range(It, d[t] + 1):
                kk = list(k)
                kk[t] = J
                kk = tuple(kk)
                nxt[kk] = nxt.get(kk, 0) + v * Fraction(comb(J, It), denom)
        cur = nxt
    allvals = [cur.get(J, Fraction(0)) for J in product(range(d[0] + 1), range(d[1] + 1), range(d[2] + 1))]
    return min(allvals)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else 'data.json'
    with open(path) as f:
        data = json.load(f)

    stats = {"cells": 0, "zero_cells": 0, "boxes": 0, "deg_exact": 0}

    theta = rat(data["theta"])
    if theta != Fraction(1, 6):
        fail("theta is %s, expected 1/6" % theta)
    theta = Fraction(1, 6)  # use the statement's value

    pieces = bspline_pieces(6)
    # compare data tables (informational consistency; we only use our own)
    dp = data.get("bspline_pieces_local", {})
    for q in range(3, 7):
        for a in range(q):
            try:
                given = [rat(s) for s in dp[str(q)][str(a)]]
            except Exception as e:
                fail("missing/bad bspline piece q=%d a=%d: %s" % (q, a, e))
                continue
            mine = upoly_trim(upoly_shift(pieces[q].get(a, []), a))  # u -> M_q(a+u)
            if upoly_trim(given) != mine:
                fail("bspline piece mismatch q=%d a=%d" % (q, a))
    # sanity: spline continuity / partition of unity (validates our own recurrence)
    for q in range(2, 7):
        for x in range(0, q + 1):
            left = sum(pieces[q].get(x - 1, [])[e] * Fraction(x) ** e for e in range(len(pieces[q].get(x - 1, []))))
            right = sum(pieces[q].get(x, [])[e] * Fraction(x) ** e for e in range(len(pieces[q].get(x, []))))
            if left != right:
                fail("own B-spline M_%d discontinuous at %d" % (q, x))
        # integral = 1
        tot = Fraction(0)
        for a in range(q):
            p = pieces[q][a]
            tot += sum(c * (Fraction(a + 1) ** (e + 1) - Fraction(a) ** (e + 1)) / (e + 1) for e, c in enumerate(p))
        if tot != 1:
            fail("own B-spline M_%d integral %s" % (q, tot))

    def local_piece(q, a):
        """u -> M_q(a+u), u in [0,1]"""
        return upoly_shift(pieces[q].get(a, []), a) if a < q else []

    cells = data["cells"]
    expected = [c for c in product(range(6), repeat=3) if c[0] <= c[1] <= c[2]]
    seen = []
    for cell in cells:
        a = tuple(cell["cell"])
        seen.append(a)
        if a not in expected:
            fail("unexpected cell %s" % (a,))
            continue
        stats["cells"] += 1
        # build V_a
        M1 = [[univar(local_piece(4 + i, a[k]), k) for k in range(3)] for i in range(3)]
        M2 = []
        for i in range(3):
            row = []
            for k in range(3):
                xk = [Fraction(a[k]), Fraction(1)]  # a_k + u_k
                row.append(univar(upoly_scale(upoly_mul(xk, local_piece(3 + i, a[k])), Fraction(1, 3 + i)), k))
            M2.append(row)
        V = padd(det3(M1), det3(M2), -theta)
        divs_exp = sorted([(i, j) for i in range(3) for j in range(i + 1, 3) if a[i] == a[j]])
        divs = sorted(tuple(p) for p in cell["divisors"])
        if divs != divs_exp:
            fail("cell %s: divisors %s != expected %s" % (a, divs, divs_exp))
        is_zero = (len(V) == 0)
        if bool(cell["zero"]) != is_zero:
            fail("cell %s: zero flag %s but V==0 is %s" % (a, cell["zero"], is_zero))
        if is_zero:
            stats["zero_cells"] += 1
            continue
        Q = V
        ok_div = True
        for (i, j) in divs_exp:
            Q2 = pdiv_linear(Q, i, j)
            if Q2 is None:
                fail("cell %s: V not divisible by (u%d-u%d)" % (a, j, i))
                ok_div = False
                break
            Q = Q2
        if not ok_div:
            continue
        # sign of the divisor product is >= 0 wherever we need it? Not needed: the claim is Q>=0.
        d = [int(x) for x in cell["degrees"]]
        actual = pdegs(Q)
        if any(d[t] < actual[t] for t in range(3)):
            fail("cell %s: declared degrees %s < actual %s" % (a, d, actual))
            continue
        if d == actual:
            stats["deg_exact"] += 1
        # tiling
        boxes = cell["boxes"]
        if not boxes:
            fail("cell %s: nonzero V but no boxes" % (a,))
            continue
        bx = []
        for b in boxes:
            B = [(rat(lo), rat(hi)) for lo, hi in b["box"]]
            if len(B) != 3 or any(not (0 <= lo < hi <= 1) for lo, hi in B):
                fail("cell %s: bad box %s" % (a, B))
                continue
            bx.append((B, rat(b["min_bernstein"])))
        vol = Fraction(0)
        for B, _ in bx:
            v = Fraction(1)
            for lo, hi in B:
                v *= hi - lo
            vol += v
        if vol != 1:
            fail("cell %s: box volumes sum to %s" % (a, vol))
        for x in range(len(bx)):
            for y in range(x + 1, len(bx)):
                A, Bb = bx[x][0], bx[y][0]
                if all(max(A[t][0], Bb[t][0]) < min(A[t][1], Bb[t][1]) for t in range(3)):
                    fail("cell %s: boxes %d,%d overlap" % (a, x, y))
        # Bernstein
        for B, mb in bx:
            stats["boxes"] += 1
            C = substitute_box(Q, B)
            m = bernstein_min(C, d)
            if m != mb:
                fail("cell %s box %s: min Bernstein %s != claimed %s" % (a, B, m, mb))
            if m < 0:
                fail("cell %s box %s: negative Bernstein coefficient %s" % (a, B, m))
    if sorted(seen) != expected:
        fail("cells are not exactly the 56 nondecreasing triples in {0..5}^3 (got %d, distinct %d)"
             % (len(seen), len(set(seen))))

    # ---- independent sanity of the statement itself (small range) ----
    N = 40
    E = [[0] * (N + 5) for _ in range(N + 5)]
    E[0][0] = 1
    for n in range(1, N + 5):
        for k in range(0, n + 1):
            E[n][k] = (k + 1) * E[n - 1][k] + ((n - k + 1) * E[n - 1][k - 1] if k >= 1 else 0)
    if E[3][:4] != [1, 11, 11, 1]:
        fail("Eulerian recurrence sanity")

    def S(n, c):
        m = [[E[n + i][c + j] for j in range(3)] for i in range(3)]
        return (m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
                - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
                + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]))
    sanity = 0
    for n in range(0, N):
        for c in range(0, N):
            sanity += 1
            if S(n, c) > S(n + 1, c):
                fail("statement sanity: S(%d,%d) > S(%d,%d)" % (n, c, n + 1, c))

    ok = not FAILS
    for m in FAILS[:30]:
        print("FAIL:", m)
    checked = ("theta=1/6; M_3..M_6 local pieces recomputed from B-spline recurrence and matched; "
               "%d cells (all nondecreasing triples in {0..5}^3), %d with V_a==0 verified exactly; "
               "divisor sets = pairs with a_i=a_j and exact division of V_a by prod(u_j-u_i); "
               "declared degrees >= actual (%d exact); boxes tile [0,1]^3 (inside, disjoint interiors, volume 1); "
               "%d boxes: tensor Bernstein min recomputed == min_bernstein and >= 0, so Q_a>=0 on [0,1]^3; "
               "plus direct check S(n,c)<=S(n+1,c) for 0<=n,c<%d"
               % (stats["cells"], stats["zero_cells"], stats["deg_exact"], stats["boxes"], N))
    print(json.dumps({"ok": ok, "checked": checked if ok else ("FAILED: " + "; ".join(FAILS[:5]))}))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
