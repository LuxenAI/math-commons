import sys,random; sys.path.insert(0,'scratch')
import numpy as np
from common import *
D=table(20)
h=7
print(np.roots([D[h][c] for c in range(h,0,-1)]))
print(np.roots([D[h+1][c] for c in range(h+1,0,-1)]))
def poly_from_roots(rs):
    p=[F(1)]
    for r in rs:  # multiply by (t+r)
        q=[F(0)]*(len(p)+1)
        for i,a in enumerate(p): q[i]+=a*r; q[i+1]+=a
        p=q
    return p
random.seed(1)
worst=None
for trial in range(3000):
    h=random.randint(3,9)
    # g~ has h-1 roots, f~ has h-2 roots, interlacing: r1<s1<r2<...<r_{h-1}<0  (as negatives)
    pts=sorted(random.sample(range(1,10**6),2*h-3))
    pts=[F(p,1000) for p in pts]
    # magnitudes: largest magnitude first. r's at even positions in descending order? choose
    rmag=pts[0::2]; smag=pts[1::2]
    if random.random()<0.5: pass
    gt=poly_from_roots(rmag); ft=poly_from_roots(smag)
    ft=[a*F(random.randint(1,1000),100) for a in ft]
    f=[F(0)]+ft+[F(0)]*5; g=[F(0)]+gt+[F(0)]*5
    def k(c):
        return (c*g[c] if c<len(g) else 0)+((h+2-c)*g[c-1]+(h+1)*f[c-1] if c>=1 else 0)
    for j in range(1,h):
        cols=[j,j+1,j+2]
        M=det([[f[c] for c in cols],[g[c] for c in cols],[k(c) for c in cols]])
        if M<0:
            print("NEG",h,j,float(M)); break
    else: continue
    break
print("done")
