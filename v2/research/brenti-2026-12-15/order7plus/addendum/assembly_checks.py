#!/usr/bin/env python3
"""Exact checks for ../ADDENDUM.md (the assembly of TP_7, TP_8, TP_9).

Run from the order7plus/ directory:

    nice python3 -I -B addendum/assembly_checks.py > addendum/logs/assembly_checks.log 2>&1

This script imports nothing from this repository. It uses the Python standard library, and
python-flint (if installed) only to speed up the brute-force sign census "C3 census"; without
flint that part falls back to the pure-Python Bareiss elimination below. It reads (never writes)
../certs/chain_m{7_a11,8_a13,9_a15_leafc}.json, ../certs/leafc_m9_a15_F.json,
../certs/strict_r{7_t11,8_t13,9_t15}.json and ../../order5/order-kernel/hunter/witnesses_final.json.

Two kinds of check are made:

* Recomputations of the order-dependent finite inputs S1 and S2 that ADDENDUM.md uses, compared
  exactly with the values stored in ../certs/strict_r*_t*.json, plus a structural re-check of the
  chain certificates (item lists, cells, derivative columns F) and of the interior-knot values of
  every Wronskian. They are second implementations, written from the definitions without reading
  the code in this directory (core.py, ect.py, hermite.py, chain.py, strict.py, check_chain.py,
  leafc.c) or in verify/ (verify.py, census.c).
* Sanity checks of general lemmas at orders 7..9 (Lemma T, L4-TN, Remark 6.4, the downward
  closure of G*, C2 and C3). These illustrate the general proofs on bounded ranges and are not
  proof steps.

Every check prints one [PASS]/[FAIL] line; the last line is ASSEMBLY CHECKS: ALL PASS or
ASSEMBLY CHECKS: FAILURES.
"""
import itertools
import json
import random
import sys
import time
from fractions import Fraction as Fr
from math import comb, factorial, lcm

T0 = time.time()
RESULTS = []


def check(tag, ok, msg):
    RESULTS.append((tag, bool(ok)))
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}: {msg}", flush=True)


TARGETS = [(7, 11), (8, 13), (9, 15)]      # (r, theta) with theta = w(r)
CHAIN_FILES = {7: "certs/chain_m7_a11.json", 8: "certs/chain_m8_a13.json",
               9: "certs/chain_m9_a15_leafc.json"}
STRICT_FILES = {7: "certs/strict_r7_t11.json", 8: "certs/strict_r8_t13.json",
                9: "certs/strict_r9_t15.json"}
WITNESSES = "../order5/order-kernel/hunter/witnesses_final.json"

# ---------------------------------------------------------------------------------------------
# Cardinal B-splines: M_1 = 1_[0,1), M_{q+1}(x) = int_{x-1}^x M_q.
# Two evaluators: truncated powers (F1) with derivatives, and the Cox-de Boor recursion (F4).
# ---------------------------------------------------------------------------------------------
_tp = {}


def M_der(q, x, r=0):
    """r-th derivative of M_q at x via (q-1)! M_q(x) = sum_i (-1)^i C(q,i) (x-i)_+^{q-1}.
    For r <= q-2 the derivative is two-sided and continuous; r = 0 includes q = 1."""
    x = Fr(x)
    key = (q, x, r)
    if key in _tp:
        return _tp[key]
    e = q - 1 - r
    if e < 0:
        raise ValueError("derivative order too high")
    s = Fr(0)
    for i in range(q + 1):
        y = x - i
        if e == 0:
            t = 1 if y >= 0 else 0
        else:
            t = y ** e if y > 0 else 0
        s += (-1) ** i * comb(q, i) * t
    v = s * Fr(factorial(q - 1), factorial(e)) / factorial(q - 1)
    _tp[key] = v
    return v


def M(q, x):
    return M_der(q, x, 0)


_cdb = {}


