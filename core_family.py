"""Certify the two required parallel-sign blocks for a family of fixed input pairs."""
from collections import Counter, defaultdict
from functools import cache
from itertools import groupby, product
from math import comb
from pathlib import Path

import core_encode
from core_lengths import layouts
from emit import render, stream
from joint_floor import whole
from optimize import capacity, HEADER
from parallel_reverse import prepare, segments
from projection import SET
from source_eci import single

PAIR = b'\x81a'
LETTERS = '÷≤●∵◆↑∥‖′'
COPIES = (6,2,4,4,4,4,3,2,4)
START = (0,b'')


def expand(layout):
    # The earlier rate proof omitted the more expensive of two spellings.
    assert layout[8]==(('∥',20,8,PAIR),)
    return layout[:8]+(layout[8]+(('∥',20,4,PAIR),),)+layout[9:]


def structure(groups):
    texts = set()
    offsets = Counter()
    pairs = 0
    for rows in groups:
        t = ''.join(row[0][0] for row in rows)
        assert all(c==t[i] for i,row in enumerate(rows) for c,e,m,w in row)
        assert core_encode.layout(t)==rows
        assert len(t)==64 and t not in texts
        texts.add(t)
        assert t[:20]=='”±÷≤●∵◆↑∥‖′∩℃⊥￥＄∠♀△”'
        assert t[21:48:2]=='§∫臧媛娟樽愚大湮按偌模雍贡'
        assert t[48:]=='乱鞐柁釆铎佃ｵ襍璧星邯漯崖豈比亥'
        assert ''.join(c for c,_ in groupby(t[20:48:2]))==LETTERS
        second = t.rindex('∥')
        offsets[second] += 1
        count = 1
        for i,row in enumerate(rows):
            raw = {w for c,e,m,w in row}
            assert all(a==b or not a.startswith(b) for a in raw for b in raw)
            if i in (8,second):
                assert set(row)=={('∥',20,m,PAIR) for m in (4,8)}
                assert all(e!=20 for c,e,m,w in rows[i-1]+rows[i+1])
            elif i in range(20,46,2) and t[i]==t[i+2]:
                assert len(raw)==COPIES[LETTERS.index(t[i])]
                count *= len(raw)
            else:
                assert len(row)==1
            if len(row)>1:
                assert len(rows[i-1])==len(rows[i+1])==1
        pairs += count
    assert offsets=={32+2*k:comb(6+k,6)*(6-k) for k in range(6)}
    # [x^5] product of 1/(1-r*x) for the nine spelling counts r.
    poly = [1]+[0]*5
    for r in COPIES:
        for k in range(1,6):
            poly[k] += r*poly[k-1]
    assert pairs==poly[5]==940145 and len(texts)==comb(13,5)==1287
    print('Texts',len(texts),'distinct fixed inputs',pairs)
    print('Second event by zero-based position',sorted(offsets.items()))


def initial(rows,t):
    # Allow C++ to guess afresh on every scalar, even inside a segment.
    raw = b''.join(row[0][-1] for row in rows[:10])
    assert all(len({w for c,e,m,w in row})==1 for row in rows[:10])
    assert ord(t[0])!=raw[0] and len(raw)==20
    live = [set() for _ in range(21)]
    live[0].add(0)
    for i in range(17):
        for p in live[i]:
            for j in range(i+1,i+5):
                if any(single(e,raw[i:j])==t[p] for e in (3,20,26,29,32)):
                    live[j].add(p+1)
    assert live[16]=={8} and not any(live[17:])


@cache
def assignments(w):
    result = defaultdict(list)
    for e in SET:
        c = single(e,w)
        if c:
            result[c].append(e)
    return dict(result)


def blocks(rows,*,guess_limit=None,declared_only=False):
    # A raw node (i,r) has the remaining bytes r of the previous choice
    # to read before the next choice at position i. It carries no constraint
    # on the number of scalars either competing decoder has completed.
    words = [sorted({w for c,e,m,w in row}) for row in rows]+[[]]
    t = ''.join(row[0][0] for row in rows)
    if declared_only:
        # A separate no-ECI proof covers this branch. A declaration
        # before any data is still required on the explicit branch.
        assert guess_limit is None and ord(t[0]) not in {w[0] for w in words[0]}
    elif guess_limit is None:
        initial(rows,t)

    @cache
    def prefixes(node,n):
        i,pending = node
        out = []
        for w in ([pending] if pending else words[i]):
            child = i+int(not pending),w[1:]
            out.append((child,w[:1]))
            if n>1:
                out.extend((u,w[:1]+v) for u,v in prefixes(child,n-1))
        return out

    if guess_limit is not None:
        # For texts whose initial bytes allow a longer apparent no-ECI
        # prefix, carry every possible raw node until even this relaxation dies.
        assert ord(t[0]) not in {w[0] for w in words[0]}
        guessed = {START}
        for i,c in enumerate(t):
            guessed = {u for v in guessed for u,w in prefixes(v,4)
                       if any(single(e,w)==c for e in (3,20,26,29,32))}
            if not guessed:
                break
        assert not guessed and i==guess_limit

    prev = []
    live = {START}
    for c in t:
        edges = []
        for v in live:
            for u,w in prefixes(v,4):
                assert w not in (b'\xfe\xff',b'\xff\xfe',b'\xef\xbb\xbf')
                for e in assignments(w).get(c,()):
                    edges.append((v,u,e,w))
        live = {u for v,u,e,w in edges}
        prev.append(edges)
    prefixes.cache_clear()
    stop = (len(t),b'')
    assert stop in live
    # Keep only extendible scalar paths, and concatenate every possible
    # nonempty constant-assignment block starting at the current node.
    graph = [None]*len(t)
    back = {stop:[]}
    for p in reversed(range(len(t))):
        row = defaultdict(list)
        for v,u,e,w in prev[p]:
            if u not in back:
                continue
            row[v].append((e,u,p+1,w))
            row[v].extend((e,z,k,w+x) for a,z,k,x in back[u] if a==e)
        back = graph[p] = dict(row)
    return t,graph


