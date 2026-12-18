"""Two-sided cost certificates for a change of reader boundaries."""
from collections import defaultdict, deque
from functools import cache
from itertools import product
from typing import NamedTuple

from block_floor import END, catalogue, native, sjis_leads, step, valid
from joint_floor import whole
from mappings import alphabet, units
from optimize import AN, HEADER
from projection import SET


class Tariff(NamedTuple):
    eci: int
    headers: dict
    body: dict


# Narrow price and the aggregate slack sY-X at any widths.
BITS = Tariff(12,{4:12,8:12,13:16,2:13},{4:8,8:13,13:13,2:3})
SLACK = Tariff(48,{4:48,8:48,13:64,2:39},{4:0,8:12,13:12,2:9})


def tariffs():
    for i,j in product(range(3),repeat=2):
        s = 4 if i==0 else 5
        for m in (1,2,4,8,13):
            mode = 2 if m==1 else m
            assert HEADER[m][j]>=BITS.headers[mode]
            copy = HEADER[m][i] if m in (1,2) else 0
            assert s*HEADER[m][j]-copy>=SLACK.headers[mode]
        assert s*13-(8*s+8)>=SLACK.body[8]
        assert s*8>=12+HEADER[4][i]+8


@cache
def inactive(c):
    return not native(c) and c not in AN


@cache
def leads():
    return sjis_leads()


def read(e,p,x):
    """C++ output and incomplete prefix, on one JS word."""
    if e==26:
        return step(p,x)
    data = p+x
    if e==25:
        if len(data)==1:
            return '',data
        c = chr((data[0]<<8)+data[1])
        if valid(c):
            return c,data[2:]
        return None
    y = whole(e,data)
    if valid(y):
        return y,b''
    if e==20 and data[-1] in leads():
        y = whole(e,data[:-1])
        if valid(y):
            return y,data[-1:]


def spells(c,e):
    yield from native(c)
    if e in (20,25) and c in AN:
        yield 2,c.encode()
    if e==20 and (u:=units(c).get(20)):
        yield 4,u


@cache
def empty_lead():
    # With no completed lead the next C++ scalar must equal this JS letter.
    table = defaultdict(set)
    for c,_ in alphabet():
        for e in (25,26):
            if e==25:
                prefixes = (bytes([ord(c)>>8]),)
            else:
                prefixes = tuple(c.encode()[:n] for n in range(1,len(c.encode())))
            for m,x in spells(c,e):
                for p in prefixes:
                    z = read(e,p,x)
                    if z and z[0].startswith(c):
                        table[e,p].add((e,m,z[1],z[0][1:]))
    return table


@cache
def successors(a,p,c):
    if not c:
        return empty_lead().get((a,p),())
    moves = set()
    for e in ((a,) if p else SET):
        for m,x in spells(c,e):
            z = read(e,p,x)
            if z is None or (not p and m in (2,4) and z==(c,b'')):
                continue
            t,r = z
            if sum(map(inactive,t))<=int(e==20 and bool(r)):
                moves.add((e,m,r,t))
    return moves


def forward(a,p,q):
    for e,m,r,t in successors(a if p else 0,p,q[:1]):
        yield e,m,r,q[1:]+t


def turns(q,p):
    if p or not q:
        yield q
    else:
        for i in range(len(q)):
            yield q[i:]+q[:i]


def explore(tariff,limit,back=None):
    """Keep only cheapest labels for a given queue, prefix and adjacent mode."""
    fee,header,body = tariff
    dist = {}
    buckets = [deque() for _ in range(limit+1)]
    def push(cost,e,m,p,q):
        if cost>limit or not (p or q):
            return
        if sum(map(inactive,q))!=int(bool(p) and e==20):
            return
        key = e,m,p,min(turns(q,p)) if back else q
        if cost<dist.get(key,limit+1):
            dist[key] = cost
            buckets[cost].append(key)

    if back is None:
        push(fee+header[13]+body[13],15,13,b'','±')
    else:
        for c in END:
            # The only three-word ending. The first and last H are separate.
            price = fee+header[8]+header[13]*(1+(c=='姣'))+3*body[8]
            push(price,26,8 if c=='豈' else 13,b'',c)
    moves = back or forward
    def order():
        for cost,bucket in enumerate(buckets):
            while bucket:
                yield cost,bucket.popleft()

    for d,current in order():
        if d!=dist[current]:
            continue
        a,h,p,q = current
        if h in (8,13) and d+body[h]>limit:
            # Reusing the mode costs a cell. Any new mode costs at least
            # its header, and even a Byte mode needs a new opening.
            assert min(header[m]+body[m] for m in header)>=body[h]
            continue
        if not back and not p and len(q)>1:
            # Relax an aligned Byte or packed copy on any assignment.
            opening = min(header[2],header[4]) if h!=4 else 0
            push(d+opening+min(body[2],body[4]),a,4,p,q[1:]+q[:1])
        for t in turns(q,p) if back else (q,):
            for e,m,r,y in moves(a,p,t):
                opening = header[m] if (e,m)!=(a,h) else 0
                if m==h==4:
                    opening = 0
                cost = d+body[m]+fee*(e!=a)+opening
                push(cost,e,m,r,y)
    return dist


def keys(dist):
    return {(p,min(turns(q,p))) for a,h,p,q in dist}


def basic():
    from queue_floor import audit
    tariffs()
    words = catalogue()
    audit(words)
    assert not {x for c,m,x in words}.intersection(c.encode()[-2:] for c in END)
    assert all(inactive(chr(i)) for i in range(0xff61,0xffa0))
    single = {b for b in range(128,256) if valid(whole(20,bytes([b])))}
    assert single==set(range(0xa1,0xe0))
    for a,b in product(range(128,256),range(256)):
        t = whole(20,bytes([a,b]))
        if valid(t) and len(t)==1:
            assert a in leads() and 64<=b<=252
    print('Zero-lead prefix choices',len(empty_lead()))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    basic()
    for tariff,limit in ((SLACK,960),(BITS,425)):
        d = explore(tariff,limit)
        rows = keys(d)
        print('Forward',limit,len(d),len(rows))
        assert all((b'',x) not in rows for x in END)
