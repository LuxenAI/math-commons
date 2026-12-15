# usage: verify_cert.py N m outfile   -- checks D_m(n,k)>0 for 0<=k<=n, n+m-1<=N
import sys, time
sys.set_int_max_str_digits(0)
N=int(sys.argv[1]); m=int(sys.argv[2]); out=open(sys.argv[3],'w')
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
P=1000000007; bad=0
for n in range(0,N-m+2):
    h=0; mind=None
    for k in range(0,n+1):
        d=det([[E[n+i][k+j] for j in range(m)] for i in range(m)])
        if d<=0: bad+=1; print("BAD",m,n,k,d,flush=True)
        h=(h*1000003 + d%P)%P
        L=len(str(d)); mind=L if mind is None else min(mind,L)
    out.write(f"{m} {n} {n+1} {h} {mind}\n")
print("m",m,"N",N,"bad",bad,flush=True)
