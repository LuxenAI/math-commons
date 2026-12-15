"""One declared shared Hanzi segment at 10-L. See FORWARD_L_USC.md."""
from collections import defaultdict
from math import inf
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory
from time import perf_counter

from forward_76 import (MAX_WORDS, STATES, check_exterior, contained, controls,
                        exterior, limits, overflow, pages_and_checks, profiles, write_graph)
from forward_l import witness
from larger import TMP
from mappings import CODECS, clean, units
from optimize import HEADER
from pair_l import DOT, catalogue, predecessors
from round_price import passes
from round_witness import finish

Y = 680


def minimum_entry(shared, pages):
    """Arbitrary ASCII rotations and no cap on C length or excess."""
    predecessors(shared)
    last = {y[-1] for x, y, _ in shared if x[-1] == 0xa1}
    assert last == {0xa1, 0xae, 0xb1, 0xc1}

    def norm(q):
        return bytes(c if c >= 128 else 0 for c in q)

    starts = {DOT, DOT+b'\0'}
    starts.update(norm(bytes([c])+DOT) for c in range(256))
    starts.update(DOT[-1:]+y for _, y, _ in shared if y[-1] in last)
    assert len(starts) == 138
    sizes = []
    for _, rules in sorted(pages.items()):
        by_first = defaultdict(list)
        by_first[0].append((b'\0', b'\0'))
        for x, y, _ in rules:
            x = norm(x)
            by_first[x[0]].append((x, y))
        pending = list(starts)
        seen = starts.copy()
        while pending:
            q = pending.pop()
            for x, y in by_first[q[0]]:
                s = q+y
                if s.startswith(x):
                    r = s[len(x):]
                    assert 0 < len(r) <= len(q)
                    if r not in seen:
                        seen.add(r)
                        pending.append(r)
        sizes.append(len(seen))
    assert sizes == [344, 691, 638, 5319, 692, 358, 342, 210, 344, 383,
                     324, 3551, 346, 355, 665, 6457, 11103, 2347, 2404]
    assert any(x == b'\xb7' and y == DOT for x, y, _ in shared)
    tail = bytes.fromhex('a7c088a7d088a7a3c2bb')
    q = bytes.fromhex('a7a7a1a4')
    strict = finish(q, tail, 4)
    assert b''.join(strict) == q+tail
    print('Minimum C entry 4. Excluded', len(starts), 'starts on', len(pages),
          'pages,', sum(sizes), 'states. Witness', q.hex(), flush=True)


def potential(table, shared):
    marked = set(range(0x80, 0xc0)) - {0xa4, 0xa7, 0xae, 0xaf, 0xb0, 0xb1}
    marked.update({0xed, 0xff})

    def weight(q):
        return sum(b in marked for b in q)

    rows = 0
    for x, y, d in shared:
        if min(x) >= 128:
            assert 1 <= weight(y) <= weight(x)+d
            rows += 1
    assert rows == 347
    first = set()
    with table.open() as f:
        for line in f:
            _, b, p, _, _, _ = line.split()
            if p == '26':
                y = bytes.fromhex(b)
                assert len(y) in (2, 3) and y[0] not in marked
                first.add(y[0])
    assert len(first) == 30
    print('S potential rules', rows, 'U leads', len(first), flush=True)


    return first


def groups():
    for c in map(chr, range(128)):
        if clean(c):
            assert set(units(c)) == set(CODECS)
    assert 18 <= HEADER[4][0]+8 <= 20

    free = list(profiles('L', Y))
    extra = list(exterior('L', Y))
    by_key = {}
    for m, h, excess, d in free+[r[1:] for r in extra]:
        if m < 9:
            continue
        key = m, h, excess
        by_key[key] = max(by_key.get(key, 0), d)
    assert (len(free), len(extra), len(by_key)) == (6004, 24678, 3993)
    print('Through', Y, 'no ASCII', len(free), 'exterior', len(extra),
          'combined', len(by_key), flush=True)
    return [(*k, d) for k, d in by_key.items()]


