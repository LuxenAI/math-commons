"""Sharp lead-three declared prices for aligned versions 1 through 27."""
from csv import writer
from itertools import groupby
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from emit import render, stream
from hanzi_bound import version
from mappings import PLAIN, reversible
from native_dot import advance, pieces
from native_exact import shortest
from native_limit import pages, table
from native_pair import cells
from native_peak import route_peak
from native_residue import INF, potentials, transitions
from native_short import OPENER, start, step
from native_windows import payload
from optimize import band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-middle'
RENDER = {
    (26,'L',False):(18,10212,5750),
    (26,'M',False):(19,8023,4815),
    (26,'Q',False):(20,5748,3860),
    (27,'H',False):(22,4982,3458),
}
LIMIT, FLOOR, MAX_X = 64000, 62129, 11100
OUTSIDE = (0,39,43,52,56,65,69)
FORCED = {20:('漢',20,8,reversible('漢')), 29:('汉',29,13,PLAIN['汉']),
          30:('·',30,13,PLAIN['·'])}


def extract():
    data = payload()
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'extract'
        run(['g++','-O3','-std=c++17',ROOT/'native_cut.cpp','-o',exe],check=True)
        result = check_output([exe,'middle'],text=True,input=data)
    log,states = result.split('States\n')
    print(log,end='',flush=True)
    queues = set(map(int,states.split()))
    from native_cover import candidate
    assert len(queues)==584 and queues<=candidate()
    raw = transitions(list(table()),states=queues)
    assert sum(map(len,raw.values()))==1273
    return raw


def priced(raw):
    row,last,x,y = start(1,1)
    assert x==y==43
    nodes = [(OPENER,row,last)]
    ids = {nodes[0]:0}
    net,ends = [],[]
    for u,row,last in nodes:
        adj = []
        if not u:
            ends.append(len(net))
        else:
            for v,label,cell in raw[u]:
                new,k,dx,dy = step(1,1,row,last,label)
                assert dx>=13 and dy>=13
                key = v,new,k
                if key not in ids:
                    ids[key] = len(nodes)
                    nodes.append(key)
                adj.append((ids[key],dx,dy,cell))
        net.append(adj)
    assert len(ends)==1 and (len(net),sum(map(len,net)))==(1289,3053)
    print('Priced states',len(net),'edges',sum(map(len,net)))
    return net,ends[0]


def frontier(net,end):
    h = potentials(net,end,18,43)
    assert max(h)<INF and 25*43+h[0]==FLOOR
    # Keep the cheapest prefix at each (aligned price, priced node).
    labels = [{} for _ in range(MAX_X+1)]
    labels[43][0] = 43,None
    for x,layer in enumerate(labels):
        for u,(y,_) in layer.items():
            for v,dx,dy,cell in net[u]:
                a,b = x+dx,y+dy
                if a<=MAX_X and 43*b-18*a+h[v]<LIMIT:
                    if v not in labels[a] or b<labels[a][v][0]:
                        labels[a][v] = b,(x,u,cell)
    for x,layer in enumerate(labels):
        for u,(y,_) in layer.items():
            for v,dx,dy,_ in net[u]:
                a,b = x+dx,y+dy
                if a<=MAX_X and 43*b-18*a+h[v]<LIMIT:
                    assert labels[a][v][0]<=b
    costs = {x:layer[end][0] for x,layer in enumerate(labels) if end in layer}
    assert (sum(map(len,labels)),len(costs))==(210831,2080)
    assert min(43*y-18*x for x,y in costs.items())==FLOOR
    print('Single-shift floor',FLOOR,'labels',sum(map(len,labels)),
          'terminal prices of X',len(costs))
    return costs,labels


def recover(x,labels,end):
    rev = []
    u = end
    while labels[x][u][1] is not None:
        x,u,cell = labels[x][u][1]
        rev.append(cell)
    assert (x,u)==(43,0)
    return [pieces()[0][0]]+rev[::-1]


def narrow():
    # Every possible aligned page sequence can be forced with these cells.
    assert all(pages(m,w)==(e,) for c,e,m,w in FORCED.values())
    d = [{} for _ in range(1901)]
    d[0][0,False] = 0,[]
    for q,layer in enumerate(d):
        for (last,rebate),(middle,path) in layer.items():
            for e,cell in FORCED.items():
                x,y = q+13,middle+13
                single = e!=last and e==29
                if last!=e:
                    x += (24 if e==20 else 28)-single
                    y += 26 if e==20 else 30
                elif rebate:
                    x += 1
                key = e,single
                if x<len(d) and (key not in d[x] or y<d[x][key][0]):
                    d[x][key] = y,path+[cell]
    return d


