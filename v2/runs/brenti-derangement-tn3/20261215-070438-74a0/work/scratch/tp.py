import itertools, sys
from fractions import Fraction
N=int(sys.argv[1]); k=int(sys.argv[2])
D=[[0]*(N+2) for _ in range(N+1)]
D[0][0]=1
for h in range(1,N):
    for j in range(1,N+1):
        D[h+1][j]=j*D[h][j]+(h+1-j)*D[h][j-1]+h*D[h-1][j-1]
def det(M):
    M=[[Fraction(v) for v in r] for r in M]; n=len(M); s=Fraction(1)
    for i in range(n):
        p=next((r for r in range(i,n) if M[r][i]!=0),None)
        if p is None: return 0
        if p!=i: M[i],M[p]=M[p],M[i]; s=-s
        s*=M[i][i]
        for r in range(i+1,n):
            f=M[r][i]/M[i][i]
            for c in range(i,n): M[r][c]-=f*M[i][c]
    return s
bad=0
for R in itertools.combinations(range(N),k):
    for C in itertools.combinations(range(N),k):
        v=det([[D[r][c] for c in C] for r in R])
        if v<0:
            bad+=1
            if bad<10: print(R,C,v)
print("bad",bad)
