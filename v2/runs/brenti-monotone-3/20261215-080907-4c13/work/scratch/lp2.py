import sympy as sp, itertools, numpy as np, pickle
from scipy.optimize import linprog
exec(open('scratch/sym.py').read().split('P=sp.Poly')[0])
m=sp.symbols('m')
A=X[1:]
Dm=sp.expand(D.subs(n,c+m))
basis,mons=pickle.load(open('scratch/basis.pkl','rb'))
def vec(p):
    P=sp.Poly(p,*A); v=np.zeros(len(mons))
    for mon,co in P.terms():
        idx=[]
        for i,e in enumerate(mon): idx+= [i]*e
        v[mons.index(tuple(idx))]=float(co)
    return v
B=np.array([vec(b) for b in basis]).T
# express Dm in binomial basis C(c,i)C(m,j)
PD=sp.Poly(Dm,c,m)
# convert: c^k = sum_i S(k,i) i! C(c,i)
from sympy.functions.combinatorial.numbers import stirling
coef={}
for (i,j),co in PD.terms():
    for p in range(i+1):
        for q in range(j+1):
            w=stirling(i,p)*sp.factorial(p)*stirling(j,q)*sp.factorial(q)
            if w: coef[(p,q)]=coef.get((p,q),0)+w*co
fails=[]
for key in sorted(coef):
    v=vec(sp.expand(coef[key]))
    res=linprog(np.zeros(len(basis)),A_eq=B,b_eq=v,bounds=(0,None),method='highs')
    print(key,res.status)
    if res.status!=0: fails.append(key)
print("fails",fails)
