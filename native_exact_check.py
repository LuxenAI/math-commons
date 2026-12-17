"""Independent JS table, whole-segment lower bounds and a forced shift."""
from itertools import groupby
from pathlib import Path

from core_floor import js
from core_native_align import native
from emit import render, stream
from hanzi_bound import version
from mappings import PLAIN
from native_exact import shortest
from native_pair import cells, encode, plans
from parallel_full import eci_blocks, live_scalar_graph, lower, segments
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-exact'


def check_modes():
    words = sorted(native()[0])
    native_modes = [13 if PLAIN.get(c)==w else 8 for c,w in words]
    for m,e in ((8,0),(13,0),(4,20),(4,28),(4,29),(4,26)):
        required = {20:8,29:13}.get(e,m)
        answers = js([(m,e,w) for c,w in words])
        total = 0
        for (c,w),expected,(_,answer) in zip(words,native_modes,answers,strict=True):
            assert (answer==c)==(expected==required)
            total += answer==c
        print('JS mode, page, matching cells',m,e,total)


def sample(stem):
    rows = []
    for line in (ROOT/f'core_native_{stem}.txt').read_text(encoding='utf8').splitlines():
        c,e,m,h = line.split()
        rows.append((c,int(e),int(m),bytes.fromhex(h)))
    return ''.join(x[0] for x in rows),b''.join(x[-1] for x in rows),rows


def peak(rows):
    p,q,maximum = b'','',0
    for c,e,m,w in rows:
        assert not p or e==26
        t,p = read(e,p,w)
        assert (q+t).startswith(c)
        q = (q+t)[1:]
        maximum = max(maximum,len(q))
    assert not q and not p
    return maximum


def costs(plans):
    return tuple(p.bits for p in plans)


def example(stem,expected):
    text,raw,rows = sample(stem)
    data = list(cells(text,raw))
    assert data==[(m,c,w) for c,e,m,w in rows]
    auto,declared = plans(text,raw)
    before = tuple(shortest(text,data,b,aligned=True) for b in range(3))
    print(stem,len(text),'cells, peak',peak(rows),'automatic',costs(auto),'declared',costs(declared))
    assert costs(declared)==expected
    if stem=='shift':
        assert costs(before)==expected
        return
    assert peak(rows)==3 and len(text)==222 and text.count('€')==1
    assert all(p is None for p in before)
    assert costs(auto)==(4498,4728,4958)
    # Independent minimization over every whole C++ block, with the
    # installed JS decoder evaluating complete segments at all offsets.
    blocks = eci_blocks(text,raw,live_scalar_graph(text,raw))
    routes = lower(text,raw,blocks,segments(raw,blocks))
    exact = tuple(map(min,zip(*(p for p,_ in routes.values()),strict=True)))
    assert exact==expected
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    for e in 'LMQH':
        print('Level',e,'versions',version(expected,e),'to',version(costs(auto),e))
        for d,branch,label in [(True,declared,'declared'),(False,auto,'auto')]:
            v,p,image = encode(text,raw,e,declared=d)
            assert v==version(costs(branch),e) and p in branch
            (OUT/f'{e}-{label}.png').write_bytes(image)
            (OUT/f'{e}-{label}.segments').write_text(
                ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in p.segments),encoding='ascii')
    parts = tuple((e,m,b''.join(w for _,_,_,w in g))
                  for (e,m),g in groupby(rows,key=lambda x:x[1:3]))
    assert len(stream(22,parts))==8044
    render(text,raw,'L',22,parts)
    print('Verified all eight optimal symbols and the lead-three witness')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check_modes()
    example('shift',(1518,1573,1623))
    example('mark',(7663,8044,8422))
