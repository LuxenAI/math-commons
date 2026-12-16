from fractions import Fraction as F
N=10
D=[[0]*(N+3) for _ in range(N+3)]
D[0][0]=1
for h in range(1,N+1):
    for j in range(1,N+2):
        D[h+1][j]=j*D[h][j]+(h+1-j)*D[h][j-1]+h*D[h-1][j-1]
L=[[F(D[i+1][j]) for j in range(1,N+1)] for i in range(1,N+1)]
# Neville elimination: for lower-triangular, eliminate column by column using adjacent rows
A=[r[:] for r in L]
n=len(A)
for k in range(n):
    mult=[]
    for i in range(n-1,k,-1):
        m=A[i][k]/A[i-1][k] if A[i-1][k]!=0 else None
        mult.append((i,m))
        if m is not None:
            for c in range(n): A[i][c]-=m*A[i-1][c]
    print(k, [str(m) for i,m in mult[::-1]])
