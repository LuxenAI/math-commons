import sympy as sp, pickle, numpy as np, itertools
x=sp.Symbol('x',real=True)
f,g=pickle.load(open('scratch/fg.pkl','rb'))
def ev(pcs,v):
    for lo,hi,p in pcs:
        if lo<=v<hi: return float(p.subs(x,v))
    return 0.0
def mk(pcs):
    fs=[(lo,hi,sp.lambdify(x,p)) for lo,hi,p in pcs]
    def F(v):
        for lo,hi,p in fs:
            if lo<=v<hi: return p(v)
        return 0.0
    return F
F=[mk(f[i]) for i in range(3)]; G=[mk(g[i]) for i in range(3)]
def V(s):
    A=np.array([[F[i](s[k]) for k in range(3)] for i in range(3)])
    B=np.array([[G[i](s[k]) for k in range(3)] for i in range(3)])
    return np.linalg.det(A),np.linalg.det(B)
grid=np.linspace(0,4,81)
mn=1e9; mnA=1e9; mnB=1e9; arg=None
for a,b,c in itertools.combinations(grid,3):
    dA,dB=V((a,b,c))
    if dA-dB<mn: mn=dA-dB; arg=(a,b,c,dA,dB)
    mnA=min(mnA,dA); mnB=min(mnB,dB)
print(mn,arg,mnA,mnB)
