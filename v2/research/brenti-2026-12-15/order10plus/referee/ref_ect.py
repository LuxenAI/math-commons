#!/usr/bin/env python3
"""Referee's own check of the ECT items (A_mu) of a chain (r, theta): ECT(mu, theta+r-mu), mu = 2..r.

ECT(mu,b) (GLUING Definition 1.4): W_k := W(M_b, .., M_{b+k-1}) > 0 on (0,b) for k = 1..mu.

Method (written from the definitions; the certifier's and verifier's code was not read):
 * on each unit piece [j, j+1], t = x - j, f_i(t) := (b+i-1)! M_{b+i}(j+t) is an integer polynomial
   (truncated powers);  S_k(t) := prod_{i<k} (b+i-1)! W_k(j+t) is the k-th leading principal minor of the
   mu x mu matrix [f_i^{(r)}(t)]_{r,i}; computed by fraction-free Bareiss over Z[t] (exact division asserted);
 * Bernstein sign test of S_k on [0,1] (degree d = deg S_k): the coefficients of S_k^*(1+v), with
   S_k^*(y) = y^d S_k(1/y), are positive multiples of the Bernstein coefficients (reversed);
   pass iff all >= 0 and one > 0  =>  W_k > 0 on (j, j+1);
 * if the single-leaf test fails, bisect (dyadic tree, depth <= 6) and require S_k > 0 at the split points;
 * at every interior knot j = 1..b-1: S_k from the left piece at t=1 equals S_k from the right piece at t=0, > 0;
 * the resulting tree codes ('0' leaf, '1' split, preorder) and leaf counts are compared with the certificate;
 * independent value route on a sample: W_k(x) at random rational x by Cox-de Boor values, the derivative formula
   M_q^{(r)}(x) = sum_nu (-1)^nu C(r,nu) M_{q-r}(x-nu) and Fraction elimination, compared with S_k / prod (b+i-1)!.

Usage: python3 -I -B ref_ect.py CERTS r theta [--items mu1,mu2,..] [--value-samples K]
"""
import sys, json, time, random
from fractions import Fraction
from math import comb, factorial
import flint

FAILS = []


def check(tag, cond, msg=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + (": " + msg if msg else ""), flush=True)
    if not cond:
        FAILS.append(tag)


P = flint.fmpz_poly


def piece_poly(q, j):
    """(q-1)! M_q(j+t) on t in [0,1] as an integer polynomial in t."""
    s = P([0])
    for l in range(0, min(j, q) + 1):
        s += (-1) ** l * comb(q, l) * P([j - l, 1]) ** (q - 1)
    return s


def leading_minors(A):
    """Fraction-free Bareiss without pivoting over Z[t]; returns the list of leading principal minors."""
    n = len(A)
    A = [row[:] for row in A]
    prev = P([1])
    out = []
    for k in range(n):
        piv = A[k][k]
        if piv == 0:
            raise RuntimeError("zero pivot")
        out.append(piv)
        for i in range(k + 1, n):
            for jj in range(k + 1, n):
                num = piv * A[i][jj] - A[i][k] * A[k][jj]
                qt, rm = divmod(num, prev)
                if rm != 0:
                    raise RuntimeError("inexact Bareiss division")
                A[i][jj] = qt
        prev = piv
    return out


def bern_ok(S):
    """all Bernstein coefficients of S on [0,1] (degree deg S) >= 0 and one > 0."""
    d = S.degree()
    co = [int(c) for c in S.coeffs()] + [0] * 0
    co = co + [0] * (d + 1 - len(co))
    rev = P(list(reversed(co)))          # S^*(y) = y^d S(1/y)
    T = rev(P([1, 1]))                   # S^*(1+v)
    tc = [int(c) for c in T.coeffs()]
    return all(c >= 0 for c in tc) and any(c > 0 for c in tc)


def sub_poly(S, lo, hi):
    """polynomial in u on [0,1] equal (up to a positive factor) to S(lo + (hi-lo) u), lo,hi dyadic Fractions."""
    # S(lo + w u) with w = hi - lo = 1/2^e: scale to integers by den^d
    d = S.degree()
    den = max(lo.denominator, (hi - lo).denominator)
    a, w = lo * den, (hi - lo) * den          # integers
    a, w = int(a), int(w)
    co = [int(c) for c in S.coeffs()]
    # sum_i co_i (a + w u)^i den^(d-i)
    T = P([0])
    base = P([a, w])
    pw = P([1])
    for i, c in enumerate(co):
        if c:
            T += c * den ** (d - i) * pw
        pw = pw * base
    return T


def val(S, x):
    """S at rational x in [0,1] exactly."""
    co = [int(c) for c in S.coeffs()]
    v = Fraction(0)
    for c in reversed(co):
        v = v * x + c
    return v


def certify(S, lo=Fraction(0), hi=Fraction(1), depth=0, interior_left=False):
    """returns (ok, code, leaves, splitpoints)"""
    T = sub_poly(S, lo, hi) if (lo, hi) != (0, 1) else S
    if bern_ok(T) and (not interior_left or val(S, lo) > 0):
        return True, "0", 1, []
    if depth >= 6:
        return False, "?", 0, []
    mid = (lo + hi) / 2
    if val(S, mid) <= 0:
        return False, "!", 0, [mid]
    ok1, c1, l1, s1 = certify(S, lo, mid, depth + 1, interior_left)
    ok2, c2, l2, s2 = certify(S, mid, hi, depth + 1, True)
    return ok1 and ok2, "1" + c1 + c2, l1 + l2, s1 + [mid] + s2