def aligned(x):
    # 30*10 = 1 mod 13. Forced page changes realize the requested remainder.
    h = 10*x%13
    if not h:
        n = (x-26)//13
        assert n>0 and 13*n+26==x
        return [FORCED[20]]*n
    n = (x-30*h)//13
    assert n>=h and 13*n+30*h==x
    rows = [FORCED[29+i%2] for i in range(h)]
    return rows+[rows[-1]]*(n-h)


def candidate(v,x,d,costs,labels,end):
    if v<=10:
        y,rows = min(((q if v<=9 else a,path) for q,layer in enumerate(d)
                      if q>=x for a,path in layer.values()),key=lambda z:z[0])
        assert y<len(d)
        if v==10:
            assert 43*(y-1)-18*x<FLOOR
        return y,rows,0
    shifted,k,t = min((b+t,a,t) for a,b in costs.items()
                      for t in OUTSIDE if a+t>=x)
    y = min(x,shifted)
    assert 43*(y-1)-18*x<LIMIT
    assert 43*(y-1)-FLOOR<18*(MAX_X+1)
    if y==x:
        return y,aligned(x),0
    assert t==0
    return y,recover(k,labels,end),3


def verify(level,v,y,rows,lead):
    # Price both versions anew on the actual fixed pair, allowing all leads.
    assert advance(rows)==('',lead)
    text = ''.join(c for c,e,m,w in rows)
    raw = b''.join(w for c,e,m,w in rows)
    seq = list(cells(text,raw))
    assert seq==[(m,c,w) for c,e,m,w in rows]
    tag = f'{level}-{v}'
    visible = (v,level,False) in RENDER
    if visible:
        (OUT/f'{tag}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    result = []
    for flag,label in ((True,'aligned'),(False,'best')):
        plans = [shortest(text,seq,b,aligned=flag) for b in range(3)]
        prices = tuple(p.bits for p in plans)
        k = version(prices,level)
        plan = plans[band_of(k)]
        assert len(stream(k,plan.segments))==plan.bits
        peak = route_peak(text,raw,plan)
        assert peak==(0 if flag else lead)
        result.append((k,plan.bits))
        if visible:
            png = OUT/f'{tag}-{label}.png'
            png.write_bytes(render(text,raw,level,k,plan.segments))
            png.with_suffix('.segments').write_text(
                ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments),encoding='ascii')
            print(tag,len(text),'cells',label,prices,'peak',peak,f'{k}-{level} verified')
    (old,x),(u,best) = result
    assert (old,best)==(v,y) and (u<v if lead else u==v and x==y)
    if visible:
        assert RENDER[v,level,False]==(u,x,y)
    if lead:
        assert 10<=u<=26
        runs = groupby(rows,key=lambda row:row[1:3])
        route = [(e,m,b''.join(z[-1] for z in r)) for (e,m),r in runs]
        assert len(stream(u,route))==y
    return x,u


def check():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    print('Middle aligned and shifted, strict cutoff',LIMIT,flush=True)
    net,end = priced(extract())
    costs,labels = frontier(net,end)
    z = max(capacity(9,e) for e in 'LMQH')
    assert z==1856 and 25*z+129*(z//25)<FLOOR
    assert 2*FLOOR>LIMIT and 25*2*39+FLOOR>=LIMIT
    assert OUTSIDE==tuple(sorted({0}|{13*n+h for n in range(1,5)
        for h in (26,30) if 25*(13*n+h)+FLOOR<LIMIT}))
    d = narrow()
    OUT.mkdir(exist_ok=True,parents=True)
    improved = {}
    with (OUT/'prices.csv').open('w',encoding='ascii',newline='') as file:
        out = writer(file,lineterminator='\n')
        out.writerow(('level','aligned','cells','X','best','Y'))
        for level in 'LMQH':
            improved[level] = []
            for v in range(1,28):
                x0 = capacity(v-1,level)+1 if v>1 else 1
                y,rows,lead = candidate(v,x0,d,costs,labels,end)
                x,u = verify(level,v,y,rows,lead)
                if u<v:
                    improved[level].append(v)
                out.writerow((level,v,len(rows),x,u,y))
    for level,first in zip('LMQH',(12,14,17,19)):
        assert improved[level]==list(range(first,28))
    assert sum(map(len,improved.values()))==50
    print('Sharp prices 108, aligned 58, shifted 50, first drops 12-L 14-M 17-Q 19-H')


if __name__=='__main__':
    check()
