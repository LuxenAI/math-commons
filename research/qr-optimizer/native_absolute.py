"""Minimum cost of a declared QR reader shift at each of the three widths."""
from collections import defaultdict
from heapq import heappop,heappush
from io import StringIO
from itertools import groupby
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory

from emit import render,stream
from native_bias import check_bias
from native_carry import certificate,changes,table,trim
from native_dot import advance,pieces
from native_limit import charge
from native_pair import cells
from native_residue import transitions
from native_run_floor import SEGMENTS
from native_short import OPENER
from optimize import capacity

ROOT = Path(__file__).resolve().parent
STATES = ROOT/'native_absolute_states.txt'
WEIGHTS = ROOT/'native_absolute_weights.txt'
SMALL = ROOT/'native_absolute_small.txt'
OUT = ROOT/'out'/'native-absolute'
LIMIT = 2169
MINIMA = 2103,2200,2296


def relaxed(last,e,m):
    """Lower bound using the Byte discount for every 29 Hanzi segment."""
    header = 12 if m==8 else 15 if e==29 else 16
    return 13+12*(e!=last[0])+header*((e,m)!=last[:2])


def prepare(local):
    # Reuse only the label alphabet. There are no aligned charges or potentials.
    _,_,chars,values,prefixes = certificate('weights',2,1)
    labels = sorted({s for s,_,_ in values})
    idx = {k:i for i,k in enumerate([None]+labels)}
    assert len(idx)==57
    dual,_,rows = changes(local,dict.fromkeys(chars,(0,0)),dict.fromkeys(prefixes,0),idx)
    price = lambda s: (s[0],8 if s[1]==20 else 13) if s else (0,0)
    data = StringIO()
    print(idx[15,31],13,len(dual),*sorted(dual),file=data)
    assert relaxed((0,0),15,13)==41
    for s in idx:
        for _ in range(4):
            print(41,13,file=data)
        for k in labels:
            c = relaxed(price(s),*price(k))
            a = k[0],20 if k[1]==20 else 29
            label = a if a in idx else k
            assert price(label)==price(k)
            rebate = relaxed((0,0),*price(k))-c
            assert 0<=rebate<=28 and c>=13
            if s:
                assert rebate==relaxed((0,0),*price(s))-relaxed(price(k),*price(s))
            else:
                assert not rebate
            print(idx[label],c,file=data)
    for row in trim(rows):
        assert not any(row[7:])
        print(*row,file=data)
    return data.getvalue()


def search(data,small=False):
    total,left,clip,path = (1857,817,425,SMALL) if small else (LIMIT,859,455,WEIGHTS)
    assert min(left,total-left-13)>clip
    check_bias(data,path)
    flags = ['-DPRICE_SCALE=1',f'-DCUT_RADIUS={clip}']
    if not small:
        flags.append('-DCOVER')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'cut'
        run(['g++','-std=c++17','-O3',*flags,ROOT/'native_carry.cpp','-o',exe],check=True)
        args = [exe,str(left),str(total-left),path]
        if not small:
            args.extend(['joins',STATES])
        result = check_output(args,text=True,input=data)
    assert 'Forward ' in result and 'Reverse ' in result
    if not small:
        assert result.startswith('Candidate residuals 114\n') and 'Cheaper joins covered ' in result
    print(result,end='')
    print('Disjoint at' if small else 'All cheaper shifts covered at',total)


def candidate():
    ids = [int(x) for x in STATES.read_text(encoding='ascii').splitlines()]
    assert ids==sorted(set(ids)) and len(ids)==114 and ids[:2]==[0,OPENER]
    for x in ids:
        assert (x>>48)<369 and not (x>>32)&65535
        assert (x&65535) or not (x>>16)&65535
    return set(ids)


def distances(net,start):
    dist = {start:0}
    queue = [(0,start)]
    while queue:
        z,u = heappop(queue)
        if dist[u]!=z:
            continue
        for v,w,_ in net[u]:
            if z+w<dist.get(v,10**12):
                dist[v] = z+w
                heappush(queue,(z+w,v))
    for u in dist:
        assert all(w>0 and dist[v]<=dist[u]+w for v,w,_ in net[u])
    return dist


