#!/usr/bin/env python3
"""Independent exact checker for brenti-monotone-3, run 20261215-071239-647a.

Lens: certificate check of C6 (V >= 0 on ordered triples) and of the claim that V is the
integrand the main identity C4 requires.  Standard library only, integers and Fraction only.
See VERIFIER.md (same directory) for the checklist.  Usage:

    python3 -I verify.py [path/to/bspline_V.json]

Prints one line per check, then VERIFIED (exit 0) only if every check passes.
"""
import copy
import json
import os
import sys
from fractions import Fraction as F

DEFAULT_CERT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "../../../../runs/brenti-monotone-3/20261215-071239-647a/work/cert/bspline_V.json")

# ----------------------------------------------------------------------------------------
# small exact helpers
# ----------------------------------------------------------------------------------------

def fact(n):
    r = 1
    for i in range(2, n + 1):
        r *= i
    return r


def binom(n, k):
    if k < 0 or k > n:
        return 0
    r = 1
    for i in range(k):
        r = r * (n - i) // (i + 1)
    return r


def parse_q(s):
    if not isinstance(s, str):
        raise ValueError("rational not a string: %r" % (s,))
    p, q = s.split("/")
    return F(int(p), int(q))


# univariate polynomials: lists of Fractions, lowest degree first ---------------------------

def utrim(a):
    a = list(a)
    while len(a) > 1 and a[-1] == 0:
        a.pop()
    if not a:
        a = [F(0)]
    return a


def uadd(a, b, s=1):
    n = max(len(a), len(b))
    return utrim([(a[i] if i < len(a) else 0) + s * (b[i] if i < len(b) else 0)
                  for i in range(n)])


def umul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b):
                r[i + j] += x * y
    return utrim(r)


def uscale(a, c):
    return utrim([c * x for x in a])


def uantider(a):
    return utrim([F(0)] + [F(x) / (m + 1) for m, x in enumerate(a)])


def ueval(a, x):
    r = F(0)
    for c in reversed(a):
        r = r * x + c
    return r


def ucompose_affine(a, s, t):
    """a(s + t*u) as a polynomial in u."""
    r = [F(0)]
    lin = [F(s), F(t)]
    pw = [F(1)]
    for c in a:
        r = uadd(r, uscale(pw, c))
        pw = umul(pw, lin)
    return r


def uiszero(a):
    return all(x == 0 for x in a)


# trivariate polynomials: dict {(e0,e1,e2): Fraction} -------------------------------------

def pclean(p):
    return {k: v for k, v in p.items() if v != 0}


def padd(p, q, s=1):
    r = dict(p)
    for k, v in q.items():
        r[k] = r.get(k, 0) + s * v
    return pclean(r)


def pmul(p, q):
    r = {}
    for (a0, a1, a2), x in p.items():
        for (b0, b1, b2), y in q.items():
            k = (a0 + b0, a1 + b1, a2 + b2)
            r[k] = r.get(k, 0) + x * y
    return pclean(r)


def pscale(p, c):
    return pclean({k: c * v for k, v in p.items()})


def pdeg(p):
    d = [0, 0, 0]
    for k in p:
        for i in range(3):
            d[i] = max(d[i], k[i])
    return d


def pvar(i):
    e = [0, 0, 0]
    e[i] = 1
    return {tuple(e): F(1)}


def pdiv_linear(p, j, i):
    """Exact division of p by (u_j - u_i); returns (quotient, remainder)."""
    R = dict(p)
    Q = {}
    while True:
        R = pclean(R)
        cand = [k for k in R if k[j] > 0]
        if not cand:
            return Q, R
        k = max(cand, key=lambda e: (e[j], e))
        c = R[k]
        t = list(k)
        t[j] -= 1
        t = tuple(t)
        Q[t] = Q.get(t, 0) + c
        # R -= c * u^t * (u_j - u_i)
        R[k] = R.get(k, 0) - c
        ti = list(t)
        ti[i] += 1
        ti = tuple(ti)
        R[ti] = R.get(ti, 0) + c


