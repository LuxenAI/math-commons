"""Backward obstruction for the reverse J=100, d=u=a=0 row at Q432.
Run python3 reverse_gate.py.
"""
from collections import defaultdict,deque
from mappings import HANZI, alphabet, units, SHARED
from pair_l import PAGES, Rule, reverse_seed

def catalogue():
    pages={e:defaultdict(set) for e in (*PAGES,20,26,28,29)}
    starts=defaultdict(set)
    shared=set()
    for c,words in alphabet():
        if c.isascii():
            continue
        data=units(c)
        for x in words:
            k=len(x)==2 and x==data.get(20)
            d=len(x)-1-int(k or x==HANZI.get(c))
            if c in SHARED:
                shared.add(Rule(x,SHARED[c],d))
            if d:
                continue
            mask=sum(1<<e for e,w in data.items() if w==x)
            for e,y in data.items():
                if e in (20,26,28,29):
                    assert len(x)<=len(y)
                if len(x)>len(y) and x.startswith(y):
                    assert e in PAGES and len(y)==1 and not k and mask==1<<29
                    starts[e].add((x[1:],mask))
                pages[e][y].add((x,mask))
    assert reverse_seed(shared)==(0xa4,0xa1,False)
    assert {e:{q.hex() for q,_ in s} for e,s in starts.items()}=={9:{'ae'},15:{'b1'},21:{'a6'}}
    return pages,starts


def closure(initial,rules,multi):
    # Physical order is C,D,S,26. The lag has base bytes pending.
    # During a multibyte page, lag never increases. If y overlaps
    # its own x at positive lag then the result has length at most
    # |x|-1 <= 1, too short for the necessary A1 A4 pair.
    seen=set(initial)
    todo=deque(seen)
    while todo:
        q,prev=todo.popleft()
        assert b'\xa1\xa4' not in q
        if multi and len(q)<2:
            continue
        for n in range(1,min(len(q),3 if multi else 1)+1):
            for x,mask in rules.get(q[:n],()):
                if mask&prev:
                    continue
                r=q[n:]+x
                if len(r)>13:
                    continue
                state=r,mask
                if state not in seen:
                    seen.add(state)
                    todo.append(state)
    return seen


def possible(initial,rules):
    letters={b for q,_ in initial for b in q}
    while True:
        size=len(letters)
        for y,row in rules.items():
            if all(b in letters for b in y):
                for x,_ in row:
                    letters.update(x)
        if size==len(letters):
            return 0xa1 in letters and 0xa4 in letters


def verify():
    pages,starts=catalogue()
    expected={9: (1,{}),15:(73607,{22:406110,20:450966,28:144387,29:207569}),
              21:(2,{6:309,28:2,29:2})}
    for c,roots in sorted(starts.items()):
        first=closure(roots,pages[c],False)
        counts={}
        for d,rows in pages.items():
            if d!=c and possible(first,rows):
                counts[d]=len(closure(first,rows,d not in PAGES))
        assert (len(first),counts)==expected[c]
        print('C',c,'visited',len(first),'D closures',counts,flush=True)
    print('No contiguous A1 A4 before S')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
