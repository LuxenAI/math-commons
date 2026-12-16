#!/usr/bin/env python3
"""Blind exact verifier for the order10plus certificates (checklist: VERIFIER.md).

Written from the definitions in GLUING.md section 1, GLUING-AE.md (Theorem 7.3, Corollary 5.1,
Lemmas 3.2-3.4) and ADDENDUM.md sections 4.1-4.2. It reads only the certificate JSON files of
../certs and ../SHA256SUMS. No code of the certifier is imported or read.

Arithmetic: Python standard library only, exact int and fractions.Fraction. No floats, no math,
no numpy. `random` is used only through integer methods (randrange), to pick rational test
points. Every sign is decided on an exact integer or Fraction.

Usage (from any directory):
    python3 -I -B verify.py [--chains 10,11,12,13,14] [--jobs 2] [--secondary] [--certs DIR]

Prints one line per check, then VERIFIED (exit 0) or NOT VERIFIED (exit 1).
"""
import sys
import os
import json
import hashlib
import random
import time
import copy
import itertools
from fractions import Fraction

sys.set_int_max_str_digits(0)
sys.setrecursionlimit(10000)

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.normpath(os.path.join(HERE, "..", ".."))          # brenti-2026-12-15
CERTDIR_DEFAULT = os.path.normpath(os.path.join(HERE, "..", "certs"))
SUMS = os.path.normpath(os.path.join(HERE, "..", "SHA256SUMS"))
GLUING_AE = os.path.join(BASE, "gluing-ae", "GLUING-AE.md")
GLUING_AE_SHA = "fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a"

CHAINS_ALL = {10: 17, 11: 19, 12: 22, 13: 24, 14: 26}
QMAX = 40            # B-spline orders built: 1..QMAX (theta + r - 1 <= 39 for every chain here)

# ----------------------------------------------------------------------------------------------
# reporting
# ----------------------------------------------------------------------------------------------
RESULTS = []


def check(tag, ok, msg):
    RESULTS.append((tag, bool(ok), msg))
    print("[%s] %s: %s" % ("PASS" if ok else "FAIL", tag, msg), flush=True)
    return bool(ok)


def info(msg):
    print("       " + msg, flush=True)


# ----------------------------------------------------------------------------------------------
# integer helpers (no math module)
# ----------------------------------------------------------------------------------------------
_FACT = [1]


def fact(n):
    while len(_FACT) <= n:
        _FACT.append(_FACT[-1] * len(_FACT))
    return _FACT[n]


def binom(n, k):
    if k < 0 or k > n or n < 0:
        return 0
    return fact(n) // (fact(k) * fact(n - k))


def falling(n, r):
    out = 1
    for i in range(r):
        out *= (n - i)
    return out


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def perm_sign(p):
    p = list(p)
    s = 1
    for i in range(len(p)):
        while p[i] != i:
            j = p[i]
            p[i], p[j] = p[j], p[i]
            s = -s
    return s


def det_fraction(M):
    """Exact determinant by Gaussian elimination over Q (row pivoting on nonzero)."""
    n = len(M)
    a = [[Fraction(x) for x in row] for row in M]
    det = Fraction(1)
    for s in range(n):
        piv = None
        for i in range(s, n):
            if a[i][s] != 0:
                piv = i
                break
        if piv is None:
            return Fraction(0)
        if piv != s:
            a[s], a[piv] = a[piv], a[s]
            det = -det
        p = a[s][s]
        det *= p
        rs = a[s]
        for i in range(s + 1, n):
            f = a[i][s]
            if f != 0:
                f = f / p
                ri = a[i]
                for j in range(s + 1, n):
                    ri[j] -= f * rs[j]
    return det


def det_bareiss_int(M):
    """Exact integer determinant by Bareiss with row pivoting."""
    n = len(M)
    if n == 0:
        return 1
    a = [list(row) for row in M]
    sign = 1
    prev = 1
    for s in range(n - 1):
        if a[s][s] == 0:
            sw = None
            for i in range(s + 1, n):
                if a[i][s] != 0:
                    sw = i
                    break
            if sw is None:
                return 0
            a[s], a[sw] = a[sw], a[s]
            sign = -sign
        p = a[s][s]
        rs = a[s]
        for i in range(s + 1, n):
            ri = a[i]
            x = ri[s]
            for j in range(s + 1, n):
                ri[j] = (p * ri[j] - x * rs[j]) // prev
        prev = p
    return sign * a[n - 1][n - 1]


# ----------------------------------------------------------------------------------------------
# P. B-spline pieces, own derivation by repeated integration
# ----------------------------------------------------------------------------------------------
# PF[q][j] : Fraction coefficients (in t = x - j, 0 <= t <= 1) of the piece of M_q on [j, j+1]
# A[q][j]  : integer coefficients of (q-1)! * PF[q][j]  (length q, degree <= q-1)
PF = {}
A = {}


def _poly_eval(p, t):
    s = 0
    for c in reversed(p):
        s = s * t + c
    return s


def _integ0(p):
    """coefficients of t -> int_0^t p."""
    return [Fraction(0)] + [Fraction(c) / (l + 1) for l, c in enumerate(p)]


def build_pieces():
    if A:
        return
    PF[1] = {0: [Fraction(1)]}
    for q in range(1, QMAX):
        nxt = {}
        for j in range(0, q + 1):
            res = [Fraction(0)] * (q + 1)
            left = PF[q].get(j - 1)
            right = PF[q].get(j)
            # M_{q+1}(j+t) = int_{j-1+t}^{j} M_q + int_{j}^{j+t} M_q
            #             = [I_left(1) - I_left(t)] + I_right(t)   (local variables)
            if left is not None:
                I = _integ0(left)
                c1 = _poly_eval(I, Fraction(1))
                res[0] += c1
                for l, c in enumerate(I):
                    res[l] -= c
            if right is not None:
                I = _integ0(right)
                for l, c in enumerate(I):
                    res[l] += c
            nxt[j] = res
        PF[q + 1] = nxt
    for q in PF:
        A[q] = {}
        for j, p in PF[q].items():
            s = [c * fact(q - 1) for c in p]
            if any(x.denominator != 1 for x in s):
                raise AssertionError("(q-1)! * piece not integral at q=%d j=%d" % (q, j))
            s = [int(x) for x in s]
            assert len(s) == q
            A[q][j] = s


def piece(q, j):
    """integer piece (q-1)! M_q on [j,j+1] (zero list outside the support)."""
    return A[q].get(j, [0] * q)


def pderiv(p, r=1):
    for _ in range(r):
        p = [l * p[l] for l in range(1, len(p))]
    return p


def trunc_power_piece(q, j):
    """(q-1)! M_q(j+t) = sum_{nu<=j} (-1)^nu C(q,nu) (j-nu+t)^{q-1}, expanded in t."""
    res = [0] * q
    for nu in range(0, min(j, q) + 1):
        a = j - nu
        s = (-1) ** nu * binom(q, nu)
        for l in range(q):
            res[l] += s * binom(q - 1, l) * a ** (q - 1 - l)
    return res


def tp_value(q, x, rho=0):
    """Independent evaluator: (q-1)! * M_q^{(rho)}(x) by the truncated-power formula.
    Valid for rho <= q-2 (continuous derivative). x is a Fraction or int."""
    assert rho <= q - 2 or (rho == 0 and q == 1 and False)
    e = q - 1 - rho
    ff = falling(q - 1, rho)
    s = Fraction(0)
    for nu in range(0, q + 1):
        y = x - nu
        if y > 0:
            s += (-1) ** nu * binom(q, nu) * ff * y ** e
    return s


_CDB = {}


def coxdeboor(q, x):
    """Cox-de Boor: M_1 = 1_[0,1); (q-1) M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1)."""
    key = (q, x)
    if key in _CDB:
        return _CDB[key]
    if q == 1:
        v = Fraction(1) if 0 <= x < 1 else Fraction(0)
    else:
        v = (x * coxdeboor(q - 1, x) + (q - x) * coxdeboor(q - 1, x - 1)) / (q - 1)
    _CDB[key] = v
    return v


def mval(q, x):
    """M_q(x) from the pieces (Fraction)."""
    x = Fraction(x)
    j = x.numerator // x.denominator
    if j < 0 or j >= q:
        return Fraction(0)
    return _poly_eval(A[q][j], x - j) / fact(q - 1)


def mder(q, x, rho):
    """M_q^{(rho)}(x) from the pieces, rho <= q-2 (continuous). At a knot the right piece is used."""
    x = Fraction(x)
    j = x.numerator // x.denominator
    if j < 0 or j >= q:
        return Fraction(0)
    return _poly_eval(pderiv(A[q][j], rho), x - j) / fact(q - 1)


