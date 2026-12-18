"""Check the phase prices as exact inequalities on every applicable edge."""
from collections import defaultdict
from pathlib import Path
import re

from pair_l import PAGES, TMP, tables

HERE = Path(__file__).parent
MASK = lambda pages: sum(1 << p for p in pages)
FINAL = MASK((7, 21, 22, 23))
BYTE = MASK((*PAGES, 20))


def edges(path):
    pages = defaultdict(set)
    with path.open() as f:
        for row in f:
            old, new, page, mode, mask, dot = row.split()
            x, y = map(bytes.fromhex, (old, new))
            p, mode, mask, dot = map(int, (page, mode, mask, dot))
            if not p or (p != 30 and (mode != 4 or len(y) != 1)):
                continue
            assert min(y) >= 128
            if p == 20 and x != y:
                # Every newly emitted byte C0..DF could never disappear.
                b = y[0]
                assert 0xA1 <= b <= 0xDF
                assert x == (b'\xef\xbd'+y if b < 0xC0 else bytes((0xEF, 0xBE, b-64)))
            if min(x) < 128:
                continue
            native = 0xA1 <= x[0] <= 0xA4 or 0xB0 <= x[0] <= 0xFA
            h = len(x)==2 and bool(mask & (1<<29)) and native
            k = len(x)==2 and bool(mask & (1<<20))
            d = len(x)-1-h-k
            assert d>=0 and bool(dot)==(p==30 and y==b'\xa1\xa4')
            pages[p].add((x, y, d, k, dot))
    assert MASK(pages)==BYTE|(1<<30)
    return pages


def check(path):
    pages = edges(path)
    data = (HERE/'phase_prices.inc').read_text()
    rows = re.findall(r'\{([^{}]+)\{([^{}]+)\}\},', data)
    assert rows and len(rows)==data.count('}},')
    count = 0
    for header, body in rows:
        kind, start, end, m, d, k, h, dot, rm, rd = map(int, re.findall(r'-?\d+',header))
        w = list(map(int, re.findall(r'-?\d+',body)))
        assert kind in (0,1,2) and len(w)==(384 if kind==1 else 128)
        assert m>=rm>=0 and d>=rd>=0 and min(h,k,dot)>=0
        assert max(map(abs,w))<=40000 and max(m,d,k,h,dot)<=40000
        if kind==2:
            assert start==1<<22 and not end&~BYTE and dot==rm==rd==0
            first = last = w
            shared = None
        else:
            assert not start&~(BYTE|(1<<30)) and not end&~FINAL
            if kind==0:
                first = shared = w
                last = [0]*128
            else:
                first, shared, last = w[:128], w[128:256], w[256:]
            assert all(a<=b<=c for a,b,c in zip(first,shared,last))
        for p, rules in pages.items():
            for x,y,cost,kanji,hit in rules:
                for applies,price,unit,excess in (
                    (p!=30 and start&(1<<p),first,m,d),
                    (p==30 and shared,shared,h,d),
                    (end&(1<<p),last,m-rm,d-rd)):
                    if not applies:
                        continue
                    diff = sum(price[b-128] for b in x)-sum(price[b-128] for b in y)
                    assert diff<=unit+excess*cost+k*kanji-dot*hit, (p,x,y)
                    count += 1
    print(len(rows),'integer phase prices checked on',count,'edges')


def terminal22(path):
    moves = defaultdict(set)
    todo = set()
    for row in path.read_text().splitlines():
        a,b,p,mode,label,dot = row.split()
        if p!='22':
            continue
        x,y,mask = bytes.fromhex(a),bytes.fromhex(b),int(label)
        assert mode=='4' and len(y)==1 and mask and dot=='0'
        native=0xa1<=x[0]<=0xa4 or 0xb0<=x[0]<=0xfa
        h = len(x)==2 and native and bool(mask & 1<<29)
        k = len(x)==2 and bool(mask & 1<<20)
        d = len(x)-1-h-k
        assert d>=0
        moves[y[0]].add((x,d,mask))
        # In physical order, x may begin before y at a strict crossing.
        for i in range(len(x)-1):
            if x[i:i+1]==y:
                todo.add((x[i+1:],mask,d))
    assert todo=={(b'\xa0',1<<26,1)}
    best = {}
    while todo:
        q,mask,d = todo.pop()
        if d>=best.get((q,mask),5):
            continue
        best[q,mask] = d
        for x,c,label in moves[q[0]]:
            if not mask&label and d+c<=4:
                todo.add((q[1:]+x,label,d+c))
    for budget,expected in enumerate((2,7,40,312),1):
        states = [len(q) for (q,_),d in best.items() if d<=budget]
        assert len(states)==expected and max(states)==2*budget-1
        print('C22 reverse',budget,'d',len(states),'states, length',max(states))


