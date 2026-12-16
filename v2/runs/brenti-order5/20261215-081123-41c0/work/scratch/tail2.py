import sys
from fractions import Fraction as Fr
from math import comb
from sympy import Matrix, Rational
def Winv_norm(k):
    W=Matrix(k+1,k+1,lambda i,j: (j+1)**i)
    Wi=W.inv()
    return max(sum(abs(Fr(int(Wi[i,j].p),int(Wi[i,j].q))) for j in range(k+1)) for i in range(k+1))
def ehat(i,j,n):
    return sum(comb(n+i+2,j-l)*Fr(l+1,j+1)**(n+i+1) for l in range(j))
def ok(n,k,c):
    for i in range(k+1):
        for j in range(k+1):
            for l in range(j):
                if not Fr(l+1,j+1)*Fr(n+i+3,n+i+3-(j-l))<1: return False
    nd=max(sum((j+1)**i*ehat(i,j,n) for j in range(k+1)) for i in range(k+1))
    return c*nd<1
for k in range(2,int(sys.argv[1])+1):
    c=Winv_norm(k); n=1
    while not ok(n,k,c): n*=2
    lo,hi=n//2,n
    while hi-lo>1:
        m=(lo+hi)//2
        if ok(m,k,c): hi=m
        else: lo=m
    print(k,"||W^-1||=%.3g"%float(c),"n0",hi,"check r <",hi+k)
