import sympy as sp, sys
def test(n,m):
    r=sp.symbols('r1:%d'%(n+1))
    t=sp.Symbol('t')
    P=sp.Poly(sp.prod([t+ri for ri in r]),t)
    rows=[[P.coeff_monomial(t**k) for k in range(n+m+2)]]
    nn=n
    for s in range(m-1):
        x=rows[-1]
        y=[sp.expand((k+1)*x[k]+((nn+2-k)*x[k-1] if k>0 else 0)) for k in range(n+m+2)]
        rows.append(y); nn+=1
    res=[]
    for k in range(0,n+1):
        M=sp.Matrix(m,m,lambda i,j:rows[i][k+j])
        d=sp.Poly(sp.expand(M.det(method='berkowitz')),*r)
        neg=[c for c in d.coeffs() if c<0]
        res.append((k,len(neg),min(d.coeffs())))
    print(n,m,res,flush=True)
for n,m in [(2,2),(3,2),(4,2),(3,3),(4,3),(5,3),(4,4),(5,4)]:
    test(n,m)
