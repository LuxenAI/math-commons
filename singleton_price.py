"""Exact price tests for the singleton-Byte class in CLOSURE.md."""
from collections import defaultdict
from heapq import heappush, heappop
from pathlib import Path
from math import inf
import pair_l

from cuts import factors, proofs
from emit import render, stream
from mappings import HANZI, units
from hanzi_closure import closure
from larger import TMP, tables
from narrow_l import labels
from optimize import certify, solve
from projection import floor


def declaration(p, m, a, b):
    return 12*(p!=a)+(16 if b==13 else 12)*((p,m)!=(a,b))


def catalogue():
    TMP.mkdir(exist_ok=True)
    path = TMP/'singleton-transitions.txt'
    tables(path)
    # Price every singleton step by d alone, allowing arbitrarily
    # many zero-cost steps. Check all possible seeds at entry to C.
    shared,pages = pair_l.catalogue(path)
    fees = pair_l.predecessors(shared)
    least = inf
    for page in pages.values():
        _,pairs = pair_l.checked_distances([(r.x,r.y[0],r.d) for r in page])
        for (i,wrap),fee in fees.items():
            least = min(least,fee+pairs.get((i,0xa4,wrap),inf))
    assert least==2
    print('Direct S to C minimum relaxed d',least,flush=True)
    rules = defaultdict(list)
    start = []
    for line in path.read_text().splitlines():
        x,y,p,m,k,dot = line.split()
        p,m,k,dot = map(int,(p,m,k,dot))
        x,y = bytes.fromhex(x),bytes.fromhex(y)
        if not p or (m==4 and len(y)>1):
            continue
        assert x[0]>=128 and m in (4,8,13)
        assert m!=4 or p not in (29,30)
        h = k&(1<<29) and (161<=x[0]<=164 or 176<=x[0]<=250)
        native = len(x)==2 and bool(k&(1<<20) or h)
        d = len(x)-1-native
        # A terminal must be a singleton with d=1 on a single-byte page.
        if d>1:
            continue
        if len(x)>len(y) and x.endswith(y):
            assert d==1 and len(x)==2 and m==4 and (3<=p<=18 or 21<=p<=24)
        elif d:
            continue
        if dot:
            assert x==b'\xb7' and y==b'\xa1\xa4'
        assert 1<=len(x)<=2 and 1<=len(y)<=2
        rule = x,y,p,m,d,dot
        if len(y)>len(x) and y.startswith(x):
            assert m==13 and p in (29,30) and not dot
            scalar = y.decode('gb2312' if p==29 else 'euc_kr')
            assert HANZI[scalar]==units(scalar)[29]==y
            start.append(rule)
        rules[x[0]].append(rule)
    assert start
    return rules,start


def reverse_table(rules,budget):
    """Include the first word's data and all internal header costs."""
    by_last = defaultdict(list)
    prices = {}
    queue = []

    def add(q,p,m,bill):
        if not q or bill>budget:
            return
        key = q,p,m
        if key not in prices or bill<prices[key]:
            prices[key] = bill
            heappush(queue,(bill,key))

    for row in rules.values():
        for x,y,p,m,d,_ in row:
            if d:
                assert len(x)==2 and len(y)==1 and x.endswith(y)
                add(x[:-1],p,m,8)
            else:
                by_last[y[-1]].append((x,y,p,m))
    while queue:
        bill,key = heappop(queue)
        if prices[key]!=bill or bill+3>budget:
            continue
        r,a,b = key
        if r[-1]<128:
            add(r[-1:]+r[:-1],a,b,bill+3)
        for x,y,p,m in by_last[r[-1]]:
            v = bill+(8 if m==4 else 13)+declaration(p,m,a,b)
            if v<=budget and (x+r).endswith(y):
                add((x+r)[:-len(y)],p,m,v)
    by_q = defaultdict(list)
    for (q,p,m),v in prices.items():
        by_q[q].append((p,m,v))
    print('Reverse table',len(prices),'states for',len(by_q),'queues',flush=True)
    return by_q


