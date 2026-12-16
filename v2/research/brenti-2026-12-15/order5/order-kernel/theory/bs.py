"""Cardinal B-splines M_q (order q, knots 0..q), exact and float.

M_1 = 1_[0,1),  M_{q+1} = M_q * M_1.
Exact: piecewise polynomial pieces with Fraction coefficients.
Float: stable Cox-de Boor style recurrence (q-1)M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1).
"""
from fractions import Fraction as F
from math import comb, factorial, floor
import functools

@functools.lru_cache(maxsize=None)
def piece(q, j):
    """Coefficients (low degree first) of u -> M_q(j+u), u in [0,1]. Zero if j<0 or j>=q."""
    if j < 0 or j >= q:
        return tuple([F(0)] * q)
    # (q-1)! M_q(x) = sum_{i<=j} (-1)^i C(q,i) (x-i)^{q-1}, x=j+u
    c = [F(0)] * q
    for i in range(j + 1):
        s = (-1) ** i * comb(q, i)
        d = j - i  # (u+d)^{q-1}
        for e in range(q):
            c[e] += s * comb(q - 1, e) * F(d) ** (q - 1 - e)
    f = factorial(q - 1)
    return tuple(x / f for x in c)

def M_exact(q, x):
    x = F(x)
    if x < 0 or x >= q:
        return F(0)
    j = floor(x)
    u = x - j
    c = piece(q, j)
    r = F(0)
    for e in reversed(range(q)):
        r = r * u + c[e]
    return r

def M_float(q, x):
    """Stable recurrence in floats (works for any real x)."""
    # compute M_1..M_q at x, x-1, ..., x-(q-1) via triangular recurrence
    # vals[t] = M_r(x - t)
    vals = [1.0 if 0.0 <= x - t < 1.0 else 0.0 for t in range(q)]
    for r in range(2, q + 1):
        new = []
        for t in range(q - r + 1):
            y = x - t
            new.append((y * vals[t] + (r - y) * vals[t + 1]) / (r - 1))
        vals = new
    return vals[0]

def det_exact(A):
    """Fraction Gaussian elimination."""
    A = [list(map(F, r)) for r in A]
    n = len(A)
    d = F(1)
    for c in range(n):
        p = None
        for r in range(c, n):
            if A[r][c] != 0:
                p = r
                break
        if p is None:
            return F(0)
        if p != c:
            A[c], A[p] = A[p], A[c]
            d = -d
        d *= A[c][c]
        for r in range(c + 1, n):
            if A[r][c] != 0:
                f = A[r][c] / A[c][c]
                for cc in range(c, n):
                    A[r][cc] -= f * A[c][cc]
    return d

def K_exact(m, a, s):
    return det_exact([[M_exact(a + i, sl) for sl in s] for i in range(m)])

def eulerian(N):
    E = [[1]]
    for n in range(1, N + 1):
        prev = E[-1]
        row = []
        for k in range(n + 1):
            v = 0
            if k <= n - 1:
                v += (k + 1) * prev[k]
            if k >= 1:
                v += (n - k + 1) * prev[k - 1]
            row.append(v)
        E.append(row)
    return E

if __name__ == "__main__":
    E = eulerian(12)
    for N in range(12):
        for k in range(N + 2):
            lhs = E[N][k] if k <= N else 0
            rhs = factorial(N + 1) * M_exact(N + 2, k + 1)
            assert lhs == rhs, (N, k, lhs, rhs)
    import random
    for _ in range(2000):
        q = random.randint(1, 12)
        x = random.uniform(-1, q + 1)
        assert abs(M_float(q, x) - float(M_exact(q, F(x)))) < 1e-12
    print("E(N,k) = (N+1)! M_{N+2}(k+1) checked for N<12; float recurrence ok")
