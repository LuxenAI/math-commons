"""Reachability at bounded 4Y-X score with no price coordinate."""
from collections import Counter
from heapq import heappop,heappush
from itertools import chain

from mappings import alphabet
from bound224 import mask,identities
from onset import catalog,step
from tail_prune import latin_terminal


def run(old,rev,limit=459):
    exact,longer,initial=catalog(old,rev)
    if rev<0:
        latin_terminal(exact)
    accepting={a for group in exact.values() for x,y,a,b,_ in group
               if len(x)>len(y) and (x.endswith(y) or len(x)==3 and len(y)==1 and x[1:2]==y)}
    best={}
    queue=[]
    def push(f,r,e,m,w,seen):
        if f>limit:
            return
        if not seen:
            if not e or f+12+112*(e!=30)+96>limit:
                return
        elif e not in accepting and f+(96 if rev>0 else 48)>limit:
            return
        key=(r,e,m,w,seen)
        if f<best.get(key,limit+1):
            best[key]=f
            heappush(queue,(f,key))

    for r,(x,y,a,b,hit) in initial:
        assert not hit
        push(4*step(-1,-1,a,b,y)-24-8*len(y),r,a,b,mask(x,y,a,rev),False)
    terminal=set()
    entrances=Counter()
    counts=Counter()
    while queue:
        f,key=heappop(queue)
        if f!=best[key]:
            continue
        r,e,m,w,seen=key
        counts[seen]+=1
        if r[0]<128:
            push(f,r[1:]+r[:1],e,m,w,seen)
        matched=(exact.get(r[:j],()) for j in range(1,min(3,len(r))+1))
        more=((z,z,26,4,False) for z in identities(r,rev))
        for x,y,a,b,hit in chain(longer.get(r,()),*matched,more):
            if not e and a:
                continue
            low=f+4*step(e,m,a,b,y)-24-8*len(y)
            assert low>=f
            if low>limit:
                continue
            z=r+y
            close=len(x)>=len(z)
            if close:
                if not ((hit or seen) and x.startswith(z)):
                    continue
            elif not z.startswith(x):
                continue
            new=mask(x,y,a,rev)
            score=low+24*bool(w&new)
            if score>limit:
                continue
            if close:
                terminal.add((score,a,b))
            else:
                if hit and not seen:
                    entrances[score]+=1
                push(score,z[len(x):],a,b,w&new or new,seen or hit)
    print(rev,limit,len(best),counts,sorted(entrances.items())[:8],sorted(terminal)[:8],flush=True)
    return terminal


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    old=dict(alphabet())
    for rev in (1,-1):
        assert not run(old,rev)
