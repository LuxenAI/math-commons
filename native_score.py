"""Classify the lowest-scoring labelled native walks on the 629-pair graph."""
from collections import Counter
from csv import writer
from itertools import groupby
from pathlib import Path

from emit import render,stream
from hanzi_bound import version
from native_cover import candidate
from native_dot import advance,pieces
from native_exact import shortest
from native_limit import pages,table
from native_pair import cells
from native_residue import BANDS,build,potentials,transitions
from native_short import start,step
from optimize import capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-score'
LIMIT = 7301
COUNTS = {7263:2,7270:1,7280:1,7283:22,7287:39,7290:9,7293:3,7294:2,7300:48}


def walks(raw,band,limit=None):
    """If limit is absent, enumerate every tight walk without a length cap."""
    net,end,_ = build(raw,band,(1398,3310))
    a,b,_,floor,*_ = BANDS[band]
    h = potentials(net,end,a,b)
    x,y = start(2,band)[2:]
    assert h[0]+b*y-a*x==floor
    opener = pieces()[0][0]
    todo = [(0,x,y,(opener,),frozenset())]
    while todo:
        u,x,y,path,seen = todo.pop()
        if u==end:
            yield b*y-a*x,x,y,path
            continue
        if limit is None:
            assert u not in seen
            seen = seen|{u}
        for v,dx,dy,cell in net[u]:
            assert dx>=13 and dy>=13
            z = b*(y+dy)-a*(x+dx)+h[v]
            if limit is None:
                if z!=floor:
                    continue
            elif z>=limit or x+dx>capacity(40,'L'):
                continue
            todo.append((v,x+dx,y+dy,path+(cell,),seen))


def row_price(rows,band):
    row,last,x,y = start(band,band)
    for c,e,m,w in rows[1:]:
        row,last,dx,dy = step(band,band,row,last,(e,m,pages(m,w)))
        x += dx
        y += dy
    return row,last,x,y


def prices(rows,band):
    return row_price(rows,band)[2:]


