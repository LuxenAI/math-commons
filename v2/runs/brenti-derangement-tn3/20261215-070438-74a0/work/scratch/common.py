from fractions import Fraction as F
import itertools
def table(N):
    D=[[0]*(N+5) for _ in range(N+3)]
    D[0][0]=1
    for h in range(1,N+2):
        for j in range(1,N+4):
            D[h+1][j]=j*D[h][j]+(h+1-j)*D[h][j-1]+h*D[h-1][j-1]
    return D
def det(M):
    M=[[F(v) for v in r] for r in M]; n=len(M); s=F(1)
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]!=0),None)
        if p is None: return F(0)
        if p!=i: M[i],M[p]=M[p],M[i]; s=-s
        s*=M[i][i]
        for r in range(i+1,n):
            f=M[r][i]/M[i][i]
            for c in range(i,n): M[r][c]-=f*M[i][c]
    return s
