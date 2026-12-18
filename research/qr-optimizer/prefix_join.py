"""Meet two exact searches at a positive byte lead before the dot."""
from collections import defaultdict
from itertools import chain

from direct_price import prefix_rules
from mappings import alphabet
from onset import catalog
from optimize import HEADER


def identities(q,reverse=False):
    for n in range(2,min(len(q),4)+1):
        word=q[-n:] if reverse else q[:n]
        try:
            c=word.decode('utf8')
        except UnicodeError:
            continue
        if len(c)==1:
            yield word


def price_for_band(band):
    def step(e,m,a,b,y):
        return (8*len(y) if b==4 else 13)+12*(e!=a)+HEADER[b][band]*((e,m)!=(a,b))
    return step


def front(cap,band):
    step=price_for_band(band)
    exact,longer,initial=catalog(dict(alphabet()),1)
    rows=[[] for _ in range(cap+1)]
    reached=defaultdict(dict)

    def add(q,e,m,paid):
        if paid<=cap:
            rows[paid].append((q,e,m))
    for q,(_,e_word,e,m,_) in initial:
        add(q,e,m,step(0,0,e,m,e_word))
    for paid,bucket in enumerate(rows):
        while bucket:
            q,e,m=bucket.pop()
            if (e,m) in reached[q]:
                continue
            reached[q][e,m]=paid
            if q[0]<128:
                add(q[1:]+q[:1],e,m,paid)
            if paid+8>cap:
                continue
            for w in identities(q):
                add(q[len(w):]+w,26,4,paid+step(e,m,26,4,w))
            words=chain(longer.get(q,()),*(exact.get(q[:k],())
                                          for k in range(1,min(3,len(q))+1)))
            for x,y,a,b,_ in words:
                t=paid+step(e,m,a,b,y)
                if t<=cap and len(q)+len(y)>len(x) and (q+y).startswith(x):
                    add((q+y)[len(x):],a,b,t)
    print('Forward through',cap,'bits',len(reached),'queues',
          sum(map(len,reached.values())),'states',flush=True)
    return reached


def backward(table,reached,bound,limits,band,*,affordable=None):
    """limits[q] is the largest pre-dot price for which q must be excluded."""
    step=price_for_band(band)
    exact,overlap,initial=table
    # A larger remaining allowance dominates smaller ones for the same
    # queue and right-hand label. Bucket zero has the greatest allowance.
    maximum=max(limits.values())
    rows=[[] for _ in range(maximum+1)]
    seen=set()
    checked=0
    def add(q,e,m,left):
        if left>=12*len(q):
            rows[maximum-left].append((q,e,m))
    for q,cap in limits.items():
        add(q,30,13,cap)
    for idx,bucket in enumerate(rows):
        left=maximum-idx
        while bucket:
            q,e,m=bucket.pop()
            if (q,e,m) in seen:
                continue
            seen.add((q,e,m))
            if affordable is not None and not affordable(q,e,m,left):
                continue
            for (a,b),price in reached.get(q,{}).items():
                discount=12*(e==a)+HEADER[m][band]*((a,b)==(e,m))
                assert price-discount>left,(q.hex(),e,m,left,a,b,price)
            if left+12+HEADER[m][band]<=bound:
                continue
            if q[-1]<128:
                add(q[-1:]+q[:-1],e,m,left)
            for w in identities(q,True):
                add(w+q[:-len(w)],26,4,left-step(e,m,26,4,w))
            for x,a,b,y in initial.get(q,()):
                assert step(e,m,a,b,y)>left,(q,e,m,left,x,a,b,y)
            words=chain(overlap.get(q,()),*(exact.get(q[-k:],())
                                           for k in range(1,min(3,len(q))+1)))
            for x,a,b,y in words:
                n=len(q)+len(x)-len(y)
                if n<=0:
                    continue
                checked+=1
                remain=left-step(e,m,a,b,y)
                if remain>=12*n:
                    r=(x+q)[:n]
                    assert r+y==x+q
                    add(r,a,b,remain)
    print('Reverse from',len(limits),'queues',len(seen),'states',checked,
          'steps, no join',flush=True)


def exclude(limits,bound=117,band=0):
    reached=front(bound,band)
    backward(prefix_rules(True),reached,bound,limits,band)
