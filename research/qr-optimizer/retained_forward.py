"""Forward retained F S C intervals with 76 opening bits. See RETAINED_FORWARD.md."""
from math import inf
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

import forward_76
from forward_76 import (MAX_WORDS, STATES, contained, controls, overflow,
                        pages_and_checks, write_graph)
from larger import TMP
from mappings import alphabet
from retained76 import max_lead
from round_price import passes

CAP = 42
MAX_LEAD = 31


def add_crossings(words):
    cuts = set()
    for c, choices in alphabet():
        if c.isascii():
            continue
        y = c.encode()
        if len(y) >= 4:
            assert choices == {y}
        for x in choices:
            if len(y) >= len(x)+2:
                assert len(y) == 3 and len(x) == 1
                if x == y[1:2]:
                    cuts.add((x, y))
    assert {(x.hex(), y.hex()) for x, y in cuts} == {
        ('b8', 'e0b898'), ('b9', 'e1b997'), ('ba', 'e1ba83'), ('bd', 'efbdbd')}
    # Reverse the search from C. Remove the first physical byte,
    # so an overlap from y[2:] gives a final crossing.
    with words.open('a') as out:
        for x, y in sorted(cuts):
            print(26, x.hex(), y[1:].hex(), 0, file=out)
    print('Terminal crossings', len(cuts))


def budgets(edges, prices, limits):
    ceilings = [0]*(MAX_LEAD+1)
    with limits.open('w') as out:
        for e in range(1, MAX_LEAD+1):
            if edges == contained:
                ceilings[e] = 2*(CAP-1)-e
                continue
            for h in range(1, (e+1)//2):
                for t in range((h-1)//2, 2*h+1):
                    left = CAP - (e-h+t+1)//2
                    print(h, e, t, left, file=out)
                    ceilings[e] = max(ceilings[e], 2*left-e)
    prices.write_text(' '.join(map(str, ceilings))+'\n')
    return max(ceilings)


def verify(folder):
    controls()
    binary, words, graph, limits, table, src, prices = (folder/a for a in
            ('solver', 'words', 'graph', 'limits', 'table', 'main.cpp', 'prices'))
    source = Path(forward_76.__file__).with_name('forward_76.cpp').read_text()
    # Only the positive-control size of the contained set changes.
    assert source.count('queues.size() == 199658') == 1
    src.write_text(source.replace('queues.size() == 199658', 'queues.size() == 3314'))
    run(['g++', '-O2', '-std=c++20', src, '-o', binary], check=True)
    pages = pages_and_checks(table, words)
    add_crossings(words)
    assert MAX_WORDS == 54 and CAP-1-2*2 <= MAX_WORDS
    expected = {(22, contained): 13, (7, overflow): 11, (22, overflow): 17}
    for page, rules in sorted(pages.items()):
        for edges in (contained, overflow):
            first = passes(rules, False, MAX_WORDS, None, edges_for=edges, states=STATES)
            if first > CAP-1-2*2:
                print('ECI', page, edges.__name__, 'minimum C', first)
                continue
            cap = budgets(edges, prices, limits)
            nodes, roots = write_graph(rules, cap, edges, graph)
            lead = max_lead(graph)
            assert lead == expected[page, edges] <= MAX_LEAD
            print('ECI', page, edges.__name__, 'nodes', nodes, 'roots', roots,
                  'largest queue', lead, flush=True)
            result = check_output([binary, graph, prices, limits, words, edges.__name__],
                                  text=True)
            assert not result.strip(), result[:500]
    print('Retained forward F S C requires weight at least', CAP+1)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        verify(Path(folder))
