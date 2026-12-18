"""A sharp constant-lead cycle bound at lead three in the strict native alphabet."""
from collections import defaultdict
from pathlib import Path

from core_native_align import native
from emit import render
from hanzi_bound import version
from mappings import PLAIN
from native_exact import shortest
from native_pair import cells
from optimize import band_of
from projection import SET
from queue_cost import read
from source_eci import single

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-period'
CHARGED = {20:13,25:8,28:8,29:8,30:8}


def components(chars,arcs):
    """Kosaraju using explicit stacks."""
    forward,back = defaultdict(set),defaultdict(set)
    for c,d,e,m in arcs:
        forward[c].add(d)
        back[d].add(c)
    seen,order = set(),[]
    for first in sorted(chars):
        if first in seen:
            continue
        stack = [(first,False)]
        while stack:
            c,done = stack.pop()
            if done:
                order.append(c)
            elif c not in seen:
                seen.add(c)
                stack.append((c,True))
                stack.extend((d,False) for d in forward[c] if d not in seen)
    group = {}
    for c in reversed(order):
        if c in group:
            continue
        group[c] = c
        todo = [c]
        for d in todo:
            for x in back[d]:
                if x not in group:
                    group[x] = c
                    todo.append(x)
    assert set(group)==chars
    return group


def graph():
    words = {(c,w) for c,w in native()[0] if single(20,w)==c or single(29,w)==c}
    assert len(words)==13976 and all(c!='·' for c,w in words)
    chars = {c for c,w in words}
    arcs = set()
    for c,w in words:
        m = 13 if PLAIN.get(c)==w else 8
        assert single(29 if m==13 else 20,w)==c
        for e in SET:
            d = single(e,w)
            if d in chars:
                arcs.add((c,d,e,m))
    group = components(chars,arcs)
    loops = {(c,d,e,m) for c,d,e,m in arcs if group[c]==group[d]}
    assert {e for c,d,e,m in loops}==set(CHARGED)
    print('Eligible cells, scalars, arcs, recurrent arcs',
          len(words),len(chars),len(arcs),len(loops))
    limits = {}
    for e,m in CHARGED.items():
        pairs = [(c,d,int(t==m)) for c,d,a,t in loops if a==e]
        rank = dict.fromkeys(chars,0)
        for _ in range(3):
            for c,d,weight in pairs:
                rank[d] = max(rank[d],rank[c]+weight)
        assert all(rank[d]>=rank[c]+w for c,d,w in pairs)
        limits[e] = max(rank.values())
        print('Page, arcs, charged mode, rank maximum',e,len(pairs),m,limits[e])
    assert limits=={20:2,25:1,28:0,29:2,30:1}

    # A pending prefix throughout the cycle requires UTF-8 only.
    # All completed characters are then exactly two bytes long.
    short = {c.encode():c for c in chars if len(c.encode())==2}
    leads = {u[:1] for u in short}
    pending = {(p,c,w[1:],short[p+w[:1]]) for c,w in words if len(c.encode())==2
               and w[1:] in leads for p in leads if p+w[:1] in short}
    sizes = [len(pending)]
    while pending:
        heads = {p for p,c,r,d in pending}
        tails = {r for p,c,r,d in pending}
        src = {c for p,c,r,d in pending}
        dst = {d for p,c,r,d in pending}
        pending = {(p,c,r,d) for p,c,r,d in pending
                   if p in tails and r in heads and c in dst and d in src}
        assert len(pending)<sizes[-1]
        sizes.append(len(pending))
    print('Pending UTF-8 elimination',sizes)
    return words


def data(length):
    pieces = {}
    for line in (ROOT/f'native_period_{length}.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            pieces[name] = []
        else:
            c,e,m,h = line.split()
            pieces[name].append((c,int(e),int(m),bytes.fromhex(h)))
    return [pieces[k] for k in ('start','period','end')]


def follow(rows,q='',stable=False):
    p = b''
    for c,e,m,w in rows:
        assert not p or e==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        assert len(q)<=3
        if stable:
            assert len(q)==3 and not p
    assert not p
    return q


def verify(words,length,count,expected):
    start,cycle,end = data(length)
    q = follow(start)
    assert len(q)==3 and follow(cycle,q,True)==q and not follow(end,q)
    assert len(cycle)==length
    for c,e,m,w in cycle:
        assert {a for a in SET if single(a,w)==c}=={20 if m==8 else 29}
    adjacent = list(zip(cycle,cycle[1:]+cycle[:1]))
    assert all(a[2]!=b[2] for a,b in adjacent)
    changes = sum(a[1]!=b[1] for a,b in adjacent)
    gain = 12*(length-changes)
    assert (length,changes,gain) in ((18,2,192),(78,6,864))
    print('Period, assignment changes, cyclic saving',length,changes,gain,'queue',q)
    rows = start+cycle*count+end
    assert all((c,w) in words and w!=bytes.fromhex('815c') for c,e,m,w in rows)
    text = ''.join(r[0] for r in rows)
    raw = b''.join(r[-1] for r in rows)
    tape = list(cells(text,raw))
    assert tape==[(m,c,w) for c,e,m,w in rows]
    (OUT/f'{length}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for aligned,label,(v,bits) in zip((True,False),('aligned','best'),expected,strict=True):
        plans = [shortest(text,tape,b,aligned=aligned) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        assert version(prices,'L')==v and prices[band_of(v)]==bits
        path = OUT/f'{length}-{label}.png'
        plan = plans[band_of(v)]
        path.write_bytes(render(text,raw,'L',v,plan.segments))
        path.with_suffix('.segments').write_text(
            ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
        print(length,count,len(text),'cells',label,prices,f'{v}-L verified')


def check():
    OUT.mkdir(parents=True,exist_ok=True)
    words = graph()
    verify(words,18,24,((40,22499),(36,19335)))
    verify(words,78,4,((39,21984),(38,21132)))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
