import itertools, numpy as np, sys, time
from scipy.optimize import linprog
sys.path.insert(0,'scratch')
from poly import P, det3
def setup(cc,nn,L,R,size=3):
    ks=list(range(-L,R+1)); nv=len(ks)
    xs={k:P.var(i,nv) for i,k in enumerate(ks)}
    zero=P.const(0,nv)
    cache={}
    def row(i,k):
        if (i,k) in cache: return cache[(i,k)]
        j=cc+k; mrow=nn+i
        if j<0 or j>mrow: r=zero
        elif i==0: r=xs.get(k,None)
        else:
            a=row(i-1,k); b=row(i-1,k-1)
            r=None if (a is None or b is None) else a*(j+1)+b*(mrow+1-j)
        cache[(i,k)]=r; return r
    return ks,nv,row,zero
def gens_of(cc,nn,L,R,fams,W,size=3):
    ks,nv,row,zero=setup(cc,nn,L,R)
    G={1:{},2:{},3:{}}
    def add(o,p,desc):
        if p is None or p.iszero(): return
        if all(sum(e)==0 for e in p.d): return
        k=p.key()
        if k not in G[o]: G[o][k]=(p,desc)
    lo,hi=-L-W-2,R+W+2
    nrows=size+1
    if 'T' in fams:
        for i in range(nrows):
            a=lambda k,i=i: row(i,k)
            for u in range(lo,hi):
                add(1,a(u),('T1',i,u))
                for p in range(1,W):
                    for q in range(1,W):
                        e=[a(u),a(u+p-q),a(u-q),a(u+p)]
                        if any(v is None for v in e): continue
                        add(2,e[0]*e[1]-e[2]*e[3],('T2',i,u,p,q))
                if size>=3:
                  for p1,p2,q1,q2 in itertools.product(range(1,W),repeat=4):
                    rr=[0,p1,p1+p2]; cs=[0,q1,q1+q2]
                    M=[[a(u+r-s) for s in cs] for r in rr]
                    if any(v is None for rw in M for v in rw): continue
                    add(3,det3(M),('T3',i,u,p1,p2,q1,q2))
    if 'H' in fams:
        for i in range(nrows-1):
            for o in ((2,3) if size>=3 else (2,)):
                for rr in itertools.combinations(range(2*W),o):
                    for cs in itertools.combinations(range(2*W),o):
                        if cs[0]!=0: continue
                        for u in range(lo,hi):
                            M=[]
                            for r in rr:
                                t,e=divmod(r,2)
                                M.append([row(i+e,u+s-t) for s in cs])
                            if any(v is None for rw in M for v in rw): continue
                            if o==2: p=M[0][0]*M[1][1]-M[0][1]*M[1][0]
                            else: p=det3(M)
                            add(o,p,('H',i,rr,cs,u))
    if 'E' in fams:
        cols_=list(range(-L,R+1))
        for o in (1,2,3):
            for rr in itertools.combinations(range(nrows),o):
                for cs in itertools.combinations(cols_,o):
                    M=[[row(r,s) for s in cs] for r in rr]
                    if any(v is None for rw in M for v in rw): continue
                    if o==1: p=M[0][0]
                    elif o==2: p=M[0][0]*M[1][1]-M[0][1]*M[1][0]
                    else: p=det3(M)
                    add(o,p,('E',rr,cs))
    return ks,nv,row,G
def target(row,size):
    if size==3:
        S0=det3([[row(i,j) for j in range(3)] for i in range(3)])
        S1=det3([[row(i+1,j) for j in range(3)] for i in range(3)])
    else:
        S0=row(0,0)*row(1,1)-row(0,1)*row(1,0)
        S1=row(1,0)*row(2,1)-row(1,1)*row(2,0)
    return S1-S0
def run(cc,nn,L,R,fams,W,size=3,verbose=True):
    t=time.time()
    ks,nv,row,G=gens_of(cc,nn,L,R,fams,W,size)
    D=target(row,size)
    g={o:list(G[o].values()) for o in G}
    cols=[];desc=[]
    if size==3:
        g1=g[1]
        for a,b,c_ in itertools.combinations_with_replacement(range(len(g1)),3):
            cols.append(g1[a][0]*g1[b][0]*g1[c_][0]); desc.append((g1[a][1],g1[b][1],g1[c_][1]))
        for a in g1:
            for b in g[2]:
                cols.append(a[0]*b[0]); desc.append((a[1],b[1]))
        for a in g[3]: cols.append(a[0]); desc.append((a[1],))
    else:
        g1=g[1]
        for a,b in itertools.combinations_with_replacement(range(len(g1)),2):
            cols.append(g1[a][0]*g1[b][0]); desc.append((g1[a][1],g1[b][1]))
        for a in g[2]: cols.append(a[0]); desc.append((a[1],))
    mons=sorted(set().union(*[set(cl.d) for cl in cols])|set(D.d))
    mi={m:i for i,m in enumerate(mons)}
    if any(m not in mi for m in D.d): return None
    B=np.zeros((len(mons),len(cols)))
    for j,cl in enumerate(cols):
        for m,v in cl.d.items(): B[mi[m],j]=float(v)
    v=np.zeros(len(mons))
    for m,val in D.d.items(): v[mi[m]]=float(val)
    sc=np.abs(B).max(axis=0); ts=np.abs(v).max()
    if verbose: print("gens",[len(g[o]) for o in g],"B",B.shape,"build",round(time.time()-t,1),file=sys.stderr)
    res=linprog(np.ones(B.shape[1]),A_eq=B/sc,b_eq=v/ts,bounds=(0,None),method='highs')
    return res,cols,desc,sc,ts,D,mons
if __name__=="__main__":
    cc,nn,L,R,W,size=map(int,sys.argv[1:7]); fams=sys.argv[7]
    out=run(cc,nn,L,R,fams,W,size)
    res,cols,desc,sc,ts,D,mons=out
    print(cc,nn,"status",res.status,res.message[:60])
    if res.status==0:
        x=res.x/sc*ts
        nz=[i for i in np.argsort(-x) if x[i]>1e-9*ts/ sc.max()]
        print("support",len(nz))
        for i in nz[:25]: print(x[i],desc[i])
