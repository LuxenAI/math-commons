import sys; sys.path.insert(0,'scratch')
import pickle, sympy as sp, math, numpy as np
from fractions import Fraction as Fr
x=sp.Symbol('x',real=True)
m=int(sys.argv[1])
_,f,g=pickle.load(open(f'scratch/fg_m{m}.pkl','rb'))
def topoly(pc):
    out={}
    for a,p in pc.items():
        P=sp.Poly(p,x); out[a]=[Fr(int(sp.fraction(cf)[0]),int(sp.fraction(cf)[1])) for cf in reversed(P.all_coeffs())]
    return out
F=[topoly(p) for p in f]; G=[topoly(p) for p in g]
def ev(pc,v):
    a=math.floor(v)
    if a not in pc: return Fr(0)
    r=Fr(0)
    for cf in reversed(pc[a]): r=r*v+cf
    return r
def det3(M):
    (a,b,c),(d,e,f_),(g_,h,i)=M
    return a*(e*i-f_*h)-b*(d*i-f_*g_)+c*(d*h-e*g_)
def V(s):
    A=det3([[ev(F[i],s[k]) for k in range(3)] for i in range(3)])
    Bm=det3([[ev(G[i],s[k]) for k in range(3)] for i in range(3)])
    return A-Bm/6,A,Bm
rng=np.random.default_rng(1)
worst=(10,None)
for _ in range(100000):
    s=sorted(Fr(int(v)) / 10**6 for v in rng.integers(0,(m+3)*10**6,3))
    if s[0]==s[1] or s[1]==s[2]: continue
    v,A,Bm=V(s)
    sc=abs(A)+abs(Bm)/6
    if sc==0: continue
    r=v/sc
    if r<worst[0]: worst=(r,s)
print(float(worst[0]),[float(t) for t in worst[1]])
