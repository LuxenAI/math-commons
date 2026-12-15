#!/usr/bin/env python3
"""Exact-arithmetic sanity checks for supplement/L4-PROOF.md (proof of L4-TN by dyadic refinement).

Every check uses Python integers / fractions.Fraction only (no floating point).
The checks test the *intermediate* identities of the proof, section by section:

  C1  two independent evaluators of M_p agree (convolution definition of MANUSCRIPT 1.4,
      evaluated as exact piecewise polynomials, versus the truncated-power formula F1)
  C2  (P1) M_p >= 0 and (P2) M_p(x) = 0 for x < 0 or x >= p
  C3  (P3) two-scale relation M_p(x) = 2^(1-p) sum_k C(p,k) M_p(2x-k), exactly at rational points
  C4  Lemma 2.3: row s of U^p equals C(p, i-s) (Pascal); A^(1)_{j,i} = 2^(1-p) T_{2j,i};
      U has ordered row supports
  C5  total nonnegativity of finite windows of U, T = U^p, A^(1), A^(2), A^(3)
      (all minors, or all minors up to a stated order); row supports of A^(r)
  C6  iterated refinement identity M_p(y-j) = sum_i A^(r)_{j,i} M_p(2^r y - i) at rational y,
      A^(r) computed as the matrix product A^(r-1) A^(1); row generating function of A^(r)
  C7  Lemma 2.1 (ordered supports => every square minor = product of its diagonal >= 0) on random
      matrices, plus a negative control with overlapping supports
  C8  Lemma 4.1: after choosing r with 2^r * gap > p, the fine collocation rows have ordered supports
      contained in (2^r y_l - p, 2^r y_l]
  C9  Cauchy-Binet assembly: det C = sum_I det F[:,I] det A^(r)[J,I] with every term >= 0
      (full sum over all I in the window when affordable, and the reduced sum over I in S_1 x...x S_m)
  C10 end result: all minors of order <= 5 of random collocation matrices are >= 0 (p = 1..8),
      and the reorientation identity used in Remark 6.4 for G_{p,k}
  C11 negative controls: real shifts, shifts in (1/3)Z and (1/4)Z give negative minors; the closed
      indicator 1_[0,1] violates the two-scale relation; half-integer shifts stay TN (Remark 6.3)

Run:  nice python3 supplement/l4_proof_checks.py   (single process, about a minute)
Exit status 0 iff every check passed.
"""
from fractions import Fraction as Fr
from math import comb, factorial
import itertools
import random
import sys
import time

FAIL = []
COUNTS = {}


def ok(name, cond, info=""):
    COUNTS[name] = COUNTS.get(name, 0) + 1
    if not cond:
        FAIL.append((name, info))
        if len(FAIL) <= 20:
            print("  FAIL", name, info)


# ---------------------------------------------------------------------------------------------
# Evaluators of M_p
# ---------------------------------------------------------------------------------------------

def tpow(x, q):
    """(x)_+^q with (x)_+^0 = 1[x >= 0] (MANUSCRIPT F1 convention)."""
    if q == 0:
        return 1 if x >= 0 else 0
    return x ** q if x > 0 else 0


def M_tp(p, x):
    """Truncated-power formula F1, raw (no support shortcut)."""
    x = Fr(x)
    s = sum((-1) ** i * comb(p, i) * tpow(x - i, p - 1) for i in range(p + 1))
    return Fr(s) / factorial(p - 1)


PMAX = 12
# PIECES[q][c] = coefficient list (in u = x - c, u in [0,1)) of M_q on the cell [c, c+1), c = 0..q-1.
PIECES = {1: [[Fr(1)]]}


def _integ(coeffs):
    """Coefficients of the antiderivative vanishing at 0."""
    return [Fr(0)] + [a / (k + 1) for k, a in enumerate(coeffs)]


def _peval(coeffs, u):
    s = Fr(0)
    for a in reversed(coeffs):
        s = s * u + a
    return s


