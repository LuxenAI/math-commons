"""Backward word enumeration and disjoint cost frontiers. See QUEUE_MEET.md."""
from collections import defaultdict
from functools import cache

from mappings import alphabet, units
from optimize import AN, HEADER
from projection import SET
from queue_cost import (BITS, SLACK, Tariff, basic, catalogue, empty_lead, explore,
                        inactive, keys, leads, valid, whole)


class Predecessors:
    def __init__(self):
        # Complete words on stateless pages, and aligned Shift JIS.
        self.direct = defaultdict(set)
        self.native = defaultdict(set)
        self.sjis = defaultdict(set)
        self.open = defaultdict(set)
        self.close = {}
        self.empty = defaultdict(set)
        for c,m,x in catalogue():
            self.native[x].add((m,c))
            if x[1] in leads() and valid(t:=whole(20,x[:1])):
                assert inactive(t)
                self.open[x[1:],t].add((m,c))
            for e in SET-{25,26}:
                t = whole(e,x)
                if valid(t) and not any(map(inactive,t)) and c!=t:
                    assert 1<=len(t)<=2
                    self.direct[t].add((e,m,c))
        for a in leads():
            for b in range(64,253):
                x = bytes([a,b])
                y = whole(20,x)
                if len(y)==1 and valid(y):
                    self.sjis[y].add(x)
        for c,_ in alphabet():
            if (x:=units(c).get(20)) and len(x)==1 and inactive(c):
                assert x not in self.close
                self.close[x] = c
        for (e,r),rows in empty_lead().items():
            for f,m,p,t in rows:
                assert e==f and len(t)<=1
                self.empty[t,p].add((e,m,r))

    def labels(self,e,x):
        if len(x)==1:
            if e==20 and x in self.close:
                yield 4,self.close[x]
            if e==25 and chr(x[0]) in AN:
                yield 2,chr(x[0])
        else:
            for m,c in self.native.get(x,()):
                yield m,c
                if m==8 and e==20:
                    yield 4,c

    @cache
    def suffix(self,a,p,t):
        # r + JS bytes = encoding of emitted text t + new prefix p.
        out = set()
        if not p:
            out.update((e,m,b'',c) for e,m,c in self.direct.get(t,()))
        if p and a==20:
            out.update((20,m,b'',c) for m,c in self.open.get((p,t),()))
        for e in ((a,) if p else (20,25,26)):
            if e==20:
                for data in self.sjis.get(t,()):
                    for m,c in self.labels(20,data[1:]+p):
                        out.add((20,m,data[:1],c))
                continue
            if e==25 and len(t)>1:
                continue
            codec = 'utf-16-be' if e==25 else 'utf-8'
            data = t.encode(codec)+p
            stop = len(t[0].encode(codec)) if t else 1
            for n in (1,2):
                k = len(data)-n
                if 0<=k<stop:
                    for m,c in self.labels(e,data[k:]):
                        out.add((e,m,data[:k],c))
        return out

    def __call__(self,a,p,q):
        for i in range(min(2,len(q))+1):
            end = len(q)-i
            for e,m,r,c in self.suffix(a if p else 0,p,q[end:]):
                yield e,m,r,c+q[:end]
        if len(q)<=1:
            for e,m,r in self.empty.get((q,p),()):
                if not p or e==a:
                    yield e,m,r,''


def frontier(tariff,limit,back=None):
    d = explore(tariff,limit,back)
    labels = {(p,q) for a,h,p,q in d} if back else keys(d)
    print('Reverse' if back else 'Forward',limit,'states',len(d),'queues',len(labels),flush=True)
    return labels


def check(back,tariff,x,y):
    f = frontier(tariff,x)
    b = frontier(tariff,y,back)
    common = f&b
    assert not common,(len(common),sorted(common)[:10])
    peak = tariff.eci+max(tariff.headers[m]+price for m,price in tariff.body.items())
    result = x+y+2-peak
    print('Disjoint, largest isolated charge',peak,'lower bound',result,flush=True)
    return result


def prices(band):
    return Tariff(12,{m:HEADER[m][band] for m in BITS.headers},BITS.body)


def verify():
    basic()
    back = Predecessors()
    assert check(back,SLACK,960,1190)==2028
    assert prices(0)==BITS
    assert check(back,BITS,509,624)==1094
    assert check(back,prices(1),541,668)==1168
    assert check(back,prices(2),565,696)==1218


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
