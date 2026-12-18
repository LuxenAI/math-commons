"""Construct and test the two five-version families in TRANSFER_FLOOR.md."""
from fractions import Fraction
from pathlib import Path

from cuts import proofs
from emit import stream
from optimize import capacity, certify, solve
from orbit import version
from paired import declared, first
from transfer_floor import test_inputs, transfer

OUT = Path('out/edge')


def sample(case, n):
    return tuple(x + y*n + z for x,y,z in zip(*case))


def price(table, n, shifted):
    if shifted:
        return table.price(n)
    k = (0,0)
    return tuple(a+(n-1)*b+c for a,b,c in zip(
        table.start[k],table.repeat[k][k],table.finish[k]))


def routes(case, table, last):
    t,r = sample(case, 6)
    for shifted,solver in enumerate((solve,declared)):
        for band,v in enumerate((1,10,27)):
            parts = solver(t,r,band).segments
            head = len(case[0][1])
            i = next(k for k in range(len(parts))
                     if sum(len(x) for e,m,x in parts[:k]) == head)
            j = next(k for k in range(i+1,len(parts)+1)
                     if sum(len(x) for e,m,x in parts[i:k]) == len(case[1][1]))
            core = parts[i:j]
            tail = i+6*len(core)
            assert core*6 == parts[i:tail]
            assert core[0][0] not in (parts[i-1][0],core[-1][0])
            assert parts[tail][0] not in (parts[i-1][0],core[-1][0])
            for n in range(last+1):
                plan = parts[:i]+core*n+parts[tail:]
                assert b''.join(x for e,m,x in plan)==sample(case,n)[1]
                assert len(stream(v,plan)) == price(table,n,shifted)[band]


def audit(name,case,table,n,level,x,y,folder=OUT,packing=True):
    t,r = sample(case,n)
    p,q = (price(table,n,k) for k in (0,1))
    if packing:
        assert p == tuple(z['bits'] for z in proofs(t,r))
    assert p == tuple(solve(t,r,b).bits for b in range(3))
    assert q == tuple(declared(t,r,b).bits for b in range(3))
    prefix = f'{name}-{n}-{level}'
    for label,emitter,v,values in [('previous',certify,x,p),('paired',first,y,q)]:
        actual,plan,png = emitter(t,r,level)
        bits = values[(v>=10)+(v>=27)]
        assert (actual,plan.bits)==(v,bits)
        assert all(values[(w>=10)+(w>=27)]>capacity(w,level) for w in range(1,v))
        assert bits <= capacity(v,level)
        out = folder/f'{prefix}-{label}'
        out.with_suffix('.png').write_bytes(png)
        out.with_suffix('.txt').write_text(t+'\n'+r.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
        print(prefix,label,'scalars',len(t),'bytes',len(r),'price',values,
              'version',v,'bits',bits,'spare',capacity(v,level)-bits,
              'previous capacity',capacity(v-1,level),'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    best = []
    for name,case in zip('AB',test_inputs(),strict=True):
        table = transfer(*case)
        assert table.repeat=={(0,0):{(0,0):(231,246,258)},(1,0):{(1,0):(184,198,210)}}
        assert all(a>b for a,b in zip(price(table,1,0),price(table,1,1)))
        assert price(table,0,0)==tuple(p['bits'] for p in proofs(*sample(case,0)))
        last = 1+(capacity(40,'L')-table.zero[2])//210
        assert all(price(table,last,k)[2]>capacity(40,'L') for k in (0,1))
        routes(case,table,last)
        for level in 'LMQH':
            trials = []
            for n in range(last):
                x,y = (version(price(table,n,k),level) for k in (0,1))
                if x:
                    assert y and y<=x
                    trials.append((1-Fraction(17+4*y,17+4*x)**2,n,x,y))
            fraction,n,x,y = max(trials)
            audit(name,case,table,n,level,x,y)
            best.append((fraction,name,n,level,x,y))
            print('Largest grid saving',name,level,f'{100*float(fraction):.5f}%',
                  'out of',len(trials),'comparisons',flush=True)
    assert max(best)==(1-Fraction(117,137)**2,'A',42,'L',30,25)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
