import sys; sys.path.insert(0,'scratch')
from pw import *
import numpy as np, pickle
from math import factorial
m,f,g=pickle.load(open('scratch/fg_m3.pkl','rb'))
def vec(pc):
    items=[(a,sp.lambdify(x,p,'numpy')) for a,p in pc.items()]
    def F(v):
        out=np.zeros_like(v)
        for a,fn in items:
            msk=(v>=a)&(v<a+1)
            out[msk]=fn(v[msk])
        return out
    return F
fv=[vec(p) for p in f]; gv=[vec(p) for p in g]
def det3(M):
    return (M[0][0]*(M[1][1]*M[2][2]-M[1][2]*M[2][1])-M[0][1]*(M[1][0]*M[2][2]-M[1][2]*M[2][0])+M[0][2]*(M[1][0]*M[2][1]-M[1][1]*M[2][0]))
E=[[1]]
for mm in range(1,12):
    prev=E[-1]; E.append([((k+1)*prev[k] if k<mm else 0)+((mm-k+1)*prev[k-1] if k>=1 else 0) for k in range(mm+1)])
e=lambda a,b: E[a][b] if 0<=b<=a else 0
S=lambda n,c: det3([[e(n+i,c+j) for j in range(3)] for i in range(3)])
H=0.02
grid=np.arange(H/2,6,H)
T0,T1,T2=np.meshgrid(grid,grid,grid,indexing='ij')
msk=(T0<T1)&(T1<T2)
t=[T0[msk],T1[msk],T2[msk]]
V=det3([[fv[i](t[k]) for k in range(3)] for i in range(3)])-det3([[gv[i](t[k]) for k in range(3)] for i in range(3)])/6
print('min V',V.min())
for (n,c) in [(2,0),(3,1),(4,2),(5,0)]:
    K=vec(B(n-1)); y=[c+1+j for j in range(3)]
    D=det3([[K(y[j]-t[k]) for j in range(3)] for k in range(3)])
    rhs=factorial(n+2)*factorial(n+3)*factorial(n+4)*np.sum(V*D)*H**3
    lhs=S(n+1,c)-sp.Rational((c+1)*(c+2)*(c+3),6)*S(n,c)
    print(n,c,float(lhs),rhs, 'minD',D.min())