def M_cdb(q, x):
    x = Fr(x)
    key = (q, x)
    if key in _cdb:
        return _cdb[key]
    if q == 1:
        v = Fr(1) if 0 <= x < 1 else Fr(0)
    else:
        v = (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)
    _cdb[key] = v
    return v


# ---------------------------------------------------------------------------------------------
# Determinants
# ---------------------------------------------------------------------------------------------
def det_int(A):
    n = len(A)
    if n == 0:
        return 1
    Mx = [list(r) for r in A]
    sign, prev = 1, 1
    for k in range(n - 1):
        if Mx[k][k] == 0:
            for i in range(k + 1, n):
                if Mx[i][k] != 0:
                    Mx[k], Mx[i] = Mx[i], Mx[k]
                    sign = -sign
                    break
            else:
                return 0
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                Mx[i][j] = (Mx[i][j] * Mx[k][k] - Mx[i][k] * Mx[k][j]) // prev
        prev = Mx[k][k]
    return sign * Mx[n - 1][n - 1]


def det_frac(A):
    rows, scale = [], 1
    for r in A:
        L = 1
        for x in r:
            L = lcm(L, Fr(x).denominator)
        rows.append([int(Fr(x) * L) for x in r])
        scale *= L
    return Fr(det_int(rows), scale)


def K(theta, s, ev=M):
    m = len(s)
    return det_frac([[ev(theta + i, s[l]) for l in range(m)] for i in range(m)])


# ---------------------------------------------------------------------------------------------
# Eulerian numbers E(n,k) = A(n+1,k) from the recurrence L0
# ---------------------------------------------------------------------------------------------
NMAX = 90
E = [[0] * (NMAX + 3) for _ in range(NMAX + 1)]
E[0][0] = 1
for n_ in range(1, NMAX + 1):
    for k_ in range(0, n_ + 1):
        E[n_][k_] = (k_ + 1) * E[n_ - 1][k_] + ((n_ - k_ + 1) * E[n_ - 1][k_ - 1] if k_ >= 1 else 0)


def Ev(n, k):
    return E[n][k] if 0 <= k <= n else 0


def D(m, n, k):
    return det_int([[Ev(n + i, k + j) for j in range(m)] for i in range(m)])


def minor(rows, cols):
    return det_int([[Ev(a, b) for b in cols] for a in rows])


def admissible(rows, cols):
    return all(b <= a for a, b in zip(rows, cols))


print("assembly_checks.py: exact checks for ADDENDUM.md (orders 7, 8, 9)", flush=True)

# ---------------------------------------------------------------------------------------------
# P. Preliminaries: L0 against a descent count, L1, and the two spline evaluators
# ---------------------------------------------------------------------------------------------
ok = True
for n in range(0, 8):
    cnt = [0] * (n + 1)
    for w in itertools.permutations(range(n + 1)):
        cnt[sum(1 for i in range(n) if w[i] > w[i + 1])] += 1
    ok &= cnt == [Ev(n, k) for k in range(n + 1)]
check("P0 L0", ok, "recurrence = brute-force descent count of permutations of [n+1], n <= 7")

ok = all(Ev(N, k) == factorial(N + 1) * M(N + 2, k + 1) for N in range(0, 41) for k in range(-2, N + 3))
check("P1 L1", ok, "E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 40, -2 <= k <= N+2 (truncated powers)")

rng = random.Random(20261215)
pts = [Fr(rng.randint(-40, 27 * 16), 16) for _ in range(60)] + [Fr(i, 2) for i in range(-2, 52)]
ok = all(M(q, x) == M_cdb(q, x) for q in range(1, 25) for x in pts)
check("P2 splines", ok, f"truncated powers = Cox-de Boor for q <= 24 at {len(pts)} rational points")

