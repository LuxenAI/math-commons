"""Reverse 76-bit retained interval. See PREFIX76.md."""
from math import inf

from larger import TMP, tables
from pair_l import catalogue, reverse_seed, checked_distances
from reverse_hanzi import arcs, shared_tail
from round_price import passes, WORDS, LEADS


def overflow(c, wrap):
    """Optional reversed UTF-8 prefix, reversed S pairs, mark, reversed S pairs."""
    assert not wrap
    if 0x80 <= c <= 0xbf:
        yield 0, 8
        yield 11, 8
        yield 8, 9
        yield 9, 10
    if 0xc2 <= c <= 0xf4:
        yield 0, 11
        yield 8, 11
        if c >= 0xe0:
            yield 9, 11
        if c >= 0xf0:
            yield 10, 11
    for i, b in enumerate(LEADS, 12):
        if bytes((b, c)) in WORDS:
            for st in (0, 11, 6):
                yield st, i
        if c == b:
            yield i, 6
    if c == 0xa4:
        for st in (0, 11, 6):
            yield st, 1
    yield from shared_tail(c)


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'prefix76-words.txt'
    tables(path)
    with path.open() as table:
        for line in table:
            x,y,page,mode,_,_ = line.split()
            if page == '26':
                assert len(bytes.fromhex(y)) - len(bytes.fromhex(x)) <= 2
    shared,pages = catalogue(path)
    seed = reverse_seed(shared)
    assert seed == (0xa4,0xa1,False) and LEADS == [0xa1,0xa3,0xf5]
    contained, longer = {}, {}
    for page, row in pages.items():
        rules = [(x[::-1],y,d) for x,y,d in row if min(x) >= 128]
        _,pairs = checked_distances([(x,y[0],d) for x,y,d in rules])
        if seed not in pairs:
            continue
        if page == 22:
            assert {x[:-1] for x,y,_ in rules if len(x)>1 and x.endswith(y)} == {b'\xa0'}
            assert {x for x,y,_ in rules if y==b'\xa0'} == {b'\xa0',b'\xa0\xc2'}
        contained[page] = passes(rules,False,50,None,edges_for=arcs,states=8)
        longer[page] = passes(rules,False,50,None,edges_for=overflow,states=15)
        print('Page',page,'contained',contained[page],'longer',longer[page],flush=True)
    assert contained == {7:inf,21:45,22:inf,23:39}
    assert longer == {7:26,21:45,22:17,23:37}
    print('Verified the three necessary alternatives for a reverse 76-bit interval')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
