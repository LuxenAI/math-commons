"""Declared headers below 100 bits need at least two d in a short interval."""
from math import inf

from larger import tables, TMP
from mappings import CODECS, HANZI, SHARED, alphabet, units
from onset import catalog
from pair_l import catalogue, checked_distances, distances, predecessors, reverse_seed, Rule, PAGES


def first_pages(old):
    """Necessary intermediate pages in a forward H, D, S, C interval."""
    exact,_,seeds=catalog(old,1)
    initial={r[0] for r,(_,_,_,mode,_) in seeds if mode==13}
    assert initial=={0xa6,0xae,0xb1}
    steps={e:set() for e in (*PAGES,29,30)}
    dots=set()
    for entries in exact.values():
        for x,y,e,mode,dot in entries:
            if not (mode==13 or (mode==4 and e in PAGES)):
                continue
            c=y.decode('euc_kr' if e==30 else CODECS[e])
            assert min(y)>=128
            native=len(x)==2 and (x==units(c).get(20) or x==HANZI.get(c))
            if len(x)-1-native or min(x)<128:
                continue
            if dot:
                dots.add(x)
            if x!=y:
                steps[e].add((x[0],y))
    assert dots=={bytes([0xb7])}

    def reach(start,*pages):
        letters=set(start)
        while True:
            size=len(letters)
            for e in pages:
                for first,y in steps[e]:
                    if first in letters:
                        letters.update(y)
            if len(letters)==size:
                return letters

    h=reach(initial,29,30)
    assert h=={0xa1,0xa6,0xae,0xb1,0xc0}
    possible={e for e in PAGES if 0xb7 in reach(reach(h,e),30)}
    assert possible=={4,6}
    print('Middle singleton pages allowing B7',sorted(possible))


def verify():
    old=dict(alphabet())
    first_pages(old)
    exact,_,_=catalog(old,-1)
    pre=set()
    endpoints=set()
    for entries in exact.values():
        for x,y,page,mode,_ in entries:
            if len(x)==2 and len(y)==1 and x.endswith(y):
                assert (page in PAGES or page==0) and mode==4
                if not page:
                    endpoints.add((x,y))
            if not y.endswith(b'\x83'):
                continue
            c=y[::-1].decode('euc_kr' if page==30 else CODECS[page or 3])
            native=len(x)==2 and (x[::-1]==units(c).get(20) or x[::-1]==HANZI.get(c))
            d=len(x)-1-native
            if d>0 or len(x)+1<=len(y) or not (x+b'\x83').endswith(y):
                continue
            pre.add((page,(x+b'\x83')[:-len(y)].hex()))
    assert endpoints=={(b'\x83\xc3',b'\xc3')}
    assert pre=={(e,'83') for e in (20,22,23,24)}|{(22,'f3')}
    assert all(min(y)>=128 for y in SHARED.values())
    print('Predecessors of 83 at zero d',sorted(pre))
    TMP.mkdir(exist_ok=True)
    path=TMP/'terminal-transitions.txt'
    tables(path)
    shared,pages=catalogue(path)
    extra=Rule(b'\x83\xc3',b'\xc3',1)
    costs={}
    demands={}
    fees=predecessors(shared)
    least=inf
    for page,rules in pages.items():
        _,pairs=checked_distances([(r.x,r.y[0],r.d) for r in rules])
        for (i,wrap),fee in fees.items():
            least=min(least,fee+pairs.get((i,0xa4,wrap),inf))
        backward=[Rule(t.x[::-1],t.y[::-1],t.d) for t in rules]
        value,=distances(backward+[extra],[reverse_seed(shared)])
        _,pairs=checked_distances([(r.x,r.y[0],r.d) for r in backward+[extra]])
        if (seed:=reverse_seed(shared)) in pairs:
            demands[page]=pairs[seed]
        if value!=inf:
            costs[page]=value
    assert least==2 and demands=={7:6,21:8,22:3,23:9}
    print('Minimum forward and relaxed reverse d',least,min(demands.values()))
    assert costs=={7:779,21:1042,22:394,23:1163}
    print('Reverse pair costs allowing an unmarked terminal',costs)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