# ---------------------------------------------------------------------------------------------
# S2: D_m(n,k) > 0 for 0 <= k <= n <= theta-2, m <= r; exact match with the stored values
# ---------------------------------------------------------------------------------------------
for r, th in TARGETS:
    st = json.load(open(STRICT_FILES[r]))
    stored = st["S2_required_values"]
    cnt, match, pos = 0, True, True
    for m in range(1, r + 1):
        rows = {e["n"]: e["D"] for e in stored[str(m)]}
        match &= sorted(rows) == list(range(0, th - 1))
        for n in range(0, th - 1):
            vals = [D(m, n, k) for k in range(n + 1)]
            cnt += len(vals)
            pos &= all(v > 0 for v in vals)
            match &= [str(v) for v in vals] == rows.get(n)
    check(f"S2 r={r} theta={th}", pos and match and st["S2_required_nmax"] == th - 2,
          f"{cnt} values D_m(n,k), m <= {r}, 0 <= k <= n <= {th - 2}: all > 0 {pos}; "
          f"equal to {STRICT_FILES[r]} S2_required_values {match}")

cnt, pos = 0, True
for m in range(1, 10):
    for n in range(0, 46):
        for k in range(n + 1):
            cnt += 1
            pos &= D(m, n, k) > 0
check("S2+ margin", pos, f"D_m(n,k) > 0 for m <= 9, 0 <= k <= n <= 45 ({cnt} values; overlaps the R1 range, not a proof step)")

# ---------------------------------------------------------------------------------------------
# S1: K_{m,theta}(sigma + l) for sigma in Sigma_theta, m <= r; exact match with stored values
# ---------------------------------------------------------------------------------------------
for r, th in TARGETS:
    st = json.load(open(STRICT_FILES[r]))
    stored = st["S1_values"]
    cnt, match, pos, tri, cdb = 0, True, True, True, True
    for m in range(1, r + 1):
        rec = {Fr(e["sigma"]): Fr(e["K"]) for e in stored[str(m)]}
        sigmas = [Fr(2 * i + 1, 2) for i in range(th)]
        match &= sorted(rec) == sigmas
        for sg in sigmas:
            s = [sg + l for l in range(m)]
            v = K(th, s)
            cnt += 1
            pos &= v > 0
            match &= rec.get(sg) == v
            if m <= 4 or sg in (sigmas[0], sigmas[-1]):
                cdb &= K(th, s, M_cdb) == v
        prod = Fr(1)
        for l in range(m):
            prod *= Fr(1, 2 ** (th + l - 1) * factorial(th + l - 1))
        tri &= K(th, [sigmas[-1] + l for l in range(m)]) == prod
    check(f"S1 r={r} theta={th}", pos and match and tri and cdb,
          f"{cnt} staircase values: all > 0 {pos}; equal to stored S1_values {match}; "
          f"value at sigma = theta-1/2 equals prod_l 2^(1-theta-l)/(theta+l-1)! {tri}; "
          f"Cox-de Boor agrees {cdb}")

# Window index facts, and membership of the staircases in Omega°_{m,theta}
for r, th in TARGETS:
    ok, cases = True, 0
    for n in range(th - 1, th + 301):
        p = n + 2 - th
        for k in range(n + 1):
            cases += 1
            sg = Fr(2 * min(k + 1, th) - 1, 2)
            h = Fr(2 * k + 1, 2) - sg
            ok &= p >= 1 and Fr(1, 2) <= sg <= th - Fr(1, 2) and h.denominator == 1 and 0 <= h <= p - 1
            ok &= (h == 0) == (k <= th - 1)
    om = True
    for m in range(1, r + 1):
        for i in range(th):
            sg = Fr(2 * i + 1, 2)
            s = [sg + l for l in range(m)]
            om &= s[0] > 0 and all(s[l] < th + l for l in range(m)) and all(x.denominator == 2 for x in s)
    check(f"W window theta={th}", ok and om,
          f"{cases} cases theta-1 <= n <= theta+300, 0 <= k <= n: sigma in Sigma_theta, h integer, "
          f"0 <= h <= p-1, h = 0 iff k <= theta-1: {ok}; every staircase lies in Omega°_(m,theta), m <= {r}: {om}")

