import sympy as sp, itertools, numpy as np, sys
from scipy.optimize import linprog
L=int(sys.argv[3]) if len(sys.argv)>3 else 4
R=int(sys.argv[4]) if len(sys.argv)>4 else 2
fams=sys.argv[5] if len(sys.argv)>5 else "TH"
cc,nn=int(sys.argv[1]),int(sys.argv[2])
ks=list(range(-L,R+1))
xs={k:sp.Symbol(f'x{k+L}') for k in ks}
V=[xs[k] for k in ks]
def X0(k):
    j=cc+k
    if j<0 or j>nn: return 0
    if k in xs: return xs[k]
    return None
rows=[X0]
def mk(prev,i):
    mrow=nn+i-1
    def f(k):
        j=cc+k
        if j<0 or j>mrow+1: return 0
        a=prev(k); b=prev(k-1)
        if a is None or b is None: return None
        return sp.expand((j+1)*a+(mrow+2-j)*b)
    return f
for i in range(1,4): rows.append(mk(rows[-1],i))
row=lambda i,k: rows[i](k)
S0=sp.Matrix(3,3,lambda i,j: row(i,j)).det()
S1=sp.Matrix(3,3,lambda i,j: row(i+1,j)).det()
Dv=sp.expand(S1-S0)
# generators: lists of (degree, poly)
gens={1:set(),2:set(),3:set()}
KR=range(-L-3,R+4)
def addminors(M,maxo=3):
    nr,nc=len(M),len(M[0])
    for o in range(1,maxo+1):
        for rr in itertools.combinations(range(nr),o):
            for cl in itertools.combinations(range(nc),o):
                ent=[[M[r][c_] for c_ in cl] for r in rr]
                if any(e is None for row_ in ent for e in row_): continue
                p=sp.expand(sp.Matrix(ent).det())
                if p==0 or p.is_number: continue
                gens[o].add(p)
if 'T' in fams:
  for i in range(4):
    # Toeplitz of row i: entry (r,s)= row(i, k0 + r - s)
    M=[[row(i,r-s) for s in range(0,12)] for r in range(-L-3,R+12)]
    addminors(M)
if 'H' in fams:
  for i in range(3):
    # Hurwitz type: rows alternate row i shifted and row i+1 shifted
    M=[]
    for sh in range(-L-3,R+8):
        M.append([row(i,sh - s) for s in range(0,12)])
        M.append([row(i+1,sh - s) for s in range(0,12)])
    addminors(M)
    M=[]
    for sh in range(-L-3,R+8):
        M.append([row(i+1,sh - s) for s in range(0,12)])
        M.append([row(i,sh - s) for s in range(0,12)])
    addminors(M)
if 'E' in fams:  # triangle minors (unproven TP) for diagnostics
    M=[[row(i,k) for k in range(-L,R+1)] for i in range(4)]
    addminors(M)
g1=list(gens[1]);g2=list(gens[2]);g3=list(gens[3])
forms=set()
for a,b,c_ in itertools.combinations_with_replacement(range(len(g1)),3): forms.add(sp.expand(g1[a]*g1[b]*g1[c_]))
for a in g1:
    for b in g2: forms.add(sp.expand(a*b))
forms|=set(g3)
forms=[f for f in forms if f!=0]
print("gens",len(g1),len(g2),len(g3),"forms",len(forms),file=sys.stderr)
mons=sorted(set(itertools.chain.from_iterable(sp.Poly(f,*V).monoms() for f in forms))|set(sp.Poly(Dv,*V).monoms()))
mi={mm:i for i,mm in enumerate(mons)}
def vec(p):
    v=np.zeros(len(mons))
    for mon,co in sp.Poly(p,*V).terms(): v[mi[mon]]=float(co)
    return v
B=np.array([vec(f) for f in forms]).T
v=vec(Dv)
sc=np.abs(B).max(axis=0); 
res=linprog(np.ones(len(forms)),A_eq=B/sc,b_eq=v,bounds=(0,None),method='highs')
print(cc,nn,"status",res.status)
if res.status==0:
    x=res.x/sc
    for i in np.argsort(-x)[:40]:
        if x[i]>1e-9: print(x[i], sp.factor(forms[i]))
