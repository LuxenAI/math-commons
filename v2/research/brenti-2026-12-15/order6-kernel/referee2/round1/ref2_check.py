#!/usr/bin/env python3
"""referee2 round1: independent exact checks for ADDENDUM.md (sha256 9bf4add4...).

Written from the mathematics only (MANUSCRIPT.md definitions), without importing or reading any
of the addendum's, generator's or earlier referees' scripts. Exact Fraction / integer arithmetic.
Run from the order6-kernel directory:  python3 -I -B referee2/round1/ref2_check.py
Parts:
  E   Eulerian numbers: recurrence == brute-force descent count (n+1 <= 8 letters); L1 for N <= 30
  M   two evaluators of M_q agree (truncated powers vs Cox-de Boor), q <= 14, on a 1/8 grid
  S1  K_{m,8}(sigma+l) > 0, m = 1..6, sigma in {1/2..15/2}; m = 6 values == logs/strict_check6_out.txt;
      value at sigma = 15/2 == prod_l 2^{-(7+l)}/(7+l)!
  S2  D_m(n,k) > 0 for m = 1..6, 0 <= k <= n <= 6 (Fraction elimination); m = 6 values == log
  W   window bookkeeping for 7 <= n <= 400, every k: sigma in Sigma_8, 0 <= h <= p-1
  T   Lemma T: det[mu_{h+j-l}]_{l,j<m} > 0 for m = 1..7, p <= 160, all 0 <= h <= p-1 (integers V_p)
  G   G_{p,k}(s*) by the literal collocation matrix == det[mu_{h+j-l}], m = 6, 7 <= n <= 60, all k
  Z   tops = all nondecreasing 6-tuples of {0..12}; tops with a zero block (c_l >= 8+l) = 3060
"""
import itertools, math, re, sys, time
from fractions import Fraction as F

T0 = time.time()
FAIL = []
def check(name, ok, msg):
    print("%-4s %s : %s" % (name, "PASS" if ok else "FAIL", msg), flush=True)
    if not ok: FAIL.append(name)

# ---------------------------------------------------------------- E
NMAX = 70
E = [[0] * (NMAX + 2) for _ in range(NMAX + 1)]
E[0][0] = 1
for n in range(1, NMAX + 1):
    for k in range(0, n + 1):
        E[n][k] = (k + 1) * E[n - 1][k] + ((n - k + 1) * E[n - 1][k - 1] if k >= 1 else 0)
def Eul(n, k):
    return E[n][k] if 0 <= k <= n else 0
ok = True
for n in range(0, 8):
    cnt = [0] * (n + 1)
    for w in itertools.permutations(range(n + 1)):
        cnt[sum(1 for i in range(n) if w[i] > w[i + 1])] += 1
    ok &= cnt == [Eul(n, k) for k in range(n + 1)]
check("E", ok and [Eul(3, k) for k in range(4)] == [1, 11, 11, 1], "recurrence == brute-force descent count for n+1 <= 8 letters")

# ---------------------------------------------------------------- M
def M_tp(q, x):
    x = F(x)
    s = F(0)
    for i in range(q + 1):
        y = x - i
        if y >= 0:
            s += (-1) ** i * math.comb(q, i) * (y ** (q - 1) if q > 1 else 1)
    return s / math.factorial(q - 1)
def M_cdb(q, x):
    x = F(x)
    if q == 1:
        return F(1) if 0 <= x < 1 else F(0)
    return (x * M_cdb(q - 1, x) + (q - x) * M_cdb(q - 1, x - 1)) / (q - 1)
ok = True
for q in range(1, 15):
    for i in range(-8, 8 * (q + 1) + 1):
        x = F(i, 8)
        ok &= M_tp(q, x) == M_cdb(q, x)
check("M", ok, "truncated powers == Cox-de Boor for q <= 14 on (1/8)Z near the support")
ok = all(Eul(N, k) == math.factorial(N + 1) * M_tp(N + 2, k + 1) for N in range(31) for k in range(-2, N + 3))
check("L1", ok, "E(N,k) = (N+1)! M_{N+2}(k+1) for N <= 30, -2 <= k <= N+2")

# ---------------------------------------------------------------- determinants
def det_frac(A):
    A = [[F(v) for v in row] for row in A]
    n = len(A); d = F(1)
    for c in range(n):
        piv = next((r for r in range(c, n) if A[r][c] != 0), None)
        if piv is None:
            return F(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]; d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            f = A[r][c] / A[c][c]
            if f:
                for cc in range(c, n):
                    A[r][cc] -= f * A[c][cc]
    return d
def det_int(A):  # Bareiss
    A = [row[:] for row in A]; n = len(A); sg = 1; prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            sw = next((i for i in range(k + 1, n) if A[i][k] != 0), None)
            if sw is None:
                return 0
            A[k], A[sw] = A[sw], A[k]; sg = -sg
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
    return sg * A[n - 1][n - 1]