# G_{p,k} at the staircase: literal determinant > 0 and equal to the Toeplitz form (3.1)
for r, th in TARGETS:
    ok, cnt = True, 0
    for m in range(1, r + 1):
        for n in range(th - 1, th + 22):
            p = n + 2 - th
            for k in range(n + 1):
                sg = Fr(2 * min(k + 1, th) - 1, 2)
                h = int(Fr(2 * k + 1, 2) - sg)
                g = det_frac([[M(p, k + 1 + j - sg - l) for j in range(m)] for l in range(m)])
                cnt += 1
                ok &= g > 0
                if k % 5 == 0:
                    t = det_frac([[M(p, Fr(2 * (h + j - l) + 1, 2)) for j in range(m)] for l in range(m)])
                    ok &= t == g
    check(f"G window theta={th}", ok,
          f"G_(p,k)(s^sigma) > 0 and = det[mu_(h+j-l)] for m <= {r}, theta-1 <= n <= theta+21, all k ({cnt} cases)")

# Lemma T and Lemma 3.2(i) instances; sharpness controls h = -1 and h = p give 0
ok, ctl, cnt = True, True, 0
for p in range(1, 31):
    mu = {i: M(p, Fr(2 * i + 1, 2)) for i in range(-12, p + 12)}
    for m in range(1, 10):
        for h in range(-1, p + 1):
            d = det_frac([[mu[h + j - l] for j in range(m)] for l in range(m)])
            if 0 <= h <= p - 1:
                cnt += 1
                ok &= d > 0
            else:
                ctl &= d == 0
check("T Lemma T", ok and ctl,
      f"det[mu_(h+j-l)]_(l,j<m) > 0 for m <= 9, p <= 30, 0 <= h <= p-1 ({cnt} determinants): {ok}; "
      f"= 0 for h = -1 and h = p (controls): {ctl}")

# ---------------------------------------------------------------------------------------------
# L4-TN and Remark 6.4 at m = 7, 8, 9 (bounded sanity checks)
# ---------------------------------------------------------------------------------------------
rng = random.Random(7)
ok, pos, cnt = True, 0, 0
for m in (7, 8, 9):
    for _ in range(300):
        p = rng.randint(1, 12)
        den = rng.choice([1, 2, 3, 4, 8])
        hi = (m + p + 4) * den
        ys = sorted(rng.sample(range(0, hi), m))
        ys = [Fr(y, den) for y in ys]
        js = sorted(rng.sample(range(-2, m + p + 3), m))
        d = det_frac([[M(p, ys[l] - js[t]) for t in range(m)] for l in range(m)])
        cnt += 1
        ok &= d >= 0
        pos += d > 0
check("L4 TN", ok, f"det[M_p(y_l - j_r)] >= 0 for {cnt} random cases, m in {{7,8,9}}, p <= 12 ({pos} positive)")

