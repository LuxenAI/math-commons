"""Global bounds for the incompatible implicit branch. See IMPLICIT_GLOBAL.md.

Run python3 -B implicit_global.py for 4Y-X >= 524 with both prices narrow.
Add --wide for 5Y-X >= 751 with Y middle and X wide instead.
Add --mixed for 5Y-X >= 625 with Y narrow and X wide instead.
"""
from argparse import ArgumentParser
from collections import defaultdict
from dataclasses import dataclass
from heapq import heappop, heappush

from envelope import LATIN
from mappings import CODECS, HANZI, PLAIN, alphabet, decode1, masks, units


@dataclass(frozen=True)
class Prices:
    scale: int
    base_header: int
    hanzi_header: int
    shortest_header: int
    multiplier: int
    floor: int
    left: int

    @property
    def first(self):
        return self.scale*self.hanzi_header

    @property
    def switch(self):
        return self.scale*self.shortest_header

    @property
    def join(self):
        return self.base_header+12

    @property
    def native(self):
        return 13*self.scale-16-self.join

    @property
    def right(self):
        return self.floor-self.first-self.left-2


NARROW = Prices(4, 12, 16, 12, 3, 524, 221)
WIDE = Prices(5, 20, 18, 14, 4, 751, 314)
MIXED = Prices(5, 20, 16, 12, 4, 625, 261)


def weight(word):
    return sum(LATIN[b] for b in word)


def transitions(old, labels, codec, prices):
    """x is the base word and y is the expanded word. Drop ASCII here."""
    records = set()
    for c, words in old.items():
        if c.isascii():
            assert words == {c.encode()}
            continue
        data = units(c)
        for mode, y in ((4, data.get(codec)), (8, data.get(20)), (13, PLAIN.get(c))):
            if not y or (mode == 8 and len(y) != 2):
                continue
            bad = mode == 13 and HANZI.get(c) != y
            for x in words:
                assert 1 <= len(x) <= 3 and 1 <= len(y) <= 3
                assert not bad or (x != y and abs(len(x)-len(y)) <= 1)
                d = prices.join*(len(y)-1) if mode == 4 else prices.native
                if codec == 26:
                    # Base-positive prefixes can start only at zero lag.
                    assert len(x)-len(y) <= 1
                else:
                    # Negative expanded lag cannot return to zero or cross.
                    assert len(y)-len(x) <= 1
                    assert not (len(y) > len(x) and y.endswith(x))
                    assert c != '\ufeff'
                    if codec == 3:
                        delta = weight(x)-weight(y)
                        if mode == 4:
                            assert len(y) == 1 and (x == y or delta >= 2)
                        else:
                            assert delta >= -3
                        d += prices.multiplier*delta
                    if codec == 20 and len(y) == 1 and x != y:
                        assert len(x) >= 3
                assert d >= 0 and labels[c, x]
                records.add((x, y, mode, bad, d, labels[c, x]))
    return records


def index(records, lead_base, rev):
    """Index the two ways to match q+p = s+r with nonnegative new lag."""
    complete, overlap = defaultdict(list), defaultdict(list)
    for x, y, mode, bad, d, mask in records:
        p, s = (x, y) if lead_base else (y, x)
        p, s = p[::rev], s[::rev]
        complete[s].append((p, mode, bad, d, mask))
        for i in range(len(s)):
            if p.startswith(s[i:]):
                overlap[s[:i]].append((p[len(s)-i:], mode, bad, d, mask))
    return complete, overlap


def edges(table, q):
    complete, overlap = table
    for i in range(1, min(3, len(q))+1):
        for p, mode, bad, d, mask in complete.get(q[:i], ()):
            yield q[i:]+p, mode, bad, d, mask
    yield from overlap.get(q, ())


def utf8(records, rev):
    """Unbounded reachability until alignment or a change of sign."""
    table = index(records, True, rev)
    todo = [b'']
    known = set(todo)
    while todo:
        q = todo.pop()
        new = set()
        if q:
            if q[0] < 128:
                new.add(q[1:]+q[:1])
            # A missing unit can only be a UTF-8 identity. Its word is
            # forced to be the corresponding prefix of q repeated forever.
            for n in range(2, 5):
                z = (q*4)[:n]
                if decode1(z[::rev], 'utf8'):
                    new.add((q+z)[n:])
        for r, _, bad, _, _ in edges(table, q):
            assert not bad, (q, r)
            new.add(r)
        for r in new-known:
            known.add(r)
            todo.append(r)
    return len(known)


def side(table, cap, prices):
    """All strictly positive fragments and the empty fragment.

    Omit the initial mode header. Each subsequent change contributes at
    least prices.switch. Mask intersection implements longest feasible Byte runs.
    """
    start = b'', 0, False, 0
    todo = [(0, start)]
    best = {start: 0}
    found = {}

    def push(state, value):
        if value < best.get(state, cap+1):
            best[state] = value
            heappush(todo, (value, state))

    while todo:
        price, state = heappop(todo)
        if price != best[state]:
            continue
        q, last, seen, mask = state
        found[q] = seen or found.get(q, False)
        if q and q[0] < 128:
            push((q[1:]+q[:1], last, seen, mask), price)
        for r, mode, bad, d, offered in edges(table, q):
            if not r:
                continue
            cost = price+d+prices.switch*bool(last and last != mode)
            if cost > cap:
                continue
            common = mask & offered
            push((r, mode, seen or bad, common or offered), cost+prices.join*bool(common))
    return found


def exclude(records, prices):
    forward = index(records, False, 1)
    backward = index(records, True, -1)
    left = side(forward, prices.left, prices)
    right = side(backward, prices.right, prices)
    # Allow the bridge entirely free. Keep every marked possibility
    # regardless of its page, mode and exact price at either seam.
    for q, earlier in left.items():
        for r, _, bad, _, _ in edges(forward, q):
            later = right.get(r[::-1])
            assert later is None or not (earlier or bad or later), (q, r)
    return len(left), len(right)


def count_bound(prices):
    """Even a count-limited Byte cover suffices on a long raw payload."""
    assert prices.join == 8*(prices.scale-1)
    assert prices.switch >= prices.native
    assert 5*prices.join >= 4*prices.native
    assert 5*(3*prices.scale-8) >= prices.native
    overflow = 1 << (prices.base_header-4)
    span = overflow-4
    slope = prices.native*span - 5*prices.base_header
    assert slope > 0
    assert 5*span*(prices.first-prices.floor) + slope*overflow >= 0


def verify(prices):
    old = dict(alphabet())
    labels = masks(old)
    assert all(units(c)[29] == y for c, y in HANZI.items())
    assert all(units(c).get(e) == c.encode() for c in old if c.isascii() for e in CODECS)
    assert len(LATIN) == 256
    count_bound(prices)
    utf = transitions(old, labels, 26, prices)
    counts = tuple(utf8(utf, rev) for rev in (1, -1))
    assert counts == (14, 17)
    print('UTF-8 positive residuals', *counts, flush=True)
    for codec, name in ((20, 'Shift JIS'), (3, 'Latin-1')):
        counts = exclude(transitions(old, labels, codec, prices), prices)
        print(name, 'forward and reverse residuals', *counts, flush=True)
    print(f'Incompatible implicit plans require {prices.scale}Y-X >= {prices.floor}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--wide', action='store_true', help='use middle Y and wide X')
    parser.add_argument('--mixed', action='store_true', help='use narrow Y and wide X')
    args=parser.parse_args()
    verify(WIDE if args.wide else MIXED if args.mixed else NARROW)
