import itertools, sys
from fractions import Fraction
N=int(sys.argv[1]); m=int(sys.argv[2])
E=[[0]*(N+2) for _ in range(N+1)]
E[0][0]=1
for n in range(1,N+1):
    for k in range(0,n+1):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>0 else 0)
def det(M):
    # Bareiss
    M=[r[:] for r in M]; n=len(M); sign=1; prev=1
    for k in range(n-1):
        if M[k][k]==0:
            for i in range(k+1,n):
                if M[i][k]!=0:
                    M[k],M[i]=M[i],M[k]; sign=-sign; break
            else: return 0
        for i in range(k+1,n):
            for j in range(k+1,n):
                M[i][j]=(M[i][j]*M[k][k]-M[i][k]*M[k][j])//prev
        prev=M[k][k]
    return sign*M[n-1][n-1]
worst=None;cnt=0
for rows in itertools.combinations(range(N+1),m):
    for cols in itertools.combinations(range(N+1),m):
        if any(cols[i]>rows[i] for i in range(m)): continue  # zero row-> det... actually check
        d=det([[E[r][c] for c in cols] for r in rows])
        cnt+=1
        if d<0:
            print("NEG",rows,cols,d); worst=1
print("done",cnt)