PERMS = [((0, 1, 2), 1), ((1, 2, 0), 1), ((2, 0, 1), 1),
         ((0, 2, 1), -1), ((2, 1, 0), -1), ((1, 0, 2), -1)]


def det_cols(cols):
    """det[A_{i,k}] where column k is a list of 3 univariate polys in u_k."""
    res = {}
    for perm, sg in PERMS:
        f0, f1, f2 = cols[0][perm[0]], cols[1][perm[1]], cols[2][perm[2]]
        for i, c0 in enumerate(f0):
            if c0 == 0:
                continue
            for j, c1 in enumerate(f1):
                if c1 == 0:
                    continue
                c01 = c0 * c1
                for k, c2 in enumerate(f2):
                    if c2 == 0:
                        continue
                    key = (i, j, k)
                    res[key] = res.get(key, 0) + sg * c01 * c2
    return pclean(res)


def det3_int(a, b, c, d, e, f, g, h, i):
    # cofactor expansion along the first row, exactly as in Statement.lean
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


# ----------------------------------------------------------------------------------------
# B-splines from the convolution definition (not Irwin-Hall)
# ----------------------------------------------------------------------------------------

_MP = {}


def Mpiece(q, a):
    """Polynomial u -> M_q(a+u) on [0,1) (closed [0,1] for q>=2 by continuity)."""
    key = (q, a)
    if key in _MP:
        return _MP[key]
    if q == 1:
        r = [F(1)] if a == 0 else [F(0)]
    else:
        Pa = uantider(Mpiece(q - 1, a))
        Pm = uantider(Mpiece(q - 1, a - 1))
        # M_q(a+u) = int_{a-1+u}^{a} M_{q-1} + int_a^{a+u} M_{q-1}
        r = uadd(uadd(Pa, [ueval(Pm, 1)]), Pm, -1)
    _MP[key] = r
    return r


def irwin_hall_piece(q, a):
    r = [F(0)]
    for j in range(0, a + 1):
        r = uadd(r, uscale(ucompose_affine([F(0)] * (q - 1) + [F(1)], a - j, 1),
                           F((-1) ** j * binom(q, j))))
    return uscale(r, F(1, fact(q - 1)))


_LP = {}


def Lpiece(m, a):
    """Polynomial u -> (l * M_m)(a+u), l(s) = s 1_[0,1](s), by direct convolution."""
    key = (m, a)
    if key in _LP:
        return _LP[key]
    # bivariate {(alpha, beta): c} in (u, s)
    def biv_from(p_shifted):
        # p_shifted(x) composed with x = u - s
        out = {}
        for mdeg, c in enumerate(p_shifted):
            if c == 0:
                continue
            for l in range(mdeg + 1):
                k = (mdeg - l, l)
                out[k] = out.get(k, 0) + c * binom(mdeg, l) * (-1) ** l
        return out
    res = [F(0)]
    # s in [0,u]: M_m(a+u-s) = p_a(u-s)
    b1 = biv_from(Mpiece(m, a))
    for (al, be), c in b1.items():
        # int_0^u s^{be+1} u^al ds = u^{al+be+2}/(be+2)
        t = [F(0)] * (al + be + 3)
        t[al + be + 2] = c / (be + 2)
        res = uadd(res, t)
    # s in [u,1]: M_m(a+u-s) = p_{a-1}(1+u-s)
    b2 = biv_from(ucompose_affine(Mpiece(m, a - 1), 1, 1))
    for (al, be), c in b2.items():
        # int_u^1 s^{be+1} u^al ds = (u^al - u^{al+be+2})/(be+2)
        t = [F(0)] * (al + be + 3)
        t[al] += c / (be + 2)
        t[al + be + 2] -= c / (be + 2)
        res = uadd(res, t)
    _LP[key] = utrim(res)
    return _LP[key]


