# check which Hurwitz-type orientation gives nonneg minors on genuine Eulerian rows
import numpy as np, itertools
N=40
E=[[0]*(N+5) for _ in range(N+5)]
E[0][0]=1
for n in range(1,N+5):
    for k in range(0,N+5):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>=1 else 0)
from fractions import Fraction
def det(M):
    import sympy
    return sympy.Matrix(M).det()
def get(n,k): return E[n][k] if 0<=k<=N+4 else 0
for orient in (0,1):
    neg=0
    for n in range(0,14):
        for o in (2,3):
            for rr in itertools.combinations(range(8),o):
                for cs in itertools.combinations(range(8),o):
                  for u in range(-3,n+3):
                    M=[]
                    for r in rr:
                        t,e=divmod(r,2)
                        nr = n if e==orient else n+1
                        M.append([get(nr,u+s-t) for s in cs])
                    a=np.array(M,dtype=object)
                    if o==2: d=a[0,0]*a[1,1]-a[0,1]*a[1,0]
                    else: d=(a[0,0]*(a[1,1]*a[2,2]-a[1,2]*a[2,1])-a[0,1]*(a[1,0]*a[2,2]-a[1,2]*a[2,0])+a[0,2]*(a[1,0]*a[2,1]-a[1,1]*a[2,0]))
                    if d<0: neg+=1
    print("orient",orient,"neg",neg)
