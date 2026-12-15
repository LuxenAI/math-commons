import sys, time
N=int(sys.argv[1])
E=[[0]*(N+2) for _ in range(N+1)]
E[0][0]=1
for n in range(1,N+1):
    for k in range(0,n+1):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>0 else 0)
def det(M):
    M=[r[:] for r in M]; n=len(M); prev=1; sign=1
    for k in range(n-1):
        if M[k][k]==0:
            for i in range(k+1,n):
                if M[i][k]!=0: M[k],M[i]=M[i],M[k]; sign=-sign; break
            else: return 0
        for i in range(k+1,n):
            for j in range(k+1,n):
                M[i][j]=(M[i][j]*M[k][k]-M[i][k]*M[k][j])//prev
        prev=M[k][k]
    return sign*M[n-1][n-1]
t=time.time(); bad=0; cnt=0; P=10**9+7
out=open(sys.argv[2],'w') if len(sys.argv)>2 else None
for m in range(1,6):
    for n in range(0,N-m+2):
        for k in range(0,n+1):
            d=det([[E[n+i][k+j] for j in range(m)] for i in range(m)])
            cnt+=1
            if d<=0: bad+=1; print("BAD",m,n,k,d)
            if out: out.write(f"{m} {n} {k} {d%P} {len(str(d))}\n")
print("N",N,"count",cnt,"bad",bad,"time",time.time()-t)
