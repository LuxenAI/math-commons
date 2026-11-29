"""Subset optimization independently audits the 2-adic matching and replacement claims."""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from math import comb
from random import Random

def twoexp(n):
    return (n & -n).bit_length() - 1

def optimize(rows, s):
    n=len(rows)
    @lru_cache(None)
    def recurse(mask):
        if not mask: return 0, 1
        i=rows[n-bin(mask).count("1")]
        candidates = []
        bits=mask
        while bits:
            bit=bits & -bits; bits-=bit
            j=bit.bit_length()-1
            best, ways = recurse(mask-bit)
            candidates.append((best+twoexp(i+j+s),ways))
        val=max(sc for sc, _ in candidates)
        return val, sum(ways for sc,ways in candidates if sc==val)
    return recurse((1<<n)-1)

def capacity(rows, n, s):
    largest=max(rows)+n-1+s
    bound=0
    for e in range(1,largest.bit_length()):
        m=2**e
        left=Counter(i%m for i in rows)
        right=Counter((-j-s)%m for j in range(n))
        bound+=sum((left & right).values())
    return bound

def determinant(rows):
    A=[row[:] for row in rows]
    det=F(1)
    for k in range(len(A)):
        i=next((i for i in range(k,len(A)) if A[i][k]),None)
        if i is None: return F(0)
        if i!=k:
            A[i],A[k]=A[k],A[i]
            det=-det
        v=A[k][k]
        det*=v
        for j in range(k+1,len(A)):
            u=A[j][k]/v
            for l in range(k+1,len(A)):
                A[j][l]-=u*A[k][l]
    return det

for n in range(1,13):
    for s in (1,2):
        rows = list(range(n))
        bound=capacity(rows,n,s)
        assert optimize(rows,s)==(bound,1)
    for omit in range(1,n+1):
        rows=[j for j in range(n+1) if j!=omit]
        best,_=optimize(rows,1)
        assert best<=bound

rng=Random(18189)
B=[F(1)]
for j in range(1,29):
    B.append(-sum(comb(j+1,k)*B[k] for k in range(j))/(j+1))
for d in range(13):
    M=[[B[i+j+1]/(i+j+1) for j in range(d+1)] for i in range(d+1)]
    v=determinant(M)
    for rep in range(8):
        shifted=[[z+rng.randrange(-257,258) for z in row] for row in M]
        quotient=determinant(shifted)/v
        assert quotient != 0 and quotient.numerator%2 == quotient.denominator%2 == 1
print("Subset DP: unique capacity-saturating optimum and every row replacement checked for 1<=n<=12.")
print("104 unrestricted, possibly nonsymmetric, integer perturbations preserve determinant valuation for d<=12.")
