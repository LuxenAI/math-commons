import sympy as sp, sys
from itertools import product
def rows_from(f,n,steps):
    R=[f]
    for s in range(steps):
        m=n+s; g=R[-1]; h=[]
        for k in range(len(g)+1):
            a=(k+1)*g[k] if k<len(g) else 0
            b=(m+2-k)*g[k-1] if k>=1 else 0
            h.append(sp.expand(a+b))
        R.append(h)
    return R
for n in range(1,6):
    r=sp.symbols(f'r1:{n+1}')
    t=sp.Symbol('t')
    f=sp.Poly(sp.prod([t+ri for ri in r]),t).all_coeffs()[::-1]
    R=rows_from(f,n,3)
    get=lambda i,k: R[i][k] if 0<=k<len(R[i]) else 0
    for c in range(0,n+1):
        M0=sp.Matrix(3,3,lambda i,j:get(i,c+j)); M1=sp.Matrix(3,3,lambda i,j:get(i+1,c+j))
        for name,expr in (("D",M1.det()-M0.det()),("D'",M1.det()-(c+1)*(c+2)*(c+3)*M0.det()),("S",M0.det())):
            P=sp.Poly(sp.expand(expr),*r)
            negs=[(m,co) for m,co in P.terms() if co<0]
            print(n,c,name,"nterms",len(P.terms()),"neg",len(negs),negs[:3])
