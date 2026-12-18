"""Exclude short non-singleton exits and crossings. See LAST_GROUP.md."""
from collections import defaultdict
from math import inf

from mappings import alphabet, units, HANZI, SHARED
from pair_l import PAGES, Rule, checked_distances, predecessors, reverse_seed


def verify():
    moves={e:defaultdict(set) for e in (20,26,28,29)}
    roots={e:set() for e in moves}
    shared=set()
    single=defaultdict(set)
    for c,words in alphabet():
        if c.isascii():
            continue
        data=units(c)
        for x in words:
            assert len(x)<=3
            d=len(x)-1-int(len(x)==2 and x in (data.get(20),HANZI.get(c)))
            if c in SHARED:
                shared.add(Rule(x,SHARED[c],d))
            for e,y in data.items():
                if e in PAGES:
                    assert len(y)==1 and y[0]>=128
                    single[e].add(Rule(x,y,d))
                    continue
                moves[e][y[0]].add((x,y))
                if len(x)<=len(y):
                    continue
                assert d==2
                if len(x)==len(y)+2:
                    assert e==20 and len(y)==1
                    if x.endswith(y):
                        assert x[:2]==bytes.fromhex('efbd')
                    if x[1:2]==y:
                        roots[e].add(x[2:])
                if x.startswith(y):
                    roots[e].add(x[len(y):])

    rev=reverse_seed(shared)
    fees=predecessors(shared)
    assert roots=={20:{b'\xaf',b'\xbd'},26:set(),28:set(),29:{b'\x82'}}
    # If the terminal segment itself uses Kanji, only the aligned
    # lead AF can result and no Kanji word begins there.
    assert {x[len(y):] for row in moves[20].values() for x,y in row
            if len(y)==2 and len(x)>2 and x.startswith(y)}=={bytes([0xaf])}
    assert all(len(y)==1 for _,y in moves[20][0xaf])
    for page,start in roots.items():
        seen=set(start)
        todo=list(start)
        while todo:
            q=todo.pop()
            assert q[0]>=128 and b'\xa1\xa4' not in q
            for x,y in moves[page][q[0]]:
                if (q+x).startswith(y) and len(q+x)>len(y):
                    r=(q+x)[len(y):]
                    if r not in seen:
                        seen.add(r)
                        todo.append(r)
        target=set(start)
        if page==20:
            target.update(b'\xef\xbd'+q for q in start)
        assert seen==target
        print('Reverse closure',page,sorted(q.hex() for q in seen))

    # Every shortening step on 20 spends two d. With at most three d
    # exactly one such step is possible. Before it, keep length two.
    seen={b'\xa1\xa4'}
    todo=list(seen)
    rules=[w for row in moves[20].values() for w in row if len(w[0])==len(w[1])]
    while todo:
        q=todo.pop()
        assert q[0]>=128
        for x,y in rules:
            if q.startswith(x):
                r=q[len(x):]+y
                if r not in seen:
                    seen.add(r)
                    todo.append(r)
    assert seen==set(map(bytes.fromhex,('a1a4','a4a1','894e','829f')))
    print('Forward page 20',sorted(q.hex() for q in seen))

    for direction in (1,-1):
        crossings=set()
        smallest=inf
        for page in PAGES:
            costs=[(x[::direction],y[0],d) for x,y,d in single[page]]
            # For q+y a proper prefix of x at the terminal, drop its
            # unmatched last byte. Permitting that rule anywhere is safe.
            extra=[(x[:2],y,d) for x,y,d in costs if len(x)==3 and x[1]==y]
            if extra:
                crossings.add(page)
            if not extra and direction==1:
                continue
            _,pairs=checked_distances(costs+extra)
            value=(min(pairs.get((i,0xa4,w),inf) for i,w in fees)
                   if direction==1 else pairs.get(rev,inf))
            if extra:
                assert value==inf
            smallest=min(smallest,value)
        print('Crossing pages',direction,sorted(crossings),'minimum tested d',smallest)
        assert smallest==(inf if direction==1 else 5)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
