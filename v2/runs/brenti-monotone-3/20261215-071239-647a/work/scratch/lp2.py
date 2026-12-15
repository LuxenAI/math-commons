import sympy as sp, pickle, itertools, sys
import numpy as np
from scipy.optimize import linprog
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
A=[sp.Symbol('a%d'%i) for i in range(6)]
def rows(N,C):
    # R[i][k] = E(N+i, C+k) for k offset in -3..2, as expr in a's (None if not computable)
    R=[{k:A[k+3] for k in range(-3,3)}]
    for i in range(1,4):
        prev=R[-1]; new={}
        for k in range(-3,3):
            if k in prev and k-1 in prev:
                K=C+k; m=N+i-1
                new[k]=sp.expand((K+1)*prev[k]+(m+2-K)*prev[k-1])
        R.append(new)
    return R
def gens(N,C,maxsize=3):
    R=rows(N,C); G=[]
    cells=[(i,k) for i in range(4) for k in R[i]]
    for sz in [1,2,3]:
        for rs in itertools.combinations(range(4),sz):
            for ks in itertools.combinations(range(-3,3),sz):
                if all(k in R[i] for i in rs for k in ks):
                    G.append(((rs,ks), sp.Matrix([[R[i][k] for k in ks] for i in rs]).det()))
    return G
monos=list(itertools.combinations_with_replacement(range(6),3))
def vec(e):
    P=sp.Poly(sp.expand(e),*A); v=np.zeros(len(monos))
    for m,co in P.terms():
        mm=tuple(sorted(sum([[i]*m[i] for i in range(6)],[])))
        v[monos.index(mm)]=float(co)
    return v
def tryLP(N,C,F):
    G=gens(N,C)
    g1=[g for g in G if len(g[0][0])==1]; g2=[g for g in G if len(g[0][0])==2]; g3=[g for g in G if len(g[0][0])==3]
    cols=[];names=[]
    for x in g3: cols.append(x[1]); names.append(x[0])
    for x in g2:
        for y in g1: cols.append(x[1]*y[1]); names.append((x[0],y[0]))
    for x,y,z in itertools.combinations_with_replacement(g1,3):
        cols.append(x[1]*y[1]*z[1]); names.append((x[0],y[0],z[0]))
    V=np.array([vec(e) for e in cols]).T
    b=vec(F.subs({n:N,c:C}))
    sc=np.abs(V).max(axis=0); sc[sc==0]=1
    res=linprog(np.zeros(V.shape[1]),A_eq=V/sc,b_eq=b/np.abs(b).max(),bounds=(0,None),method='highs')
    return res.status,V.shape[1]
for (N,C) in [(10,3),(10,5),(20,10),(30,15)]:
    print(N,C,'D',tryLP(N,C,D),flush=True)
