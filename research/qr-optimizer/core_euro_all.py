"""Exclude competing explicit-ECI encodings for every shortest euro-sign core."""
from collections import Counter
from math import prod

from core_encode import read_product, solve
from core_family import attain, blocks, cover, local, parser
from core_word_bounds import ROOT


def compared(layouts):
    # Admit arbitrary C++ and JS scalar counts at every declaration.
    # The implicit branch is separate and is priced in core_implicit.py.
    rows = list(layouts.values())
    count = 0
    seen = set()
    sample = []
    # Keep only a small set of representative graphs for the union of
    # JS block queries, and extend the parser when more queries appear.
    for i in range(0,len(rows),1000):
        batch = rows[i:i+1000]
        graphs = [blocks(s,declared_only=True) for s in batch]
        before = len(seen)
        for t,g in graphs:
            cases = {(e,w) for row in g for arcs in row.values() for e,u,k,w in arcs}
            if not cases<=seen:
                seen.update(cases)
                sample.append((t,g))
        if len(seen)!=before:
            parse,valid = parser(sample,(len(seen),max(len(w) for e,w in seen)))
        for s,(t,g) in zip(batch,graphs,strict=True):
            count += cover(s,t,g,parse,marked={},expected_nodes=74)
            attain(s,t,valid)
    assert len(seen)==238 and count==6118189
    print('Declared graphs, distinct blocks, surviving choices',len(rows),len(seen),count)


def verify():
    layouts = read_product('core_template83.txt')
    count = 0
    for t,rows in layouts.items():
        assert len(t)==len(rows)==83
        count += prod(len({x[-1] for x in r}) for r in rows)
        for i,r in enumerate(rows):
            assert all(c==t[i] for c,e,m,w in r)
            if len(r)>1:
                a, = rows[i-1]
                b, = rows[i+1]
                # Independently price all raw alternatives against neighbors.
                local(a,r,b)
                assert all(w==z or not w.startswith(z) for *_,w in r for *_,z in r)
    assert len(layouts)==44506 and count==86417496
    print('All text and raw combinations',count)
    compared(layouts)
    found = Counter()
    for item in (ROOT/'core_euro_fits.tsv').read_text(encoding='utf8').splitlines():
        t,h,n,_ = item.split('\t')
        r = bytes.fromhex(h)
        path = solve(t,r,1)
        assert path.bits==int(n) and all(e for e,m,w in path.segments)
        assert path==solve(t,r,1,declared_only=True)
        found[path.bits] += 1
    assert found=={2720:3,2723:12,2725:3,2726:15,2727:13,2728:18}
    print('All 64 declared 19-H fits retain their exact prices',sorted(found.items()))


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
