"""Count optimal wide walks in reverse, merging suffixes with identical bit prices."""
from collections import Counter,defaultdict
from native_cover import candidate
from native_records import WIDE_COVER
from native_residue import build,potentials,table,transitions
from native_winners import TARGETS
from optimize import capacity


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    raw = transitions(list(table()),states=candidate())
    net,end,_ = build(raw,2,(1398,3310))
    reverse = [[] for _ in net]
    for i,edges in enumerate(net):
        for k,x,y,c in edges:
            reverse[k].append((i,x,y,c))
    # Lower bounds on the remaining cost to get back to the opener.
    g = potentials(reverse,0,11,27)
    assert g[end]+720==41360
    cap = 8774
    buckets = [defaultdict(Counter) for _ in range(cap-45+1)]
    buckets[0][end,0][1,0] = 1  # Precount the non-dot opener.
    completed = Counter()
    visits = 0
    for y,layer in enumerate(buckets):
        visits += len(layer)
        for (k,x),amounts in layer.items():
            if k==0:
                for (n,m),number in amounts.items():
                    completed[x+45,y+45,n,m] += number
            for i,a,b,c in reverse[k]:
                p,q = x+a,y+b
                if p+45>23648 or q+45>cap or 27*q-11*p+720+g[i]>=WIDE_COVER:
                    continue
                target = buckets[q][i,p]
                for (n,m),number in amounts.items():
                    target[n+1,m+(c[0]=='·')] += number
        layer.clear()
    assert sum(completed.values())==13293
    print('Suffix states',visits,'complete walks',sum(completed.values()))
    for (e,v),(u,y,x,n,m,num) in TARGETS.items():
        t = capacity(v-1,e)+1
        # Exact Kanji and Hanzi header options, even granting free choice
        # of their position and no aligned boundary loss.
        attained = Counter()
        for (a,b,c,d),number in completed.items():
            for overhead in (0,28+13,32+13):
                if a+overhead>=t and b+overhead<=y:
                    attained[a,b,c,d,overhead] += number
        assert attained=={(x,y,n,m,0):num}
        print(e,v,'count',num,'prices',x,y,'cells',n,'middle dots',m)


if __name__=='__main__':
    verify()
