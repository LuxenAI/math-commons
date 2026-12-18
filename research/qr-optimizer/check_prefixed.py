"""Sharp savings on five fixed Latin-1 prefix inputs. See PREFIXED.md."""
from pathlib import Path

import earliest
import first_version
import orbit
import prefixed
from emit import stream
from joint_floor import whole
from optimize import band_of,capacity,solve
from paired import declared,first
from projection import js
from transfer_floor import window

OUT = Path('out/prefixed')
T,R = orbit.example(17)
CASES = (
    ('L',8,'crème brûlée',first_version.CASES[0][4:6],1550),
    ('M',9,'mañana ',first_version.CASES[1][4:6],1456),
    ('Q',12,'jardín',earliest.CASES[3][:2],1644),
    ('H',14,'leçon',first_version.CASES[3][4:6],1575),
    ('H',26,'crème brûlée au café noir ',(T[1:],R[1:].hex()),4762),
)


def bounds(text,raw,n):
    """All possible first ECI offsets, including no ECI."""
    assert js(text,raw)['implicit'] is None
    assert whole(3,raw[:n+1])==text[:n]+'¡' and text[n]=='”'
    rows = []
    for i in range(n+1):
        if i:
            assert whole(3,raw[:i])==text[:i]
        # Every matching prefix consumes at least one raw byte per scalar.
        prefixes = [(0,(0,0,0))] if not i else [
            (j,tuple(z)) for j in range(i+1)
            if (z:=js(text[:j],raw[:i])['implicit']) is not None]
        for j,cost in prefixes:
            ends,_ = window((text,raw[i:]),(i,j))
            if (0,0) in ends:
                total = tuple(a+b for a,b in zip(cost,ends[0,0],strict=True))
                rows.append((i,j,total))
    assert rows[0][:2]==(0,0)
    print('Viable starts and total costs',rows,flush=True)
    return tuple(min(row[2][b] for row in rows) for b in range(3))


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    for e,v,p,(t,h),want in CASES:
        text,raw = p+t,p.encode('latin1')+bytes.fromhex(h)
        print(e,repr(p),len(text),'scalars',len(raw),'bytes',flush=True)
        lower = bounds(text,raw,len(p))
        x = tuple(solve(text,raw,b).bits for b in range(3))
        y = tuple(declared(text,raw,b).bits for b in range(3))
        old = tuple(map(min,x,y))
        print('Expanded',x,'declared',y,'all first declarations',lower,flush=True)
        assert old[band_of(v)]==want+12 and lower[band_of(v)]==want
        z = tuple(prefixed.extension(text,raw,b).bits for b in range(3))
        assert z==lower
        print('Extension prices',z,flush=True)
        a,b = first(text,raw,e),prefixed.first(text,raw,e)
        for name,(version,plan,png),prices,expected in (
                ('previous',a,old,v+(2 if v==26 else 1)),('prefixed',b,lower,v)):
            assert version==expected
            assert plan.bits==len(stream(version,plan.segments))==prices[band_of(version)]
            assert all(prices[band_of(k)]>capacity(k,e) for k in range(1,version))
            assert plan.bits<=capacity(version,e)
            assert b''.join(w for _,_,w in plan.segments)==raw
            out = OUT/f'{v}-{e}-{name}'
            out.with_suffix('.png').write_bytes(png)
            out.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
                f'{page} {mode} {w.hex()}\n' for page,mode,w in plan.segments))
            print(e,name,version,plan.bits,'spare',capacity(version,e)-plan.bits,
                  'both readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
