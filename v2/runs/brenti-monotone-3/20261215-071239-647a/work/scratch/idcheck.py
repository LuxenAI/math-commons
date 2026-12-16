import sys; sys.path.insert(0,'scratch')
from pw import *
from math import factorial
# (a) E(N,k) = (N+1)! M_{N+2}(k+1)
E=[[1]]
for mm in range(1,10):
    prev=E[-1]; E.append([((k+1)*prev[k] if k<mm else 0)+((mm-k+1)*prev[k-1] if k>=1 else 0) for k in range(mm+1)])
Bs={q:B(q) for q in range(1,12)}
for N in range(0,9):
    for k in range(0,N+3):
        lhs=E[N][k] if k<=N else 0
        rhs=factorial(N+1)*ev(Bs[N+2],k+1)
        assert lhs==rhs,(N,k,lhs,rhs)
print('(a) ok')
# (b) y M_q(y) = q (ell * M_{q-1})(y) as piecewise polys, q=2..10
ell={0:x}
for q in range(2,11):
    lhs=times_x(Bs[q]); rhs=convpow(ell,q-2)  # ell*M_{q-1} = ell * 1^{*(q-1)}... careful
    rhs=ell
    for _ in range(q-1): rhs=conv1(rhs)
    # rhs = ell * M_1^{*(q-1)} = ell * M_{q-1}
    keys=set(lhs)|set(rhs)
    for a in keys:
        d=sp.expand(lhs.get(a,0)-q*rhs.get(a,0))
        assert d==0,(q,a,d)
print('(b) ok')
