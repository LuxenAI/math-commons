"""Implicit Hanzi exclusion and sharp savings at version 2-M and 2-L.

Use the two grammars of search_labels.py and require a base spelling with
the same clean text, bytes and correction level. Consider expanded plans
without an explicit declaration. This script does not bound the explicit
ECI 30 branch. Run with --wide for the exclusion through 352 bits.
"""
import argparse
from collections import defaultdict
from heapq import heappop, heappush

from cuts import proofs
from frontier import maximum
from mappings import alphabet
from optimize import capacity, certify
from projection import floor
from search_labels import _positive, _table


def _index(table, backward):
    """Index all positive residual transitions q+p = s+r.

    If s is a prefix of q, append p to what is left of q. Otherwise, q
    must be a proper prefix of s, with the rest supplied by p. For a
    backward step, r[::-1] + s[::-1] = p[::-1] + q[::-1].
    """
    prefixes, short = defaultdict(list), defaultdict(list)
    for row in table.values():
        for p, s, mode, bad, price in row:
            if backward:
                p, s = s[::-1], p[::-1]
            assert len(s) <= 3
            prefixes[s].append((p, mode, bad, price))
            for i in range(len(s)):
                if p.startswith(s[i:]):
                    short[s[:i]].append((p[len(s) - i:], mode, bad, price))
    return prefixes, short


def _edges(index, q):
    prefixes, short = index
    for i in range(1, min(3, len(q)) + 1):
        for p, mode, bad, price in prefixes.get(q[:i], ()):
            yield q[i:] + p, mode, bad, price
    yield from short.get(q, ())


def _side(index, cap):
    """One-sided relaxed paths ending strictly before the next alignment."""
    start = (b'', False, 0)
    queue = [(0, start)]
    best = {start: 0}
    found = {}
    while queue:
        cost, state = heappop(queue)
        if best[state] != cost:
            continue
        q, seen, last = state
        # Upon joining we ignore seam modes and costs within the two caps.
        # A path containing a noncopyable cell dominates an unmarked one
        # for this purely existential join.
        found[q] = seen or found.get(q, False)
        if q and q[0] < 128:
            # ASCII has identical spelling in both streams. Ignore its
            # cost and any headers it would force.
            key = q[1:] + q[:1], seen, last
            if cost < best.get(key, cap + 1):
                best[key] = cost
                heappush(queue, (cost, key))
        if cost + 8 > cap:
            continue
        for r, mode, bad, price in _edges(index, q):
            if not r:
                continue
            new = cost + price + (16 if mode == 13 else 12) * (mode != last)
            key = r, seen or bad, mode
            if new < best.get(key, cap + 1):
                best[key] = new
                heappush(queue, (new, key))
    return found


def _join(table, cap):
    """A single charged unit bridges the forward and backward searches.

    Charge non-ASCII expanded payloads and one narrow header per mode run,
    erasing ASCII. This costs no more than the original complete plan.
    Choose the first charged unit bringing this sum above T, or the last
    one if there is no such unit. The prefix excluding that unit costs at
    most T. The remaining suffix costs at most cap - T + 16, including
    its own opening header which may duplicate part of a run. The bridge
    itself is free here. Failure to join excludes every real excursion.
    """
    t = (cap + 16) // 2
    forward = _index(table, False)
    backward = _index(table, True)
    left = _side(forward, t)
    right = _side(backward, cap + 16 - t)
    for q, earlier in left.items():
        for r, _, bad, _ in _edges(forward, q):
            later = right.get(r[::-1])
            assert later is None or not (earlier or bad or later), (q, r)
    return len(left), len(right)


def exclude(cap=272):
    """Between successive aligned boundaries, consider the length lag.

    With the orientation of search_labels._table, it increases by at most
    one per unit. An excursion can only change sign from positive to
    negative. Latin-1 has no sign change in either direction. For SJIS
    the reverse orientation cannot even start from zero into positive
    lag, hence a negative suffix in forward order is impossible.

    UTF-8 is checked directly with the two one-sided searches, allowing
    sign changes. A noncopyable cell cannot itself flip the sign.
    """
    old = dict(alphabet())
    for direction in (1, -1):
        table = _table(old, 26, direction)
        count = _positive(table, 26, direction, cap)
        print('UTF-8 direction', direction, 'states', count)
    for codec, direction in ((3, -1), (20, 1)):
        table = _table(old, codec, direction)
        opposite = _table(old, codec, -direction)
        # For either omitted orientation one end of the excursion cannot
        # take a positive step. For SJIS this is specifically its start.
        dead = _index(opposite, backward=(codec == 3))
        assert not any(r for r, *_ in _edges(dead, b''))
        counts = _join(table, cap)
        print('Implicit ECI equivalent', codec, 'joined frontiers', counts)
    print('No incompatible implicit Hanzi through', cap, 'bits')


def _base_cap(cap):
    """Reuse the copyable-group bound with exact small surplus prices."""
    stack = [('', 0, 0)]
    upper = 0
    while stack:
        last, cost, gain = stack.pop()
        if cost > cap:
            continue
        # As in search_labels.copyable_caps, above the group minima
        # the only positive increment strictly below 8 is 5.
        spare = cap - cost
        upper = max(upper, cost + gain + (spare if spare >= 8 else 5 * (spare >= 5)))
        if last != 'S':
            stack.append(('S', cost + 20, gain + 12))
        if last != 'H':
            stack.append(('H', cost + 29, gain + 11))
            stack.append(('H', cost + 42, gain + 12))
    return upper


CASES = (
    ('M', '｢山･川･海･空｣!', 'a2c9bda5b4a8a5baa3a5bfd5a321', 328, 224),
    ('L', '東京｢山･川･海･空｣', '938cbea9a2c9bda5b4a8a5baa3a5bfd5a3', 397, 270),
)


def verify():
    for level, text, h, old, new in CASES:
        raw = bytes.fromhex(h)
        cap = capacity(2, level)
        assert maximum(cap) == old - new
        assert _base_cap(cap) == old
        assert floor(text, raw, 0) == new
        for expanded in (False, True):
            version, plan, _ = certify(text, raw, level, expanded)
            assert version == (2 if expanded else 3)
            assert plan.bits == (new if expanded else old)
            assert next(proofs(text, raw, expanded))['bits'] == plan.bits
            assert not expanded or all(e == 0 for e, _, _ in plan.segments)
        print(level, text, old, '->', new, 'bits, saving', old - new)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--wide', action='store_true', help='extend exclusion to version 3-M')
    args = parser.parse_args()
    exclude(352 if args.wide else 272)
    verify()
