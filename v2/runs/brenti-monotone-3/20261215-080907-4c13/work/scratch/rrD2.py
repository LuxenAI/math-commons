import random, itertools
from fractions import Fraction
exec(open('scratch/rr8.py').read().split('random.seed')[0])
random.seed(12)
vals=[0,1,2,3,5,7,10,30,100,1000]
bad=0;badD=0;minratio=None
for trial in range(4000):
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
        S0=det3([[get(i,c+j) for j in range(3)] for i in range(3)])
        S1=det3([[get(i+1,c+j) for j in range(3)] for i in range(3)])
        if S1<(c+1)*(c+2)*(c+3)*S0: bad+=1
        if S1<S0: badD+=1
        if S0>0:
            r=S1/S0
            if minratio is None or r<minratio[0]: minratio=(float(r),n,c)
print("bad ratio",bad,"badD",badD,minratio)
