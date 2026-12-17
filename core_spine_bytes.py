"""Two sharp raw-byte minima with a bounded lead and no scalar bound."""
from functools import cache
from math import prod

from core_spine_two import Edges, FIRST, LAST, MARK, OTHER, marker, choices, copyable
from core_order import END, key, decode, moves
from core_encode import read_product
from core_bytes import audit, charge

FIRST_PAIR = (MARK[0],MARK[3])
SECOND_PAIR = (OTHER[0],OTHER[3])


def search(g,marked,back,cap,sizes):
    # Keep the longest path among those with the same minimum byte price.
    todo = [{} for _ in range(cap+1)]
    todo[0] = {key(0,b'',w)+b'\0':0 for w in (END if back else '±')}
    best = {}
    for d,layer in enumerate(todo):
        for z,n in layer.items():
            if z in best:
                continue
            best[z] = (d,n)
            if d==cap:
                continue
            u = decode(z[:-1])
            for price,v in moves(g,u,back,False):
                if len(v[2])>2:
                    continue
                start,finish = (v,u) if back else (u,v)
                a,p,q = start
                if not p and len(q)==2 and finish==(0,b'',q[::-1]):
                    # Copy arcs on a non-singleton rotate the queue.
                    # A parallel changing arc can only lower this charge.
                    price = min(sizes[q[0]],charge(q[0]))
                if d+price>cap:
                    continue
                hit = z[-1] or marked(start,finish)
                k = key(*v)+bytes([hit])
                if k not in best:
                    target = todo[d+price]
                    target[k] = max(target.get(k,0),n+1)
        layer.clear()
    print('Reverse' if back else 'Forward','cap and states',cap,len(best),flush=True)
    return best


def routes(edges,marked,best,back):
    @cache
    def travel(k):
        u = decode(k[:-1])
        d,_ = best[k]
        if d==0:
            return [()]
        out = []
        for _,v in sorted(set(moves(edges.graph,u,not back,True))):
            if len(v[2])>2:
                continue
            start,end = (u,v) if back else (v,u)
            hit = marked(start,end)
            for flag in (0,1):
                z = key(*v)+bytes([flag])
                if flag|hit!=k[-1] or z not in best:
                    continue
                price = d-best[z][0]
                if price not in (1,2):
                    continue
                row = tuple(sorted({x for x in choices(edges,start,end) if len(x[-1])==price}))
                if row:
                    out.extend((row,)+p for p in travel(z))
        return out
    return travel


def equality(edges,marked,left,right):
    forward = routes(edges,marked,left,False)
    reverse = routes(edges,marked,right,True)
    result = {}
    for q,n in [('蔆蝗',4),('蔆銀',1)]:
        prefixes = forward(key(0,b'',q)+b'\1')
        suffixes = reverse(key(0,b'',q)+b'\0')
        assert (len(prefixes),len(suffixes))==(1,n)
        for a in prefixes:
            for b in suffixes:
                rows = ((FIRST,),)+a[::-1]+b+tuple((x,) for x in LAST)
                assert len(rows)==84
                assert all(len({(c,len(w)) for c,e,m,w in r})==1 for r in rows)
                assert sum(len(r[0][-1]) for r in rows)==154
                t = ''.join(r[0][0] for r in rows)
                assert t not in result
                other = [(i,x) for i,r in enumerate(rows) for x in r if not copyable(x[0],x[3])]
                assert other==[(33,('€',28,13,b'\xa2\xe3'))]
                result[t] = rows
    assert len(result)==5 and result==read_product('core_template_euro.txt')
    count = sum(prod(len({x[-1] for x in r}) for r in s) for s in result.values())
    assert count==12459339
    print('All five 154-byte layouts force € A2 E3 at index 33. Fixed pairs',count)


def check(edges,sizes,skip):
    excluded = {FIRST_PAIR,SECOND_PAIR} if skip else {FIRST_PAIR}
    marked = marker(edges.graph,excluded)
    left = search(edges.graph,marked,False,73,sizes)
    right = search(edges.graph,marked,True,74,sizes)
    assert (len(left),len(right))==(643385,406958)
    matches = set()
    for k,(d,n) in left.items():
        for hit in ((0,1) if k[-1] else (1,)):
            val = right.get(k[:-1]+bytes([hit]))
            if val:
                cost,steps = val
                matches.add((8+d+cost,4+n+steps,d,cost,decode(k[:-1]),k[-1],hit))
    print('Excluding the first',len(excluded),'pairs. Meetings',sorted(matches))
    expected = {(154,84,73,73,(0,b'',q),1,0) for q in ('蔆蝗','蔆銀')}
    if not skip:
        expected.update((153,79,72,73,(0,b'',q),1,0) for q in ('轸瘢','轸鍾'))
    assert matches==expected
    if skip:
        equality(edges,marked,left,right)


def verify():
    edges = Edges()
    audit(edges.graph)
    assert all(copyable(c,w) for c,_,_,w in [FIRST,*LAST,('姣',26,13,b'\xe6\xaf')])
    sizes = {chr(i):1+(i>=128)+(i>=2048) for i in range(65536)}
    for c,row in edges.copies.items():
        sizes[c] = min(sizes[c],min(len(w) for _,_,_,w in row))
    for skip in (False,True):
        check(edges,sizes,skip)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