def spectrum(raw):
    # Prune by least possible completion cost. Stop on the first repeated
    # pair of exact priced vertex and lower bound, regardless of depth.
    net,end,_ = build(raw,1,(1398,3310))
    h = potentials(net,end,2,5)
    head,loop,_ = pieces()
    paths,repeats = [],[]
    x,y = start(2,1)[2:]
    todo = [(0,5*y-2*x+h[0],(head[0],),())]
    while todo:
        u,d,rows,prior = todo.pop()
        if u==end:
            paths.append((d,rows))
            continue
        key = u,d
        if key in prior:
            j = prior.index(key)+1
            repeats.append((rows[:j],rows[j:]))
            continue
        for v,dx,dy,cell in net[u]:
            z = d+5*dy-2*dx+h[v]-h[u]
            assert z>=d
            if z<LIMIT:
                todo.append((v,z,rows+(cell,),prior+(key,)))
    (prefix,cycle), = repeats
    assert len(cycle)==12 and cycle==tuple(loop[1:]+loop[:1])
    assert len(paths)==len(set(paths))==51
    # A period returns all the information needed by both repricings.
    for band,dx,dy in [(1,516,216),(2,540,220)]:
        r,k,x,y = row_price(prefix,band)
        assert row_price(prefix+cycle,band)==(r,k,x+dx,y+dy)
    family = []
    expanded = set()
    for d,rows in paths:
        x = prices(rows,2)[0]
        m,y = prices(rows,1)
        assert d==5*y-2*x
        if rows[:len(prefix)]!=prefix:
            assert x<=capacity(40,'L')
            expanded.add((d,x,m,y,rows))
            continue
        family.append((d,x,m,y,len(rows)))
        for t in range((capacity(40,'L')-x)//540+1):
            new = prefix+cycle*t+rows[len(prefix):]
            expanded.add((d,x+540*t,m+516*t,y+216*t,new))
    assert sorted(family)==[(7287,2919,2803,2625,87),(7300,2760,2652,2564,84)]
    print('First repeats',len(repeats),'prefix cells',len(prefix),'period',len(cycle),
          'bases',len(paths),'repeatable',len(family))
    return expanded


def versions(x,m,y,e):
    # A full middle-width fit cannot use the narrow headers for its charge.
    assert m<=x and y<=capacity(26,e)
    v = next((i for i in range(10,41) if capacity(i,e)>=(m if i<=26 else x)),41)
    u = next(i for i in range(10,27) if capacity(i,e)>=y)
    return v,u


def classify(local):
    raw = transitions(local,states=candidate())
    tight = []
    for b,d,y in [(1,7263,2465),(2,41360,2563)]:
        exact = sorted(walks(raw,b))
        assert [(z,x,p,len(rows)) for z,x,p,rows in exact]==[(d,2531,y,83)]*2
        tight.append([rows for z,x,p,rows in exact])
    assert tight[0]==tight[1] and len(set(tight[0]))==2
    assert [i for i,(u,v) in enumerate(zip(*tight[0]),1) if u!=v]==[47,50,53]
    print('Same two 83-cell tight walks at both widths, differing cells 47 50 53')
    # A smaller aligned width is bounded by 26-L capacity. Expanding all
    # native headers from middle to wide costs at most two bits per run.
    assert 41*capacity(26,'L')<39*capacity(40,'L')
    assert 2*7263>LIMIT and 7263+5*39-2*41>LIMIT
    assert min(COUNTS)==7263
    found = []
    for d,x,y,rows in sorted(walks(raw,1,LIMIT)):
        m,z = prices(rows,1)
        assert prices(rows,2)[0]==x and z==y
        assert advance(rows)==('',3)
        found.append((d,x,m,y,rows))
    assert len(set(found))==len(found)
    assert set(found)==spectrum(raw)
    assert Counter(d for d,*_ in found)==COUNTS
    assert len({r[:4] for r in found})==86
    # A narrow plan of z bits would reprice at no more than z+3*floor(z/25).
    z = capacity(9,'L')
    assert all(min(m,y)>z+3*(z//25) for d,x,m,y,rows in found)
    assert min(d for d,x,m,y,rows in found if y<=m)==7270
    print('Below',LIMIT,'with wide X through',capacity(40,'L'),len(found),
          'labelled walks, 86 price triples, minimum score saving middle bits 7270')
    for e,goal in zip('LMQH',(7280,7287,7280,7287)):
        pairs = []
        for d,x,m,y,rows in found:
            if y<=capacity(26,e):
                v,u = versions(x,m,y,e)
                if v<=40 and u<v:
                    pairs.append((d,v,u))
        assert min(t[0] for t in pairs)==goal
        wide = min((d,v,u) for d,v,u in pairs if v>=27)
        assert wide[0]==7287
        print(e,'wide start',wide)
        print(e,'minimum score for version reduction',goal,'first example',min(pairs)[1:])
    x0 = capacity(29,'H')+1
    assert x0==5609 and 13*((x0+44)//45)>capacity(9,'H')
    assert 5*3704-2*x0==7302 and 5*3704-2*(x0+1)==LIMIT-1
    assert min(y for d,x,m,y,rows in found if x>=x0)==3705
    assert any((x,y,len(rows))==(5619,3705,147) for d,x,m,y,rows in found)
    print('30-H threshold',x0,'minimum',3705,'at 23-H')
    return found


def image(tag,e,rec):
    d,x,m,y,rows = rec
    text = ''.join(c for c,a,b,w in rows)
    raw = b''.join(w for c,a,b,w in rows)
    tape = list(cells(text,raw))
    assert tape==[(b,c,w) for c,a,b,w in rows]
    (OUT/f'{tag}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    fixed = [shortest(text,tape,b,aligned=True) for b in range(3)]
    optimum = [shortest(text,tape,b) for b in range(3)]
    assert (fixed[2].bits,fixed[1].bits)==(x,m)
    assert optimum[1].bits==min(m,y)
    v,u = versions(x,m,y,e)
    assert v==version([p.bits for p in fixed],e) and v<=40
    assert min(u,v)==version([p.bits for p in optimum],e)
    route = [(a,b,b''.join(t[-1] for t in g))
             for (a,b),g in groupby(rows,key=lambda t:t[1:3])]
    base = fixed[1 if v<=26 else 2]
    for label,k,price,segments in [('aligned',v,base.bits,base.segments),('shifted',u,y,route)]:
        assert len(stream(k,segments))==price
        path = OUT/f'{tag}-{label}.png'
        path.write_bytes(render(text,raw,e,k,segments))
        path.with_suffix('.segments').write_text(
            ''.join(f'{a} {b} {w.hex()}\n' for a,b,w in segments),encoding='ascii')
    print(tag,len(rows),'cells',base.bits,'to',y,'bits',f'{v}-{e}',f'{u}-{e}','verified')


def verify():
    found = classify(list(table()))
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT/'prices.csv').open('w',encoding='ascii',newline='') as out:
        sheet = writer(out,lineterminator='\n')
        sheet.writerow(['score','X_wide','X_middle','Y_middle','cells','walks'])
        for key,n in sorted(Counter((*r[:4],len(r[4])) for r in found).items()):
            sheet.writerow([*key,n])
    for tag,e,d,i in [('equal-a','L',7263,0),('equal-b','L',7263,1),('bits','L',7270,0),
                      ('L','L',7280,0),('Q','Q',7280,0),('M','M',7287,0),('H','H',7287,0),
                      ('wide-L','L',7287,16)]:
        image(tag,e,[r for r in found if r[0]==d][i])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
