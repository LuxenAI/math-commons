import itertools, json
from collections import deque
E=[6,4,3,2,1]; P=[2,3,5,7,11]
divs=list(itertools.product(*[range(e+1) for e in E]))
lev={}
for d in divs: lev.setdefault(sum(d),[]).append(d)
R=sum(E); Nk=[len(lev[k]) for k in range(R+1)]
class Dinic:
    def __init__(s,n): s.n=n; s.g=[[] for _ in range(n)]
    def add(s,u,v,c):
        s.g[u].append([v,c,len(s.g[v])]); s.g[v].append([u,0,len(s.g[u])-1])
    def bfs(s,src,t):
        s.lv=[-1]*s.n; s.lv[src]=0; q=deque([src])
        while q:
            u=q.popleft()
            for v,c,_ in s.g[u]:
                if c>0 and s.lv[v]<0: s.lv[v]=s.lv[u]+1; q.append(v)
        return s.lv[t]>=0
    def dfs(s,u,t,f):
        if u==t: return f
        while s.it[u]<len(s.g[u]):
            e=s.g[u][s.it[u]]; v,c,r=e
            if c>0 and s.lv[v]==s.lv[u]+1:
                d=s.dfs(v,t,min(f,c))
                if d>0:
                    e[1]-=d; s.g[v][r][1]+=d; return d
            s.it[u]+=1
        return 0
    def flow(s,src,t):
        F=0
        while s.bfs(src,t):
            s.it=[0]*s.n
            while True:
                f=s.dfs(src,t,10**18)
                if not f: break
                F+=f
        return F
out={"exponents":E,"primes":P,"rank_sizes":Nk,"levels":[]}
for k in range(R):
    A=lev[k]; B=lev[k+1]; ia={a:i for i,a in enumerate(A)}; ib={b:i for i,b in enumerate(B)}
    n=len(A)+len(B)+2; S=n-2; T=n-1; D=Dinic(n)
    for i,a in enumerate(A): D.add(S,i,Nk[k+1])
    for j,b in enumerate(B): D.add(len(A)+j,T,Nk[k])
    for i,a in enumerate(A):
        for p in range(5):
            if a[p]<E[p]:
                b=list(a); b[p]+=1; D.add(i,len(A)+ib[tuple(b)],10**9)
    F=D.flow(S,T); assert F==Nk[k]*Nk[k+1], (k,F)
    edges=[]
    for i,a in enumerate(A):
        for v,c,r in D.g[i]:
            if len(A)<=v<len(A)+len(B):
                w=D.g[v][r][1]
                if w>0: edges.append([list(a),list(B[v-len(A)]),w])
    out["levels"].append({"k":k,"edges":edges})
    print(k,F,len(edges))
json.dump(out,open("cert/regular_flows.json","w"))
