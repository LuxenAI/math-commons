"""The extreme direction of Q(p) = L_m(p^2) relative to the sample norm sum_{j<=d} p(j)^2.

In the coordinates y_j = p(j), j = 0..d, the form Q is assembled exactly; its
eigenvalues, the eigenvector of the smallest one and the zeros of that polynomial are
computed with 80 digits (mpmath).  Numerical evidence only.

Usage: python extreme_direction.py d [m]     (default m = d + 1)
"""
import sys
from fractions import Fraction as Fr
from math import comb
import mpmath as mp
mp.mp.dps = 80
def bernoulli(N):
    B=[Fr(1)]
    for n in range(1,N+1):
        B.append(-sum(comb(n+1,k)*B[k] for k in range(n))/(n+1))
    return B
B=bernoulli(200)
def L(m,n):
    return Fr(sum(j**n for j in range(m)))+B[n+1]/(n+1) if n else Fr(2*m-1,2)
def polymul(p,q):
    out=[Fr(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q):
            out[i+j]+=a*b
    return out
def lagrange(d):
    polys=[]
    for j in range(d+1):
        p=[Fr(1)]; den=Fr(1)
        for k in range(d+1):
            if k!=j:
                p=polymul(p,[Fr(-k),Fr(1)]); den*=(j-k)
        polys.append([c/den for c in p])
    return polys
def form(d,m):
    ell=lagrange(d)
    mom=[L(m,n) for n in range(2*d+1)]
    Q=[[sum(c*mom[n] for n,c in enumerate(polymul(ell[i],ell[j]))) for j in range(d+1)] for i in range(d+1)]
    return ell,Q
d=int(sys.argv[1]); m=int(sys.argv[2]) if len(sys.argv)>2 else d+1
ell,Q=form(d,m)
A=mp.matrix(d+1,d+1)
for i in range(d+1):
    for j in range(d+1):
        A[i,j]=mp.mpf(Q[i][j].numerator)/mp.mpf(Q[i][j].denominator)
E,V=mp.eigsy(A)
print("d",d,"m",m,"smallest eigenvalues of Q in sample coordinates:",[mp.nstr(E[i],6) for i in range(4)],"largest",mp.nstr(E[d],6))
v=[V[i,0] for i in range(d+1)]
print("min eigenvector (sample values):",[mp.nstr(x,3) for x in v])
# zeros of the minimizing polynomial
coef=[mp.mpf(0)]*(d+1)
for j in range(d+1):
    for n,c in enumerate(ell[j]):
        coef[n]+=v[j]*mp.mpf(c.numerator)/mp.mpf(c.denominator)
roots=mp.polyroots(coef[::-1],maxsteps=2000,extraprec=2000)
print("zeros:",sorted([ (mp.nstr(r.real,5),mp.nstr(r.imag,3)) for r in roots],key=lambda t: float(t[0])))
