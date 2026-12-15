import sys; sys.path.insert(0,'scratch')
from pw import *
import numpy as np, itertools, math
def lam(f):
    L={a:sp.lambdify(x,p) for a,p in f.items()}
    def F(v):
        a=math.floor(v)
        return L[a](v) if a in L else 0.0
    return F
def test(m,p,K=60):
    fs=[lam(B(m+1+i)) for i in range(3)]
    base=times_x(B(p))
    gs=[lam(convpow(base,m+i-p)) for i in range(3)]
    grid=np.linspace(0,m+3,K)
    mn=1e9;arg=None; mx=0
    for s in itertools.combinations(grid,3):
        A=np.array([[fs[i](s[k]) for k in range(3)] for i in range(3)])
        Bm=np.array([[gs[i](s[k]) for k in range(3)] for i in range(3)])
        v=np.linalg.det(A)-np.linalg.det(Bm)/p**3
        mx=max(mx,abs(np.linalg.det(A)))
        if v<mn: mn=v;arg=s
    return mn/mx,arg
for m in range(1,7):
    for p in range(1,m+1):
        print(m,p,test(m,p),flush=True)
