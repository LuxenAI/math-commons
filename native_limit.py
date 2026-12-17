"""Absolute savings from declared native shifts at completed lead at most two."""
from collections import defaultdict, deque
from functools import cache
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from emit import render, stream
from mappings import HANZI, PLAIN, SHARED, reversible
from native_exact import readings, shortest
from native_pair import cells
from optimize import HEADER, band_of, capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-limit'
DOT = PLAIN['·']
DUAL = set(SHARED.values()) - {DOT}
LO = 65535
BOTH = (1 << 32)-1


def table():
    """All aligned cells, all usable local C++ transitions, plus empty-queue rules."""
    kanji = {chr(i): w for i in range(65536)
             if (w := reversible(chr(i))) and len(w) == 2}
    rows = [(c,m,w) for m,words in ((8,kanji),(13,{**HANZI,'·':DOT}))
            for c,w in sorted(words.items())]
    chars = {c for c,m,w in rows}
    assert (len(rows),len(chars),len(DUAL)) == (13977,10404,113)
    prefixes = {c.encode()[:i] for c in chars for i in range(1,len(c.encode()))}
    assert len(prefixes)==368 and not any(c.isascii() for c in chars)
    ids = {p:i for i,p in enumerate([b'']+sorted(prefixes))}
    # A transition carries starting prefix, consumed scalar, ending prefix,
    # completed C++ output, ECI, native mode and raw bytes.
    local = []
    by_word,by_first = defaultdict(list),defaultdict(list)
    openers = set()
    for c,m,w in rows:
        by_word[w].append((c,m))
        if w[1:] in prefixes:
            by_first[w[:1]].append((c,m,w))
        aligned = set()
        for e,s,r in readings(w,b''):
            if any(u not in chars for u in s) or (r and r not in prefixes):
                continue
            assert not r or (not s and e==26)
            assert len(s)<=2
            if len(s)==2:
                assert s[-1]!=c
                if s[0]==c:
                    openers.add((c,m,w,e,s[1]))
            if s==c:
                aligned.add(e)
            local.append((b'',c,r,s,e,m,w))
        assert aligned==set(pages(m,w)), (c,m,w,aligned)
    assert openers=={('”',13,b'\xa1\xb1',15,'±')}
    # Finish a previous UTF-8 prefix by matching either one or two bytes.
    for u in sorted(chars):
        b = u.encode()
        for c,m,w in by_first[b[-1:]]:
            local.append((b[:-1],c,w[1:],u,26,m,w))
        if len(b)==3:
            for c,m in by_word[b[1:]]:
                local.append((b[:1],c,b'',u,26,m,b[1:]))
    empty = [(p,None,r,'',e,m,w) for p,c,r,s,e,m,w in local if p and s==c]
    assert (len(local),len(empty))==(167880,15)
    print('Cells, scalars, local transitions, empty-queue rules',
          len(rows),len(chars),len(local),len(empty))
    for p,c,r,s,e,m,w in local+empty:
        yield ids[p],ord(c) if c else 0,ids[r],sum(ord(x)<<(16*i)
            for i,x in enumerate(s)),e,m,w


def pages(mode,word):
    if mode==8:
        return (20,)
    if word==DOT:
        return (30,)
    return (29,30) if word in DUAL else (29,)


def viable(local):
    data = ''.join(f'{p} {c} {r} {t}\n' for p,c,r,t,*_ in local)
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'live'
        run(['g++','-O3','-std=c++17',ROOT/'native_limit.cpp','-o',exe],check=True)
        result = check_output([exe],text=True,input=data)
    count,*live = map(int,result.split())
    assert (count,len(set(live)))==(2105763,45281)
    return set(live)


def graph():
    local = list(table())
    live = viable(local)
    rules = defaultdict(list)
    for p,c,r,t,e,m,w in local:
        rules[(p<<32)|c].append((r,t,e,m,w))
    edges = defaultdict(list)
    edges[-1].append((ord('±'),15,13,PLAIN['”']))
    for u in sorted(live):
        tail = (u & BOTH)>>16
        for r,t,e,m,w in rules[u & (~BOTH | LO)]:
            if tail and t>LO:
                continue
            v = (r<<32) | tail | (t<<(16 if tail else 0))
            if v in live:
                edges[u].append((v,e,m,w))
    assert not edges[0] and sum(map(len,edges.values()))==131089
    print('Reachable, viable, edges including opener',2105763,len(live),131089)
    return edges


@cache
def charge(b,last,e,m):
    """Excess over 13 payload bits. Narrow Hanzi on 29 gets a singleton rebate."""
    page,mode,discount = last
    new = (e,m)!=(page,mode)
    rebate = int(b==0 and new and m==13 and e==29)
    add = 12*(e!=page)+HEADER[m][b]*new-rebate+discount*(not new)
    return add,(e,m,rebate)


