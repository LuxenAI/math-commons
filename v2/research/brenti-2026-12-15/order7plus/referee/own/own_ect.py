"""Referee check 3: the (A_mu) hypotheses ECT(mu, b(mu)) of the three chains, recomputed from the
definitions (GLUING Definition 1.4): W_k = W(M_b, ..., M_{b+k-1}) > 0 on (0,b), k = 1..mu.

Per unit piece [c, c+1], (b+i-1)! M_{b+i}(c+t) is an integer polynomial (spl.piece).  The scaled
Wronskian matrix [d^rho/dt^rho P_i]_{rho,i} has leading principal minors prod_{i<k}(b+i-1)! W_k(c+t);
they are obtained by fraction-free Bareiss over Z[t] (exact division checked).
Positivity on the open piece: q(s) = (1+s)^D p(s/(1+s)) has integer coefficients >= 0, not all 0
(equivalently Bernstein coefficients >= 0); then p(t) = (1-t)^D q(t/(1-t)) > 0 on (0,1).
Knot values W_k(c) for c = 1..b-1 are taken from both adjacent pieces; they must agree and be > 0.
Controls: ECT(6,7), ECT(7,10), ECT(8,12) must fail; an exact negative point is searched on a grid.
"""
import os, sys
from fractions import Fraction
from math import comb, factorial
import flint
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spl import piece, M, det_frac

fz = flint.fmpz_poly


def lead_minors(P):
    """Bareiss over Z[t]; returns [det of leading k x k] for k=1..n (None after a zero pivot)."""
    A = [row[:] for row in P]
    n = len(A)
    out = [A[0][0]]
    prev = fz([1])
    for k in range(n - 1):
        piv = A[k][k]
        if piv == 0:
            return out + [None] * (n - len(out))
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                num = piv * A[i][j] - A[i][k] * A[k][j]
                qq, rr = divmod(num, prev)
                assert rr == 0, "Bareiss division not exact"
                A[i][j] = qq
        prev = piv
        out.append(A[k + 1][k + 1])
    return out


def nonneg_bernstein(p):
    """True if q(s) = (1+s)^D p(s/(1+s)) has all coefficients >= 0 and some > 0, D = deg p."""
    c = p.coeffs()
    D = len(c) - 1
    if D < 0:
        return False
    q = fz([0])
    one_s = fz([1, 1])
    for j, a in enumerate(c):
        if a:
            q += a * fz([0] * j + [1]) * one_s ** (D - j)
    qc = q.coeffs()
    return all(x >= 0 for x in qc) and any(x > 0 for x in qc)


def ect(mu, b):
    """Returns (ok, info).  info: counts, or a witness."""
    W = {}   # (k, c) -> fmpz_poly in t (scaled W_k on piece c)
    for c in range(b):
        P = []
        for rho in range(mu):
            row = []
            for i in range(mu):
                p = fz(list(piece(b + i, c)))
                for _ in range(rho):
                    p = p.derivative()
                row.append(p)
            P.append(row)
        lm = lead_minors(P)
        for k in range(1, mu + 1):
            W[(k, c)] = lm[k - 1]
    leaves = 0
    for k in range(1, mu + 1):
        for c in range(b):
            p = W[(k, c)]
            if p is None or not nonneg_bernstein(p):
                return False, ("piece", k, c)
            leaves += 1
        for c in range(1, b):
            left = W[(k, c - 1)](1)
            right = W[(k, c)](0)
            if not (left == right and right > 0):
                return False, ("knot", k, c)
    return True, {"leaves": leaves}


def spot(mu, b, k, x):
    """W_k(x) by a direct Fraction determinant from the truncated-power formula (independent path)."""
    x = Fraction(x)
    rows = []
    for rho in range(k):
        row = []
        for i in range(k):
            q = b + i
            # rho-th derivative of M_q at x: (q-1)!/(q-1-rho)! * sum (-1)^j C(q,j) (x-j)_+^{q-1-rho} / (q-1)!
            s = Fraction(0)
            for j in range(q + 1):
                y = x - j
                if y > 0:
                    s += (-1) ** j * comb(q, j) * y ** (q - 1 - rho)
            row.append(s / factorial(q - 1 - rho))
        rows.append(row)
    return det_frac(rows)


def find_negative(mu, b):
    for k in range(1, mu + 1):
        for den in (4, 8, 16, 32, 64):
            for num in range(1, b * den):
                x = Fraction(num, den)
                if spot(mu, b, k, x) < 0:
                    return k, x
    return None


def main():
    fails = 0
    tot = {}
    for (m, a0) in ((7, 11), (8, 13), (9, 15)):
        nW = nL = 0
        for mu in range(2, m + 1):
            b = a0 + m - mu
            assert b >= mu + 1
            ok, info = ect(mu, b)
            # independent spot check of the piece machinery at three points per Wronskian
            sp = True
            for k in range(1, mu + 1):
                for x in (Fraction(1, 3), Fraction(b, 2) + Fraction(1, 7), Fraction(b) - Fraction(2, 5)):
                    sp &= spot(mu, b, k, x) > 0
            print("[%s] chain (%d,%d) ECT(%d,%d): W_1..W_%d > 0 on (0,%d) %s; direct spot values > 0: %s"
                  % ("PASS" if ok and sp else "FAIL", m, a0, mu, b, mu, b, info, sp), flush=True)
            fails += 0 if ok and sp else 1
            nW += mu
            nL += info["leaves"] if ok else 0
        tot[(m, a0)] = (m - 1, nW, nL)
        print("    chain (%d,%d): %d ECT items, %d Wronskians, %d Bernstein pieces" % ((m, a0) + tot[(m, a0)]), flush=True)
    for (mu, b) in ((6, 7), (7, 10), (8, 12)):
        ok, info = ect(mu, b)
        neg = find_negative(mu, b)
        good = (not ok) and neg is not None
        print("[%s] control ECT(%d,%d) rejected: %s; exact negative point W_%s(%s) < 0"
              % ("PASS" if good else "FAIL", mu, b, info, neg[0] if neg else None, neg[1] if neg else None), flush=True)
        fails += 0 if good else 1
    for (mu, b, k, x) in ((6, 7, 6, Fraction(57, 32)), (6, 7, 6, Fraction(7, 4)), (7, 10, 7, Fraction(9, 4)),
                          (8, 12, 8, Fraction(165, 64))):
        v = spot(mu, b, k, x)
        print("[%s] recorded control point: W_%d of ECT(%d,%d) at %s is %s 0"
              % ("PASS" if v < 0 else "FAIL", k, mu, b, x, "<" if v < 0 else ">="), flush=True)
        fails += 0 if v < 0 else 1
    print("OWN ECT: %s (%d failures)" % ("ALL PASS" if fails == 0 else "FAILURES", fails))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