def check_primitives():
    build_pieces()
    ok = all(len(A[q]) == q for q in A)
    check("P1", ok, "pieces of M_q by repeated integration for q <= %d; (q-1)!*piece integral (%d pieces)"
          % (QMAX, sum(len(A[q]) for q in A)))
    bad = 0
    n = 0
    for q in range(1, QMAX + 1):
        for j in range(q):
            n += 1
            if A[q][j] != trunc_power_piece(q, j):
                bad += 1
    check("P2", bad == 0, "integration pieces == truncated-power expansion: %d pieces, %d mismatches" % (n, bad))
    bad = 0
    cases = 0
    jumps = 0
    for q in range(2, QMAX + 1):
        for knot in range(0, q + 1):
            L = A[q].get(knot - 1)
            R = A[q].get(knot)
            for rho in range(0, q):
                lv = _poly_eval(pderiv(L, rho), 1) if L is not None else 0
                rv = (fact(rho) * R[rho] if rho < len(R) else 0) if R is not None else 0
                if rho <= q - 2:
                    cases += 1
                    if lv != rv:
                        bad += 1
                elif lv != rv:
                    jumps += 1
    check("P3", bad == 0, "C^{q-2} smoothness at every knot 0..q, q <= %d: %d cases, %d mismatches "
          "(order q-1 jumps seen: %d)" % (QMAX, cases, bad, jumps))
    rng = random.Random(20261216)
    bad = 0
    tests = 0
    for q in range(1, QMAX + 1):
        for _ in range(6):
            x = Fraction(rng.randrange(-64, 64 * (q + 1)), 64 + rng.randrange(0, 3) * 7)
            tests += 1
            v1 = coxdeboor(q, x)
            v2 = mval(q, x)
            v3 = tp_value(q, x) / fact(q - 1) if q >= 2 else v1
            if not (v1 == v2 == v3):
                bad += 1
    check("P4", bad == 0, "pieces == Cox-de Boor == truncated powers at %d random rational points, %d bad"
          % (tests, bad))


# ----------------------------------------------------------------------------------------------
# A. ECT items: exact Wronskian polynomials per piece, scaled Bernstein coefficients
# ----------------------------------------------------------------------------------------------
# On the piece [j, j+1] (t = x - j), with integer pieces a_i := (b+i-1)! M_{b+i}, the scaled
# Wronskian  Wt_k(t) := det[a_i^{(rho)}(t)]_{rho,i<k} = (prod_{i<k} (b+i-1)!) W_k(j+t)
# is a polynomial of degree <= D_k = k(b-1). Entry (rho,i) has formal degree b+i-1-rho, which is
# of the form alpha_i - beta_rho, so homogenising every entry with (1+u) gives
#     det[(1+u)^{b+i-1-rho} a_i^{(rho)}(u/(1+u))] = (1+u)^{D_k} Wt_k(u/(1+u)) = sum_i beta_i u^i,
# and sum_i beta_i t^i (1-t)^{D_k-i} = Wt_k(t): beta_i = C(D_k,i) * (Bernstein coefficient i).
# beta_0 = Wt_k(0), beta_{D_k} = Wt_k(1). The k x k leading principal minors of the kmax x kmax
# matrix give every k at once (Bareiss without pivoting; fallback with pivoting at a zero pivot).


def _homog(coeffs, d, u):
    """sum_l c_l u^l (1+u)^{d-l}  (homogeneous Horner)."""
    n = len(coeffs) - 1
    while n > d:
        assert coeffs[n] == 0
        n -= 1
    Y = 1 + u
    h = 0
    yp = [1]
    for _ in range(d):
        yp.append(yp[-1] * Y)
    for l in range(d, -1, -1):
        c = coeffs[l] if l <= n else 0
        h = h * u + c * yp[d - l]
    return h


def leading_minors(M):
    n = len(M)
    a = [list(row) for row in M]
    out = []
    prev = 1
    for s in range(n):
        piv = a[s][s]
        out.append(piv)
        if s == n - 1:
            break
        if piv == 0:
            # fallback: remaining leading minors one by one, with pivoting
            for k in range(s + 2, n + 1):
                out.append(det_bareiss_int([row[:k] for row in M[:k]]))
            return out
        rs = a[s]
        for i in range(s + 1, n):
            ri = a[i]
            x = ri[s]
            for jj in range(s + 1, n):
                ri[jj] = (piv * ri[jj] - x * rs[jj]) // prev
        prev = piv
    return out


def interp_integer_nodes(y):
    """Polynomial (integer coefficients asserted) through (u, y[u]), u = 0..len(y)-1.
    Newton forward differences; Delta^n y_0 must be divisible by n!."""
    D = len(y) - 1
    diffs = []
    cur = list(y)
    for n in range(D + 1):
        diffs.append(cur[0])
        cur = [cur[i + 1] - cur[i] for i in range(len(cur) - 1)]
    e = []
    for n, dv in enumerate(diffs):
        q, r = divmod(dv, fact(n))
        if r != 0:
            raise AssertionError("forward difference not divisible by n!")
        e.append(q)
    q = [e[D]]
    for n in range(D - 1, -1, -1):
        new = [0] * (len(q) + 1)
        for i, c in enumerate(q):
            new[i + 1] += c
            new[i] -= n * c
        new[0] += e[n]
        q = new
    return q


def wr_piece(b, kmax, j, full=False, seed=0):
    """Exact Wronskians W_1..W_kmax of (M_b, ..., M_{b+kmax-1}) on [j, j+1].
    Returns {k: summary}; summary has D, neg, pos, beta0, betaD (and beta if full).
    Validates: divisibility (inside interp), an extra node, and an independent direct
    Fraction evaluation at a random rational point of the open piece (truncated powers)."""
    build_pieces()
    Mp = []
    for rho in range(kmax):
        row = []
        for i in range(kmax):
            row.append((pderiv(piece(b + i, j), rho), b + i - 1 - rho))
        Mp.append(row)
    Dmax = kmax * (b - 1)
    vals = []
    for u in range(Dmax + 2):
        Mu = [[_homog(p, d, u) for (p, d) in row] for row in Mp]
        vals.append(leading_minors(Mu))
    out = {}
    betas = {}
    for k in range(1, kmax + 1):
        Dk = k * (b - 1)
        beta = interp_integer_nodes([vals[u][k - 1] for u in range(Dk + 1)])
        assert len(beta) == Dk + 1
        u = Dk + 1
        v = 0
        for c in reversed(beta):
            v = v * u + c
        if v != vals[u][k - 1]:
            raise AssertionError("extra node mismatch b=%d k=%d j=%d" % (b, k, j))
        betas[k] = beta
        s = {"D": Dk, "neg": sum(1 for c in beta if c < 0), "pos": sum(1 for c in beta if c > 0),
             "beta0": beta[0], "betaD": beta[Dk]}
        if full:
            s["beta"] = beta
        out[k] = s
    # independent direct evaluation at a random interior rational point
    rng = random.Random(1000003 * b + 1009 * j + 7 * kmax + seed)
    for attempt in range(10):
        t = Fraction(rng.randrange(1, 1 << 16), 1 << 16)
        x = j + t
        F = [[tp_value(b + i, x, rho) for i in range(kmax)] for rho in range(kmax)]
        # leading minors by elimination without pivoting
        a = [row[:] for row in F]
        piv = []
        okp = True
        for s_ in range(kmax):
            p = a[s_][s_]
            if p == 0:
                okp = False
                break
            piv.append(p)
            for i in range(s_ + 1, kmax):
                f = a[i][s_] / p
                if f != 0:
                    for jj in range(s_ + 1, kmax):
                        a[i][jj] -= f * a[s_][jj]
        if not okp:
            continue
        lm = Fraction(1)
        for k in range(1, kmax + 1):
            lm *= piv[k - 1]
            beta = betas[k]
            Dk = k * (b - 1)
            # sum beta_i t^i (1-t)^{D-i} = (1-t)^D * sum beta_i w^i, w = t/(1-t)
            w = t / (1 - t)
            v = Fraction(0)
            for c in reversed(beta):
                v = v * w + c
            v *= (1 - t) ** Dk
            if v != lm:
                raise AssertionError("direct evaluation mismatch b=%d k=%d j=%d" % (b, k, j))
        break
    else:
        raise AssertionError("no admissible random point b=%d j=%d" % (b, j))
    return out


def _wr_task(args):
    b, kmax, j = args
    try:
        return (b, j, wr_piece(b, kmax, j), None)
    except Exception as ex:          # reported as a failure, never swallowed silently
        return (b, j, None, repr(ex))


def decasteljau_half(c):
    left = []
    right = []
    cur = list(c)
    while len(cur) > 1:
        left.append(cur[0])
        right.append(cur[-1])
        cur = [(cur[i] + cur[i + 1]) / 2 for i in range(len(cur) - 1)]
    left.append(cur[0])
    right.append(cur[0])
    right.reverse()
    return left, right


def check_code(beta, D, code):
    """Follow a preorder subdivision code ('1' split at midpoint, '0' leaf) on [0,1].
    Returns (positive_on_open_piece, leaves, maxlevel) or raises ValueError if malformed."""
    bern = [Fraction(beta[i], binom(D, i)) for i in range(D + 1)]
    state = {"pos": 0, "leaves": 0, "maxlevel": 0, "ok": True}

    def rec(coeffs, level):
        if state["pos"] >= len(code):
            raise ValueError("code too short")
        ch = code[state["pos"]]
        state["pos"] += 1
        if ch == "0":
            state["leaves"] += 1
            state["maxlevel"] = max(state["maxlevel"], level)
            if not (all(c >= 0 for c in coeffs) and any(c > 0 for c in coeffs)):
                state["ok"] = False
        elif ch == "1":
            if level >= 40:
                raise ValueError("code too deep")
            left, right = decasteljau_half(coeffs)
            if not left[-1] > 0:            # value at the split point
                state["ok"] = False
            rec(left, level + 1)
            rec(right, level + 1)
        else:
            raise ValueError("bad character in code")

    rec(bern, 0)
    if state["pos"] != len(code):
        raise ValueError("trailing characters in code")
    return state["ok"], state["leaves"], state["maxlevel"]


PIECE_KEYS_J0 = {"bernstein_code", "bernstein_leaves", "bernstein_maxlevel", "bernstein_ok", "degree", "j",
                 "piece_ok"}
