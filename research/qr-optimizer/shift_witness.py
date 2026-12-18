"""A complete QR pair attaining the Shift JIS crossing prices."""
from pathlib import Path

from emit import render, stream
from mappings import units, SHARED
from optimize import capacity, certify
from projection import floor
from round_witness import cost, pack


def example(compact=False, *, shorter=False, high=False, grouped=False):
    assert compact+shorter+high+grouped<=1
    prefix='ظｸпЅø§áĽÃļˇмĻĒјГķ·'
    tail='ﾜﾄｻ区ｳ蟆廿ﾄｻ区ｳ尓鬮ｻ区ｳ尓髻区ｳ尓韋泛戊蟠戊崕蛻列胥ｽ'
    suffix='НЭ葸ľ'
    pages=(26,26,29,7,26,29,29,21,6,6,6,7,26,15,7,7,6,30)
    first='d8 b8 ef bd b8 a7 e1 a5 c3 b8 a1 ec a8 a2 bc c3 b6 b7 '
    if compact:
        prefix='ظøÃøΓε该х该§ηžÃˇмĻЧјГѓ·'
        pages=(26,)*4+(9,)*2+(29,)*5+(12,26,6,7,26)+(7,)*4+(30,)
        first='d8 b8 c3 b8 c3 83c3 b8c3 e5 b8c3 a7 e7 b8 c3 a1 ec a6 c7 bc c3 83 b7 '
    if shorter:
        prefix='ˇŚغุ÷àøøÃ粪ψّأƒ·ـĻЧјГѓ·'
        pages=(29,15)+(26,)*3+(3,)*3+(26,29,29)+(24,)*5+(26,)+(7,)*4+(30,)
        first='a1 a6 da d8 ba e0 b8 b8 c3 b7e0 f8 f8 c3 83 b7 e0 a6 d7 f8 c3 83 b7 '
    if high:
        prefix='”š禳çĻГأ§幕坐ÃˇмФЛЧјГѓ·'
        pages=(28,)+(26,)*4+(29,24)+(29,)*3+(26,4)+(7,)*7+(30,)
        first='a1 a8 c5a1 e7 a6 b3 c3 a7 c4bb a7a4 c3 a1 ec c4 bb d7 f8 c3 83 b7 '
    if grouped:
        prefix='ÃƒÆ槌éГ¨戍丑§ΚůłóˇмĻĒų³ó·'
        pages=(26,26,3)+(29,)*8+(4,)*4+(7,26)+(15,)*4+(30,)
        first='c3 83 c6 92c6 e9 b3 a8 a6a7 a4a1 a7 ca f9 b3 f3 a1 ec a6 aa f9 b3 f3 b7 '
    words=list(map(bytes.fromhex,(first+
        'dc c4 bb c7f8 b3 f3a1 a4dc c4 bb 8be6 b3 e5b093 f9c4 bb 8be6 b3 '
        '9b95 e9abbb 8be6 b3 9b95 e99f8b e6b39b 95e8 e89fa0 95e8 e5b495 '
        'e89bbb e58897 f1e3 efbdbd cd dd dfc4 be').split()))
    text=prefix+tail+suffix
    labels=pages+(20,)*len(tail)+(7,7,29,26)
    q=b''
    expanded=[]
    spent=0
    last=len(prefix)+len(tail)-1
    for i,(c,e,x) in enumerate(zip(text,labels,words,strict=True)):
        y=SHARED[c] if e==30 else units(c)[e]
        native=e==30 or (high and 7<=i<10)
        expanded.append((e,13 if native else 4,y))
        if i==len(prefix):
            assert q.hex()=='dcc4bbc7f8b3f3a1a4'
        if len(prefix)<=i<=last:
            spent+=cost(c,x)
        if i<last:
            assert (q+y).startswith(x),(i,c,e,q.hex(),y.hex(),x.hex())
            q=(q+y)[len(x):]
        elif i==last:
            assert (q,y,x)==(b'\xef',b'\xbd',b'\xef\xbd\xbd')
            q=x[len(q+y):]
        else:
            assert (q+x).startswith(y)
            q=(q+x)[len(y):]
        assert bool(q)==(i<len(text)-1)
    assert spent==20 and len(tail)==31
    base=pack((min(e for e,w in units(c).items() if w==x),4,x)
              for c,x in zip(text,words,strict=True))
    raw=b''.join(words)
    assert b''.join(y for _,_,y in expanded)==raw
    start=pack(expanded[:len(prefix)])
    stop=pack(expanded[last+1:])
    data=tail.encode('shift_jis')
    assert len(data)==51
    narrow=[(20,4,data[:30]),(20,8,data[30:50]),(20,4,data[50:])]
    wide=[(20,4,data)]
    return text,raw,base,start,narrow,wide,stop


def verify():
    text,raw,base,start,narrow,wide,stop=example()
    folder=Path('out/shift')
    folder.mkdir(exist_ok=True,parents=True)
    print(text,raw.hex(),len(text),'scalars',len(raw),'bytes',flush=True)
    for band,v in enumerate((8,10,27)):
        tail=narrow if band==0 else wide
        plan=start+tail+stop
        fee=len(stream(v,tail))
        assert fee==(426,440,440)[band]
        for name,spelling in [('matched-base',base),('direct',plan)]:
            (folder/f'v{v}-{name}.png').write_bytes(render(text,raw,'L',v,spelling))
        print('At',v,'Shift JIS',fee,'total',len(stream(v,plan)),'two readers passed')
    assert len(stream(6,start+narrow+stop))==floor(text,raw,0)==1075
    for level in 'LMQH':
        for flag,name in [(False,'base'),(True,'expanded')]:
            v,plan,png=certify(text,raw,level,flag)
            if level=='L':
                assert (v,plan.bits)==((6,1075) if flag else (8,1434))
            assert plan.bits<=capacity(v,level)
            (folder/f'{level}-{name}.png').write_bytes(png)
            print(level,name,v,plan.bits,'two readers passed',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
