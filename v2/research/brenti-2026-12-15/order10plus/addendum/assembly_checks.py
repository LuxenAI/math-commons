#!/usr/bin/env python3
"""Independent assembly sanity checks for order10plus/ADDENDUM.md (Theorems T_10 .. T_14).

Run from anywhere (paths are resolved from this file's location):

    nice python3 -I -B addendum/assembly_checks.py > SCRATCH/assembly_checks.log 2>&1

Options:
    --chains 10,11,12,13,14   chains (r) to check; theta is fixed per r: 10:17 11:19 12:22 13:24 14:26
    --no-flint                never use python-flint (pure-Python determinants; the full gate replay is then
                              replaced by a capped one, see --gate-cap)
    --gate-cap N              replay the digest of every gate item with at most N cells (default: no cap if flint
                              is available, 3000 otherwise); larger items are sampled (H > 0 at sampled cells)
    --direct-full LIST        orders r whose exhaustive minor census is also redone by direct determinants
                              (default: 10 if flint is available, none otherwise)
    --quick                   development mode: small caps everywhere (not for the record)

What it is.  A second, independent sanity layer for the assembly of the theorems T_r of ../ADDENDUM.md.  It is
NOT a proof step except where ../ADDENDUM.md says so (it says so nowhere: every input of T_r has its own
certificate and its own independent checks).  It

  * checks that the evidence files are the ones the addendum cites (hashes, verdict lines, verifier logs);
  * re-checks the conventions (Eulerian numbers, E(n,k) = A(n+1,k), B-splines, L1);
  * re-checks the structure of every certificate of the chains r = 10..14 against Corollary 5.1 / Theorem 7.3 of
    ../../gluing-ae/GLUING-AE.md, recomputes the ECT knot, midpoint and split-point values, every threshold
    witness, every S2 value, every S1 value, and replays the (C_ae) gate digests with its own evaluator;
  * runs bounded sanity checks of the r-independent lemmas at orders 10..14 (window, (3.1), Lemma T, L4, K on
    Omega°, Lemma 2.3 identity, C2 identities, C3 bookkeeping);
  * EXHAUSTIVE MINOR CENSUS: for every certified r, every r x r minor of (E(a,b))_{0<=a,b<=r+4} is computed exactly;
    each admissible one (b_s <= a_s for all s) must be > 0 and each other one must be = 0.

Arithmetic.  Python int and fractions.Fraction only, plus (optionally) python-flint fmpz_mat.det, which is exact.
No floating point is used anywhere; every sign is decided on an exact value.

Provenance.  Written from the definitions in ../../gluing-ae/GLUING-AE.md, ../../gluing/GLUING.md section 1,
../../order7plus/ADDENDUM.md sections 1, 4, 5 and the certificate JSON files.  It imports nothing from the
repository and was written without reading the code of the certifier (../*.py), of the blind verifier
(../verify/verify.py) or of ../../order7plus/addendum/assembly_checks.py.  The only certifier-side information
used is what the certificates state about themselves (field names, the point recipes and the digest line format).
"""

import argparse
import hashlib
import json
import os
import random
import re
import sys
import time
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial

T_START = time.time()
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)            # .../order10plus
ROOT = os.path.dirname(BASE)            # .../brenti-2026-12-15

CHAINS = {10: 17, 11: 19, 12: 22, 13: 24, 14: 26}
GLUING_AE_SHA = "fe475b76d66e39a76bb748d4e139fabbb011ab75a0998004df091007d5e11e5a"
VERIFY_PY_SHA = "543d4cf3011e74031009378bf9e2858e3e4d6bf1b8957277c9d519fe901ef129"

try:
    import flint  # noqa: F401
    HAVE_FLINT = True
except Exception:  # pragma: no cover
    HAVE_FLINT = False
USE_FLINT = HAVE_FLINT

RESULTS = []


