"""Sanity checks (not part of the proof):
 (1) exact: S(n+1,c) >= (c+1)(c+2)(c+3)/6 * S(n,c) >= 0 for n<=NMAX, all c;
     the stated small cases n=0,1; and S(n,c)=0 for c>n, S(n,n)=1.
 (2) float: midpoint-rule evaluation of the integral identity
     S(n+1,c) - theta_c S(n,c) = prod_i (n+2+i)! * int_{t0<t1<t2} D_K(t) V(t) dt."""
import numpy as np
from math import comb, factorial
from fractions import Fraction as Fr
NMAX = 120
E = [[1]]
for m in range(1, NMAX + 6):
    p = E[-1]
    E.append([(k+1)*(p[k] if k < m else 0) + (m-k+1)*(p[k-1] if k >= 1 else 0) for k in range(m+1)])
e = lambda a, b: E[a][b] if 0 <= b <= a else 0
def S(n, c):
    A = [[e(n+i, c+j) for j in range(3)] for i in range(3)]
    return (A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1]) - A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])
            + A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]))
assert E[3] == [1, 11, 11, 1]
for n in range(NMAX):
    for c in range(n + 4):
        s0, s1 = S(n, c), S(n+1, c)
        assert s0 >= 0
        if c > n: assert s0 == 0
        if c == n: assert s0 == 1
        assert s1 >= s0
        if n >= 2: assert 6*s1 >= (c+1)*(c+2)*(c+3)*s0, (n, c)
print('exact checks ok up to n =', NMAX)
print('small cases:', {(n, c): (S(n, c), S(n+1, c)) for n in (0, 1) for c in range(n+2)})
def M(q, x):
    x = np.asarray(x, float); out = np.zeros_like(x)
    if q == 1: return ((x >= 0) & (x < 1)).astype(float)
    for j in range(q+1):
        out += (-1)**j*comb(q, j)*np.clip(x-j, 0, None)**(q-1)
    out /= factorial(q-1)
    out[(x < 0) | (x > q)] = 0
    return out
def det3(A):
    return (A[0][0]*(A[1][1]*A[2][2]-A[1][2]*A[2][1]) - A[0][1]*(A[1][0]*A[2][2]-A[1][2]*A[2][0])
            + A[0][2]*(A[1][0]*A[2][1]-A[1][1]*A[2][0]))
h = 0.03
g = np.arange(h/2, 6, h)
T = np.meshgrid(g, g, g, indexing='ij')
msk = (T[0] < T[1]) & (T[1] < T[2])
t = [T[k][msk] for k in range(3)]
V = det3([[M(4+i, t[k]) for k in range(3)] for i in range(3)]) \
    - det3([[t[k]*M(3+i, t[k])/(3+i) for k in range(3)] for i in range(3)])/6
print('min V on grid', V.min())
for n in (2, 3, 4, 5, 6):
    for c in range(0, n+1):
        x = [c+1+j for j in range(3)]
        DK = det3([[M(n-1, x[j]-t[k]) for k in range(3)] for j in range(3)])
        rhs = factorial(n+2)*factorial(n+3)*factorial(n+4)*np.sum(DK*V)*h**3
        lhs = S(n+1, c) - Fr((c+1)*(c+2)*(c+3), 6)*S(n, c)
        print(n, c, float(lhs), rhs, 'min DK', DK.min())
