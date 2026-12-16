import sys
from fractions import Fraction as Fr
from math import comb, factorial
def Vk(k):
    v=1
    for j in range(1,k+1): v*=factorial(j)
    return v
def S(l,k): return sum((l+1)**i for i in range(k+1))
def T(j,n,k):
    return sum(Fr(l+1,j+1)**(n+1)*comb(n+k+2,j-l)*S(l,k) for l in range(j+1))
def ratio_ok(n,k):
    # each term l<j of T_j: ratio ((l+1)/(j+1))*(n+k+3)/(n+k+3-(j-l)) <1
    for j in range(k+1):
        for l in range(j):
            if not Fr(l+1,j+1)*Fr(n+k+3,n+k+3-(j-l))<1: return False
    return True
def B(n,k):
    p=Fr(1); q=1
    for j in range(k+1): p*=T(j,n,k); q*=S(j,k)
    return p-q
for k in range(2,int(sys.argv[1])+1):
    # find smallest n0 (by doubling then bisection-ish linear) with ratio_ok and B<V
    V=Vk(k); n=1
    while not (ratio_ok(n,k) and B(n,k)<V): n*=2
    lo=n//2; hi=n
    while hi-lo>1:
        mid=(lo+hi)//2
        if ratio_ok(mid,k) and B(mid,k)<V: hi=mid
        else: lo=mid
    print(k,"n0",hi,"r range to check exactly: r <",hi+k)