def report(tag, ok, msg):
    RESULTS.append((tag, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {msg}", flush=True)


def info(msg):
    print(f"       {msg}", flush=True)


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ----------------------------------------------------------------------------------------------------------------
# exact determinants
# ----------------------------------------------------------------------------------------------------------------

def det_bareiss(A):
    """Exact determinant of a square integer matrix (fraction-free Bareiss with row pivoting)."""
    n = len(A)
    if n == 0:
        return 1
    M = [list(row) for row in A]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            p = next((i for i in range(k + 1, n) if M[i][k] != 0), None)
            if p is None:
                return 0
            M[k], M[p] = M[p], M[k]
            sign = -sign
        pk = M[k][k]
        rowk = M[k]
        for i in range(k + 1, n):
            rowi = M[i]
            aik = rowi[k]
            for j in range(k + 1, n):
                v = rowi[j] * pk - aik * rowk[j]
                q, rem = divmod(v, prev)
                if rem:
                    raise ArithmeticError("Bareiss division not exact")
                rowi[j] = q
            rowi[k] = 0
        prev = pk
    return sign * M[n - 1][n - 1]


def det_int(A):
    if not A:
        return 1
    if USE_FLINT:
        return int(flint.fmpz_mat([list(r) for r in A]).det())
    return det_bareiss(A)


def det_frac(A):
    """Exact determinant of a square matrix of Fractions (Gaussian elimination over Q)."""
    n = len(A)
    M = [[Fraction(x) for x in row] for row in A]
    d = Fraction(1)
    for k in range(n):
        p = next((i for i in range(k, n) if M[i][k] != 0), None)
        if p is None:
            return Fraction(0)
        if p != k:
            M[k], M[p] = M[p], M[k]
            d = -d
        d *= M[k][k]
        inv = 1 / M[k][k]
        for i in range(k + 1, n):
            f = M[i][k] * inv
            if f:
                for j in range(k, n):
                    M[i][j] -= f * M[k][j]
    return d


def leading_minors(A):
    """All leading principal minors of a square integer matrix (Bareiss without pivoting; on a zero pivot the
    remaining minors are computed directly)."""
    n = len(A)
    M = [list(r) for r in A]
    out = []
    prev = 1
    for k in range(n):
        pk = M[k][k]
        if pk == 0:
            for kk in range(k, n):
                out.append(det_int([row[:kk + 1] for row in A[:kk + 1]]))
            return out
        out.append(pk)
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                v = M[i][j] * pk - M[i][k] * M[k][j]
                q, rem = divmod(v, prev)
                if rem:
                    raise ArithmeticError("leading minors: division not exact")
                M[i][j] = q
            M[i][k] = 0
        prev = pk
    return out


# ----------------------------------------------------------------------------------------------------------------
# Eulerian numbers
# ----------------------------------------------------------------------------------------------------------------

NMAX_E = 90
E = [[0] * (NMAX_E + 2) for _ in range(NMAX_E + 1)]
E[0][0] = 1
for _n in range(1, NMAX_E + 1):
    for _k in range(_n + 1):
        E[_n][_k] = (_k + 1) * E[_n - 1][_k] + ((_n + 1 - _k) * E[_n - 1][_k - 1] if _k >= 1 else 0)


def Eul(n, k):
    if n < 0 or k < 0 or k > n:
        return 0
    return E[n][k]


def eulerian_explicit(n, k):
    """A(n,k) = sum_{j<=k} (-1)^j C(n+1,j) (k+1-j)^n (descents counted from 0)."""
    return sum((-1) ** j * comb(n + 1, j) * (k + 1 - j) ** n for j in range(k + 1))


def D(m, n, k):
    return det_int([[Eul(n + i, k + j) for j in range(m)] for i in range(m)])


def minor_E(rows, cols):
    return det_int([[Eul(a, b) for b in cols] for a in rows])


# ----------------------------------------------------------------------------------------------------------------
# cardinal B-splines, knots 0..q (M_1 = 1_[0,1))
# ----------------------------------------------------------------------------------------------------------------

def bs_scaled(q, X, W):
    """(q-1)! W^(q-1) M_q(X/W) for q >= 2, an integer (truncated powers)."""
    s = 0
    e = q - 1
    for nu in range(q + 1):
        y = X - nu * W
        if y <= 0:
            break
        s += (-1) ** nu * comb(q, nu) * y ** e
    return s


def dbs_scaled(q, d, X, W):
    """(q-1)! W^(q-1) M_q^{(d)}(X/W) for 0 <= d <= q-2 (two-sided derivative), an integer."""
    assert 0 <= d <= q - 2
    e = q - 1 - d
    s = 0
    for nu in range(q + 1):
        y = X - nu * W
        if y <= 0:
            break
        s += (-1) ** nu * comb(q, nu) * y ** e
    return (factorial(q - 1) // factorial(e)) * W ** d * s


def Mq(q, x):
    """Exact M_q(x) for rational x."""
    x = Fraction(x)
    if q == 1:
        return Fraction(1) if 0 <= x < 1 else Fraction(0)
    return Fraction(bs_scaled(q, x.numerator, x.denominator), factorial(q - 1) * x.denominator ** (q - 1))


def M_cdb(q, x, memo=None):
    """Cox-de Boor recursion for cardinal B-splines: M_q(x) = (x M_{q-1}(x) + (q-x) M_{q-1}(x-1)) / (q-1)."""
    if memo is None:
        memo = {}
    key = (q, x)
    if key in memo:
        return memo[key]
    if q == 1:
        v = Fraction(1) if 0 <= x < 1 else Fraction(0)
    else:
        v = (x * M_cdb(q - 1, x, memo) + (q - x) * M_cdb(q - 1, x - 1, memo)) / (q - 1)
    memo[key] = v
    return v


def Mq_deriv(q, d, x):
    """Exact M_q^{(d)}(x), d <= q-2."""
    x = Fraction(x)
    return Fraction(dbs_scaled(q, d, x.numerator, x.denominator), factorial(q - 1) * x.denominator ** (q - 1))


# ----------------------------------------------------------------------------------------------------------------
# 0. evidence files
# ----------------------------------------------------------------------------------------------------------------

def check_evidence(chains):
    p = os.path.join(ROOT, "gluing-ae", "GLUING-AE.md")
    h = sha256_file(p)
    report("H0 GLUING-AE", h == GLUING_AE_SHA, f"gluing-ae/GLUING-AE.md sha256 = {h[:16]}... (pinned {GLUING_AE_SHA[:16]}...)")

    # every row of order10plus/SHA256SUMS
    rows = []
    with open(os.path.join(BASE, "SHA256SUMS")) as f:
        for line in f:
            if line.strip():
                hx, name = line.split(None, 1)
                rows.append((hx, name.strip().lstrip("*")))
    bad = [name for hx, name in rows if sha256_file(os.path.join(BASE, name)) != hx]
    report("H1 SHA256SUMS", not bad and len(rows) == 105,
           f"{len(rows)} rows of order10plus/SHA256SUMS recomputed, {len(bad)} mismatches {bad[:3]}")
    sums = {name: hx for hx, name in rows}

    summary = json.load(open(os.path.join(BASE, "certs", "summary.json")))
    chains_by_r = {c["r"]: c for c in summary["chains"]}
    for r in chains:
        th = CHAINS[r]
        names = [f"certs/threshold_r{r}.json", f"certs/ect_r{r}_t{th}.json", f"certs/cae_r{r}_t{th}.json",
                 f"certs/s1s2_r{r}_t{th}.json"]
        cur = {n: sha256_file(os.path.join(BASE, n)) for n in names}
        ch = chains_by_r.get(r, {})
        ok = all(cur[n] == sums.get(n) for n in names)
        ok = ok and all(ch.get("files_sha256", {}).get(n) == cur[n] for n in names)
        ok = ok and ch.get("theta") == th and ch.get("all_finite_inputs_of_theorem_7_3_certified") is True
        report(f"H2 r={r}", ok, "certificates = SHA256SUMS = summary.json files_sha256; summary verdict "
               f"all_finite_inputs_of_theorem_7_3_certified = {ch.get('all_finite_inputs_of_theorem_7_3_certified')}")

        # certifier's own verdict lines (data only)
        logs = os.path.join(BASE, "logs")

        def has(name, pat):
            try:
                return re.search(pat, open(os.path.join(logs, name)).read()) is not None
            except OSError:
                return False
        ok = has(f"ect_r{r}_t{th}.log", r"ALL ITEMS PASS")
        ok = ok and has(f"verify_ect_r{r}_t{th}.log", r"ALL ECT ITEMS VERIFIED")
        ok = ok and has(f"cae_r{r}_t{th}.log", r"ALL ITEMS PASS")
        ok = ok and has(f"s1s2_r{r}_t{th}.log", r"S2 PASS, margin PASS, S1 cross-check PASS")
        ok = ok and has(f"threshold_r{r}.log", rf"candidate theta = {th};")
        if r == 14:
            parts = []
            for part in ("part0of2", "part1of2"):
                txt = open(os.path.join(logs, f"cae_replay_r14_t26_{part}.log")).read()
                mm = re.search(r"items \[([0-9, ]+)\]\): 39 of 78", txt)
                parts.append(None if mm is None else [int(x) for x in mm.group(1).split(",")])
            ok = ok and None not in parts and sorted(parts[0] + parts[1]) == list(range(78))
            rep = "replay parts 0/2 and 1/2 partition the 78 items"
        else:
            ok = ok and has(f"cae_replay_r{r}_t{th}.log", r"ALL ITEMS REPLAYED")
            rep = "replay: ALL ITEMS REPLAYED"
        report(f"H3 r={r}", ok, f"certifier verdict lines present (ECT ALL ITEMS PASS; 2nd route ALL ECT ITEMS VERIFIED; "
               f"gate ALL ITEMS PASS; {rep}; S1/S2 PASS; threshold candidate {th})")

        # blind verifier log
        vl = os.path.join(BASE, "verify", "logs", f"verify_r{r}.txt")
        txt = open(vl).read()
        ok = txt.startswith(f"verify.py sha256 {VERIFY_PY_SHA}")
        ok = ok and "checks: 32, failed: 0" in txt and "\nVERIFIED\n" in txt and "exit=0" in txt
        for n in names:
            ok = ok and f"{cur[n]}  {n}" in txt
        ok = ok and sha256_file(os.path.join(BASE, "verify", "verify.py")) == VERIFY_PY_SHA
        report(f"H4 r={r}", ok, f"blind verifier log verify/logs/verify_r{r}.txt: verify.py {VERIFY_PY_SHA[:8]}..., "
               "certificate hashes = current files, 32 checks, 0 failed, VERIFIED, exit=0")

    if 10 in chains:
        # the (10,17) ECT items of ../../order7plus/certs/chain_m10_a17_leafc.json (an earlier session's certificate)
        o7 = os.path.join(ROOT, "order7plus", "certs", "chain_m10_a17_leafc.json")
        oc = json.load(open(o7))
        ours = json.load(open(os.path.join(BASE, "certs", "ect_r10_t17.json")))
        theirs = [it for it in oc["items"] if it.get("item") == "ECT"]
        ok = sha256_file(o7) == "46579e6a9fe94f401780476e01c836376c6c6f61772382ba8ccbeaec904a18eb"
        ok = ok and sorted((it["mu"], it["b"]) for it in theirs) == [(mu, 27 - mu) for mu in range(2, 11)]
        ok = ok and all(it["pass"] is True for it in theirs)
        mine = {(it["mu"], it["b"]): it for it in ours["items"]}
        npieces = 0
        for it in theirs:
            o = mine[(it["mu"], it["b"])]
            for w1, w2 in zip(it["wronskians"], o["wronskians"]):
                ok = ok and w1["k"] == w2["k"] and len(w1["pieces"]) == len(w2["pieces"])
                for p1, p2 in zip(w1["pieces"], w2["pieces"]):
                    npieces += 1
                    ok = ok and (p1["j"], p1["degree"], p1["bernstein_code"]) == (p2["j"], p2["degree"],
                                                                                    p2["bernstein_code"])
                    ok = ok and p1["bernstein_ok"] is True and p1.get("sturm_ok") is True
        lg = open(os.path.join(BASE, "logs", "r10_check_chain_ect_order7plus_cert.log")).read()
        ok = ok and "verified here: 9/9 ECT items" in lg and "ALL ECT ITEMS VERIFIED" in lg
        report("H5 r=10", ok, f"order7plus/certs/chain_m10_a17_leafc.json (46579e6a...): its 9 ECT items = ECT(mu, 27-mu), "
               f"mu = 2..10, all pass (Bernstein and Sturm), and on all {npieces} pieces have the same degrees and "
               "Bernstein codes as certs/ect_r10_t17.json; logs/r10_check_chain_ect_order7plus_cert.log: 9/9 ECT items, "
               "ALL ECT ITEMS VERIFIED")


# ----------------------------------------------------------------------------------------------------------------
# 1. conventions
# ----------------------------------------------------------------------------------------------------------------

def descents(p):
    return sum(1 for i in range(len(p) - 1) if p[i] > p[i + 1])


def check_conventions():
    bad = 0
    for n in range(0, 8):
        cnt = [0] * (n + 2)
        for p in permutations(range(n + 1)):
            cnt[descents(p)] += 1
        for k in range(n + 2):
            if cnt[k] != Eul(n, k):
                bad += 1
    for n in range(0, 61):
        for k in range(0, n + 3):
            if Eul(n, k) != (eulerian_explicit(n + 1, k) if k <= n else 0):
                bad += 1
            if (k <= n) != (Eul(n, k) > 0):
                bad += 1
        if Eul(n, n) != 1:
            bad += 1
    report("P0 Eulerian", bad == 0, "E(n,k) = #perms of {1..n+1} with k descents (n <= 7, brute force) = recurrence = "
           "explicit sum (n <= 60); E(n,n) = 1; E(n,k) > 0 iff 0 <= k <= n; no index shift")

    bad = 0
    cnt = 0
    for N in range(0, 46):
        for k in range(-2, N + 3):
            lhs = Eul(N, k)
            rhs = factorial(N + 1) * Mq(N + 2, k + 1)
            cnt += 1
            if Fraction(lhs) != rhs:
                bad += 1
    report("P1 L1", bad == 0, f"E(N,k) = (N+1)! M_(N+2)(k+1) for N <= 45, -2 <= k <= N+2 ({cnt} identities)")

    rng = random.Random(20261216)
    bad = 0
    cnt = 0
    for _ in range(400):
        q = rng.randint(1, 41)
        x = Fraction(rng.randint(-64, 64 * (q + 1)), rng.choice([1, 2, 64, 1024, 1009]))
        cnt += 1
        if Mq(q, x) != M_cdb(q, x):
            bad += 1
    for q in range(1, 30):
        for X in range(-2, q + 3):
            cnt += 1
            if Mq(q, X) != M_cdb(q, Fraction(X)):
                bad += 1
    report("P2 B-splines", bad == 0, f"truncated powers = Cox-de Boor at {cnt} exact points (q <= 41, incl. all integers)")

    bad = 0
    cnt = 0
    for _ in range(300):
        q = rng.randint(3, 41)
        d = rng.randint(1, q - 2)
        x = Fraction(rng.randint(-16, 64 * (q + 1)), rng.choice([1, 4, 64, 1024]))
        lhs = Mq_deriv(q, d, x)
        rhs = sum((-1) ** nu * comb(d, nu) * Mq(q - d, x - nu) for nu in range(d + 1))
        cnt += 1
        if lhs != rhs:
            bad += 1
    report("P3 derivatives", bad == 0, f"M_q^(d)(x) = sum_nu (-1)^nu C(d,nu) M_(q-d)(x-nu) at {cnt} exact points "
           "(d <= q-2; integers included, so the two-sided derivative at knots is the truncated-power formula)")


# ----------------------------------------------------------------------------------------------------------------
# 2. (A_mu): ECT certificates
# ----------------------------------------------------------------------------------------------------------------

def parse_code(code):
    """Preorder code of a dyadic tree on [0,1): '0' leaf, '1' split at the midpoint.  Returns (leaves, splits)."""
    pos = 0
    leaves = []
    splits = []

    def rec(lo, hi, depth):
        nonlocal pos
        if pos >= len(code) or depth > 60:
            raise ValueError("bad code")
        ch = code[pos]
        pos += 1
        if ch == "0":
            leaves.append((lo, hi))
        elif ch == "1":
            mid = (lo + hi) / 2
            splits.append(mid)
            rec(lo, mid, depth + 1)
            rec(mid, hi, depth + 1)
        else:
            raise ValueError("bad code symbol")
    rec(Fraction(0), Fraction(1), 0)
    if pos != len(code):
        raise ValueError("trailing code")
    return leaves, splits


def wronskian_matrix(b, mu, X, W):
    """[(q-1)! W^(q-1) M_q^{(d)}(X/W)]_{d, i < mu}, q = b+i: column i is a positive multiple of column i of the
    Wronskian matrix [M_{b+i}^{(d)}(x)]_{d,i}."""
    return [[dbs_scaled(b + i, d, X, W) for i in range(mu)] for d in range(mu)]


def wronskians_at(b, mu, X, W):
    """Exact W_k(X/W), k = 1..mu, as Fractions."""
    lm = leading_minors(wronskian_matrix(b, mu, X, W))
    out = []
    sc = 1
    for k in range(mu):
        q = b + k
        sc *= factorial(q - 1) * W ** (q - 1)
        out.append(Fraction(lm[k], sc))
    return out


def check_ect(r, th):
    cert = json.load(open(os.path.join(BASE, "certs", f"ect_r{r}_t{th}.json")))
    items = cert["items"]
    want = [(mu, th + r - mu) for mu in range(2, r + 1)]
    got = [(it["mu"], it["b"]) for it in items]
    ok = cert.get("pass") is True and cert.get("r") == r and cert.get("theta") == th and sorted(got) == want
    ok = ok and all(b >= mu + 1 for mu, b in got) and th >= r + 1
    nW = nleaves = nsplitpieces = 0
    problems = []
    splitpts = []   # (mu, b, k, x)
    for it in items:
        mu, b = it["mu"], it["b"]
        ks = [w["k"] for w in it["wronskians"]]
        if ks != list(range(1, mu + 1)) or it.get("pass") is not True:
            problems.append(("klist", mu))
        itl = 0
        for w in it["wronskians"]:
            k = w["k"]
            nW += 1
            js = [p["j"] for p in w["pieces"]]
            if js != list(range(b)):
                problems.append(("pieces", mu, k))
            wl = 0
            for pc in w["pieces"]:
                if not (pc.get("piece_ok") and pc.get("bernstein_ok")):
                    problems.append(("flag", mu, k, pc["j"]))
                if pc["degree"] != k * (b - 1):
                    problems.append(("degree", mu, k, pc["j"]))
                if pc["j"] >= 1 and not (pc.get("knot_equal") is True and pc.get("knot_sign") == 1):
                    problems.append(("knot", mu, k, pc["j"]))
                try:
                    leaves, splits = parse_code(pc["bernstein_code"])
                except ValueError:
                    problems.append(("code", mu, k, pc["j"]))
                    continue
                if len(leaves) != pc["bernstein_leaves"]:
                    problems.append(("leafcount", mu, k, pc["j"]))
                if splits:
                    nsplitpieces += 1
                    for t in splits:
                        splitpts.append((mu, b, k, pc["j"] + t))
                wl += len(leaves)
            if wl != w["leaves"]:
                problems.append(("wleaves", mu, k))
            itl += wl
        if itl != it["leaves"]:
            problems.append(("itleaves", mu))
        nleaves += itl
    ok = ok and not problems and nW == r * (r + 1) // 2 - 1
    report(f"A1 r={r}", ok, f"ECT certificate: item list = ECT(mu, {th + r}-mu), mu = 2..{r} (theta = {th} >= r+1), "
           f"{nW} Wronskians k = 1..mu, pieces j = 0..b-1 each once, every piece accepted, degree = k(b-1), "
           f"preorder codes well formed, {nleaves} Bernstein leaves ({nsplitpieces} piece(s) subdivided), interior "
           f"knots recorded equal and > 0; problems: {problems[:3]}")

    # exact values at every interior knot, every piece midpoint, every split point
    nk = nm = 0
    bad = []
    for mu, b in want:
        for j in range(1, b):
            vals = wronskians_at(b, mu, j, 1)
            nk += mu
            bad += [("knot", mu, b, k + 1, j) for k, v in enumerate(vals) if v <= 0]
        for j in range(b):
            vals = wronskians_at(b, mu, 2 * j + 1, 2)
            nm += mu
            bad += [("mid", mu, b, k + 1, j) for k, v in enumerate(vals) if v <= 0]
    ns = 0
    for mu, b, k, x in splitpts:
        v = wronskians_at(b, mu, x.numerator, x.denominator)[k - 1]
        ns += 1
        if v <= 0:
            bad.append(("split", mu, b, k, x))
    report(f"A2 r={r}", not bad, f"own Wronskian evaluator: W_k > 0 at all {nk} interior-knot values, {nm} piece-midpoint "
           f"values and {ns} split-point value(s) {[str(x) for *_, x in splitpts]} (sanity; the proof is the Bernstein "
           f"certificate); bad: {bad[:3]}")

    thr = json.load(open(os.path.join(BASE, "certs", f"threshold_r{r}.json")))
    rej = thr["rejected"]
    ok = thr["candidate"] == th and thr["r"] == r and sorted(x["theta"] for x in rej) == list(range(r + 1, th))
    nbad = 0
    for x in rej:
        tp = x["theta"]
        mu, b, k = x["mu"], x["b"], x["k"]
        pt = Fraction(x["x"])
        ok = ok and mu == r and b == tp and 0 < pt < b
        v = wronskians_at(b, mu, pt.numerator, pt.denominator)[k - 1]
        if not (v < 0 and v == Fraction(x["W_k(x)"]) and x["sign"] == -1):
            nbad += 1
    report(f"A3 r={r}", ok and nbad == 0, f"threshold: candidate {th}, rejected theta' = {r + 1}..{th - 1}, each at the top "
           f"stage ECT({r},theta'); all {len(rej)} witnesses W_k(x) recomputed exactly by the own evaluator: < 0 and "
           "equal to the stored value (control: the evaluator sees negative values)")


# ----------------------------------------------------------------------------------------------------------------
# 3. (C_ae,mu): the gate
# ----------------------------------------------------------------------------------------------------------------

def gate_cells(N, b, n0):
    """Lexicographic enumeration of {c : b <= c_1 <= ... <= c_N, c_r <= b + n0 + r - 2} (GLUING-AE Lemma 3.3)."""
    c = [0] * N

    def rec(pos, lo):
        hi = b + n0 + (pos + 1) - 2
        for v in range(lo, hi + 1):
            c[pos] = v
            if pos == N - 1:
                yield tuple(c)
            else:
                yield from rec(pos + 1, v)
    yield from rec(0, b)


def count_cells_dp(N, b, n0):
    """Number of cells by dynamic programming over the last value (independent of the enumeration)."""
    hi = lambda pos: b + n0 + pos - 2        # noqa: E731  (pos is 1-based)
    cur = {v: 1 for v in range(b, hi(1) + 1)}
    for pos in range(2, N + 1):
        nxt = {}
        for v in range(b, hi(pos) + 1):
            nxt[v] = sum(cnt for w, cnt in cur.items() if w <= v)
        cur = nxt
    return sum(cur.values())


def recipe_u(c, kind):
    us = []
    i = 0
    n = len(c)
    while i < n:
        j = i
        while j < n and c[j] == c[i]:
            j += 1
        g = j - i
        for k in range(g):
            if kind == "primary":
                us.append((k + 1) * (64 // (g + 1)))
            else:
                us.append((k + 1) * (1000 // (g + 1)) + 3)
        i = j
    return us


def gate_item(mu, b, n0, kind, cells_iter, want_digest=True):
    """Exact H^{(mu,b)}_{n0-1} at the recipe point of each cell; returns (digest, n, pos, zero, neg)."""
    W = 64 if kind == "primary" else 1024
    qs = [b + 1 + i for i in range(mu - 1)]
    S = 1
    for q in qs:
        S *= factorial(q - 1) * W ** (q - 1)
    dcols = [[dbs_scaled(q, d, b * W, W) for q in qs] for d in range(n0 - 1)]
    cache = {}
    h = hashlib.sha256()
    n = pos = zero = neg = 0
    nrow = mu - 1
    for c in cells_iter:
        u = recipe_u(c, kind)
        cols = list(dcols)
        for cr, ur in zip(c, u):
            if not (0 < ur < W):
                raise AssertionError("recipe point not inside the unit interval")
            X = cr * W + ur
            col = cache.get(X)
            if col is None:
                col = [bs_scaled(q, X, W) for q in qs]
                cache[X] = col
            cols.append(col)
        mat = [[cols[j][i] for j in range(nrow)] for i in range(nrow)]
        dt = det_int(mat)
        n += 1
        if dt > 0:
            pos += 1
        elif dt == 0:
            zero += 1
        else:
            neg += 1
        if want_digest:
            H = Fraction(dt, S)
            h.update(f"{','.join(map(str, c))}|{','.join(map(str, u))}|{W}|{H.numerator}/{H.denominator}\n".encode())
    return h.hexdigest(), n, pos, zero, neg


def check_gate(r, th, cap, secondary_rs, quick):
    cert = json.load(open(os.path.join(BASE, "certs", f"cae_r{r}_t{th}.json")))
    items = cert["items"]
    want = sorted((mu, th + r - mu, n0) for mu in range(3, r + 1) for n0 in range(2, mu))
    got = sorted((it["mu"], it["b"], it["n0"]) for it in items)
    ok = (cert.get("pass") is True and got == want and len(items) == comb(r - 1, 2) and cert["r"] == r
          and cert["theta"] == th)
    ok = ok and cert["points"]["primary"].startswith("t_k = (k+1)*floor(64/(g+1))/64")
    ok = ok and cert["digest_line_format"].startswith("c_1,..,c_N|u_1,..,u_N|W|num/den")
    total = 0
    probs = []
    for it in items:
        mu, b, n0 = it["mu"], it["b"], it["n0"]
        N = mu - n0
        f = comb(2 * N + n0 - 1, N) - comb(2 * N + n0 - 1, N - 1)
        dp = count_cells_dp(N, b, n0)
        if not (it["N"] == N and it["cells"] == f == dp == it["cells_formula"] == it["primary_positive"]
                and it["primary_zero"] == 0 and it["primary_negative"] == 0 and it["negative_count"] == 0
                and not it["negative_values"] and not it["fallback_exceptions"] and not it["unresolved_cells"]
                and it["pass"] is True and len(it["digest_primary"]) == 64):
            probs.append(it["name"])
        sec = it.get("secondary")
        if sec is not None and not (sec["pos"] == it["cells"] and sec["zero"] == 0 and sec["neg"] == 0):
            probs.append(it["name"] + ":secondary")
        total += it["cells"]
    nsec = sum(1 for it in items if "digest_secondary" in it)
    report(f"C1 r={r}", ok and not probs and total == cert["total_cells"],
           f"gate certificate: item list = {{(mu, {th + r}-mu, n0): mu = 3..{r}, n0 = 2..mu-1}}, {len(items)} = C(r-1,2) "
           f"items; per item cells = ballot formula = own DP count = recorded positive primary values, 0 zero, "
           f"0 negative, no fallback, nothing unresolved; total {total} cells; secondary records in {nsec} items; "
           f"problems {probs[:3]}")

    # replay of the digests with the own evaluator
    t0 = time.time()
    full = 0
    sampled = 0
    ncells = 0
    bad = []
    rng = random.Random(1000 + r)
    for it in sorted(items, key=lambda t: t["cells"]):
        mu, b, n0, N = it["mu"], it["b"], it["n0"], it["N"]
        if cap is None or it["cells"] <= cap:
            dg, n, pos, zero, neg = gate_item(mu, b, n0, "primary", gate_cells(N, b, n0))
            full += 1
            ncells += n
            if not (dg == it["digest_primary"] and n == it["cells"] and pos == n):
                bad.append(it["name"])
        else:
            keep = set(rng.sample(range(it["cells"]), min(200 if not quick else 20, it["cells"])))
            sel = (c for i, c in enumerate(gate_cells(N, b, n0)) if i in keep)
            _, n, pos, zero, neg = gate_item(mu, b, n0, "primary", sel, want_digest=False)
            sampled += 1
            ncells += n
            if pos != n:
                bad.append(it["name"] + ":sample")
    mode = "every item" if sampled == 0 else f"{full} items in full (<= {cap} cells), {sampled} items sampled"
    report(f"C2 r={r}", not bad, f"own evaluator (truncated powers, rows scaled by (q-1)! 64^(q-1), "
           f"{'flint fmpz_mat.det' if USE_FLINT else 'integer Bareiss'}): {mode}; {ncells} cells evaluated, every H > 0 "
           f"at the recipe point; digest_primary reproduced for all {full} fully replayed items "
           f"[{time.time() - t0:.0f} s]; bad {bad[:3]}")

    if r in secondary_rs:
        t0 = time.time()
        bad = []
        nn = 0
        for it in items:
            if "digest_secondary" not in it:
                bad.append(it["name"] + ":absent")
                continue
            mu, b, n0, N = it["mu"], it["b"], it["n0"], it["N"]
            dg, n, pos, zero, neg = gate_item(mu, b, n0, "secondary", gate_cells(N, b, n0))
            nn += n
            if not (dg == it["digest_secondary"] and pos == n):
                bad.append(it["name"])
        report(f"C3 r={r}", not bad, f"secondary recipe (sanity, not an input): {nn} cells, every H > 0, "
               f"digest_secondary reproduced for all {len(items)} items [{time.time() - t0:.0f} s]; bad {bad[:3]}")
    elif r == 14:
        absent = all("digest_secondary" not in it and "secondary" not in it for it in items)
        report("C3 r=14", absent, "the r=14 gate certificate records no secondary-point data in any item (as stated in "
               "order10plus/README.md section 2.3 and verify/README.md section 3); not an input")


# ----------------------------------------------------------------------------------------------------------------
# 4. S2 (input) and S1 (input on route W1 of the addendum)
# ----------------------------------------------------------------------------------------------------------------

def K_staircase(m, th, sigma):
    """Exact K_{m,theta}(s^sigma), s^sigma = (sigma, ..., sigma+m-1), sigma a half-integer."""
    X0 = int(2 * sigma)
    rows = []
    S = 1
    for i in range(m):
        q = th + i
        S *= factorial(q - 1) * 2 ** (q - 1)
        rows.append([bs_scaled(q, X0 + 2 * l, 2) for l in range(m)])
    return Fraction(det_int(rows), S)


def check_S(r, th):
    cert = json.load(open(os.path.join(BASE, "certs", f"s1s2_r{r}_t{th}.json")))
    vals = cert["S2_values_required"]
    ok = cert["r"] == r and cert["theta"] == th and cert["pass_S2"] is True
    ok = ok and sorted(int(m) for m in vals) == list(range(1, r + 1))
    cnt = 0
    bad = []
    for m in range(1, r + 1):
        lst = vals[str(m)]
        if [e["n"] for e in lst] != list(range(0, th - 1)):
            bad.append(("nrange", m))
            continue
        for e in lst:
            n = e["n"]
            if len(e["D"]) != n + 1:
                bad.append(("len", m, n))
                continue
            for k in range(n + 1):
                v = D(m, n, k)
                cnt += 1
                if not (v > 0 and str(v) == e["D"][k]):
                    bad.append((m, n, k))
    need = r * th * (th - 1) // 2
    report(f"S2 r={r}", ok and not bad and cnt == need == cert["S2_count_required"],
           f"all {cnt} = r*theta(theta-1)/2 required values D_m(n,k) (m <= {r}, 0 <= k <= n <= {th - 2}) recomputed "
           f"(own E, {'flint' if USE_FLINT else 'Bareiss'}): all > 0 and equal to the certificate; bad {bad[:3]}")

    s1 = cert["S1_values"]
    bad = []
    cnt = 0
    sig_all = [Fraction(2 * t + 1, 2) for t in range(th)]
    for m in range(1, r + 1):
        lst = s1.get(str(m), [])
        if sorted(Fraction(e["sigma"]) for e in lst) != sig_all:
            bad.append(("sigmas", m))
            continue
        for e in lst:
            sg = Fraction(e["sigma"])
            v = K_staircase(m, th, sg)
            cnt += 1
            if not (v > 0 and v == Fraction(e["K"])):
                bad.append((m, str(sg)))
        last = Fraction(1)
        for l in range(m):
            last *= Fraction(1, 2 ** (th + l - 1) * factorial(th + l - 1))
        if K_staircase(m, th, Fraction(2 * th - 1, 2)) != last:
            bad.append(("triangular", m))
    report(f"S1 r={r}", not bad and cnt == r * th == cert["S1_count"],
           f"all {cnt} = r*theta staircase values K_(m,{th})(s^sigma), m <= {r}, sigma in Sigma_theta (every sigma "
           f"of the window) recomputed by the own evaluator: all > 0 and equal to the certificate; at sigma = theta-1/2 "
           f"equal to prod_l 2^(1-theta-l)/(theta+l-1)!; bad {bad[:3]}")

    # margin overlap with the R1 range (sanity only)
    bad = 0
    cnt = 0
    for m in range(1, r + 1):
        for n in range(th - 1, th + 9):
            for k in range(n + 1):
                cnt += 1
                if D(m, n, k) <= 0:
                    bad += 1
    report(f"S2+ r={r}", bad == 0, f"margin (not a proof step): D_m(n,k) > 0 for m <= {r}, {th - 1} <= n <= {th + 8}, "
           f"0 <= k <= n ({cnt} values)")


# ----------------------------------------------------------------------------------------------------------------
# 5. r-independent lemmas at orders 10..14 (sanity)
# ----------------------------------------------------------------------------------------------------------------

def mu_scaled(p, i):
    """(p-1)! 2^(p-1) M_p(i + 1/2) (an integer; for p = 1 this is M_1(i+1/2))."""
    if p == 1:
        return 1 if i == 0 else 0
    return bs_scaled(p, 2 * i + 1, 2)


def toeplitz_det(m, p, h):
    return det_int([[mu_scaled(p, h + j - l) for j in range(m)] for l in range(m)])


def G_direct(p, k, s):
    """G_{p,k}(s) = det[M_p(k+1+j-s_l)]_{l,j<m}, exact."""
    m = len(s)
    return det_frac([[Mq(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])


def check_window_and_G(chains, quick):
    bad = 0
    cnt = 0
    for r in chains:
        th = CHAINS[r]
        sig_all = {Fraction(2 * t + 1, 2) for t in range(th)}
        for n in range(th - 1, th + 301):
            p = n + 2 - th
            for k in range(n + 1):
                cnt += 1
                sigma = Fraction(min(k + 1, th)) - Fraction(1, 2)
                h = k + Fraction(1, 2) - sigma
                if not (sigma in sig_all and h.denominator == 1 and 0 <= h <= p - 1 and p >= 1
                        and ((h == 0) == (k <= th - 1))):
                    bad += 1
                # s^sigma in Omega°_{m,theta} for every m <= r
                if not (0 < sigma < th):
                    bad += 1
    report("W window", bad == 0, f"{cnt} pairs (n,k), theta in {sorted(CHAINS[r] for r in chains)}, theta-1 <= n <= "
           "theta+300: sigma = min(k+1,theta)-1/2 in Sigma_theta, h integer, 0 <= h <= p-1, h = 0 iff k <= theta-1, "
           "0 < sigma < theta (so s^sigma in Omega°_(m,theta) and is an S1 point)")

    seen = {}
    bad = 0
    ncase = 0
    for r in chains:
        th = CHAINS[r]
        for m in range(1, r + 1):
            for n in range(th - 1, th + 22):
                p = n + 2 - th
                for k in range(n + 1):
                    sigma = min(k + 1, th) - Fraction(1, 2)
                    h = int(k + Fraction(1, 2) - sigma)
                    ncase += 1
                    key = (m, p, h)
                    if key not in seen:
                        seen[key] = toeplitz_det(m, p, h)
                    if seen[key] <= 0:
                        bad += 1
    # identity (3.1): direct G at the staircase equals the Toeplitz determinant (sample)
    rng = random.Random(31)
    nid = 0
    for r in chains:
        th = CHAINS[r]
        for _ in range(6 if not quick else 2):
            m = rng.choice([1, 2, r // 2, r - 1, r])
            n = rng.randint(th - 1, th + 12)
            k = rng.choice([0, 1, th - 2, th - 1, th, n])
            k = min(k, n)
            p = n + 2 - th
            sigma = min(k + 1, th) - Fraction(1, 2)
            h = int(k + Fraction(1, 2) - sigma)
            s = [sigma + l for l in range(m)]
            g = G_direct(p, k, s)
            sc = 1 if p == 1 else factorial(p - 1) * 2 ** (p - 1)
            nid += 1
            if g != Fraction(toeplitz_det(m, p, h), sc ** m):
                bad += 1
    report("G window", bad == 0, f"G_(p,k)(s^sigma) = det[mu_(h+j-l)] > 0 for m <= r, theta-1 <= n <= theta+21, "
           f"0 <= k <= n, chains {chains} ({ncase} cases, {len(seen)} distinct (m,p,h)); identity (3.1) checked "
           f"directly in {nid} cases")

    bad = 0
    cnt = 0
    for m in range(1, 15):
        for p in range(1, 31 if not quick else 12):
            for h in range(-1, p + 1):
                v = toeplitz_det(m, p, h)
                cnt += 1
                if 0 <= h <= p - 1:
                    bad += v <= 0
                else:
                    bad += v != 0
    report("T Lemma T", bad == 0, f"det[mu_(h+j-l)]_(l,j<m) > 0 for m <= 14, p <= 30, 0 <= h <= p-1; = 0 at h = -1 and "
           f"h = p (controls); {cnt} determinants")

    # L4-TN and G >= 0 at random ordered points
    rng = random.Random(44)
    bad = 0
    pos = 0
    cnt = 0
    for m in range(10, 15):
        for _ in range(40 if not quick else 6):
            p = rng.randint(1, 24)
            j0 = rng.randint(-5, 5)
            js = [j0]
            for _r in range(1, m):
                js.append(js[-1] + 1 + (1 if rng.random() < 0.2 else 0))
            lo = js[0] * 64
            hi = (js[-1] + p) * 64
            ys = sorted(rng.sample(range(lo, hi), m))
            ys = [Fraction(y, 64) for y in ys]
            v = det_frac([[Mq(p, ys[l] - js[t]) for t in range(m)] for l in range(m)])
            cnt += 1
            bad += v < 0
            pos += v > 0
    for r in chains:
        th = CHAINS[r]
        for _ in range(12 if not quick else 3):
            m = rng.randint(2, r)
            n = rng.randint(th - 1, th + 10)
            k = rng.randint(0, n)
            p = n + 2 - th
            base = rng.randint(1, 64 * (th + 2))
            s = sorted(rng.sample(range(base, base + 64 * (m + 3)), m))
            s = [Fraction(x, 64) for x in s]
            v = G_direct(p, k, s)
            cnt += 1
            bad += v < 0
            pos += v > 0
    report("L4 sanity", bad == 0, f"{cnt} random collocation determinants det[M_p(y_l - j_r)] (m = 10..14) and "
           f"G_(p,k)(s) at random ordered s (m <= 14): none < 0 ({pos} > 0)")


def random_omega_point(rng, m, th, W=1024):
    s = []
    lo = 0
    for l in range(m):
        hi = (th + l) * W
        while True:
            x = rng.randint(lo + 1, hi - 1)
            if x % W != 0:
                break
        s.append(x)
        lo = x
    return s, W


def K_at(m, th, Xs, W):
    rows = []
    S = 1
    for i in range(m):
        q = th + i
        S *= factorial(q - 1) * W ** (q - 1)
        rows.append([bs_scaled(q, X, W) for X in Xs])
    return Fraction(det_int(rows), S)


def check_kernel_points(chains, quick):
    rng = random.Random(77)
    bad = 0
    cnt = 0
    idn = 0
    for r in chains:
        th = CHAINS[r]
        for m in range(1, r + 1):
            for _ in range(6 if not quick else 2):
                Xs, W = random_omega_point(rng, m, th)
                v = K_at(m, th, Xs, W)
                cnt += 1
                bad += v <= 0
                if m >= 2:
                    # GLUING-AE Lemma 2.3 / ADDENDUM Lemma S identity: t in (th+m-2, th+m-1)
                    s_low = Xs[:-1]          # a point of Omega°_(m-1,theta): s_(m-2) < theta+m-2
                    t = (th + m - 2) * W + rng.randint(1, W - 1)
                    lhs = K_at(m, th, s_low + [t], W)
                    rhs = Mq(th + m - 1, Fraction(t, W)) * K_at(m - 1, th, s_low, W)
                    idn += 1
                    bad += lhs != rhs
    report("K Omega°", bad == 0, f"K_(m,theta) > 0 at {cnt} random exact points of Omega°_(m,theta), m <= r, chains "
           f"{chains} (sanity of G_ae: these points are generic); the identity K_(m,a)(s,t) = M_(a+m-1)(t) K_(m-1,a)(s), "
           f"t in (a+m-2, a+m-1), of GLUING-AE Lemma 2.3 holds exactly in {idn} cases")


def is_adm(rows, cols):
    return all(c <= a for a, c in zip(rows, cols))


def disp(x):
    return x[-1] - x[0] - (len(x) - 1)


def check_C2_identities(quick):
    rng = random.Random(22)
    bad = 0
    cnt = 0
    for m in range(10, 15):
        for _ in range(20 if not quick else 3):
            # Step 1: beta consecutive, alpha admissible with d(alpha) > 0
            while True:
                a = sorted(rng.sample(range(0, 41), m))
                if disp(a) > 0:
                    b1 = rng.randint(0, a[0])
                    bt = list(range(b1, b1 + m))
                    if is_adm(a, bt):
                        break
            js = [j for j in range(a[0] + 1, a[-1]) if j not in a]
            j = rng.choice(js)
            i, l, om = a[0], a[-1], a[1:-1]
            bp = bt[:-1]
            lhs = minor_E(a, bt) * minor_E(sorted(om + [j]), bp)
            f_ij = minor_E(sorted(om + [i, j]), bt)
            f_l = minor_E(sorted(om + [l]), bp)
            f_jl = minor_E(sorted(om + [j, l]), bt)
            f_i = minor_E(sorted(om + [i]), bp)
            ok = lhs == f_ij * f_l + f_jl * f_i
            ok = ok and minor_E(a, bt) > 0 and minor_E(sorted(om + [j]), bp) > 0 and f_jl > 0 and f_i > 0
            ok = ok and f_ij >= 0 and f_l >= 0
            cnt += 1
            bad += not ok
            # Step 2: d(beta) > 0, alpha admissible
            while True:
                a = sorted(rng.sample(range(0, 41), m))
                bt = sorted(rng.sample(range(0, a[-1] + 1), m))
                if disp(bt) > 0 and is_adm(a, bt):
                    break
            js = [j for j in range(bt[0] + 1, bt[-1]) if j not in bt]
            j = rng.choice(js)
            i, l, om = bt[0], bt[-1], bt[1:-1]
            ap = a[1:]
            lhs = minor_E(a, bt) * minor_E(ap, sorted(om + [j]))
            g_ij = minor_E(a, sorted(om + [i, j]))
            g_l = minor_E(ap, sorted(om + [l]))
            g_jl = minor_E(a, sorted(om + [j, l]))
            g_i = minor_E(ap, sorted(om + [i]))
            ok = lhs == g_ij * g_l + g_jl * g_i
            ok = ok and minor_E(a, bt) > 0 and minor_E(ap, sorted(om + [j])) > 0 and g_ij > 0 and g_l > 0
            ok = ok and g_jl >= 0 and g_i >= 0
            cnt += 1
            bad += not ok
    report("C2 identities", bad == 0, f"{cnt} random Step-1/Step-2 instances of ADDENDUM section 5 on E, m = 10..14, "
           "indices <= 40: the three-term identity holds exactly and every factor has the claimed sign")


def check_C3_bookkeeping(quick):
    steps = 0
    base = 0
    bad = 0
    t0 = time.time()
    for m in range(10, 15):
        U = list(range(0, m + (3 if not quick else 1)))
        subs = list(combinations(U, m))
        for a in subs:
            for bt in subs:
                if not is_adm(a, bt):
                    continue
                a = list(a)
                bt = list(bt)
                if disp(bt) == 0:
                    if disp(a) == 0:
                        base += 1
                        bad += not (bt[0] <= a[0])
                    else:
                        js = [j for j in range(a[0] + 1, a[-1]) if j not in a]
                        bad += not js
                        i, l, om, bp = a[0], a[-1], a[1:-1], bt[:-1]
                        for j in js:
                            steps += 1
                            r1 = sorted(om + [j])
                            r2 = sorted(om + [j, l])
                            r3 = sorted(om + [i])
                            r4 = sorted(om + [i, j])
                            r5 = sorted(om + [l])
                            ok = is_adm(r1, bp) and is_adm(r2, bt) and disp(r2) < disp(a) and is_adm(r3, bp)
                            ok = ok and disp(r4) < disp(a) and is_adm(r5, bp) and len(set(r4)) == m
                            bad += not ok
                else:
                    js = [j for j in range(bt[0] + 1, bt[-1]) if j not in bt]
                    bad += not js
                    i, l, om, ap = bt[0], bt[-1], bt[1:-1], a[1:]
                    for j in js:
                        steps += 1
                        c1 = sorted(om + [j])
                        c2 = sorted(om + [i, j])
                        c3 = sorted(om + [l])
                        c4 = sorted(om + [j, l])
                        c5 = sorted(om + [i])
                        ok = is_adm(ap, c1) and is_adm(a, c2) and disp(c2) < disp(bt) and is_adm(ap, c3)
                        ok = ok and disp(c4) < disp(bt) and is_adm(ap, c5) and len(set(c4)) == m
                        bad += not ok
    report("C3 bookkeeping", bad == 0, f"m = 10..14, every admissible pair of m-subsets of {{0..m+2}}: {steps} induction "
           f"steps (every admissible j) and {base} base cases; every admissibility and dispersion claim of the two "
           f"tables of ADDENDUM section 5 holds [{time.time() - t0:.0f} s]")


# ----------------------------------------------------------------------------------------------------------------
# 6. exhaustive census of all r x r minors with indices <= r+4
# ----------------------------------------------------------------------------------------------------------------

def exact_inverse(Mat):
    """(inverse, det) of a square matrix; integer forward substitution when lower unitriangular, else Fractions."""
    N = len(Mat)
    unitri = all(Mat[i][i] == 1 for i in range(N)) and all(Mat[i][j] == 0 for i in range(N) for j in range(i + 1, N))
    if unitri:
        Inv = [[0] * N for _ in range(N)]
        for j in range(N):
            Inv[j][j] = 1
            for i in range(j + 1, N):
                Inv[i][j] = -sum(Mat[i][k] * Inv[k][j] for k in range(j, i))
        dt = 1
    else:
        A = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(N)] for i, row in enumerate(Mat)]
        dt = Fraction(1)
        for k in range(N):
            p = next(i for i in range(k, N) if A[i][k] != 0)
            if p != k:
                A[k], A[p] = A[p], A[k]
                dt = -dt
            pv = A[k][k]
            dt *= pv
            A[k] = [x / pv for x in A[k]]
            for i in range(N):
                if i != k and A[i][k] != 0:
                    f = A[i][k]
                    A[i] = [x - f * y for x, y in zip(A[i], A[k])]
        Inv = [row[N:] for row in A]
    for i in range(N):
        for j in range(N):
            if sum(Mat[i][k] * Inv[k][j] for k in range(N)) != (1 if i == j else 0):
                raise AssertionError("inverse check failed")
    return Inv, dt


def minor_census(Mat, r, collect=False, probes=None):
    """Every r x r minor of the N x N matrix Mat, N = r + 5, exactly.

    Jacobi's complementary-minor theorem: det Mat[alpha, beta] = (-1)^(sum alpha + sum beta) det(Mat)
    det(Mat^{-1}[beta^c, alpha^c]).  For every 5-subset A = alpha^c of columns of Mat^{-1}, all 5 x 5 minors of
    Mat^{-1}[:, A] are computed by exact Laplace dynamic programming over row subsets.  Admissibility of
    (alpha, beta), i.e. beta <= alpha elementwise, is equivalent to beta^c >= alpha^c elementwise (prefix counts).
    """
    N = len(Mat)
    K = N - r
    assert K == 5
    Inv, dtM = exact_inverse(Mat)
    idx_prev = {(): 0}
    levels = []
    for k in range(1, K + 1):
        cur = list(combinations(range(N), k))
        idx = {c: i for i, c in enumerate(cur)}
        trans = []
        for c in cur:
            tr = []
            for t, row in enumerate(c):
                prev = c[:t] + c[t + 1:]
                tr.append((row, idx_prev[prev], 1 if (t + k - 1) % 2 == 0 else -1))
            trans.append(tr)
        levels.append(trans)
        idx_prev = idx
    top = list(combinations(range(N), K))
    par = [sum(t) & 1 for t in top]
    full = tuple(range(N))
    cnt = {"adm_pos": 0, "adm_zero": 0, "adm_neg": 0, "inadm_zero": 0, "inadm_nonzero": 0}
    values = {} if collect else None
    probe_vals = {}
    for a, A in enumerate(top):
        vals = [1]
        for k, trans in enumerate(levels):
            col = [Inv[i][A[k]] for i in range(N)]
            nv = []
            for tr in trans:
                s = 0
                for row, pi, sg in tr:
                    v = vals[pi]
                    if v:
                        if sg > 0:
                            s += col[row] * v
                        else:
                            s -= col[row] * v
                nv.append(s)
            vals = nv
        pa = par[a]
        a0, a1, a2, a3, a4 = A
        pr = probes.get(a) if probes else None
        for bi, B in enumerate(top):
            v = vals[bi] * dtM
            if par[bi] != pa:
                v = -v
            if B[0] >= a0 and B[1] >= a1 and B[2] >= a2 and B[3] >= a3 and B[4] >= a4:
                if v > 0:
                    cnt["adm_pos"] += 1
                elif v == 0:
                    cnt["adm_zero"] += 1
                else:
                    cnt["adm_neg"] += 1
            else:
                if v == 0:
                    cnt["inadm_zero"] += 1
                else:
                    cnt["inadm_nonzero"] += 1
            if collect or (pr is not None and bi in pr):
                alpha = tuple(x for x in full if x not in A)
                beta = tuple(x for x in full if x not in B)
                if collect:
                    values[(alpha, beta)] = v
                else:
                    probe_vals[(alpha, beta)] = v
    return cnt, values, probe_vals, top


def check_census(chains, direct_full, quick):
    # V1: exhaustive validation of the census code against direct determinants at small orders
    t0 = time.time()
    tot = 0
    bad = 0
    for rho in range(1, 8 if not quick else 5):
        N = rho + 5
        Mat = [[Eul(i, j) for j in range(N)] for i in range(N)]
        cnt, values, _, _ = minor_census(Mat, rho, collect=True)
        for (al, be), v in values.items():
            tot += 1
            if v != det_bareiss([[Mat[i][j] for j in be] for i in al]):
                bad += 1
            if (v > 0) != is_adm(al, be) or (v < 0):
                bad += 1
        if len(values) != comb(N, rho) ** 2:
            bad += 1
    report("V1 census code", bad == 0, f"orders rho = 1..7, indices <= rho+4: all {tot} minors from the census code "
           f"equal direct integer Bareiss determinants, and the census admissibility test equals b_s <= a_s "
           f"[{time.time() - t0:.0f} s]")

    # controls: the census sees violations
    rho = 6
    N = rho + 5
    Mat = [[Eul(i, j) for j in range(N)] for i in range(N)]
    c1 = [row[:] for row in Mat]
    c1[N - 1][0] = -((-1) ** (rho - 1)) * 10 ** 40
    cnt1, _, _, _ = minor_census(c1, rho)
    c2 = [row[:] for row in Mat]
    c2[0][N - 1] = 1
    cnt2, _, _, _ = minor_census(c2, rho)
    ok = cnt1["adm_neg"] > 0 and cnt2["inadm_nonzero"] > 0
    report("V0 census controls", ok, f"order 6: a lower-left entry made -(-1)^(rho-1) 10^40 gives {cnt1['adm_neg']} "
           f"negative admissible minors; an entry put above the diagonal gives {cnt2['inadm_nonzero']} nonzero "
           "inadmissible minors (both must be > 0: the census can fail)")

    for r in chains:
        t0 = time.time()
        N = r + 5
        Mat = [[Eul(i, j) for j in range(N)] for i in range(N)]
        top = list(combinations(range(N), 5))
        rng = random.Random(5000 + r)
        probes = {}
        nprobe = 0
        for _ in range(1500 if not quick else 100):
            a = rng.randrange(len(top))
            b = rng.randrange(len(top))
            probes.setdefault(a, set()).add(b)
            nprobe += 1
        pos_of = {t: i for i, t in enumerate(top)}
        for _ in range(1500 if not quick else 100):     # admissible probes: beta^c >= alpha^c elementwise
            a = rng.randrange(len(top))
            A = top[a]
            B = []
            for t in range(5):
                lo = max(A[t], B[-1] + 1 if B else 0)
                B.append(rng.randint(lo, N - 5 + t))
            probes.setdefault(a, set()).add(pos_of[tuple(B)])
            nprobe += 1
        cnt, _, pv, _ = minor_census(Mat, r, probes=probes)
        total = sum(cnt.values())
        ok = (total == comb(N, r) ** 2 and cnt["adm_zero"] == 0 and cnt["adm_neg"] == 0
              and cnt["inadm_nonzero"] == 0)
        report(f"C3 census r={r}", ok, f"every {r}x{r} minor of (E(a,b))_(0<=a,b<={r + 4}): {total} = C({N},{r})^2 minors; "
               f"{cnt['adm_pos']} admissible, all > 0; {cnt['inadm_zero']} inadmissible, all = 0; 0 violations "
               f"[{time.time() - t0:.0f} s]")
        t0 = time.time()
        bad = 0
        nadm = 0
        for (al, be), v in pv.items():
            sub = [[Mat[i][j] for j in be] for i in al]
            d1 = det_bareiss(sub)
            d2 = int(flint.fmpz_mat(sub).det()) if HAVE_FLINT and USE_FLINT else d1
            nadm += is_adm(al, be)
            bad += not (v == d1 == d2)
        report(f"V2 r={r}", bad == 0 and len(pv) > 0, f"{len(pv)} census values ({nadm} admissible) equal direct "
               f"determinants (integer Bareiss{' and flint' if HAVE_FLINT and USE_FLINT else ''}) "
               f"[{time.time() - t0:.0f} s]")
        if r in direct_full:
            t0 = time.time()
            subs = list(combinations(range(N), r))
            c = {"adm_pos": 0, "adm_bad": 0, "inadm_zero": 0, "inadm_bad": 0}
            for al in subs:
                rows = [Mat[i] for i in al]
                for be in subs:
                    v = det_int([[row[j] for j in be] for row in rows])
                    if all(y <= x for x, y in zip(al, be)):
                        c["adm_pos" if v > 0 else "adm_bad"] += 1
                    else:
                        c["inadm_zero" if v == 0 else "inadm_bad"] += 1
            ok = (c["adm_bad"] == 0 and c["inadm_bad"] == 0 and c["adm_pos"] == cnt["adm_pos"]
                  and c["inadm_zero"] == cnt["inadm_zero"])
            report(f"V3 r={r}", ok, f"the same census by direct determinants "
                   f"({'flint fmpz_mat.det' if USE_FLINT else 'integer Bareiss'}) of all {len(subs) ** 2} minors: "
                   f"{c['adm_pos']} admissible > 0, {c['inadm_zero']} inadmissible = 0, counts equal to the census "
                   f"[{time.time() - t0:.0f} s]")


# ----------------------------------------------------------------------------------------------------------------

def main():
    global USE_FLINT
    ap = argparse.ArgumentParser()
    ap.add_argument("--chains", default="10,11,12,13,14")
    ap.add_argument("--no-flint", action="store_true")
    ap.add_argument("--gate-cap", type=int, default=None)
    ap.add_argument("--direct-full", default=None)
    ap.add_argument("--secondary", default="10,11")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", default=None, help="comma list of sections: H,P,A,C,S,L,X (development)")
    args = ap.parse_args()
    if args.no_flint:
        USE_FLINT = False
    chains = [int(x) for x in args.chains.split(",") if x]
    for r in chains:
        if r not in CHAINS:
            sys.exit(f"unknown chain r={r}")
    cap = args.gate_cap
    if cap is None and not USE_FLINT:
        cap = 3000
    if args.quick:
        cap = 300 if cap is None else min(cap, 300)
    if args.direct_full is None:
        direct_full = {10} if USE_FLINT and not args.quick else set()
    else:
        direct_full = {int(x) for x in args.direct_full.split(",") if x}
    secondary_rs = {int(x) for x in args.secondary.split(",") if x}
    only = set(args.only.split(",")) if args.only else None

    def want(sec):
        return only is None or sec in only

    print("assembly_checks.py (order10plus/addendum)")
    print(f"python {sys.version.split()[0]}; flint {'yes ' + flint.__version__ if HAVE_FLINT else 'no'}; "
          f"use flint: {USE_FLINT}; chains {chains}; gate cap {cap}; direct full census {sorted(direct_full)}; "
          f"secondary digests {sorted(secondary_rs)}; quick {args.quick}")
    print(f"script sha256 {sha256_file(os.path.abspath(__file__))}")
    if want("H"):
        check_evidence(chains)
    if want("P"):
        check_conventions()
    for r in chains:
        th = CHAINS[r]
        if want("A"):
            t0 = time.time()
            check_ect(r, th)
            info(f"(A) checks r={r}: {time.time() - t0:.0f} s")
        if want("S"):
            t0 = time.time()
            check_S(r, th)
            info(f"S checks r={r}: {time.time() - t0:.0f} s")
        if want("C"):
            check_gate(r, th, cap, secondary_rs, args.quick)
    if want("L"):
        t0 = time.time()
        check_window_and_G(chains, args.quick)
        check_kernel_points(chains, args.quick)
        check_C2_identities(args.quick)
        check_C3_bookkeeping(args.quick)
        info(f"lemma sanity checks: {time.time() - t0:.0f} s")
    if want("X"):
        check_census(chains, direct_full, args.quick)
    nfail = sum(1 for _, ok in RESULTS if not ok)
    print(f"checks: {len(RESULTS)}, failed: {nfail}, wall time {time.time() - T_START:.0f} s")
    print("ASSEMBLY CHECKS: ALL PASS" if nfail == 0 else "ASSEMBLY CHECKS: FAILURES")
    return 0 if nfail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
