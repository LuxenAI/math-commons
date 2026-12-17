"""A complete lead-five shift crossing the version-27 width boundary."""
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from native_dot import advance, pieces
from native_exact import shortest
from native_five import trace
from native_pair import cells
from native_peak import route_peak
from optimize import band_of

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-five-middle'


def case():
    parts = {}
    for line in (ROOT/'native_five_middle.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            parts[name] = []
        else:
            c,e,m,h = line.split()
            parts[name].append((c,int(e),int(m),bytes.fromhex(h)))
    head,loop,end = (parts[k] for k in ('start','period','end'))
    assert (len(head),len(loop),len(end))==(27,12,169)
    assert (head,loop)==pieces()[:2]
    seed = '·←'
    assert advance(head)==(seed,2) and advance(loop,seed)==(seed,2)
    assert advance(end,seed)==('',5)
    rows = head+loop*26+end
    t = ''.join(c for c,e,m,w in rows)
    r = b''.join(w for c,e,m,w in rows)
    s = tuple((e,m,b''.join(row[3] for row in group))
              for (e,m),group in groupby(rows,key=lambda z:z[1:3]))
    return t,r,s


def check():
    t,r,s = case()
    assert len(t)==508 and len(r)==1016
    assert len(stream(26,s))==10908
    trace(t,s)
    tape = list(cells(t,r))
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'input.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
    print('Entry 27, 26 turns of 12 cells, exit 169')
    for aligned,label,v,price in ((True,'aligned',37,19488),(False,'best',26,10908)):
        plans = [shortest(t,tape,b,aligned=aligned) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        assert version(prices,'L')==v and prices[band_of(v)]==price
        plan = plans[band_of(v)]
        peak = route_peak(t,r,plan)
        assert peak==(0 if aligned else 5)
        if not aligned:
            assert plan.segments==s
        path = OUT/f'{label}.png'
        path.write_bytes(render(t,r,'L',v,plan.segments))
        path.with_suffix('.segments').write_text(
            ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
        print(len(t),'cells',label,prices,'peak',peak,f'{v}-L verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
