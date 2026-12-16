from bsk import *
from fractions import Fraction as F
import math, random
def E(n,k):
    if k<0 or k>n: return 0
    if n==0: return 1
    return (k+1)*E(n-1,k)+(n-k+1)*E(n-1,k-1)
for N in range(0,8):
    for k in range(0,N+1):
        assert E(N,k)==math.factorial(N+1)*M_exact(N+2,k+1), (N,k)
print("Eulerian identity ok", [E(3,k) for k in range(4)])
# symmetry + integral 1
for q in range(1,12):
    p=pieces_exact(q)
    tot=sum(sum(c/(k+1) for k,c in enumerate(pc)) for pc in p)
    assert tot==1
    for x in [F(1,3),F(7,5),F(2,7)]:
        if x<q: assert M_exact(q,x)==M_exact(q,q-x) or q==1
print("norm/symmetry ok")
random.seed(1)
for _ in range(200):
    q=random.randint(1,16); x=random.uniform(-0.5,q+0.5)
    xe=F(x)
    assert abs(float(M_exact(q,xe))-float(M_float(q,x)))<1e-15, (q,x)
print("float M ok")
# Q vs K
for _ in range(200):
    m=random.randint(2,5); a=random.randint(1,6)
    pats=patterns(m,a); c=random.choice(pats)
    u=sorted([F(random.randint(1,999),1000) for _ in range(m)])
    # within groups sort
    s=[c[l]+u[l] for l in range(m)]
    # sort u within groups to keep s sorted
    s=sorted(s)
    cells=tuple(int(math.floor(x)) for x in s); uu=[x-cc for x,cc in zip(s,cells)]
    if len(set(s))<m: continue
    K=K_exact(m,a,s)
    Qv,_=Q_exact(m,a,cells,uu)
    V=F(1)
    for l in range(m):
        for l2 in range(l+1,m):
            if cells[l]==cells[l2]: V*=(uu[l2]-uu[l])
    assert K==Qv*V,(m,a,cells,uu,K,Qv*V)
    Af=Q_matrix(m,a,cells,np.array([[float(x) for x in uu]]))
    assert abs(np.linalg.det(Af)[0]-float(Qv))<=1e-9*max(1,abs(float(Qv))), (np.linalg.det(Af), float(Qv))
print("Q factorisation ok")
for m in range(2,8):
    print(m,[len(patterns(m,a)) for a in range(1,m+4)])
