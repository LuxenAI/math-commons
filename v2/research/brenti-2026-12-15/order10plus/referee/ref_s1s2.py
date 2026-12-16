#!/usr/bin/env python3
"""Referee's own exact checks of S1 and S2 (and small definitional checks) for the chains
(r, theta) = (10,17), (11,19), (12,22), (13,24), (14,26).

Written from the definitions only (ADDENDUM section 1, MS section 2): no repository code is imported
and the certifier's / verifier's code was not read.  Exact arithmetic only (int, Fraction, flint fmpz/fmpq).
No sign is decided in floating point.

Usage: python3 -I -B ref_s1s2.py <certs-dir>
"""
import sys, json, itertools, hashlib
from fractions import Fraction
from math import comb, factorial

try:
    import flint
except Exception:
    flint = None

CHAINS = [(10, 17), (11, 19), (12, 22), (13, 24), (14, 26)]
FAILS = []


def check(tag, cond, msg=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + (": " + msg if msg else ""), flush=True)
    if not cond:
        FAILS.append(tag)


# ---------- Eulerian numbers ----------
def descents_count(n1):
    """E(n,k) for permutations of {1..n1}: list indexed by k (brute force)."""
    cnt = [0] * n1
    for p in itertools.permutations(range(n1)):
        d = sum(1 for i in range(n1 - 1) if p[i] > p[i + 1])
        cnt[d] += 1
    return cnt


def eulerian_table(nmax):
    """E[n][k] = number of permutations of [n+1] with k descents, 0<=k<=n; explicit alternating sum."""
    E = []
    for n in range(nmax + 1):
        N = n + 1
        row = []
        for k in range(n + 1):
            # A(N,k) with k descents = sum_{j=0}^{k} (-1)^j C(N+1,j) (k+1-j)^N
            row.append(sum((-1) ** j * comb(N + 1, j) * (k + 1 - j) ** N for j in range(k + 1)))
        E.append(row)
    return E


def Eval(E, n, k):
    if k < 0 or k > n:
        return 0
    return E[n][k]


# ---------- B-splines ----------
def M_tp(q, x):
    """Cardinal B-spline M_q at rational x by truncated powers (MS (F1)); M_1 = 1_[0,1)."""
    x = Fraction(x)
    s = Fraction(0)
    for i in range(q + 1):
        y = x - i
        if q == 1:
            t = 1 if y >= 0 else 0
        else:
            t = y ** (q - 1) if y > 0 else 0
        s += (-1) ** i * comb(q, i) * t
    return s / factorial(q - 1)


_cdb = {}


def M_cdb(q, x):
    """Cox-de Boor recursion (independent of M_tp): (q-1)M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1)."""
    x = Fraction(x)
    key = (q, x)
    if key in _cdb:
        return _cdb[key]
    if q == 1:
        v = Fraction(1) if 0 <= x < 1 else Fraction(0)
    else:
        if x <= 0 or x >= q:
            v = Fraction(0)
        else:
            v = (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)
    _cdb[key] = v
    return v


def det_frac(rows):
    """Exact determinant by Fraction Gaussian elimination."""
    A = [list(map(Fraction, r)) for r in rows]
    n = len(A)
    d = Fraction(1)
    for c in range(n):
        p = None
        for r in range(c, n):
            if A[r][c] != 0:
                p = r
                break
        if p is None:
            return Fraction(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        inv = 1 / A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] * inv
            if f:
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
    return d


def det_int(rows):
    if flint is not None:
        return int(flint.fmpz_mat(rows).det())
    return int(det_frac(rows))


