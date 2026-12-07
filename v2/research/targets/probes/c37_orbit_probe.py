# Cheap first test for C37 / FrontierMath degree-sensitivity:
# Is there a G-invariant Boolean f on n bits, deg f <= d, f(0)=0, f(e_i)=1 for all i?
# Parametrize by f-values on orbits of subsets of size <= d (Boolean), Mobius-invert to get
# coefficients c (constant on orbits), then require f(T) in {0,1} for all larger orbit reps.
# Usage: python3 c37_orbit_probe.py q d   (G = PSL(2,q) on the q+1 points of the projective line).
# Brute force over the free orbit values: fine up to ~24 free orbits; larger cases need ILP/SAT.
# Results 2026-12-07: (q,d)=(5,3) recovers a Kushilevitz-type function (sanity check);
# (q,d)=(13,5) has no PSL(2,13)-invariant solution (52 orbits, 12 free values, exhaustive).
import sys, itertools, numpy as np
from math import comb

def psl2(q):
    pts = list(range(q)) + ['inf']
    idx = {p:i for i,p in enumerate(pts)}
    inv = lambda x: pow(x, q-2, q)
    def mob(a,b,c,d):
        perm=[]
        for x in pts:
            if x=='inf': y = 'inf' if c==0 else (a*inv(c))%q
            else:
                den=(c*x+d)%q
                y = 'inf' if den==0 else ((a*x+b)*inv(den))%q
            perm.append(idx[y])
        return perm
    sq = [x for x in range(1,q) if pow(x,(q-1)//2,q)==1]
    g = next(a for a in sq if len({pow(a,k,q) for k in range(1,q)})==len(sq))
    return q+1, [mob(1,1,0,1), mob(0,q-1,1,0), mob(g,0,0,1)]

def orbits(n, gens):
    N=1<<n; parent=list(range(N))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for p in gens:
        for m in range(N):
            im=0; mm=m; i=0
            while mm:
                if mm&1: im|=1<<p[i]
                mm>>=1; i+=1
            a,b=find(m),find(im)
            if a!=b: parent[a]=b
    reps={}
    for m in range(N): reps.setdefault(find(m),[]).append(m)
    return list(reps.values())

def main(n, d, gens, chunk_bits=20):
    orbs = orbits(n, gens)
    orbs.sort(key=lambda o:(bin(o[0]).count('1'), o[0]))
    size = [bin(o[0]).count('1') for o in orbs]
    oid = {}
    for k,o in enumerate(orbs):
        for m in o: oid[m]=k
    small=[k for k in range(len(orbs)) if size[k]<=d]
    large=[k for k in range(len(orbs)) if size[k]>d]
    print(f"n={n} d={d}: {len(orbs)} orbits, {len(small)} of size<=d, {len(large)} larger")
    # N[T][O] = number of subsets of rep(T) lying in orbit O (|O|<=d)
    def counts(rep):
        cnt=np.zeros(len(orbs),dtype=np.int64)
        bits=[i for i in range(n) if rep>>i&1]
        for k in range(0, min(d,len(bits))+1):
            for sub in itertools.combinations(bits,k):
                m=0
                for b in sub: m|=1<<b
                cnt[oid[m]]+=1
        return cnt
    # c = Minv f_small via triangular solve over small orbits
    S=len(small); pos={k:i for i,k in enumerate(small)}
    Nsmall=np.array([[counts(orbs[k][0])[j] for j in small] for k in small],dtype=np.int64)  # f_small = Nsmall c
    Minv=np.round(np.linalg.inv(Nsmall.astype(float))).astype(np.int64)
    assert (Minv@Nsmall==np.eye(S,dtype=np.int64)).all()
    Nlarge=np.array([[counts(orbs[k][0])[j] for j in small] for k in large],dtype=np.int64)
    A=Nlarge@Minv  # f_large = A f_small
    fixed={}
    for k in small:
        if size[k]==0: fixed[pos[k]]=0
        if size[k]==1: fixed[pos[k]]=1
    free=[i for i in range(S) if i not in fixed]
    print("free Boolean orbit values:", len(free))
    base=np.zeros(A.shape[0],dtype=np.int64)
    for i,v in fixed.items(): base+=A[:,i]*v
    Af=A[:,free]
    F=len(free); sols=[]
    total=1<<F
    step=1<<min(chunk_bits,F)
    for start in range(0,total,step):
        xs=((np.arange(start,start+step)[:,None]>>np.arange(F))&1).astype(np.int64)
        vals=xs@Af.T+base
        ok=np.all((vals==0)|(vals==1),axis=1)
        for r in np.nonzero(ok)[0]:
            sols.append(xs[r].copy())
        if len(sols)>0: break
    print("solutions found:", len(sols))
    if sols:
        x=sols[0]; f=np.zeros(S,dtype=np.int64)
        for i,v in fixed.items(): f[i]=v
        for j,i in enumerate(free): f[i]=x[j]
        print("orbit f-values (small):", f.tolist())
    return sols

if __name__=="__main__":
    q=int(sys.argv[1]); d=int(sys.argv[2])
    n,gens=psl2(q)
    main(n,d,gens)
