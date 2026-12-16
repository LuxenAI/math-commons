import sympy as sp, pickle, random, math, sys
import numpy as np
from scipy.optimize import minimize
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
syms=[sp.Symbol('a%d'%i) for i in range(6)]
which = sys.argv[1]
F = {'D':D,'S0':S0}[which]
cache={}
def getf(N,C):
    if (N,C) not in cache:
        e=sp.Poly(sp.expand(F.subs({n:N,c:C})),*syms)
        terms=[(np.array(m),float(co)) for m,co in e.terms()]
        cache[(N,C)]=terms
    return cache[(N,C)]
def obj(x,N,C):
    roots=np.exp(np.clip(x,-8,8))
    p=np.poly(-roots)[::-1]
    g=lambda k: p[k] if 0<=k<=N else 0.0
    vals=np.array([g(C+k) for k in range(-3,3)])
    vals=vals/vals.max()
    tot=0; ab=0
    for m,co in getf(N,C):
        v=co*np.prod(vals**m); tot+=v; ab+=abs(v)
    return tot/ab if ab>0 else 1.0
np.random.seed(0)
for N in range(2,int(sys.argv[2])):
  for C in range(0,N+1):
    best=1e9
    for t in range(10):
        x0=np.random.uniform(-3,3,N)
        res=minimize(obj,x0,args=(N,C),method='Nelder-Mead',options={'maxiter':4000})
        best=min(best,res.fun)
    print(N,C,round(best,5),flush=True)
