import random, numpy as np
from fractions import Fraction
def rows(f,n,steps):
    R=[f]
    for s in range(steps):
        m=n+s; g=R[-1]
        h=[0]*(len(g)+1)
        for k in range(len(h)):
            a=(k+1)*g[k] if k<len(g) else 0
            b=(m+2-k)*g[k-1] if k>=1 else 0
            h[k]=a+b
        R.append(h)
    return R
def det3(M):
    (a,b,c),(d,e,f),(g,h,i)=M
    return a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g)
def get(r,k): return r[k] if 0<=k<len(r) else 0
def check(f):
    n=len(f)-1
    R=rows(f,n,3)
    out=[]
    for c in range(0,n+3):
        S0=det3([[get(R[i],c+j) for j in range(3)] for i in range(3)])
        S1=det3([[get(R[i+1],c+j) for j in range(3)] for i in range(3)])
        out.append((c,S0,S1))
    return out
random.seed(1)
worst=None
for trial in range(20000):
    n=random.randint(1,9)
    roots=[Fraction(random.choice([1,2,3,5,7,10,30,100,1000]),random.choice([1,2,3,5,7,10,30,100,1000])) for _ in range(n)]
    f=[Fraction(1)]
    for r in roots:  # multiply by (t + r)
        g=[Fraction(0)]*(len(f)+1)
        for i,a in enumerate(f):
            g[i]+=a*r; g[i+1]+=a
        f=g
    for c,S0,S1 in check(f):
        if S1<S0:
            print("counter n",n,"c",c,"roots",roots, float(S0),float(S1)); break
    else: continue
    break
print("done")
