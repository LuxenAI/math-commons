"""Check the integer potentials and mark distances in QUEUE_PRICES.md."""
from collections import defaultdict
from heapq import heappop, heappush
from math import inf
from pathlib import Path
import re

from cuts import factors
from mappings import CODECS, units
from pair_l import TMP, catalogue, checked_distances, tables
import v10_further
import v10_qh


def prices():
    rows = Path(__file__).with_name('queue_weights.inc').read_text()
    for row in re.findall(r'\{([^{}]*)\}',rows):
        d,k,m,*weights = map(int,re.findall(r'-?\d+',row))
        assert len(weights)==128 and d>=0 and k>=0 and m>0
        yield (d,k,m),[-10000]*128+weights


def bound(q,distances):
    one,pair = distances
    if len(q)==1:
        return one[q[0]]
    return max(pair.get((q[i-1],q[i],i==0),inf) for i in range(len(q)))


def rules22():
    TMP.mkdir(exist_ok=True)
    path = TMP/'weights-transitions.txt'
    tables(path)
    _,pages = catalogue(path)
    for x,y,d in pages[22]:
        scalar = y.decode(CODECS[22])
        k = int(len(x)==2 and units(scalar).get(20)==x)
        yield x,y[0],d,k


def tails(rules):
    # Every actual suffix, including all nonempty intermediate queues.
    for level in 'LMQH':
        source = v10_further if level in 'LM' else v10_qh
        text,raw = source.example(level)
        [(_,chain)] = factors(text,raw,False)
        block,tail,residual = source.DATA[level][:3]
        n = 2+len(block)
        q = bytes.fromhex(residual)
        assert q == raw[sum(len(x) for x,_ in chain[:n]):4+2*len(block)]
        steps = []
        for c,(x,_) in zip(tail,chain[n:],strict=True):
            y = c.encode(CODECS[22])
            d,k = rules[x,y[0]]
            assert q and (q+y).startswith(x)
            steps.append((q,d,k))
            q = (q+y)[len(x):]
        assert not q
        d = k = 0
        for m,(q,dd,kk) in enumerate(reversed(steps),1):
            d += dd
            k += kk
            yield level,q,d,k,m


def best_suffix(rules,start,d_first):
    """Lexicographic shortest path, stopping at first alignment."""
    by_first = defaultdict(list)
    for (x,y),(d,_) in rules.items():
        by_first[x[0]].append((x,bytes([y]),d))
    queue = [((0,0),start)]
    price = {start:(0,0)}
    parent = {}
    while queue:
        cost,q = heappop(queue)
        if cost!=price[q]:
            continue
        if not q:
            xs,ys = [],[]
            total = 0
            while q!=start:
                q,x,y = parent[q]
                xs.append(x)
                ys.append(y)
                total += rules[x,y[0]][0]
            payload = b''.join(reversed(ys))
            assert b''.join(reversed(xs)) == start+payload
            result = total,len(ys)
            assert cost==(result if d_first else result[::-1])
            return result,payload.hex()
        for x,y,d in by_first[q[0]]:
            if not (q+y).startswith(x):
                continue
            dest = (q+y)[len(x):]
            a,b = (d,1) if d_first else (1,d)
            v = cost[0]+a,cost[1]+b
            if dest not in price or v<price[dest]:
                price[dest] = v
                parent[dest] = q,x,y
                heappush(queue,(v,dest))
    raise AssertionError('No suffix')


def verify():
    rules = {(x,y):(d,k) for x,y,d,k in rules22()}
    samples = list(tails(rules))
    assert (len(rules),len(samples))==(523,77)
    start = bytes.fromhex('f4eda1b1a7')
    assert ('L',start,5,0,15) in samples
    print(len(rules),'rules,',len(samples),'nonempty queues from four real tails')
    rows = list(prices())
    assert len(rows)==3
    for ((a,b,c),w),expected in zip(rows,(28,27,22),strict=True):
        def phi(word):
            return sum(w[i] for i in word)
        costs = [(x,y,a*d+b*k+c) for (x,y),(d,k) in rules.items()]
        reduced = [(x,y,p+w[y]-phi(x)) for x,y,p in costs]
        assert min(z for _,_,z in reduced)>=0
        base = checked_distances(costs)
        dual = checked_distances(reduced)
        gains = []
        for level,q,d,k,m in samples:
            ordinary = bound(q,base)
            potential = phi(q)
            both = potential + bound(q,dual)
            actual = a*d+b*k+c*m
            assert max(ordinary,potential,both)<=actual
            if q==start and (a,b,c)==(234,0,13):
                assert (ordinary,potential,both,actual)==(728,893,1072,1365)
            gains.append((both-max(ordinary,potential),level,q.hex(),ordinary,potential,both,actual))
        assert sum(g[0]>0 for g in gains)==expected
        print((a,b,c),'improved',sum(g[0]>0 for g in gains),'largest gain',max(gains),flush=True)

    for level,residual,fast,cheap in [
        ('L','f4eda1b1a7',(5,12),(4,62)),
        ('Q','a1a5a1e3',(3,10),(2,24)),
        ('H','a1a6a1dc',(3,12),(3,12)),
    ]:
        q = bytes.fromhex(residual)
        assert any(l==level and r==q for l,r,*_ in samples)
        for d_first,expected in [(False,fast),(True,cheap)]:
            result,path = best_suffix(rules,q,d_first)
            assert result==expected
            print(level,residual,'minimum','d then m' if d_first else 'm then d',
                  result,'(d, m)',path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