def solve(raw,band):
    """Count tight labelled walks and extract the first attaining each price."""
    first = pieces()[0][0]
    opening = OPENER,(15,13,0)
    end = 0,(26,13,0)
    base = 41+2*max(band,0)
    assert first[:3]==('”',15,13)
    net,rev = defaultdict(list),defaultdict(list)
    queue = [opening]
    seen = {opening}
    for key in queue:
        u,last = key
        for v,(e,m,_),cell in raw[u]:
            if band<0:
                cost,k = relaxed(last,e,m),(e,m,0)
            else:
                add,k = charge(band,last,e,m)
                cost = 13+add
            target = v,k
            if target not in seen:
                queue.append(target)
                seen.add(target)
            net[key].append((target,cost,cell))
            rev[target].append((key,cost,cell))
    assert {s for s in seen if not s[0]}=={end}
    d,h = distances(net,opening),distances(rev,end)
    assert d.keys()==h.keys()==seen
    if band<0:
        live = {q for q,k in seen if base+d[q,k]+h[q,k]<LIMIT}
        assert live==raw.keys()
    count = {end:1}
    pick = {}
    for key in sorted(h,key=h.get):
        if key==end:
            continue
        winners = [(v,cell) for v,w,cell in net[key] if h[key]==h[v]+w]
        count[key] = sum(count[v] for v,c in winners)
        pick[key] = winners[0]
    path = [first]
    here = opening
    while here!=end:
        here,cell = pick[here]
        path.append(cell)
    result = base+h[opening]
    assert result==base+d[end]
    print('Band',band,'states',len(seen),'minimum',result,'paths',count[opening],'first length',len(path))
    return result,count[opening],path


def spelling(path,band):
    segments = []
    for (e,m),g in groupby(path,key=lambda x:x[1:3]):
        words = b''.join(w for c,a,t,w in g)
        if band==0 and e==29 and m==13 and len(words)==2:
            m = 4
        segments.append((e,m,words))
    return segments


def check_prices(local):
    raw = transitions(local,states=candidate())
    assert sum(map(len,raw.values()))==276
    assert solve(raw,-1)[0]==MINIMA[0]
    assert SEGMENTS==32 and max(MINIMA[b]-2*b*SEGMENTS for b in range(3))<LIMIT
    paths = []
    for b,version in enumerate((9,10,27)):
        value,count,path = solve(raw,b)
        assert value==MINIMA[b] and count==1
        assert advance(path)==('',2)
        assert value==len(stream(version,spelling(path,b)))
        paths.append(path)
    return paths


def examples(paths):
    from native_exact import shortest
    from optimize import band_of

    OUT.mkdir(parents=True,exist_ok=True)
    assert paths[0]!=paths[1]==paths[2] and list(map(len,paths))==[67,68,68]
    for path in paths[:2]:
        size = len(path)
        text = ''.join(c for c,e,m,w in path)
        raw = b''.join(w for c,e,m,w in path)
        tape = list(cells(text,raw))
        assert tape==[(m,c,w) for c,e,m,w in path]
        (OUT/f'{size}.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
        prices = tuple(len(stream(v,spelling(path,b))) for b,v in enumerate((9,10,27)))
        assert prices==((2103,2201,2299) if size==67 else (2104,2200,2296))
        segments = spelling(path,1)
        eci = sum(1 for _ in groupby(segments,key=lambda t:t[0]))
        assert len(segments)==(49 if size==67 else 48) and eci==43
        print(size,'cells',len(segments),'segments',eci,'declarations',prices)
        for b in (0,1,2):
            (OUT/f'{size}-width-{b}.segments').write_text(
                ''.join(f'{a} {m} {w.hex()}\n' for a,m,w in spelling(path,b)),encoding='ascii')
        for e in ('M' if size==67 else 'LMQH'):
            v = next(i for i in range(1,41) if prices[band_of(i)]<=capacity(i,e))
            assert 10<=v<=26
            if size==68:
                assert v==dict(L=11,M=12,Q=15,H=17)[e]
            (OUT/f'{size}-{e}.png').write_bytes(render(text,raw,e,v,segments))
            print(size,f'{v}-{e}',prices[1],'bits, previous capacity',capacity(v-1,e))
        aligned = tuple(shortest(text,tape,b,aligned=True).bits for b in range(3))
        print('Aligned prices on this input',aligned)


def verify(small=False):
    local = list(table())
    data = prepare(local)
    if not small:
        paths = check_prices(local)
    search(data,small)
    assert max(capacity(9,e) for e in 'LMQH')==1856
    if small:
        return
    print('Unrestricted minimum shifted prices',*MINIMA)
    examples(paths)


if __name__=='__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Enable assertions')
    assert sys.argv[1:] in ([],['--small'])
    verify(bool(sys.argv[1:]))
