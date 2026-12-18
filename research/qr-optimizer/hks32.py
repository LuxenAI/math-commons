"""Exclude a Kanji bridge before the dot in 23 cells and 32 singleton words."""
from collections import Counter, defaultdict
from math import inf
from subprocess import run, check_output

import hs_price
from larger import TMP, tables
from pair_l import DOT, Rule, catalogue, checked_distances, predecessors
from round_price import arcs, passes
from span35 import predecessors as undo
from third_price import entries

CELLS,WORDS,EXCESS=23,32,7


def native(path):
    starts,rules=hs_price.catalogue(path)
    pages=[defaultdict(set) for _ in range(3)]
    for (kind,x),row in rules.items():
        if kind=='G':
            continue
        p='HKS'.index(kind)
        for y,d,dot in row:
            assert not dot or p==2 and (0xb7 in x or 0x50 in x)
            assert len(x)<3 or d==2
            assert p or 0xa1<=min(y)<=max(y)<=0xfe
            pages[p][y].add(Rule(x,y,d))
    # Independently enumerate every one-byte overlap for each phase.
    for group,count in zip(pages,(155,146,4)):
        cases={(y[-1:],x[:-1],d) for y,row in group.items() for x,_,d in row
               if len(x)>1 and x[-1]==y[0]}
        assert len(cases)==count
        assert cases=={(r,q,2-left) for r in {y[-1:] for y in group}
                       for q,left in undo(group,r,2)}
    print('One-byte overlaps H 155 K 146 S 4')
    return starts,pages


def forward(starts,pages):
    lines=[f'{CELLS} 2 {len(starts)}',*(q.hex() for q in sorted(starts))]
    for p,rules in enumerate(pages):
        for y,row in sorted(rules.items()):
            for x,_,d in sorted(row):
                lines.append(f'{p} {x.hex()} {y.hex()} {d} {int(p==2 and y==DOT)}')
    exe=TMP/'hks32-forward'
    run(['g++','-std=c++20','-O3','hks32.cpp','-o',exe],check=True)
    log=check_output([exe],input=('\n'.join(lines)+'\n').encode()).splitlines()
    assert log.pop().split()==[b'0',b'62187',b'1655318',b'414859']
    marked=defaultdict(set)
    for line in log:
        count,d,word=line.split()
        q=bytes.fromhex(word.decode())
        assert int(d)==2 and q.endswith(DOT) and 14<=int(count)<=CELLS
        # C must spend three d. Even allowing the other two on
        # additional shared cells, the marked state cannot extend.
        if int(count)<CELLS:
            assert not any((q+y).startswith(x) for row in pages[2].values()
                           for x,y,fee in row if fee<=EXCESS-2-3)
        marked[len(q)].add(q)
    assert {n:len(qs) for n,qs in marked.items()}=={8:39,10:108,12:414,14:324}
    print('Native states H 62187 K 1655318 S 414859. First dot leaves 885 queues at d=2')
    return marked


def edges(words):
    # A compact acyclic automaton. The pass engine uses start 0 and
    # accepting state 2. Share nodes with identical continuations.
    arcs=defaultdict(list)
    nodes={}
    def layer(qs,root=False):
        if qs=={b''}:
            return 2
        groups=defaultdict(set)
        for q in qs:
            groups[q[0]].add(q[1:])
        key=tuple((c,layer(group)) for c,group in sorted(groups.items()))
        if key not in nodes:
            i=0 if root else len(nodes)+3
            nodes[key]=i
            for c,j in key:
                arcs[c].append((i,j))
        return nodes[key]
    assert layer(words,True)==0
    return arcs,len(nodes)+2


def tail_controls(shared,pages):
    # C receives at least 3 d. A bad C crossing is separately
    # excluded in LAST_GROUP.md, even on pages 13 and 16.
    seeds=predecessors(shared)
    prices={}
    for p,rules in pages.items():
        _,pair=checked_distances([(x,y[0],d) for x,y,d in rules])
        need=min(pair.get((i,0xa4,w),inf) for i,w in seeds)
        if need<inf:
            prices[p]=need
    assert prices=={7:4,21:7,22:2,23:9}
    for wrap in (True,False):
        assert passes(pages[22],wrap,WORDS,2)==inf
    # Known attainable prices from ROUND_PRICE.md. Include the exact
    # low byte and a split dot to test both automata and actual costs.
    for word,d,want in [('8ba7a1a4',3,120),('7da7a1a4',3,120),
                        ('a7a7a1a4',4,80),('a7a1a4a1b1',5,72),
                        ('a4a1a1a1b1',2,696)]:
        graph,k=edges({bytes.fromhex(word)})
        assert passes(pages[22],False,want,d,trace={},states=k,
                      edges_for=lambda c,w:graph.get(c,()))==want
    print('C needs 3 d. Only 7 or 22 through 5 d. Five attainable controls checked')