# ----------------------------------------------------------------------------------------
# V on a unit cell
# ----------------------------------------------------------------------------------------

def Vcell(a, lam=F(1, 6), variant="author"):
    """V_a(u) = det[M_{4+i}(a_k+u_k)] - lam * det[second matrix]."""
    c1, c2 = [], []
    for k in range(3):
        c1.append([Mpiece(4 + i, a[k]) for i in range(3)])
        col = []
        for i in range(3):
            if variant == "author":
                col.append(uscale(umul([F(a[k]), F(1)], Mpiece(3 + i, a[k])), F(1, 3 + i)))
            elif variant == "convolution":
                col.append(Lpiece(2 + i, a[k]))
            elif variant == "bad-denominator":
                col.append(uscale(umul([F(a[k]), F(1)], Mpiece(3 + i, a[k])), F(1, 4 + i)))
            else:
                raise ValueError(variant)
        c2.append(col)
    return padd(det_cols(c1), pscale(det_cols(c2), lam), -1)


def ordered_cells(lo, hi):
    return [(x, y, z) for x in range(lo, hi + 1) for y in range(x, hi + 1)
            for z in range(y, hi + 1)]


def equal_pairs(a):
    return [(i, j) for i in range(3) for j in range(i + 1, 3) if a[i] == a[j]]


# ----------------------------------------------------------------------------------------
# Bernstein machinery
# ----------------------------------------------------------------------------------------

def substitute_box(p, box):
    """p(lo + h v) as a polynomial in v (box = [(lo,hi)]*3)."""
    exps = [{} for _ in range(3)]
    d = pdeg(p)
    for k in range(3):
        lo, hi = box[k]
        h = hi - lo
        for e in range(d[k] + 1):
            exps[k][e] = [binom(e, l) * lo ** (e - l) * h ** l for l in range(e + 1)]
    out = {}
    for (e0, e1, e2), c in p.items():
        x0, x1, x2 = exps[0][e0], exps[1][e1], exps[2][e2]
        for l0, y0 in enumerate(x0):
            if y0 == 0:
                continue
            cy0 = c * y0
            for l1, y1 in enumerate(x1):
                if y1 == 0:
                    continue
                cy01 = cy0 * y1
                for l2, y2 in enumerate(x2):
                    if y2 == 0:
                        continue
                    k = (l0, l1, l2)
                    out[k] = out.get(k, 0) + cy01 * y2
    return out


def bernstein(pv, d):
    """Tensor Bernstein coefficients of degree d of the polynomial pv (in v on [0,1]^3)."""
    arr = {}
    for I in pv:
        for k in range(3):
            if I[k] > d[k]:
                raise ValueError("degree exceeds declared degree")
    for i0 in range(d[0] + 1):
        for i1 in range(d[1] + 1):
            for i2 in range(d[2] + 1):
                arr[(i0, i1, i2)] = F(pv.get((i0, i1, i2), 0))
    for ax in range(3):
        new = {}
        dk = d[ax]
        for J in arr:
            s = F(0)
            for i in range(J[ax] + 1):
                I = list(J)
                I[ax] = i
                v = arr[tuple(I)]
                if v:
                    s += v * F(binom(J[ax], i), binom(dk, i))
            new[J] = s
        arr = new
    return arr


