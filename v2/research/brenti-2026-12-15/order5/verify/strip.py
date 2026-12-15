"""Critic check: exact fraction-free Neville elimination of the 17-column strip E[0..R | 0..K].

Purpose: machine-check the C3 mechanism (pivot identity + bidiagonal factorization) on the real
matrix over the whole finite range of C5 and into the tail regime of C4, independently of the
author's Bareiss-based C5 and of both reviewers' code.

Fraction-free form.  V^{(k)}_i is row i at the start of stage k, scaled so that
  F^{(k)}_i = V^{(k)}_i / P^{(k)}_i,  P^{(k)}_i := piv[k-1][i-1]   (piv[-1][*] := 1),
  piv[k][i] := V^{(k)}_i[k].
Update (rows i = R..k+1, bottom-up so row i-1 is still the stage-k row):
  V^{(k+1)}_i = (V^{(k)}_i * piv[k][i-1] - piv[k][i] * V^{(k)}_{i-1}) / P^{(k)}_i     (exact division asserted)
Algebra: with m = (piv[k][i]/P_i) / (piv[k][i-1]/P_{i-1}),  F_i - m F_{i-1} = V^{(k+1)}_i / piv[k][i-1],
which is the stage-(k+1) scaling.  So this IS Neville elimination with multipliers
  m(i,k) = piv[k][i] * piv[k-1][i-2] / (piv[k-1][i-1] * piv[k][i-1]),
positive iff the integer pivots are positive.  The entries E come from the recurrence.

Outputs: positivity of all pivots, final matrix [Diag;0], sample of pivots for comparison with
independent Bareiss determinants (bareiss.py), modular reconstruction of E from the factors in
step order (F_1 leftmost), and exact match of the multipliers with cert/neville_N60.json for
i<=60, k<=K.
"""
import sys, time, json, hashlib, random
from fractions import Fraction

K = int(sys.argv[1]); R = int(sys.argv[2]); OUT = sys.argv[3]
CERT = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
CORRUPT = tuple(map(int, sys.argv[5].split(","))) if len(sys.argv) > 5 else None  # negative control n,k
t0 = time.time()

# --- E strip from the recurrence of the statement
E = [[0] * (K + 1) for _ in range(R + 1)]
E[0][0] = 1
for n in range(1, R + 1):
    prev = E[n - 1]; row = E[n]
    for k in range(0, min(n, K) + 1):
        a = (k + 1) * prev[k]
        b = (n - k + 1) * prev[k - 1] if k >= 1 else 0
        row[k] = a + b
assert all(E[n][0] == 1 for n in range(R + 1))
# anchor 1: recurrence == closed form (C2) on the whole strip
from math import comb
cf_bad = 0
for n in range(R + 1):
    for k in range(K + 1):
        v = sum((-1)**t * comb(n + 2, t) * (k + 1 - t)**(n + 1) for t in range(k + 1)) if k <= n else 0
        if v != E[n][k]:
            cf_bad += 1
print("recurrence vs closed form mismatches:", cf_bad, flush=True)
assert cf_bad == 0
if CORRUPT:
    E[CORRUPT[0]][CORRUPT[1]] += CORRUPT[2]
    print("NEGATIVE CONTROL: E[%d][%d] += %d" % CORRUPT)
assert all(E[n][n] == 1 for n in range(K + 1))

V = [row[:] for row in E]          # current rows
piv = []                            # piv[k][i] for i>=k (list indexed by i, None for i<k)
stage_time = []
nonpos = []
divfail = 0
for k in range(K + 1):
    ts = time.time()
    pk = [None] * (R + 1)
    for i in range(k, R + 1):
        pk[i] = V[i][k]
        if pk[i] <= 0:
            nonpos.append((k, i, pk[i]))
    piv.append(pk)
    if nonpos:
        break
    prevpiv = piv[k - 1] if k >= 1 else None
    for i in range(R, k, -1):
        P = prevpiv[i - 1] if k >= 1 else 1
        a = pk[i - 1]; b = pk[i]
        Vi = V[i]; Vm = V[i - 1]
        new = [0] * (K + 1)
        for j in range(k + 1, K + 1):
            num = Vi[j] * a - b * Vm[j]
            q, r = divmod(num, P)
            if r:
                divfail += 1
            new[j] = q
        # column k becomes exactly zero by construction; check it
        assert Vi[k] * a - b * Vm[k] == 0
        # columns < k were zero already
        for j in range(k):
            assert Vi[j] == 0 and Vm[j] == 0
        V[i] = new
    stage_time.append(time.time() - ts)
    print(f"stage {k:2d}: {stage_time[-1]:7.1f}s  max pivot bits {max(p.bit_length() for p in pk[k:])}", flush=True)

# anchor 2: D(r,1) = 2^r - 1 for every r (column k=1 of the pivots)
d1_ok = all(piv[1][r] == 2**r - 1 for r in range(1, R + 1)) if K >= 1 and len(piv) > 1 else None
print("D(r,1)=2^r-1 for all r<=R:", d1_ok, flush=True)
if OUT == "-":
    print(f"TIME-ONLY K={K} R={R} elimination_s={sum(stage_time):.1f} nonpos={len(nonpos)} divfail={divfail} maxbits={max(p.bit_length() for p in piv[K][K:])}")
    raise SystemExit(0 if not nonpos and not divfail else 1)
