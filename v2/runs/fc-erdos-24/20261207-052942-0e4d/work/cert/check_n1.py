# Illustration only: exhaustive check of n=1 (all graphs on 5 labelled vertices).
import itertools
V=range(5); E=list(itertools.combinations(V,2))
cycles=set()
for p in itertools.permutations(V):
    if p[0]!=0: continue
    c=frozenset(frozenset((p[i],p[(i+1)%5])) for i in range(5)); cycles.add(c)
best=0
for m in range(1<<10):
    es={frozenset(E[i]) for i in range(10) if m>>i&1}
    if any(all(frozenset(x) in es for x in itertools.combinations(t,2)) for t in itertools.combinations(V,3)): continue
    best=max(best,sum(1 for c in cycles if c<=es))
print("distinct 5-cycles in K5:",len(cycles),"max C5 count over triangle-free graphs on 5 vertices:",best)
