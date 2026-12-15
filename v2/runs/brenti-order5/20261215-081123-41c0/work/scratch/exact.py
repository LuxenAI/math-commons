import sys
from itertools import combinations
from multiprocessing import Pool
N=int(sys.argv[1]); ORD=int(sys.argv[2])
E=[[0]*(N+1) for _ in range(N+1)]
E[0][0]=1
for n in range(1,N+1):
    for k in range(0,n+1):
        E[n][k]=(k+1)*E[n-1][k]+((n-k+1)*E[n-1][k-1] if k>0 else 0)

def extend(rows, M, r):
    """M: dict colsubset(tuple)->minor for rows (len r). Return generator over next row."""
    pass

def work(prefix):
    # prefix: (a0,a1)
    a0,a1=prefix
    stats=[[0,0,0] for _ in range(ORD+1)]  # pos, zero, neg per order (admissible only)
    minneg=[]
    # level 1
    M1={(c,):E[a0][c] for c in range(a0+1)}
    M2={}
    for S in combinations(range(a1+1),2):
        if S[0]>a0: continue
        M2[S]=E[a0][S[0]]*E[a1][S[1]]-E[a0][S[1]]*E[a1][S[0]]
    def rec(r,M,last):
        # M: minors of order r for current rows; record stats
        for S,v in M.items():
            if v>0: stats[r][0]+=1
            elif v==0: stats[r][1]+=1
            else:
                stats[r][2]+=1; minneg.append((r,S))
        if r==ORD: return
        for a in range(last+1,N+1):
            row=E[a]
            Mn={}
            # new subsets: S' of size r+1 with S'[j] <= a_j constraints: admissible prefix S'[:r] in M keys-ish
            for S in M:  # S admissible for first r rows
                # add column c > S[-1], c<=a
                for c in range(S[-1]+1,a+1):
                    T=S+(c,)
                    if T in Mn: continue
                    s=0
                    for j in range(r+1):
                        sub=T[:j]+T[j+1:]
                        v=M.get(sub)
                        if v:
                            term=row[T[j]]*v
                            s+= term if (r+j)%2==0 else -term
                    Mn[T]=s
            rec(r+1,Mn,a)
    # order1 stats for a0, order2 for (a0,a1)
    for v in M1.values():
        stats[1][0 if v>0 else (1 if v==0 else 2)]+=1
    rec(2,M2,a1)
    return stats,minneg

if __name__=="__main__":
    pre=[(a0,a1) for a0 in range(N+1) for a1 in range(a0+1,N+1)]
    tot=[[0,0,0] for _ in range(ORD+1)]
    negs=[]
    with Pool(4) as p:
        for st,mn in p.imap_unordered(work,pre,chunksize=1):
            for r in range(ORD+1):
                for t in range(3): tot[r][t]+=st[r][t]
            negs+=mn
    # note order-1 entries counted once per a1 -> recount
    print("N",N,"ORD",ORD)
    for r in range(2,ORD+1): print("order",r,"pos/zero/neg",tot[r])
    print("negatives",negs[:10])