PIECE_KEYS = PIECE_KEYS_J0 | {"knot_equal", "knot_sign"}


def check_ect_cert(cert, r, theta, WR, full_cache):
    """Compare an ECT certificate with the recomputation WR[(b,j)][k]. Returns (failures, stats)."""
    fails = []
    st = {"items": 0, "wronskians": 0, "pieces": 0, "leaves": 0, "splits": 0, "knots": 0, "maxdeg": 0}

    def F(msg):
        fails.append(msg)

    try:
        if cert.get("r") != r or cert.get("theta") != theta:
            F("r/theta mismatch")
        if not theta >= r + 1:
            F("theta < r+1")
        stages = [{"b": theta + r - mu, "mu": mu} for mu in range(2, r + 1)]
        if cert.get("stages") != stages:
            F("stages list differs from (mu, theta+r-mu), mu=2..r")
        items = cert.get("items")
        if not isinstance(items, list) or [(it.get("mu"), it.get("b")) for it in items] != \
                [(mu, theta + r - mu) for mu in range(2, r + 1)]:
            F("item list differs from (A_mu), mu = 2..r")
            return fails, st
        maxlevel_cert = cert.get("maxlevel")
        all_pass = True
        for it in items:
            mu, b = it["mu"], it["b"]
            st["items"] += 1
            if it.get("item") != "ECT" or not b >= mu + 1:
                F("bad item header %r" % ((mu, b),))
            ws = it.get("wronskians")
            if not isinstance(ws, list) or [w.get("k") for w in ws] != list(range(1, mu + 1)):
                F("ECT(%d,%d): Wronskian list is not k=1..mu" % (mu, b))
                all_pass = False
                continue
            item_leaves = 0
            item_ok = True
            for w in ws:
                k = w["k"]
                st["wronskians"] += 1
                ps = w.get("pieces")
                if not isinstance(ps, list) or [p.get("j") for p in ps] != list(range(b)):
                    F("ECT(%d,%d) k=%d: pieces are not j=0..b-1" % (mu, b, k))
                    item_ok = False
                    continue
                w_leaves = 0
                w_ok = True
                for p in ps:
                    j = p["j"]
                    st["pieces"] += 1
                    keys = set(p.keys())
                    if keys != (PIECE_KEYS if j >= 1 else PIECE_KEYS_J0):
                        F("ECT(%d,%d) k=%d j=%d: unexpected fields %s" % (mu, b, k, j, sorted(keys)))
                        w_ok = False
                        continue
                    s = WR[(b, j)][k]
                    D = s["D"]
                    st["maxdeg"] = max(st["maxdeg"], D)
                    if p["degree"] != D:
                        F("ECT(%d,%d) k=%d j=%d: degree %r != k(b-1) = %d" % (mu, b, k, j, p["degree"], D))
                        w_ok = False
                    code = p["bernstein_code"]
                    try:
                        if code == "0":
                            bok, nl, ml = (s["neg"] == 0 and s["pos"] > 0), 1, 0
                        else:
                            key = (b, k, j)
                            if key not in full_cache:
                                full_cache[key] = wr_piece(b, k, j, full=True)[k]["beta"]
                            bok, nl, ml = check_code(full_cache[key], D, code)
                            st["splits"] += 1
                    except ValueError as ex:
                        F("ECT(%d,%d) k=%d j=%d: malformed code (%s)" % (mu, b, k, j, ex))
                        w_ok = False
                        continue
                    if not bok:
                        F("ECT(%d,%d) k=%d j=%d: Bernstein leaf test fails on recomputed W_k" % (mu, b, k, j))
                    if p["bernstein_leaves"] != nl or p["bernstein_maxlevel"] != ml:
                        F("ECT(%d,%d) k=%d j=%d: leaves/maxlevel fields inconsistent with code" % (mu, b, k, j))
                        w_ok = False
                    if not (isinstance(maxlevel_cert, int) and ml <= maxlevel_cert):
                        F("maxlevel exceeded")
                        w_ok = False
                    if p["bernstein_ok"] is not True or bok is not True:
                        w_ok = False
                    knot_ok = True
                    if j >= 1:
                        st["knots"] += 1
                        left = WR[(b, j - 1)][k]["betaD"]
                        right = s["beta0"]
                        eq = (left == right)
                        sg = (right > 0) - (right < 0)
                        if p["knot_equal"] is not True or not eq:
                            F("ECT(%d,%d) k=%d knot %d: one-sided values differ" % (mu, b, k, j))
                            knot_ok = False
                        if p["knot_sign"] != 1 or sg != 1:
                            F("ECT(%d,%d) k=%d knot %d: knot value not > 0 (recomputed sign %d, cert %r)"
                              % (mu, b, k, j, sg, p["knot_sign"]))
                            knot_ok = False
                    if p["piece_ok"] is not True or not (bok and knot_ok):
                        w_ok = False
                    w_leaves += nl
                if w.get("leaves") != w_leaves:
                    F("ECT(%d,%d) k=%d: leaves total %r != %d" % (mu, b, k, w.get("leaves"), w_leaves))
                    w_ok = False
                if w.get("pass") is not True or not w_ok:
                    w_ok = False
                    F("ECT(%d,%d) k=%d: Wronskian not certified" % (mu, b, k))
                item_ok = item_ok and w_ok
                item_leaves += w_leaves
            st["leaves"] += item_leaves
            if it.get("leaves") != item_leaves:
                F("ECT(%d,%d): item leaves %r != %d" % (mu, b, it.get("leaves"), item_leaves))
                item_ok = False
            if it.get("pass") is not True or not item_ok:
                F("ECT(%d,%d): item not certified" % (mu, b))
                item_ok = False
            all_pass = all_pass and item_ok
        if cert.get("pass") is not True or not all_pass:
            F("certificate not passing")
    except (KeyError, TypeError) as ex:
        F("malformed certificate (%r)" % (ex,))
    return fails, st


