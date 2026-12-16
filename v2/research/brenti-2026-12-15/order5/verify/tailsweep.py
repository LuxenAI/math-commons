"""Exact sweep of the C4 bound T_k(n) for k=1..16: nonincreasing and <1 on n0..n0+NS and at sparse
larger n; (ii) read correctly (rho<1 with positive denominator) <=> n0 >= k-1."""
import sys, math, json, time
from fractions import Fraction
from math import comb
sys.set_int_max_str_digits(0)
NS = int(sys.argv[1])
n0 = {1: 4, 2: 15, 3: 34, 4: 60, 5: 95, 6: 137, 7: 188, 8: 247, 9: 316, 10: 393, 11: 480, 12: 576,
      13: 682, 14: 798, 15: 924, 16: 1059}
def ck(k):
    return max(Fraction(math.factorial(k + 2), (j + 2) * math.factorial(j) * math.factorial(k - j)) for j in range(k + 1))
def T(k, n, c):
    Lb = 1
    for j in range(1, k + 2): Lb = Lb * j // math.gcd(Lb, j)
    L = Lb ** (n + 1)
    best = 0
    for i in range(k + 1):
        e = n + i + 1; tot = 0
        for j in range(1, k + 1):
            Nij = sum(comb(n + i + 2, j - l) * (l + 1) ** e for l in range(j))
            tot += Nij * (L // (j + 1) ** (n + 1))
        best = max(best, tot)
    return c * Fraction(best, L)
t0 = time.time(); out = {}
for k in range(1, 17):
    c = ck(k)
    assert n0[k] >= k - 1                      # (ii) <=> n0 >= k-1 (with x-d>0)
    for n in range(n0[k], n0[k] + 1):          # rho at n0: denominator positive and rho<1 for all triples
        for i in range(k + 1):
            for j in range(1, k + 1):
                for l in range(j):
                    x = n + i + 3; d = j - l
                    assert x - d > 0 and Fraction((l + 1) * x, (j + 1) * (x - d)) < 1
    ns = list(range(n0[k], n0[k] + NS + 1)) + [2 * n0[k], 5 * n0[k], 20 * n0[k]]
    prev = None; ok = True; vals = []
    for n in ns:
        v = T(k, n, c)
        if not v < 1: ok = False
        if prev is not None and n == prev[0] + 1 and not v <= prev[1]: ok = False
        if prev is not None and n > prev[0] + 1 and not v <= prev[1]: ok = False
        prev = (n, v); vals.append((n, float(v)))
    out[k] = {"ok": ok, "T(n0)": vals[0][1], "T(n0+NS)": vals[NS][1], "T(20n0)": vals[-1][1]}
    print(k, out[k], round(time.time() - t0, 1), flush=True)
    assert ok
print("TAILSWEEP OK", round(time.time() - t0, 1), "s")
