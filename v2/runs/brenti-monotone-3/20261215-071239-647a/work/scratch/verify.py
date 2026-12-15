import sys, time
N0=int(sys.argv[1])
t0=time.time()
R=N0+4
E=[[1]]
for m in range(1,R):
    prev=E[-1]; row=[0]*(m+1)
    for k in range(m+1):
        v=0
        if k<=m-1: v+=(k+1)*prev[k]
        if k>=1: v+=(m-k+1)*prev[k-1]
        row[k]=v
    E.append(row)
def e(m,k): return E[m][k] if 0<=k<=m else 0
def S(n,c):
    a,b,cc=e(n,c),e(n,c+1),e(n,c+2)
    d,ee,f=e(n+1,c),e(n+1,c+1),e(n+1,c+2)
    g,h,i=e(n+2,c),e(n+2,c+1),e(n+2,c+2)
    return a*(ee*i-f*h)-b*(d*i-f*g)+cc*(d*h-ee*g)
prevS=[S(0,c) for c in range(0,2)]
worst=[]
for n in range(0,N0+1):
    cur=[S(n+1,c) for c in range(0,n+3)]
    for c in range(0,n+1):
        s0=prevS[c]; s1=cur[c]
        assert s0>0 and s1>s0, (n,c)
    # c=n+1: S(n,n+1)=0, S(n+1,n+1)=1
    assert prevS[n+1]==0 and cur[n+1]==1
    prevS=cur
    if n%50==0: print(n,time.time()-t0,flush=True)
print('ok',N0,time.time()-t0)
