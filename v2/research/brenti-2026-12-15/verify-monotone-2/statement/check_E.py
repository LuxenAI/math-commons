import itertools, math
from functools import lru_cache

# Literal transcription of Lean MC.E, with Nat truncated subtraction
@lru_cache(None)
def E_lean(n, k):
    if n == 0:
        return 1 if k == 0 else 0
    m = n - 1
    if k == 0:
        return E_lean(m, 0)
    j = k - 1
    coeff = max(m + 1 - j, 0)  # Nat subtraction
    return (j + 2) * E_lean(m, j + 1) + coeff * E_lean(m, j)

# Integer recurrence from the source, no truncation, E(n-1,-1)=0
@lru_cache(None)
def E_int(n, k):
    if k < 0:
        return 0
    if n == 0:
        return 1 if k == 0 else 0
    return (k + 1) * E_int(n - 1, k) + (n - k + 1) * E_int(n - 1, k - 1)

# Closed form: permutations of N letters with k descents
def A_closed(N, k):
    return sum((-1)**j * math.comb(N + 1, j) * (k + 1 - j)**N for j in range(k + 1))

def desc(p):
    return sum(1 for i in range(len(p) - 1) if p[i] > p[i + 1])

# 1) brute force n <= 8 (permutations of n+1 <= 9 letters)
for n in range(0, 9):
    cnt = [0] * (n + 3)
    for p in itertools.permutations(range(n + 1)):
        cnt[desc(p)] += 1
    for k in range(n + 3):
        assert cnt[k] == E_lean(n, k), (n, k, cnt[k], E_lean(n, k))
print("brute-force descent count == E_lean for n<=8, k<=n+2")

# 2) truncation never changes value; closed form
NMAX = 120
for n in range(NMAX):
    for k in range(NMAX + 5):
        a = E_lean(n, k); b = E_int(n, k)
        assert a == b, (n, k)
        if k <= n:
            assert a == A_closed(n + 1, k)
        else:
            assert a == 0
print("E_lean == E_int (untruncated) and == closed form for n<%d" % NMAX)

# where would truncation fire? at clause E(m+1, j+1) with j > m+1; check E(m, j) == 0 there
fires = 0
for m in range(NMAX):
    for j in range(m + 2, NMAX + 5):
        fires += 1
        assert E_lean(m, j) == 0
print("truncation sites checked:", fires, "all multiply zero")

def solid2(n, c):
    return E_lean(n, c) * E_lean(n + 1, c + 1) - E_lean(n, c + 1) * E_lean(n + 1, c)

# 3) Claim on finite range
bad1 = [(n, c) for n in range(100) for c in range(105) if not E_lean(n, c) <= E_lean(n + 1, c)]
bad2 = [(n, c) for n in range(100) for c in range(105) if not solid2(n, c) <= solid2(n + 1, c)]
print("part1 violations:", bad1[:5], "part2 violations:", bad2[:5])

# strict cases: show conclusion is not trivial (equalities and strict increases exist)
eq2 = [(n, c) for n in range(10) for c in range(10) if solid2(n, c) == solid2(n + 1, c)]
print("solid2 equalities (n,c<10):", eq2[:12])
# nonzero solid2 positions
print("solid2 table:", [[solid2(n, c) for c in range(5)] for n in range(5)])

# Reverse direction is false: shows the direction matters
print("reverse direction fails e.g.", [(n, c) for n in range(4) for c in range(3) if solid2(n + 1, c) > solid2(n, c)][:3])

# 4) Alternate convention A(N,k) for N>=0, permutations of N letters with k descents (includes N=0 row).
def A(N, k):
    if N == 0:
        return 1 if k == 0 else 0
    return E_lean(N - 1, k)
def s2A(N, c):
    return A(N, c) * A(N + 1, c + 1) - A(N, c + 1) * A(N + 1, c)
extra1 = [(c, A(0, c), A(1, c)) for c in range(5)]
extra2 = [(c, s2A(0, c), s2A(1, c)) for c in range(5)]
print("extra row-0 instances size1:", extra1)
print("extra row-0 instances size2:", extra2)
# Brenti A(n,k), k>=1 indexing: A1(n,k)=perms of [n] with k-1 descents, n>=1,k>=1 -> E(n-1,k-1)
# Same matrix shifted by (1,1): identical solid minor families.
