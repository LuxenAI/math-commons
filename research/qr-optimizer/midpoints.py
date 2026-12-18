"""Check the transition from the 350-bit witness into the 369-bit cycle.

The examples attain their stated narrow-width prices at level M. The
finite-state exclusion is restricted to the D8 B7 family of frontier_l.py.
A broader optimality claim needs an upper bound for other starters and
other choices of segments.
"""
from collections import defaultdict

from cases import cycle
from cuts import proofs
from frontier_l import _prefixes
from frontier_m import POINTS as EARLIER
from mappings import alphabet, masks, units
from optimize import certify
from projection import floor


BASE = {350: 928, 358: 936, 361: 960, 366: 968,
        **{p: 4 * p - 460 for p in range(369, 417, 8)}}


def _points():
    yield EARLIER[-1]
    a, b = 'Ī”ąĪĄā', 'ЮАтЮРтоРђоАюАўА’Р’ВВ»'
    text = 'ط·”' + a + b
    raw = bytes.fromhex('d8b7a1a4a1b1') + a.encode('iso8859_13') + b.encode('cp1251')
    yield 358, text, raw.hex()

    # The shortest quoted extension adds № in CP1251. Between those
    # prices there is also a shortened unquoted cycle missing one В.
    t, r = cycle(32)
    assert t.endswith('ВВ\xa0') and r.endswith(b'\xc2\xc2\xa0')
    yield 361, t[:-2] + t[-1], (r[:-2] + r[-1:]).hex()
    yield 366, text + '№', raw.hex() + 'b9'

    for n in range(32, 38):
        t, r = cycle(n)
        yield 8 * n + 113, t, r.hex()


POINTS = tuple(_points())
ROWS = tuple((p, BASE[p], text, h) for p, text, h in POINTS)


def _one_page(options, q):
    """Prove that alignment cannot return within the first singleton page."""
    todo = [(q, 0)]
    seen = set(todo)
    while todo:
        u, last = todo.pop()
        for x, y, e, _ in options[u[0]]:
            if last and last != e:
                continue
            z = u + y
            if z.startswith(x):
                assert z != x
                state = z[len(x):], e
                if state not in seen:
                    seen.add(state)
                    todo.append(state)
    return len(seen)


def _closures(options, q, mask):
    """Search first closures with a fresh base opening at every suffix scalar.

    q is the current positive lag of the expanded stream. Every expanded
    suffix unit y has one byte, so any base overtake would be permanent.
    Track the expanded assignment, number of pages and current base
    assignment mask. A nonempty intersection would save a full opening.
    """
    row = {(q, 0, 0, mask)}
    history, closed = {}, set()
    for n in range(1, 67):
        snapshot = frozenset(row)
        if snapshot in history:
            # Successors and possible closures depend only on this set.
            # All later layers repeat exactly from this boundary.
            return closed, history[snapshot], n - history[snapshot]
        history[snapshot] = n
        nxt = set()
        for u, last, pages, allowed in row:
            for x, y, e, choices in options[u[0]]:
                if choices & allowed or (pages == 2 and last != e):
                    continue
                z = u + y
                if z == x:
                    closed.add(n)
                elif z.startswith(x):
                    nxt.add((z[len(x):], e, pages + (last != e), choices))
        row = nxt
    raise AssertionError('Expected the residual sets to repeat by layer 66')


def family():
    """Exclude stronger intermediate savings in this restricted family.

    After the initial UTF-8 Byte and shared Hanzi segment there must be
    two singleton pages. Track the greedy base cover of frontier_l.py.
    If every suffix scalar opens a run the cover price is 4Y minus 460
    (unquoted) or 472 (quoted). Every missed opening subtracts 24 more.
    Once aligned, all remaining singleton words are identical and one
    base declaration covers the entire remainder on the second page.
    Thus the most expensive case needs closure at the last or penultimate
    scalar. These are upper bounds on X even if a cheaper base cover exists.
    """
    old = dict(alphabet())
    labels = masks(old)
    options = defaultdict(set)
    for c, words in old.items():
        if c.isascii():
            continue
        for e, y in units(c).items():
            if len(y) == 1:
                assert c != '\ufeff'
                for x in words:
                    options[x[0]].add((x, y, e, labels[c, x]))
    bounds = []
    for price, length, q, mask, runs in _prefixes(old, labels):
        count = _one_page(options, q)
        closed, start, period = _closures(options, q, mask)
        offset = price + 48
        debt = 4 * offset - 8 * length - 24 * runs
        assert period == 12
        if price == 81:
            assert debt == 460 and start == 43
            assert closed == set(range(30, start + period, 2))
        else:
            assert debt == 472
            expected = set() if q.endswith(b'\xae') else {12, 13, 14, 18, 20, 22, 23, 24, 25}
            assert closed == expected and start > max(closed, default=0)
        print(q.hex(), 'one-page states', count, 'first repeated layers', start, start + period)
        for n in range(2, (416 - offset) // 8 + 1):
            p = offset + 8 * n
            assert n < start + period
            missed = n not in closed and n - 1 not in closed
            bounds.append((p, 4 * p - debt - 24 * missed))
    for t in range(353, 417):
        actual = [(p, x) for p, x in BASE.items() if p <= t]
        allowed = [(p, x) for p, x in bounds if p <= t]
        assert max(x for p, x in allowed) == max(x for p, x in actual)
        assert max(x - p for p, x in allowed) == max(x - p for p, x in actual)
    print('64 family ceilings checked')


def verify():
    assert tuple(p for p, *_ in POINTS) == tuple(BASE)
    for p, x, text, h in ROWS:
        raw = bytes.fromhex(h)
        assert floor(text, raw, 0) == p
        for expanded in (False, True):
            version, plan, _ = certify(text, raw, 'M', expanded)
            assert plan.bits == next(proofs(text, raw, expanded))['bits'] == (p if expanded else x)
            if expanded:
                assert version == (3 if p == 350 else 4)
                first, hanzi, a, b = plan.segments
                assert first == (26, 4, b'\xd8\xb7')
                assert hanzi[:2] == (30, 13) and hanzi[2].startswith(b'\xa1\xa4')
                assert a[1] == b[1] == 4 and a[0] != b[0]
                assert min(a[2] + b[2]) >= 128
                assert len(a[2] + b[2]) == len(text) - 1 - len(hanzi[2]) // 2
            else:
                assert version == (7 if x <= 992 else 8)
        print('M', x, '->', p, 'bits, saving', x - p, '4Y-X', 4 * p - x, flush=True)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    family()
    verify()
