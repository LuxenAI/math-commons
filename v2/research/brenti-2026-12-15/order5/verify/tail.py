"""n0(k) for the C4 tail criterion, same method as PROOF.md section C4.

T_k(n) = c_k * max_i sum_j (j+1)^i * ehat_ij(n),
ehat_ij(n) = sum_{l<j} C(n+i+2, j-l) ((l+1)/(j+1))^(n+i+1),   0 <= i,j <= k,
c_k = ||W^-1||_inf = max_j (k+2)! / ((j+2) j! (k-j)!)   (Lagrange coefficients, alternating signs).
(ii) rho<1  <=>  n+i+2 > j for all i,j  <=>  n >= k-1.   For n >= k-1, T_k is nonincreasing.
n0(k) := min{ n >= k-1 : T_k(n) < 1 }.
Float search in log space, exact integer confirmation of T(n0)<1 and T(n0-1)>=1 for k <= KEXACT.
"""
import sys, math, time, json
from fractions import Fraction
from math import comb, lgamma, log, exp

KMAX = int(sys.argv[1]); KEXACT = int(sys.argv[2]); OUT = sys.argv[3]
sys.set_int_max_str_digits(0)

def ck(k):
    return max(Fraction(math.factorial(k + 2), (j + 2) * math.factorial(j) * math.factorial(k - j)) for j in range(k + 1))

def ck_exact_inverse(k):
    # Gauss-Jordan on W = ((j+1)^i), rows i, columns j
    n = k + 1
    A = [[Fraction((j + 1) ** i) for j in range(n)] + [Fraction(int(i == r)) for r in range(n)] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]
        pv = A[c][c]; A[c] = [x / pv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]; A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    inv = [row[n:] for row in A]
    return max(sum(abs(x) for x in row) for row in inv)

def logT(k, n, lc):
    best = -1e300
    for i in range(k + 1):
        terms = []
        for j in range(1, k + 1):
            for l in range(j):
                d = j - l; N = n + i + 2
                lC = lgamma(N + 1) - lgamma(d + 1) - lgamma(N - d + 1)
                terms.append(i * log(j + 1) + lC + (n + i + 1) * (log(l + 1) - log(j + 1)))
        m = max(terms)
        s = m + log(sum(exp(t - m) for t in terms))
        best = max(best, s)
    return lc + best

def T_exact_lt1(k, n, c):
    """exact test of c * max_i S_i < 1 using the common denominator lcm(1..k+1)^(n+1)."""
    Lb = 1
    for j in range(1, k + 2):
        Lb = Lb * j // math.gcd(Lb, j)
    L = Lb ** (n + 1)
    mult = [L // (j + 1) ** (n + 1) for j in range(k + 1)]
    powc = {}
    best = 0
    for i in range(k + 1):
        e = n + i + 1
        tot = 0
        for j in range(1, k + 1):
            Nij = 0
            for l in range(j):
                key = (l + 1, e)
                if key not in powc:
                    powc[key] = (l + 1) ** e
                Nij += comb(n + i + 2, j - l) * powc[key]
            tot += Nij * mult[j]
        best = max(best, tot)
    # c * best / L < 1
    return c.numerator * best < c.denominator * L

res = []
t0 = time.time()
EXTRA = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else []
for k in list(range(1, KMAX + 1)) + EXTRA:
    c = ck(k)
    if k <= 20:
        assert ck_exact_inverse(k) == c, k
    lc = log(c)
    lo = max(k - 1, 1); hi = lo
    while logT(k, hi, lc) >= 0:
        hi *= 2
    # nonincreasing for n >= k-1: binary search minimal n with logT < 0
    a, b = lo, hi
    while a < b:
        mid = (a + b) // 2
        if logT(k, mid, lc) < 0: b = mid
        else: a = mid + 1
    n0 = a
    ent = {"k": k, "n0": n0, "c_k": str(c), "logT_n0": round(logT(k, n0, lc), 6)}
    if k <= KEXACT:
        ts = time.time()
        ok_n0 = T_exact_lt1(k, n0, c)
        ok_prev = (not T_exact_lt1(k, n0 - 1, c)) if n0 - 1 >= k - 1 else True
        ent["exact_T(n0)<1"] = ok_n0; ent["exact_T(n0-1)>=1"] = ok_prev
        ent["exact_s"] = round(time.time() - ts, 1)
        assert ok_n0
    res.append(ent)
    print(json.dumps(ent), flush=True)
json.dump(res, open(OUT, "w"), indent=1)
print("done", round(time.time() - t0, 1), "s")
