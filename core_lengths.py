"""Price each possible byte length of the shortest cores reaching a lead of two."""
from collections import defaultdict
from functools import cache
from itertools import groupby
from pathlib import Path

from core_floor import Graph, boundaries, js, key, labels
from core_order import audit, decode, shortest
from core_rates import bridges
from emit import render, stream
from joint_floor import whole
from optimize import AN, HEADER, capacity
from projection import SET


def reverse_price(rows,band):
    # Prepending a word adds its own data and the split cost to its
    # right. Charge a segment header on the rightmost word of each run.
    costs = {(0,0,0):(0,())}
    for row in reversed(rows):
        step = {}
        for label in row:
            c,e,m,w = label
            assert c not in AN and m in (4,8,13)
            body = 8*len(w) if m==4 else 13
            for (a,h,n),(fee,path) in costs.items():
                v = e,m,n+len(w)
                x = fee+body+12*(a!=e)+HEADER[m][band]*((e,m)!=(a,h))
                if v not in step or x<=step[v][0]:
                    item = x,(label,)+path
                    if v not in step or item<step[v]:
                        step[v] = item
        costs = step
    for (_,_,n),item in costs.items():
        yield n,item


def layouts():
    """All shortest ordered routes, grouped by the spelling of each JS word."""
    same = defaultdict(set)
    data = labels(same)
    boundaries(*data)
    g = Graph(*data)
    audit(g)
    head = shortest(g,True)[:9]
    # Full native table including all aligned aliases.
    native = defaultdict(list)
    for c,m,w in data[0]:
        native[c].append((m,w))

    @cache
    def spell(c):
        result = same[c] | {(c,26,4,c.encode())}
        for m,w in native[c]:
            for e in SET:
                if whole(e,w)==c:
                    result.add((c,e,m,w))
        return result

    @cache
    def options(a,b):
        e,p,q = decode(a)
        choices = set()
        for x,u,m,w,t,r in g.choices(e,p,q[:1]):
            if key(u if r else 0,r,q[1:]+t)==b:
                choices.add((x,u,m,w))
        if not p and q and decode(b)==(0,b'',q[1:]+q[:1]):
            choices.update(spell(q[0]))
        assert choices
        return tuple(sorted(choices))

    paths = set(bridges(g))
    assert len(paths)==1287
    for route in sorted(paths):
        end = decode(route[-1])[2]
        terminal = [(end,26,8 if end=='豈' else 13,b'\xe6\xaf'),
                    ('比',26,8,b'\x94\xe4'),('亥',26,13,b'\xba\xa5')]
        rows = [(w,) for w in head]
        rows += [options(a,b) for a,b in zip(route,route[1:])]
        rows += [(w,) for w in terminal]
        yield tuple(rows)


def by_length():
    best = {}
    for rows in layouts():
        for band in range(3):
            for n,item in reverse_price(rows,band):
                if (n,band) not in best or item<best[n,band]:
                    best[n,band] = item
    return best


def verify():
    best = by_length()
    assert {n for n,b in best}==set(range(122,133))
    assert [min(v[0] for (n,b),v in best.items() if b==i) for i in range(3)]==[1883,1994,2072]
    folder = Path('out/core-lengths')
    folder.mkdir(parents=True,exist_ok=True)
    for n in range(122,133):
        prices = [best[n,b][0] for b in range(3)]
        versions = [next(v for v in range(1,41)
                         if capacity(v,l)>=prices[int(v>=10)+int(v>=27)]) for l in 'LMQH']
        print(n,'minima',prices,'versions',versions,flush=True)
        for band in range(3):
            cost,path = best[n,band]
            text = ''.join(c for c,e,m,w in path)
            raw = b''.join(w for c,e,m,w in path)
            assert len(text)==64 and len(raw)==n
            groups = groupby(path,key=lambda z:z[1:3])
            segs = [(e,m,b''.join(z[-1] for z in group)) for (e,m),group in groups]
            assert len(stream((1,10,27)[band],segs))==cost
            assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segs]))==text
            stem = f'{n}-{band}'
            (folder/f'{stem}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
            (folder/f'{stem}-segments.txt').write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs))
            for level,v in (zip('LMQH',versions,strict=True) if band==1 else [('L',12 if band==0 else 27)]):
                if band==1:
                    assert 10<=v<=26
                png = render(text,raw,level,v,segs)
                (folder/f'{stem}-{level}.png').write_bytes(png)
    print('Checked 33 prices and 66 images.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
