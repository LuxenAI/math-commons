from sympy import Matrix, factorint
N=14
E=[[0]*(N+1) for _ in range(N+1)];E[0][0]=1
for n in range(1,N+1):
    for k in range(n+1): E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k else 0)
for k in range(1,5):
    for r in range(k,N+1):
        d=Matrix([[E[r-k+i][j] for j in range(k+1)] for i in range(k+1)]).det()
        print(k,r,d,factorint(d) if d>1 else "")
