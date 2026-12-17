"""Maximum saving through 50 excess bytes at lead two or more. See GAP_MULTI.md."""
from collections import defaultdict, deque
from itertools import groupby
from pathlib import Path
from subprocess import run

import multi_lead
from cuts import factors
from earliest_dp import INF, copy
from emit import render, stream
from optimize import HEADER, Plan, capacity, solve
from paired import SAVINGS, can_improve, declared
from short_lead import END, INITIAL, expanded, peak, words
from transfer_floor import window

TMP = Path('.tmp/gap-multi')
OUT = Path('out/gap-multi')
CAP = 50
BOUND = ((-22,18,56,78,109,131),(-10,32,74,98,132,156),(-18,26,70,95,132,156))
SINGLE = ((222,234,246,258,270,281),(240,252,264,276,288,300),(240,252,264,276,288,300))


def catalogue():
    TMP.mkdir(parents=True,exist_ok=True)
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous


def corridor():
    binary = TMP/'walk'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'gap_multi.cpp','-o',binary],check=True)
    path = TMP/'edges.txt'
    run([binary,str(CAP),'53','24',TMP,'gap_potential.txt',path],check=True)
    return read_edges(path)


def read_edges(path):
    edges = defaultdict(set)
    for line in path.read_text().splitlines():
        nums = iter(map(int,line.split()))
        def vertex():
            n,p = next(nums),next(nums)
            return p,''.join(chr(next(nums)) for _ in range(n-1))
        v,u = vertex(),vertex()
        c,e,m = nums
        assert c and len(v[1])<=2 and len(u[1])<=2
        edges[v].add((u,(chr(c),e,m)))
    assert len(edges)==108 and sum(map(len,edges.values()))==323
    lifted = words(edges)
    assert len(lifted)==110 and sum(map(len,lifted.values()))==638
    print('Restored words',sum(map(len,lifted.values())),'maximum lead',2,flush=True)
    return lifted


def maxima(edges,b):
    """First maximize copy minus paired, then prefer shorter witnesses."""
    first = b'\xa1\xb1'
    x,h = copy(((0,0,0),),'”',first,b)
    y = 25+HEADER[13][b]
    rows = [{} for _ in range(CAP+1)]
    rows[1][INITIAL,15,13,h,False] = x-y,-1,-y,'”',first,((15,13,first),)
    ends = {}
    for k in range(1,CAP+1):
        todo = deque(rows[k])
        while todo:
            v,a,old,h,multi = key = todo.popleft()
            score,negsize,negy,t,r,trace = rows[k][key]
            if v==END:
                if multi:
                    ends[k] = max(rows[k][key],ends.get(k,(-INF,)))
                continue
            for u,c,e,m,w in edges.get(v,()):
                n = k+len(w)-1
                if n>CAP:
                    continue
                body = 8*len(w) if m==4 else 13
                pay = body+12*(a!=e)+HEADER[m][b]*((a,old)!=(e,m))
                add,g = copy(h,c,w,b)
                key = u,e,m,g,multi or len(u[1])>=2
                value = score+add-pay,negsize-1,negy-pay,t+c,r+w,trace+((e,m,w),)
                if value>rows[n].get(key,(-INF,)):
                    rows[n][key] = value
                    if n==k:
                        todo.append(key)
        rows[k].clear()
    assert sorted(ends)==list(range(45,CAP+1))
    for k,row in sorted(ends.items()):
        expected = BOUND[b][k-45]
        assert row[0]+12==expected
        assert all(v[0]+24<=expected for h,v in ends.items() if h<k)
    print('Width',b,'interior',tuple(ends[k][0] for k in sorted(ends)),
          'with exterior',BOUND[b],flush=True)
    return ends


def witness(k,b,row):
    score,negsize,negy,t,r,trace = row
    text,raw = 'Ą'+t,b'\xc0'+r
    assert len(text)==1-negsize and len(raw)-len(text)==k
    trace = ((15,4,b'\xc0'),)+trace
    segments = tuple((e,m,b''.join(w for _,_,w in group))
        for (e,m),group in groupby(trace,lambda z:z[:2]))
    y = Plan(-negy+HEADER[4][b]+8,segments)
    assert peak(text,y)==2
    x = solve(text,raw,b)
    assert x.bits-y.bits==score+12==BOUND[b][k-45]
    [(guess,chain)] = factors(text,raw,True)
    assert not guess and expanded(chain,b)==x.bits
    if k>=46:
        assert declared(text,raw,b).bits==y.bits
        assert window((text,raw))[0][0,0][b]==y.bits
    # At narrow widths both calculated prices exceed 9-L. Replay the
    # same words with the longer count fields at 15-L.
    level,a,z = ('L',27,27) if b==2 else ('L',15,15)
    if b==1 and k==46:
        level,a,z = 'Q',16,15
    if b==1 and k>=48:
        level,a,z = 'H',19,18
    if a!=z:
        assert y.bits<=capacity(z,level)<x.bits<=capacity(a,level)
        assert solve(text,raw,0).bits>capacity(9,level)
        assert declared(text,raw,0).bits>capacity(9,level)
        assert y.bits>capacity(z-1,level)
    print('K',k,'scalars',len(text),'bytes',len(raw),'prices',x.bits,y.bits,flush=True)
    for name,plan,version in (('previous',x,a),('paired',y,z)):
        assert len(stream((9,15,27)[b],plan.segments))==plan.bits
        png = render(text,raw,level,version,plan.segments)
        dest = OUT/f'k{k}-b{b}-{name}'
        dest.with_suffix('.png').write_bytes(png)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in plan.segments))
        print(name,version,level,len(stream(version,plan.segments)),'both readers passed')


def compare(b):
    from gap_savings import intervals
    rows = intervals(b,CAP)
    for k in range(45,CAP+1):
        best,h = max((z[0]+(12 if h==k else 24),h) for h,z in rows.items() if h<=k)
        assert best==SINGLE[b][k-45]>BOUND[b][k-45]
        assert h==k or (b==0 and k>=49 and h==k-1)
        _,t,r,_ = rows[h]
        suffix = 'é' if h<k else ''
        text,raw = 'Ą'+t+suffix,b'\xc0'+r+suffix.encode()
        assert len(raw)-len(text)==k
        x,y = solve(text,raw,b),declared(text,raw,b)
        assert x.bits-y.bits==best and peak(text,y)==1
        assert SAVINGS[b][k-38]==best
        assert can_improve(text,raw,b,x,y.bits)
        assert not can_improve(text,raw,b,x,y.bits-1)
        print('Single lead',b,k,'prices',x.bits,y.bits,'gain',best,flush=True)


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(parents=True,exist_ok=True)
    catalogue()
    edges = corridor()
    for b in range(3):
        for k,row in sorted(maxima(edges,b).items()):
            witness(k,b,row)
        compare(b)


if __name__=='__main__':
    verify()
