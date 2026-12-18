"""Optimistic reverse cost lookup for a positive interval after a dot.

In the forward orientation the expanded bytes lead by q. The next units
are x (base), y (expanded). For an interior step, q+y=x+r. A terminal
step consumes q and either aligns or crosses to a one-byte deficit.

Store the minimum price P(q,e,m) among suffixes whose first label is
(e,m), excluding the declaration and header of that first label. Then
P plus the cost of opening (e,m) at the current label is a lower bound
for that choice of first label. Store all P up to an exact cutoff.
No conclusion is drawn for larger prices. Ignore ASCII rotations and
guessing restrictions, and permit any available compact spelling.

Run python3 -B tail_prune.py to check orientation-specific post-dot
price floors. Use --export for the optional price tables on stdout.
"""
from collections import defaultdict
from heapq import heappop, heappush

from mappings import alphabet, decode1, SINGLE, pages
from onset import catalog


def header(e, m, a, b):
    """Price to enter label (a,b) from (e,m) after ASCII deletion."""
    return (12 if a and e != a else 0) + ((16 if b == 13 else 12) if (e, m) != (a, b) else 0)


def body(y, mode):
    return 8*len(y) if mode == 4 else 13


def reverse_table(exact, rev, cap=64, from_dot=False, *, normalize=False):
    """Return all P <= cap indexed by q and first label, plus end labels.

    With from_dot=True cap includes the opener after (30,13). By the
    triangle inequality on label changes this charged price still never
    decreases as the suffix grows backward.
    With normalize=True each non-ASCII Byte word costs eight bits.
    """
    labels = set()
    by_word = defaultdict(list)
    overlap = defaultdict(list)
    heap = []
    best = defaultdict(dict)

    def push(q, a, b, p):
        charge = p + (header(30, 13, a, b) if from_dot else 0)
        if charge <= cap and p < best[q].get((a, b), cap+1):
            best[q][a, b] = p
            heappush(heap, (p, q, a, b))

    for cells in exact.values():
        for x, y, a, b, _ in cells:
            assert len(y) <= 3
            bp = 8 if normalize and b == 4 else body(y, b)
            by_word[y].append((x, a, b, bp))
            for i in range(1, min(len(y), len(x))):
                if x.endswith(y[:i]):
                    overlap[y[i:]].append((x[:-i], a, b, bp))
            if len(x) > len(y) and x.endswith(y):
                labels.add((a, b))
                push(x[:-len(y)], a, b, bp)
            if len(x) == len(y)+2 and x[1:2] == y:
                labels.add((a, b))
                push(x[:1], a, b, bp)

    while heap:
        p, q, e, m = heappop(heap)
        if p != best[q][e, m]:
            continue
        if q[-1] < 128:
            push(q[-1:]+q[:-1], e, m, p)
        if p+8 > cap:
            continue
        for i in range(1, min(3, len(q))+1):
            for x, a, b, bp in by_word.get(q[-i:], ()):
                if a or not e:
                    push(x+q[:-i], a, b, p+bp+header(a, b, e, m))
        for x, a, b, bp in overlap.get(q, ()):
            if a or not e:
                push(x, a, b, p+bp+header(a, b, e, m))
        # A UTF-8-only identity must be the corresponding suffix of q
        # repeated forever. This includes non-BMP characters.
        for n in range(2, 5):
            k = p + (8 if normalize else 8*n) + header(26, 4, e, m)
            if k <= cap:
                z = (q*4)[-n:]
                if decode1(z[::rev], 'utf8'):
                    push((z+q)[:-n], 26, 4, k)
    return best, labels


def single_page(table, rev, maxlen=3):
    """Exact same-page optimistic distances at short q, with no price cap.

    A singleton replacement can never grow q in the forward direction.
    Reverse predecessors are x+q[:-1] when the last byte of q equals y.
    Hence paths leaving the length bound cannot return to a queried q.
    """
    d = {}
    heap = []

    def push(q, p):
        if len(q) <= maxlen and (q not in d or d[q] > p):
            d[q] = p
            heappush(heap, (p, q))

    for b, words in table.items():
        for word in words:
            x = word[::rev]
            if len(x) > 1 and x[-1] == b:
                push(x[:-1], 8)
            if len(x) == 3 and x[1] == b:
                push(x[:1], 8)
    while heap:
        p, q = heappop(heap)
        if p != d[q]:
            continue
        if q[-1] < 128:
            push(q[-1:]+q[:-1], p)
        else:
            for x in table.get(q[-1], ()):
                push(x[::rev]+q[:-1], p+8)
    return d


