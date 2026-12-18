"""Exact standalone bit floors for 64-scalar marked cores reaching lead two."""
from collections import defaultdict
from functools import cache
from itertools import groupby
from pathlib import Path

from core_gap import exclude
from core_floor import END, MARK, Graph, boundaries, js, key, labels
from core_order import audit, decode, moves, shortest
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from projection import SET


def levels(g, starts, reverse):
    costs = {}
    layer = {key(0,b'',s)+b'\0' for s in starts}
    for i in range(27):
        layer.difference_update(costs)
        costs.update(dict.fromkeys(layer,i))
        if i==26:
            return costs
        nxt = set()
        for z in layer:
            for _,v in moves(g,decode(z[:-1]),reverse,True):
                if len(v[2])<=2:
                    nxt.add(key(*v)+bytes([z[-1] or len(v[2])==2]))
        layer = nxt


def bridges(g):
    left = levels(g,'‖',False)
    right = levels(g,END,True)
    assert (len(left),len(right))==(59222,55892)

    @cache
    def recover(k,reverse):
        dist = right if reverse else left
        if not dist[k]:
            return ((k[:-1],),)
        paths = []
        state = decode(k[:-1])
        for step,v in sorted(set(moves(g,state,not reverse,True))):
            for flag in (0,1):
                z = key(*v)+bytes([flag])
                if dist.get(z)!=dist[k]-step:
                    continue
                if k[-1]!=(flag or len(state[2])==2):
                    continue
                for p in recover(z,reverse):
                    paths.append((k[:-1],)+p)
        return tuple(paths)

    for k,base in sorted(left.items()):
        for flag in (0,1):
            j = k[:-1]+bytes([flag])
            if not (flag or k[-1]) or j not in right:
                continue
            assert base+right[j]==52
            for a in recover(k,False):
                for b in recover(j,True):
                    yield a[:0:-1]+b


def price(rows, band):
    best = {(0,0):(0,())}
    for options in rows:
        nxt = {}
        for c,e,m,w in options:
            assert c not in AN and m in (4,8,13)
            for (a,h),(d,path) in best.items():
                value = d+12*(a!=e)+HEADER[m][band]*((a,h)!=(e,m))
                value += 8*len(w) if m==4 else 13
                step = value,path+((c,e,m,w),)
                if (e,m) not in nxt or step<nxt[e,m]:
                    nxt[e,m] = step
        best = nxt
    return min(best.values())


def check_winner(band, bits, path):
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    groups = groupby(path,key=lambda step:step[1:3])
    segs = [(e,m,b''.join(step[-1] for step in group)) for (e,m),group in groups]
    assert len(text)==64 and path[8]==MARK and path[7][1]!=20 and path[9][1]!=20
    assert len(stream((1,10,27)[band],segs))==bits
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segs]))==text
    v = 10 if band<2 else 27
    png = render(text,raw,'L',v,segs)
    out = Path('out/core-rates')
    out.mkdir(exist_ok=True,parents=True)
    (out/f'band{band}.png').write_bytes(png)
    (out/f'band{band}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    (out/f'band{band}-segments.txt').write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs))
    print('Band',band,'minimum',bits,'bytes',len(raw),'rendered at',v,'L',len(stream(v,segs)))
    return text,raw,segs


def versions(costs, winner):
    text,raw,segs = winner
    for level,want in zip('LMQH',(10,11,14,16),strict=True):
        v = next(i for i in range(1,41)
                 if capacity(i,level)>=costs[int(i>=10)+int(i>=27)])
        assert v==want and len(stream(v,segs))==1994
        png = render(text,raw,level,v,segs)
        Path(f'out/core-rates/best-{level}.png').write_bytes(png)
        print(level,'minimum version',v,'previous capacity',capacity(v-1,level),
              'capacity',capacity(v,level),'verified')


def verify():
    copies = defaultdict(set)
    data = labels(copies)
    boundaries(*data)
    g = Graph(*data)
    audit(g)
    first = shortest(g,True)[:9]
    # The 64-scalar equality case from core_gap has exactly 52 bridge
    # steps. Verify the lead-two cap before using it in the enumeration.
    exclude(g,'‖',END,26,26,(8114835,3522103,5439111),peak=3)

    @cache
    def choices(a,b):
        e,p,q = decode(a)
        opts = {(c,u,m,w) for c,u,m,w,t,r in g.choices(e,p,q[:1])
                if key(u if r else 0,r,q[1:]+t)==b}
        if not p and q and (0,b'',q[1:]+q[:1])==decode(b):
            c = q[0]
            assert c not in AN
            opts.update(copies[c])
            opts.add((c,26,4,c.encode()))
            for x,m,w in data[0]:
                if x==c:
                    for u in SET:
                        if whole(u,w)==c:
                            opts.add((c,u,m,w))
        assert opts
        return tuple(sorted(opts))

    best = [(10**6,()) for _ in range(3)]
    chains = set(bridges(g))
    assert len(chains)==1287
    print('Distinct shortest bridge state sequences',len(chains))
    for chain in sorted(chains):
        c = decode(chain[-1])[2]
        tail = [(c,26,8 if c=='豈' else 13,b'\xe6\xaf'),
                ('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]
        rows = [(word,) for word in first]
        rows.extend(choices(a,b) for a,b in zip(chain,chain[1:]))
        rows.extend((word,) for word in tail)
        for band in range(3):
            best[band] = min(best[band],price(rows,band))
    assert [cost for cost,path in best]==[1883,1994,2072]
    assert capacity(9,'L')==1856 and capacity(10,'L')>=1994
    winners = [check_winner(i,bits,path) for i,(bits,path) in enumerate(best)]
    versions([bits for bits,path in best],winners[1])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
