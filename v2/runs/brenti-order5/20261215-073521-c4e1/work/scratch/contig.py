import sys
from sympy import factorint, Matrix
N=40
E=[[0]*(N+8) for _ in range(N+8)]
E[0][0]=1
for n in range(1,N+8):
    for k in range(0,n+1):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>0 else 0)
def D(r,n,k): return Matrix(r,r,lambda i,j:E[n+i][k+j]).det()
for r in [2,3]:
  for n in range(0,8):
    print(r,n,[ (D(r,n,k)) for k in range(0,n+1)])
for n in range(0,6):
    print('D3 fact', n, [factorint(D(3,n,k)) for k in range(0,n+1)])
