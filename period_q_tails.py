"""Tail tables and endpoint checks for PERIOD_Q.md."""
from collections import defaultdict
from math import inf

from fourth_price import prior
from mappings import alphabet, decode1, units
from onset import catalog
from pair_l import catalogue, checked_distances
from shortest_exit import short_queues


def closure(costs, words, limit=112):
    """Prepend any number of words of one page, waiving mode headers."""
    queue = [[] for _ in range(limit+1)]
    reached = {}

    def offer(q, c):
        if c <= limit and c < reached.get(q, inf):
            reached[q] = c
            queue[c].append(q)

    for q, c in costs.items():
        offer(q, c)
    inverse = defaultdict(set)
    for x, y, page, mode in words:
        inverse[y[-1]].add((x,y,8 if mode == 4 else 13))
    for i, row in enumerate(queue):
        while row:
            q = row.pop()
            if i != reached[q]:
                continue
            if q[-1] < 128:
                offer(q[-1:]+q[:-1], i)
            if i+8 > limit:
                continue
            for x, y, v in inverse[q[-1]]:
                s = x+q
                if s.endswith(y) and len(s) > len(y):
                    offer(s[:-len(y)], i+v)
            if words[0][2] == 26:
                for n in range(2,5):
                    y = (q*4)[-n:]
                    if decode1(y, 'utf8'):
                        offer((y+q)[:-n], i+8)
    return reached


def forward(table, path):
    """A marked shared-Hanzi segment followed by a single assignment."""
    _, pages = catalogue(table)
    data = short_queues(pages)
    costs = {}
    for q, c in data.items():
        roots, additional = prior(q)
        if c+additional <= 112:
            for a in units('·').values():
                for r in roots:
                    costs[a+r] = min(costs.get(a+r,inf), c+additional)
    assert (len(data),len(costs),min(costs.values())) == (6419,19140,80)
    book = defaultdict(list)
    for row in catalog(dict(alphabet()),1)[0].values():
        for x,y,a,b,_ in row:
            book[a].append((x,y,a,b))
    ready = closure(costs, book[30])
    assert len(ready) == 19156
    n = 0
    with path.open('w') as out:
        for q,t in ready.items():
            print(30,q.hex(),t,file=out)
        for a in sorted(book):
            if a in (0,30):
                continue
            for q,t in closure(ready, book[a]).items():
                if t < ready.get(q,inf):
                    print(a,q.hex(),t,file=out)
                    n += 1
    print('Forward indexed queues',len(ready),'on S and',n,'before S',flush=True)


def reverse():
    """With an unmarked exit, exclude a multibyte final declaration."""
    from pair_l import DOT
    # Independent of the singleton rule table. A last unmarked segment
    # could follow only on residual 83. Count each multibyte-page word as
    # eight bits, even if a native mode would cost thirteen.
    words = defaultdict(list)
    for c, _ in alphabet():
        if c.isascii():
            continue
        for e,y in units(c).items():
            if e in (20,26,28,29):
                for x in units(c).values():
                    words[e].append((x[::-1],y[::-1],e,4))
    assert not any(y[-1]==0x83 for _,y,_,_ in words[26])
    counts = {}
    for e, row in words.items():
        reached = closure({b'\x83':0}, row, 103)
        assert all(DOT[::-1] not in q for q in reached)
        counts[e] = len(reached)
    assert counts == {20:1560,26:1,28:1,29:1}
    print('Reverse multibyte through 103 normalized bits',sorted(counts.items()),flush=True)


def pairs(table, path):
    """Project one fixed assignment onto every adjacent pair of bytes."""
    pages = defaultdict(list)
    with table.open() as source:
        for line in source:
            x,y,e,mode,mask,dot = line.split()
            e = int(e)
            if e < 25 and e != 20:
                assert len(y) == 2
                pages[e].append((bytes.fromhex(x),int(y,16)))
    with path.open('w') as out:
        for direction in (1,-1):
            masks = defaultdict(int)
            for e,items in sorted(pages.items()):
                costs = [(x[::direction],y,0) for x,y in items]
                costs.extend((bytes([i]),i,0) for i in range(128))
                targets = {x[:-1]:0 for x,y,_ in costs if len(x)>1 and x[-1]==y}
                targets.update({x[:1]:0 for x,y,_ in costs if len(x)==3 and x[1]==y})
                if direction == -1:
                    targets[b'\x83'] = 0
                single,adjacent = checked_distances(costs, targets)
                for b in range(256):
                    if single[b] == 0:
                        masks[-1,b,0] |= 1 << e
                for a,b,w in adjacent:
                    masks[a,b,int(w)] |= 1 << e
            for key,val in masks.items():
                print(direction,*key,val,file=out)
            print('Pair keys',direction,len(masks),flush=True)
