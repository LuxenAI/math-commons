import sympy as sp, pickle, itertools, sys
import numpy as np
from scipy.optimize import linprog
S0,S1,D=pickle.load(open('scratch/forms.pkl','rb'))
n,c=sp.symbols('n c')
A=[sp.Symbol('a%d'%i) for i in range(6)]
def gens(N,C,use3=True,useN=True):
    G=[]
    for m in itertools.combinations_with_replacement(range(6),3):
        G.append(('mono',m, A[m[0]]*A[m[1]]*A[m[2]]))
    if useN:
     for k in range(1,5):
        K=C-3+k
        if 1<=K<=N-1:
            Nk=K*(N-K)*A[k]**2-(K+1)*(N-K+1)*A[k-1]*A[k+1]
            for i in range(6): G.append(('newton',(i,k),A[i]*Nk))
    for i in range(6):
        for j in range(i,6):
            for s in range(1,6):
                if i-s>=0 and j+s<=5:
                    t=A[i]*A[j]-A[i-s]*A[j+s]
                    for l in range(6): G.append(('t2',(l,i,j,s),A[l]*t))
    if use3:
        idx=range(-5,6)
        for r in itertools.combinations(range(8),3):
            for s in itertools.combinations(range(8),3):
                ok=True; M=[]
                for p in r:
                    row=[]
                    for q in s:
                        d=p-q
                        if 0<=d<=5: row.append(A[d])
                        else: ok=False
                    M.append(row)
                if ok:
                    G.append(('t3',(r,s),sp.Matrix(M).det()))
    return G
def tryLP(N,C,F,**kw):
    target=sp.Poly(sp.expand(F.subs({n:N,c:C})),*A)
    G=gens(N,C,**kw)
    monos=list(itertools.combinations_with_replacement(range(6),3))
    def vec(e):
        P=sp.Poly(sp.expand(e),*A); v=np.zeros(len(monos))
        for m,co in P.terms():
            mm=tuple(sorted(sum([[i]*m[i] for i in range(6)],[])))
            v[monos.index(mm)]=float(co)
        return v
    # dedupe
    cols=[];names=[]
    seen=set()
    for g in G:
        v=vec(g[2]); key=tuple(np.round(v,9))
        if key in seen or not v.any(): continue
        seen.add(key); cols.append(v); names.append(g[:2])
    Aeq=np.array(cols).T; b=vec(target.as_expr())
    sc=np.abs(b).max(); 
    res=linprog(np.zeros(len(cols)),A_eq=Aeq,b_eq=b/sc,bounds=(0,None),method='highs')
    return res.status, len(cols)
for (N,C) in [(10,3),(10,5),(20,10),(20,4),(30,15),(30,25)]:
    print(N,C,'D',tryLP(N,C,D),'S0',tryLP(N,C,S0))