def main():
    certs = sys.argv[1]
    # P: Eulerian numbers, E(n,k) = A(n+1,k), descents from 0
    E = eulerian_table(60)
    ok = True
    for n in range(0, 8):
        if descents_count(n + 1) != E[n]:
            ok = False
    # recurrence L0
    for n in range(1, 61):
        for k in range(0, n + 1):
            if E[n][k] != (k + 1) * Eval(E, n - 1, k) + (n - k + 1) * Eval(E, n - 1, k - 1):
                ok = False
    ok = ok and all(E[n][0] == 1 and E[n][n] == 1 for n in range(61)) and all(v > 0 for row in E for v in row)
    check("P0", ok, "E(n,k) = descent count (n<=7) = alternating sum = L0 recurrence (n<=60); E(n,0)=E(n,n)=1; >0 on 0<=k<=n")
    # L1: E(N,k) = (N+1)! M_{N+2}(k+1)
    ok = all(Eval(E, N, k) == factorial(N + 1) * M_tp(N + 2, k + 1) for N in range(0, 30) for k in range(-2, N + 3))
    check("P1", ok, "L1: E(N,k) = (N+1)! M_{N+2}(k+1) for N<30, -2<=k<=N+2")
    ok = all(M_tp(q, Fraction(j, 4)) == M_cdb(q, Fraction(j, 4)) for q in range(1, 30) for j in range(-4, 4 * q + 8))
    check("P2", ok, "truncated powers = Cox-de Boor at x in Z/4, q<30")

    for (r, th) in CHAINS:
        cert = json.load(open(f"{certs}/s1s2_r{r}_t{th}.json"))
        check(f"meta r={r}", cert["r"] == r and cert["theta"] == th and cert["pass"] is True and cert["pass_S2"] is True
              and cert["S1_all_positive"] is True, "r, theta, pass flags")
        # ---------- S2 ----------
        Emax = th + 8 + r + 2
        EE = eulerian_table(Emax)
        req = cert["S2_values_required"]
        check(f"S2 keys r={r}", sorted(int(k) for k in req) == list(range(1, r + 1)), "m = 1..r present")
        cnt = 0
        bad = 0
        nonpos = 0
        for m in range(1, r + 1):
            rows = req[str(m)]
            ns = [e["n"] for e in rows]
            if ns != list(range(0, th - 1)):
                bad += 1
                print("  n-range mismatch m=", m, ns[:3], ns[-3:])
            for e in rows:
                n = e["n"]
                if len(e["D"]) != n + 1:
                    bad += 1
                for k in range(n + 1):
                    D = det_int([[Eval(EE, n + i, k + j) for j in range(m)] for i in range(m)])
                    cnt += 1
                    if D <= 0:
                        nonpos += 1
                    if D != int(e["D"][k]):
                        bad += 1
        check(f"S2 r={r}", bad == 0 and nonpos == 0 and cnt == r * th * (th - 1) // 2 == cert["S2_count_required"],
              f"{cnt} values D_m(n,k), m<={r}, 0<=k<=n<={th-2}, recomputed (own E, flint det): all > 0, all equal to certificate")
        # margin (not an input)
        cntm = 0
        nonpos = 0
        for m in range(1, r + 1):
            for n in range(th - 1, th + 9):
                for k in range(n + 1):
                    D = det_int([[Eval(EE, n + i, k + j) for j in range(m)] for i in range(m)])
                    cntm += 1
                    nonpos += (D <= 0)
        check(f"S2+ r={r}", nonpos == 0 and cntm == cert["S2_count_margin"],
              f"margin theta-1<=n<=theta+8: {cntm} values all > 0 (count = certificate S2_count_margin)")
        # ---------- S1 ----------
        s1 = cert["S1_values"]
        check(f"S1 keys r={r}", sorted(int(k) for k in s1) == list(range(1, r + 1)), "m = 1..r present")
        cnt = 0
        bad = 0
        nonpos = 0
        cdb_checked = 0
        sigmas = [Fraction(2 * i + 1, 2) for i in range(th)]
        for m in range(1, r + 1):
            rows = s1[str(m)]
            if [Fraction(e["sigma"]) for e in rows] != sigmas:
                bad += 1
                print("  sigma list mismatch m=", m)
            for e in rows:
                sg = Fraction(e["sigma"])
                mat = [[M_tp(th + i, sg + l) for l in range(m)] for i in range(m)]
                if flint is not None:
                    K = flint.fmpq_mat([[flint.fmpq(v.numerator, v.denominator) for v in row] for row in mat]).det()
                    K = Fraction(int(K.p), int(K.q))
                else:
                    K = det_frac(mat)
                cnt += 1
                if K <= 0:
                    nonpos += 1
                if K != Fraction(e["K"]):
                    bad += 1
                # independent route on r = 14 (all) and a subset otherwise: Cox-de Boor + Fraction elimination
                if r == 14 or (m % 3 == 0 and int(sg) % 5 == 0):
                    K2 = det_frac([[M_cdb(th + i, sg + l) for l in range(m)] for i in range(m)])
                    cdb_checked += 1
                    if K2 != K:
                        bad += 1
                if sg == Fraction(2 * th - 1, 2):
                    tri = Fraction(1)
                    for l in range(m):
                        tri *= Fraction(2) ** (1 - th - l) / factorial(th + l - 1)
                    if tri != K:
                        bad += 1
        check(f"S1 r={r}", bad == 0 and nonpos == 0 and cnt == r * th == cert["S1_count"],
              f"{cnt} values K_(m,{th})(s^sigma), m<={r}, sigma in Sigma_theta: all > 0, equal to certificate; "
              f"{cdb_checked} also by Cox-de Boor + Fraction elimination; triangular product at sigma=theta-1/2")
        # window facts (ADDENDUM 4.1 step 3) for theta-1 <= n <= theta+200
        okw = True
        for n in range(th - 1, th + 201):
            p = n + 2 - th
            for k in range(n + 1):
                sg = Fraction(2 * min(k + 1, th) - 1, 2)
                h = k + Fraction(1, 2) - sg
                okw &= sg in sigmas and h.denominator == 1 and 0 <= h <= p - 1 and ((h == 0) == (k <= th - 1)) and 0 < sg < th
        check(f"W r={r}", okw, "sigma = min(k+1,theta)-1/2 in Sigma_theta, h integer in [0,p-1], h=0 iff k<=theta-1, theta-1<=n<=theta+200")

    # Lemma T sample: det[mu_{h+j-l}] > 0 for 0<=h<=p-1, = 0 controls at h=-1 and h=p
    okT = True
    nT = 0
    for p in range(1, 26):
        mu = {i: M_tp(p, Fraction(2 * i + 1, 2)) for i in range(-3, p + 3)}
        for m in (1, 2, 5, 9, 14):
            for h in range(-1, p + 1):
                Dt = det_frac([[mu.get(h + j - l, Fraction(0)) for j in range(m)] for l in range(m)])
                nT += 1
                if 0 <= h <= p - 1:
                    okT &= Dt > 0
                elif m >= 1 and h in (-1, p):
                    okT &= Dt == 0 or m == 0
    check("LemmaT", okT, f"{nT} Toeplitz determinants (p<=25, m in {{1,2,5,9,14}}): > 0 for 0<=h<=p-1, = 0 at h=-1 and h=p")

    # (3.1): G_{p,k}(s^sigma) = det[mu_{h+j-l}] directly from the definition of G, sample
    ok31 = True
    n31 = 0
    for (r, th) in CHAINS[::2]:
        for n in (th - 1, th, th + 3, 2 * th + 1):
            p = n + 2 - th
            for k in sorted({0, th - 1, th, n // 2, n}):
                if k > n:
                    continue
                sg = Fraction(2 * min(k + 1, th) - 1, 2)
                h = int(k + Fraction(1, 2) - sg)
                for m in (1, 3, r):
                    G = det_frac([[M_tp(p, k + 1 + j - (sg + l)) for j in range(m)] for l in range(m)])
                    T = det_frac([[M_tp(p, Fraction(2 * (h + j - l) + 1, 2)) for j in range(m)] for l in range(m)])
                    n31 += 1
                    ok31 &= (G == T) and G > 0
    check("(3.1)+window", ok31, f"{n31} cases: G_(p,k)(s^sigma) from the definition = Toeplitz form, and > 0")

    print("REF S1S2: " + ("ALL PASS" if not FAILS else "FAILURES: " + ", ".join(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
