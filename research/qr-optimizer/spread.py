"""Exact minimum divergence price at a fixed byte-minus-scalar difference."""
from collections import defaultdict
from heapq import heappop, heappush
from pathlib import Path
from subprocess import run

from block_floor import catalogue
from earliest import lead
from joint_floor import whole
from earliest_dp import END, START, INF, moves
from emit import COUNT_BITS, render, stream
from length_price import BASE, seed
import multi_lead
from optimize import HEADER, Plan, capacity, band_of

TMP = Path('.tmp/spread')
OUT = Path('out/spread')
# F and R for the meet after a crossing edge.
LIMITS = ((1120,1336),(1235,1479),(1300,1564))


def bits(k,j):
    if k<30:
        raise ValueError('At least 30 extra bytes are necessary')
    d=k-30
    return BASE[j]+min(16*d, HEADER[4][j]+8*(d+(d+2)//3))


def shortest(k,j):
    """Price at the fewest possible scalars for this difference."""
    d = k-30
    return bits(k,j) if d<=1 else BASE[j]+HEADER[4][j]+8*(d+(d+2)//3)


def deficit():
    """Dijkstra with word charges 4 minus raw word length."""
    least = {START:2}
    todo = [(2,START)]
    while todo:
        cost,v = heappop(todo)
        if cost!=least[v]:
            continue
        if v==END:
            assert cost==69
            print('One lead, minimum 4m - n',cost,flush=True)
            return
        a,h,p,q = v
        for c,e,m,x,r,t in moves(a if p else 0,p,q):
            u = e,m,r,t
            assert 1<=len(x)<=3
            value = cost+4-len(x)
            if value<least.get(u,INF):
                least[u] = value
                heappush(todo,(value,u))
    raise AssertionError('No path to alignment')


def frontier(j,low,cap,scale,per_gap,per_scalar):
    """Minimize the adjusted charge by both lengths through a fixed ceiling."""
    initial = scale*(12+HEADER[13][j]+13)-per_gap-per_scalar
    least = {START:initial}
    edges,back = defaultdict(list),defaultdict(list)
    todo = [(initial,START)]
    while todo:
        cost,v = heappop(todo)
        if cost!=least[v] or v==END:
            continue
        a,h,p,q = v
        for c,e,m,x,r,t in moves(a if p else 0,p,q):
            u = e,m,r,t
            step = len(x)-1
            price = 12*(a!=e)+HEADER[m][j]*((e,m)!=(a,h))+(8*len(x) if m==4 else 13)
            fee = scale*price-per_gap*step-per_scalar
            assert fee>=1 and m in (4,8,13)
            if cost+fee>cap:
                continue
            edges[v].append((u,fee,step))
            back[u].append((v,fee))
            if cost+fee<least.get(u,INF):
                least[u] = cost+fee
                heappush(todo,(cost+fee,u))
    assert least[END]==low
    suffix = {END:0}
    todo = [(0,END)]
    while todo:
        cost,v = heappop(todo)
        if cost!=suffix[v]:
            continue
        for u,fee in back.get(v,()):
            if cost+fee<suffix.get(u,INF):
                suffix[u] = cost+fee
                heappush(todo,(cost+fee,u))

    best = {(START,1,1):initial}
    todo = [(initial,START,1,1)]
    ends = {}
    while todo:
        cost,v,k,t = heappop(todo)
        if best[v,k,t]!=cost:
            continue
        if v==END:
            ends[k,t] = cost-low
            continue
        for u,fee,step in edges.get(v,()):
            value = cost+fee
            if value+suffix.get(u,INF)>cap:
                continue
            if value<best.get((u,k+step,t+1),INF):
                best[u,k+step,t+1] = value
                heappush(todo,(value,u,k+step,t+1))
    return ends,len(least),len(best)


def one(j):
    """Explore all one-lead costs with 3Y-32K in the competitive range."""
    low = 3*BASE[j]-32*30
    cap = low+3*HEADER[4][j]+16
    ends,states,labels = frontier(j,low,cap,3,32,0)
    expected = {(30+i,33+i):16*i for i in range(4+int(j!=0))}
    expected[32,34] = 3*HEADER[4][j]+8
    expected[34,35] = 3*HEADER[4][j]+16
    assert ends==expected
    print('One lead',j,'states',states,labels,'end costs above minimum',ends,flush=True)
    for (k,n),price in ends.items():
        assert low+price>=3*bits(k,j)-32*k
        if n==33+(k-28)//3:
            assert low+price>=3*shortest(k,j)-32*k
        for extra in range(1,4):
            # Subsequent differences repeat modulo three in the Byte alternative.
            z = 3*HEADER[4][j]+8*(3*((extra+2)//3)-extra)
            assert price+z>=3*(HEADER[4][j]+8*(k+extra-30+(k+extra-28)//3))-32*(k+extra-30)
    assert 7+3*(12+min(HEADER[8][j],HEADER[13][j]))>cap-low


def multiple():
    TMP.mkdir(exist_ok=True,parents=True)
    old = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        assert all(whole(26,x)!=c for c,m,x in catalogue())
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = old
    binary = TMP/'spread'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    run([binary,'29','41','0','deficit',TMP],check=True)
    print('Multiple-lead lower bound on 4m - n',29+41+2,flush=True)
    for j,(f,r) in enumerate(LIMITS):
        multi_lead.dominance(j)
        restart = 3*(12+max(h[j] for h in HEADER.values()))
        threshold = 3*BASE[j]-32*30+3*HEADER[4][j]+16
        assert f+r+2-restart==threshold
        run([binary,str(f),str(r),str(j),'spread',TMP],check=True)
        print('Multiple-lead lower bound on 3Y - 32K',threshold,flush=True)


def example(k,j,compact=False):
    amount = (shortest if compact else bits)(k,j)-BASE[j]
    text,_,source = seed()
    segments = list(source)
    d = k-30
    if amount==16*d:
        assert d<=4 and segments[4]==(20,4,b'\xa1')
        text = text[:7]+'癸'*d+text[7:]
        segments[4] = (20,4,b'\xa1'+bytes.fromhex('e1a1')*d)
    else:
        tail = '𠀀'*(d//3)+('','π','漢')[d%3]
        assert len(tail.encode())<(1<<COUNT_BITS[4][j])
        text+=tail
        segments.append((26,4,tail.encode()))
    raw = b''.join(x for e,m,x in segments)
    assert len(raw)-len(text)==k
    assert len(stream((1,10,27)[j],segments))==BASE[j]+amount
    return text,raw,tuple(segments)


def scan(v,level,k,name,compact=False):
    j = band_of(v)
    text,raw,plan = example(k,j,compact)
    price = (shortest if compact else bits)(k,j)
    if compact:
        assert len(text)==33+(k-28)//3
    # The queue enumerator applies only inside the divergent interval.
    if plan[-1][:2]==(26,4):
        tail = plan[-1][2]
        assert len(text)>33 and text[33:].encode()==tail and raw.endswith(tail)
        lead(text[:33],Plan(BASE[j],plan[:-1]))
    else:
        lead(text,Plan(price,plan))
    image = render(text,raw,level,v,plan)
    if name:
        (OUT/(name+'.png')).write_bytes(image)
        (OUT/(name+'.txt')).write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{p} {m} {x.hex()}\n' for p,m,x in plan))
    return len(text),len(raw)


def check_versions():
    OUT.mkdir(parents=True,exist_ok=True)
    for v in (9,10,27):
        for k in range(30,39):
            scan(v,'L',k,f'{v}-L-k{k}' if k in (32,33,34,35) else None)
            if shortest(k,band_of(v))!=bits(k,band_of(v)):
                scan(v,'L',k,f'{v}-L-k{k}-shortest',True)
        print('Widths',v,'first nine differences scanned',flush=True)
    rows = ['level,version,capacity,max_difference,scalars,bytes,price,spare']
    tested = 0
    for level in 'LMQH':
        for v in range(1,41):
            j = band_of(v)
            cap = capacity(v,level)
            if BASE[j]>cap:
                rows.append(f'{level},{v},{cap},,,,,')
                continue
            k = 30
            while bits(k+1,j)<=cap:
                k+=1
            n,b = scan(v,level,k,f'{v}-{level}' if v==40 or (v,level)==(10,'Q') else None)
            if (v,level)==(10,'Q'):
                assert (k,n,b,bits(k,j),shortest(k,j))==(34,37,71,1232,1236)
            else:
                assert n==33+(k-28)//3 and bits(k,j)==shortest(k,j)
            price = bits(k,j)
            assert b-n==k and price<=cap<bits(k+1,j)
            rows.append(f'{level},{v},{cap},{k},{n},{b},{price},{cap-price}')
            tested+=1
        print(rows[-1],flush=True)
    assert tested==127 and len(rows)==161
    Path('out/spread.csv').write_text('\n'.join(rows)+'\n')
    print(tested,'capacity maxima passed both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    deficit()
    for j in range(3):
        one(j)
    multiple()
    check_versions()
