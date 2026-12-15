# Referee's own exact B-spline / Eulerian toolkit (pure Fractions). Independent of the author's code.
from fractions import Fraction as Fr
from functools import lru_cache
from math import factorial
import sys
sys.setrecursionlimit(100000)

def padd(p, q):
    r = [Fr(0)] * max(len(p), len(q))
    for i, c in enumerate(p): r[i] += c
    for i, c in enumerate(q): r[i] += c
    return r
def psub(p, q): return padd(p, [-c for c in q])
def pmul(p, q):
    if not p or not q: return []
    r = [Fr(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        if a == 0: continue
        for j, b in enumerate(q): r[i + j] += a * b
    return r
def pscale(p, s): return [c * s for c in p]
def pint(p):  # antiderivative vanishing at 0
    return [Fr(0)] + [c / (i + 1) for i, c in enumerate(p)]
def pev(p, x):
    s = Fr(0)
    for c in reversed(p): s = s * x + c
    return s
def pcomp_affine(p, a, b):  # p(a + b*u)
    r = []
    pw = [Fr(1)]
    for c in p:
        r = padd(r, pscale(pw, c))
        pw = pmul(pw, [Fr(a), Fr(b)])
    return r

@lru_cache(maxsize=None)
def piece(q, a):
    """M_q on [a,a+1] as poly in local u, derived ONLY from M_1=1_[0,1), M_q(x)=int_{x-1}^x M_{q-1}."""
    if a < 0 or a >= q: return ()
    if q == 1: return (Fr(1),)
    prev_lo = list(piece(q - 1, a - 1)); prev_hi = list(piece(q - 1, a))
    # int_u^1 prev_lo + int_0^u prev_hi
    I_lo = pint(prev_lo) if prev_lo else []
    I_hi = pint(prev_hi) if prev_hi else []
    tot = pev(I_lo, Fr(1)) if I_lo else Fr(0)
    r = padd([tot], pscale(I_lo, -1) if I_lo else [])
    r = padd(r, I_hi)
    while r and r[-1] == 0: r.pop()
    return tuple(r)

def M(q, x):
    x = Fr(x)
    a = x.numerator // x.denominator
    p = piece(q, a)
    return pev(list(p), x - a) if p else Fr(0)

# Eulerian numbers with EXACT Lean semantics (Nat subtraction)
@lru_cache(maxsize=None)
def E(n, k):
    if n == 0: return 1 if k == 0 else 0
    m = n - 1
    if k == 0: return E(m, 0)
    kk = k - 1
    coef = max(m + 1 - kk, 0)  # Nat subtraction n+1-k in Lean's variables
    return (kk + 2) * E(m, kk + 1) + coef * E(m, kk)

def det3(A):
    return (A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1]) - A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])
            + A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]))
def S(n, c):
    return det3([[E(n+i, c+j) for j in range(3)] for i in range(3)])
