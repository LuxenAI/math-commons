from itertools import combinations
from fractions import Fraction
N=9
E=[[0]*(N+1) for _ in range(N+1)];E[0][0]=1
for n in range(1,N+1):
    for k in range(n+1): E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k else 0)
def det(M):
    M=[[Fraction(x) for x in r] for r in M];n=len(M);d=Fraction(1)
    for c in range(n):
        p=next((r for r in range(c,n) if M[r][c]!=0),None)
        if p is None: return 0
        if p!=c: M[p],M[c]=M[c],M[p]; d=-d
        d*=M[c][c]
        for r in range(c+1,n):
            f=M[r][c]/M[c][c]
            for j in range(c,n): M[r][j]-=f*M[c][j]
    return d
cnt=[0,0,0]
for A in combinations(range(N+1),5):
    for B in combinations(range(N+1),5):
        v=det([[E[a][b] for b in B] for a in A])
        adm=all(B[j]<=A[j] for j in range(5))
        assert (v!=0)==adm or (adm and v==0), (A,B,v)
        if adm: cnt[0 if v>0 else (1 if v==0 else 2)]+=1
        else: assert v==0
print(cnt)
