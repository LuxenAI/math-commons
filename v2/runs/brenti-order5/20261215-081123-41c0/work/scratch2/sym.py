import sympy as sp, sys
k=int(sys.argv[1]); D=int(sys.argv[2])
L=sp.symbols('l0:%d'%D)
def step(p,n):
    return [sp.expand(((k_+1)*p[k_] if k_<len(p) else 0)+((n-k_+1)*p[k_-1] if k_>0 else 0)) for k_ in range(n+1)]
a=sp.Poly(sp.prod([sp.Symbol('t')+l for l in L]),sp.Symbol('t')).all_coeffs()[::-1]
rows=[a]
for i in range(1,k+1): rows.append(step(rows[-1],D+i))
for c in range(0,D+1):
    M=sp.Matrix(k+1,k+1,lambda i,j: rows[i][c+j] if c+j<len(rows[i]) else 0)
    P=sp.Poly(sp.expand(M.det()),*L)
    neg=[(m,co) for m,co in P.terms() if co<0]
    print("c",c,"terms",len(P.terms()),"neg",len(neg), neg[:3])
