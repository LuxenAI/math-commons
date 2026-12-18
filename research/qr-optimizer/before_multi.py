"""Check the five aligned queues and the C prices just before a final Byte group."""
from heapq import heappop, heappush
from math import inf
from pathlib import Path
from tempfile import TemporaryDirectory

from after_shift import initial
from pair_l import TMP, catalogue, checked_distances, tables
from reverse_pairs import distances
from shift_exit import backward, rules


PROBE = r'''
#define main qr_interval_main
#include "narrow_l.cpp"
#undef main

int main() {
    Tight ft(false);
    GBStart gb;
    string x,y;
    int page,mode,hit;
    Mask mask;
    while (cin>>x>>y>>page>>mode>>mask>>hit)
        gb.add({unhex(x),unhex(y),mask,page,mode==4,bool(hit)});
    if (!cin.eof()) return 2;
    ft.buildMultiPrices(gb);
    for (int p=3;p<=24;p++) {
        if (p==19 || p==20) continue;
        auto& v=ft.multiBounds.at(p);
        cout.write((char*)v.one.data(),v.one.size()*sizeof(int));
        cout.write((char*)v.pairDist.data(),v.pairDist.size()*sizeof(int));
    }
    return cout ? 0:3;
}
'''


def aligned():
    """Undo all positive-to-zero exits and all positive-to-positive rewrites."""
    pages = rules()
    strict = {(p, x.hex(), y.hex()) for p, row in pages.items() for x, y, d in row
              if len(x) == 3 and len(y) == 1 and x[1:2] == y}
    assert strict == {(20, 'efbdbd', 'bd')}
    assert initial() == {b'\xbd': 0, b'\xbd\xbd\xef': 8}
    targets = {}
    for p in (20, 29):
        row = pages[p]
        parents = backward(row)
        todo = []
        for x, y, d in row:
            if len(x) > len(y) and x.endswith(y):
                heappush(todo, (d, x[:-len(y)]))
        seen = {}
        while todo:
            d, q = heappop(todo)
            if q in seen:
                continue
            seen[q] = d
            for r, fee in parents(q):
                assert r and fee >= 0
                heappush(todo, (d + fee, r))
        expected = ({'efbd': 2, 'bdef': 2, 'efbdbdef': 4} if p == 20
                    else {'e4': 2, 'd1': 3})
        assert {q.hex(): d for q, d in seen.items()} == expected, seen
        print('Page', p, 'minimum d', expected, flush=True)
        targets.update({q: 128*d + 1 for q, d in seen.items()})
    return targets


def compare(path):
    targets = aligned()
    _, pages = catalogue(path)
    actual = distances(path, PROBE)
    i = 0
    for page in (*range(3, 19), *range(21, 25)):
        moves = [(x, y[0], 128*d + 1) for x, y, d in pages.get(page, ())]
        one, pairs = checked_distances(moves, targets)
        for c in range(256):
            assert min(10**8, one[c]) == actual[i+c], (page, c)
        i += 256
        for j in range(131072):
            key = j//512, (j//2) % 256, bool(j % 2)
            assert min(10**8, pairs.get(key, inf)) == actual[i+j], (page, key)
        i += 131072
    assert i == len(actual) == 2626560
    print('Verified', i, 'distances before a final multibyte page')


def verify():
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as work:
        path = Path(work)/'transitions.txt'
        tables(path)
        compare(path)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
