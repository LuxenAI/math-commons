"""A 33-scalar divergence with individually checked JS words and C++ blocks."""
from itertools import groupby
from pathlib import Path

from emit import render, stream
from joint_floor import whole
from optimize import band_of, capacity, certify
from orbit import example, version
from paired import js_options

# (assignment, data mode, number of JS words)
RUNS = (
    (15,13,1), (30,13,3), (28,13,1), (20,13,1), (20,4,1),
    (30,8,1), (25,8,1), (30,13,1), (25,8,1), (30,8,1),
    (30,13,1), (28,13,1), (30,13,1), (20,13,1), (20,4,1),
    (28,13,1), (30,13,1), (25,8,1), (20,13,1), (28,13,1),
    (20,13,1), (20,4,1), (30,8,1), (25,8,1), (28,13,2),
    (30,13,2), (26,8,2), (26,13,1)
)


def build():
    t,r = example(0)
    text,raw = t[1:],r[1:]
    assert len(text)==33 and len(raw)==63
    plan = []
    offset = 0
    for e,m,n in RUNS:
        data = bytearray()
        for c in text[offset:offset+n]:
            byte,modes = js_options(c)
            data.extend(byte[e] if m==4 else dict(modes)[m])
        plan.append((e,m,bytes(data)))
        offset+=n
    assert offset==len(text) and b''.join(data for _,_,data in plan)==raw
    groups = [(e,b''.join(data for _,_,data in rows)) for e,rows in groupby(plan,key=lambda z:z[0])]
    assert ''.join(whole(e,x) for e,x in groups)==text
    assert groups[0]==(15,b'\xa1\xb1') and whole(*groups[0])=='”±'
    assert groups[-1]==(26,bytes.fromhex('e6af94e4baa5')) and whole(*groups[-1])=='比亥'
    print('JS words',len(text),'payload bytes',len(raw),'segments',len(plan),'declarations',len(groups))
    return text,raw,plan


def verify():
    text,raw,plan = build()
    prices = tuple(len(stream(v,plan)) for v in (1,10,27))
    assert prices==(1094,1168,1218)
    print('Divergent prices',prices)
    folder = Path('out/boundary')
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'input.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
        f'{e} {m} {x.hex()}\n' for e,m,x in plan))
    for l,w in zip('LMQH',(7,8,10,12),strict=True):
        v = version(prices,l)
        bits = prices[band_of(v)]
        assert v==w and capacity(v-1,l)<1094+30*bool(v>10)
        png = render(text,raw,l,v,plan)
        (folder/f'divergent-{l}.png').write_bytes(png)
        b,other,base = certify(text,raw,l,True)
        assert other.bits==764 and b<v
        (folder/f'aligned-{l}.png').write_bytes(base)
        print(l,'divergent',v,bits,'capacity',capacity(v,l),'expanded',b,other.bits,'both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
