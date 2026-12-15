"""Forward S to single-byte C at any d. Separate by a lower cost on C."""
from collections import defaultdict
from math import inf

from fourth_price import join_limits
from larger import TMP, tables
from mappings import alphabet
from onset import catalog
from optimize import HEADER
from pair_l import catalogue
from prefix_join import exclude, identities, price_for_band
from round_price import passes
from third_price import entries

PAGES=(7,21,22,23)
LIMIT=112


def fronts(band,cap,direction=1):
    """Lower cost to reach a queue on S after the required dot."""
    assert direction in (1,-1)
    exact,longer,initial=catalog(dict(alphabet()),direction)
    step=price_for_band(band)
    buckets=[[] for _ in range(cap+1)]
    seen=set()
    answer={}

    def add(q,e,m,hit,t):
        need=0 if hit else 13+(0 if e==30 else 12+HEADER[13][band])
        if t+need<=cap:
            buckets[t].append((q,e,m,hit))

    for q,(_,y,e,m,hit) in initial:
        assert not hit
        add(q,e,m,False,step(0,0,e,m,y))
    for paid,bucket in enumerate(buckets):
        while bucket:
            key=bucket.pop()
            if key in seen:
                continue
            seen.add(key)
            q,e,m,hit=key
            if hit:
                answer.setdefault(q,paid)
            if q[0]<128:
                add(q[1:]+q[:1],e,m,hit,paid)
            if hit and paid+13>cap:
                continue
            if not hit:
                for w in identities(q[::direction],direction<0):
                    y=w[::direction]
                    add(q[len(y):]+y,26,4,False,paid+step(e,m,26,4,y))
            for n in range(1,min(3,len(q))+2):
                row=longer.get(q,()) if n>min(3,len(q)) else exact.get(q[:n],())
                for x,y,a,b,dot in row:
                    if a==0 or (hit and a!=30):
                        continue
                    t=paid+step(e,m,a,b,y)
                    if t>cap or len(q)+len(y)<=len(x) or not (q+y).startswith(x):
                        continue
                    r=(q+y)[len(x):]
                    add(r,a,b,hit or dot,t)
                    if dot and not hit:
                        # Any later dot can be the one to which the claim applies.
                        add(r,a,b,False,t)
    print('Prefix through',cap,'bits',len(seen),'states',len(answer),'queues',flush=True)
    return answer


def trie(queues):
    """A finite language, start 0 and accepting sink 2."""
    transitions=defaultdict(set)
    ids={b'':0}
    for q in queues:
        for i,c in enumerate(q):
            dest=2 if i==len(q)-1 else ids.setdefault(q[:i+1],len(ids)+2)
            transitions[c].add((ids[q[:i]],dest))
    return lambda c,wrap:transitions[c],len(ids)+2


def longer(pages,band,limit):
    # If C costs more than LIMIT, reserve at least LIMIT+1 in the prefix test.
    room=limit-12-HEADER[4][band]
    costs=fronts(band,room-LIMIT-1)
    groups=defaultdict(list)
    for q,paid in costs.items():
        groups[paid].append(q)
    tests=0
    for paid,queues in sorted(groups.items()):
        # Bound the size of each trie by batching, without dropping any word.
        for start in range(0,len(queues),200):
            edges,n=trie(queues[start:start+200])
            for page in PAGES:
                value=passes(pages[page],False,room-paid,None,
                             edges_for=edges,states=n,trace={})
                assert value==inf,(page,paid,value)
                tests+=1
    print('No long exit in',tests,'automaton checks',flush=True)


def short_queues(pages):
    data={}
    for page in PAGES:
        for wrap in (False,True):
            current=entries(pages[page],wrap,LIMIT,None)
            for q,value in current.items():
                data[q]=min(value,data.get(q,inf))
    print(len(data),'short-exit queues after merging',flush=True)
    return data


def verify():
    TMP.mkdir(exist_ok=True)
    path=TMP/'shortest-transitions.txt'
    tables(path)
    _,pages=catalogue(path)
    data=short_queues(pages)
    for band,total in enumerate((282,314,316)):
        limits=join_limits(data,band,total)
        exclude(limits,(107,125,127)[band],band)
        longer(pages,band,total)
        print('Full price at least',total+1,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
