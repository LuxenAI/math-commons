"""Count the C words before a reverse 82 terminal. See REVERSE82.md."""

from collections import defaultdict
from math import inf

from prefix_9 import parser
from larger import TMP, tables
from pair_l import catalogue, checked_distances, reverse_seed
from prefix76 import overflow
from reverse_hanzi import arcs
from round_price import passes

END = b'\x82'


def terminal(path):
    endings = set()
    for row in path.read_text().splitlines():
        raw, new, p, mode, mask, dot = row.split()
        if (p, mode) != ('29', '13'):
            continue
        x, y = bytes.fromhex(raw), bytes.fromhex(new)
        assert len(y) == 2 and min(y) >= 128 and len(x) <= 3
        if len(x) > 2 and x.startswith(y):
            endings.add((raw, new, int(mask)))
        # A preceding H would need to emit 82 as its first physical byte.
        assert y[0] != END[0]
    assert endings == {('e7bc82', 'e7bc', 1 << 26)}
    print('Unique terminal on H', sorted(endings), flush=True)


def check(path):
    terminal(path)
    shared, pages = catalogue(path)
    seed = reverse_seed(shared)
    relevant = {}
    for p, row in pages.items():
        rules = [(x[::-1], y, d) for x, y, d in row if min(x) >= 128]
        _, pairs = checked_distances([(x, y[0], d) for x, y, d in rules], {END: 0})
        if seed in pairs:
            relevant[p] = pairs[seed]
    assert relevant == {21: 6, 22: 4, 23: 7}
    print('Minimum C charge d in the pair relaxation', relevant, flush=True)
    for p in relevant:
        rules = [(x[::-1], y, d) for x, y, d in pages[p] if min(x) >= 128]
        for budget in ([None, 6] if p == 22 else [None]):
            expected = 54 if budget else 26 if p == 22 else 28
            counts = []
            for edges, n in [(arcs, 8), (overflow, 15)]:
                words = passes(rules, False, expected+1, budget,
                               edges_for=edges, states=n, terminal82=True)
                assert words == expected+1, (p, edges, budget, words)
                counts.append(words-1)
            print('Page', p, 'C + H charge cap', budget,
                  'C words for contained and overflow', *counts, flush=True)


def starts(path):
    moves = defaultdict(set)
    seeds = set()
    for row in path.read_text().splitlines():
        a, b, p, _, _, hit = row.split()
        if p not in ('26', '30'):
            continue
        x, y = bytes.fromhex(a)[::-1], bytes.fromhex(b)[::-1]
        if min(x) < 128:
            continue
        assert min(y) >= 128 and len(x) <= 3
        assert not int(hit) or 0xb7 in x
        f = p == '26'
        price = 8*len(y) if f else 13
        if f:
            for i in range(len(y)-len(x)):
                if y[i:i+len(x)] == x:
                    seeds.add((price, y[i+len(x):]))
            if x == y:
                continue
        moves[f, x[0]].add((x, y, price, int(hit)))
    return seeds, moves


def queues(path, budget):
    # Phase 0 is F, 1 is S before the dot, 2 is S after it.
    seeds, moves = starts(path)
    layers = [set() for _ in range(budget+1)]
    seen, ends = set(), {}
    for price, q in seeds:
        layers[price].add((q, 0))
    for i, layer in enumerate(layers):
        for q, phase in layer:
            if (q, phase) in seen:
                continue
            seen.add((q, phase))
            room = 3*((budget-i)//13)
            if phase < 2 and len(q) >= room and 0xb7 not in q[:room]:
                continue
            if phase == 2:
                ends[q] = i
            if i+13 > budget:
                continue
            if not phase:
                # Include UTF-8 identities even outside the catalogue.
                for k in range(2, min(4, len(q))+1):
                    if i + 8*k + 13 > budget:
                        break
                    try:
                        w = q[:k][::-1].decode()
                    except UnicodeError:
                        continue
                    if len(w) == 1:
                        layers[i+8*k].add((q[k:]+q[:k], 0))
            for f in ((True, False) if not phase else (False,)):
                for x, y, price, dot in moves[f, q[0]]:
                    later = 2 if phase == 2 or dot else int(not f)
                    if i + price + (0 if later == 2 else 13) > budget:
                        continue
                    z = q+y
                    if len(z) > len(x) and z.startswith(x):
                        layers[i+price].add((z[len(x):], later))
        layer.clear()
    assert len(seen) == 554304 and len(ends) == 6595 and min(ends.values()) == 77
    print('F and S states', len(seen), 'distinct marked queues', len(ends),
          'least data price', min(ends.values()), flush=True)
    return ends


def ordered(path):
    ceiling = 462
    fixed = 104+13
    ends = queues(path, ceiling-fixed-8*26)
    _, pages = catalogue(path)
    for p, minimum, expected in [(22, 26, 6445), (21, 28, 16), (23, 28, 0)]:
        rules = {(x[::-1], y): (0, 0) for x, y, _ in pages[p] if min(x) >= 128}
        _, pairs = checked_distances([(x, y[0], 1) for x, y in rules], {END: 0})
        finish, clear = parser(rules, 38, target=END[0])
        seen = 0
        for q, bits in ends.items():
            m = (ceiling-fixed-bits)//8
            assert m + 1 <= 38
            if m < minimum or pairs.get((q[-1], q[0], True), inf) > m:
                continue
            if any(pairs.get((a, b, False), inf) > m for a, b in zip(q, q[1:])):
                continue
            seen += 1
            assert not any(count-1 <= m for count, _ in finish(q))
        assert seen == expected
        print('Page', p, 'ordered tests', seen, 'survivors through', ceiling, 0, flush=True)
        clear()


def verify():
    TMP.mkdir(exist_ok=True)
    path = TMP/'reverse82-words.txt'
    tables(path)
    check(path)
    ordered(path)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
