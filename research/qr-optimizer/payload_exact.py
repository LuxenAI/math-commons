"""Exact divergent payload minima by nonpacked byte count. See PAYLOAD_EXACT.md."""
from collections import deque
from pathlib import Path
from subprocess import run

from earliest import lead
from earliest_dp import START, END, moves
from emit import render, stream
from optimize import Plan, band_of
from orbit import version
from payload_floor import TMP, floor, one


def few_bytes():
    """Minimize C at each B up to two, ignoring headers and copy-only loops."""
    first = START,0
    queue = deque([first])
    dist = {first:1}
    while queue:
        key = queue.popleft()
        v,b = key
        if v==END:
            continue
        a,_,p,q = v
        for _,e,m,_,r,t in moves(a if p else 0,p,q):
            assert m in (4,8,13)
            next_b = b+int(m==4)
            if next_b>2:
                continue
            u = (e,m,r,t),next_b
            price = dist[key]+int(m!=4)
            if price<dist.get(u,10**9):
                dist[u] = price
                (queue.appendleft if m==4 else queue.append)(u)
    assert (END,0) not in dist
    assert min(dist.get((END,b),10**9) for b in (1,2))==38
    for b in range(3):
        print('Byte words',b,'states',sum(j==b for _,j in dist),
              'C minimum',dist.get((END,b)),flush=True)


def multiple():
    # Use the same transition audit as payload_floor.py.
    import multi_lead
    TMP.mkdir(exist_ok=True,parents=True)
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    binary = TMP/'cross'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    assert 17+31+1==49
    run([binary,'17','31','weighted-cut',TMP],check=True)
    print('Lead at least two requires C + 5B >= 50',flush=True)


def minimum(n):
    """An exact payload value through 99 bytes, a lower bound beyond."""
    if n<63:
        raise ValueError('Divergence requires at least 63 nonpacked bytes')
    low = 3 if n<77 else 1 if n<100 else 0
    t = low+(n-low)%2
    return (13*n+3*t)//2


def verify():
    for n in range(63,256):
        relaxed = min(13*c+8*(n-2*c) for c in range(30,n//2+1)
                      if c>=50 or (c>=38 and n-2*c>=1) or n-2*c>=3)
        assert minimum(n)==relaxed and relaxed>=floor(n)
    folder = Path('out/payload-exact')
    folder.mkdir(exist_ok=True,parents=True)
    paths = {63:one(4)[1:],77:one(5)[1:]}
    rows = ['bytes,native,byte_mode_bytes,payload,previous_bound,total,version_L']
    for n in range(63,100):
        start = 63 if n<77 else 77
        text,segments = paths[start]
        k,odd = divmod(n-start,2)
        if odd:
            text+='a'
            segments+=((26,4,b'a'),)
        if k:
            text+='啊'*k
            segments+=((29,13,bytes.fromhex('b0a1')*k),)
        raw = b''.join(x for e,m,x in segments)
        assert len(raw)==n and all(m in (4,8,13) for _,m,_ in segments)
        c = sum(len(x)//2 for _,m,x in segments if m in (8,13))
        t = sum(len(x) for _,m,x in segments if m==4)
        assert 2*c+t==n and 13*c+8*t==minimum(n)
        prices = tuple(len(stream(v,segments)) for v in (1,10,27))
        v = version(prices,'L')
        bits = prices[band_of(v)]
        lead(text,Plan(bits,segments))
        png = render(text,raw,'L',v,segments)
        (folder/f'{n}-L.png').write_bytes(png)
        (folder/f'{n}.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in segments))
        rows.append(','.join(map(str,(n,c,t,minimum(n),floor(n),bits,v))))
        print(rows[-1],'both readers',flush=True)
    (folder/'minima.csv').write_text('\n'.join(rows)+'\n')
    print('37 sharp payload minima, 63 through 99 bytes')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    few_bytes()
    multiple()
    verify()
