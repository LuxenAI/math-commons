from fractions import Fraction as Fr
N=14
E=[[0]*(N+1) for _ in range(N+1)];E[0][0]=1
for n in range(1,N+1):
    for k in range(n+1): E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k else 0)
A=[[Fr(x) for x in r] for r in E]
M={}
for k in range(N):
    for i in range(N,k,-1):
        m=A[i][k]/A[i-1][k] if A[i][k]!=0 else Fr(0)
        M[(i,k)]=m
        for j in range(k,i): A[i][j]-=m*A[i-1][j]
for k in range(5):
    print(k,[ (str(M[(i,k)]) if len(str(M[(i,k)]))<14 else "%.4f"%float(M[(i,k)])) for i in range(k+1,N+1)])
