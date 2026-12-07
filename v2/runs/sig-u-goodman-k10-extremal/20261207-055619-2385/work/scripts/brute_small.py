# Brute-force cross-check of the reduction for small n: count min-mono colourings directly,
# and compare with number of graphs whose degrees all lie in {floor((n-1)/2), ceil((n-1)/2)}.
from itertools import combinations
for n in range(3,8):
    E=list(combinations(range(n),2)); idx={e:i for i,e in enumerate(E)}
    T=[(idx[(a,b)],idx[(a,c)],idx[(b,c)]) for a,b,c in combinations(range(n),3)]
    lo,hi=(n-1)//2,(n-1+1)//2
    best=None;cnt=0;cnt2=0
    for m in range(1<<len(E)):
        mono=sum(1 for x,y,z in T if ((m>>x)&1)==((m>>y)&1)==((m>>z)&1))
        if best is None or mono<best: best,cnt=mono,0
        if mono==best: cnt+=1
        deg=[0]*n
        for (a,b),i in idx.items():
            if m>>i&1: deg[a]+=1;deg[b]+=1
        if all(lo<=d<=hi for d in deg): cnt2+=1
    from math import comb
    bound=comb(n,3)-(n*((n-1)//2)*((n)//2))//2
    print(n,best,bound,cnt,cnt2)
