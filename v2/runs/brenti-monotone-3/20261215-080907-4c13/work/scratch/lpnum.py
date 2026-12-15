import itertools, numpy as np, sys, time
from scipy.optimize import linprog
sys.path.insert(0,'scratch')
from numfam import build, evalspec
cc,nn,L,R=map(int,sys.argv[1:5]); fams=sys.argv[5]
W=int(sys.argv[6]) if len(sys.argv)>6 else 5
ks,rowsfor,specs=build(cc,nn,L,R,fams,W)
specs=[s for s in specs if not (s[1][0]=='H' and s[1][2]==1)]
rng=np.random.default_rng(0)
nv=len(ks); P=3*((nv+2)*(nv+1)*nv//6)+20
pts=rng.normal(size=(P,nv))
vals={}
t=time.time()
rowsl=[rowsfor(p) for p in pts]
def target(rows):
    M0=np.array([[rows[i](j) for j in range(3)] for i in range(3)]); M1=np.array([[rows[i+1](j) for j in range(3)] for i in range(3)])
    return np.linalg.det(M1)-np.linalg.det(M0)
tv=np.array([target(r) for r in rowsl])
gens={1:[],2:[],3:[]}; seen=set()
for o,sp_ in specs:
    v0=evalspec(sp_,rowsl[0])
    if v0 is None: continue
    v=np.array([evalspec(sp_,r) for r in rowsl])
    nr=np.abs(v).max()
    if nr<1e-9: continue
    key=tuple(np.round(v/nr*1e6).astype(np.int64)[:12])
    if key in seen: continue
    seen.add(key); gens[o].append((v,sp_))
print("gens",[len(gens[o]) for o in (1,2,3)],time.time()-t,file=sys.stderr)
cols=[];desc=[]
g1=gens[1]
for a,b,c_ in itertools.combinations_with_replacement(range(len(g1)),3):
    cols.append(g1[a][0]*g1[b][0]*g1[c_][0]); desc.append(('111',g1[a][1],g1[b][1],g1[c_][1]))
for a in g1:
    for b in gens[2]:
        cols.append(a[0]*b[0]); desc.append(('12',a[1],b[1]))
for a in gens[3]: cols.append(a[0]); desc.append(('3',a[1]))
B=np.array(cols).T
sc=np.abs(B).max(axis=0); ts=np.abs(tv).max()
print("cols",B.shape,file=sys.stderr)
res=linprog(np.ones(B.shape[1]),A_eq=B/sc,b_eq=tv/ts,bounds=(0,None),method='highs')
print(cc,nn,"status",res.status)
if res.status==0:
    x=res.x/sc*ts
    nz=[i for i in np.argsort(-x) if x[i]>1e-12*ts]
    print("support",len(nz))
    for i in nz[:30]: print(x[i],desc[i])
