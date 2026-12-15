import sympy as sp
h,j=sp.symbols('h j')
# rows: e = row h-1, f = row h ; columns relative offsets
off=range(-4,5)
e={c:sp.Symbol('e%+d'%c) for c in off}
f={c:sp.Symbol('f%+d'%c) for c in off}
def nxt(prev,cur,H):
    # row H+1 from row H (cur) and H-1 (prev); column index absolute = j+c
    out={}
    for c in off:
        if c-1 in cur and c-1 in prev:
            J=j+c
            out[c]=sp.expand(J*cur[c]+(H+1-J)*cur[c-1]+H*prev[c-1])
    return out
g=nxt(e,f,h)        # row h+1
k=nxt(f,g,h+1)      # row h+2
M=sp.Matrix([[f[c] for c in (0,1,2)],[g[c] for c in (0,1,2)],[k[c] for c in (0,1,2)]])
P=sp.Poly(sp.expand(M.det()),*[e[c] for c in off],*[f[c] for c in off])
for mon,co in P.terms():
    print(mon, sp.factor(co))
