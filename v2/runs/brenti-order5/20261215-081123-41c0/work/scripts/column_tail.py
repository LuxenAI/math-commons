"""Bounded-column theorem: D(r,k) := det[E(r-k+i, j)]_{0<=i,j<=k} > 0 for all r >= k, k = 1..K.
  mode 'make K out.json' : find thresholds n0(k) and write them.
  mode 'check in.json'   : verify (ii),(iii) at n0 and (iv) D(r,k)>0 exactly for k<=r<n0+k.
Everything is exact rational/integer arithmetic."""
import sys, json
from fractions import Fraction as Fr
from math import comb
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from eulerian import eulerian_rows, ent

def inv(M):
    n = len(M); A = [[Fr(x) for x in r] + [Fr(int(i == j)) for j in range(n)] for i, r in enumerate(M)]
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0); A[c], A[p] = A[p], A[c]
        piv = A[c][c]; A[c] = [x / piv for x in A[c]]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c]; A[r] = [x - f * y for x, y in zip(A[r], A[c])]
    return [r[n:] for r in A]

def winv_norm(k):
    W = [[(j + 1) ** i for j in range(k + 1)] for i in range(k + 1)]
    Wi = inv(W)
    return max(sum(abs(x) for x in row) for row in Wi)

def ehat(i, j, n):
    return sum(comb(n + i + 2, j - l) * Fr(l + 1, j + 1) ** (n + i + 1) for l in range(j))

def ratio_cond(n, k):
    return all(Fr(l + 1, j + 1) * Fr(n + i + 3, n + i + 3 - (j - l)) < 1
               for i in range(k + 1) for j in range(k + 1) for l in range(j))

def delta_bound(n, k):
    return max(sum((j + 1) ** i * ehat(i, j, n) for j in range(k + 1)) for i in range(k + 1))

def tail_ok(n, k, c):
    return ratio_cond(n, k) and c * delta_bound(n, k) < 1

def bareiss(M):
    M = [r[:] for r in M]; n = len(M); prev = 1; sign = 1
    for c in range(n - 1):
        if M[c][c] == 0:
            p = next((r for r in range(c + 1, n) if M[r][c] != 0), None)
            if p is None: return 0
            M[c], M[p] = M[p], M[c]; sign = -sign
        for i in range(c + 1, n):
            for j in range(c + 1, n):
                M[i][j] = (M[i][j] * M[c][c] - M[i][c] * M[c][j]) // prev
        prev = M[c][c]
    return sign * M[n - 1][n - 1]

if sys.argv[1] == "make":
    K = int(sys.argv[2]); out = []
    for k in range(1, K + 1):
        c = winv_norm(k); n = 1
        while not tail_ok(n, k, c): n *= 2
        lo, hi = n // 2, n
        while hi - lo > 1:
            m = (lo + hi) // 2
            if tail_ok(m, k, c): hi = m
            else: lo = m
        out.append({"k": k, "n0": hi, "WinvNorm": f"{c.numerator}/{c.denominator}",
                    "tailBoundApprox": float(c * delta_bound(hi, k))})
        print(out[-1], flush=True)
    json.dump({"K": K, "entries": out}, open(sys.argv[3], "w"), indent=1)
else:
    d = json.load(open(sys.argv[2])); K = d["K"]
    assert [e["k"] for e in d["entries"]] == list(range(1, K + 1))
    R = max(e["n0"] + e["k"] for e in d["entries"])
    E = eulerian_rows(R)
    for e in d["entries"]:
        k, n0 = e["k"], e["n0"]
        c = winv_norm(k)
        assert ratio_cond(n0, k), k
        assert c * delta_bound(n0, k) < 1, k
        for r in range(k, n0 + k):
            D = bareiss([[ent(E, r - k + i, j) for j in range(k + 1)] for i in range(k + 1)])
            assert D > 0, (r, k)
        print("k=%d: tail conditions hold at n0=%d; D(r,%d)>0 exactly for %d<=r<%d" % (k, n0, k, k, n0 + k), flush=True)
    print("OK: D(r,k)>0 for all r>=k, 0<=k<=%d (k=0 trivial: D(r,0)=1)" % K)
