"""Generate cert/bspline_V.json: exact Bernstein certificate that
V(t0,t1,t2) = det[M_{4+i}(t_k)] - (1/6) det[t_k M_{3+i}(t_k)/(3+i)]  >= 0  for 0<=t0<=t1<=t2.
Pure Python Fractions; no external libraries."""
import json, itertools
from fractions import Fraction as Fr
from math import comb, factorial

# ---------- univariate polys: list of Fractions, low->high ----------
def padd(p,q):
    r=[Fr(0)]*max(len(p),len(q))
    for i,c in enumerate(p): r[i]+=c
    for i,c in enumerate(q): r[i]+=c
    return r
def pmul(p,q):
    r=[Fr(0)]*(len(p)+len(q)-1)
    for i,a in enumerate(p):
        for j,b in enumerate(q): r[i+j]+=a*b
    return r
def pscale(p,s): return [c*s for c in p]

def bspline_piece(q,a):
    """M_q on [a,a+1) as poly in local u=x-a: (1/(q-1)!) sum_{j<=a} (-1)^j C(q,j) (u+a-j)^(q-1)."""
    if a<0 or a>=q: return [Fr(0)]
    res=[Fr(0)]
    for j in range(0,a+1):
        s=a-j  # (u+s)^(q-1)
        term=[Fr(comb(q-1,e)*s**(q-1-e)) for e in range(q)]
        res=padd(res,pscale(term,Fr((-1)**j*comb(q,j),factorial(q-1))))
    return res
def F_piece(i,a): return bspline_piece(4+i,a)
def G_piece(i,a):
    # t*M_{3+i}(t)/(3+i), t = u + a
    return pscale(pmul([Fr(a),Fr(1)],bspline_piece(3+i,a)),Fr(1,3+i))

# ---------- trivariate polys: dict (e0,e1,e2)->Fraction ----------
def tri_from_cols(cols):
    """cols: [p0,p1,p2] univariate in u0,u1,u2 -> product."""
    r={}
    for e0,c0 in enumerate(cols[0]):
        if c0==0: continue
        for e1,c1 in enumerate(cols[1]):
            if c1==0: continue
            for e2,c2 in enumerate(cols[2]):
                if c2==0: continue
                r[(e0,e1,e2)]=r.get((e0,e1,e2),0)+c0*c1*c2
    return r
def tadd(A,B,s=1):
    r=dict(A)
    for k,v in B.items(): r[k]=r.get(k,0)+s*v
    return {k:v for k,v in r.items() if v!=0}
PERMS=[((0,1,2),1),((1,2,0),1),((2,0,1),1),((0,2,1),-1),((2,1,0),-1),((1,0,2),-1)]
def det_entries(ent):
    """ent[i][k] univariate poly in u_k. det = sum_sigma sgn prod_k ent[sigma(k)][k]."""
    r={}
    for sig,sg in PERMS:
        r=tadd(r,tri_from_cols([ent[sig[k]][k] for k in range(3)]),sg)
    return r
def V_cell(a):
    Fm=[[F_piece(i,a[k]) for k in range(3)] for i in range(3)]
    Gm=[[G_piece(i,a[k]) for k in range(3)] for i in range(3)]
    return tadd(det_entries(Fm),det_entries(Gm),Fr(-1,6))
def tmul(A,B):
    r={}
    for k1,v1 in A.items():
        for k2,v2 in B.items():
            k=tuple(x+y for x,y in zip(k1,k2)); r[k]=r.get(k,0)+v1*v2
    return {k:v for k,v in r.items() if v!=0}
def lin(i,j):  # u_j - u_i
    ei=[0,0,0]; ej=[0,0,0]; ei[i]=1; ej[j]=1
    return {tuple(ej):Fr(1),tuple(ei):Fr(-1)}
def tdiv_exact(P,D):
    """exact division P/D by repeated leading-term elimination in lex order."""
    Q={}; R=dict(P)
    lead=lambda X: max(X)
    dl=lead(D); dc=D[dl]
    while R:
        rl=lead(R)
        if any(rl[t]<dl[t] for t in range(3)): raise ValueError('not divisible')
        k=tuple(rl[t]-dl[t] for t in range(3)); c=R[rl]/dc
        Q[k]=Q.get(k,0)+c
        R=tadd(R,tmul({k:c},D),-1)
    return Q
def degs(P): return [max((k[t] for k in P),default=0) for t in range(3)]
def bernstein_on_box(P,dg,box):
    # substitute u_t = lo_t + w_t v_t
    poly=dict(P)
    for t,(lo,hi) in enumerate(box):
        new={}
        w=hi-lo
        for mon,cf in poly.items():
            e=mon[t]
            for j in range(e+1):
                m2=list(mon); m2[t]=j; m2=tuple(m2)
                new[m2]=new.get(m2,0)+cf*comb(e,j)*lo**(e-j)*w**j
        poly=new
    b={}
    for J in itertools.product(*(range(d+1) for d in dg)):
        s=Fr(0)
        for mon,cf in poly.items():
            if all(mon[t]<=J[t] for t in range(3)):
                s+=cf*Fr(comb(J[0],mon[0])*comb(J[1],mon[1])*comb(J[2],mon[2]),
                         comb(dg[0],mon[0])*comb(dg[1],mon[1])*comb(dg[2],mon[2]))
        b[J]=s
    return b
def cover(P,dg,box,out,depth=0):
    b=bernstein_on_box(P,dg,box)
    mn=min(b.values())
    if mn>=0: out.append((box,mn)); return True
    if depth>15: return False
    t=max(range(3),key=lambda t: box[t][1]-box[t][0])
    lo,hi=box[t]; mid=(lo+hi)/2
    b1=list(box); b1[t]=(lo,mid); b2=list(box); b2[t]=(mid,hi)
    return cover(P,dg,b1,out,depth+1) and cover(P,dg,b2,out,depth+1)
fs=lambda q: f"{q.numerator}/{q.denominator}"
cells=[]
for a in itertools.combinations_with_replacement(range(6),3):
    P=V_cell(a)
    div=[]
    if a[0]==a[1]: div.append([0,1])
    if a[1]==a[2]: div.append([1,2])
    if a[0]==a[2]: div.append([0,2])
    Q=P
    for (i,j) in div: Q=tdiv_exact(Q,lin(i,j))
    if not Q:
        cells.append({"cell":list(a),"divisors":div,"zero":True,"degrees":[0,0,0],"boxes":[]}); continue
    dg=degs(Q); out=[]
    ok=cover(Q,dg,[(Fr(0),Fr(1))]*3,out)
    assert ok,a
    cells.append({"cell":list(a),"divisors":div,"zero":False,"degrees":dg,
                  "boxes":[{"box":[[fs(lo),fs(hi)] for lo,hi in bx],"min_bernstein":fs(mn)} for bx,mn in out]})
    print(a,dg,len(out),float(min(mn for _,mn in out)))
pieces={}
for q in range(3,7):
    pieces[str(q)]={str(a):[fs(c) for c in bspline_piece(q,a)] for a in range(q)}
json.dump({"description":"see PROOF.md, section 'Certificate cert/bspline_V.json'",
           "theta":"1/6","bspline_pieces_local":pieces,"cells":cells},open('cert/bspline_V.json','w'),indent=1)
print('written',len(cells))
