"""Least payload charges by number of nonpacked bytes. See PAYLOAD_FLOOR.md."""
from heapq import heappop, heappush
from itertools import groupby
from pathlib import Path
from subprocess import run

from boundary_example import build
from earliest_dp import START, END, moves
import multi_lead
from earliest import lead
from emit import render, stream
from orbit import version
from optimize import HEADER, Plan, band_of, capacity
from paired import declared
from tuned import sample, pieces, ROWS

TMP = Path('.tmp')/'payload-prices'
WEIGHTS = (('native',0,11,18,30),('native-byte',5,17,31,45))


def one(weight):
    previous = {START: (None, "”", bytes.fromhex("a1b1"))}
    d = {START:1}
    queue = [(1,START)]
    while queue:
        value,v = heappop(queue)
        if d[v]!=value:
            continue
        if v==END:
            words = []
            while v is not None:
                parent,c,x = previous[v]
                words.append((v[:2],c,x))
                v = parent
            words.reverse()
            text = ''.join(c for _,c,_ in words)
            segments = tuple((e,m,b''.join(x for _,_,x in row))
                             for (e,m),row in groupby(words,key=lambda w:w[0]))
            return value,text,segments
        a,h,p,q = v
        for c,e,m,x,r,t in moves(a if p else 0,p,q):
            assert m in (4,8,13)
            u = e,m,r,t
            price = value+(weight if m==4 else 1)
            if price<d.get(u,10**6):
                previous[u] = v,c,x
                d[u] = price
                heappush(queue,(price,u))
    raise AssertionError('No accepted path')


def multiple():
    TMP.mkdir(exist_ok=True,parents=True)
    previous = multi_lead.TMP
    try:
        multi_lead.TMP = TMP
        multi_lead.basic()
        multi_lead.catalogue()
        multi_lead.audit()
    finally:
        multi_lead.TMP = previous
    binary = TMP/'payload'
    run(['g++','-std=c++20','-O3','-Wall','-Wextra','-D_GLIBCXX_ASSERTIONS',
         'multi_lead.cpp','-o',binary],check=True)
    for metric,weight,f,r,bound in WEIGHTS:
        assert bound==f+r+2-max(1,weight)
        run([binary,str(f),str(r),metric,TMP],check=True)
        print('Multiple lead C +',weight,'B >=',bound,flush=True)


def floor(raw,packed=0):
    """Least body allowed by the inequalities and the parity of the byte count."""
    n = raw-packed
    if n<63:
        raise ValueError('Too few nonpacked bytes for divergence')
    low = max(0,(84-n+6)//7,(86-n+8)//9)
    t = low+(n-low)%2
    c = (n-t)//2
    assert c>=30 and c+4*t>=42 and c+5*t>=43
    return 13*c+8*t+(10*packed+2)//3


def example(name,segments,band):
    native = sum(len(x)//2 for _,m,x in segments if m in (8,13))
    byte = sum(len(x) for _,m,x in segments if m==4)
    packed = sum(len(x) for _,m,x in segments if m in (1,2))
    n = 2*native+byte+packed
    body = 13*native+8*byte+sum((10*len(x)+2)//3 if m==1 else (11*len(x)+1)//2
                                 for _,m,x in segments if m in (1,2))
    last = 0
    overhead = 0
    for e,m,_ in segments:
        overhead += 12*(last!=e)+HEADER[m][band]
        last = e
    minimum = floor(n,packed)
    assert minimum<=body and native>=30 and native+4*byte>=42 and native+5*byte>=43
    print(name,'bytes',n,'packed',packed,'cells',native,'Byte bytes',byte,
          'payload',body,'floor',minimum,'overhead',overhead,'total',body+overhead)
    return body+overhead


def witnesses():
    folder = Path('out/payload')
    folder.mkdir(exist_ok=True,parents=True)
    for weight,bound in ((0,30),(4,42),(5,43)):
        minimum,text,segments = one(weight)
        assert minimum==bound
        print('One lead C +',weight,'B =',minimum,flush=True)
        if weight==0:
            continue
        raw = b''.join(x for _,_,x in segments)
        prices = tuple(len(stream(v,segments)) for v in (1,10,27))
        assert (len(text),len(raw),prices)==(
            (33,63,(1094,1168,1218)) if weight==4 else (39,77,(1282,1350,1410)))
        lead(text,Plan(prices[0],segments))
        assert all(m in (4,8,13) for _,m,_ in segments)
        body = sum(8*len(x) if m==4 else 13*(len(x)//2) for _,m,x in segments)
        assert body==floor(len(raw)) and 7*body==44*len(raw)+126
        assert example('Slope',segments,0)==prices[0]
        tag = str(len(raw))
        (folder/(tag+'.txt')).write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in segments))
        for level in 'LMQH':
            v = version(prices,level)
            assert all(prices[band_of(i)]>capacity(i,level) for i in range(1,v))
            png = render(text,raw,level,v,segments)
            (folder/f'{tag}-{level}.png').write_bytes(png)
            print(tag,level,v,prices[band_of(v)],'both readers',flush=True)


def examples():
    for n in range(63,256):
        assert floor(n)==min(13*c+8*(n-2*c) for c in range(30,n//2+1)
                             if c+4*(n-2*c)>=42 and c+5*(n-2*c)>=43)
    print('Minimum body for 63 to 74 nonpacked bytes',list(map(floor,range(63,75))))
    _,_,plan = build()
    assert example('Boundary',plan,0)==1094 and floor(63)==414
    for level,n,_,_,_,want in ROWS:
        text,raw = sample(pieces(level),n)
        plan = declared(text,raw,1)
        assert example(level,plan.segments,1)==plan.bits==want


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    witnesses()
    multiple()
    examples()