def prove_nonneg(p, d=None, max_depth=7, box=None):
    """Adaptive octree Bernstein proof that p >= 0 on box (default [0,1]^3).
    Returns (status, info): status in {'ok','negative','undecided'}."""
    if d is None:
        d = pdeg(p)
    if box is None:
        box = [(F(0), F(1))] * 3
    stack = [(box, 0)]
    nboxes = 0
    worst = None
    while stack:
        bx, depth = stack.pop()
        b = bernstein(substitute_box(p, bx), d)
        m = min(b.values())
        if m >= 0:
            nboxes += 1
            worst = m if worst is None else min(worst, m)
            continue
        # corner coefficients equal the values at the corners
        for J in [(x, y, z) for x in (0, d[0]) for y in (0, d[1]) for z in (0, d[2])]:
            if b[J] < 0:
                pt = tuple(bx[k][0] if J[k] == 0 else bx[k][1] for k in range(3))
                return "negative", (pt, b[J])
        if depth >= max_depth:
            return "undecided", (bx, m)
        mids = [(lo + hi) / 2 for lo, hi in bx]
        for s0 in (0, 1):
            for s1 in (0, 1):
                for s2 in (0, 1):
                    sub = []
                    for k, s in enumerate((s0, s1, s2)):
                        lo, hi = bx[k]
                        sub.append((lo, mids[k]) if s == 0 else (mids[k], hi))
                    stack.append((sub, depth + 1))
    return "ok", (nboxes, worst)


def collapse(p, a):
    """Compose V_a with the collapsed map phi_a: [0,1]^3 -> ordered part of the cell."""
    e01, e12 = a[0] == a[1], a[1] == a[2]
    out = {}
    for (e0, e1, e2), c in p.items():
        if e01 and e12:      # u0=w0 w1 w2, u1=w1 w2, u2=w2
            k = (e0, e0 + e1, e0 + e1 + e2)
        elif e01:            # u0=w0 w1, u1=w1, u2=w2
            k = (e0, e0 + e1, e2)
        elif e12:            # u1=w1 w2, u2=w2, u0=w0
            k = (e0, e1, e1 + e2)
        else:
            k = (e0, e1, e2)
        out[k] = out.get(k, 0) + c
    return pclean(out)


def peval(p, pt):
    return sum(c * pt[0] ** k[0] * pt[1] ** k[1] * pt[2] ** k[2] for k, c in p.items())


# ----------------------------------------------------------------------------------------
# Eulerian numbers and S as in Statement.lean
# ----------------------------------------------------------------------------------------

def E_table(nmax, kmax):
    E = [[0] * (kmax + 2) for _ in range(nmax + 1)]
    E[0][0] = 1
    for n in range(nmax):
        E[n + 1][0] = E[n][0]
        for k in range(kmax + 1):
            coef = n + 1 - k if n + 1 - k > 0 else 0   # Nat truncated subtraction
            E[n + 1][k + 1] = (k + 2) * E[n][k + 1] + coef * E[n][k]
    return E


def S_of(E, n, c):
    g = lambda i, j: E[n + i][c + j]
    return det3_int(g(0, 0), g(0, 1), g(0, 2), g(1, 0), g(1, 1), g(1, 2),
                    g(2, 0), g(2, 1), g(2, 2))


# ----------------------------------------------------------------------------------------
# certificate replay (K6)
# ----------------------------------------------------------------------------------------

_VC = {}


def Vcell_cached(a):
    if a not in _VC:
        _VC[a] = Vcell(a)
    return _VC[a]