def minimum(rules,start,backward,depth,limit,surcharge):
    # Stages 0..2 precede the first dot. Stages 3, 4 and 5 record
    # zero, one and at least two later assignment changes.
    prices = {}
    queue = []
    best = limit+1

    def add(q,a,m,stage,single,cost):
        future_headers = (100,76,48,48,24,0)[stage]
        future_words = (3,2,2,2,1,1)[stage]
        # A dot adds one pending byte. Each step closes at most one.
        reserve = future_headers + 13*(stage<3)
        reserve += 8*max(future_words,len(q)+int(stage<3))
        if cost+reserve+(surcharge if single else 0)>=best:
            return
        if best-cost<=depth+1 and not any(
                cost+v+declaration(a,m,p,h)<best for p,h,v in backward.get(q,())):
            return
        state = q,a,m,stage,single
        if state not in prices or prices[state]>cost:
            prices[state] = cost
            heappush(queue,(cost,state))

    for _,y,p,_,_,_ in start:
        add(y[1:],p,13,0,True,41)
    while queue:
        cost,s = heappop(queue)
        if prices[s]!=cost or cost+8>=best:
            continue
        r,e,mode,stage,single = s
        if r[0]<128:
            add(r[1:]+r[:1],e,mode,stage,single,cost+3)
            continue
        for x,y,p,m,d,dot in rules[r[0]]:
            z = r+y
            if not z.startswith(x):
                continue
            z = z[len(x):]
            score = cost+(8 if m==4 else 13)+declaration(e,mode,p,m)
            if single and (p,m)!=(e,mode):
                score += surcharge
            if score>=best:
                continue
            st = stage
            if st<3:
                if dot:
                    if st==0:
                        continue
                    st = 3
                elif m!=13:
                    st = 1
                elif st!=0:
                    st = 2 if p==30 else 1
            elif st<5 and p!=e:
                st += 1
            if not z:
                if st==5 and d:
                    best = score
            elif not d:
                add(z,p,m,st,False,score)
    print('Surcharge',surcharge,'states',len(prices),'minimum',best,flush=True)
    return best


def verify_witness():
    text = '我‘źĽĄˇ·Ą€„€ціГø'
    raw = bytes.fromhex('ced2a1aebca5a1b7a1a4a5808488f6b3c3b8')
    expected = [(29,13,'ced2a1ae'),(4,4,'bca5a1b7'),(30,13,'a1a4'),
                (21,4,'a58084'),(22,4,'88f6b3c3'),(15,4,'b8')]
    assert 4*24+2*28+12*8+3*13==287
    assert [p['bits'] for p in proofs(text,raw,False)][0]==357
    assert floor(text,raw,0)==287
    [(_,base)] = factors(text,raw,False)
    assert [x.hex() for x,_ in base]==[
        'ced2','a1','ae','bc','a5','a1','b7','a1','a4','a5','80','8488','f6','b3','c3b8']
    # The first cell is aligned. All subsequent cuts through the
    # penultimate scalar have a positive residual.
    lengths = [2,2,1,1,1,1,2,1,1,1,1,1,1,1,1]
    lag = d = 0
    for i,((x,_),c,length) in enumerate(zip(base,text,lengths,strict=True)):
        lag += length-len(x)
        assert lag>=0 and (lag==0)==(i in (0,len(text)-1))
        native = len(x)==2 and (x==units(c).get(20) or x==HANZI.get(c))
        d += len(x)-1-native
    assert d==1
    assert solve(text[1:],raw[2:],0,True).bits==273
    clipped = [(e,m,bytes.fromhex(h)) for e,m,h in expected]
    clipped[0] = (29,13,raw[2:4])
    assert len(stream(4,clipped))==274
    render(text[1:],raw[2:],'H',4,clipped)
    out = Path('out/closure')
    out.mkdir(parents=True,exist_ok=True)
    for level,v,w in [('L',3,3),('M',4,3),('Q',4,4),('H',5,4)]:
        bv,b,bpng = certify(text,raw,level,False)
        ev,e,epng = certify(text,raw,level,True)
        assert (bv,ev,b.bits,e.bits)==(v,w,357,287)
        assert [(p,m,data.hex()) for p,m,data in e.segments]==expected
        (out/f'{level}-287-base.png').write_bytes(bpng)
        (out/f'{level}-287-expanded.png').write_bytes(epng)
        print(level,v,w,b.bits,e.bits,flush=True)


def verify():
    labels()
    closure()
    rules,start = catalogue()
    depth = 88
    backward = reverse_table(rules,depth)
    for extra in [0,13]:
        assert minimum(rules,start,backward,depth,274+extra,extra)==274+extra
    verify_witness()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
