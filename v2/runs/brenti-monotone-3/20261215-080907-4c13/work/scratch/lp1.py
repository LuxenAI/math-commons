import sympy as sp, itertools, numpy as np
from scipy.optimize import linprog
exec(open('scratch/sym.py').read().split('P=sp.Poly')[0])
m=sp.symbols('m')
A=X[1:]  # a1..a6
Dm=sp.expand(D.subs(n,c+m))
def a(k): return A[k-1] if 1<=k<=6 else 0
N=12
T=sp.Matrix(N,N,lambda i,j: a(i-j+1))
def minors(k):
    S=set()
    for R in itertools.combinations(range(N),k):
        for C in itertools.combinations(range(N),k):
            p=sp.expand(T.extract(list(R),list(C)).det())
            if p!=0:
                if (-p) in S: print("sign issue")
                S.add(p)
    return S
M1=list(A); M2=sorted(minors(2),key=str); 
print(len(M2))
M3=sorted(minors(3),key=str); print(len(M3))
basis=[]
for i,j,k in itertools.combinations_with_replacement(range(6),3): basis.append(A[i]*A[j]*A[k])
for x in A:
    for p in M2: basis.append(sp.expand(x*p))
basis+=M3
basis=list(dict.fromkeys(basis))
print("basis",len(basis))
mons=[mm for mm in itertools.combinations_with_replacement(range(6),3)]
def vec(p):
    P=sp.Poly(p,*A); v=np.zeros(len(mons))
    for mon,co in P.terms():
        idx=[]
        for i,e in enumerate(mon): idx+= [i]*e
        v[mons.index(tuple(idx))]=float(co)
    return v
B=np.array([vec(b) for b in basis]).T
import pickle
pickle.dump((basis,mons),open('scratch/basis.pkl','wb'))
PD=sp.Poly(Dm,c,m)
fails=[]
for (i,j),co in sorted(PD.terms()):
    v=vec(co)
    res=linprog(np.ones(len(basis)),A_eq=B,b_eq=v,bounds=(0,None),method='highs')
    print((i,j),res.status)
    if res.status!=0: fails.append((i,j))
print("fails",fails)
