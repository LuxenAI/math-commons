import sys, json, time
from fractions import Fraction as Fr
N=int(sys.argv[1]); out=sys.argv[2]
E=[[0]*(N+1) for _ in range(N+1)];E[0][0]=1
for n in range(1,N+1):
    for k in range(n+1): E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k else 0)
A=[[Fr(x) for x in r] for r in E]
steps=[]; t=time.time()
ge=True; dec=True
for k in range(N):
    prev=None
    for i in range(N,k,-1):
        m=A[i][k]/A[i-1][k]
        steps.append([i,k,f"{m.numerator}/{m.denominator}"])
        if m < k+1: ge=False
        if prev is not None and not (m>prev): dec=False   # going upward in i: m should increase as i decreases
        prev=m
        for j in range(k,i): A[i][j]-=m*A[i-1][j]
ok=all(A[i][j]==(1 if i==j else 0) for i in range(N+1) for j in range(N+1))
print("N",N,"identity",ok,"all m>=k+1",ge,"strictly decreasing in i",dec,"time",time.time()-t)
json.dump({"N":N,"steps":steps},open(out,"w"))
