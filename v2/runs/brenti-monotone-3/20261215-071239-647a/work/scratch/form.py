import sympy as sp, random
n,c=sp.symbols('n c')
a={k:sp.Symbol('a%d'%(k+3)) for k in range(-3,3)}  # a[k] = E(n, c+k)
def step(row, m):  # row: dict offset->expr of E(m, c+off); returns E(m+1, c+off)
    new={}
    for off in row:
        k=c+off
        prev=row.get(off-1,None)
        if prev is None: continue
        new[off]=sp.expand((k+1)*row[off]+(m+2-k)*prev)
    return new
r0=dict(a); r1=step(r0,n); r2=step(r1,n+1); r3=step(r2,n+2)
def det(rows):
    M=sp.Matrix([[rows[i][j] for j in range(3)] for i in range(3)])
    return sp.expand(M.det())
S0=det([r0,r1,r2]); S1=det([r1,r2,r3])
D=sp.expand(S1-S0)
import pickle
pickle.dump((S0,S1,D),open('scratch/forms.pkl','wb'))
print(len(S0.as_ordered_terms()), len(D.as_ordered_terms()))