def costly_tail(marked,pages):
    for n,words in sorted(marked.items()):
        graph,k=edges(words)
        for p in (7,22):
            bits=passes(pages[p],False,8*WORDS,5,trace={},states=k,
                        edges_for=lambda c,wrap:graph.get(c,()))
            assert bits==inf
        print('Length',n,'queues',len(words),'automaton size',k,'no tail on 7 or 22')


def entrances(pages):
    def language(c,wrap):
        for i,j in arcs(c,wrap):
            if c>=128 or (not wrap and i==j==0):
                yield i,j
    out=set()
    for p in (7,22):
        for d in (3,4):
            for wrap in (False,True):
                row=entries(pages[p],wrap,8*WORDS,d,edges_for=language)
                assert p==22 or not row
                out.update((q,d) for q in row)
    assert Counter(d for q,d in out)=={3:64,4:26906}
    return out


def reverse(starts,pages,queues,*,cells=CELLS,excess=EXCESS,
            states_ks=55269,states_h=202220):
    H,K,S=pages
    H={y:[r for r in row if 0xa1<=min(r.x)<=max(r.x)<=0xfe]
       for y,row in H.items()}
    def possible(q,phase):
        # All pending bytes are a suffix of the emitted native pairs.
        # Use the latest compatible phase for each whole pair.
        for end in range(len(q),1,-2):
            pair=q[end-2:end]
            if phase>=2 and pair in S:
                continue
            if phase>=1 and pair in K:
                phase=1
            elif pair in H:
                phase=0
            else:
                return False
        return True

    # 3: after the first dot, 2: before it, 1: in K.
    frontier={(q,d,3) for q,d in queues if possible(q,2)}
    assert Counter(d for q,d,p in frontier)=={3:34,4:4207}
    seen=set()
    openings=defaultdict(set)
    for n in range(cells):
        new=set()
        for q,d,p in frontier:
            if p>=2:
                dot=q.endswith(DOT)
                if not dot or p==3:
                    for z,left in undo(S,q,excess-d):
                        if len(z)+n+1>cells or not possible(z,2):
                            continue
                        if dot:
                            new.add((z,excess-left,2))
                        if p==2 or DOT in z or z.startswith(DOT[1:]):
                            new.add((z,excess-left,p))
            if p<=2:
                for z,left in undo(K,q,excess-d):
                    if len(z)+n+1>cells:
                        continue
                    if possible(z,0) and 0xa1<=min(z)<=max(z)<=0xfe:
                        openings[n+1].add((z,excess-left))
                    if possible(z,1):
                        new.add((z,excess-left,1))
        seen.update(frontier)
        frontier=new-seen
    assert not frontier and len(seen)==states_ks
    print('C entrances after pair check 4241. Reverse K and S states',len(seen))
    seen=set()
    for n in range(1,cells):
        current=openings[n]-seen
        seen.update(current)
        for q,d in current:
            assert q not in starts
            for z,left in undo(H,q,excess-d):
                if len(z)+n+1<=cells and possible(z,0):
                    openings[n+1].add((z,excess-left))
    assert len(seen)==states_h
    print('Reverse H states',len(seen),'no matching starter')


PROBE = r"""
#define main interval_search
#define QR_HKS32
#include "narrow_l.cpp"
#undef main
int main() {
    Tight f(false);
    for (int i=0;i<1024;i++) {
        f.lim={104+12*!!(i&1),23+!!(i&2),18,32+!!(i&4),!!(i&8),
               3,7+!!(i&16),8,!!(i&32),1};
        f.reverse=i&64;
        Tight::State s;
        s.headers=i&128 ? 80:52;
        s.mode=i&256 ? 4:8;
        s.page=20;
        s.marked=i&512;
        if (f.excludesHKS32(s)!=(i==0)) return 1;
        s.page=29;
        if (f.excludesHKS32(s)) return 2;
    }
}
"""


def guard():
    exe=TMP/'hks32-probe'
    run(['g++','-std=c++20','-O1','-DQR_SHORT','-DQR_HIGH','-DQR_WIDTH',
         '-DQR_ROUND','-I.','-x','c++','-','-o',exe],input=PROBE.encode(),check=True)
    run([exe],check=True)
    print('Guard checked on 2048 retained pattern and state combinations')


def verify():
    TMP.mkdir(exist_ok=True)
    guard()
    path=TMP/'hks32-rules.txt'
    tables(path)
    starts,native_rules=native(path)
    shared,pages=catalogue(path)
    tail_controls(shared,pages)
    assert set(shared)=={r for group in native_rules[2].values() for r in group}
    costly_tail(forward(starts,native_rules),pages)
    reverse(starts,native_rules,entrances(pages))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
