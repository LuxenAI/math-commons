"""Sharp divergence prices at every raw-byte length and every scalar length."""
from functools import cache
from pathlib import Path
from subprocess import run

from boundary_example import build
from earliest import lead
from earliest_dp import END, START, graph
from emit import COUNT_BITS, render, stream
from joint_floor import whole
import multi_lead
from optimize import HEADER, Plan, band_of, capacity
from orbit import version

BASE = (1094,1168,1218)
OUT = Path('out/length-price')
TMP = Path('.tmp/length-price')
seed = cache(build)


def price(n,j,raw=True):
    """Minimum unpadded bits with a divergent boundary at this length."""
    d = n-(63 if raw else 33)
    if d<0:
        raise ValueError('Length below the divergence threshold')
    if d==0:
        return BASE[j]
    if d==(2 if raw else 1):
        return BASE[j]+16
    return BASE[j]+HEADER[1][j]+(10*d+2)//3


def witness(extra,duplicate=False):
    text,_,source = seed()
    plan = list(source)
    if duplicate:
        assert extra==0 and text[7]=='癸' and plan[4]==(20,4,b'\xa1')
        word = bytes.fromhex('e1a1')
        assert whole(20,word)=='癸'
        text = text[:7]+'癸'+text[7:]
        plan[4] = (20,4,b'\xa1'+word)
    elif extra:
        text+='0'*extra
        plan.append((26,1,b'0'*extra))
    segments = tuple(plan)
    raw = b''.join(x for e,m,x in segments)
    assert len(raw)==63+extra+2*duplicate and len(text)==33+extra+duplicate
    return text,raw,segments


def check_one():
    for j in range(3):
        # A one-lead interval cannot use packed words. Check the
        # exceptions to the 44/7 and 8-bit slopes by exact length.
        cap = BASE[j]+42
        first,edges,tail = graph(j,cap)
        assert first+tail[START]==BASE[j]
        for raw,low,extra in ((True,63,6),(False,33,4)):
            rows = [{} for _ in range(low+extra+1)]
            rows[2 if raw else 1][START] = first
            for k,row in enumerate(rows):
                for v,value in row.items():
                    for pay,u,c,x in edges.get(v,()):
                        assert u[1] in (4,8,13)
                        n = k+(len(x) if raw else 1)
                        if n>=len(rows) or value+pay+tail[u]>cap:
                            continue
                        rows[n][u] = min(rows[n].get(u,cap+1),value+pay)
            assert all(END not in row for row in rows[:low])
            for n in range(low,len(rows)):
                target = price(n,j,raw)
                assert target<=cap and rows[n].get(END,cap+1)>=target
            print(j,'bytes' if raw else 'scalars','interval excess through 42',
                  [row.get(END,cap+1)-BASE[j] if END in row else None for row in rows[low:]])
            # Past this point the nonpacked slope dominates even the
            # unrounded numeric extension plus a full header.
            if raw:
                assert (44*3-70)*(extra+1)>=21*HEADER[1][j]
            else:
                assert 14*(extra+1)>=3*HEADER[1][j]
        # For every exterior segment, one word already pays for the
        # difference between its header and a Numeric header.
        for mode,n,body3 in ((1,1,10),(2,1,15),(4,1,24),(8,2,39),(13,2,39)):
            assert 3*HEADER[mode][j]+body3>=3*HEADER[1][j]+10*n
        assert 30*19+7*14>=3*414-10*63+3*HEADER[1][j]
        assert 30*29+7*14>=3*414-10*33+3*HEADER[1][j]


def check_multiple():
    TMP.mkdir(exist_ok=True,parents=True)
    old = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = old
    binary = TMP/'nonpacked'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    assert 14+22==36
    run([binary,'14','22','nonpacked',TMP],check=True)
    print('At least 37 nonpacked scalars when the lead reaches two',flush=True)


def limits(v,level):
    j = band_of(v)
    cap = capacity(v,level)
    if cap<BASE[j]:
        return None
    digits = max(0,3*(cap-BASE[j]-HEADER[1][j])//10)
    assert digits < (1<<COUNT_BITS[1][j])
    # Test separately for the small nonmonotone exception.
    r = max(63+digits,65 if cap>=BASE[j]+16 else 0)
    s = max(33+digits,34 if cap>=BASE[j]+16 else 0)
    assert price(r,j)<=cap<price(r+1,j)
    assert price(s,j,False)<=cap<price(s+1,j,False)
    assert (r,s)==(63+digits,33+digits) and digits>=3
    return digits


def check_examples():
    OUT.mkdir(exist_ok=True,parents=True)
    for k in (0,1,2,3,4,5,6,7,-1):
        text,raw,segments = witness(max(0,k),k==-1)
        costs = tuple(len(stream(v,segments)) for v in (1,10,27))
        lead(text,Plan(costs[0],segments))
        for j,z in enumerate(costs):
            if k!=2:
                assert price(len(raw),j)==z
            if k!=1:
                assert price(len(text),j,False)==z
        v = version(costs,'L')
        png = render(text,raw,'L',v,segments)
        name = 'duplicate' if k<0 else f'plus-{k}'
        (OUT/(name+'.png')).write_bytes(png)
        (OUT/(name+'.txt')).write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in segments))
        print(name,len(text),len(raw),costs,v,'L both readers',flush=True)


def check_versions():
    OUT.mkdir(exist_ok=True,parents=True)
    rows = ['level,version,capacity,maximum_scalars,maximum_bytes,digits,price,spare']
    scans = 0
    for level in 'LMQH':
        for v in range(1,41):
            n = limits(v,level)
            cap = capacity(v,level)
            if n is None:
                rows.append(f'{level},{v},{cap},,,,,')
                continue
            text,raw,segments = witness(n)
            bits = len(stream(v,segments))
            assert price(len(raw),band_of(v))==bits==price(len(text),band_of(v),False)
            assert all(price(len(raw),band_of(i))>capacity(i,level) for i in range(1,v))
            png = render(text,raw,level,v,segments)
            (OUT/f'{v}-{level}.png').write_bytes(png)
            row = ','.join(map(str,(level,v,cap,len(text),len(raw),n,bits,cap-bits)))
            rows.append(row)
            scans+=1
            print(row,'both readers',flush=True)
    assert scans==127 and len(rows)==161
    Path('out/length-price.csv').write_text('\n'.join(rows)+'\n')
    print('All 160 capacities checked,',scans,'simultaneous maxima scanned')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    check_one()
    check_multiple()
    check_examples()
    check_versions()