def _build_pieces(qmax):
    # M_{q+1}(c+u) = int_{c-1+u}^{c+u} M_q = int_u^1 P_{q,c-1}(v) dv + int_0^u P_{q,c}(v) dv
    for q in range(1, qmax):
        P = PIECES[q]
        new = []
        for c in range(q + 1):
            left = P[c - 1] if 0 <= c - 1 < q else [Fr(0)]
            right = P[c] if 0 <= c < q else [Fr(0)]
            IL = _integ(left)
            IR = _integ(right)
            tot_left = _peval(IL, Fr(1))
            n = max(len(IL), len(IR))
            IL += [Fr(0)] * (n - len(IL))
            IR += [Fr(0)] * (n - len(IR))
            coeffs = [IR[k] - IL[k] for k in range(n)]
            coeffs[0] += tot_left
            new.append(coeffs)
        PIECES[q + 1] = new


_build_pieces(PMAX)


def M(p, x):
    """M_p(x) from the convolution definition M_1 = 1_[0,1), M_{q+1}(x) = int_{x-1}^x M_q."""
    x = Fr(x)
    c = x.numerator // x.denominator  # floor
    if c < 0 or c >= p:
        return Fr(0)
    return _peval(PIECES[p][c], x - c)


# ---------------------------------------------------------------------------------------------
# Determinants
# ---------------------------------------------------------------------------------------------