def latin_terminal(exact):
    """The implicit Latin-1 tail in the reverse direction has one seed.

    Its sole residual is a single 83. It has no Latin-1 predecessor and
    cannot be rotated by ASCII. Entering it directly from G is impossible
    because the pending q immediately after G ends with a G byte. A
    UTF-8-only identity in reverse order ends in a UTF-8 lead, never 83.
    """
    seeds = set()
    emitters = set()
    for entries in exact.values():
        for x, y, a, b, _ in entries:
            if y[-1] == 0x83:
                emitters.add(a)
            if a:
                continue
            assert len(y) == 1 and b == 4
            if x.endswith(y) and len(x) > 1:
                seeds.add(x[:-1])
            if len(x) == 3 and x[1:2] == y:
                seeds.add(x[:1])
    assert seeds == {b'\x83'}
    assert emitters == {20, 22, 23, 24}
    return emitters


def post_dot_floor(exact, rev, *, normalize=False):
    # Immediately after the dot, at least the entire dot cell remains
    # pending. A one-byte overlap is impossible in either orientation.
    from mappings import SHARED
    dot = SHARED['·'][::rev]
    if rev == -1:
        latin_terminal(exact)
    cap = 80 if rev == 1 else 96
    d, _ = reverse_table(exact, rev, cap, from_dot=True, normalize=normalize)
    hits = [(p+header(30, 13, a, b), q, a, b)
            for q, row in d.items() if q.endswith(dot)
            for (a, b), p in row.items()]
    assert min(hits)[0] == cap
    if rev == -1:
        assert sorted(hits) == [(96, dot, 5, 4), (96, dot, 6, 4)]
    print('Direction, states, hits and lower bound', rev,
          sum(map(len, d.values())), len(hits), cap)
    return cap


class Tail:
    def __init__(self, old, exact, rev, cap=64, maxlen=3, *, normalize=False):
        self.cap, self.maxlen, self.rev = cap, maxlen, rev
        self.d, labels = reverse_table(exact, rev, cap, normalize=normalize)
        self.same = {e:single_page(table, rev, maxlen) for e, table in pages(old).items()}
        self.same[0] = self.same[3]
        self.emitters = latin_terminal(exact) if rev == -1 else set()
        self.end = {}
        # By the triangle inequality, the header burden of any path
        # is at least the direct change to its terminal label.
        for e, m in [(0,4), (30,13), (20,8), (29,13), (20,4), (26,4),
                     (28,4), (29,4), (3,4), *((x,4) for x in SINGLE)]:
            self.end[e, m] = min((header(e,m,a,b) for a,b in labels if a), default=10**9)

    def possible(self, q, e, m, hit, room, debt_left):
        if not hit:
            # A dot costs 12 in 4Y-X before its ECI and Hanzi header.
            # A direct G to implicit Latin-1 transition cannot finish.
            # A declaration and header cost at least 24 in either order.
            need = 13 + 28*(e != 30) + (80 if self.rev == 1 else 96)
            return room >= need and debt_left >= 12 + 112*(e != 30) + 96
        if not e:
            return self.rev == -1 and q == b'\x83' and room >= 8
        direct_latin = self.rev == -1 and (e in self.emitters or q == b'\x83')
        h = self.end[e, m]
        if direct_latin:
            h = min(h, 12)
        if room < 8+h or debt_left < 4*h:
            return False
        if room <= self.cap:
            for (a,b), p in self.d.get(q, {}).items():
                if not a and not direct_latin:
                    continue
                due = header(e,m,a,b)
                if p+due <= room and 4*due <= debt_left:
                    return True
            return False
        if e in self.same and len(q) <= self.maxlen:
            # Any switch costs at least 24, or 12 to implicit Latin-1.
            fixed = debt_left < (48 if direct_latin else 96)
            if fixed:
                return self.same[e].get(q, room+1) <= room
        return True


def main():
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--export', action='store_true',
                        help='Print P/S rows as kind direction q.hex e m cost')
    args = parser.parse_args()
    old = dict(alphabet())
    for rev in (1, -1):
        exact, _, _ = catalog(old, rev)
        if not args.export:
            post_dot_floor(exact, rev)
        checker = Tail(old, exact, rev)
        if not args.export:
            counts = sum(map(len, checker.d.values())), sum(map(len, checker.same.values()))
            print('Direction, bounded entries and single-page entries', rev, *counts)
            assert counts[0] == (74175 if rev == 1 else 37090)
            continue
        for q in sorted(checker.d):
            for (a, b), p in sorted(checker.d[q].items()):
                print('P', rev, q.hex(), a, b, p)
        for a, table in sorted(checker.same.items()):
            for q, p in sorted(table.items()):
                print('S', rev, q.hex(), a, 4, p)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    main()