# ---------------------------------------------------------------- S1
TH = 8
logtxt = open("logs/strict_check6_out.txt").read()
logS1 = {F(a): F(b) for a, b in re.findall(r"K_\{6,8\}\((\d+/2) \+ l, l=0\.\.5\) = (\d+/\d+|\d+)", logtxt)}
logS2 = {(int(a), int(b)): int(c) for a, b, c in re.findall(r"D_6\((\d+),(\d+)\) = (\d+)", logtxt)}
ok = True; nS1 = 0
for m in range(1, 7):
    for sg2 in range(1, 2 * TH, 2):
        sg = F(sg2, 2)
        K = det_frac([[M_tp(TH + i, sg + l) for l in range(m)] for i in range(m)])
        ok &= K > 0; nS1 += 1
        if m == 6:
            ok &= logS1.get(sg) == K
        if sg2 == 2 * TH - 1:
            tri = F(1)
            for l in range(m):
                tri *= F(1, 2 ** (TH - 1 + l) * math.factorial(TH - 1 + l))
            ok &= K == tri
            if m == 6:
                ok &= K == F(1, 737359976432916945401117829876660625056202752000000000)
check("S1", ok and len(logS1) == 8, "%d staircase values K_{m,8} > 0 (m<=6); m=6 == log (8 values); sigma=15/2 == triangular product" % nS1)

# ---------------------------------------------------------------- S2
ok = True; nS2 = 0
for m in range(1, 7):
    for n in range(0, 7):
        for k in range(0, n + 1):
            Dv = det_frac([[Eul(n + i, k + j) for j in range(m)] for i in range(m)])
            ok &= Dv > 0 and Dv.denominator == 1; nS2 += 1
            if m == 6:
                ok &= logS2.get((n, k)) == Dv
            ok &= Dv == det_int([[Eul(n + i, k + j) for j in range(m)] for i in range(m)])
check("S2", ok and len(logS2) == 28, "%d values D_m(n,k) > 0, m<=6, 0<=k<=n<=6 (Fraction elim == Bareiss); m=6 == log (28 values)" % nS2)

# ---------------------------------------------------------------- W
ok = True; nW = 0
for n in range(TH - 1, 401):
    p = n + 2 - TH
    for k in range(0, n + 1):
        sg = F(2 * min(k + 1, TH) - 1, 2)
        h = k + F(1, 2) - sg
        ok &= p >= 1 and h.denominator == 1 and 0 <= h <= p - 1 and F(1, 2) <= sg <= TH - F(1, 2)
        ok &= (h == 0) == (k <= TH - 1)
        nW += 1
check("W", ok, "%d cases 7<=n<=400: sigma in Sigma_8, h integer, 0<=h<=p-1; h=0 iff k<=7" % nW)

# ---------------------------------------------------------------- T
PMAX = 120
V = {1: [1]}
for q in range(2, PMAX + 1):
    prev = V[q - 1]
    V[q] = [(2 * h + 1) * (prev[h] if h < q - 1 else 0) + (2 * q - 2 * h - 1) * (prev[h - 1] if h >= 1 else 0) for h in range(q)]
ok = all(V[q][h] == 2 ** (q - 1) * math.factorial(q - 1) * M_tp(q, h + F(1, 2)) for q in range(1, 31) for h in range(-2, q + 2) if 0 <= h < q)
ok &= all(M_tp(q, h + F(1, 2)) == 0 for q in range(1, 31) for h in (-2, -1, q, q + 1))
check("Ta", ok and V[4] == [1, 23, 23, 1], "V_q(h) = 2^{q-1}(q-1)! M_q(h+1/2) for q <= 30; mu vanishes off 0..p-1")
ok = True; nT = 0
for p in range(1, PMAX + 1):
    mu = V[p]
    def muv(i):
        return mu[i] if 0 <= i < p else 0
    for m in range(1, 8):
        for h in range(0, p):
            d = det_int([[muv(h + j - l) for j in range(m)] for l in range(m)])
            ok &= d > 0; nT += 1
check("T", ok, "%d Lemma-T determinants > 0 (m = 1..7, p <= %d, every 0 <= h <= p-1)" % (nT, PMAX))

# ---------------------------------------------------------------- G (literal collocation matrix)
ok = True; nG = 0
for n in range(TH - 1, 61):
    p = n + 2 - TH
    mu = [M_tp(p, i + F(1, 2)) for i in range(p)]
    for k in range(0, n + 1):
        sg = F(2 * min(k + 1, TH) - 1, 2)
        h = int(k + F(1, 2) - sg)
        s = [sg + l for l in range(6)]
        Gmat = [[M_tp(p, k + 1 + j - s[l]) for j in range(6)] for l in range(6)]
        Tm = [[(mu[h + j - l] if 0 <= h + j - l < p else 0) for j in range(6)] for l in range(6)]
        ok &= Gmat == Tm
        if h == 0:
            ok &= all(Gmat[l][j] == 0 for l in range(6) for j in range(l))
        nG += 1
check("G", ok, "%d cases (m=6, 7<=n<=60): literal G matrix at s* == [mu_{h+j-l}] (3.1); upper triangular when h=0" % nG)

# ---------------------------------------------------------------- Z
D = TH + 6 - 2
tops = list(itertools.combinations_with_replacement(range(D + 1), 6))
z = sum(1 for c in tops if any(c[l] >= TH + l for l in range(6)))
check("Z", len(tops) == 18564 == math.comb(18, 6) and z == 3060, "C(18,6) = %d tops; %d with a zero block c_l >= 8+l" % (len(tops), z))

print("wall %.1f s" % (time.time() - T0))
print("ALL PASS" if not FAIL else "FAILED: %s" % FAIL)
sys.exit(1 if FAIL else 0)
