"""Minimum extra bytes for saving a version at every possible destination."""
from pathlib import Path

from cuts import proofs
from earliest import CASES, lead
from emit import render, stream
from optimize import HEADER, Plan, band_of, capacity, solve
from paired import declared
from transfer_floor import window

OUT = Path('out/gap-versions')


def price(plan,j,digits):
    return plan.bits+HEADER[1][j]+(10*digits+2)//3


def extend(plan,n,b):
    return Plan(price(plan,b,n),plan.segments+((plan.segments[-1][0],1,b'0'*n),))


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    text,data,*_ = CASES[0]
    text,raw = 'Ą'+text,b'\xc0'+bytes.fromhex(data)
    assert (len(text),len(raw))==(43,81)
    old = [solve(text,raw,j) for j in range(3)]
    fresh = [declared(text,raw,j) for j in range(3)]
    assert tuple(r['bits'] for r in proofs(text,raw))==tuple(p.bits for p in old)==(1381,1517,1561)
    assert window((text,raw))[0]=={(0,0):(1349,1485,1541)}
    assert tuple(p.bits for p in fresh)==(1349,1485,1541)
    for p in fresh:
        lead(text,p)
    logs = ['level,previous,paired,digits,scalars,bytes,previous_bits,previous_at_destination,paired_bits,spare']
    for level,lo in zip('LMQH',(8,9,12,14),strict=True):
        for v in range(lo,40):
            j,k = band_of(v),band_of(v+1)
            cap = capacity(v,level)
            digits = 3*(cap-old[j].bits-HEADER[1][j])//10+1
            assert digits>=6
            t,r = text+'0'*digits,raw+b'0'*digits
            assert len(r)-len(t)==38
            x,y = extend(old[k],digits,k),extend(fresh[j],digits,j)
            previous = price(old[j],j,digits)
            assert y.bits<=cap<previous and x.bits<=capacity(v+1,level)
            assert previous-y.bits==(32,32,20)[j]
            assert all(price(fresh[band_of(i)],band_of(i),digits)>capacity(i,level)
                       for i in range(1,v))
            for tag,ver,p in (('previous',v+1,x),('paired',v,y)):
                assert len(stream(ver,p.segments))==p.bits
                image = render(t,r,level,ver,p.segments)
                if v in (lo,9,26,39):
                    f = OUT/f'{v}-{level}-{tag}'
                    f.with_suffix('.png').write_bytes(image)
                    f.with_suffix('.txt').write_text(t+'\n'+r.hex()+'\n'+''.join(
                        f'{e} {m} {w.hex()}\n' for e,m,w in p.segments))
            logs.append(f'{level},{v+1},{v},{digits},{len(t)},{len(r)},{x.bits},{previous},{y.bits},{cap-y.bits}')
            print(logs[-1],flush=True)
    assert len(logs)==118
    Path('out/gap-versions.csv').write_text('\n'.join(logs)+'\n')
    print('117 reductions, 234 QR symbols passed both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
