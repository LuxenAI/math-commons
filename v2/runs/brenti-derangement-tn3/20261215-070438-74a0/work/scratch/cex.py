from fractions import Fraction as F
import itertools
def pr(rs,lc=1):
    p=[F(lc)]
    for r in rs:
        q=[F(0)]*(len(p)+1)
        for i,a in enumerate(p): q[i]+=a*r; q[i+1]+=a
        p=q
    return p
def nxt(e,f,H): return [ (c*f[c] + ((H+1-c)*f[c-1] + H*e[c-1] if c>=1 else 0)) for c in range(len(f))]
def det3(a): return (a[0][0]*(a[1][1]*a[2][2]-a[1][2]*a[2][1])-a[0][1]*(a[1][0]*a[2][2]-a[1][2]*a[2][0])+a[0][2]*(a[1][0]*a[2][1]-a[1][1]*a[2][0]))
h=5
best=None
vals=[F(1,1000),F(1,100),F(1,10),F(1),F(10),F(100),F(1000)]
for fr in itertools.combinations(vals,3):
  for er in itertools.product(vals,repeat=2):
    if not (fr[0]<er[0]<fr[1]<er[1]<fr[2]): continue
    for sc in [1,10,100,1000,10000]:
        ft=pr(fr); et=pr(er,sc)
        N=h+6
        e=([F(0)]+et+[F(0)]*N)[:N]; f=([F(0)]+ft+[F(0)]*N)[:N]
        g=nxt(e,f,h); k=nxt(f,g,h+1)
        for j in range(1,h):
            M=det3([[f[c] for c in (j,j+1,j+2)],[g[c] for c in (j,j+1,j+2)],[k[c] for c in (j,j+1,j+2)]])
            if M<0 and (best is None or sc<best[0]): best=(sc,fr,er,j,M)
print(best)
