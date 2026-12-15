import sys,time
K=int(sys.argv[1]); R=int(sys.argv[2])
E=[[1]]
for n in range(1,R+1):
    p=E[-1]; row=[0]*(n+1)
    for k in range(n+1):
        row[k]=(k+1)*(p[k] if k<n else 0)+((n-k+1)*p[k-1] if k>0 else 0)
    E.append(row)
def bareiss(M):
    M=[r[:] for r in M]; n=len(M); prev=1; sign=1
    for c in range(n-1):
        if M[c][c]==0:
            p=next((r for r in range(c+1,n) if M[r][c]!=0),None)
            if p is None: return 0
            M[c],M[p]=M[p],M[c]; sign=-sign
        for i in range(c+1,n):
            for j in range(c+1,n):
                M[i][j]=(M[i][j]*M[c][c]-M[i][c]*M[c][j])//prev
        prev=M[c][c]
    return sign*M[n-1][n-1]
t=time.time()
k=K; bad=0
for r in range(k,R+1):
    d=bareiss([[(E[r-k+i][j] if j<=r-k+i else 0) for j in range(k+1)] for i in range(k+1)])
    if d<=0: bad+=1; print("bad",r,k)
print("k",k,"r<=",R,"bad",bad,"time",time.time()-t)
