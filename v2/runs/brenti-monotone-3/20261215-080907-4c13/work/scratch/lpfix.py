import sympy as sp, itertools, numpy as np, pickle, sys
from scipy.optimize import linprog
exec(open('scratch/sym.py').read().split('P=sp.Poly')[0])
A=X[1:]
basis,mons=pickle.load(open('scratch/basis.pkl','rb'))
def vec(p):
    P=sp.Poly(p,*A); v=np.zeros(len(mons))
    for mon,co in P.terms():
        idx=[]
        for i,e in enumerate(mon): idx+= [i]*e
        v[mons.index(tuple(idx))]=float(co)
    return v
B=np.array([vec(b) for b in basis]).T
for cc,nn in [(3,5),(10,30),(5,5),(0,0),(20,20),(3,40),(30,32)]:
    v=vec(sp.expand(D.subs({c:cc,n:nn})))
    res=linprog(np.zeros(len(basis)),A_eq=B/np.abs(v).max(),b_eq=v/np.abs(v).max(),bounds=(0,None),method='highs')
    print(cc,nn,res.status)
