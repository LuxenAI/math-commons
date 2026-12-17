"""A complete declared shift reaching five completed characters of lead."""
from itertools import groupby
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from native_dot import advance, pieces
from native_exact import shortest
from native_pair import cells
from native_peak import route_peak
from queue_cost import read

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-five'


def sample():
    parts = {}
    for line in (ROOT/'native_five.txt').read_text(encoding='utf8').splitlines():
        if line.startswith('['):
            name = line[1:-1]
            parts[name] = []
        else:
            c,e,m,h = line.split()
            parts[name].append((c,int(e),int(m),bytes.fromhex(h)))
    head,loop,end = (parts[k] for k in ('start','period','end'))
    assert (len(head),len(loop),len(end))==(27,12,167)
    assert (head,loop)==pieces()[:2]
    seed = '·←'
    assert advance(head)==(seed,2)
    assert advance(loop,seed)==(seed,2)
    assert advance(end,seed)==('',5)
    return head,loop,end


def case(n=31):
    head,loop,end = sample()
    rows = head+loop*n+end
    t = ''.join(c for c,e,m,w in rows)
    r = b''.join(w for c,e,m,w in rows)
    s = tuple((e,m,b''.join(row[3] for row in group))
              for (e,m),group in groupby(rows,key=lambda z:z[1:3]))
    return t,r,s


def trace(t,segments):
    p = b''
    q = ''
    i = 0
    changes = []
    for e,m,raw in segments:
        for j in range(0,len(raw),2):
            assert not p or e==26
            out,p = read(e,p,raw[j:j+2])
            assert (q+out).startswith(t[i])
            prev = len(q)
            q = (q+out)[1:]
            i += 1
            if prev!=len(q):
                changes.append((i,q))
            assert q or p or i==len(t)
    assert not p and not q and i==len(t)
    assert [len(q) for i,q in changes]==[1,2,3,4,5,4,3,2,1,0]
    print('Completed lead changes after cells',changes)


def check():
    t,r,s = case()
    assert len(t)==566 and len(r)==1132
    assert len(stream(29,s))==13006
    trace(t,s)
    tape = list(cells(t,r))
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/'input.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
    print('Entry 27, 31 turns of 12 cells, exit 167')
    for aligned,label,v,price in ((True,'aligned',40,22514),(False,'best',29,13006)):
        plans = [shortest(t,tape,b,aligned=aligned) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        assert version(prices,'L')==v and prices[2]==price
        plan = plans[2]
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
