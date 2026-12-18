"""Certify the single-byte to ordinary Hanzi boundary. See END_H.md."""
from array import array
from pathlib import Path
from subprocess import run, check_output
from tempfile import TemporaryDirectory

from larger import tables
from mappings import HANZI, units
from pair_l import PAGES, catalogue, checked_distances

PROBE = r"""
#define main qr_interval_main
#include "narrow_l.cpp"
#undef main
int main() {
    Tight task(false);
    GBStart gb;
    string x,y;
    int p,m,dot;
    Mask v;
    while(cin>>x>>y>>p>>m>>v>>dot)
        gb.add({unhex(x),unhex(y),v,p,m==4,bool(dot)});
    if(!cin.eof())return 2;
    task.finalPage=&gb;
    task.lim={};
    task.lim.d=3;
    for(int p=3;p<=24;p++)if(p!=14 && p!=19 && p!=20){
        Tight::State state{};
        state.page=p;
        if(!task.reachesH("\xe4",state) || !task.reachesH("\xd1",state)) return 3;
        auto& b=task.toH[p];
        cout.write((char*)b.one.data(),256*sizeof(int));
        cout.write((char*)b.pairDist.data(),131072*sizeof(int));
    }
    return cout ? 0:4;
}
"""


def closure():
    rules = set()
    for c, y in HANZI.items():
        by_page = units(c)
        for x in by_page.values():
            assert 1 <= len(x) <= 3 and len(y) == 2
            d = len(x)-1-int(len(x) == 2 and x in (by_page.get(20), y))
            rules.add((x, y, d))
    finals = {(x.hex(), y.hex(), d) for x, y, d in rules if len(x) == 3 and x.endswith(y)}
    assert finals == {('e4baa5', 'baa5', 2)}
    found = set()
    pending = [b'\xe4']
    edges = set()
    while pending:
        r = pending.pop()
        if r in found:
            continue
        found.add(r)
        for x, y, d in rules:
            if len(x+r) > 2 and (x+r).endswith(y):
                q = (x+r)[:-2]
                pending.append(q)
                edges.add((q.hex(), x.hex(), y.hex(), r.hex(), d))
    assert edges == {('e4', 'e4e4', 'e4e4', 'e4', 0),
                     ('d1', 'd1e8', 'e8e4', 'e4', 1),
                     ('d1', 'd1d1', 'd1d1', 'd1', 0)}
    print('Terminal', finals, 'predecessors', sorted(edges), flush=True)


def verify():
    closure()
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        table, exe = folder/'table', folder/'probe'
        tables(table)
        _, pages = catalogue(table)
        run(['g++', '-std=c++20', '-O1', '-DQR_SHORT', '-DQR_HIGH', '-DQR_WIDTH',
             '-DQR_ROUND', '-DQR_REVPAIR', '-DQR_SPAN35', '-DQR_END_H',
             '-I.', '-x', 'c++', '-', '-o', exe], input=PROBE.encode(), check=True)
        with table.open('rb') as inp:
            data = array('i', check_output([exe], stdin=inp))
    stride = 256+131072
    assert len(data) == stride*len(PAGES)
    for index, page in enumerate(sorted(PAGES)):
        rules = [(x, y[0], 128*d+1) for x, y, d in pages[page]]
        one, pairs = checked_distances(rules, {b'\xe4': 256, b'\xd1': 384})
        start = index*stride
        section = data[start:start+stride]
        assert min(section) >= 0
        assert all(section[i] <= cost for i, cost in enumerate(one))
        assert all(section[256+512*i+2*j+w] <= cost for (i, j, w), cost in pairs.items())
    print('Verified', len(PAGES), 'singleton pages and', len(data), 'prices')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
