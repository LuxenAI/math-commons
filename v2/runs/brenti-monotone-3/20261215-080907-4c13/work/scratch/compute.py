from functools import lru_cache
import sys
sys.setrecursionlimit(10000)
N=60
E=[[0]*(N+5) for _ in range(N+5)]
E[0][0]=1
for n in range(1,N+5):
    for k in range(0,N+5):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>=1 else 0)
def det3(m):
    (a,b,c),(d,e,f),(g,h,i)=m
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
def S(n,c): return det3([[E[n+i][c+j] for j in range(3)] for i in range(3)])
bad=[]
for n in range(0,N-1):
    for c in range(0,N):
        if S(n,c)>S(n+1,c): bad.append((n,c))
print("bad",bad[:20])
for n in range(0,8):
    print([S(n,c) for c in range(0,9)])
print("ratios")
from fractions import Fraction
mins={}
for n in range(0,55):
    for c in range(0,n+1):
        r=S(n+1,c)/S(n,c)
        print(n,c,round(r,3)) if n in (5,10,20,40) else None