def parser(graphs,expected=(231,10)):
    # Replay every candidate JS segment through the actual QR bit parser.
    cases = set()
    for t,graph in graphs:
        for p,row in enumerate(graph):
            for edges in row.values():
                for e,u,k,w in edges:
                    assert whole(e,w)==t[p:k]
                    cases.add((e,w))
    assert (len(cases),max(len(w) for e,w in cases))==expected
    valid = prepare({(e,w):('',w,{(len(w),1):[(0,0,e)]}) for e,w in cases})

    @cache
    def parse(e,w):
        if not w:
            return [((), '')]
        choices = []
        for n in range(1,len(w)+1):
            for code in segments(e,w[:n]):
                if code not in valid:
                    continue
                s = valid[code][0]
                if '\ufffd' in s:
                    continue
                for path,t in parse(e,w[n:]):
                    choices.append((((code[0],w[:n],s),)+path,s+t))
        return choices
    return parse,valid


def cover(rows,t,graph,parse,marked=None,expected_nodes=60):
    # Work backward with C++ scalar position p, raw node v and JS
    # position start. Preserve all choices, including splits within words.
    stop = (len(t),b'')
    live = [defaultdict(set) for _ in range(len(t)+1)]
    live[-1][stop].add(len(t))
    ways = defaultdict(list)
    for p in reversed(range(len(t))):
        for v,edges in graph[p].items():
            for e,u,k,w in edges:
                for path,s in parse(e,w):
                    for end in live[k].get(u,()):
                        start = end-len(s)
                        if start>=0 and t[start:end]==s:
                            live[p][v].add(start)
                            ways[p,v,start].append((k,u,end,e,path))
    # Now inspect all and only choices reachable from the true start.
    todo = [(0,START,0)]
    seen = set()
    if marked is None:
        marked = {8:1,t.rindex('∥'):2}
    assert all(t[i]=='∥' for i in marked)
    count = 0
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        p,v,start = key
        if p==len(t):
            continue
        for k,u,end,e,path in ways[key]:
            count += 1
            todo.append((k,u,end))
            assert v==(start,b'') and u==(end,b'')
            for i,lead in marked.items():
                if start<=i<end:
                    assert start==i and end==i+1 and p==i+lead
                    assert k==p+1 and e==20 and t[p]=='‖'
                    assert path in (((4,PAIR,'∥'),),((8,PAIR,'∥'),))
            q = start
            for m,w,s in path:
                # Factor the segment using the same page and mode.
                data = {b''}
                for i in range(q,q+len(s)):
                    legal = {x for c,a,h,x in rows[i] if (a,h)==(e,m)}
                    data = {a+b for a in data for b in legal}
                assert w in data
                q += len(s)
            assert q==end
    assert (len(t),stop,len(t)) in seen and len(seen)==expected_nodes
    return count


def attain(rows,t,valid):
    # Check whole merged JS segments and C++ assignment runs for every
    # possible combination. Only unfinished runs and offsets affect the rest.
    active = {(0,0,b'',b'',0,0)}
    for j,row in enumerate(rows+(('',),)):
        nxt = set()
        for a,h,run,part,p,q in active:
            for label in row:
                _,e,m,w = label if label else (None,0,0,b'')
                i,s = p,q
                if (a,h)!=(e,m):
                    if part:
                        code, = (z for z in segments(a,part) if z[0]==h)
                        assert valid[code][0]==t[q:j]
                    s = j
                if a!=e and run:
                    out = whole(a,run)
                    assert t.startswith(out,p)
                    i += len(out)
                nxt.add((e,m,(run if a==e else b'')+w,
                         (part if (a,h)==(e,m) else b'')+w,i,s))
        active = nxt
    assert active=={(0,0,b'',b'',len(t),len(t))}


@cache
def step(prev,label):
    c,e,m,w = label
    assert m in (4,8,13) and e in SET
    body = 8*len(w) if m==4 else 13
    return tuple(body+12*(prev[1]!=e)+v*(prev[1:3]!=(e,m)) for v in HEADER[m])


def plus(a,b):
    return tuple(x+y for x,y in zip(a,b,strict=True))


