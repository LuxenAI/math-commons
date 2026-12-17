"""Single-bit overflows at 39-L and 40-L with full price verification."""
from pathlib import Path

from emit import render, stream
from hanzi_bound import version
from mappings import PLAIN, reversible
from native_exact import shortest
from native_pair import cells
from native_peak import route_peak
from native_short import sample
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-boundary'
CASES = [
    ('H',35,'·',39,25,505,21617,10145),
    ('L',36,'漢漢漢汉漢汉漢汉漢',40,26,525,22497,10651),
]


def cases():
    for template,n,end,v,u,length,x,y in CASES:
        text,raw = sample(template,n,True)
        text += end
        raw += b''.join(PLAIN[c] if c in PLAIN else reversible(c) for c in end)
        assert len(text)==length and len(raw)==2*length
        assert capacity(v-1,'L')+1==x
        yield f'L-{v}',text,raw,v,u,x,y


def check():
    OUT.mkdir(exist_ok=True,parents=True)
    for tag,text,raw,v,u,x,y in cases():
        tape = list(cells(text,raw))
        (OUT/f'{tag}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        for label,k,bits,lead in [('aligned',v,x,0),('best',u,y,3)]:
            plans = [shortest(text,tape,i,aligned=lead==0) for i in range(3)]
            prices = tuple(p.bits for p in plans)
            assert version(prices,'L')==k
            plan = plans[band_of(k)]
            assert plan.bits==bits and route_peak(text,raw,plan)==lead
            assert len(stream(k,plan.segments))==bits
            path = OUT/f'{tag}-{label}.png'
            path.write_bytes(render(text,raw,'L',k,plan.segments))
            path.with_suffix('.segments').write_text(''.join(
                f'{e} {m} {w.hex()}\n' for e,m,w in plan.segments),encoding='ascii')
            print(len(text),'cells',label,prices,'peak',lead,f'{k}-L verified')
        print(tag,'aligned overflow',x-capacity(v-1,'L'),'saving',x-y,'bits')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check()
