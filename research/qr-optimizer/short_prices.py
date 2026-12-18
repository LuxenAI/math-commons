"""Verify all possible destination prices for 108-byte wins at lead >= 2."""
from collections import defaultdict
from functools import cache
from heapq import heappop, heappush
from subprocess import run

from short_lead import (INITIAL, END, HEADER, INF, OUT, TMP, band_of, capacity, certify,
                        copy, corridor, declared, expanded, factors, first, js, cpp_units, peak,
                        solve, window, words)


def tail(edges):
    """Shortest suffix in raw bytes, omitting any peak constraint."""
    rev = defaultdict(list)
    for v,row in edges.items():
        for u,_,_,_,w in row:
            rev[u].append((v,len(w)))
    dist = {END:0}
    todo = [(0,END)]
    while todo:
        d,u = heappop(todo)
        if d!=dist[u]:
            continue
        for v,n in rev[u]:
            if d+n<dist.get(v,INF):
                dist[v] = d+n
                heappush(todo,(d+n,v))
    return dist


def prices(edges,b):
    """Maximize copy price minus candidate price at each attainable winning price."""
    distance = tail(edges)

    @cache
    def steps(state):
        v,a,old,h,high = state
        result = []
        for u,c,e,m,w in sorted(edges.get(v,())):
            n = len(w)
            body = 8*n if m==4 else 13
            pay = body+12*(a!=e)+HEADER[m][b]*((a,old)!=(e,m))
            add,r = copy(h,c,w,b)
            nxt = u,e,m,r,max(high,len(u[1]))
            result.append((n+distance.get(u,INF),n,pay,add-pay,nxt,(c,w)))
        return result

    @cache
    def remaining(state,k):
        if state[0]==END:
            return 0 if k==0 and state[-1]>=2 else -INF
        return max((d+remaining(nxt,k-n) for need,n,_,d,nxt,_ in steps(state)
                    if k>=need),default=-INF)

    x,row = copy(((0,0,0),),'”',bytes.fromhex('a1b1'),b)
    y = 25+HEADER[13][b]
    start = INITIAL,15,13,row,1
    standalone = tuple(x-y+remaining(start,n-2) for n in (106,107,108))
    assert standalone==((-46,-34,-6),(-34,-22,8),(-42,-30,2))[b]
    assert max(standalone[0]+24,standalone[1]+12)<0
    layers = [{} for _ in range(109)]
    layers[2][start,y,1] = x-y,'”',bytes.fromhex('a1b1')
    ends = {}
    for k,layer in enumerate(layers):
        for (state,y,nchars),(score,text,raw) in layer.items():
            if state[0]==END:
                assert k==108 and state[-1]>=2 and score>0
                key = y,nchars,state[-1]
                if score>ends.get(key,(-INF,))[0]:
                    ends[key] = score,text,raw
                continue
            for need,n,pay,d,nxt,(c,w) in steps(state):
                if k+need>108 or score+d+remaining(nxt,108-k-n)<=0:
                    continue
                key = nxt,y+pay,nchars+1
                if score+d>layers[k+n].get(key,(-INF,))[0]:
                    layers[k+n][key] = score+d,text+c,raw+w
        layer.clear()
    print('Band',b,'(price,scalars,peak) to upper saving',
          sorted((k,v[0]) for k,v in ends.items()),flush=True)
    return ends


def check_witness(text,raw):
    assert len(text)==62 and len(raw)==108
    assert js(text,raw)['implicit'] is None and (1,3) not in cpp_units(raw[:4])[text[0]]
    [(guess,chain)] = factors(text,raw,True)
    assert not guess
    x = tuple(expanded(chain,i) for i in range(3))
    assert x==tuple(solve(text,raw,i).bits for i in range(3))
    y = tuple(declared(text,raw,i).bits for i in range(3))
    assert (x[1],y[1])==(2322,2314)
    assert window((text,raw))[0]=={(0,0):y}
    OUT.mkdir(exist_ok=True,parents=True)
    for name,emit,prices,want in (('previous',certify,x,13),('paired',first,y,12)):
        v,plan,png = emit(text,raw,'M')
        assert v==want and prices[band_of(v)]==plan.bits<=capacity(v,'M')
        assert all(prices[band_of(i)]>capacity(i,'M') for i in range(1,v))
        if name=='paired':
            assert peak(text,plan)==2
        file = OUT/f'2314-M-{name}'
        file.with_suffix('.png').write_bytes(png)
        file.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {w.hex()}\n' for e,m,w in plan.segments))
        print(name,v,'M',prices,'both readers',flush=True)


def verify():
    # Run short_lead.py first for the transition tables and the exclusions.
    run([TMP/'depth','49','60','lead-bytes',TMP,'cap','3'],check=True)
    edges = words(corridor(3,49,60))
    expected = ((), (2284,2289,2293,2298,2305,2310,2314,2319),
                    (2360,2363,2367,2370,2385,2388,2392,2395))
    matches = {}
    for b in range(3):
        ends = prices(edges,b)
        assert {k:r[0] for k,r in ends.items()}=={(y,62,2):(8 if b==1 else 2)
                                                   for y in expected[b]}
        for (y,s,h),(delta,text,raw) in sorted(ends.items()):
            for v in range(1,41):
                if band_of(v)!=b:
                    continue
                for level in 'LMQH':
                    if y<=capacity(v,level)<y+delta:
                        assert y+delta<=capacity(v+1,level) and band_of(v+1)==b
                        matches[v,level,y] = text,raw
    assert set(matches)=={(12,'M',2314),(12,'M',2319)}
    print('All possible version savings',sorted(matches),flush=True)
    check_witness(*matches[12,'M',2314])


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
