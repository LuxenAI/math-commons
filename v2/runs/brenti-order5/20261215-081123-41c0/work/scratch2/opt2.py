import mpmath as mp, random, sys
mp.mp.dps=50
from math import comb
FACT={}
def f(m,x):
    if x<=0 or x>=m: return mp.mpf(0)
    s=mp.mpf(0); j=0
    while j<x:
        s+=(-1)**j*comb(m,j)*(x-j)**(m-1); j+=1
    return s/mp.factorial(m-1)
def obj(a,K,ys):
    ys=sorted(ys)
    M=mp.matrix([[f(a+i,y) for y in ys] for i in range(K)])
    d=mp.det(M)
    v=mp.mpf(1)
    for c in range(K):
        for e in range(c+1,K): v*=(ys[e]-ys[c])
    if v==0: return mp.mpf(1)
    sc=mp.mpf(1)
    for c in range(K): sc*=max(abs(f(a+i,ys[c])) for i in range(K))
    if sc==0: return mp.mpf(1)
    return d/v/sc
a=int(sys.argv[1]); K=int(sys.argv[2]); random.seed(int(sys.argv[3]))
best=(mp.mpf(10),None); L=a+K-1
for trial in range(int(sys.argv[4])):
    mode=random.random()
    ys=[]
    for c in range(K):
        r=random.random()
        if r<0.3: kn=random.randint(1,L-1); ys.append(mp.mpf(kn)+mp.mpf(random.uniform(-0.05,0.05)))
        elif r<0.5: ys.append(mp.mpf(random.uniform(a-1,L)))
        else: ys.append(mp.mpf(random.uniform(0.01,L-0.01)))
    if min(ys)<=0 or max(ys)>=L: continue
    val=obj(a,K,ys)
    step=0.05
    for it in range(120):
        i=random.randrange(K); ys2=list(ys); ys2[i]+=mp.mpf(random.gauss(0,step))
        if min(ys2)<=0 or max(ys2)>=L: continue
        v2=obj(a,K,ys2)
        if v2<val: ys,val=ys2,v2
        if it%40==39: step/=3
    if val<best[0]: best=(val,sorted(ys)); print(trial,mp.nstr(val,8),[mp.nstr(y,6) for y in sorted(ys)],flush=True)