def contained_prices(rows, first):
    old, _ = limits(rows, first, True)
    ceilings, spare = defaultdict(int), defaultdict(int)
    for m, h, excess, d in rows:
        if m < first:
            continue
        assert h <= excess
        for e in range(4, min(excess, 2*h, 2*m-1)+1):
            needed = max(0, e//2-(2*(excess-h)+2)//3)
            bound = min(e, d-needed)
            if bound < (4 if m <= 21 else 3) or e > m+bound//2:
                continue
            ceilings[e] = max(ceilings[e], 2*m+4*bound-e)
            spare[e] = max(spare[e], m+2*d)
    assert all(w <= old[e] for e, w in ceilings.items())
    assert (max(old.values()), max(old), max(ceilings.values()), max(ceilings)) == (111, 33, 105, 31)
    print('Contained price, length from 111, 33 to 105, 31', flush=True)
    return ceilings, spare


def overflow_prices(rows, first):
    """At least one non-native S word and e excess in C."""
    old, allowance = limits(rows, first, False)
    prices = defaultdict(int)
    threshold = 3
    for m, h, excess, d in rows:
        if m < first:
            continue
        # Reserve r four-byte U words, where r=max(0,b-3s).
        # b <= upper, s-r = b-4r+h-E <= upper+h-E.
        upper = (Y-76-13*h)//8-m
        count = upper + 2*h-excess
        for e in range(max(4, 2*h+1), min(excess-(h-1)//2, 2*m-1)+1):
            # Remaining U and S base words use excess E-e. Dot is not
            # eligible. A length 3 word pays 2 and a length 4 pays 3.
            extra = excess-e-count
            needed = max(0, 1+(3*extra+1)//2)
            bound = min(e, d-needed)
            if bound < (4 if m <= 14 else threshold) or e > m+bound//2:
                continue
            prices[e] = max(prices[e], 2*m+4*bound-e)
    assert all(w <= old[e] for e, w in prices.items())
    return prices, {k: w for k, w in allowance.items() if k[1] in prices}


def compile_exit(folder):
    # Reuse the checked word, graph and overflow traversal from the
    # previous proof. Supply a new bounded contained-case search.
    src = Path('forward_76.cpp').read_text()
    words = src[:src.index('bool valid(')]+'bool valid(const Word&);\n'
    words += src[src.index('int first('):src.index('vector<Word> impossible')]
    graph = src[src.index('// Visit a large subgraph'):src.index('int main(')]
    (folder/'usc_words.inc').write_text(words)
    (folder/'usc_graph.inc').write_text(graph)
    binary = folder/'usc'
    run(['g++', '-std=c++20', '-O2', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         '-I', folder, 'forward_l_usc.cpp', '-o', binary], check=True)
    return binary


def verify(folder):
    table, words = folder/'catalogue', folder/'words'
    graph, prices_file, budgets = folder/'graph', folder/'prices', folder/'budgets'
    controls()
    check_exterior()
    witness()
    pages = pages_and_checks(table, words)
    shared, all_pages = catalogue(table)
    minimum_entry(shared, all_pages)
    leads = potential(table, shared)

    def restricted(c, wrap=False):
        # In the overflow automaton the only U lead transitions
        # go from 0 or 6 to 12 or 13.
        for i, j in overflow(c, wrap):
            if i not in (0, 6) or j not in (12, 13) or c in leads:
                yield i, j

    rows = groups()
    binary = compile_exit(folder)
    for p, rules in sorted(pages.items()):
        for edges in (contained, overflow):
            first = passes(rules, False, MAX_WORDS, None, edges_for=edges, states=STATES)
            expected = {22: 9} if edges == contained else {7: 13, 21: 40, 22: 9, 23: 40}
            assert first == expected.get(p, inf)
            if first == inf:
                print(p, edges.__name__, 'no entry through', MAX_WORDS, 'C words', flush=True)
                continue
            if edges == contained:
                prices, spare = contained_prices(rows, first)
                with budgets.open('w') as out:
                    print(*(spare[i] for i in range(max(prices)+1)), file=out)
            else:
                prices, allowance = overflow_prices(rows, first)
                with budgets.open('w') as out:
                    for k, w in sorted(allowance.items()):
                        print(*k, w, file=out)
            with prices_file.open('w') as out:
                print(*(prices.get(i, 0) for i in range(max(prices)+1)), file=out)
            start = perf_counter()
            language = restricted if edges == overflow else edges
            nodes, roots = write_graph(rules, max(prices.values()), language, graph)
            print(p, edges.__name__, 'max price', max(prices.values()), 'max length', max(prices),
                  'nodes', nodes, 'roots', roots, flush=True)
            if not roots:
                continue
            result = check_output([binary, graph, prices_file, budgets, words, edges.__name__],
                                  text=True)
            count, successes = map(int, result.splitlines()[0].split())
            assert not successes, result[:600]
            if edges == contained:
                print('Unique contained entries', count, flush=True)
            print('No alignment, seconds', round(perf_counter()-start, 2), flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
