"""Where can the first B7 come from before the dot? See DOT_SOURCE.md."""
from array import array
from collections import defaultdict
from heapq import heappop, heappush
from pathlib import Path
from subprocess import check_output, run

from cuts import proofs
from emit import render, stream
from larger import TMP, tables
from mappings import CODECS, SHARED, units
from optimize import capacity, certify
from pair_l import DOT, catalogue
from phase_prices import edges
from projection import floor
from round_price import arcs
from round_witness import cost, finish, pack
from third_price import entries


B7 = b'\xb7'
SOURCES = {bytes.fromhex(x): d for x, d in
           [('a2b6', 1), ('e3808b', 2), ('efbc97', 2)]}


def check_sources(pages):
    shared = pages[30]
    assert {x for x, y, *_ in shared if y == DOT} == {B7, b'\xc2\xb7'}
    supply = {(x, y, d) for x, y, d, *_ in shared if B7 in y and B7 not in x}
    assert {x: d for x, y, d in supply} == SOURCES
    pairs = {y for _, y, *_ in shared}
    for x, y, d in supply:
        assert d == SOURCES[x] and y[1:] == B7 and y[:1] != b'\xc2'
        # The final one or two bytes cannot be a prefix of an S pair.
        assert all(x[-1:] != t[:1] and x[-2:] != t for t in pairs)
    # Each source has an actual three-step realization through the dot.
    for x, y, d in supply:
        bridge = b'' if y[0] == 0xa1 else b'\xa1'
        q = x + bridge
        for a, b in ((x, y), (bridge + y[:1], b'\xa1\xb1' if not bridge
                              else b'\xa1\xa3'), (B7, DOT)):
            assert any(u == a and v == b for u, v, *_ in shared)
            assert (q+b).startswith(a)
            q = (q+b)[len(a):]
            assert q
    print('Three S sources checked with three-cell paths')


def cheap_ends(path):
    _, pages = catalogue(path)

    def high(c, wrap):
        if c >= 128:
            yield from arcs(c, wrap)

    for d, m, count in [(4, 10, 7), (4, 11, 13), (5, 9, 1)]:
        # ROUND_PRICE.md proves the lower counts, two-mark page
        # restrictions and minimum d at fewer than 87 C words.
        roots = set()
        for p in (7, 22):
            for wrap in (False, True):
                row = entries(pages[p], wrap, 8*m, d, edges_for=high)
                assert not row or p == 22 and not wrap
                roots.update(row)
        assert len(roots) == count
        if d == 4:
            for q in roots:
                assert q.count(b'\xa4') == 1 and q.endswith(DOT)
                assert len(q) >= 4 and q[-4:-2] not in SHARED.values()
        else:
            assert roots == {bytes.fromhex('a7a1a4a1b1')}
        print('C words through', m, 'at d', d, 'high entrances', len(roots))


def prices(rules, allow_s):
    """Reconstruct the projected sources, keeping actual byte keys."""
    by = defaultdict(set)
    costs, work = {}, []

    def offer(key, val):
        if val < costs.get(key, 30000):
            costs[key] = val
            heappush(work, (val, key))

    def source(x, val):
        offer((x[:2], False), val)

    if allow_s:
        for x, d in SOURCES.items():
            source(x, 2*d)
    for x, y, d, *_ in rules:
        assert min(x) >= 128 and len(y) == 1 and y[0] >= 128
        by[y].add((x, 1+2*d))
        if y == B7 and B7 not in x:
            source(x, 1+2*d)
    while work:
        val, (key, wrap) = heappop(work)
        if costs[key, wrap] != val:
            continue
        for x, price in by[key[:1] if wrap else key[-1:]]:
            if len(key) == 1:
                source(x, val+price)
            elif wrap:
                offer((x[-1:]+key[-1:], False), val+price)
            else:
                offer((key[:1]+x[:1], True), val+price)
    return costs


PROBE = r"""
#define main narrow_driver
#define QR_DOT_SOURCE
#include "narrow_l.cpp"
#undef main
int main() {
    Tight f(false);
    string x,y;
    int p,m,hit;
    Mask mask;
    while (cin>>x>>y>>p>>m>>mask>>hit) {
        if (p>=3 && p<=24 && m==4)
            f.add({unhex(x),unhex(y),mask,p,true,bool(hit)},m);
    }
    if (!cin.eof()) return 1;
    for (int p=3;p<=24;p++) if (!f.fixed[p].empty())
    for (int room=0;room<=1;room++) {
        auto& t=f.sources[p][room];
        t.build(f.fixed[p],room);
        cout.write((const char*)t.cost.data(),t.cost.size()*sizeof(int));
    }
    auto test=[&](int page,string q,int h,int m,int d,bool expected){
        f.lim={104,h,0,m,0,0,d,0,0,1};
        Tight::State s;
        s.headers=page==30 ? 80:52;
        s.page=page;
        s.mode=page==30 ? 13:4;
        if(f.canSupplyDot(unhex(q),s)!=expected) throw runtime_error(q);
    };
    test(4,"a1a8",3,10,5,true);
    test(4,"a1a8",3,9,5,false);
    test(4,"a1a8",2,10,5,false);
    test(4,"a1a7a7",1,13,4,true);
    test(4,"a1a7a7",1,12,4,false);
    test(30,"a2b6a1",3,24,4,true);
    test(30,"a2b6a1",2,24,4,false);
    test(30,"efbc97a1",3,24,5,true);
    test(30,"e3808b",3,24,5,true);
    test(30,"a150",1,0,0,true);
    test(30,"b7",1,0,0,true);
    return cout ? 0:2;
}
"""


