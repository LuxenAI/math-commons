"""Attainment tests for ROUND_PRICE.md, including explicit two-reader symbols."""
from pathlib import Path

from emit import render, stream
from mappings import SHARED, HANZI, units
from optimize import capacity, certify

PAYLOAD = bytes.fromhex(
    'a4a1a1a1c1a4a1a1a1d1a4a1a1a1e1a4a1a1a1f1a4a1a1a1b8a4a1a1a1c8a4a1'
    'a1a1d8a4a1a1a1e8a4a1a1a1f8a4a1a1a1bca4a1a1a1cca4a1a1a1dca4a1a1a1'
    'eca4a1a1a7a4a1a1c3a1a1d3a1a1e3a1b0a1c0b1c1d19f')


def cost(c,x):
    assert x in units(c).values()
    return len(x)-1-int(len(x)==2 and x in (units(c).get(20),HANZI.get(c)))


def finish(q,payload,d):
    """Independently match the fixed text and raw bytes one word at a time."""
    paths={(q,0):[]}
    for i,b in enumerate(payload,1):
        c=bytes([b]).decode('cp1251')
        assert units(c)[22]==bytes([b])
        nxt={}
        for (r,spent),words in paths.items():
            z=r+bytes([b])
            for x in sorted(set(units(c).values())):
                if not z.startswith(x):
                    continue
                price=spent+cost(c,x)
                rest=z[len(x):]
                if price<=d and bool(rest)==(i<len(payload)):
                    nxt[rest,price]=words+[x]
        paths=nxt
    assert min(price for _,price in paths)==d
    words=paths[b'',d]
    assert b''.join(words)==q+payload
    return words


def local():
    cases=[
        (2,87,87,'b7a1a1','·　”','b7 a1a1 a1',PAYLOAD),
        (3,10,15,'b77da7','·','b7',bytes.fromhex('7dc0887dd0887da37d817db1c1d19f')),
        (3,15,15,'b78ba7','·','b7',bytes.fromhex('8bc0888bd0888ba38b818bb0c0d08f')),
        (4,10,10,'b7a7a7','·','b7',bytes.fromhex('a7c088a7d088a7a3c2bb')),
        (5,9,9,'b7a1a7','·”','b7 a1',bytes.fromhex('c088a7d088a7a3c2bb'))]
    for d,m,total,entry,shared,base,tail in cases:
        q=bytes.fromhex(entry)
        for c,hexword in zip(shared,base.split(),strict=True):
            x=bytes.fromhex(hexword)
            assert not cost(c,x)
            z=q+SHARED[c]
            assert z.startswith(x)
            q=z[len(x):]
            assert q
        assert sum(b>=128 for b in tail)==m and len(tail)==total
        finish(q,tail,d)
        print('d',d,'queue',q.hex(),'non-ASCII',m,'total',total,'tail',tail.hex())


def pack(segments):
    parts=[]
    for e,m,w in segments:
        if parts and parts[-1][:2]==(e,m):
            _,_,prev=parts.pop()
            w=prev+w
        parts.append((e,m,w))
    return parts


def physical():
    folder=Path('out/round')
    folder.mkdir(exist_ok=True,parents=True)
    prefix='”±‘ĄˇĄĄ·　”'
    text=prefix+PAYLOAD.decode('cp1251')
    pages=(30,29,28,12,4,4,12,30,30,30)
    words=list(map(bytes.fromhex,'a1 b1 a1 c0 a1 a5 a1 b7 a1a1 a1'.split()))
    body=[]
    q=b''
    for e,c,x in zip(pages,prefix,words,strict=True):
        y=SHARED[c] if e==30 else units(c)[e]
        body.append((e,13 if e==30 else 4,y))
        assert (q+y).startswith(x) and not cost(c,x)
        q=(q+y)[len(x):]
        assert q
    assert q==bytes.fromhex('a4a1a1a1b1')
    words.extend(finish(q,PAYLOAD,2))
    expanded=pack(body+[(22,4,PAYLOAD)])
    raw=b''.join(w for _,_,w in expanded)
    assert b''.join(words)==raw
    base=pack((min(e for e,w in units(c).items() if w==x),4,x)
              for c,x in zip(text,words,strict=True))
    for name,spelling,version,bits in [('base',base,12,2904),('expanded',expanded,6,1012)]:
        v=next(v for v in range(1,41) if len(stream(v,spelling))<=capacity(v,'L'))
        assert (v,len(stream(v,spelling)))==(version,bits)
        png=render(text,raw,'L',v,spelling)
        (folder/f'{name}.png').write_bytes(png)
        print(name,'explicit',bits,'version',v,'two readers checked')
    for flag,name,version,bits in [(False,'base',11,2340),(True,'expanded',6,937)]:
        v,plan,png=certify(text,raw,'L',flag)
        assert (v,plan.bits)==(version,bits)
        (folder/f'{name}-optimal.png').write_bytes(png)
        print(name,'optimized',plan.bits,'version',v,'two readers checked')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    local()
    physical()
