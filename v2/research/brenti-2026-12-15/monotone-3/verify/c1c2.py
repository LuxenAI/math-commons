import sys; import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs import *
import sympy as sp
# sanity: Eulerian rows
print([[E(n,k) for k in range(n+1)] for n in range(5)])
# compare Lean-semantics E with the textbook recurrence (integer coefficient) and E(n,k)=0 for k>n
@lru_cache(maxsize=None)
def Et(n,k):
    if k < 0: return 0
    if n == 0: return 1 if k == 0 else 0
    return (k+1)*Et(n-1,k) + (n-k+1)*Et(n-1,k-1)
bad = [(n,k) for n in range(60) for k in range(n+6) if E(n,k)!=Et(n,k) or (k>n and E(n,k)!=0)]
print('Lean-E vs textbook mismatches:', bad[:5])
# C1: E(N,k) = (N+1)! M_{N+2}(k+1)
bad = [(N,k) for N in range(45) for k in range(N+5) if E(N,k) != factorial(N+1)*M(N+2,k+1)]
print('C1 mismatches N<45:', bad[:5])
# Irwin-Hall closed form agrees with convolution pieces
from math import comb
bad=[]
for q in range(1,16):
    for a in range(q):
        for xx in [Fr(a)+Fr(i,7) for i in range(7)]:
            ih = sum((-1)**j*comb(q,j)*(xx-j)**(q-1) for j in range(int(xx)+1))/factorial(q-1)
            if q==1: ih = Fr(1)
            if ih != M(q,xx): bad.append((q,xx))
print('Irwin-Hall vs convolution mismatches:', bad[:5])
# Curry-Schoenberg (q-1)M_q(x) = x M_{q-1}(x) + (q-x) M_{q-1}(x-1), piecewise exact, q>=3
u = sp.Symbol('u')
def spP(q,a):
    p = piece(q,a); return sp.Integer(0)+sum(sp.Rational(c.numerator,c.denominator)*u**i for i,c in enumerate(p))
bad=[]
for q in range(3,14):
    for a in range(-1,q+1):
        lhs = (q-1)*spP(q,a); rhs = (a+u)*spP(q-1,a) + (q-a-u)*spP(q-1,a-1)
        if sp.expand(lhs-rhs)!=0: bad.append((q,a))
print('Curry-Schoenberg piece mismatches:', bad)
# C2: y M_q(y) = q (l * M_{q-1})(y), l(s)=s 1_[0,1](s); exact per piece, q>=2
s = sp.Symbol('s')
bad=[]
for q in range(2,13):
    for a in range(-1,q+1):
        # (l*M_{q-1})(a+u) = int_0^u s P_{q-1,a}(u-s) ds + int_u^1 s P_{q-1,a-1}(1+u-s) ds
        conv = sp.integrate(s*spP(q-1,a).subs(u,u-s),(s,0,u)) + sp.integrate(s*spP(q-1,a-1).subs(u,1+u-s),(s,u,1))
        if sp.expand((a+u)*spP(q,a) - q*conv)!=0: bad.append((q,a))
print('C2 piece mismatches q in 2..12:', bad)
