# Direct check of degree-choosability for all connected labelled graphs on n<=5 vertices
# (n=5 restricted to isomorphism-class reps via canonical form) by exhaustive search
# over list assignments with |L(v)|=deg(v), colours introduced canonically.
import itertools, sys
from functools import lru_cache
def colourable(n,adj,L):
    order=sorted(range(n),key=lambda v:len(L[v]))
    c={}
    def go(i):
        if i==n: return True
        v=order[i]
        for x in L[v]:
            if all(c.get(u)!=x for u in adj[v]):
                c[v]=x
                if go(i+1): return True
                del c[v]
        return False
    return go(0)
def degchoosable(n,adj):
    deg=[len(adj[v]) for v in range(n)]
    L=[None]*n
    def go(i,used):  # colours 0..used-1 used so far
        if i==n: return colourable(n,adj,L)
        # choose L[i]: subset of size deg[i] of {0..used+deg[i]-1}, new colours canonical
        for k in range(0,deg[i]+1): # k old colours, deg-k new ones
            for old in itertools.combinations(range(used),k):
                L[i]=list(old)+list(range(used,used+deg[i]-k))
                if not go(i+1,used+deg[i]-k): return False
        return True
    return go(0,0)
def connected(n,adj):
    seen={0};st=[0]
    while st:
        v=st.pop()
        for u in adj[v]:
            if u not in seen: seen.add(u);st.append(u)
    return len(seen)==n
n=int(sys.argv[1])
E=list(itertools.combinations(range(n),2))
canon={}
cnt=0
for mask in range(1<<len(E)):
    edges=[E[i] for i in range(len(E)) if mask>>i&1]
    adj=[set() for _ in range(n)]
    for a,b in edges: adj[a].add(b);adj[b].add(a)
    if not connected(n,adj): continue
    key=min(tuple(sorted(tuple(sorted((p[a],p[b]))) for a,b in edges)) for p in itertools.permutations(range(n)))
    if key not in canon:
        canon[key]=not degchoosable(n,adj)
    cnt+=canon[key]
print("n=%d non-degree-choosable connected labelled graphs: %d"%(n,cnt))