def verify_cpp(path, pages):
    exe = TMP/'dot-source-probe'
    run(['g++', '-std=c++20', '-O1', '-DQR_SHORT', '-DQR_HIGH',
         '-DQR_WIDTH', '-DQR_ROUND', '-I.', '-x', 'c++', '-', '-o', exe],
        input=PROBE.encode(), check=True)
    with path.open('rb') as data:
        actual = array('i', check_output([exe], stdin=data))
    slots = [(bytes([a]), False) for a in range(128, 256)]
    slots += [(bytes([a, b]), w) for w in (False, True)
              for a in range(128, 256) for b in range(128, 256)]
    n = 0
    for p in sorted(pages.keys()-{30}):
        for room in (False, True):
            costs = prices(pages[p], room)
            expected = array('i', (costs.get(s, 30000) for s in slots))
            assert actual[n:n+len(slots)] == expected, (p, room)
            n += len(slots)
    assert n == len(actual) == 1315840
    print(n, 'C++ prices and eleven guard cases checked')


def example(d):
    if d == 4:
        prefix = [(28,'a1','a1a8'), (29,'a8','a1a7'), (22,'a1','a8'),
                  (3,'a7','a7'), (29,'a8','a1a7'), (4,'a7','a7')]
        mid = [(4,'a1','b7'), (4,'a7','a7'), (4,'a7','a7'), (30,'b7','a1a4')]
        tail = bytes.fromhex('a7c088a7d088a7a3c2bb')
    else:
        assert d == 5
        prefix = [(29,'a1','a1b1'), (15,'b1','e0'), (29,'e0','a8a1'), (4,'a8','a8')]
        mid = [(4,'a1','b7'), (30,'a8','a1a7'), (30,'b7','a1a4'), (30,'a1','a1b1')]
        tail = bytes.fromhex('c088a7d088a7a3c2bb')
    text, q = '', b''
    old, body = [], []
    for p, a, b in prefix + mid:
        x, y = bytes.fromhex(a), bytes.fromhex(b)
        c = y.decode('euc_kr' if p == 30 else CODECS[p])
        text += c
        assert x in units(c).values() and cost(c, x) == 0
        assert y == (SHARED[c] if p == 30 else units(c)[p])
        body.append((p, 13 if p == 30 else 4, y))
        old.append(x)
        assert (q+y).startswith(x)
        q = (q+y)[len(x):]
        assert q and min(q) >= 128
        if len(old) == len(prefix):
            assert p == 4 and q.hex() == ('a1a7a7' if d == 4 else 'a1a8')
    text += tail.decode('cp1251')
    old.extend(finish(q, tail, d))
    raw = b''.join(old)
    expanded = pack(body+[(22, 4, tail)])
    assert raw == b''.join(y for _, _, y in expanded)
    m = len(tail) + sum(p == 4 for p, _, _ in mid)
    h = sum(p == 30 for p, _, _ in mid)
    assert (h, m, m+2*d) == ((1, 13, 21) if d == 4 else (3, 10, 20))
    print('d', d, 'm', m, 'h', h, 'score', m+2*d, text, raw.hex())
    return text, raw, expanded


def physical(folder, d):
    text, raw, expanded = example(d)
    v = next(v for v in range(1, 41) if len(stream(v, expanded)) <= capacity(v, 'L'))
    price = len(stream(v, expanded))
    assert (v, price) == (3, 385 if d == 4 else 315)
    (folder/f'd{d}-route.png').write_bytes(render(text, raw, 'L', v, expanded))
    print('Prescribed expanded bits', price, 'level L')
    for flag in (False, True):
        v, plan, png = certify(text, raw, 'L', flag)
        assert (v, plan.bits) == ({4: ((4, 456), (3, 361)),
                                   5: ((4, 464), (3, 315))}[d][flag])
        assert next(proofs(text, raw, flag))['bits'] == plan.bits
        if flag:
            assert floor(text, raw, 0) == plan.bits
        name = 'expanded' if flag else 'base'
        (folder/f'd{d}-{name}.png').write_bytes(png)
        print('Optimized', name, v, 'L', plan.bits, 'bits, independent cuts and both readers')


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'dot-source-transitions.txt'
    tables(path)
    pages = edges(path)
    check_sources(pages)
    verify_cpp(path, pages)
    cheap_ends(path)
    folder = Path('out/dot-source')
    folder.mkdir(parents=True, exist_ok=True)
    for d in (4, 5):
        physical(folder, d)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