ok, cnt = True, 0
for m in (7, 8, 9):
    for _ in range(80):
        p = rng.randint(1, 10)
        k = rng.randint(-3, 12)
        s = sorted(set(Fr(rng.randint(0, 40 * 4), 4) for _ in range(m + 3)))[:m]
        if len(s) < m:
            continue
        g = det_frac([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
        y2 = [-s[m - 1 - l] for l in range(m)]
        j2 = [-(k + m - r_) for r_ in range(m)]
        g2 = det_frac([[M(p, y2[l] - j2[t]) for t in range(m)] for l in range(m)])
        cnt += 1
        ok &= g == g2 and g >= 0
check("L4 R6.4", ok, f"G_(p,k)(s) = det[M_p(y'_l - j'_r)] >= 0 (Remark 6.4) in {cnt} random cases, m in {{7,8,9}}")

# ---------------------------------------------------------------------------------------------
# K: downward closure of G*, sampling of K on Omega°, recorded negatives (controls)
# ---------------------------------------------------------------------------------------------


def rand_omega(m, th, rng, G=1009):
    """random point of Omega°_(m,theta) on the grid Z/G (G prime): 0 < s_0 < ..., s_l < theta+l,
    s_l not in {theta, ..., theta+m-1}; integer coordinates below theta are allowed"""
    while True:
        z, prev = [], 0
        for l in range(m):
            hi = (th + l) * G - 1
            if prev + 1 > hi:
                break
            if rng.random() < 0.3:
                x = min(prev + rng.randint(1, 25), hi)
            else:
                x = rng.randint(prev + 1, hi)
            z.append(x)
            prev = x
        if len(z) < m:
            continue
        s = [Fr(x, G) for x in z]
        if all(not (x.denominator == 1 and th <= x <= th + m - 1) for x in s):
            return s


rng = random.Random(99)
for r, th in TARGETS:
    pos, clos, cnt = True, True, 0
    for m in range(1, r + 1):
        for _ in range(24 if m >= 8 else 30):
            s = rand_omega(m, th, rng)
            v = K(th, s)
            cnt += 1
            pos &= v > 0
            if m < r:
                lo = max(s[-1], Fr(th + m - 1))
                t = (lo + th + m) / 2
                clos &= K(th, s + [t]) == M(th + m, t) * v
    check(f"K Omega° theta={th}", pos and clos,
          f"K_(m,theta) > 0 at {cnt} random exact points of Omega°_(m,theta), m <= {r} (sanity): {pos}; "
          f"K_(m+1,theta)(s,t) = M_(theta+m)(t) K_(m,theta)(s) for t in (theta+m-1, theta+m): {clos}")

wit = json.load(open(WITNESSES))
ok, cnt = True, 0
for w in wit:
    if (w["m"] == 6 and w["a"] <= 7) or (w["m"] == 7 and w["a"] <= 10):
        s = [Fr(x) for x in w["s"]]
        v = K(w["a"], s)
        cnt += 1
        ok &= v < 0 and v == Fr(w["K"])
check("K controls", ok and cnt == 17,
      f"{cnt} recorded witnesses K_(6,a<=7), K_(7,a<=10) recomputed: all < 0 and equal to the recorded values: {ok}")

# ---------------------------------------------------------------------------------------------
# Chain certificates: structural re-check against Corollary 5.1 (JSON only), F columns, cells,
# Wronskian knot values, and a sample of H on D (sanity)
# ---------------------------------------------------------------------------------------------


def wronskian(b, k, x):
    return det_frac([[M_der(b + i, x, rr) for i in range(k)] for rr in range(k)])


def cells(b, n0, N):
    out = []

    def rec(prefix, lo):
        r_ = len(prefix) + 1
        if r_ > N:
            out.append(list(prefix))
            return
        for c in range(lo, b + n0 + r_ - 1):
            rec(prefix + [c], c)
    rec([], b)
    return out


for r, th in TARGETS:
    c = json.load(open(CHAIN_FILES[r]))
    msgs, good = [], True
    good &= c["target"] == [r, th] and c["pass"] is True
    good &= sorted((st["mu"], st["b"]) for st in c["stages"]) == [(mu, th + r - mu) for mu in range(1, r + 1)]
    want_ect = {(mu, th + r - mu) for mu in range(2, r + 1)}
    want_c = {(mu, th + r - mu, n0) for mu in range(4, r + 1) for n0 in range(3, mu)}
    got_ect = [(it["mu"], it["b"]) for it in c["items"] if it["item"] == "ECT"]
    got_c = [(it["mu"], it["b"], it["n0"]) for it in c["items"] if it["item"] == "C"]
    lists = set(got_ect) == want_ect and len(got_ect) == len(want_ect) and \
        set(got_c) == want_c and len(got_c) == len(want_c) and len(got_c) == comb(r - 2, 2)
    good &= lists
    # ECT items: every Wronskian k = 1..mu, b pieces each certified; knot values recomputed here
    ect_ok, knots, wcount = True, 0, 0
    rng = random.Random(r)
    for it in c["items"]:
        if it["item"] != "ECT":
            continue
        mu, b = it["mu"], it["b"]
        ect_ok &= it["pass"] and [w["k"] for w in it["wronskians"]] == list(range(1, mu + 1))
        for w in it["wronskians"]:
            wcount += 1
            pcs = w["pieces"]
            ect_ok &= w["pass"] and [pc["j"] for pc in pcs] == list(range(b))
            ect_ok &= all(pc["bernstein_ok"] and pc["sturm_ok"] and pc["mid_sign"] == 1 for pc in pcs)
            k = w["k"]
            for j in range(1, b):
                knots += 1
                ect_ok &= wronskian(b, k, j) > 0
            for _ in range(2):
                x = Fr(rng.randint(1, 1000 * b - 1), 1000)
                ect_ok &= wronskian(b, k, x) > 0
    good &= ect_ok
    # (C) items: F = [(b+i)! M_{b+1+i}^{(rr)}(b)], cells, single-leaf trees, H sample
    c_ok, hs = True, 0
    for it in c["items"]:
        if it["item"] != "C":
            continue
        mu, b, n0 = it["mu"], it["b"], it["n0"]
        N = mu - n0
        F = [[factorial(b + i) * M_der(b + 1 + i, b, rr) for rr in range(n0 - 1)] for i in range(mu - 1)]
        c_ok &= it["N"] == N and it["pass"] and F == [[Fr(x) for x in row] for row in it["F"]]
        c_ok &= [list(t) for t in it["tops"]] == cells(b, n0, N)
        c_ok &= all(tr == [-1] for tr in it["trees"])
        for _ in range(4):
            cl = rng.choice(cells(b, n0, N))
            x = [cl[i] + Fr(rng.randint(1, 996), 997) for i in range(N)]
            # make strictly increasing inside groups
            for i in range(1, N):
                if cl[i] == cl[i - 1] and x[i] <= x[i - 1]:
                    x[i] = (x[i - 1] + cl[i] + 1) / 2
            cols = [[M_der(b + 1 + i, b, rr) for i in range(mu - 1)] for rr in range(n0 - 1)]
            cols += [[M(b + 1 + i, xx) for i in range(mu - 1)] for xx in x]
            Hv = det_frac([[cols[cc][i] for cc in range(mu - 1)] for i in range(mu - 1)])
            hs += 1
            c_ok &= Hv > 0
    good &= c_ok
    check(f"CH chain r={r}", good,
          f"{CHAIN_FILES[r]}: target, stages b(mu) = {th}+{r}-mu, item lists = Corollary 5.1 "
          f"({len(want_ect)} ECT, {len(want_c)} = C({r - 2},2) Hermite): {lists}; ECT records and {knots} "
          f"interior-knot values W_k(j) > 0 recomputed over {wcount} Wronskians: {ect_ok}; F columns, cells of D, "
          f"single-leaf trees and {hs} sample values H > 0: {c_ok}")

# leafc census file for r = 9, route F: per-cell neg = 0, pos > 0, cells = D's cells
f9 = json.load(open("certs/leafc_m9_a15_F.json"))
ok, ncell, tot = True, 0, 0
c9 = {(it["mu"], it["b"], it["n0"]): it for it in json.load(open(CHAIN_FILES[9]))["items"] if it["item"] == "C"}
for it in f9["items"]:
    key = (it["mu"], it["b"], it["n0"])
    N = it["mu"] - it["n0"]
    ok &= key in c9 and [lr["top"] for lr in it["leaf_results"]] == cells(it["b"], it["n0"], N)
    for lr in it["leaf_results"]:
        ncell += 1
        tot += lr["minors"]
        ok &= lr["neg"] == 0 and lr["pos"] > 0 and lr["pass"]
    ok &= sum(lr["minors"] for lr in it["leaf_results"]) == c9[key]["stats"]["minors"]
    ok &= sum(lr["zero"] for lr in it["leaf_results"]) == c9[key]["stats"]["zero_minors"]
ok &= len(f9["items"]) == 21 == len(c9)
check("CH census r=9 F", ok, f"certs/leafc_m9_a15_F.json: 21 items, {ncell} cells, {tot} leaf minors; every cell "
      f"neg = 0, pos > 0; cells = cells of D; per-item totals and zero counts = route P in the chain certificate: {ok}")

# ECT negative controls (the rejected chains fail at their top ECT item)
ctl = [(6, 7, 6, Fr(57, 32)), (6, 7, 6, Fr(7, 4)), (7, 10, 7, Fr(9, 4)), (8, 12, 8, Fr(165, 64))]
ok = all(wronskian(b, k, x) < 0 for (_, b, k, x) in ctl)
check("CH controls", ok, "W_6 of ECT(6,7) < 0 at 57/32 and 7/4; W_7 of ECT(7,10) < 0 at 9/4; W_8 of ECT(8,12) < 0 at 165/64")

# ---------------------------------------------------------------------------------------------
# C3 at general r: bookkeeping (exhaustive on a small index set), C2 identities, sign census
# ---------------------------------------------------------------------------------------------


def disp(x):
    return x[-1] - x[0] - (len(x) - 1)


U = list(range(0, 11))
ok, steps, base = True, 0, 0
for m in range(2, 10):
    subs = list(itertools.combinations(U, m))
    for al in subs:
        for be in subs:
            if not admissible(al, be):
                continue
            # Step 1: consecutive columns, induction on d(alpha)
            if disp(be) == 0:
                if disp(al) == 0:
                    base += 1
                    ok &= be[0] <= al[0]
                for j in range(al[0] + 1, al[-1]):
                    if j in al:
                        continue
                    steps += 1
                    om = al[1:-1]
                    den = tuple(sorted(om + (j,)))
                    ok &= admissible(den, be[:-1])                              # [omega j | beta']
                    jl = tuple(sorted(om + (j, al[-1])))
                    ok &= admissible(jl, be) and disp(jl) < disp(al)            # [omega j l | beta]
                    ok &= admissible(al[:-1], be[:-1])                          # [omega i | beta']
                    ij = tuple(sorted((al[0],) + om + (j,)))
                    ok &= disp(ij) < disp(al)                                   # [omega i j | beta]
                    ok &= admissible(al[1:], be[:-1])                           # [omega l | beta']
            # Step 2: any beta, induction on d(beta)
            for j in range(be[0] + 1, be[-1]):
                if j in be:
                    continue
                steps += 1
                om = be[1:-1]
                ap = al[1:]
                den = tuple(sorted(om + (j,)))
                ok &= admissible(ap, den)                                       # [alpha' | omega j]
                ok &= admissible(ap, be[1:])                                    # [alpha' | omega l]
                ij = tuple(sorted((be[0],) + om + (j,)))
                ok &= admissible(al, ij) and disp(ij) < disp(be)                # [alpha | omega i j]
                ok &= admissible(ap, be[:-1])                                   # [alpha' | omega i]
                jl = tuple(sorted(om + (j, be[-1])))
                ok &= disp(jl) < disp(be)                                       # [alpha | omega j l]
check("C3 bookkeeping", ok, f"m = 2..9, all admissible pairs of m-subsets of {{0..10}}: {steps} induction steps "
      f"(every admissible choice of j) and {base} base cases; every denominator and strictly used factor is "
      f"admissible, every order-m factor has smaller dispersion")

rng = random.Random(3)
ok, cnt = True, 0
for m in (7, 8, 9):
    for _ in range(150):
        # Step 1 instance: consecutive beta, alpha admissible with d(alpha) > 0
        while True:
            al = tuple(sorted(rng.sample(range(0, 41), m)))
            b1 = rng.randint(0, al[0])
            be = tuple(range(b1, b1 + m))
            gaps = [j for j in range(al[0] + 1, al[-1]) if j not in al]
            if admissible(al, be) and gaps:
                break
        j = rng.choice(gaps)
        i, l, om = al[0], al[-1], al[1:-1]
        srt = lambda *xs: tuple(sorted(xs))
        lhs = minor(al, be) * minor(srt(*om, j), be[:-1])
        rhs = minor(srt(i, *om, j), be) * minor(srt(*om, l), be[:-1]) + \
            minor(srt(*om, j, l), be) * minor(srt(*om, i), be[:-1])
        ok &= lhs == rhs and minor(al, be) > 0 and minor(srt(*om, j), be[:-1]) > 0
        cnt += 1
        # Step 2 instance: arbitrary beta with d(beta) > 0
        while True:
            al = tuple(sorted(rng.sample(range(0, 41), m)))
            be = tuple(sorted(rng.sample(range(0, al[-1] + 1), m)))
            gaps = [j for j in range(be[0] + 1, be[-1]) if j not in be]
            if admissible(al, be) and gaps:
                break
        j = rng.choice(gaps)
        i, l, om = be[0], be[-1], be[1:-1]
        ap = al[1:]
        lhs = minor(al, be) * minor(ap, srt(*om, j))
        rhs = minor(al, srt(i, *om, j)) * minor(ap, srt(*om, l)) + minor(al, srt(*om, j, l)) * minor(ap, srt(*om, i))
        ok &= lhs == rhs and minor(al, be) > 0 and minor(ap, srt(*om, j)) > 0
        cnt += 1
check("C2 identities", ok, f"{cnt} random Step-1/Step-2 instances of C2 on E, m in {{7,8,9}}, indices <= 40: "
      f"identity exact, [alpha|beta] > 0 and denominator > 0")

try:
    import flint

    def det_fast(rows, cols):
        return int(flint.fmpz_mat([[Ev(a, b) for b in cols] for a in rows]).det())
    engine = "python-flint fmpz_mat.det"
except Exception:
    det_fast = minor
    engine = "pure-Python Bareiss"

IDX = list(range(0, 12))
ok, tally = True, {}
for m in range(7, 10):
    subs = list(itertools.combinations(IDX, m))
    na = ni = 0
    for al in subs:
        for be in subs:
            v = det_fast(al, be)
            if admissible(al, be):
                na += 1
                ok &= v > 0
            else:
                ni += 1
                ok &= v == 0
    tally[m] = (na, ni)
check("C3 census", ok, f"every minor of order 7, 8, 9 of (E(a,b))_(0<=a,b<=11) ({engine}): admissible > 0, "
      f"inadmissible = 0; (admissible, inadmissible) counts {tally}")

rng = random.Random(11)
ok, na, ni = True, 0, 0
for m in (7, 8, 9):
    for _ in range(300):
        al = tuple(sorted(rng.sample(range(0, 61), m)))
        be = tuple(sorted(rng.sample(range(0, 61), m)))
        v = minor(al, be)
        if admissible(al, be):
            na += 1
            ok &= v > 0
        else:
            ni += 1
            ok &= v == 0
    for _ in range(150):
        while True:
            al = tuple(sorted(rng.sample(range(0, 61), m)))
            be = tuple(sorted(rng.sample(range(0, al[-1] + 1), m)))
            if admissible(al, be):
                break
        na += 1
        ok &= minor(al, be) > 0
check("C3 sample", ok, f"random minors of order 7..9 with indices <= 60: {na} admissible, all > 0; "
      f"{ni} inadmissible, all = 0")

# ---------------------------------------------------------------------------------------------
fails = [t for t, o in RESULTS if not o]
print(f"checks run: {len(RESULTS)}, failed: {len(fails)} {fails if fails else ''} (wall time {time.time() - T0:.0f} s)")
print("ASSEMBLY CHECKS: ALL PASS" if not fails else "ASSEMBLY CHECKS: FAILURES")
sys.exit(0 if not fails else 1)
