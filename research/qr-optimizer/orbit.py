"""Reader-compatible QR family with shifted character boundaries. See PAIRED.md."""
from pathlib import Path

from cuts import proofs
from emit import stream
from optimize import capacity, certify, solve
from paired import declared, first

OUT = Path('out/orbit')
HEAD = '€”±÷≤●♂｡'
BLOCK = '癸癸帷帷帷癸'
TAIL = '癸聖邹梨鞜娃坤壑陪ﾅ翡醵囑骖跟躲ｶ羝嘶驼邯漯崖豈比亥'


def example(n):
    if n<0:
        raise ValueError
    text = HEAD+BLOCK*n+TAIL
    raw = bytes.fromhex('80a1b1a1c0a1c2a1dca1f1a1e1a1'+'b9efe1a1e1a19be7e1a1e1a1'*n+
                        'e1a190b9d7de979ce8dfcddec0a4dbd6c5e3c5f4e4f5b69a96e6eeb8fab6'
                        'e3b6e3b69a7ccdd5baaae4f0d1c2e6af94e4baa5')
    assert (len(text),len(raw))==(34+6*n,64+12*n)
    return text,raw


def old(n):
    return (790+231*n,844+246*n,864+258*n) if n else (796,850,870)


def shifted(n):
    return 1126+184*n,1208+198*n,1258+210*n


def price(n):
    return tuple(map(min,old(n),shifted(n)))


def version(prices,level):
    return next((v for v in range(1,41)
                 if prices[(v>=10)+(v>=27)]<=capacity(v,level)),None)


def limits():
    for level in 'LMQH':
        cap = capacity(40,level)
        before,after = (cap-864)//258,(cap-1258)//210
        assert old(before)[2] <= cap < old(before+1)[2]
        assert price(after)[2] <= cap < price(after+1)[2]
        print('Version 40',level,'capacity',cap,'repeat maximum',before,'to',after,flush=True)
        yield after,level


def audit(n,level):
    text,raw = example(n)
    base = tuple(solve(text,raw,b).bits for b in range(3))
    fresh = tuple(declared(text,raw,b).bits for b in range(3))
    assert base == tuple(p['bits'] for p in proofs(text,raw)) == old(n)
    assert fresh == price(n)
    v0,v1 = version(base,level),version(fresh,level)
    tag = f'{n}-{level}'
    if v0:
        v,plan,png = certify(text,raw,level)
        assert v == v0 and plan.bits == base[(v>=10)+(v>=27)]
        (OUT/f'{tag}-previous.png').write_bytes(png)
    v,plan,png = first(text,raw,level)
    assert v == v1 and plan.bits == fresh[(v>=10)+(v>=27)]
    assert b''.join(x for e,m,x in plan.segments)==raw
    (OUT/f'{tag}-paired.png').write_bytes(png)
    (OUT/f'{tag}.txt').write_text(text+'\n'+raw.hex()+'\n'+
                                 ''.join(f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
    print('n',n,level,'previous',base,'declared',fresh,'versions',v0,v1,
          'scalars',len(text),'bytes',len(raw),'both readers',flush=True)


def repetitions():
    # Both prices have explicit repeatable segments. Check their joins
    # and prices at every band for each physically relevant n.
    from joint_floor import bounds
    text,raw = example(10)
    for b,v in enumerate((1,10,27)):
        for shifted_route in (False,True):
            plan = declared(text,raw,b) if shifted_route else solve(text,raw,b)
            head = 6 if shifted_route else 3
            segs = plan.segments
            core = segs[head:head+6]
            assert core*9 == segs[head:head+54]
            assert core[0][0]==29 and core[-1][0]==20 and segs[head-1][0]==20
            assert segs[head+54][0]==29
            for n in range(1,108):
                rebuilt = segs[:head]+core*(n-1)+segs[head+54:]
                assert b''.join(blob for _,_,blob in rebuilt)==example(n)[1]
                expected = shifted(n) if shifted_route else old(n)
                assert len(stream(v,rebuilt)) == expected[b]
                assert price(n)==bounds(n)
    print('Both constructions checked at all three widths through 107 repetitions',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    repetitions()
    for row in [(0,'M'),(7,'Q'),(8,'Q'),(9,'M'),(17,'L'),(34,'M'),(45,'L'),(49,'L'),*limits()]:
        audit(*row)
    for n in range(107):
        for level in 'LMQH':
            v0,v1 = version(old(n),level),version(price(n),level)
            if v0:
                assert v1 and v1<=v0
                assert 117**2*(17+4*v0)**2<=133**2*(17+4*v1)**2
    print('The largest relative grid improvement in this family is 133 to 117',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
