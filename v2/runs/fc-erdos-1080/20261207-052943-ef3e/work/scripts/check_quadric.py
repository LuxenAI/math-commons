# Illustration only (not load-bearing): for small primes q, build the quadric
# Q = x1x2 + x3x4 + N(z), z in F_{q^2} (N written as a^2+ab+beta b^2, irreducible),
# and check: #points=(q+1)(q^3+1), every point on q^2+1 lines, #lines=(q^3+1)(q^2+1),
# each line has q+1 points, and the point-line incidence graph has no C6.
import itertools, sys
def run(q):
    beta = next(b for b in range(q) if all((t*t+t+b)%q for t in range(q)))
    def Q(v):
        x1,x2,x3,x4,a,b=v
        return (x1*x2+x3*x4+a*a+a*b+beta*b*b)%q
    def B(u,v):
        s=[(x+y)%q for x,y in zip(u,v)]
        return (Q(s)-Q(u)-Q(v))%q
    def norm(v):
        i=next(i for i,x in enumerate(v) if x); inv=pow(v[i],q-2,q)
        return tuple((x*inv)%q for x in v)
    vecs=[v for v in itertools.product(range(q),repeat=6) if any(v) and Q(v)==0]
    pts=sorted({norm(v) for v in vecs}); idx={p:i for i,p in enumerate(pts)}
    lines=set()
    for i,p in enumerate(pts):
        for r in pts[i+1:]:
            if B(p,r)==0:
                S=frozenset(idx[norm(tuple((a*x+b*y)%q for x,y in zip(p,r)))]
                            for a in range(q) for b in range(q) if (a,b)!=(0,0))
                lines.add(S)
    lines=list(lines)
    deg=[0]*len(pts)
    for L in lines:
        assert len(L)==q+1
        for p in L: deg[p]+=1
    assert len(pts)==(q+1)*(q**3+1), len(pts)
    assert len(lines)==(q**3+1)*(q**2+1), len(lines)
    assert all(d==q*q+1 for d in deg)
    # C6 = three lines pairwise meeting in three distinct points
    lid={}
    for j,L in enumerate(lines):
        for p in L: lid.setdefault(p,[]).append(j)
    meet={}
    for j,L in enumerate(lines):
        for p in L:
            for k in lid[p]:
                if k!=j: meet[(j,k)]=p
    nb={}
    for (j,k) in meet: nb.setdefault(j,set()).add(k)
    for j in nb:
        for k in nb[j]:
            for l in nb[k]:
                if l!=j and l in nb[j]:
                    a,b,c=meet[(j,k)],meet[(k,l)],meet[(j,l)]
                    assert len({a,b,c})==1, "triangle"
    print(f"q={q}: points={len(pts)} lines={len(lines)} all degrees {q*q+1}, no C6: OK")
for q in map(int,sys.argv[1:]): run(q)
