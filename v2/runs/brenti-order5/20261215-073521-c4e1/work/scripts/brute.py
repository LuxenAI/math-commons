import itertools, sys
N=int(sys.argv[1]); m=int(sys.argv[2])
E=[[0]*(N+2) for _ in range(N+1)]
E[0][0]=1
for n in range(1,N+1):
    for k in range(0,n+1):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>0 else 0)
def det(M):
    M=[r[:] for r in M]; s=len(M); prev=1; sign=1
    for k in range(s-1):
        if M[k][k]==0:
            for i in range(k+1,s):
                if M[i][k]!=0: M[k],M[i]=M[i],M[k]; sign=-sign; break
            else: return 0
        for i in range(k+1,s):
            for j in range(k+1,s):
                M[i][j]=(M[i][j]*M[k][k]-M[i][k]*M[k][j])//prev
        prev=M[k][k]
    return sign*M[s-1][s-1]
adm=0;inad=0;bad=0
for rows in itertools.combinations(range(N+1),m):
    for cols in itertools.combinations(range(N+1),m):
        d=det([[E[r][c] for c in cols] for r in rows])
        a=all(cols[i]<=rows[i] for i in range(m))
        if a:
            adm+=1
            if d<=0: bad+=1; print("BAD adm",rows,cols,d)
        else:
            inad+=1
            if d!=0: bad+=1; print("BAD inadm",rows,cols,d)
print("N",N,"m",m,"admissible",adm,"inadmissible",inad,"bad",bad)
