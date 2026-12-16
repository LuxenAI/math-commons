import sympy as sp, pickle, sys
import numpy as np
from scipy.optimize import minimize
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
syms=[sp.Symbol('a%d'%i) for i in range(6)]
F={'D':D,'S0':S0}[sys.argv[1]]
N=int(sys.argv[2]);C=int(sys.argv[3])
e=sp.Poly(sp.expand(F.subs({n:N,c:C})),*syms)
terms=[(np.array(m),float(co)) for m,co in e.terms()]
def obj(x):
    roots=np.exp(np.clip(x,-12,12))
    p=np.poly(-roots)[::-1]
    g=lambda k: p[k] if 0<=k<=N else 0.0
    vals=np.array([g(C+k) for k in range(-3,3)]); vals=vals/vals.max()
    tot=0; ab=0
    for m,co in terms:
        v=co*np.prod(vals**m); tot+=v; ab+=abs(v)
    return tot/ab
np.random.seed(1)
best=None
for t in range(30):
    res=minimize(obj,np.random.uniform(-3,3,N),method='Nelder-Mead',options={'maxiter':20000,'xatol':1e-9,'fatol':1e-14})
    if best is None or res.fun<best.fun: best=res
print(best.fun); print(np.round(np.sort(best.x),3))
