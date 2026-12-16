import sys; sys.path.insert(0,'scratch')
from pw import *
import numpy as np, itertools, math, pickle
m=int(sys.argv[1]) if len(sys.argv)>1 else 3
f=[B(m+1+i) for i in range(3)]
g=[convpow(times_x(B(1)),m+i-1) for i in range(3)]
pickle.dump((m,f,g),open(f'scratch/fg_m{m}.pkl','wb'))
def lam(pc):
    L={a:sp.lambdify(x,p) for a,p in pc.items()}
    def F(v):
        a=math.floor(v)
        return L[a](v) if a in L else 0.0
    return F
fs=[lam(p) for p in f]; gs=[lam(p) for p in g]
def V(s):
    A=np.linalg.det(np.array([[fs[i](s[k]) for k in range(3)] for i in range(3)]))
    Bm=np.linalg.det(np.array([[gs[i](s[k]) for k in range(3)] for i in range(3)]))
    vd=(s[1]-s[0])*(s[2]-s[0])*(s[2]-s[1])
    return A-Bm/6, A, Bm, vd
rng=np.random.default_rng(0)
worst=(1e9,None)
for _ in range(200000):
    s=np.sort(rng.uniform(0,m+3,3))
    v,A,Bm,vd=V(s)
    # relative to |A|+|Bm|/6
    sc=abs(A)+abs(Bm)/6
    if sc<1e-300: continue
    r=v/sc
    if r<worst[0]: worst=(r,s,A,Bm)
print(worst)
