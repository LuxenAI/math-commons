import sys, time
from fractions import Fraction as Fr
N=int(sys.argv[1])
E=[[0]*(N+1) for _ in range(N+1)];E[0][0]=1
for n in range(1,N+1):
    for k in range(n+1): E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k else 0)
A=[[Fr(x) for x in r] for r in E]
mults=[]; minm=None; t=time.time()
for k in range(N):
    for i in range(N,k,-1):
        if A[i][k]==0: m=Fr(0)
        else:
            assert A[i-1][k]!=0,(i,k)
            m=A[i][k]/A[i-1][k]
        mults.append((k,i,m))
        if m!=0:
            for j in range(k,i):
                A[i][j]-=m*A[i-1][j]
        if minm is None or m<minm: minm=m; arg=(k,i)
ok=all(A[i][j]==(1 if i==j else 0) for i in range(N+1) for j in range(N+1))
print(N,"identity",ok,"min multiplier",float(minm),arg,"neg",sum(1 for _,_,m in mults if m<0),"time",time.time()-t)