@cache
def local(before,row,after):
    # Both neighbors are fixed. Each raw choice can be optimized independently.
    groups = defaultdict(list)
    for z in row:
        costs = plus(step(before,z),step(z,after))
        groups[z[-1]].append((costs,z))
    out = []
    for i in range(3):
        selected = core_encode.choices(before,row,after,i)
        assert len(selected)==len(groups) and {x[-1] for x in selected}==groups.keys()
        for x in selected:
            assert x in row
            assert plus(step(before,x),step(x,after))[i]==min(v[i] for v,z in groups[x[-1]])
    for w,options in groups.items():
        costs = tuple(map(min,zip(*(v for v,z in options),strict=True)))
        label = min(options,key=lambda a:a[0][1])[1]
        out.append((len(w),costs,label))
    return tuple(out)


def histogram(rows,variables=7):
    # Factor the price at the independent variable positions.
    # Keep one middle-band attaining plan per bucket to render examples.
    base = (0,0,0)
    fixed = 0
    root = None,0,0,b''
    choices = []
    for i,row in enumerate(rows):
        prev = rows[i-1] if i else (root,)
        if len(row)>1:
            assert len(prev)==len(rows[i+1])==1
            choices.append((i,local(prev[0],row,rows[i+1][0])))
        else:
            fixed += len(row[0][-1])
            if len(prev)==1:
                base = plus(base,step(prev[0],row[0]))
    assert len(choices)==variables
    data = {(fixed,base):(1,())}
    for i,options in choices:
        nxt = {}
        for (n,price),(count,partial) in data.items():
            for size,delta,label in options:
                key = n+size,plus(price,delta)
                old,path = nxt.get(key,(0,partial+((i,label),)))
                nxt[key] = count+old,path
        data = nxt
    return data


@cache
def version(level,middle):
    # No member fits versions 1 to 9. All examples fit below 27.
    return next(v for v in range(10,27) if capacity(v,level)>=middle)


def example(rows,edits,bits,levels):
    target = Path('out/core-family')
    target.mkdir(exist_ok=True,parents=True)
    path = [row[0] for row in rows]
    for i,x in edits:
        path[i] = x
    text = ''.join(c for c,e,m,w in path)
    raw = b''.join(w for c,e,m,w in path)
    assert len(raw)==126 and bits==2016
    assert core_encode.solve(text,raw,1).bits==bits
    (target/'input.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    indexes = (8,text.rindex('∥'))
    for modes in product((8,4),repeat=2):
        for i,m in zip(indexes,modes,strict=True):
            path[i] = '∥',20,m,PAIR
        name = ''.join({8:'K',4:'B'}[m] for m in modes)
        segs = [(e,m,b''.join(x[-1] for x in part))
                for (e,m),part in groupby(path,key=lambda z:z[1:3])]
        price = bits+9*modes.count(4)
        assert len(stream(10,segs))==price
        (target/(name+'.txt')).write_text(''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs))
        for level in levels:
            v = version(level,price)
            png = render(text,raw,level,v,segs)
            (target/f'{name}-{level}.png').write_bytes(png)
            print(name,level,price,'bits in version',v,'verified')


def census(groups):
    table = Counter()
    best = None
    for rows in groups:
        for (n,prices),(count,edits) in histogram(rows).items():
            table[n,prices] += count
            bits = prices[1]
            if 2015<=bits<=2016 and best is None:
                best = rows,edits,bits
    assert table.total()==940145 and len(table)==1692
    assert min(p[0] for n,p in table)==1883>capacity(9,'L')
    folder = Path('out/core-family')
    folder.mkdir(exist_ok=True,parents=True)
    with (folder/'prices.csv').open('w') as f:
        print('bytes,narrow,middle,wide,inputs',file=f)
        for (n,prices),count in sorted(table.items()):
            print(n,*prices,count,sep=',',file=f)
    print('Distinct length and price buckets',len(table))
    for n in range(122,133):
        entries = {p:v for (size,p),v in table.items() if size==n}
        print(n,sum(entries.values()),'inputs, minima',list(map(min,zip(*entries))))
    for level,counts in zip('LMQH',([40168,88182],[4611,5875],[49625,88557],[2054,4755]),strict=True):
        transitions = Counter()
        for (n,prices),count in table.items():
            versions = tuple(version(level,prices[1]+inc) for inc in (0,9,18))
            transitions[versions] += count
        gains = [sum(v for k,v in transitions.items() if k[0]<k[i]) for i in (1,2)]
        assert gains==counts
        print(level,'smaller with both Kanji compared to one or none',gains)
        print('Versions (KK, KB, BB) and counts',sorted(transitions.items()))
    example(*best,'MH')


def verify():
    groups = [expand(rows) for rows in layouts()]
    structure(groups)
    graphs = [blocks(rows) for rows in groups]
    parse,valid = parser(graphs)
    for rows,(t,graph) in zip(groups,graphs,strict=True):
        cover(rows,t,graph,parse)
        attain(rows,t,valid)
    print('Checked both directions and all declaration boundaries.')
    census(groups)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
