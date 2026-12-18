"""A 40-L to 32-L example with a constant lead of three inside each turn."""
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from native_dot import advance
from native_exact import shortest
from native_pair import cells
from native_parity import period
from native_peak import route_peak

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-odd'


def sample():
    parts = {}
    for line in (ROOT/'native_odd.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            parts[name] = []
        else:
            c,e,m,h = line.split()
            parts[name].append((c,int(e),int(m),bytes.fromhex(h)))
    head,loop,end = (parts[k] for k in ('start','period','end'))
    assert (len(head),len(loop),len(end))==(68,18,175)
    seed = '·←←'
    assert advance(head)==(seed,3)
    assert loop==period(3) and advance(loop,seed)==(seed,3)
    assert advance(end,seed)==('',4)
    return head,loop,end


def case(n=23):
    head,loop,end = sample()
    rows = head+loop*n+end
    t = ''.join(c for c,e,m,w in rows)
    r = b''.join(w for c,e,m,w in rows)
    s = tuple((e,m,b''.join(row[3] for row in group))
              for (e,m),group in groupby(rows,key=lambda z:z[1:3]))
    return t,r,s


def check():
    t,r,s = case()
    assert len(t)==657 and len(r)==1314
    assert len(stream(32,s))==15553
    print('Fixed lead 3, peak 4, entry 68, 23 periods of 18, exit 175')
    tape = list(cells(t,r))
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'input.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
    for aligned,label,v,price in ((True,'aligned',40,22545),(False,'best',32,15553)):
        plans = [shortest(t,tape,b,aligned=aligned) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        assert version(prices,'L')==v and prices[2]==price
        plan = plans[2]
        peak = route_peak(t,r,plan)
        assert peak==(0 if aligned else 4)
        path = OUT/f'{label}.png'
        path.write_bytes(render(t,r,'L',v,plan.segments))
        path.with_suffix('.segments').write_text(
            ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
        print(len(t),'cells',label,prices,'peak',peak,f'{v}-L verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
