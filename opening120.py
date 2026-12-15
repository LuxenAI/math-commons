"""Forward intervals at R=120. Through 15 cells on 29/30, d is at least four."""
from collections import defaultdict
from functools import lru_cache

from larger import TMP, tables
from pair_l import PAGES


def layouts():
    # Compressed labels from SHORT_LABELS.md. C C denotes distinct pages.
    spec = {'G': (29, 12), 'H': (29, 16), 'S': (30, 16),
            'B': (20, 12), 'K': (20, 12), 'T': (28, 12),
            'F': (26, 12), 'C': (22, 12)}
    shapes = set()

    def walk(word, cost):
        last = word[-1]
        if cost == 120 and last in 'BGHC':
            for i in range(1, len(word)-1):
                if word[i] != 'S':
                    continue
                if set(word[i+1:]) <= set('GH'):
                    continue  # Page 29 cannot undo A4. See short_labels.py.
                assert set(word[:i]) <= set('GHS')
                if 'C' in word:
                    left, right = word.split('C')
                    assert set(left) <= set('GHS') and set(right) <= set('GH')
                shapes.add(word)
        if cost <= 108:
            for ch, (p, width) in spec.items():
                if last != ch or ch == 'C':
                    walk(word+ch, cost+width+12*(spec[last][0] != p or ch == 'C'))

    for ch in 'FGTHS':
        walk(ch, 12+spec[ch][1])
    assert len(shapes) == 41
    print('Layouts', len(shapes), 'including C', sum('C' in s for s in shapes))


def inventory(path):
    seeds = set()
    moves = defaultdict(set)
    pages = {p: set() for p in PAGES}
    with path.open() as rows:
        for row in rows:
            a, b, p, mode, mask, dot = row.split()
            p, mode, mask, dot = map(int, (p, mode, mask, dot))
            x, y = bytes.fromhex(a), bytes.fromhex(b)
            native = bool((mask >> 20) & 1 or
                          ((mask >> 29) & 1 and (0xa1 <= x[0] <= 0xa4 or 0xb0 <= x[0] <= 0xfa)))
            d = len(x)-1-int(len(x) == 2 and native)
            assert 0 <= d <= 2
            if p in (29, 30):
                assert len(y) == 2 and min(y) >= 128
                if min(x) < 128:
                    continue
                assert not dot or 0xb7 in x
                if x == y[:1]:
                    assert not dot and not d
                    seeds.add(y[1:])
                moves[x].add((y, d, dot))
                if len(x) > 1 and x[-1] == y[0]:
                    moves[x[:-1], 1].add((y[1:], d, dot))
            if p in pages:
                assert len(y) == 1 and y[0] >= 128
                if min(x) >= 128:
                    pages[p].add((x, y[0], d))
            elif p:
                # A terminal off C needs two d. No other word can
                # shrink the queue at zero d, even on B.
                assert d or len(y) >= len(x)
                if any(x[i:i+len(y)] == y for i in range(1, len(x)-len(y)+1)):
                    assert d == 2 and len(x)-len(y) <= 2
    assert seeds == {b'\xa6', b'\xae', b'\xb1'}
    return seeds, moves, pages


def queues(seeds, moves, cap=15):
    # Arbitrary interleaving on 29 and 30. Remember only the best d
    # at each queue and mark status up to the current depth.
    front = {(q, False): 0 for q in seeds}
    best = front.copy()
    for used in range(1, cap):
        nxt = {}
        for (q, marked), paid in front.items():
            room = 2*(cap-used)+(2-paid)//2
            if not marked and len(q) >= room and 0xb7 not in q[:room]:
                continue
            for n in range(1, min(len(q), 3)+1):
                groups = moves.get(q[:n], ()), moves.get((q, 1), ()) if n == len(q) else ()
                for steps in groups:
                    for y, d, dot in steps:
                        if paid+d > 2:
                            continue
                        key = q[n:]+y, marked or dot
                        if paid+d < best.get(key, 3):
                            nxt[key] = best[key] = paid+d
        front = nxt
    ends = {q: 3-d for (q, marked), d in best.items() if marked}
    assert ends and all(left == 1 or (left == 2 and len(q) > 2)
                        for q, left in ends.items())
    print('Keys', len(best), 'marked with one or two d left',
          sum(x == 1 for x in ends.values()), sum(x == 2 for x in ends.values()))
    return ends


def reductions(rules, ends):
    # Optional terminal assignment on 29 starts with E4 or D1,
    # by the page-29 closure. It needs at least two d.
    root = {0xe4: 2, 0xd1: 2}
    singles = {a: {a} for a in range(128, 256)}
    pairs = defaultdict(set)
    for x, y, d in rules:
        for i in range(1, len(x)):
            if x[i] == y:
                assert i == 1 and d >= 1
                root[x[0]] = min(root.get(x[0], 3), d)
        if len(x) == 1:
            assert not d
            singles[x[0]].add(y)
        if len(x) == 2:
            pairs[tuple(x)].add((y, d))
        if len(x) == 3:
            assert d == 2  # Not enough for this merge and a terminal.
    for a in singles:
        for group in singles.values():
            if a in group:
                group.update(singles[a])

    # Cheap necessary test on every letter before the ordered merges.
    ancestors = root.copy()
    while True:
        old = ancestors.copy()
        for x, y, d in rules:
            cost = d + old.get(y, 3)
            for a in x:
                if cost < ancestors.get(a, 3):
                    ancestors[a] = cost
        if ancestors == old:
            break

    @lru_cache(maxsize=60000)
    def price(w):
        if len(w) == 1:
            return {a: 0 for a in singles[w[0]]}
        best = {}
        for i in range(1, len(w)):
            for a, x in price(w[:i]).items():
                for b, y in price(w[i:]).items():
                    for c, d in pairs.get((a, b), ()):
                        if x+y+d <= 1:
                            for e in singles[c]:
                                if x+y+d < best.get(e, 2):
                                    best[e] = x+y+d
        return best

    tested = 0
    for q, left in ends.items():
        if all(ancestors.get(a, 3) <= left for a in q):
            tested += 1
            for i in range(len(q)):
                for x, d in price(q[i:]+q[:i]).items():
                    assert d+root.get(x, 3) > left
    price.cache_clear()
    return tested


def verify():
    layouts()
    TMP.mkdir(exist_ok=True)
    path = TMP/'opening120-words.txt'
    tables(path)
    seeds, moves, pages = inventory(path)
    ends = queues(seeds, moves)
    print('Queue and C page pairs requiring cyclic reduction',
          sum(reductions(rules, ends) for rules in pages.values()))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
