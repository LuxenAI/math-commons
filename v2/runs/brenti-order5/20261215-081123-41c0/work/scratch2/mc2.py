# coefficient as L_{d,c}( prod_q e_q(t)^{n_q} ), t-picture. n=(n_0..n_{k+1}), d=sum n
import sys, itertools
from fractions import Fraction as Fr
from functools import lru_cache
import sympy as sp
k=int(sys.argv[1])
def W(d,i,j,delta):
    # sum over paths, a=j+1,b=d+1-j; stay weight a then b+=1; up weight b then a+=1
    @lru_cache(None)
    def rec(steps,ups,a,b):
        if steps==0: return 1 if ups==0 else 0
        r=0
        if ups<steps: r+=a*rec(steps-1,ups,a,b+1)
        if ups>0: r+=b*rec(steps-1,ups-1,a+1,b)
        return r
    if delta<0 or delta>i or j<0 or j>d: return 0
    return rec(i,delta,j+1,d+1-j)
def det(M):
    return sp.Matrix(M).det()
def Ncounts(n):
    dist={tuple([0]*(k+1)):1}
    for q in range(k+2):
        for _ in range(n[q]):
            nd={}
            for s,v in dist.items():
                for S in itertools.combinations(range(k+1),q):
                    t=list(s)
                    for x in S: t[x]+=1
                    t=tuple(t); nd[t]=nd.get(t,0)+v
            dist=nd
    return dist
def coef(n,c):
    d=sum(n); tot=0
    for u,v in Ncounts(n).items():
        if all(c-i<=u[i]<=c+k for i in range(k+1)):
            M=[[W(d,i,u[i],c+l-u[i]) for l in range(k+1)] for i in range(k+1)]
            tot+=v*det(M)
    return tot
if __name__=="__main__":
    # vary n_0 for fixed others
    base=eval(sys.argv[2])  # tuple n_1..n_{k+1}
    for c in range(0,12):
        vals=[coef((n0,)+base,c) for n0 in range(0,7)]
        if any(vals): print(c,vals,[sp.factorint(x) if x else 0 for x in vals[:3]])
