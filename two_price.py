"""First price that can eliminate two QR versions. See TWO_PRICE.md."""
from collections import defaultdict
from functools import cache
from pathlib import Path

from one_area import normalized
from optimize import capacity, certify, solve
from paired import declared, first
from transfer_floor import window

LIMIT = 1449
OUT = Path(__file__).resolve().parent/'out'/'two-price'


@cache
def outside(z):
    """Upper bound on the contribution to the middle price with z narrow bits."""
    best = 0
    for b in range(z//20+1):
        for p in range((z-20*b)//18+1):
            if not (p or b):
                continue
            # The second credit needs a non-ASCII UTF-8 spelling on 26.
            joins = min(2,b,1+int(20*b+18*p+8<=z))
            paid = z if p else z//4*4
            best = max(best,paid+8*b+2*p+12*joins)
    return best


def forward(x,y,rows):
    states = [{} for _ in range(LIMIT+1)]
    states[y][0] = x
    end = {}
    for t in range(y,LIMIT+1):
        for u,price in states[t].items():
            terminal,edges = rows[u]
            if terminal:
                end[t] = max(price,end.get(t,0))
            for v,dx,dy,_,_ in edges:
                if t+dy<=LIMIT:
                    target = states[t+dy]
                    target[v] = max(price+dx,target.get(v,0))
    print('Forward labels',sum(map(len,states)),'end prices',len(end))
    assert sum(map(len,states))==2263309 and len(end)==319
    for cap,expected in [(1448,1727),(1449,1736)]:
        costs = {t:z+outside(cap-t) for t,z in end.items() if t<=cap}
        print('Paired ceiling',cap,'expanded upper',max(costs.values()))
        assert max(costs.values())==expected
        high = {t:v for t,v in costs.items() if v>capacity(10,'M')}
        assert high==({1429:1736} if cap==LIMIT else {})
    assert capacity(8,'L')>=LIMIT and capacity(9,'L')>=1736
    assert capacity(9,'M')>=LIMIT and capacity(10,'M')==1728
    return states


def recover(x,y,rows,states,price,threshold):
    """Restore all distinct underlying inputs, including dominated histories."""
    goal = [{} for _ in range(price+1)]
    for t in range(price,y-1,-1):
        for u,value in states[t].items():
            terminal,edges = rows[u]
            if terminal and t==price:
                need = threshold
            else:
                need = min((goal[t+dy][v]-dx for v,dx,dy,_,_ in edges
                            if t+dy<=price and v in goal[t+dy]),default=10**9)
            if value>=need:
                goal[t][u] = need
    todo = [defaultdict(set) for _ in range(price+1)]
    todo[y][0].add((x,'”',bytes.fromhex('a1b1')))
    words = set()
    for t,row in enumerate(todo):
        for u,paths in row.items():
            terminal,edges = rows[u]
            if terminal:
                assert t==price
                words.update(paths)
            for v,dx,dy,c,w in edges:
                if t+dy>price or v not in goal[t+dy]:
                    continue
                dest = todo[t+dy][v]
                for a,text,raw in paths:
                    if a+dx>=goal[t+dy][v]:
                        dest.add((a+dx,text+c,raw+w))
    print('Interval',price,'reverse labels',sum(map(len,goal)),'distinct inputs',len(words))
    return sorted(words)


def witness(stem,word,price,old_version):
    x,t,r = word
    text,raw = 'Ą'+t,b'\xc0'+r
    new = tuple(declared(text,raw,i).bits for i in range(3))
    old = tuple(solve(text,raw,i).bits for i in range(3))
    assert new[0]==price+20 and old[1]==x+40
    assert window((text,raw))[0]=={(0,0):new}
    print(stem,'scalars',len(text),'bytes',len(raw),'prices',old,new)
    for name,emit,target,bits in [('previous',certify,old_version,old[1]),('paired',first,9,new[0])]:
        v,plan,png = emit(text,raw,'M')
        assert v==target and plan.bits==bits
        path = OUT/f'{stem}-{name}'
        path.with_suffix('.png').write_bytes(png)
        path.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in plan.segments))
        print(name,v,'M',bits,'both readers passed',flush=True)


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    x,y,rows = normalized(1,0,LIMIT,words=True)
    size = len(rows),sum(len(r) for _,r in rows)
    assert size==(2862,19905)
    print('Product vertices and edges',size)
    states = forward(x,y,rows)
    assert outside(20)==40
    winners = recover(x,y,rows,states,1429,capacity(10,'M')+1-40)
    assert len(winners)==4 and len({t for _,t,_ in winners})==2
    assert {(a,len(t),len(r)) for a,t,r in winners}=={(1696,45,86)}
    for i,word in enumerate(winners,1):
        witness(f'core{i}',word,1429,11)
    # The upper bound below the threshold is itself sharp.
    controls = recover(x,y,rows,states,1426,1687)
    witness('control',controls[0],1426,10)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
