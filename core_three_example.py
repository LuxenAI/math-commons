"""Attain 11-L at peak three and prove exact prices on two fixed pairs."""
from itertools import groupby
from pathlib import Path

from core_bits import MARK
from core_double import prices, upgrade
from core_floor import js
from core_scale import plan, version_band
from emit import render, stream
from joint_floor import whole
from optimize import capacity
from parallel_reverse import backward, prepare
from queue_cost import read

OUT = Path(__file__).resolve().parent/'out'/'core-three'


def load(name,kanji):
    rows = Path(f'core_three_{name}.txt').read_text(encoding='utf8').splitlines()
    path = [(c,int(e),int(m),bytes.fromhex(w)) for c,e,m,w in (r.split() for r in rows)]
    assert path[8]==MARK and path[7][1]!=20 and path[9][1]!=20
    if not kanji:
        path[8] = ('∥',20,4,b'\x81a')
    return path


def check(path):
    text,raw,segs = plan(path)
    assert len(text)==87 and len(raw)==174
    assert text.count('∥')==1 and raw.count(b'\x81a')==1
    assert ''.join(c for _,c in js([(m,e,w) for _,e,m,w in path]))==text
    assert ''.join(c for _,c in js([(m,e,w) for e,m,w in segs]))==text
    done = ''
    leads = []
    for e,rows in groupby(path,key=lambda word:word[1]):
        block = list(rows)
        before = done
        p = b''
        for _,_,_,w in block:
            part,p = read(e,p,w)
            done += part
            assert text.startswith(done)
            leads.append(len(done)-len(leads)-1)
            assert p or leads[-1] or len(leads)==len(text)
        assert not p and done==before+whole(e,b''.join(row[-1] for row in block))
    assert min(leads)==0 and max(leads)==3 and done==text and leads[7]==1
    return text,raw,segs,leads


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    cases = {}
    for name in ('fill','low'):
        t,r,_ = plan(load(name,True))
        cases[name] = t,r,backward(t,r)
    valid = prepare(cases)
    for name,(text,raw,blocks) in cases.items():
        bounds = prices(text,raw,blocks,valid)
        assert bounds[1][1]==(2592 if name=='fill' else 2419)
        (OUT/f'{name}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        for native,label in enumerate(('byte','kanji')):
            t,r,segs,lead = check(load(name,native))
            assert (t,r)==(text,raw)
            assert upgrade(segs)==plan(load(name,True))[2]
            costs = tuple(len(stream(v,segs)) for v in (9,10,27))
            assert costs==bounds[native]
            print(name,label,len(t),'scalars',len(r),'bytes, minima',costs)
            print('Lead',''.join(map(str,lead)))
            stem = f'{name}-{label}'
            (OUT/f'{stem}.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
            for level in 'LMQH':
                v = next(i for i in range(1,41) if costs[version_band(i)]<=capacity(i,level))
                png = render(text,raw,level,v,segs)
                (OUT/f'{stem}-{level}.png').write_bytes(png)
                print(level,'minimum version',v,'bits',costs[version_band(v)],
                      'capacity',capacity(v,level),'verified',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
