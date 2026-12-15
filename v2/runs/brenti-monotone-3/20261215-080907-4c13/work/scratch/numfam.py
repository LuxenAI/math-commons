import itertools, numpy as np, sys
from scipy.optimize import linprog
def build(cc,nn,L,R,fams,W=6):
    ks=list(range(-L,R+1))
    def rowsfor(xv):
        x={k:xv[i] for i,k in enumerate(ks)}
        def r0(k):
            j=cc+k
            if j<0 or j>nn: return 0.0
            return x.get(k,None)
        rows=[r0]
        for i in range(1,4):
            prev=rows[-1]; mrow=nn+i-1
            def f(k,prev=prev,mrow=mrow):
                j=cc+k
                if j<0 or j>mrow+1: return 0.0
                a=prev(k); b=prev(k-1)
                if a is None or b is None: return None
                return (j+1)*a+(mrow+2-j)*b
            rows.append(f)
        return rows
    # list generator specs: (order, list of (rowfn index pattern)) -> evaluate function(rows)->value or None
    specs=[]
    lo,hi=-L-4,R+4
    if 'T' in fams:
        for i in range(4):
            for u in range(lo,hi):
                specs.append((1,('T',i,(u,))))
            for u in range(lo,hi):
                for p in range(1,W):
                    for q in range(1,W):
                        specs.append((2,('T2',i,u,p,q)))
            for u in range(lo,hi):
                for p1 in range(1,W):
                    for p2 in range(1,W):
                        for q1 in range(1,W):
                            for q2 in range(1,W):
                                specs.append((3,('T3',i,u,p1,p2,q1,q2)))
    if 'H' in fams:
        for i in range(3):
            for orient in (0,1):
                # rows: R_{2t+e} uses row (i if e==orient else i+1), entry index s - t
                for o in (2,3):
                    # choose o rows among first ~8 rows and o cols; positions shift-invariant: fix smallest col offset u
                    for rr in itertools.combinations(range(8),o):
                        for cs in itertools.combinations(range(8),o):
                            if cs[0]!=0: continue
                            for u in range(lo,hi):
                                specs.append((o,('H',i,orient,rr,cs,u)))
    return ks,rowsfor,specs
def evalspec(spec,rows):
    kind=spec[0]
    if kind=='T':
        _,i,(u,)=spec; return rows[i](u)
    if kind=='T2':
        _,i,u,p,q=spec; a=rows[i]
        e=[a(u),a(u+p-q),a(u-q),a(u+p)]
        if any(v is None for v in e): return None
        return e[0]*e[1]-e[2]*e[3]
    if kind=='T3':
        _,i,u,p1,p2,q1,q2=spec; a=rows[i]
        rr=[0,p1,p1+p2]; cs=[0,q1,q1+q2]
        M=[[a(u+r-s) for s in cs] for r in rr]
        if any(v is None for row in M for v in row): return None
        return np.linalg.det(np.array(M))
    if kind=='H':
        _,i,orient,rr,cs,u=spec
        M=[]
        for r in rr:
            t,e=divmod(r,2)
            fn=rows[i] if e==orient else rows[i+1]
            M.append([fn(u+s-t) for s in cs])
        if any(v is None for row in M for v in row): return None
        return np.linalg.det(np.array(M))