_cdb = {}


def M_cdb(q, x):
    key = (q, x)
    v = _cdb.get(key)
    if v is not None:
        return v
    if q == 1:
        v = Fraction(1) if 0 <= x < 1 else Fraction(0)
    elif x <= 0 or x >= q:
        v = Fraction(0)
    else:
        v = (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)
    _cdb[key] = v
    return v


def dM(q, r, x):
    return sum((-1) ** nu * comb(r, nu) * M_cdb(q - r, x - nu) for nu in range(r + 1))


def det_frac(A):
    A = [list(r) for r in A]
    n = len(A)
    d = Fraction(1)
    for c in range(n):
        p = next((i for i in range(c, n) if A[i][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for i in range(c + 1, n):
            f = A[i][c] / A[c][c]
            if f:
                for k in range(c, n):
                    A[i][k] -= f * A[c][k]
    return d


def W_direct(b, k, x):
    return det_frac([[dM(b + i, rr, x) for i in range(k)] for rr in range(k)])


def main():
    certs, r, th = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    only = None
    if "--items" in sys.argv:
        only = [int(v) for v in sys.argv[sys.argv.index("--items") + 1].split(",")]
    vs = 2
    if "--value-samples" in sys.argv:
        vs = int(sys.argv[sys.argv.index("--value-samples") + 1])
    cert = json.load(open(f"{certs}/ect_r{r}_t{th}.json"))
    want = [(mu, th + r - mu) for mu in range(2, r + 1)]
    got = [(it["mu"], it["b"]) for it in cert["items"]]
    check(f"items r={r}", sorted(got) == sorted(want) and len(got) == r - 1 and cert["pass"] is True
          and all(it["pass"] and it["item"] == "ECT" for it in cert["items"]),
          f"ECT item list = (mu, theta+r-mu), mu=2..{r}; pass flags")
    rng = random.Random(f"ref-ect-{r}-{th}")
    t0 = time.time()
    n_w = n_leaves = n_knots = n_split = n_vals = 0
    code_mismatch = 0
    for it in sorted(cert["items"], key=lambda z: z["mu"]):
        mu, b = it["mu"], it["b"]
        if only and mu not in only:
            continue
        ws = {w["k"]: w for w in it["wronskians"]}
        okstruct = sorted(ws) == list(range(1, mu + 1)) and all(
            [p["j"] for p in ws[k]["pieces"]] == list(range(b)) for k in ws)
        if not okstruct:
            check(f"struct ECT({mu},{b})", False, "Wronskians 1..mu, pieces 0..b-1")
        Sk = {}   # Sk[(j,k)] polynomial
        for j in range(b):
            f = [piece_poly(b + i, j) for i in range(mu)]
            A = []
            for rr in range(mu):
                A.append(f[:])
                f = [g.derivative() for g in f]
            mins = leading_minors(A)
            for k in range(1, mu + 1):
                Sk[(j, k)] = mins[k - 1]
        item_ok = True
        for k in range(1, mu + 1):
            n_w += 1
            for j in range(b):
                S = Sk[(j, k)]
                ok, code, leaves, splits = certify(S, interior_left=(j > 0))
                n_leaves += leaves
                n_split += len(splits)
                pc = ws[k]["pieces"][j]
                if code != pc["bernstein_code"] or leaves != pc["bernstein_leaves"]:
                    code_mismatch += 1
                    print(f"  code differs ECT({mu},{b}) W_{k} piece {j}: mine {code}/{leaves}, cert {pc['bernstein_code']}/{pc['bernstein_leaves']}")
                if code != "0":
                    print(f"  subdivided: ECT({mu},{b}) W_{k} piece [{j},{j+1}] code {code}, split points {[str(j + s) for s in splits]}, "
                          f"values > 0: {[val(S, s) > 0 for s in splits]}")
                if not ok:
                    item_ok = False
                    print(f"  FAIL ECT({mu},{b}) W_{k} piece {j}")
                if j > 0:
                    left = val(Sk[(j - 1, k)], Fraction(1))
                    right = val(S, Fraction(0))
                    n_knots += 1
                    if not (left == right and right > 0):
                        item_ok = False
                        print(f"  KNOT FAIL ECT({mu},{b}) W_{k} at {j}")
            # independent value route at random rational points
            for _ in range(vs if k in (1, mu) or k % 4 == 0 else 0):
                j = rng.randrange(b)
                t = Fraction(rng.randrange(1, 1024), 1024)
                scale = 1
                for i in range(k):
                    scale *= factorial(b + i - 1)
                v1 = val(Sk[(j, k)], t) / scale
                v2 = W_direct(b, k, j + t)
                n_vals += 1
                if v1 != v2 or v2 <= 0:
                    item_ok = False
                    print(f"  VALUE MISMATCH ECT({mu},{b}) W_{k} x={j + t}")
        check(f"ECT({mu},{b})", item_ok, f"W_1..W_{mu} > 0 on (0,{b}): {mu * b} pieces, Bernstein leaves and knots  [{time.time() - t0:.0f}s]")
    check(f"codes r={r}", code_mismatch == 0, "every tree code and leaf count equals the certificate")
    print(f"summary r={r}: {n_w} Wronskians, {n_leaves} leaves, {n_split} split points, {n_knots} knot values, {n_vals} direct values")
    print(f"REF ECT r={r}: " + ("ALL PASS" if not FAILS else "FAILURES: " + ", ".join(FAILS)) + f" ({time.time() - t0:.0f}s)")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
