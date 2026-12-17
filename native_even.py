"""Sharp fixed-lead gains by parity and a closed lead-four witness."""
from collections import deque
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from mappings import PLAIN, reversible
from native_exact import shortest
from native_pair import cells
from native_period import graph
from optimize import band_of
from projection import SET
from queue_cost import read
from source_eci import single

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-even'
CHAINS = ('圉璋隹','怫鬻褶')


def word(c,m):
    return PLAIN[c] if m==13 else reversible(c)


def check_chains(words):
    for chain in CHAINS:
        for i,c in enumerate(chain):
            for m,e in ((8,20),(13,29)):
                w = word(c,m)
                assert (c,w) in words and w!=bytes.fromhex('815c')
                assert {a for a in SET if single(a,w)==c}=={e}
                if i<2 and m==13:
                    assert single(20,w)==chain[i+1]
                if i>0 and m==8:
                    assert single(29,w)==chain[i-1]
        print('Two reversible changes on 20 and 29',chain)


def cycle(seed):
    q = len(seed)
    assert q and set(seed)<={s[0] for s in CHAINS}
    inside = [8,13]*(2*q if q%2 else q)+[8]
    if q%2==0:
        inside *= 2
    queue = deque(seed)
    out = []
    for e,run in ((20,inside),(29,[21-m for m in inside])):
        for m in run:
            c = queue.popleft()
            w = word(c,m)
            d = single(e,w)
            assert d is not None
            queue.append(d)
            out.append((c,e,m,w))
    assert ''.join(queue)==seed
    return out


def gain(rows):
    adjacent = list(zip(rows,rows[1:]+rows[:1]))
    switches = sum(u[1]!=v[1] for u,v in adjacent)
    changes = sum(u[2]!=v[2] for u,v in adjacent)
    assert switches==2
    assert all(u[2]!=v[2] or u[1]==v[1] for u,v in adjacent)
    return 12*(changes-switches)


def sample():
    parts = {}
    for line in (ROOT/'native_period_36.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            parts[name] = []
        else:
            c,e,m,h = line.split()
            parts[name].append((c,int(e),int(m),bytes.fromhex(h)))
    return tuple(parts[k] for k in ('start','period','end'))


def follow(rows,q=''):
    p = b''
    for c,e,m,w in rows:
        assert not p or e==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        assert len(q)<=4
    assert not p
    return q


def image_pair(words):
    start,loop,end = sample()
    seed = follow(start)
    assert seed=='圉圉怫怫' and cycle(seed)==loop
    assert len(loop)==36 and gain(loop)==384
    assert follow(loop,seed)==seed and not follow(end,seed)
    print('Start, period, end lengths',len(start),len(loop),len(end),'queue',seed)
    rows = start+loop*9+end
    assert all((c,w) in words and w!=bytes.fromhex('815c') for c,e,m,w in rows)
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    tape = list(cells(text,raw))
    assert tape==[(m,c,w) for c,e,m,w in rows]
    route = [(e,m,b''.join(t[3] for t in part))
             for (e,m),part in groupby(rows,key=lambda t:t[1:3])]
    assert len(stream(39,route))==22283
    (OUT/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for aligned,label,v,bits in ((True,'aligned',40,22547),(False,'best',39,22283)):
        plans = [shortest(text,tape,b,aligned=aligned) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        assert version(prices,'L')==v and prices[band_of(v)]==bits
        path = OUT/f'{label}.png'
        plan = plans[band_of(v)]
        path.write_bytes(render(text,raw,'L',v,plan.segments))
        path.with_suffix('.segments').write_text(
            ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
        print(len(text),'cells',label,prices,f'{v}-L verified')


def check():
    OUT.mkdir(parents=True,exist_ok=True)
    words = graph()
    check_chains(words)
    for q in range(1,65):
        rows = cycle('圉'*q)
        k = 4*q if q%2 else 2*q
        assert gain(rows)*(k+1)==12*k*len(rows)
    print('Constant-lead cyclic controls passed at q = 1 through 64')
    image_pair(words)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
