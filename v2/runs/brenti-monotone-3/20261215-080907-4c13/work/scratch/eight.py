import itertools
N=70
E=[[0]*(N+8) for _ in range(N+8)]
E[0][0]=1
for n in range(1,N+8):
    for k in range(0,N+8):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>=1 else 0)
def e(Nr,k): return E[Nr][k] if 0<=k<=N+7 and Nr>=0 else 0
def det3(M):
    (a,b,c),(d,f,g),(h,i,j)=M
    return a*(f*j-g*i)-b*(d*j-g*h)+c*(d*i-f*h)
neg={}
for n in range(0,60):
    for c in range(0,n+1):
        for ch in itertools.product((0,1),repeat=3):
            cols=[]
            for j,b in enumerate(ch):
                k=c+j
                if b==0: cols.append(lambda Nr,k=k:(k+1)*e(Nr,k))
                else: cols.append(lambda Nr,k=k-1:(Nr+1-k)*e(Nr,k))
            d=det3([[cols[j](n+i) for j in range(3)] for i in range(3)])
            if d<0: neg.setdefault(ch,[]).append((n,c))
print({k:(len(v),v[:5]) for k,v in neg.items()})
