"""Exact first-alignment search for one explicit middle-dot starter.

Use PYTHONPATH=.deps python3 -B dot_starter.py in the private lab.

Let X be the optimal base price, using the reversible grammar in optimize.py.
Let Y be the price of any expanded spelling beginning with ECI 26 and a
single UTF-8 Byte scalar U+0637 (D8 B7), then ECI 30 and a Hanzi run
beginning with U+00B7 (A1 A4). The run may continue. Require the same clean
Unicode scalars and the same complete payload bytes, with a base spelling.
Use unpadded Model 2 prices at versions 1..9 count widths.

For Y <= 224, this finite check proves

    Y >= 182
    X - Y <= 50 + 24 floor((Y - 182)/8).
    X <= 232 + 32 floor((Y - 182)/8).

All six steps are attained. If using the globally optimal expanded price
as Y, require an optimal spelling with this starter. This proof does not
exclude different starters or encoders outside the reversible grammar.
projection.floor separately certifies each expanded witness price in its
wider pinned-reader model. All examples are synthetic.
"""
from collections import defaultdict
from itertools import product

from mappings import HANZI, SHARED, alphabet, clean, units
from optimize import HEADER


TEXT = 'ط·'
RAW = bytes.fromhex('d8b7a1a4')
PENDING = RAW[2:]
START = 12 + 12 + 16 + 12 + 16 + 13
LIMIT = 224
SPLIT = 80
# Each tuple records expanded price, synthetic text and exact payload hex.
# The last three texts include U+00A0 as a required payload scalar.
POINTS = (
    (182, 'ط·”¤§¤Гø', 'd8b7a1a4a1b1a4a7a4c3b8'),
    (190, 'ط·”¤§¤ГĆø', 'd8b7a1a4a1b1a4a7a4c3c3b8'),
    (198, 'ط·”¤§¤ГГĆø', 'd8b7a1a4a1b1a4a7a4c3c3c3b8'),
    (206, 'ط·”Ī§Ļ§ĶвТ\xa0', 'd8b7a1a4a1b1cfa7a6a7d3d2c2a0'),
    (214, 'ط·”Ī§Ļ§ĶвТТ\xa0', 'd8b7a1a4a1b1cfa7a6a7d3d2c2c2a0'),
    (222, 'ط·”Ī§Ļ§ĶввТТ\xa0', 'd8b7a1a4a1b1cfa7a6a7d3d2d2c2c2a0'),
)


