"""Independent finite-horizon check of native QR middle-width savings."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import native_limit
from optimize import capacity

ROOT=Path(native_limit.__file__).resolve().parent
EMPTY=0,()
DOT=ord('·')


def unpack(num):
    result=[]
    while num:
        num,c=divmod(num,65536)
        assert c
        result.append(c)
    return tuple(result)


def network():
    f=ROOT/'native_length_states.txt'
    data=f.read_bytes()
    assert sha256(data).hexdigest()=='e2df17188486c43b36cd8128c70916737a74c93f19d2e3f519543a3a21d4a3e7'
    allowed={(q>>48,unpack(q%(1<<48))) for q in map(int,data.split())}
    assert len(allowed)==5826 and EMPTY in allowed
    local=list(native_limit.table())
    char={}
    aligned=defaultdict(set)
    for p,c,r,t,e,m,w in local:
        if c:
            assert char.setdefault((m,w),c)==c
        if p==r==0 and c==t:
            aligned[m,w].add(e)
    assert len(aligned)==len(char)==13977
    rules=defaultdict(set)
    for p,c,r,t,e,m,w in local:
        pages=frozenset(aligned[m,w])
        if m==8:
            assert pages=={20}
        else:
            assert m==13 and pages and pages<={29,30}
        rules[p,c].add((r,unpack(t),e,pages,char[m,w]==DOT))
    arcs={}
    for src in sorted(allowed):
        p,pending=src
        outgoing=set()
        if src==EMPTY:
            for (r,c),opts in rules.items():
                if r!=0 or not c:
                    continue
                for after,out,e,pages,dot in opts:
                    if out and c==out[0]:
                        dest=after,out[1:]
                        assert dest in allowed
                        outgoing.add((dest,e,pages,dot))
        else:
            head=pending[0] if pending else 0
            for after,out,e,pages,dot in rules[p,head]:
                dest=after,pending[1:]+out
                if dest in allowed:
                    outgoing.add((dest,e,pages,dot))
        arcs[src]=outgoing
    assert len(arcs[EMPTY])==6
    print('Residuals',len(arcs),'edge classes',sum(map(len,arcs.values())))

    initial=EMPTY,None,frozenset(),False
    states=[initial]; ids={initial:0}
    graph=[]; ends=set()
    for src,last,old,seen in states:
        if src==EMPTY and seen:
            ends.add(len(graph))
        edges=set()
        for dest,e,pages,dot in arcs[src]:
            # The active aligned segment must fit the intersection of
            # all pages in its run. At its first conflict start afresh.
            shared=old&pages
            state=dest,e,shared or pages,seen or dest!=EMPTY
            if state not in ids:
                ids[state]=len(states)
                states.append(state)
            kanji=20 in pages
            header=14 if kanji else 18
            aligned_cost=0 if shared else 12+header
            same_mode=(20 in old)==kanji
            competing=12*(last!=e)+header*(last!=e or not same_mode)
            edges.add((ids[state],25+competing-aligned_cost,aligned_cost-30,dot))
        graph.append(sorted(edges))
    print('Priced nodes',len(graph),'edges',sum(map(len,graph)),'ends',len(ends))
    return graph,ends


def potential(graph,ends,strict):
    # Synchronous reverse relaxation over at most k steps, length ignored.
    h={v:(0,0) for v in ends}
    rev=defaultdict(list)
    for u,row in enumerate(graph):
        for v,x,y,dot in row:
            if not strict or not dot:
                rev[v].append((u,x,y))
    changed=h.copy()
    count=0
    while changed:
        assert count<=len(graph)
        updates={}
        for v,(a,b) in changed.items():
            for u,x,y in rev[v]:
                value=a+x,b+y
                if (u not in h or h[u]>value) and (u not in updates or updates[u]>value):
                    updates[u]=value
        h.update(updates)
        changed=updates
        count+=1
    assert all(h[v]<=(0,0) for v in ends)
    for v,row in rev.items():
        if v not in h:continue
        for u,x,y in row:
            assert h[u]<=(x+h[v][0],y+h[v][1])
    print('No-dot' if strict else 'All','reverse rounds',count,'live',len(h),'minimum',h[0])
    return h


def layers(graph,ends,h,cutoff,strict=False):
    """Exact state vectors below the strict B cutoff, with a suffix bound."""
    at={0:(0,0)}
    answers={}
    earlier={}
    for n in range(1,98):
        layer={}
        for u,(b,d) in at.items():
            for v,x,y,dot in graph[u]:
                if (strict and dot) or v not in h or b+x+h[v][0]>=cutoff:
                    continue
                price=b+x,d+y
                if v not in layer or price<layer[v]:
                    layer[v]=price
        at=layer
        if not at:
            assert strict and n==86
            print('No-dot affordable set empty at',n)
            return answers
        end=ends & at.keys()
        if end:
            answers[n]=min(at[v] for v in end)
        if n>=85 and n<=97:
            earlier[n]=at
    assert not strict and earlier[85]==earlier[97]
    size=len(earlier[97])
    assert size=={2074:1054,2110:1756}[cutoff]
    print('Strict cutoff',cutoff,'identical layers 85 and 97, priced entries',size)
    return answers


def check_endpoints(answers):
    """Enumerate equal-price candidates across every physically possible length."""
    from csv import DictReader
    assert max(capacity(26,e) for e in 'LMQH')<13*1024
    expected={}
    for e in 'LMQH':
        limits=[capacity(v,e) for v in range(1,27)]
        for n in range(79,1+limits[-1]//13):
            b,d=answers[n if n<85 else 85+(n-85)%12]
            p=43*n+d
            m=p+b-25*n
            if max(p,m)>limits[-1]:
                continue
            v=next(i for i,bits in enumerate(limits,1) if p<=bits)
            u=next(i for i,bits in enumerate(limits,1) if m<=bits)
            assert 10<=min(v,u) and max(v,u)<=26
            expected[n%12,e]=b,-d,n,v,u,p,m,p-m
    with (ROOT/'out/native-saving-period.csv').open(encoding='ascii') as f:
        for row in DictReader(f):
            key=int(row['length_mod_12']),row['level']
            price=tuple(int(row[k]) for k in ('B_floor','aligned_deficit','last_length',
                'aligned_version','minimum_version','aligned_bits','minimum_bits','bits_saved'))
            assert price==expected.pop(key)
    assert not expected
    print('Checked all 48 capacity endpoints by enumeration')


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    graph,ends=network()
    assert (len(graph),sum(map(len,graph)),len(ends))==(17006,48342,8)
    all_h=potential(graph,ends,False)
    assert all_h[0]==(1967,-830)
    ans=layers(graph,ends,all_h,2074)
    assert min(ans)==79
    early=((2051,-1012),(2038,-986),(2033,-964),(2028,-960))
    cycle=((1988,-904),(1983,-878),(1982,-852),(1973,-882),(1968,-856),
           (1967,-830),(1980,-860),(1979,-834),(1992,-808),(1999,-860),
           (2012,-834),(2001,-930))
    for n in range(79,98):
        assert ans[n]==(cycle[n%12] if n>=83 else early[n-79])
    print('All-cell (B, P-43n) lengths 79..82',early)
    print('All-cell (B, P-43n) by residue from length 83',cycle)
    check_endpoints(ans)

    # The following calculations use the 5,826 residuals. Lifting them
    # beyond lead three requires a separate coverage proof through B<2110.
    print('Additional checks on the retained residual graph')
    extra=layers(graph,ends,all_h,2110)
    assert min(extra)==75 and all(extra[n]==ans[n] for n in ans)
    start=((2105,-932),(2100,-906),(2095,-880),(2090,-854))
    assert tuple(extra[n] for n in range(75,79))==start
    print('All-cell (B, P-43n) lengths 75..78',start)
    h=potential(graph,ends,True)
    assert h[0]==(2088,-750)
    strict=layers(graph,ends,h,2110,True)
    suffix=((2091,-828),(2098,-802),(2093,-776),(2088,-750),
            (2089,-724),(2102,-698),(2109,-728))
    assert strict==dict(enumerate(start+suffix,75))
    print('No-dot (B, P-43n) lengths 75..85',start+suffix)


if __name__=='__main__':
    verify()