def dot_prices(path):
    data=Path(__file__).with_name('dot_prices.inc').read_text()
    prices=[]
    for header,values in re.findall(r'\{([^{}]+)\{([^{}]+)\}\},',data):
        page,m,d,k,h,t=map(int,re.findall(r'-?\d+',header))
        w=list(map(int,re.findall(r'-?\d+',values)))
        assert page in (7,22) and min(m,d,k,t)>=0
        assert len(w)==256 and all(a<=b for a,b in zip(w,w[128:]))
        assert max(map(abs,[m,d,k,h,t,*w]))<=30000
        prices.append((page,m,d,k,h,t,w))
    assert len(prices)==data.count('}},')==3
    checks=0
    with path.open() as rows:
        for line in rows:
            old,new,p,mode,mask,dot=line.split()
            x,y=bytes.fromhex(old),bytes.fromhex(new)
            p,mask=int(p),int(mask)
            if p not in (7,22,26,30):
                continue
            assert min(y)>=128
            native=0xa1<=x[0]<=0xa4 or 0xb0<=x[0]<=0xfa
            hanzi=len(x)==2 and native and bool(mask&(1<<29))
            kanji=len(x)==2 and bool(mask&(1<<20))
            fee=len(x)-1-hanzi-kanji
            assert fee>=0
            if min(x)<128 or (p==30 and not int(dot)):
                continue
            for page,m,d,k,h,t,w in prices:
                if p not in (26,30,page):
                    continue
                off=0 if p==page else -128
                price=(h if p==30 else m+t*(len(y)-1))+d*fee+k*kanji
                value=sum(w[c+off] for c in x)-sum(w[c+off] for c in y)
                assert value<=price,(page,p,x,y,value,price)
                checks+=1
    print('Verified',len(prices),'prices on',checks,'edges')


def extra_dot_prices(path):
    data=Path(__file__).with_name('extra_dot_prices.inc').read_text()
    prices=[]
    for header,values in re.findall(r'\{([^{}]+)\{([^{}]+)\}\},',data):
        cap,page,m,d,k,dotprice,t,h=map(int,re.findall(r'-?\d+',header))
        w=list(map(int,re.findall(r'-?\d+',values)))
        assert cap in (5,8) and page in (7,21,22)
        assert min(m,d,k,t)>=0 and h>=max(0,dotprice)
        assert len(w)==256 and all(a<=b for a,b in zip(w,w[128:]))
        assert max(map(abs,[m,d,k,dotprice,t,h,*w]))<=30000
        prices.append((cap,page,m,d,k,dotprice,t,h,w))
    assert len(prices)==data.count('}},')==10
    checks=0
    with path.open() as rows:
        for line in rows:
            old,new,p,mode,mask,dot=line.split()
            x,y=bytes.fromhex(old),bytes.fromhex(new)
            p,mask=int(p),int(mask)
            if p not in (7,21,22,26,30):
                continue
            assert min(y)>=128 and bool(int(dot))==(p==30 and y==b'\xa1\xa4')
            native=0xa1<=x[0]<=0xa4 or 0xb0<=x[0]<=0xfa
            hanzi=len(x)==2 and native and bool(mask&(1<<29))
            kanji=len(x)==2 and bool(mask&(1<<20))
            fee=len(x)-1-hanzi-kanji
            assert fee>=0
            if min(x)<128:
                continue
            for cap,page,m,d,k,dotprice,t,h,w in prices:
                if p not in (26,30,page):
                    continue
                # Reserve d on C alone under 87 words.
                if p!=page and fee>cap-{22:3,7:4,21:7}[page]:
                    continue
                off=0 if p==page else -128
                unit=(dotprice if int(dot) else h) if p==30 else m+t*(len(y)-1)
                price=unit+d*fee+k*kanji
                value=sum(w[c+off] for c in x)-sum(w[c+off] for c in y)
                assert value<=price,(page,p,x,y,value,price)
                checks+=1
    assert checks==323724
    print('Verified',len(prices),'extra shared-cell prices on',checks,'edges')


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'phase_transitions.txt'
    tables(path)
    check(path)
    terminal22(path)
    dot_prices(path)
    extra_dot_prices(path)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