def ceiling(t):
    if not 182 <= t <= LIMIT:
        raise ValueError('Outside the verified range')
    return 50 + 24*((t-182)//8)


def maximum_base(t):
    if not 182 <= t <= LIMIT:
        raise ValueError('Outside the verified range')
    return 232 + 32*((t-182)//8)


def tables(old, direction):
    """The compact bytes x may use any unit. The expanded bytes y carry
    their exact declared assignment and mode. Compact native cells have
    an equivalent declared Byte unit. Numeric and Alphanumeric are ASCII.
    """
    index = defaultdict(list)
    for c, words in old.items():
        if c.isascii():
            assert words == {c.encode()}
            continue
        data = units(c)
        choices = [(e, 4, b) for e, b in data.items()]
        if len(data.get(20, b'')) == 2:
            choices.append((20, 8, data[20]))
        if c in HANZI:
            assert HANZI[c] == data[29]
            choices.append((29, 13, HANZI[c]))
        if c in SHARED:
            choices.append((30, 13, SHARED[c]))
        for x, (e, m, y) in product(sorted(words), choices):
            a, b = x[::direction], y[::direction]
            piece = a, b, e, m, c, y
            if a != b and (a.startswith(b) or b.startswith(a)):
                index[0, b''].append(piece)
            # The lagging unit must agree with the residual until one ends.
            for sign, word in ((1, a), (-1, b)):
                index[sign, word].append(piece)
                for k in range(1, len(word)):
                    index[2*sign, word[:k]].append(piece)
    return index


def candidates(index, sign, q):
    if not q:
        yield from index[0, b'']
        return
    for k in range(1, min(4, len(q))+1):
        yield from index.get((sign, q[:k]), ())
    yield from index.get((2*sign, q), ())


def edges(index, old, direction, state):
    """Carry the unmatched suffix q. Positive means expanded is ahead.
    Reject any irrevocable prefix disagreement. ASCII always contributes
    identical bytes, so it rotates the pending string when legal. Charge
    just 3 bits and ignore its effect on mode and ECI. This relaxation
    covers attached Byte characters as well as separate neutral runs.
    """
    sign, q, last, mode = state
    if q:
        if q[0] < 128:
            yield 3, (sign, q[1:]+q[:1], last, mode), chr(q[0]), q[:1]
        # Every scalar omitted from alphabet() has only UTF-8. For x=y
        # the next word must be a prefix of the infinite repetition of q.
        for size in (2, 3, 4):
            word = (q*4)[:size]
            try:
                c = word[::direction].decode('utf8')
            except UnicodeError:
                continue
            if len(c) == 1 and clean(c) and c not in old:
                plus = 12*(last != 26) + 12*((last, mode) != (26, 4))
                yield 8*size+plus, (sign, (q+word)[size:], 26, 4), c, word[::direction]
    for a, b, e, m, c, raw in candidates(index, sign, q):
        x, y = (a, q+b) if sign > 0 else (q+a, b)
        if y.startswith(x):
            new = int(len(y) > len(x)), y[len(x):]
        elif x.startswith(y):
            new = -1, x[len(y):]
        else:
            continue
        cost = 8*len(b) if m == 4 else 13
        cost += 12*(last != e) + HEADER[m][0]*((last, mode) != (e, m))
        yield cost, (*new, e, m), c, raw


def buckets(index, old, direction, cap):
    """Retain all predecessor arcs at each exact price, including ties."""
    start = (1, PENDING, 30, 13) if direction == 1 else (0, b'', 0, 0)
    rows = [defaultdict(list) for _ in range(cap+1)]
    rows[0][start].append(None)
    for price, row in enumerate(rows):
        for key, links in row.items():
            if not key[0] and price:
                continue  # first alignment only
            if price+3 > cap:
                continue
            for cost, dest, c, word in edges(index, old, direction, key):
                if price+cost <= cap:
                    rows[price+cost][dest].append((links, c, word, dest[2:]))
    print('Direction, cap and bucket states', direction, cap, sum(map(len, rows)))
    return rows


def paths(links, direction):
    for link in links:
        if link is None:
            yield '', b'', None
            continue
        before, c, word, label = link
        for s, raw, end in paths(before, direction):
            if direction == 1:
                yield s+c, raw+word, label
            else:
                yield c+s, word+raw, end or label


def closures():
    """Every first alignment joins across a first edge exceeding SPLIT.

    At least SPLIT+1 tail bits precede the remaining right side. Charging
    the right side alone adds at most one ECI and one header, at most 28.
    In reverse, signs and byte order reverse. Run charges are invariant
    under reversal. Restore the actual relaxed price by refunding charges
    for any assignment and mode shared across the join.
    """
    old = dict(alphabet())
    starts = {(x, y) for x, y in product(*(old[c] for c in TEXT))
              if RAW.startswith(x+y) or (x+y).startswith(RAW)}
    assert starts == {(b'\xd8', b'\xb7')} and START == 81
    budget = LIMIT-START
    right = defaultdict(list)
    for cost, row in enumerate(buckets(tables(old, -1), old, -1, budget-SPLIT-1+28)):
        for (sign, q, e, m), links in row.items():
            if sign or not cost:
                right[-sign, q[::-1]].append((cost, e, m, links))
    index = tables(old, 1)
    hits = set()
    for price, row in enumerate(buckets(index, old, 1, SPLIT)):
        for state, links in row.items():
            assert state[0]  # no first alignment at <= SPLIT
            for step, (sign, q, e, m), c, y in edges(index, old, 1, state):
                middle = price+step
                if not SPLIT < middle <= budget:
                    continue
                for cost, a, b, tail in right.get((sign, q), ()):
                    refund = 12*(e == a) + HEADER[m][0]*((e, m) == (a, b))
                    total = START+middle+cost-refund
                    if total > LIMIT:
                        continue
                    for u, x, _ in paths(links, 1):
                        for v, w, end in paths(tail, -1):
                            hits.add((total, end or (e, m), TEXT+u+c+v, RAW+x+y+w))
    return hits


def explicit(text, raw):
    """Constructive upper bound on X using only declared Byte runs."""
    row = {(0, 0): 0}
    for c in text:
        nxt = {}
        for e, word in units(c).items():
            for (offset, last), bits in row.items():
                if not raw.startswith(word, offset):
                    continue
                if c == '\ufeff' and e == 26 and e != last:
                    continue
                state = offset+len(word), e
                cost = bits + 8*len(word) + 24*(e != last)
                if state not in nxt or cost < nxt[state]:
                    nxt[state] = cost
        row = nxt
    return min(bits for (p, _), bits in row.items() if p == len(raw))


def proof():
    """Bound arbitrary continuations after first alignment.

    Every reached prefix ends outside ECI 26 and 30. At most 42 bits
    remain. A fresh dot under 30 costs at least 41, leaving no room for
    another scalar. It cannot end the stream because no compact dot word
    is suffix-compatible with A1 A4. Every other 30-cell copies under 29.
    A continued UTF-8 run starting with U+FEFF is also excluded by the
    terminal assignment. So the entire suffix copies independently.

    The closing scalar is non-ASCII, hence any continuation costs at least
    8 bits. Reopening its existing run costs at most a declaration and
    the current mode's header. A change of mode already paid a header.
    """
    assert all(HANZI[c] == y for c, y in SHARED.items() if c != '·')
    dot = SHARED['·']
    assert all(not (dot.endswith(x) or x.endswith(dot)) for x in units('·').values())
    hits = closures()
    assert len(hits) == 2147
    assert min(p for p, *_ in hits) == 182
    for p, (page, mode), text, raw in hits:
        assert page not in (26, 30) and not any(c.isascii() for c in text)
        x = explicit(text, raw)
        gain = x-p
        assert gain <= ceiling(p)
        if p+8 <= LIMIT:
            assert gain + 12 + HEADER[mode][0] <= ceiling(p+8)
        # Below 16 spare bits one cannot open a fresh data segment.
        # Only one continuation byte or one more native cell can fit.
        unit = 8 if mode == 4 else 13
        for t in range(p, LIMIT+1):
            room = t-p
            extra = 0 if room < unit else unit if room < 16 else room
            charge = 12 + HEADER[mode][0] + extra if extra else 0
            assert x + charge <= maximum_base(t)
    print('First-alignment records', len(hits), 'minimum starter price', 182)
    return hits


def verify(hits=None):
    from cuts import proofs
    from optimize import capacity, certify
    from projection import floor
    assert capacity(2, 'M') == LIMIT
    for p, text, data in POINTS:
        raw = bytes.fromhex(data)
        if hits is not None:
            assert any((q, s, b) == (p, text, raw) for q, _, s, b in hits)
        x = p+ceiling(p)
        assert floor(text, raw, 0) == p
        for expanded, bits in ((False, x), (True, p)):
            version, plan, _ = certify(text, raw, 'M', expanded)
            assert version == (2 if expanded else 3 if x <= capacity(3, 'M') else 4)
            assert next(proofs(text, raw, expanded))['bits'] == plan.bits == bits
            if expanded:
                assert plan.segments[0] == (26, 4, RAW[:2])
                e, mode, payload = plan.segments[1]
                assert (e, mode) == (30, 13) and payload.startswith(PENDING)
        print('M base, expanded and gain', x, p, x-p, ascii(text))
    for t in range(182, LIMIT+1):
        assert ceiling(t) == max(ceiling(p) for p, *_ in POINTS if p <= t)
        assert maximum_base(t) == max(p+ceiling(p) for p, *_ in POINTS if p <= t)


if __name__ == '__main__':
    import sys
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify(None if '--examples-only' in sys.argv else proof())
