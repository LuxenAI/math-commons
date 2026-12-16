import sys; sys.path.insert(0,'scratch')
from pw import *
import numpy as np, itertools, math
def lam(f):
    L={a:sp.lambdify(x,p) for a,p in f.items()}
    def F(v):
        a=math.floor(v)
        return L[a](v) if a in L else 0.0
    return F
def test(m,th,K=50):
    fs=[lam(B(m+1+i)) for i in range(3)]
    gs=[lam(convpow(times_x(B(1)),m+i-1)) for i in range(3)]
    grid=np.linspace(0,m+3,K)
    res={'detf':1e9,'detg':1e9,'Vth':1e9}; mx=0
    for s in itertools.combinations(grid,3):
        A=np.linalg.det(np.array([[fs[i](s[k]) for k in range(3)] for i in range(3)]))
        Bm=np.linalg.det(np.array([[gs[i](s[k]) for k in range(3)] for i in range(3)]))
        mx=max(mx,abs(A))
        res['detf']=min(res['detf'],A); res['detg']=min(res['detg'],Bm); res['Vth']=min(res['Vth'],A-th*Bm)
    return {k:v/mx for k,v in res.items()}
for m in range(1,6):
    print(m,test(m,1/6),flush=True)
