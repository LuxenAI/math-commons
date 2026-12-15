"""Sharp header price with singleton Byte data and d at most one. See CLOSURE.md."""
from pathlib import Path

from cuts import factors, proofs
from mappings import HANZI, SHARED, units
from optimize import certify
from projection import floor


def closure():
    alphabet = {0xA1,0xA6,0xAE,0xB1,0xC0}
    seeds,steps = set(),set()
    for table in HANZI,SHARED:
        for c,y in table.items():
            row = units(c)
            assert len(y)==2 and min(y)>=128
            for x in set(row.values()):
                d = len(x)-1-(len(x)==2 and (x==row.get(20) or x==HANZI.get(c)))
                if len(x)==1 and y.startswith(x):
                    seeds.add(y[1])
                    assert y[1] in alphabet and c!='·'
                if d or x[0] not in alphabet:
                    continue
                assert c!='·'
                if x!=y:
                    assert set(y)<=alphabet
                    steps.add((x.hex(),y.hex()))
    assert seeds=={0xA6,0xAE,0xB1}
    assert steps=={('a1','a1a6'),('a1','a1ae'),('a1','a1b1'),('b1','a1c0')}
    print('Hanzi-only queue closure',sorted(steps))


def witness():
    # Ordinary Hanzi, ISO-8859-2, shared Hanzi, ISO-8859-4, Windows-1251.
    chunks = [(29,13,'”±'),(4,4,'ˇĄ'),(30,13,'·\u3000'),(6,4,'ĪĄĄĻĄĄĶĄĄ'),
              (22,4,'гЎ°ЎА±БСџ')]
    text = ''.join(s for _,_,s in chunks)
    raw = bytes.fromhex('a1b1a1c0b7a1a1a4a1a1cfa1a1a6a1a1d3a1a1e3a1b0a1c0b1c1d19f')
    expected = []
    words = []
    for e,m,s in chunks:
        def spelling(c):
            if m==13:
                return (HANZI if e==29 else SHARED)[c]
            y = units(c)[e]
            assert len(y)==1
            return y
        data = list(map(spelling,s))
        words.extend(data)
        expected.append((e,m,b''.join(data)))
    assert len(text)==24 and b''.join(words)==raw
    headers = sum(12+(16 if m==13 else 12) for _,m,_ in chunks)
    assert headers==128
    [(_,base)] = factors(text,raw,False)
    q = b''
    d = 0
    for i,(c,y,(x,_)) in enumerate(zip(text,words,base,strict=True)):
        assert (q+y).startswith(x)
        q = (q+y)[len(x):]
        assert bool(q)==(i+1<len(text))
        d += len(x)-1-(len(x)==2 and (x==units(c).get(20) or x==HANZI.get(c)))
    assert d==1 and '·' in chunks[2][2]
    assert [p['bits'] for p in proofs(text,raw,False)][0]==584
    assert floor(text,raw,0)==340==headers+4*13+20*8
    out = Path('out/closure')
    out.mkdir(parents=True,exist_ok=True)
    for level,v,w in [('L',4,3),('M',5,3),('Q',6,4),('H',8,5)]:
        bv,b,bpng = certify(text,raw,level,False)
        ev,e,epng = certify(text,raw,level,True)
        assert (bv,ev,b.bits,e.bits)==(v,w,584,340)
        assert list(e.segments)==expected
        (out/f'{level}-base.png').write_bytes(bpng)
        (out/f'{level}-expanded.png').write_bytes(epng)
        print(level,v,w,b.bits,e.bits,headers,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    closure()
    witness()
