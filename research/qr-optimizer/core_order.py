"""Ordered FIFO certificate for uniqueness of the shortest marked cores."""
from core_bytes import audit, charge, decode
from core_floor import END, FIRST, MARK, Graph, boundaries, key, labels, witness


def moves(g, state, reverse, scalars):
    a,p,q = state
    # A copy consumes the front entry and appends it. Even a multibyte
    # copy gets a price of one. Positive self-loops never minimize.
    if not p and len(q)>1:
        rotated = q[-1:]+q[:-1] if reverse else q[1:]+q[:1]
        yield 1,(0,b'',rotated)
    for b,r,w in (g.previous if reverse else g.next)(a,p,q):
        if not r and not w:
            continue
        if sum(map(g.inactive,w))!=int(b==20 and bool(r)):
            continue
        step = 1 if scalars else charge((w if reverse else q)[:1])
        yield step,(b,r,w)


def distances(g, starts, limit, reverse, scalars, prefixes=None):
    costs = {}
    rows = [set() for _ in range(limit+1)]
    rows[0].update(key(0,b'',c) for c in starts)
    for price,row in enumerate(rows):
        row.difference_update(costs)
        costs.update(dict.fromkeys(row,price))
        if price==limit:
            break
        for z in row:
            for step,state in moves(g,decode(z),reverse,scalars):
                remaining = limit-price-step
                if remaining<0:
                    continue
                # Each charged step removes at most the oldest entry.
                # Entries that must survive stay at the front in order.
                # A two-byte edge can use both units on just one removal.
                # Test every possible number of removals, including zero.
                q = state[2]
                if (prefixes is not None and len(q)>remaining and
                        not any(q[k:] in prefixes for k in range(remaining+1))):
                    continue
                v = key(*state)
                if v not in costs:
                    rows[price+step].add(v)
        row.clear()
    return costs


def trace(g, z, costs, reverse, scalars):
    if not costs[z]:
        yield (z,)
        return
    for step,state in set(moves(g,decode(z),not reverse,scalars)):
        j = key(*state)
        if costs.get(j)==costs[z]-step:
            for rest in trace(g,j,costs,reverse,scalars):
                yield (z,)+rest


def words(g, chain):
    for z,y in zip(chain,chain[1:]):
        a,p,q = decode(z)
        assert len(q)==1
        choices = {(c,e,m,x) for c,e,m,x,t,r in g.choices(a,p,q)
                   if key(e if r else 0,r,t)==y}
        assert len(choices)==1
        yield choices.pop()


def shortest(g, scalars):
    initial,left,right = (7,18,19) if scalars else (14,34,37)
    opening = distances(g,'±',initial,False,scalars)
    start = key(0,b'','∥')
    assert opening[start]==initial
    approach, = trace(g,start,opening,False,scalars)
    back = distances(g,END,right,True,scalars)
    g.suffix.cache_clear()
    prefixes = {''}
    for v in back:
        q = decode(v)[2]
        prefixes.update(q[:i] for i in range(1,len(q)+1))
    front = distances(g,'‖',left,False,scalars,prefixes)
    cut, = front.keys() & back.keys()
    assert decode(cut)==(0,b'','夙')
    assert (front[cut],back[cut])==((18,19) if scalars else (34,36))
    a, = trace(g,cut,front,False,scalars)
    b, = trace(g,cut,back,True,scalars)
    bridge = a[:0:-1]+b
    assert decode(bridge[-1])==(0,b'','豈')
    counts = len(opening),len(front),len(back)
    assert counts==((1039,32529,63061) if scalars else (1627,141120,116977))
    print('Scalars' if scalars else 'Bytes','opening, forward and reverse',counts)
    print('Unique cut at 夙',front[cut],back[cut])
    tail = [('豈',26,8,b'\xe6\xaf'),('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]
    return [FIRST,*words(g,approach[::-1]),MARK,*words(g,bridge),*tail]


def verify():
    data = labels()
    boundaries(*data)
    g = Graph(*data)
    audit(g)
    path = shortest(g,True)
    assert path==shortest(g,False)
    witness(path)
    print('Both minima force the same 49 scalars and 94 bytes.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
