"""Prove d+u >= 8 for reverse R=76. PYTHONPATH=$PWD:$PWD/.deps python3 -B reverse_shrink.py"""
from collections import defaultdict, deque

from mappings import CODECS, HANZI, SHARED, alphabet, units
from pair_l import PAGES, Rule, checked_distances, reverse_seed

DOT=bytes.fromhex('a1a4')
WORDS=set(SHARED.values())


def catalogue():
    pages={e:defaultdict(set) for e in PAGES}
    shared=set()
    for c,words in alphabet():
        if c.isascii():
            continue
        data=units(c)
        for x in words:
            d=len(x)-1-int(len(x)==2 and x in (data.get(20),HANZI.get(c)))
            if c in SHARED:
                shared.add(Rule(x,SHARED[c],d))
            mask=sum(1<<e for e,w in data.items() if w==x)
            for e,y in data.items():
                if e in pages:
                    assert len(y)==1 and y[0]>=128
                    pages[e][y[0]].add((x,mask,d))
    assert all(min(y)>=128 for y in SHARED.values())
    return reverse_seed(shared),pages


def potential(rules):
    """On page 7 use a cyclic predecessor of A4 or any future source of one."""
    inf=1000
    before=[inf]*256
    before[0xa1]=0
    while True:
        prior=before.copy()
        for a,row in rules.items():
            for x,_,d in row:
                before[a]=min(before[a],d+before[x[-1]])
        if prior==before:
            break

    source=[inf]*256
    for a,row in rules.items():
        for x,_,d in row:
            if x==b'\xa4':
                assert a==0xa4
            elif 0xa4 in x:
                assert len(x)==2 and x[-1]==0xa4
                source[a]=min(source[a],d+before[x[0]])
    while True:
        prior=source.copy()
        for a,row in rules.items():
            for x,_,d in row:
                source[a]=min(source[a],d+min(source[c] for c in x))
        if prior==source:
            break
    assert (before[0xa7],before[0xd0],source[0xb0])==(inf,2,5)

    def price(q):
        value=min(source[b] for b in q)
        for i,b in enumerate(q):
            if b==0xa4:
                value=min(value,before[q[i-1]])
        return value
    return price


def exclude(page,rules,cap,*,project=False):
    # Reverse UTF-8, S and C can emit no low byte on a non-ASCII
    # scalar. Thus no first ASCII step is possible. Read the same
    # interval in physical order from the reverse terminal on C.
    if project:
        # Preserve each original cost and mask when deleting low bytes.
        # These low bytes can come from a preceding Kanji label.
        high={a:sorted({(bytes(b for b in x if b>=128),m,d) for x,m,d in row})
              for a,row in rules.items()}
        assert all(x for row in high.values() for x,_,_ in row)
        assert all(min(x[1:])>=128 for a,row in rules.items() for x,_,_ in row
                   if len(x)>1 and x[0]==a)
    else:
        high={a:[r for r in sorted(row) if min(r[0])>=128] for a,row in rules.items()}
    price=potential(high) if page==7 else lambda q:0
    roots={(x[1:],mask,d) for a,row in high.items() for x,mask,d in row
           if len(x)>1 and x[0]==a}
    assert roots=={(bytes([0xb0 if page==7 else 0xa0]),1<<26,1)}
    assert not any(len(x)==3 and x[1]==a for a,row in high.items() for x,_,_ in row)
    queue=deque(roots)
    best={(q,mask):cost for q,mask,cost in roots}
    while queue:
        q,mask,cost=queue.popleft()
        if best[q,mask]<cost:
            continue
        for i in range(0,len(q)-1,2):
            if q[i:i+2] not in WORDS:
                break
            assert q[i:i+2]!=DOT,(page,q.hex(),cost)
        for x,offered,d in high.get(q[0],()):
            common=mask&offered
            total=cost+d+int(bool(common))
            if total>cap:
                continue
            r=q[1:]+x
            key=r,common or offered
            if total<best.get(key,cap+1) and total+price(r)<=cap:
                best[key]=total
                queue.append((*key,total))
    print('Page',page,'states',len(best),flush=True)
    return len(best)


def verify():
    seed,pages=catalogue()
    eligible={}
    for page,rules in pages.items():
        costs=[]
        for a,row in rules.items():
            for x,_,d in row:
                costs.append((x[::-1],a,d))
                if len(x)==3 and x[1]==a:
                    costs.append((x[::-1][:2],a,d))
        _,pairs=checked_distances(costs)
        if pairs.get(seed,8)<8:
            eligible[page]=pairs[seed]
    assert eligible=={7:6,22:5}
    for page in eligible:
        exclude(page,pages[page],7)
    print('Reverse R=76 needs d+u >= 8')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
