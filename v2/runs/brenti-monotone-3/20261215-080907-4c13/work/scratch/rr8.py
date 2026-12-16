import random, itertools
from fractions import Fraction
def T(f,m):  # row m -> row m+1
    h=[0]*(len(f)+1)
    for k in range(len(h)):
        a=(k+1)*f[k] if k<len(f) else 0
        b=(m+2-k)*f[k-1] if k>=1 else 0
        h[k]=a+b
    return h
def det3(M):
    (a,b,c),(d,f,g),(h,i,j)=M
    return a*(f*j-g*i)-b*(d*j-g*h)+c*(d*i-f*h)
random.seed(11)
vals=[0,1,2,3,5,7,10,30,100,1000]
bad8=0;badall=0;badgen=0
for trial in range(3000):
    n=random.randint(1,9)
    roots=[Fraction(random.choice(vals),random.choice(vals[1:])) for _ in range(n)]
    f=[Fraction(1)]
    for r in roots:
        g=[Fraction(0)]*(len(f)+1)
        for i,a in enumerate(f): g[i]+=a*r; g[i+1]+=a
        f=g
    R=[f]
    for s in range(3): R.append(T(R[-1],n+s))
    get=lambda i,k: R[i][k] if 0<=k<len(R[i]) else 0
    for c in range(0,n+1):
        for ch in itertools.product((0,1),repeat=3):
            M=[]
            for i in range(3):
                Nr=n+i; row=[]
                for j,b in enumerate(ch):
                    k=c+j
                    row.append((k+1)*get(i,k) if b==0 else (Nr+1-(k-1))*get(i,k-1))
                M.append(row)
            if det3(M)<0: bad8+=1
    # all 3x3 minors of rows 0..2 arbitrary columns
    for ks in itertools.combinations(range(n+3),3):
        if det3([[get(i,k) for k in ks] for i in range(3)])<0: badall+=1; break
print("bad8",bad8,"badall",badall)