@cache
def baseline(b,row,m,choices):
    nxt = {}
    for e in choices:
        for last,cost in row:
            extra,key = charge(b,last,e,m)
            value = cost+extra
            if key not in nxt or value<nxt[key]:
                nxt[key] = value
    low = min(nxt.values())
    return low,tuple(sorted((key,v-low) for key,v in nxt.items()))


def lift(edges,b):
    init = (0,0,0)
    states = [(-1,init,((init,0),))]
    index = {states[0]:0}
    adj = []
    ends = []
    for u,last,row in states:
        outgoing = []
        if u==0:
            ends.append(len(adj))
        for v,e,m,w in edges[u]:
            y,key = charge(b,last,e,m)
            x,new_row = baseline(b,row,m,pages(m,w))
            target = (v,key,new_row)
            if target not in index:
                index[target] = len(states)
                states.append(target)
            if b:
                assert (x-y)%2==0
            outgoing.append((index[target],x-y))
        adj.append(outgoing)
    counts = len(adj),sum(map(len,adj)),len(ends)
    assert counts==((228339,679033,1) if b==0 else (132506,384201,1))
    print('Band',b,'states, edges, ends',*counts)
    return adj,ends[0]


def bound(adj,end,num,den,constant,cycle=False):
    # Work queue discovers a potential. The final edge scan is the certificate.
    h = [None]*len(adj)
    h[0] = 0
    q = deque([0])
    active = bytearray(len(adj))
    while q:
        i = q.popleft()
        active[i] = 0
        z = h[i]-num
        for j,gain in adj[i]:
            value = z+den*gain
            if h[j] is None or value>h[j]:
                h[j] = value
                if not active[j]:
                    q.append(j)
                    active[j] = 1
    assert h[0]==0 and h[end]==-constant and None not in h
    assert all(h[j]>=h[i]+den*g-num for i,row in enumerate(adj) for j,g in row)
    print(f'  {den} S <= {num} n - {constant}')
    if cycle:
        # Successively remove vertices without a tight predecessor.
        # The residue supplies an actual closed walk with zero reduced cost.
        incoming = [0]*len(adj)
        for i,row in enumerate(adj):
            for j,g in row:
                if h[j]==h[i]+den*g-num:
                    incoming[j] += 1
        queue = [i for i,d in enumerate(incoming) if not d]
        for i in queue:
            for j,g in adj[i]:
                if h[j]==h[i]+den*g-num:
                    incoming[j] -= 1
                    if not incoming[j]:
                        queue.append(j)
        assert len(queue)<len(adj)
        print('  Tight cycle exists')


def verify():
    edges = graph()
    for b in range(3):
        adj,end = lift(edges,b)
        bound(adj,end,47 if b==0 else 48,5,(3943,3942,3972)[b],True)
        bound(adj,end,13 if b==0 else 15,1,(1103,1259,1267)[b])
        del adj


def peak(t,segments):
    q,p = '',b''
    k = pos = 0
    for e,m,data in segments:
        for i in range(0,len(data),2):
            (s,p), = [(s,r) for a,s,r in readings(data[i:i+2],p) if a==e]
            q += s
            assert q.startswith(t[pos])
            q = q[1:]
            pos += 1
            k = max(k,len(q))
    assert pos==len(t) and not q and not p
    return k


def witness(n):
    t,h = (ROOT/f'native_limit{n}.txt').read_text(encoding='utf8').splitlines()
    return t,bytes.fromhex(h)


def examples():
    OUT.mkdir(parents=True,exist_ok=True)
    for n,x,y in ((85,(2774,2927,3057),(2772,2911,3049)),
                  (89,(2980,3147,3289),(2932,3081,3229))):
        t,r = witness(n)
        (OUT/f'M-{n}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        seq = list(cells(t,r))
        assert len(seq)==n and all(m==8 or HANZI.get(c)==w for m,c,w in seq)
        print(n,'cells, bit prices',x,'to',y)
        for aligned,expected in ((True,x),(False,y)):
            plans = [shortest(t,seq,b,aligned=aligned) for b in range(3)]
            assert tuple(p.bits for p in plans)==expected
            assert all(peak(t,p.segments)==(0 if aligned else 2) for p in plans)
            v = next(v for v in range(1,41) if plans[band_of(v)].bits<=capacity(v,'M'))
            if n==85:
                assert v==(15 if aligned else 14) and capacity(14,'M')==2920
                tag = 'aligned' if aligned else 'best'
                p = plans[band_of(v)]
                assert len(stream(v,p.segments))==p.bits
                (OUT/f'M-{n}-{tag}.png').write_bytes(render(t,r,'M',v,p.segments))
                print(' ',tag,v,'M',p.bits,'verified in both readers')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    examples()
    verify()