res = {"K": K, "R": R, "D_r1_mersenne": d1_ok, "closed_form_mismatches": cf_bad, "nonpositive_pivots": [list(x[:2]) for x in nonpos], "exact_division_failures": divfail,
       "stage_seconds": [round(s, 2) for s in stage_time]}
print("nonpositive pivots:", len(nonpos), "exact-division failures:", divfail)
assert not nonpos, nonpos[:3]
assert divfail == 0

# --- final matrix: rows i<=K equal e_i * (piv[i][i]/piv[i-1][i-1]); rows i>K are zero
final_ok = True
diag = []
for i in range(R + 1):
    row = V[i]
    if i <= K:
        # row i was last changed at stage i-1; it is V^{(i)}_i, entries j>i must be 0
        d = Fraction(piv[i][i], piv[i - 1][i - 1] if i >= 1 else 1)
        diag.append(d)
        if any(row[j] != 0 for j in range(K + 1) if j != i) or row[i] != piv[i][i]:
            final_ok = False
    else:
        if any(x != 0 for x in row):
            final_ok = False
res["final_is_[Diag;0]"] = final_ok
res["diag_all_one"] = all(d == 1 for d in diag)
assert final_ok

# --- multipliers (as exact Fractions only where needed), steps in elimination order
def mult(i, k):
    num = piv[k][i] * (piv[k - 1][i - 2] if k >= 1 else 1)
    den = (piv[k - 1][i - 1] if k >= 1 else 1) * piv[k][i - 1]
    return num, den

steps = [(i, k) for k in range(K + 1) for i in range(R, k, -1)]
res["steps"] = len(steps)

# --- modular reconstruction E = F_1 F_2 ... F_T [Diag;0]  (F_t = I + m_t e_{i_t,i_t-1})
for p in (1000000000000000003, 18446744073709551557):  # not Mersenne: D(r,1)=2^r-1
    X = [[0] * (K + 1) for _ in range(R + 1)]
    for i in range(K + 1):
        X[i][i] = diag[i].numerator * pow(diag[i].denominator, -1, p) % p
    for (i, k) in reversed(steps):           # innermost factor F_T applied first
        num, den = mult(i, k)
        m = num % p * pow(den % p, -1, p) % p
        Xi = X[i]; Xm = X[i - 1]
        for j in range(K + 1):
            Xi[j] = (Xi[j] + m * Xm[j]) % p
    ok = all(X[n][k] == E[n][k] % p for n in range(R + 1) for k in range(K + 1))
    # opposite order must fail (D2 of the referee)
    Y = [[0] * (K + 1) for _ in range(R + 1)]
    for i in range(K + 1):
        Y[i][i] = diag[i].numerator * pow(diag[i].denominator, -1, p) % p
    for (i, k) in steps:
        num, den = mult(i, k)
        m = num % p * pow(den % p, -1, p) % p
        Yi = Y[i]; Ym = Y[i - 1]
        for j in range(K + 1):
            Yi[j] = (Yi[j] + m * Ym[j]) % p
    ok_rev = all(Y[n][k] == E[n][k] % p for n in range(R + 1) for k in range(K + 1))
    res[f"reconstruct_mod_{p.bit_length()}bit"] = ok
    res[f"opposite_order_reconstructs_mod_{p.bit_length()}bit"] = ok_rev
    assert ok

# --- multipliers vs certificate neville_N60.json (stage-k multipliers depend only on columns <= k)
if CERT:
    d = json.load(open(CERT))
    cmap = {}
    for (i, k, s) in d["steps"]:
        cmap[(i, k)] = Fraction(s)
    cnt = 0; bad = 0
    for k in range(K + 1):
        for i in range(min(R, 60), k, -1):
            num, den = mult(i, k)
            # NB: on the 61x61 block the multipliers at stage k depend only on columns 0..k
            # and rows 0..60, identical to the strip restricted to rows <= 60? Only if the
            # strip's rows <= 60 are processed identically: yes, row i only uses rows <= i.
            if Fraction(num, den) != cmap[(i, k)]:
                bad += 1
            cnt += 1
    res["cert_multiplier_matches"] = cnt - bad
    res["cert_multiplier_mismatches"] = bad
    assert bad == 0

# --- multipliers: min / is every one > 0 (follows from pivot positivity; recorded)
minm = None
for (i, k) in steps:
    num, den = mult(i, k)
    assert num > 0 and den > 0
    if k >= 1 and i <= R:
        pass
res["all_multipliers_positive"] = True

# --- sample of pivots for the independent Bareiss comparison
n0 = {1: 4, 2: 15, 3: 34, 4: 60, 5: 95, 6: 137, 7: 188, 8: 247, 9: 316, 10: 393, 11: 480, 12: 576,
      13: 682, 14: 798, 15: 924, 16: 1059}
rng = random.Random(20261215)
sample = []
for k in range(1, K + 1):
    pts = {k, k + 1, min(R, n0[k] + k - 1), min(R, n0[k] + k), R}
    while len(pts) < 9:
        pts.add(rng.randint(k, R))
    for r in sorted(pts):
        sample.append((k, r))
res["sample"] = [[k, r, hashlib.sha256(format(piv[k][r], "x").encode()).hexdigest()] for (k, r) in sample]
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({x: res[x] for x in res if x not in ("sample",)}, indent=1))
print("STRIP OK")