def replay(cert, lam_expected=F(1, 6)):
    """Return (ok, message, stats)."""
    try:
        if parse_q(cert["theta"]) != lam_expected:
            return False, "theta is %s, expected 1/6" % cert["theta"], None
        pcs = cert["bspline_pieces_local"]
        for q in range(3, 7):
            for a in range(q):
                got = utrim([parse_q(x) for x in pcs[str(q)][str(a)]])
                if got != Mpiece(q, a):
                    return False, "bspline piece q=%d a=%d differs" % (q, a), None
        cells = cert["cells"]
        seen = [tuple(c["cell"]) for c in cells]
        if sorted(seen) != sorted(ordered_cells(0, 5)) or len(seen) != len(set(seen)):
            return False, "cell list is not exactly the 56 ordered cells of {0..5}^3", None
        nbox = 0
        nzero = 0
        posmin = None
        for c in cells:
            a = tuple(c["cell"])
            divs = sorted(tuple(x) for x in c["divisors"])
            if divs != sorted(equal_pairs(a)) or len(divs) != len(c["divisors"]):
                return False, "cell %s: divisors %s != equal pairs" % (a, divs), None
            V = Vcell_cached(a)
            isz = (len(V) == 0)
            if bool(c["zero"]) != isz:
                return False, "cell %s: zero flag %s but V==0 is %s" % (a, c["zero"], isz), None
            if isz:
                if c["boxes"] or list(c["degrees"]) != [0, 0, 0]:
                    return False, "cell %s: zero cell with boxes/degrees" % (a,), None
                nzero += 1
                continue
            Q = V
            prod = {(0, 0, 0): F(1)}
            for (i, j) in divs:
                Q, R = pdiv_linear(Q, j, i)
                if R:
                    return False, "cell %s: (u%d-u%d) does not divide" % (a, j, i), None
                prod = pmul(prod, padd(pvar(j), pvar(i), -1))
            if pmul(Q, prod) != V:
                return False, "cell %s: Q*prod != V" % (a,), None
            d = pdeg(Q)
            if list(c["degrees"]) != d:
                return False, "cell %s: degrees %s != %s" % (a, c["degrees"], d), None
            boxes = []
            for b in c["boxes"]:
                bx = [(parse_q(lo), parse_q(hi)) for lo, hi in b["box"]]
                if len(bx) != 3 or any(not (0 <= lo < hi <= 1) for lo, hi in bx):
                    return False, "cell %s: box out of range %s" % (a, b["box"]), None
                boxes.append((bx, parse_q(b["min_bernstein"])))
            vol = F(0)
            for bx, _ in boxes:
                v = F(1)
                for lo, hi in bx:
                    v *= hi - lo
                vol += v
            if vol != 1:
                return False, "cell %s: box volumes sum to %s" % (a, vol), None
            for x in range(len(boxes)):
                for y in range(x + 1, len(boxes)):
                    A, B = boxes[x][0], boxes[y][0]
                    if all(max(A[k][0], B[k][0]) < min(A[k][1], B[k][1]) for k in range(3)):
                        return False, "cell %s: boxes %d,%d overlap" % (a, x, y), None
            for bx, mclaim in boxes:
                bc = bernstein(substitute_box(Q, bx), d)
                m = min(bc.values())
                if m != mclaim:
                    return False, "cell %s box %s: min Bernstein %s != claimed %s" % (
                        a, bx, m, mclaim), None
                if m < 0:
                    return False, "cell %s: negative Bernstein min %s" % (a, m), None
                if m > 0:
                    posmin = m if posmin is None else min(posmin, m)
                nbox += 1
        return True, "56 cells, %d zero cells, %d boxes" % (nzero, nbox), (nzero, nbox)
    except (KeyError, ValueError, TypeError, IndexError, ZeroDivisionError) as e:
        return False, "malformed certificate: %r" % (e,), None


# ----------------------------------------------------------------------------------------
# K4: exact C4 identity
# ----------------------------------------------------------------------------------------

def integrate_ordered(p, a):
    e01, e12 = a[0] == a[1], a[1] == a[2]
    tot = F(0)
    for (x, y, z), c in p.items():
        if e01 and e12:
            w = F(1, (x + 1) * (x + y + 2) * (x + y + z + 3))
        elif e01:
            w = F(1, (x + 1) * (x + y + 2) * (z + 1))
        elif e12:
            w = F(1, (x + 1) * (y + 1) * (y + z + 2))
        else:
            w = F(1, (x + 1) * (y + 1) * (z + 1))
        tot += c * w
    return tot


def Dcell(n, c, a):
    r = n - 1
    cols = []
    for k in range(3):
        col = []
        for j in range(3):
            xj = c + 1 + j
            # M_r(x_j - a_k - u_k) = piece (x_j - a_k - 1) at (1 - u_k)
            col.append(ucompose_affine(Mpiece(r, xj - a[k] - 1), 1, -1))
        cols.append(col)
    return det_cols(cols)