def det_frac(A):
    A = [list(map(Fr, row)) for row in A]
    n = len(A)
    d = Fr(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] != 0), None)
        if piv is None:
            return Fr(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                A[r] = [A[r][k] - f * A[c][k] for k in range(n)]
    return d


def det_int(A):
    """Bareiss fraction-free determinant of an integer matrix."""
    A = [list(row) for row in A]
    n = len(A)
    if n == 0:
        return 1
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sign * A[n - 1][n - 1]


def all_minors(A, kmax, det=det_int, sample=None, rng=None):
    """Yield (rows, cols, det) for square minors of order 1..kmax (optionally a random sample per order)."""
    R, C = len(A), len(A[0])
    for k in range(1, min(kmax, R, C) + 1):
        if sample is not None and comb(R, k) * comb(C, k) > sample:
            rows_list = (tuple(sorted(rng.sample(range(R), k))) for _ in range(sample))
            for rows in rows_list:
                cols = tuple(sorted(rng.sample(range(C), k)))
                yield rows, cols, det([[A[r][c] for c in cols] for r in rows])
        else:
            for rows in itertools.combinations(range(R), k):
                for cols in itertools.combinations(range(C), k):
                    yield rows, cols, det([[A[r][c] for c in cols] for r in rows])


# ---------------------------------------------------------------------------------------------
# Refinement matrices (integer versions: Ahat^(r) = 2^(r(p-1)) A^(r))
# ---------------------------------------------------------------------------------------------

def row_A1hat(p, j):
    """Row j of Ahat^(1): {i: C(p, i-2j)}."""
    return {2 * j + k: comb(p, k) for k in range(p + 1)}


def rowvec_times_A1hat(p, v):
    out = {}
    for i, a in v.items():
        for i2, b in row_A1hat(p, i).items():
            out[i2] = out.get(i2, 0) + a * b
    return {k: x for k, x in out.items() if x != 0}


def row_Ahat(p, r, j):
    """Row j of Ahat^(r) = Ahat^(r-1) Ahat^(1) (computed as e_j * Ahat^(1) * ... * Ahat^(1))."""
    v = {j: 1}
    for _ in range(r):
        v = rowvec_times_A1hat(p, v)
    return v


def rowvec_times_U(v):
    out = {}
    for s, a in v.items():
        out[s] = out.get(s, 0) + a
        out[s + 1] = out.get(s + 1, 0) + a
    return out


def row_Upow(q, s):
    v = {s: 1}
    for _ in range(q):
        v = rowvec_times_U(v)
    return {k: x for k, x in v.items() if x != 0}


def binom0(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def rand_rat(rng, lo, hi, dens=(1, 2, 3, 4, 7, 16, 97, 1000)):
    d = rng.choice(dens)
    return Fr(rng.randint(int(lo * d), int(hi * d)), d)


# ---------------------------------------------------------------------------------------------
def main():
    rng = random.Random(20261215)
    t_all = time.time()

    # C1 -------------------------------------------------------------------------------------
    t0 = time.time()
    for p in range(1, PMAX + 1):
        pts = [Fr(a, 48) for a in range(-2 * 48, (p + 2) * 48 + 1)]
        pts += [rand_rat(rng, -2, p + 2) for _ in range(150)]
        for x in pts:
            ok("C1 conv==F1", M(p, x) == M_tp(p, x), (p, x))
    print("C1 convolution evaluator == truncated-power F1: %d points, p=1..%d (%.1fs)"
          % (COUNTS.get("C1 conv==F1", 0), PMAX, time.time() - t0))

    # C2 -------------------------------------------------------------------------------------
    t0 = time.time()
    for p in range(1, PMAX + 1):
        for a in range(-3 * 96, (p + 3) * 96 + 1):
            x = Fr(a, 96)
            v = M(p, x)
            ok("C2 P1 nonneg", v >= 0, (p, x))
            if x < 0 or x >= p:
                ok("C2 P2 support", v == 0 and M_tp(p, x) == 0, (p, x))
            else:
                ok("C2 bounded by 1", v <= 1, (p, x))
    print("C2 (P1) M_p>=0, (P2) M_p=0 off [0,p), M_p<=1: %d evaluations (%.1fs)"
          % (COUNTS["C2 P1 nonneg"], time.time() - t0))

    # C3 -------------------------------------------------------------------------------------
    t0 = time.time()
    for p in range(1, PMAX + 1):
        pts = [Fr(a, 96) for a in range(-96, (p + 1) * 96 + 1)]
        pts += [rand_rat(rng, -1, p + 1) for _ in range(200)]
        for x in pts:
            rhs = Fr(1, 2 ** (p - 1)) * sum(comb(p, k) * M(p, 2 * x - k) for k in range(p + 1))
            ok("C3 two-scale (conv)", M(p, x) == rhs, (p, x))
            if p <= 8:
                rhs2 = Fr(1, 2 ** (p - 1)) * sum(comb(p, k) * M_tp(p, 2 * x - k) for k in range(p + 1))
                ok("C3 two-scale (F1)", M_tp(p, x) == rhs2, (p, x))
    print("C3 (P3) two-scale relation exact: %d points (conv evaluator), %d (F1 evaluator) (%.1fs)"
          % (COUNTS["C3 two-scale (conv)"], COUNTS["C3 two-scale (F1)"], time.time() - t0))

    # C4 -------------------------------------------------------------------------------------
    t0 = time.time()
    for q in range(1, 13):
        for s in range(-4, 5):
            row = row_Upow(q, s)
            for i in range(s - 3, s + q + 4):
                ok("C4 U^q Pascal", row.get(i, 0) == binom0(q, i - s), (q, s, i))
    for p in range(1, 13):
        for j in range(-4, 5):
            A1 = row_A1hat(p, j)
            Trow = row_Upow(p, 2 * j)
            ok("C4 A1 = even rows of T", A1 == Trow, (p, j))
    # U: ordered (touching) row supports: max supp(row s) = s+1 <= s' = min supp(row s') for s < s'
    for s in range(-5, 5):
        for s2 in range(s + 1, 6):
            ok("C4 U ordered supports", max(row_Upow(1, s)) <= min(row_Upow(1, s2)), (s, s2))
    print("C4 U^q = Toeplitz C(q,i-s) (q<=12); A^(1) = 2^(1-p) x rows 2j of T; U has ordered supports"
          " (%d checks, %.1fs)" % (sum(v for k, v in COUNTS.items() if k.startswith("C4")), time.time() - t0))

    # C5 -------------------------------------------------------------------------------------
    t0 = time.time()
    n_min = 0
    # U window: all minors
    U = [[row_Upow(1, s).get(i, 0) for i in range(0, 9)] for s in range(0, 8)]
    for rows, cols, d in all_minors(U, 8):
        ok("C5 U TN", d >= 0, (rows, cols, d))
        n_min += 1
    # T = U^p windows
    for p in range(1, 7):
        T = [[binom0(p, i - s) for i in range(0, 11)] for s in range(0, 7)]
        for rows, cols, d in all_minors(T, 5):
            ok("C5 T TN", d >= 0, (p, rows, cols, d))
            n_min += 1
    # A^(1): rows 0..4, all columns of their supports
    for p in range(1, 7):
        cols = list(range(0, 2 * 4 + p + 1))
        A = [[row_A1hat(p, j).get(i, 0) for i in cols] for j in range(0, 5)]
        for rows, cs, d in all_minors(A, 5):
            ok("C5 A1 TN", d >= 0, (p, rows, cs, d))
            n_min += 1
    # A^(2), A^(3): rows 0..3; minors of order <= 3 exhaustively, order 4 sampled
    for r in (2, 3):
        for p in range(1, 5):
            rowsA = [row_Ahat(p, r, j) for j in range(0, 4)]
            # row supports are exactly [2^r j, 2^r j + (2^r - 1) p]
            for j, rw in enumerate(rowsA):
                lo, hi = (2 ** r) * j, (2 ** r) * j + (2 ** r - 1) * p
                ok("C5 A^(r) row support", set(rw) == set(range(lo, hi + 1)) and min(rw.values()) > 0,
                   (r, p, j))
            cols = sorted(set().union(*rowsA))
            A = [[rw.get(i, 0) for i in cols] for rw in rowsA]
            for rows, cs, d in all_minors(A, 3):
                ok("C5 A^(r) TN", d >= 0, (r, p, rows, cs, d))
                n_min += 1
            for rows, cs, d in all_minors(A, 4, sample=3000, rng=rng):
                if len(rows) == 4:
                    ok("C5 A^(r) TN", d >= 0, (r, p, rows, cs, d))
                    n_min += 1
    print("C5 TN windows of U, T=U^p (p<=6), A^(1) (p<=6), A^(2), A^(3) (p<=4): %d minors >= 0;"
          " A^(r) row supports exact (%.1fs)" % (n_min, time.time() - t0))

    # C6 -------------------------------------------------------------------------------------
    t0 = time.time()
    for p in range(1, 8):
        for r in range(0, 5):
            for j in range(-2, 3):
                rw = row_Ahat(p, r, j)
                # generating function: sum_i Ahat_{j,i} z^(i - 2^r j) = (1 + z + ... + z^(2^r - 1))^p
                poly = [1]
                for _ in range(p):
                    new = [0] * (len(poly) + 2 ** r - 1)
                    for a, c in enumerate(poly):
                        for b in range(2 ** r):
                            new[a + b] += c
                    poly = new
                gf = {2 ** r * j + e: c for e, c in enumerate(poly) if c}
                ok("C6 A^(r) generating function", rw == gf, (p, r, j))
                ys = [Fr(a, 12) for a in range(12 * (j - 1), 12 * (j + p + 1) + 1)]
                ys += [rand_rat(rng, j - 1, j + p + 1) for _ in range(25)]
                scale = Fr(1, 2 ** (r * (p - 1)))
                for y in ys:
                    lhs = M(p, y - j)
                    rhs = scale * sum(a * M(p, 2 ** r * y - i) for i, a in rw.items())
                    ok("C6 iterated refinement", lhs == rhs, (p, r, j, y))
    print("C6 M_p(y-j) = sum_i A^(r)_{j,i} M_p(2^r y - i), p<=7, r<=4: %d identities;"
          " row gf = 2^(r(1-p)) (1+...+z^(2^r-1))^p (%.1fs)"
          % (COUNTS["C6 iterated refinement"], time.time() - t0))

    # C7 -------------------------------------------------------------------------------------
    t0 = time.time()
    n7 = 0
    for trial in range(300):
        m = rng.randint(1, 5)
        n = rng.randint(m, 9)
        # ordered supports: row l lives in [c_{2l}, c_{2l+1}] with c_0 <= c_1 <= ... (sorted cuts),
        # so b_l = c_{2l+1} <= c_{2l+2} = a_{l+1}; touching (b_l = a_{l+1}) is forced half the time
        cuts = sorted(rng.randint(0, n - 1) for _ in range(2 * m))
        for l in range(m - 1):
            if rng.random() < 0.5:
                cuts[2 * l + 2] = cuts[2 * l + 1]
        A = [[0] * n for _ in range(m)]
        for l in range(m):
            for c in range(cuts[2 * l], cuts[2 * l + 1] + 1):
                A[l][c] = rng.randint(0, 5)
        # the hypothesis of Lemma 2.1, checked literally on the generated matrix
        supp = [[c for c in range(n) if A[l][c]] for l in range(m)]
        ok("C7 hypothesis holds", all(max(supp[l]) <= min(supp[l2])
                                      for l in range(m) for l2 in range(l + 1, m) if supp[l] and supp[l2]))
        for rows, cols, d in all_minors(A, 5):
            prod = 1
            for a, b in zip(rows, cols):
                prod *= A[a][b]
            ok("C7 ordered-support lemma", d == prod and d >= 0, (A, rows, cols, d))
            n7 += 1
    neg = det_int([[1, 2], [1, 1]])  # rows with overlapping supports {0,1},{0,1}
    ok("C7 negative control", neg < 0, neg)
    print("C7 Lemma 2.1 on 300 random ordered-support matrices: %d minors equal their diagonal"
          " product and are >= 0; overlapping-support control det=%d (%.1fs)" % (n7, neg, time.time() - t0))

    # C8 + C9 --------------------------------------------------------------------------------
    t0 = time.time()
    n8 = n9full = n9red = 0
    configs = []
    for p in range(1, 9):
        for trial in range(40):
            m = rng.randint(1, 4)
            kind = trial % 4
            if kind == 0:      # generic
                ys = sorted(set(rand_rat(rng, -1, p + 3) for _ in range(m)))
            elif kind == 1:    # on knots and half-integers
                ys = sorted(set(Fr(rng.randint(-2, 2 * p + 6), 2) for _ in range(m)))
            elif kind == 2:    # clustered
                base = rand_rat(rng, 0, p)
                ys = sorted(set(base + Fr(rng.randint(0, 6), 200) for _ in range(m)))
            else:              # well separated (keeps r small, allows the full Cauchy-Binet sum)
                ys = sorted(set(Fr(rng.randint(-8, 8 * (p + 3)), 8) for _ in range(m)))
            m = len(ys)
            js = sorted(rng.sample(range(-p - 2, 6), m))
            configs.append((p, ys, js))
    for (p, ys, js) in configs:
        m = len(ys)
        gaps = [ys[l + 1] - ys[l] for l in range(m - 1)]
        r = 0
        if gaps:
            delta = min(gaps)
            while 2 ** r * delta <= p:
                r += 1
        for rr in (r, r + 1):
            # C8: fine supports
            S = []
            for y in ys:
                c = (2 ** rr * y).numerator // (2 ** rr * y).denominator
                Sl = [i for i in range(c - p - 3, c + 4) if M(p, 2 ** rr * y - i) != 0]
                S.append(Sl)
                ok("C8 support in (2^r y - p, 2^r y]", all(2 ** rr * y - p < i <= 2 ** rr * y for i in Sl),
                   (p, y, rr))
            for l in range(m - 1):
                if S[l] and S[l + 1]:
                    ok("C8 ordered fine supports", max(S[l]) < min(S[l + 1]), (p, ys, rr))
            n8 += 1
            # C9: Cauchy-Binet assembly
            rowsA = [row_Ahat(p, rr, j) for j in js]
            W = sorted(set().union(*rowsA))
            scale = Fr(1, 2 ** (rr * (p - 1)))
            Cmat = [[M(p, y - j) for j in js] for y in ys]
            # coarse entries really are F_W times A^T (sum over all of W when |W| is moderate,
            # otherwise over W restricted to the scanned row support S_l, which C2/C8 justify)
            for l, y in enumerate(ys):
                for t in range(m):
                    if len(W) <= 3000:
                        sm = sum(a * M(p, 2 ** rr * y - i) for i, a in rowsA[t].items())
                    else:
                        sm = sum(rowsA[t].get(i, 0) * M(p, 2 ** rr * y - i) for i in S[l])
                    ok("C9 C = F A^T", Cmat[l][t] == scale * sm, (p, ys, js, rr))
            dC = det_frac(Cmat)
            ok("C9 det C >= 0", dC >= 0, (p, ys, js, rr, dC))
            # reduced sum over I = (i_1 in S_1, ..., i_m in S_m)
            red = Fr(0)
            for I in itertools.product(*S):
                f = Fr(1)
                for l, i in enumerate(I):
                    f *= M(p, 2 ** rr * ys[l] - i)
                a = det_int([[rw.get(i, 0) for i in I] for rw in rowsA]) * scale ** m
                ok("C9 term >= 0", f * a >= 0, (p, ys, js, rr, I))
                red += f * a
            ok("C9 reduced CB sum", red == dC, (p, ys, js, rr, red, dC))
            n9red += 1
            if comb(len(W), m) <= 20000:
                full = Fr(0)
                F = [[M(p, 2 ** rr * y - i) for i in W] for y in ys]
                for cols in itertools.combinations(range(len(W)), m):
                    dF = det_frac([[F[l][c] for c in cols] for l in range(m)])
                    if dF == 0:
                        continue
                    ok("C9 det F[:,I] >= 0", dF > 0, (p, ys, rr, cols))
                    dA = det_int([[rw.get(W[c], 0) for c in cols] for rw in rowsA]) * scale ** m
                    ok("C9 det A[J,I] >= 0", dA >= 0, (p, js, rr, cols))
                    full += dF * dA
                ok("C9 full CB sum", full == dC, (p, ys, js, rr, full, dC))
                n9full += 1
    print("C8 fine supports ordered and inside (2^r y - p, 2^r y]: %d configurations (r=r_min and r_min+1)"
          % n8)
    print("C9 Cauchy-Binet assembly: reduced sum == det C in %d cases, full window sum == det C in %d cases,"
          " all terms >= 0 (%.1fs)" % (n9red, n9full, time.time() - t0))

    # C10 ------------------------------------------------------------------------------------
    t0 = time.time()
    n10 = 0
    for p in range(1, 9):
        for trial in range(6):
            kind = trial % 3
            if kind == 0:
                ys = sorted(set(rand_rat(rng, -1, p + 4) for _ in range(6)))
            elif kind == 1:
                ys = sorted(set(Fr(rng.randint(-2, 2 * p + 8), 2) for _ in range(6)))
            else:
                base = rand_rat(rng, 0, p + 2)
                ys = sorted(set(base + Fr(rng.randint(0, 40), 37) for _ in range(6)))
            js = list(range(-p, 5))
            C = [[M(p, y - j) for j in js] for y in ys]
            # integer scaling of each row keeps signs of minors
            Ci = []
            for row in C:
                den = 1
                for v in row:
                    den = den * v.denominator // __import__("math").gcd(den, v.denominator)
                Ci.append([int(v * den) for v in row])
            for rows, cols, d in all_minors(Ci, 5, sample=4000, rng=rng):
                ok("C10 collocation minors >= 0", d >= 0, (p, ys, rows, cols, d))
                n10 += 1
    # Remark 6.4 reorientation: G_{p,k}(s) = det[M_p(y'_l - j'_r)], y'_l = -s_{m-1-l}, j'_r = -(k+m-r)
    n10b = 0
    for p in range(1, 7):
        for trial in range(30):
            m = rng.randint(1, 4)
            s = sorted(set(rand_rat(rng, -1, p + 4) for _ in range(m)))
            m = len(s)
            k = rng.randint(-2, 4)
            G = det_frac([[M(p, k + 1 + j - s[l]) for j in range(m)] for l in range(m)])
            yp = [-s[m - 1 - l] for l in range(m)]
            jp = [-(k + 1 + (m - 1 - r)) for r in range(m)]
            ok("C10 reorientation", all(yp[i] < yp[i + 1] for i in range(m - 1))
               and all(jp[i] < jp[i + 1] for i in range(m - 1)), (s, k))
            H = det_frac([[M(p, yp[l] - jp[r]) for r in range(m)] for l in range(m)])
            ok("C10 G = reoriented det", G == H and G >= 0, (p, s, k, G, H))
            n10b += 1
    print("C10 end result: %d collocation minors (order<=5, p<=8) >= 0; G_{p,k} reorientation identity"
          " in %d cases (%.1fs)" % (n10, n10b, time.time() - t0))

    # C11 ------------------------------------------------------------------------------------
    t0 = time.time()
    neg_cases = [
        (1, ["1", "3/2", "19/10"], ["3/5", "19/20", "7/5"], "real shifts (task statement)"),
        (1, ["3/4", "9/8", "11/8"], ["1/3", "2/3", "1"], "shifts in (1/3)Z"),
        (1, ["77/48", "13/6", "55/24"], ["5/4", "3/2", "7/4"], "shifts in (1/4)Z"),
        (2, ["15/8", "21/8", "127/48"], ["3/2", "7/4", "2"], "shifts in (1/4)Z"),
        (2, ["65/48", "27/16", "29/16"], ["0", "1/3", "2/3"], "shifts in (1/3)Z"),
        (3, ["59/24", "125/48", "17/6"], ["3/4", "5/4", "3/2"], "shifts in (1/4)Z"),
    ]
    for p, ys, ts, label in neg_cases:
        d = det_frac([[M(p, Fr(y) - Fr(t)) for t in ts] for y in ys])
        ok("C11 negative control", d < 0, (p, ys, ts, d))
        print("  control p=%d %-30s det = %s (< 0 expected)" % (p, label, d))
    # closed indicator violates the two-scale relation at x = 1/2; (0,1] satisfies it
    closed = lambda x: 1 if 0 <= x <= 1 else 0
    lopen = lambda x: 1 if 0 < x <= 1 else 0
    x = Fr(1, 2)
    ok("C11 closed indicator fails P3", closed(x) != closed(2 * x) + closed(2 * x - 1))
    print("  control: 1_[0,1] at x=1/2: lhs=%d, rhs=%d (two-scale relation fails)"
          % (closed(x), closed(2 * x) + closed(2 * x - 1)))
    for a in range(-96, 2 * 96 + 1):
        x = Fr(a, 96)
        ok("C11 (0,1] satisfies P3", lopen(x) == lopen(2 * x) + lopen(2 * x - 1), x)
    # half-integer shifts: TN (Remark 6.3), random search finds no negative minor
    nh = 0
    for p in range(1, 5):
        for trial in range(300):
            ts = sorted(rng.sample([Fr(a, 2) for a in range(-2, 2 * p + 3)], 3))
            lo, hi = ts[0], ts[-1] + p
            ys = sorted(set(lo + Fr(rng.randint(0, int((hi - lo) * 48)), 48) for _ in range(3)))
            if len(ys) < 3:
                continue
            for rows, cols, d in all_minors([[M(p, y - t) for t in ts] for y in ys], 3, det=det_frac):
                ok("C11 half-integer shifts TN", d >= 0, (p, ys, ts, rows, cols, d))
                nh += 1
    print("C11 negative controls behave as expected; %d minors with half-integer shifts are >= 0 (%.1fs)"
          % (nh, time.time() - t0))

    # ----------------------------------------------------------------------------------------
    print()
    for k in sorted(COUNTS):
        print("  %-40s %8d checks" % (k, COUNTS[k]))
    total = sum(COUNTS.values())
    print("TOTAL %d checks, %d failures, %.1fs" % (total, len(FAIL), time.time() - t_all))
    print("ALL PASS" if not FAIL else "FAILURES PRESENT")
    return 0 if not FAIL else 1


if __name__ == "__main__":
    sys.exit(main())