# ----------------------------------------------------------------------------------------------
# C. The (C_ae) gate: cells of D, recipe points, exact H
# ----------------------------------------------------------------------------------------------
RECIPES = {
    # name: (exponent e of the denominator 2^e, numerators of t_k for a group of size g, cert text)
    "primary": (6, lambda g: [(k + 1) * (64 // (g + 1)) for k in range(g)],
                "t_k = (k+1)*floor(64/(g+1))/64 per group of size g"),
    "secondary": (10, lambda g: [(k + 1) * (1000 // (g + 1)) + 3 for k in range(g)],
                  "t_k = ((k+1)*floor(1000/(g+1))+3)/1024 per group (sanity, >= 0 required)"),
}
DIGEST_FORMAT = ("c_1,..,c_N|u_1,..,u_N|W|num/den (H reduced), lexicographic cell order, "
                 "newline-terminated, sha256")


def cells_predicate(c, b, n0):
    """c in the cell index set of GLUING-AE Lemma 3.3."""
    if not c or c[0] < b:
        return False
    for r in range(1, len(c) + 1):
        if r >= 2 and c[r - 1] < c[r - 2]:
            return False
        if c[r - 1] > b + n0 + r - 2:
            return False
    return True


def cells_dp_count(b, n0, N):
    """Number of nondecreasing integer c with b <= c_1 and c_r <= b+n0+r-2 (dynamic programming)."""
    ways = {c: 1 for c in range(b, b + n0)}        # r = 1: c_1 in [b, b+n0-1]
    for r in range(2, N + 1):
        hi = b + n0 + r - 2
        new = {}
        acc = 0
        for c in range(b, hi + 1):
            acc += ways.get(c, 0)
            new[c] = acc
        ways = new
    return sum(ways.values())


def cells_formula(N, n0):
    return binom(2 * N + n0 - 1, N) - binom(2 * N + n0 - 1, N - 1)


def in_D(xs, b, n0):
    """x in D^{(mu,b)}_{n0} (definition, GLUING section 1.5), xs Fractions."""
    if not xs or not xs[0] > b:
        return False
    for r in range(1, len(xs) + 1):
        x = xs[r - 1]
        if r >= 2 and not xs[r - 2] < x:
            return False
        if x.denominator == 1:
            return False
        if not x < b + n0 + r - 1:
            return False
    return True


def group_points(c, numer_fn, e):
    """Recipe point of the cell c: within each group of size g, t_k = numer_fn(g)[k] / 2^e."""
    us = []
    N = len(c)
    r = 0
    while r < N:
        g = 1
        while r + g < N and c[r + g] == c[r]:
            g += 1
        us.extend(numer_fn(g))
        r += g
    return us


class _Elim:
    """Incremental fraction-free (Bareiss) elimination of rows, with column pivoting.
    After rows 0..s-1, pv[s] is the leading minor of the column-permuted matrix."""
    __slots__ = ("rows", "pc", "pv", "rem")

    def __init__(self, d):
        self.rows = []
        self.pc = []
        self.pv = [1]
        self.rem = [list(range(d))]

    def add(self, v):
        v = list(v)
        pv = self.pv
        rows = self.rows
        pc = self.pc
        remL = self.rem
        for t in range(len(rows)):
            R = rows[t]
            p = pv[t + 1]
            prev = pv[t]
            x = v[pc[t]]
            cols = remL[t + 1]
            if x == 0:
                if prev == 1:
                    for jj in cols:
                        v[jj] = p * v[jj]
                else:
                    for jj in cols:
                        v[jj] = (p * v[jj]) // prev
            else:
                for jj in cols:
                    v[jj] = (p * v[jj] - x * R[jj]) // prev
        rem = remL[-1]
        for jj in rem:
            if v[jj] != 0:
                rows.append(v)
                pc.append(jj)
                pv.append(v[jj])
                remL.append([c for c in rem if c != jj])
                return True
        return False

    def pop(self):
        self.rows.pop()
        self.pc.pop()
        self.pv.pop()
        self.rem.pop()

    def det(self):
        return self.pv[-1] * perm_sign(self.pc)


def gate_rows(mu, b, n0, e, mode=None):
    """Fixed rows U_1^{(k)}(b), k=0..n0-2 (two-sided derivatives, checked), integer-scaled.
    Row coordinate i is the function M_{b+1+i}; scale S_i = (b+i)! 2^{e(b+i)} > 0."""
    d = mu - 1
    S = [fact(b + i) << (e * (b + i)) for i in range(d)]
    fixed = []
    for k in range(n0 - 1):
        row = []
        for i in range(d):
            q = b + 1 + i
            right = piece(q, b)
            left = piece(q, b - 1)
            dr = fact(k) * right[k]
            dl = _poly_eval(pderiv(left, k), 1)
            if dr != dl:
                raise AssertionError("two-sided derivative fails q=%d k=%d" % (q, k))
            row.append(dr << (e * (b + i)))
        fixed.append(row)
    if mode == "dupcol":                       # duplicated derivative column: H == 0
        if n0 < 3:
            raise ValueError("dupcol needs n0 >= 3")
        fixed[1] = list(fixed[0])
    elif mode == "zerocol":                    # zero derivative column: H == 0
        fixed[0] = [0] * d
    elif mode == "negcol":                     # negated derivative column: H < 0
        fixed[0] = [-x for x in fixed[0]]
    return d, S, fixed


def gate_value_row(mu, b, c, u, e):
    """Integer-scaled U_1(c + u/2^e): coordinate i = S_i * M_{b+1+i}(c + u/2^e)."""
    d = mu - 1
    row = []
    for i in range(d):
        q = b + 1 + i
        p = piece(q, c)
        h = 0
        for l in range(q - 1, -1, -1):          # sum_l p_l u^l 2^{e(q-1-l)}
            h = h * u + (p[l] << (e * (q - 1 - l)))
        row.append(h)
    return row


def gate_item(mu, b, n0, recipe, mode=None, nsamples=8):
    """Enumerate every cell of D^{(mu,b)}_{n0} in lexicographic order (depth-first over groups,
    c ascending, group size descending), compute H exactly at the recipe point, and hash the
    lines in the certificate's digest format."""
    build_pieces()
    e, numer_fn, _ = RECIPES[recipe]
    W = 1 << e
    N = mu - n0
    d, S, fixed = gate_rows(mu, b, n0, e, mode)
    Sprod = 1
    for s in S:
        Sprod *= s
    st = _Elim(d)
    base_dead = False
    for f in fixed:
        if not st.add(f):
            base_dead = True
            break
    cache = {}
    res = {"mu": mu, "b": b, "n0": n0, "recipe": recipe, "mode": mode, "cells": 0, "pos": 0, "neg": 0,
           "zero": 0, "order_ok": True, "constraints_ok": True, "points_ok": True, "samples": []}
    expected = cells_dp_count(b, n0, N)
    stride = max(1, expected // max(1, nsamples))
    h = hashlib.sha256()
    cs = []
    us = []
    last = [None]
    tv = {g: numer_fn(g) for g in range(1, N + 1)}
    for g in tv:
        t = tv[g]
        if not (0 < t[0] and all(t[k] < t[k + 1] for k in range(g - 1)) and t[-1] < W):
            res["points_ok"] = False
    Wstr = str(W)

    def vec(c, u):
        key = (c, u)
        v = cache.get(key)
        if v is None:
            v = gate_value_row(mu, b, c, u, e)
            cache[key] = v
        return v

    def leaf(dead):
        idx = res["cells"]
        res["cells"] += 1
        tup = tuple(cs)
        if last[0] is not None and not tup > last[0]:
            res["order_ok"] = False
        last[0] = tup
        if not cells_predicate(tup, b, n0):
            res["constraints_ok"] = False
        # point strictly inside the cell and in D (integer form: X_r = W c_r + u_r)
        prevX = None
        for r in range(N):
            u = us[r]
            X = W * cs[r] + u
            if not (0 < u < W):
                res["points_ok"] = False
            if prevX is not None and not prevX < X:
                res["points_ok"] = False
            if not (X < W * (b + n0 + r)):          # x_r < b + n0 + (r+1) - 1
                res["points_ok"] = False
            prevX = X
        if not W * cs[0] + us[0] > W * b:
            res["points_ok"] = False
        val = 0 if dead else st.det()
        if val > 0:
            res["pos"] += 1
        elif val < 0:
            res["neg"] += 1
        else:
            res["zero"] += 1
        H = Fraction(val, Sprod)
        h.update(("%s|%s|%s|%d/%d\n" % (",".join(map(str, cs)), ",".join(map(str, us)), Wstr,
                                         H.numerator, H.denominator)).encode())
        if idx % stride == 0 or idx == expected - 1:
            if len(res["samples"]) < nsamples + 2:
                res["samples"].append((tuple(cs), tuple(us), H))

    def rec(pos, cprev, dead):
        if pos == N:
            leaf(dead)
            return
        cmax = b + n0 + (pos + 1) - 2
        for c in range(max(cprev + 1, b), cmax + 1):
            for g in range(N - pos, 0, -1):
                t = tv[g]
                added = 0
                ok = not dead
                if ok:
                    for k in range(g):
                        if st.add(vec(c, t[k])):
                            added += 1
                        else:
                            ok = False
                            break
                cs.extend([c] * g)
                us.extend(t)
                rec(pos + g, c, not ok)
                del cs[-g:]
                del us[-g:]
                for _ in range(added):
                    st.pop()

    rec(0, b - 1, base_dead)
    res["digest"] = h.hexdigest()
    res["dp_count"] = expected
    return res


def gate_independent(mu, b, n0, recipe, sample):
    """Independent route for one sampled cell: Fraction elimination with truncated-power values
    and truncated-power derivatives at b (no pieces, no scaling, no Bareiss)."""
    e = RECIPES[recipe][0]
    cs, us, H = sample
    cols = []
    for k in range(n0 - 1):
        cols.append([tp_value(b + 1 + i, Fraction(b), k) / fact(b + i) for i in range(mu - 1)])
    for c, u in zip(cs, us):
        x = c + Fraction(u, 1 << e)
        cols.append([tp_value(b + 1 + i, x) / fact(b + i) for i in range(mu - 1)])
    M = [[cols[l][i] for l in range(mu - 1)] for i in range(mu - 1)]     # rows: functions, cols: points
    return det_fraction(M) == H


def _gate_task(args):
    mu, b, n0, recipe, mode = args
    try:
        res = gate_item(mu, b, n0, recipe, mode)
        res["independent_ok"] = all(gate_independent(mu, b, n0, recipe, s) for s in res["samples"])
        res["nsamples"] = len(res["samples"])
        del res["samples"]
        res["error"] = None
        return res
    except Exception as ex:
        return {"mu": mu, "b": b, "n0": n0, "recipe": recipe, "mode": mode, "error": repr(ex)}


def gate_item_list(r, theta):
    return [(mu, theta + r - mu, n0) for mu in range(3, r + 1) for n0 in range(2, mu)]


def check_gate_cert(cert, r, theta, GR, secondary):
    """Compare a gate certificate with recomputed results GR[(mu,b,n0,recipe)]."""
    fails = []

    def F(msg):
        fails.append(msg)

    try:
        if cert.get("r") != r or cert.get("theta") != theta:
            F("r/theta mismatch")
        want = gate_item_list(r, theta)
        if len(want) != binom(r - 1, 2):
            F("internal: item count")
        if [tuple(x) for x in cert.get("item_list", [])] != want:
            F("item_list differs from Corollary 5.1 (mu=3..r, n0=2..mu-1)")
        items = cert.get("items")
        if not isinstance(items, list) or [(it.get("mu"), it.get("b"), it.get("n0")) for it in items] != want:
            F("items differ from Corollary 5.1")
            return fails
        pts = cert.get("points", {})
        if pts.get("primary") != RECIPES["primary"][2] or pts.get("secondary") != RECIPES["secondary"][2]:
            F("point recipe text differs from the one verified")
        if cert.get("digest_line_format") != DIGEST_FORMAT:
            F("digest line format differs")
        total = 0
        for it in items:
            mu, b, n0 = it["mu"], it["b"], it["n0"]
            N = mu - n0
            name = "H^(%d,%d)_%d" % (mu, b, n0 - 1)
            g = GR[(mu, b, n0, "primary")]
            total += g["cells"]
            if it.get("name") != name or it.get("N") != N:
                F("%s: name/N" % name)
            if not (it.get("cells") == g["cells"] == g["dp_count"] == it.get("cells_formula")
                    == cells_formula(N, n0)):
                F("%s: cell counts differ (cert %r/%r, enumerated %d, dp %d, formula %d)"
                  % (name, it.get("cells"), it.get("cells_formula"), g["cells"], g["dp_count"],
                     cells_formula(N, n0)))
            if not (g["order_ok"] and g["constraints_ok"] and g["points_ok"]):
                F("%s: enumeration order / constraints / point interiority failed" % name)
            if not (g["pos"] == g["cells"] and g["zero"] == 0 and g["neg"] == 0):
                F("%s: recomputed H not > 0 at every primary point (pos %d zero %d neg %d)"
                  % (name, g["pos"], g["zero"], g["neg"]))
            if not g.get("independent_ok"):
                F("%s: independent Fraction route disagrees" % name)
            if it.get("digest_primary") != g["digest"]:
                F("%s: digest_primary differs from recomputation" % name)
            if not (it.get("primary_positive") == g["pos"] and it.get("primary_zero") == 0
                    and it.get("primary_negative") == 0 and it.get("negative_count") == 0
                    and it.get("negative_values") == [] and it.get("unresolved_cells") == []
                    and it.get("fallback_exceptions") == [] and it.get("pass") is True):
                F("%s: certificate counters/flags differ from recomputation" % name)
            if secondary:
                # secondary points are a sanity check (>= 0 required), not an input of Theorem 7.3.
                # If the item records them (both fields), they must match; if it records neither,
                # only the recomputed values are checked; a half record is inconsistent.
                g2 = GR[(mu, b, n0, "secondary")]
                if not (g2["neg"] == 0 and g2["points_ok"] and g2["order_ok"] and g2.get("independent_ok")):
                    F("%s: recomputed secondary values negative or points invalid" % name)
                has_s, has_d = "secondary" in it, "digest_secondary" in it
                if has_s != has_d:
                    F("%s: secondary record incomplete" % name)
                elif has_s:
                    if it["secondary"] != {"neg": g2["neg"], "pos": g2["pos"], "zero": g2["zero"]}:
                        F("%s: secondary counts differ from recomputation" % name)
                    if it["digest_secondary"] != g2["digest"]:
                        F("%s: digest_secondary differs from recomputation" % name)
        if cert.get("total_cells") != total:
            F("total_cells %r != %d" % (cert.get("total_cells"), total))
        if cert.get("pass") is not True:
            F("certificate pass flag")
    except (KeyError, TypeError, AttributeError) as ex:
        F("malformed certificate (%r)" % (ex,))
    return fails


# ----------------------------------------------------------------------------------------------
# S. Eulerian numbers, S2 and S1
# ----------------------------------------------------------------------------------------------
def eulerian_recurrence(nmax):
    """A[n][k] = #permutations of [n] with exactly k descents (A(0,0) = 1)."""
    T = [[1]]
    for n in range(1, nmax + 1):
        prev = T[-1]
        row = []
        for k in range(n + 1):
            a = (k + 1) * (prev[k] if k < len(prev) else 0)
            b2 = (n - k) * (prev[k - 1] if 0 <= k - 1 < len(prev) else 0)
            row.append(a + b2)
        T.append(row)
    return T


def eulerian_explicit(n, k):
    return sum((-1) ** i * binom(n + 1, i) * (k + 1 - i) ** n for i in range(k + 1))


def eulerian_brute(n):
    cnt = [0] * max(1, n)
    for p in itertools.permutations(range(n)):
        d = sum(1 for i in range(n - 1) if p[i] > p[i + 1])
        cnt[d] += 1
    return cnt


class Euler:
    def __init__(self, nmax):
        self.T = eulerian_recurrence(nmax + 1)

    def E(self, n, k):
        """E(n,k) = A(n+1,k); 0 outside 0 <= k <= n."""
        if n < 0 or k < 0 or k > n:
            return 0
        return self.T[n + 1][k]

    def Dm(self, m, n, k):
        return det_bareiss_int([[self.E(n + i, k + j) for j in range(m)] for i in range(m)])


def s1_value(m, theta, sigma):
    """K_{m,theta}(s^sigma) = det[M_{theta+i}(sigma+l)]_{i,l<m}, exact (integer route)."""
    # M_q(x) at half-integers: (q-1)! 2^{q-1} M_q(j + 1/2) = sum_l a_l 2^{q-1-l}  (integer)
    rows = []
    scale = 1
    for i in range(m):
        q = theta + i
        row = []
        for l in range(m):
            x = sigma + l
            j = x.numerator // x.denominator
            p = piece(q, j) if 0 <= j < q else [0] * q
            row.append(sum(p[t] << (q - 1 - t) for t in range(q)))
        rows.append(row)
        scale *= fact(q - 1) << (q - 1)
    return Fraction(det_bareiss_int(rows), scale)


def s1_value_fraction(m, theta, sigma):
    return det_fraction([[coxdeboor(theta + i, sigma + l) for l in range(m)] for i in range(m)])


def wronskian_at(mu_b, k, x):
    """W_k(x) = det[M_{b+i}^{(rho)}(x)]_{rho,i<k}, exact, by two routes (pieces; truncated powers)."""
    b = mu_b
    x = Fraction(x)
    M1 = [[mder(b + i, x, rho) for i in range(k)] for rho in range(k)]
    M2 = [[tp_value(b + i, x, rho) / fact(b + i - 1) for i in range(k)] for rho in range(k)]
    v1 = det_fraction(M1)
    v2 = det_fraction(M2)
    return v1, v1 == v2


def kernel_value(m, a, s):
    """K_{m,a}(s) = det[M_{a+i}(s_l)]_{i,l<m}."""
    return det_fraction([[mval(a + i, x) for x in s] for i in range(m)])


def adaptive_positive(beta, D, maxlevel=8):
    """Own adaptive Bernstein test on [0,1] (for the controls): True if positive on (0,1)."""
    bern = [Fraction(beta[i], binom(D, i)) for i in range(D + 1)]

    def rec(c, level):
        if all(x >= 0 for x in c) and any(x > 0 for x in c):
            return True
        if level >= maxlevel or any(x < 0 for x in (c[0], c[-1])):
            return False
        left, right = decasteljau_half(c)
        if not left[-1] > 0:
            return False
        return rec(left, level + 1) and rec(right, level + 1)

    return rec(bern, 0)


# ----------------------------------------------------------------------------------------------
# main
# ----------------------------------------------------------------------------------------------
def run_parallel(func, tasks, jobs):
    if jobs <= 1 or len(tasks) <= 1:
        return [func(t) for t in tasks]
    import multiprocessing as mp
    ctx = mp.get_context("fork")
    with ctx.Pool(jobs) as pool:
        return list(pool.imap_unordered(func, tasks, chunksize=1))


def load_json(path):
    with open(path) as f:
        return json.load(f)


def parse_args(argv):
    opts = {"chains": [10, 11, 12, 13, 14], "jobs": 1, "secondary": False, "certs": CERTDIR_DEFAULT}
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--chains":
            opts["chains"] = [int(x) for x in argv[i + 1].split(",")]
            i += 2
        elif a == "--jobs":
            opts["jobs"] = int(argv[i + 1])
            i += 2
        elif a == "--secondary":
            opts["secondary"] = True
            i += 1
        elif a == "--certs":
            opts["certs"] = argv[i + 1]
            i += 2
        else:
            raise SystemExit("unknown argument %r" % a)
    for r in opts["chains"]:
        if r not in CHAINS_ALL:
            raise SystemExit("chain r=%d is not one of the certified orders %s" % (r, sorted(CHAINS_ALL)))
    return opts


CONTROL_CHAINS = {(6, 7): "57/32", (7, 10): "9/4"}


def main(argv):
    t_start = time.time()
    opts = parse_args(argv)
    chains = [(r, CHAINS_ALL[r]) for r in opts["chains"]]
    certdir = opts["certs"]
    jobs = opts["jobs"]
    print("verify.py sha256 %s" % sha256_file(os.path.abspath(__file__)))
    print("python %s; chains %s; jobs %d; secondary %s" % (sys.version.split()[0], chains, jobs, opts["secondary"]))

    # ---------------- I. integrity
    sums = {}
    with open(SUMS) as f:
        for line in f:
            parts = line.split()
            if len(parts) == 2:
                sums[parts[1]] = parts[0]
    files = ["certs/controls.json"]
    for r, th in chains:
        files += ["certs/ect_r%d_t%d.json" % (r, th), "certs/cae_r%d_t%d.json" % (r, th),
                  "certs/s1s2_r%d_t%d.json" % (r, th), "certs/threshold_r%d.json" % r]
    bad = []
    for fn in files:
        p = os.path.join(certdir, os.path.basename(fn))
        hsh = sha256_file(p)
        info("%s  %s" % (hsh, fn))
        if sums.get(fn) != hsh:
            bad.append(fn)
    check("I1", not bad, "%d certificate files match SHA256SUMS%s" % (len(files), (" ; mismatch: %s" % bad) if bad else ""))
    check("I2", sha256_file(GLUING_AE) == GLUING_AE_SHA, "GLUING-AE.md sha256 = %s" % GLUING_AE_SHA[:16])

    certs = {}
    for r, th in chains:
        certs[r] = {
            "ect": load_json(os.path.join(certdir, "ect_r%d_t%d.json" % (r, th))),
            "cae": load_json(os.path.join(certdir, "cae_r%d_t%d.json" % (r, th))),
            "s1s2": load_json(os.path.join(certdir, "s1s2_r%d_t%d.json" % (r, th))),
            "thr": load_json(os.path.join(certdir, "threshold_r%d.json" % r)),
        }
    controls = load_json(os.path.join(certdir, "controls.json"))

    # ---------------- P. primitives
    check_primitives()

    # ---------------- A. ECT: recompute every needed Wronskian piece
    t0 = time.time()
    need = {}
    for r, th in chains + list(CONTROL_CHAINS):
        for mu in range(2, r + 1):
            b = th + r - mu
            need[b] = max(need.get(b, 0), mu)
    tasks = [(b, need[b], j) for b in sorted(need) for j in range(b)]
    tasks.sort(key=lambda t: -(t[1] ** 4) * t[0])
    WR = {}
    errs = []
    for b, j, s, err in run_parallel(_wr_task, tasks, jobs):
        if err is not None:
            errs.append((b, j, err))
        else:
            WR[(b, j)] = s
    npoly = sum(len(v) for v in WR.values())
    check("A3", not errs and len(WR) == len(tasks),
          "%d piece polynomials W_k (b in %d..%d, k <= %d) recomputed; each validated by n!-divisibility, "
          "an extra node and a direct truncated-power evaluation at a random interior point%s (%.0fs)"
          % (npoly, min(need), max(need), max(need.values()), ("; errors %s" % errs[:3]) if errs else "",
             time.time() - t0))
    full_cache = {}
    for r, th in chains:
        cert = certs[r]["ect"]
        ok_list = (cert.get("r") == r and cert.get("theta") == th and th >= r + 1 and
                   [(it.get("mu"), it.get("b")) for it in cert.get("items", [])] ==
                   [(mu, th + r - mu) for mu in range(2, r + 1)] and
                   all(it["b"] >= it["mu"] + 1 for it in cert["items"]))
        check("A1 r=%d" % r, ok_list, "theta=%d >= r+1; ECT item list = (mu, %d-mu), mu=2..%d, b >= mu+1"
              % (th, th + r, r))
        fails, st = check_ect_cert(cert, r, th, WR, full_cache) if not errs else (["recomputation errors"], {})
        check("A2-A6 r=%d" % r, not fails,
              "%d items, %d Wronskians, %d pieces (degree field = k(b-1), max %d), %d Bernstein leaves "
              "(%d pieces with subdivision codes), %d interior knots equal from both sides and > 0; "
              "W_k > 0 on (0,b) for every item%s"
              % (st.get("items", 0), st.get("wronskians", 0), st.get("pieces", 0), st.get("maxdeg", 0),
                 st.get("leaves", 0), st.get("splits", 0), st.get("knots", 0),
                 ("; FAILURES: %s" % fails[:5]) if fails else ""))

    # ---------------- C. gate
    t0 = time.time()
    gtasks = []
    for r, th in chains:
        for (mu, b, n0) in gate_item_list(r, th):
            gtasks.append((mu, b, n0, "primary", None))
            if opts["secondary"]:
                gtasks.append((mu, b, n0, "secondary", None))
    for (mu, b, n0) in gate_item_list(6, 7):
        gtasks.append((mu, b, n0, "primary", None))
    synth = [(5, 7, 2, "primary", "zerocol"), (5, 7, 2, "primary", "negcol"),
             (6, 8, 3, "primary", "dupcol"), (6, 8, 3, "primary", "negcol"),
             (7, 11, 4, "primary", "dupcol"), (7, 11, 4, "primary", "negcol")]
    gtasks += synth
    gtasks.sort(key=lambda t: -cells_dp_count(t[1], t[2], t[0] - t[2]) * (t[0] ** 2))
    GR = {}
    gerrs = []
    for res in run_parallel(_gate_task, gtasks, jobs):
        if res.get("error"):
            gerrs.append(res)
        GR[(res["mu"], res["b"], res["n0"], res["recipe"]) if res.get("mode") is None else
           (res["mu"], res["b"], res["n0"], res["recipe"], res["mode"])] = res
    check("C-run", not gerrs, "gate recomputation: %d tasks%s (%.0fs)" % (len(gtasks), ("; errors %s" % [g["error"] for g in gerrs[:3]]) if gerrs else "", time.time() - t0))
    for r, th in chains:
        cert = certs[r]["cae"]
        want = gate_item_list(r, th)
        items = cert.get("items", [])
        got = [(it.get("mu"), it.get("b"), it.get("n0")) for it in items]
        check("C1 r=%d" % r, got == want and [tuple(x) for x in cert.get("item_list", [])] == want
              and len(want) == binom(r - 1, 2) and all(it.get("N") == it["mu"] - it["n0"] and
              it.get("name") == "H^(%d,%d)_%d" % (it["mu"], it["b"], it["n0"] - 1) for it in items),
              "gate item list = {(mu, %d-mu, n0): mu=3..%d, n0=2..mu-1}, %d = C(r-1,2) items"
              % (th + r, r, len(want)))
        if gerrs:
            check("C2-C9 r=%d" % r, False, "recomputation errors")
            continue
        G = [GR[(mu, b, n0, "primary")] for (mu, b, n0) in want]
        tot = sum(g["cells"] for g in G)
        cnt_ok = all(g["cells"] == g["dp_count"] == it.get("cells") == it.get("cells_formula") ==
                     cells_formula(it["mu"] - it["n0"], it["n0"]) for g, it in zip(G, items))
        check("C2 r=%d" % r, cnt_ok and tot == cert.get("total_cells") and all(g["order_ok"] and g["constraints_ok"] for g in G),
              "%d cells enumerated (distinct, strictly lexicographic, all satisfy the cell constraints); per item "
              "= DP count of the constraint set = cert cells = cells_formula = C(2N+n0-1,N)-C(2N+n0-1,N-1); "
              "total_cells %d" % (tot, cert.get("total_cells")))
        check("C4 r=%d" % r, all(g["points_ok"] for g in G) and cert.get("points", {}).get("primary") == RECIPES["primary"][2],
              "every primary recipe point (t_k=(k+1)*floor(64/(g+1))/64 per group) lies strictly inside its "
              "cell and in D")
        npos = sum(g["pos"] for g in G)
        nz = sum(g["zero"] for g in G)
        nneg = sum(g["neg"] for g in G)
        check("C5 r=%d" % r, npos == tot and nz == 0 and nneg == 0,
              "exact H at every primary point: %d > 0, %d zero, %d negative (two-sided derivatives at b checked)"
              % (npos, nz, nneg))
        flags_ok = all(it.get("primary_positive") == g["pos"] and it.get("primary_zero") == 0 and
                       it.get("primary_negative") == 0 and it.get("negative_count") == 0 and
                       it.get("negative_values") == [] and it.get("unresolved_cells") == [] and
                       it.get("fallback_exceptions") == [] and it.get("pass") is True for g, it in zip(G, items))
        check("C6 r=%d" % r, flags_ok and cert.get("pass") is True,
              "certificate counters agree; no fallback points, no unresolved cells, no negative values")
        dg_ok = all(it.get("digest_primary") == g["digest"] for g, it in zip(G, items))
        check("C7 r=%d" % r, dg_ok and cert.get("digest_line_format") == DIGEST_FORMAT,
              "digest_primary reproduced for all %d items from my exact values (line format of the certificate)"
              % len(items))
        check("C8 r=%d" % r, all(g["independent_ok"] for g in G),
              "independent Fraction route (truncated powers, no scaling) equals H on %d sampled cells"
              % sum(g["nsamples"] for g in G))
        if opts["secondary"]:
            G2 = [GR[(mu, b, n0, "secondary")] for (mu, b, n0) in want]
            own_ok = all(g2["neg"] == 0 and g2["points_ok"] and g2["order_ok"] and g2["independent_ok"] for g2 in G2)
            rec = [("secondary" in it, "digest_secondary" in it) for it in items]
            half = sum(1 for a, d_ in rec if a != d_)
            nrec = sum(1 for a, d_ in rec if a and d_)
            nabs = sum(1 for a, d_ in rec if not a and not d_)
            match_ok = all(it["secondary"] == {"neg": g2["neg"], "pos": g2["pos"], "zero": g2["zero"]} and
                           it["digest_secondary"] == g2["digest"]
                           for (a, d_), g2, it in zip(rec, G2, items) if a and d_)
            check("C9 r=%d" % r, own_ok and half == 0 and match_ok,
                  "secondary points (sanity, not an input): recomputed %d > 0, %d zero, %d negative; counts and "
                  "digest_secondary reproduced for the %d items that record them; %d items record no secondary data"
                  % (sum(g["pos"] for g in G2), sum(g["zero"] for g in G2), sum(g["neg"] for g in G2), nrec, nabs))
        fails = check_gate_cert(cert, r, th, GR, opts["secondary"])
        check("C-cert r=%d" % r, not fails, "whole gate certificate consistent with recomputation%s"
              % (("; FAILURES: %s" % fails[:5]) if fails else ""))

    # ---------------- C3. cover of D by the cells
    rng = random.Random(77)
    for r, th in chains:
        exhaust = 0
        exh_bad = 0
        samples = 0
        samp_bad = 0
        for (mu, b, n0) in gate_item_list(r, th):
            N = mu - n0
            lo, hi = b - 1, b + mu - 1
            if binom(N + hi - lo, N) <= 60000:
                for c in itertools.combinations_with_replacement(range(lo, hi + 1), N):
                    us = group_points(c, RECIPES["primary"][1], 6)
                    xs = [ci + Fraction(u, 64) for ci, u in zip(c, us)]
                    exhaust += 1
                    if in_D(xs, b, n0) != cells_predicate(c, b, n0):
                        exh_bad += 1
            for _ in range(60):
                xs = []
                lo_x = Fraction(b)
                for rr in range(1, N + 1):
                    up = Fraction(b + n0 + rr - 1)
                    if lo_x >= up:
                        break
                    span = (up - lo_x) * 4096
                    steps = span.numerator // span.denominator
                    if steps < 2:
                        break
                    num = rng.randrange(1, steps)
                    xs.append(lo_x + Fraction(num, 4096))
                    lo_x = xs[-1]
                if len(xs) != N or not in_D(xs, b, n0):
                    continue
                samples += 1
                c = tuple(x.numerator // x.denominator for x in xs)
                inside = all(c[i] < xs[i] < c[i] + 1 for i in range(N))
                if not (cells_predicate(c, b, n0) and inside):
                    samp_bad += 1
        check("C3 r=%d" % r, exh_bad == 0 and samp_bad == 0 and samples > 0,
              "cover of D: widened-box test on %d cells of small items (point in D <=> c in index set), "
              "%d random points of D lie in a cell of the index set; %d bad" % (exhaust, samples, exh_bad + samp_bad))

    # ---------------- S. S2 and S1
    t0 = time.time()
    nmax_all = max(th + r + 60 for r, th in chains)
    EU = Euler(nmax_all)
    bad = 0
    for n in range(0, 40):
        for k in range(0, n + 1):
            if EU.T[n][k] != eulerian_explicit(n, k):
                bad += 1
    for n in range(1, 8):
        if eulerian_brute(n) != EU.T[n][:max(1, n)]:
            bad += 1
    check("S0", bad == 0 and EU.E(3, 1) == 11 and EU.E(0, 0) == 1,
          "Eulerian numbers: recurrence = explicit sum (n < 40) = descent count (n <= 7); E(n,k) = A(n+1,k)")
    for r, th in chains:
        cert = certs[r]["s1s2"]
        fails = check_s1s2_cert(cert, r, th, EU)
        check("S2 r=%d" % r, not [f for f in fails if f.startswith("S2")],
              "D_m(n,k) > 0 for m <= %d, 0 <= k <= n <= %d: %d values recomputed (integer Bareiss) and equal to the "
              "certificate; Fraction cross-check on a subset; margin n <= %r positive%s"
              % (r, th - 2, r * th * (th - 1) // 2, cert.get("S2_margin_nmax"),
                 ("; FAILURES %s" % [f for f in fails if f.startswith("S2")][:4]) if fails else ""))
        check("S1 r=%d" % r, not [f for f in fails if f.startswith("S1")],
              "K_{m,%d}(s^sigma) > 0 for m <= %d, sigma in Sigma_theta: %d values equal to the certificate; "
              "triangular product at sigma = theta-1/2; Cox-de Boor cross-check on a subset%s"
              % (th, r, r * th, ("; FAILURES %s" % [f for f in fails if f.startswith("S1")][:4]) if fails else ""))
        wbad = 0
        for n in range(th - 1, th + 41):
            p = n + 2 - th
            for k in range(0, n + 1):
                sigma = Fraction(2 * min(k + 1, th) - 1, 2)
                hh = k + Fraction(1, 2) - sigma
                if not (0 < sigma < th and (sigma - Fraction(1, 2)).denominator == 1 and hh.denominator == 1
                        and 0 <= hh <= p - 1):
                    wbad += 1
        check("W r=%d" % r, wbad == 0 and cert.get("window_guard_ok") is True,
              "window sigma = min(k+1,theta)-1/2 in Sigma_theta and 0 <= h <= p-1 for theta-1 <= n <= theta+40")
    info("S checks %.0fs" % (time.time() - t0))

    # ---------------- X. extra claims (not inputs of Theorem 7.3)
    for r, th in chains:
        thr = certs[r]["thr"]
        bad = []
        ths = []
        for w in thr.get("rejected", []):
            b, k, mu, x = w["b"], w["k"], w["mu"], Fraction(w["x"])
            ths.append(w["theta"])
            v, agree = wronskian_at(b, k, x)
            if not (agree and v == Fraction(w["W_k(x)"]) and v < 0 and w["sign"] == -1 and mu == r
                    and w["theta"] == b and b >= mu + 1 and 1 <= k <= mu):
                bad.append((b, k, str(x)))
        check("X1 r=%d" % r, not bad and thr.get("candidate") == th and sorted(ths) == list(range(r + 1, th)),
              "threshold witnesses: W_k(x) < 0 recomputed exactly (two routes) for every rejected theta' in "
              "%d..%d; candidate = %d%s" % (r + 1, th - 1, th, ("; bad %s" % bad) if bad else ""))

    # ---------------- N. negative controls
    t0 = time.time()
    ctl = {c["name"]: c for c in controls.get("controls", [])}
    for (m6, a6), xs in CONTROL_CHAINS.items():
        x = Fraction(xs)
        # lower items pass the same (adaptive) piece test; top item fails at an exact point
        lower_ok = True
        for mu in range(2, m6):
            b = a6 + m6 - mu
            for k in range(1, mu + 1):
                for j in range(b):
                    s = WR[(b, j)][k]
                    if s["neg"] == 0 and s["pos"] > 0:
                        continue
                    beta = wr_piece(b, k, j, full=True)[k]["beta"]
                    if not adaptive_positive(beta, s["D"], 10):
                        lower_ok = False
                    if j >= 1 and not (WR[(b, j - 1)][k]["betaD"] == s["beta0"] > 0):
                        lower_ok = False
        b = a6
        jx = x.numerator // x.denominator
        negk = []
        for k in range(1, m6 + 1):
            v, agree = wronskian_at(b, k, x)
            if v < 0 and agree:
                negk.append(k)
        top_bern_neg = all(WR[(b, jx)][k]["neg"] > 0 for k in negk)
        rec = ctl.get("E chain (%d,%d)" % (m6, a6), {}).get("detail", {}).get("first_witness", {})
        rec_match = False
        if rec:
            for k in negk:
                if wronskian_at(b, k, Fraction(rec["x"]))[0] == Fraction(rec["W_k(x)"]):
                    rec_match = True
        # K < 0 at a clustered point (my own search)
        kneg = None
        for e in range(4, 40):
            h = Fraction(1, 1 << e)
            spt = [x + l * h for l in range(m6)]
            if not (spt[0] > 0 and all(spt[l] < a6 + l for l in range(m6))):
                continue
            kv = kernel_value(m6, a6, spt)
            if kv < 0:
                kneg = (e, kv)
                break
        # my ECT checker on a doctored "pass" certificate for this chain must reject it
        doct = {"r": m6, "theta": a6, "maxlevel": 12, "pass": True,
                "stages": [{"b": a6 + m6 - mu, "mu": mu} for mu in range(2, m6 + 1)], "items": []}
        for mu in range(2, m6 + 1):
            bb = a6 + m6 - mu
            ws = []
            for k in range(1, mu + 1):
                ps = []
                for j in range(bb):
                    p = {"bernstein_code": "0", "bernstein_leaves": 1, "bernstein_maxlevel": 0,
                         "bernstein_ok": True, "degree": k * (bb - 1), "j": j, "piece_ok": True}
                    if j >= 1:
                        p["knot_equal"] = True
                        p["knot_sign"] = 1
                    ps.append(p)
                ws.append({"k": k, "leaves": bb, "pass": True, "pieces": ps})
            doct["items"].append({"b": bb, "item": "ECT", "leaves": mu * bb, "mu": mu, "pass": True, "wronskians": ws})
        dfails, _ = check_ect_cert(doct, m6, a6, WR, {})
        top_fail = [f for f in dfails if ("ECT(%d,%d)" % (m6, a6)) in f]
        check("N1/N2 (%d,%d)" % (m6, a6), lower_ok and negk and top_bern_neg and rec_match and kneg is not None
              and top_fail,
              "chain (%d,%d) rejected: lower ECT items pass; W_k(%s) < 0 exactly for k in %s (two routes; "
              "= controls.json witness: %s); K_{%d,%d} < 0 at my clustered point (x + l/2^%s); doctored pass "
              "certificate rejected (%d failures)"
              % (m6, a6, xs, negk, rec_match, m6, a6, kneg[0] if kneg else None, len(dfails)))
    # (6,7) gate: (B_ae) and (C_ae) hold, so (A) is what fails
    G67 = [GR[(mu, b, n0, "primary")] for (mu, b, n0) in gate_item_list(6, 7)]
    check("N1-gate", sum(g["cells"] for g in G67) == 126 and all(g["pos"] == g["cells"] for g in G67)
          and controls.get("gate_chain_6_7") == {"cells": 126, "items": 10, "pass": True},
          "gate of chain (6,7) passes on its %d items / 126 cells, as recorded: the conclusion fails "
          "only through (A)" % len(G67))
    # other recorded control witnesses
    cbad = []
    for name, (mu, b) in {"E chain (8,12)": (8, 12), "E item ECT(5,6)": (5, 6)}.items():
        w = ctl.get(name, {}).get("detail", {}).get("first_witness")
        found = False
        if w:
            for k in range(1, mu + 1):
                v, ag = wronskian_at(b, k, Fraction(w["x"]))
                if ag and v == Fraction(w["W_k(x)"]) and v < 0:
                    found = True
        if not found:
            cbad.append(name)
    check("N-rec", not cbad, "recorded control witnesses ECT(8,12) and ECT(5,6) recomputed: W_k(x) < 0 exactly%s"
          % (("; bad %s" % cbad) if cbad else ""))
    srej = []
    for t in synth:
        g = GR[(t[0], t[1], t[2], t[3], t[4])]
        rejected = not (g["pos"] == g["cells"] and g["zero"] == 0 and g["neg"] == 0)
        srej.append(rejected and ((t[4] == "negcol" and g["neg"] == g["cells"]) or
                                  (t[4] != "negcol" and g["zero"] == g["cells"])))
    check("N3", all(srej), "synthetic gate controls rejected: zero/duplicated derivative column gives H = 0 on "
          "every cell, negated column gives H < 0 on every cell (%d controls)" % len(synth))
    info("N checks %.0fs" % (time.time() - t0))

    # ---------------- T. tamper tests
    r0, th0 = chains[0]
    ect0 = certs[r0]["ect"]
    cae0 = certs[r0]["cae"]
    s120 = certs[r0]["s1s2"]
    base_ok = (not check_ect_cert(ect0, r0, th0, WR, full_cache)[0] and
               not check_gate_cert(cae0, r0, th0, GR, opts["secondary"]) and
               not check_s1s2_cert(s120, r0, th0, EU))
    check("T0", base_ok, "unaltered certificates of r=%d pass the same check functions used below" % r0)

    # A doctoring that cannot be applied to this chain's certificate counts as NOT rejected (the
    # tamper test fails); it never aborts the run.
    def ect_t(fn):
        c = copy.deepcopy(ect0)
        try:
            fn(c)
        except Exception:
            return False
        return bool(check_ect_cert(c, r0, th0, WR, full_cache)[0])

    def gate_t(fn):
        c = copy.deepcopy(cae0)
        try:
            fn(c)
        except Exception:
            return False
        return bool(check_gate_cert(c, r0, th0, GR, opts["secondary"]))

    def s_t(fn):
        c = copy.deepcopy(s120)
        try:
            fn(c)
        except Exception:
            return False
        return bool(check_s1s2_cert(c, r0, th0, EU))

    # secondary doctorings, adapted to certificates that record no secondary data (r = 14):
    # a half record is created by removing one of the two fields, or by injecting only one;
    # a wrong count is created by decrementing it, or by injecting both fields with a wrong count.
    def _sec_half(c):
        it = c["items"][6]
        if "digest_secondary" in it:
            it.pop("digest_secondary")
        else:
            it["digest_secondary"] = "0" * 64

    def _sec_count(c):
        it = c["items"][8]
        if "secondary" in it:
            it["secondary"]["pos"] -= 1
        else:
            g2 = GR[(it["mu"], it["b"], it["n0"], "secondary")]
            it["secondary"] = {"neg": g2["neg"], "pos": g2["pos"] - 1, "zero": g2["zero"]}
            it["digest_secondary"] = g2["digest"]

    def _flip_hex(s):
        return s[:-1] + ("0" if s[-1] != "0" else "1")

    def _code(c):
        c["items"][2]["wronskians"][1]["pieces"][3]["bernstein_code"] = "100"

    tam = [
        ("ECT piece deleted", ect_t(lambda c: c["items"][3]["wronskians"][2]["pieces"].pop(5))),
        ("ECT duplicate j", ect_t(lambda c: c["items"][3]["wronskians"][2]["pieces"][5].__setitem__("j", 4))),
        ("ECT degree changed", ect_t(lambda c: c["items"][0]["wronskians"][1]["pieces"][7].__setitem__(
            "degree", c["items"][0]["wronskians"][1]["pieces"][7]["degree"] + 1))),
        ("ECT knot sign flipped", ect_t(lambda c: c["items"][4]["wronskians"][3]["pieces"][9].__setitem__("knot_sign", -1))),
        ("ECT Wronskian deleted", ect_t(lambda c: c["items"][-1]["wronskians"].pop())),
        ("ECT item b changed", ect_t(lambda c: c["items"][1].__setitem__("b", c["items"][1]["b"] + 1))),
        ("ECT code changed, leaf count stale", ect_t(_code)),
        ("gate digest hex digit", gate_t(lambda c: c["items"][5].__setitem__("digest_primary", _flip_hex(c["items"][5]["digest_primary"])))),
        ("gate item removed", gate_t(lambda c: c["items"].pop(7))),
        ("gate cell count", gate_t(lambda c: c["items"][9].__setitem__("cells", c["items"][9]["cells"] - 1))),
        ("gate recipe changed", gate_t(lambda c: c["points"].__setitem__("primary", c["points"]["primary"].replace("64", "63")))),
        ("gate fallback injected", gate_t(lambda c: c["items"][2]["fallback_exceptions"].append({"cell": [0], "point": ["1/2"]}))),
        ("gate negative count", gate_t(lambda c: c["items"][3].__setitem__("negative_count", 1))),
        ("S2 value +1", s_t(lambda c: c["S2_values_required"]["4"][9]["D"].__setitem__(3, str(int(c["S2_values_required"]["4"][9]["D"][3]) + 1)))),
        ("S2 value deleted", s_t(lambda c: c["S2_values_required"]["2"][5]["D"].pop())),
        ("S1 value changed", s_t(lambda c: c["S1_values"]["3"][4].__setitem__("K", str(Fraction(c["S1_values"]["3"][4]["K"]) + Fraction(1, 10 ** 60))))),
    ]
    if opts["secondary"]:
        tam.append(("gate secondary record made half", gate_t(_sec_half)))
        tam.append(("gate secondary count wrong", gate_t(_sec_count)))
    check("T1-T3", all(rj for _, rj in tam), "%d doctored copies, all rejected: %s"
          % (len(tam), "; ".join("%s=%s" % (n, "rejected" if rj else "ACCEPTED") for n, rj in tam)))

    # ---------------- verdict
    nfail = sum(1 for _, ok, _ in RESULTS if not ok)
    print("checks: %d, failed: %d, wall time %.0fs" % (len(RESULTS), nfail, time.time() - t_start))
    if nfail == 0:
        print("VERIFIED")
        return 0
    print("NOT VERIFIED")
    return 1


def check_s1s2_cert(cert, r, theta, EU):
    """S2 (input) and S1 (cross-check) against recomputation. Failure strings start with S2/S1."""
    fails = []
    try:
        if cert.get("r") != r or cert.get("theta") != theta:
            fails.append("S2 r/theta mismatch")
        vals = cert.get("S2_values_required", {})
        if sorted(vals.keys(), key=int) != [str(m) for m in range(1, r + 1)]:
            fails.append("S2 m keys")
        n_req = 0
        for m in range(1, r + 1):
            rows = vals.get(str(m), [])
            if [row.get("n") for row in rows] != list(range(0, theta - 1)):
                fails.append("S2 m=%d: n list is not 0..theta-2" % m)
                continue
            for row in rows:
                n = row["n"]
                D = row["D"]
                if len(D) != n + 1:
                    fails.append("S2 m=%d n=%d: wrong number of k values" % (m, n))
                    continue
                for k in range(n + 1):
                    v = EU.Dm(m, n, k)
                    n_req += 1
                    if not (v > 0 and str(v) == D[k]):
                        fails.append("S2 m=%d n=%d k=%d: recomputed %d, cert %s" % (m, n, k, v, D[k][:20]))
                    if (m <= 6 or (m + n + k) % 7 == 0) and n >= 1:
                        fr = det_fraction([[EU.E(n + i, k + j) for j in range(m)] for i in range(m)])
                        if fr != v:
                            fails.append("S2 cross-check m=%d n=%d k=%d" % (m, n, k))
        if not (n_req == r * theta * (theta - 1) // 2 == cert.get("S2_count_required")
                == cert.get("S2_count_required_formula")):
            fails.append("S2 counts")
        if not (cert.get("S2_required_nmax") == theta - 2 and cert.get("S2_required_all_positive") is True
                and cert.get("pass_S2") is True and cert.get("pass") is True):
            fails.append("S2 flags")
        # margin (not an input): theta-1 <= n <= nmax
        nmax = cert.get("S2_margin_nmax")
        cnt = 0
        mpos = True
        for m in range(1, r + 1):
            for n in range(theta - 1, nmax + 1):
                for k in range(n + 1):
                    cnt += 1
                    if not EU.Dm(m, n, k) > 0:
                        mpos = False
        if not (mpos and cnt == cert.get("S2_count_margin") and cert.get("S2_margin_all_positive") is True):
            fails.append("S2 margin")
        # S1
        s1 = cert.get("S1_values", {})
        if sorted(s1.keys(), key=int) != [str(m) for m in range(1, r + 1)]:
            fails.append("S1 m keys")
        n1 = 0
        for m in range(1, r + 1):
            lst = s1.get(str(m), [])
            if [Fraction(e["sigma"]) for e in lst] != [Fraction(2 * i + 1, 2) for i in range(theta)]:
                fails.append("S1 m=%d: sigma list is not Sigma_theta" % m)
                continue
            for idx, e in enumerate(lst):
                sigma = Fraction(e["sigma"])
                v = s1_value(m, theta, sigma)
                n1 += 1
                if not (v > 0 and v == Fraction(e["K"])):
                    fails.append("S1 m=%d sigma=%s differs or not > 0" % (m, e["sigma"]))
                if (m + idx) % 5 == 0 and s1_value_fraction(m, theta, sigma) != v:
                    fails.append("S1 Cox-de Boor cross-check m=%d sigma=%s" % (m, e["sigma"]))
            tri = Fraction(1)
            for l in range(m):
                tri *= Fraction(1, (1 << (theta + l - 1)) * fact(theta + l - 1))
            if s1_value(m, theta, Fraction(2 * theta - 1, 2)) != tri:
                fails.append("S1 m=%d triangular product" % m)
        if not (n1 == r * theta == cert.get("S1_count") and cert.get("S1_all_positive") is True
                and cert.get("S1_last_equals_triangular_product") is True and cert.get("pass_S1_crosscheck") is True):
            fails.append("S1 counts/flags")
    except (KeyError, TypeError, ValueError, AttributeError) as ex:
        fails.append("S2 malformed certificate (%r)" % (ex,))
    return fails


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