def c4_integral(n, c, Vfun):
    lo = min(-1, c + 1 - (n - 1) - 1)
    hi = max(7, c + 4)
    tot = F(0)
    for a in ordered_cells(lo, hi):
        D = Dcell(n, c, a)
        if not D:
            continue
        V = Vfun(a)
        if not V:
            continue
        tot += integrate_ordered(pmul(D, V), a)
    return tot


# ----------------------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------------------

RESULTS = []


def report(name, ok, msg):
    RESULTS.append(ok)
    print("%s %s: %s" % ("PASS" if ok else "FAIL", name, msg), flush=True)


def main():
    cert_path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_CERT
    with open(cert_path) as fh:
        cert = json.load(fh)
    quick = os.environ.get("VERIFY_QUICK") == "1"

    # K1 ------------------------------------------------------------------------------
    E = E_table(130, 130)
    ok = True
    for N in range(0, 31):
        for k in range(0, N + 4):
            if E[N][k] != fact(N + 1) * ueval(Mpiece(N + 2, k + 1), 0):
                ok = False
    ok_ih = all(Mpiece(q, a) == irwin_hall_piece(q, a) for q in range(1, 13) for a in range(q))
    ok_cont = all(ueval(Mpiece(q, a), 1) == ueval(Mpiece(q, a + 1), 0)
                  for q in range(2, 13) for a in range(-2, q + 2))
    ok_ih = ok_ih and ok_cont
    rows = [[E[n][k] for k in range(n + 1)] for n in range(4)]
    ok_rows = rows == [[1], [1, 1], [1, 4, 1], [1, 11, 11, 1]]
    report("K1 C1 E(N,k)=(N+1)!M_{N+2}(k+1), N<=30, k<=N+3; Irwin-Hall and continuity "
           "q<=12; first rows",
           ok and ok_ih and ok_rows, "E-match=%s IH-match=%s rows=%s" % (ok, ok_ih, ok_rows))

    # K2 ------------------------------------------------------------------------------
    ok = True
    for q in range(2, 13):
        for a in range(-2, q + 2):
            lhs = umul([F(a), F(1)], Mpiece(q, a))
            rhs = uscale(Lpiece(q - 1, a), F(q))
            if lhs != rhs:
                ok = False
                print("   C2 mismatch q=%d a=%d" % (q, a))
    report("K2 C2 y M_q(y) = q (l*M_{q-1})(y) on every unit cell, 2<=q<=12", ok,
           "piecewise polynomial identity")

    # K3 ------------------------------------------------------------------------------
    ok = True
    for a in [(x, y, z) for x in range(-1, 8) for y in range(-1, 8) for z in range(-1, 8)]:
        if Vcell(a, variant="author") != Vcell(a, variant="convolution"):
            ok = False
            print("   V mismatch on cell", a)
    report("K3 author's V == det[M_{4+i}] - (1/6)det[(l*M_{2+i})] on all cells {-1..7}^3",
           ok, "symbolic, 729 cells")

    # K5 ------------------------------------------------------------------------------
    ok = True
    for a in ordered_cells(-2, 8):
        if (a[0] <= -1 or a[2] >= 6) and Vcell_cached(a):
            ok = False
            print("   nonzero V outside support on", a)
    zero_pieces = all(uiszero(Mpiece(q, a)) for q in range(1, 9)
                      for a in list(range(-3, 0)) + list(range(q, q + 3)))
    report("K5 V==0 on every ordered cell with a0<=-1 or a2>=6; M_q pieces vanish off [0,q)",
           ok and zero_pieces, "support reduces the all-reals claim to ordered [0,6]^3")

    # K4 ------------------------------------------------------------------------------
    nmax = 4 if quick else 6
    ok = True
    cnt = 0
    for n in range(2, nmax + 1):
        P = fact(n + 2) * fact(n + 3) * fact(n + 4)
        for c in range(0, n + 5):
            I = c4_integral(n, c, Vcell_cached)
            lhs = 6 * S_of(E, n + 1, c) - (c + 1) * (c + 2) * (c + 3) * S_of(E, n, c)
            if F(lhs) != 6 * P * I:
                ok = False
                print("   C4 mismatch n=%d c=%d: lhs=%s rhs=%s" % (n, c, lhs, 6 * P * I))
            cnt += 1
    report("K4 C4 identity exact: 6S(n+1,c)-(c+1)(c+2)(c+3)S(n,c) = 6 prod(n+2+i)! int D V,"
           " 2<=n<=%d, 0<=c<=n+4" % nmax, ok, "%d (n,c) pairs" % cnt)

    # K6 ------------------------------------------------------------------------------
    ok, msg, _ = replay(cert)
    report("K6 certificate replay (pieces, cells, divisors, division, degrees, tiling, "
           "Bernstein mins)", ok, msg)

    # K7a -----------------------------------------------------------------------------
    ok = True
    tot = 0
    worst_pos = None
    nzero_cells = 0
    for a in ordered_cells(0, 5):
        V = Vcell_cached(a)
        if not V:
            nzero_cells += 1
            continue
        Q = V
        for (i, j) in equal_pairs(a):
            Q, R = pdiv_linear(Q, j, i)
            if R:
                ok = False
        st, info = prove_nonneg(Q)
        if st != "ok":
            ok = False
            print("   K7a cell %s: %s %s" % (a, st, info))
        else:
            tot += info[0]
    report("K7a own octree Bernstein: Q_a >= 0 on [0,1]^3 for all nonzero cells", ok,
           "%d boxes over %d nonzero cells" % (tot, 56 - nzero_cells))

    # K7b -----------------------------------------------------------------------------
    ok = True
    tot = 0
    for a in ordered_cells(0, 5):
        V = Vcell_cached(a)
        if not V:
            continue
        W = collapse(V, a)
        st, info = prove_nonneg(W, max_depth=6)
        if st != "ok":
            ok = False
            print("   K7b cell %s: %s %s" % (a, st, info))
        else:
            tot += info[0]
    report("K7b own Bernstein on collapsed coordinates: V_a >= 0 on ordered part of every "
           "cell (no division)", ok, "%d boxes" % tot)

    # K10 (supplementary; C5 is a cited theorem) --------------------------------------
    ok = True
    cnt = 0
    for n in range(2, (5 if quick else 7) + 1):
        for c in range(0, 4):
            for a in ordered_cells(c + 1 - (n - 1) - 1, c + 3):
                D = Dcell(n, c, a)
                if not D:
                    continue
                st, info = prove_nonneg(collapse(D, a), max_depth=6)
                cnt += 1
                if st != "ok":
                    ok = False
                    print("   D cell n=%d c=%d a=%s: %s %s" % (n, c, a, st, info))
    report("K10 supplementary: D_{n,c} >= 0 on ordered part of each cell, 2<=n<=%d, c<=3"
           % (5 if quick else 7), ok, "%d nonzero cells" % cnt)

    # K8 ------------------------------------------------------------------------------
    small = {(0, 0): 1, (1, 0): 23, (1, 1): 1, (2, 0): 235, (2, 1): 620, (2, 2): 1}
    ok_small = all(S_of(E, n, c) == v for (n, c), v in small.items())
    ok_tri = all(S_of(E, n, c) == 0 for n in range(0, 60) for c in range(n + 1, n + 4)) and \
        all(S_of(E, n, n) == 1 for n in range(0, 60))
    ok_main = True
    for n in range(0, 120):
        for c in range(0, 120):
            s0, s1 = S_of(E, n, c), S_of(E, n + 1, c)
            if not (0 <= s0 <= s1):
                ok_main = False
            if n >= 2 and 6 * s1 < (c + 1) * (c + 2) * (c + 3) * s0:
                ok_main = False
    report("K8 C7 small values; S(n,c)=0 (c>n), S(n,n)=1; 0<=S(n,c)<=S(n+1,c) and "
           "theta bound for n,c<120", ok_small and ok_tri and ok_main,
           "small=%s triangular=%s main=%s" % (ok_small, ok_tri, ok_main))

    # K9 negative controls ------------------------------------------------------------
    negdir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "neg")
    os.makedirs(negdir, exist_ok=True)

    def corrupt(name, fn):
        bad = copy.deepcopy(cert)
        fn(bad)
        path = os.path.join(negdir, name + ".json")
        with open(path, "w") as fh:
            json.dump(bad, fh)
        with open(path) as fh:
            bad2 = json.load(fh)
        okb, msgb, _ = replay(bad2)
        return (not okb), msgb

    def cell(bad, a):
        for c in bad["cells"]:
            if tuple(c["cell"]) == a:
                return c
        raise KeyError(a)

    def bump_min(bad):
        b = cell(bad, (1, 1, 1))["boxes"][0]
        x = parse_q(b["min_bernstein"]) + F(1, 10 ** 9)
        b["min_bernstein"] = "%d/%d" % (x.numerator, x.denominator)

    def drop_box(bad):
        cell(bad, (0, 1, 1))["boxes"].pop(1)

    def theta15(bad):
        bad["theta"] = "1/5"

    def drop_div(bad):
        cell(bad, (0, 0, 0))["divisors"].pop()

    def flip_zero(bad):
        cell(bad, (4, 4, 4))["zero"] = False

    def bad_piece(bad):
        bad["bspline_pieces_local"]["5"]["2"][0] = "12/24"

    def overlap(bad):
        # same volume, but moved so that it overlaps box 0 and leaves a gap
        cell(bad, (0, 1, 1))["boxes"][1]["box"][0] = ["1/4", "3/4"]

    def fake_whole(bad):
        c = cell(bad, (1, 1, 1))
        c["boxes"] = [{"box": [["0/1", "1/1"]] * 3, "min_bernstein": "0/1"}]

    for name, fn in [("bumped-min", bump_min), ("dropped-box", drop_box),
                     ("theta-1-5", theta15), ("dropped-divisor", drop_div),
                     ("flipped-zero", flip_zero), ("bad-piece", bad_piece),
                     ("overlapping-box", overlap), ("single-box-111", fake_whole)]:
        rej, why = corrupt(name, fn)
        report("K9 negative control: corrupted certificate '%s' rejected" % name, rej, why)

    # mathematical negative controls
    I_bad = c4_integral(2, 0, lambda a: Vcell(a, variant="bad-denominator"))
    P = fact(4) * fact(5) * fact(6)
    lhs = 6 * S_of(E, 3, 0) - 6 * S_of(E, 2, 0)
    report("K9 negative control: C4 identity rejects V with 1/(3+i) -> 1/(4+i)",
           F(lhs) != 6 * P * I_bad, "lhs=%s, 6*P*int=%s" % (lhs, 6 * P * I_bad))
    # larger constant: prover must exhibit a negative value somewhere
    lam_bad = F(1)
    found = None
    for a in ordered_cells(0, 5):
        W = collapse(Vcell(a, lam=lam_bad), a)
        if not W:
            continue
        st, info = prove_nonneg(W, max_depth=4)
        if st == "negative":
            found = (a, info)
            break
    report("K9 negative control: prover finds V with constant 1 (not 1/6) < 0 on an ordered cell",
           found is not None, "witness cell/point/value %s" % (found,))

    if all(RESULTS):
        print("VERIFIED")
        return 0
    print("NOT VERIFIED (%d of %d checks failed)" % (RESULTS.count(False), len(RESULTS)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
