import sys; sys.path.insert(0,'scratch')
import pickle, sympy as sp, itertools
from fractions import Fraction as Fr
from math import comb
x=sp.Symbol('x',real=True)
m=int(sys.argv[1]); TH=sp.Rational(1,6)
_,f,g=pickle.load(open(f'scratch/fg_m{m}.pkl','rb'))
u=sp.symbols('u0 u1 u2',real=True)
T=m+3
def piece(pc,a,var):
    return pc[a].subs(x,a+var) if a in pc else sp.Integer(0)
def bernstein(P,vars_):
    Pp=sp.Poly(sp.expand(P),*vars_)
    if Pp.is_zero: return None,True
    degs=[Pp.degree(v) for v in vars_]
    coef={mon:Fr(int(sp.fraction(c)[0]),int(sp.fraction(c)[1])) for mon,c in Pp.terms()}
    return degs,coef
def bcoeffs(degs,coef,box):
    # box: list of (lo,hi) in [0,1] for each var; compute Bernstein coefficients of P restricted to box
    # first substitute u_k = lo + (hi-lo) v_k : do via expanding polynomial in Fractions
    # represent poly as dict
    poly=dict(coef)
    for k,(lo,hi) in enumerate(box):
        new={}
        for mon,cf in poly.items():
            e=mon[k]
            # (lo + w v)^e
            for j in range(e+1):
                mon2=list(mon); mon2[k]=j
                val=cf*comb(e,j)*lo**(e-j)*(hi-lo)**j
                new[tuple(mon2)]=new.get(tuple(mon2),0)+val
        poly=new
    b={}
    d0,d1,d2=degs
    for J in itertools.product(range(d0+1),range(d1+1),range(d2+1)):
        s=Fr(0)
        for mon,cf in poly.items():
            if all(mon[k]<=J[k] for k in range(3)):
                s+=cf*Fr(comb(J[0],mon[0])*comb(J[1],mon[1])*comb(J[2],mon[2]),comb(d0,mon[0])*comb(d1,mon[1])*comb(d2,mon[2]))
        b[J]=s
    return b
def certify(degs,coef,box,depth=0,log=None):
    b=bcoeffs(degs,coef,box)
    if min(b.values())>=0: 
        log.append((box,'ok')); return True
    if depth>12: return False
    # subdivide along widest var
    k=max(range(3),key=lambda k: box[k][1]-box[k][0])
    lo,hi=box[k]; mid=(lo+hi)/2
    b1=list(box); b1[k]=(lo,mid); b2=list(box); b2[k]=(mid,hi)
    return certify(degs,coef,b1,depth+1,log) and certify(degs,coef,b2,depth+1,log)
results={}
allok=True
for a in itertools.combinations_with_replacement(range(T),3):
    Fm=sp.Matrix(3,3,lambda i,k: piece(f[i],a[k],u[k]))
    Gm=sp.Matrix(3,3,lambda i,k: piece(g[i],a[k],u[k]))
    P=sp.expand(Fm.det()-TH*Gm.det())
    div=sp.Integer(1)
    if a[0]==a[1]: div*= (u[1]-u[0])
    if a[1]==a[2]: div*= (u[2]-u[1])
    if a[0]==a[2]: div*= (u[2]-u[0])
    Q,R=sp.div(sp.Poly(P,*u),sp.Poly(div,*u))
    assert R.is_zero, a
    Q=Q.as_expr()
    degs,coef=bernstein(Q,u)
    if degs is None:
        results[a]=('zero',); print(a,'identically zero'); continue
    log=[]
    ok=certify(degs,coef,[(Fr(0),Fr(1))]*3,0,log)
    results[a]=(ok,len(log),degs)
    print(a,ok,len(log),degs,flush=True)
    allok&=ok
print('ALL OK' if allok else 'FAIL')
