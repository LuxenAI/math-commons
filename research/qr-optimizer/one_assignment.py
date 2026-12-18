"""One assignment beyond shared Hanzi, both directions. See ONE_ASSIGNMENT.md."""
from collections import defaultdict
from math import inf

from larger import TMP, tables
from mappings import alphabet, units
from optimize import HEADER
from pair_l import DOT, Rule, catalogue, checked_distances, reverse_seed
from round_price import LEADS, WORDS, arcs, passes
from shortest_exit import fronts, trie


def reverse_arcs(c,wrap):
    """Arbitrary bytes, A4 A1, then complete reversed shared cells or ASCII."""
    assert not wrap
    yield 0,0
    if c==0xa4:
        yield 0,1
    if c==0xa1:
        yield 1,2
    if c<128:
        yield 2,2
    for i,b in enumerate(LEADS,3):
        if bytes((b,c)) in WORDS:
            yield 2,i
        if c==b:
            yield i,2


def admissible(q):
    for wrap in (False,True):
        current={0}
        for c in q:
            current={j for i,j in arcs(c,wrap) if i in current}
        if (6 if wrap else 2) in current:
            return True
    return False


def backwards(moves,starts,limit,reverse):
    """From the terminal, undo the last assignment with free rotations.

    moves and starts are written in scan order, even for reverse intervals.
    In the reverse test the limit excludes the entire prefix through S,
    the last assignment opening and the unmarked Latin-1 word and header.
    """
    buckets=[[] for _ in range(limit+1)]
    seen=set()

    def add(q,t):
        reserve=0 if reverse else max(105,76+12*len(q))
        if t+reserve<=limit:
            buckets[t].append(q)

    for q in starts:
        add(q,0 if reverse else 8)
    for t,bucket in enumerate(buckets):
        while bucket:
            q=bucket.pop()
            if q in seen:
                continue
            seen.add(q)
            if reverse:
                assert DOT[::-1] not in q,(q.hex(),t)
            else:
                assert not admissible(q),(q.hex(),t)
            if q[-1]<128:
                add(q[-1:]+q[:-1],t)
            for x,y in moves[q[-1]]:
                z=x+q
                if len(z)>len(y) and z.endswith(y):
                    add(z[:-len(y)],t+min(8*len(y),13))
    return len(seen)


def multibyte():
    forward={e:defaultdict(set) for e in (20,26,28,29)}
    backward={e:defaultdict(set) for e in forward}
    starts=defaultdict(set)
    for c,words in alphabet():
        if c.isascii():
            continue
        for e,y in units(c).items():
            if e not in forward:
                continue
            for x in words:
                forward[e][y[-1]].add((x,y))
                backward[e][y[0]].add((x[::-1],y[::-1]))
                if len(x)<=len(y):
                    continue
                if x.endswith(y):
                    starts[e].add(x[:-len(y)])
                if len(x)==3 and len(y)==1 and x[1:2]==y:
                    starts[e].add(x[:1])
    assert starts=={20:{b'\xef',b'\xef\xbd'},29:{b'\xe4'}}
    counts={e:backwards(forward[e],seeds,390,False) for e,seeds in starts.items()}
    assert counts=={20:40183,29:2}
    print('Forward multibyte through 390',counts,flush=True)
    # The sole unmarked terminal leaves 83. No UTF-8 starts with it.
    assert not backward[26][0x83]
    counts={e:backwards(moves,[b'\x83'],143,True)
            for e,moves in backward.items()}
    assert counts[26]==counts[28]==counts[29]==1
    print('Reverse multibyte with unmarked endpoint through 344',counts,flush=True)


def singleton_rules(shared,pages):
    seed=reverse_seed(shared)
    terminal=Rule(b'\x83\xc3',b'\xc3',1)
    latin=[Rule(x[::-1],y,d) for x,y,d in pages[3]]
    assert [r for r in latin if len(r.x)>1 and r.x.endswith(r.y)]==[terminal]
    assert not any(len(x)==3 and x[1:2]==y for x,y,_ in latin)
    assert not any(y==b'\x83' for _,y,_ in latin)
    viable={}
    candidates=set()
    for e,row in pages.items():
        rules=[Rule(x[::-1],y,d) for x,y,d in row]
        # Add the unmarked endpoint freely for the pair filter.
        _,dist=checked_distances([(x,y[0],d) for x,y,d in rules+[terminal]])
        if seed not in dist:
            continue
        candidates.add(e)
        for implicit in (False,True):
            choices=rules+([terminal] if implicit else [])
            value=passes(choices,False,210,None,trace={},edges_for=reverse_arcs,states=6)
            if value<=210:
                viable[e,implicit]=value,choices
            print('Reverse',e,'unmarked permitted',implicit,'through 210',value,flush=True)
    assert candidates=={7,21,22,23}
    assert {k:v for k,(v,_) in viable.items()}=={
        (7,False):208,(7,True):208,(22,False):136,(22,True):112}
    return viable


def reverse_exclusion(viable,band,limit):
    def room(implicit):
        return limit-12-HEADER[4][band]*(1+implicit)
    cap=max(room(flag)-price for (_,flag),(price,_) in viable.items())
    reached=fronts(band,cap,-1)
    cheapest=min(reached.values())
    assert cheapest==(121,139,141)[band] and room(False)-cheapest<=210
    assert limit-cheapest-12-HEADER[4][band]-HEADER[4][band]-8==143
    groups=defaultdict(list)
    for q,p in reached.items():
        groups[p].append(q)
    checks=0
    for (e,flag),(w,rules) in viable.items():
        for p,queues in sorted(groups.items()):
            if p+w>room(flag):
                continue
            edges,n=trie(queues)
            k=passes(rules,False,room(flag)-p,None,trace={},edges_for=edges,states=n)
            assert k==inf,(e,flag,p,k,queues)
            checks+=1
    print('Band',band,'least prefix',cheapest,'trie tests',checks,
          'reverse excluded through',limit,flush=True)


def verify():
    TMP.mkdir(exist_ok=True)
    path=TMP/'one-assignment-transitions.txt'
    tables(path)
    viable=singleton_rules(*catalogue(path))
    for band,limit in enumerate((308,342,344)):
        reverse_exclusion(viable,band,limit)
    multibyte()


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
