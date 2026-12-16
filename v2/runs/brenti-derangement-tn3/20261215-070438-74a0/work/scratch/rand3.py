import sys,random,math; sys.path.insert(0,'scratch')
from fractions import Fraction as F
from common import det
def poly_from_roots(rs):
    p=[F(1)]
    for r in rs:
        q=[F(0)]*(len(p)+1)
        for i,a in enumerate(p): q[i]+=a*r; q[i+1]+=a
        p=q
    return p
def nxt(e,f,H):
    return [ (c*f[c] + ((H+1-c)*f[c-1] + H*e[c-1] if c>=1 else 0)) for c in range(len(f))]
seed=int(sys.argv[1]); mode=sys.argv[2]
random.seed(seed)
cnt=0;T=int(sys.argv[3])
for trial in range(T):
    h=random.randint(3,12)
    m=2*h-5
    if m<0: continue
    if mode.startswith('log'):
        pts=sorted(set(F(int(10**random.uniform(-6,6)*1000)+1,1000) for _ in range(m)))
    else:
        pts=sorted(F(random.randint(1,10**6),1000) for _ in range(m))
    if len(pts)<m: continue
    fm=pts[0::2]; em=pts[1::2]
    ft=poly_from_roots(fm); et=poly_from_roots(em)
    sc={"1":F(1),"s":F(random.randint(1,1000),1000),"b":F(random.randint(1000,10000),1000),"x":F(int(10**random.uniform(-8,8)*1000)+1,1000),"t":F(random.randint(10000,100000),1000),"u":F(random.randint(100000,1000000),1000)}[mode[-1]]
    et=[a*sc for a in et]
    N=h+6
    e=([F(0)]+et+[F(0)]*N)[:N]; f=([F(0)]+ft+[F(0)]*N)[:N]
    g=nxt(e,f,h); k=nxt(f,g,h+1)
    for j in range(1,h):
        cols=[j,j+1,j+2]
        M=det([[f[c] for c in cols],[g[c] for c in cols],[k[c] for c in cols]])
        if M<0:
            cnt+=1
            if cnt<5: print("NEG",h,j,float(M), [float(x) for x in fm],[float(x) for x in em], float(sc))
            break
print(mode,"neg count",cnt)
