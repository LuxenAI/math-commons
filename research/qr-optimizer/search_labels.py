"""Version-one bounds for the paired-reader grammar, plus exact witnesses.

The implicit search excludes a base-incompatible Hanzi cell whenever the
expanded plan has no ECI and costs at most 152 bits. The copying bound
applies to any expanded plan with no such cell, explicit or implicit.
This file does not exclude an explicit ECI 30 middle dot by itself.

Assume the unit tables from mappings.py, common implicit assignment, same
clean text and concatenated bytes, ordinary Model 2 modes without FNC1 or
structured append. The base must have a spelling. Run with assertions on.
"""
from collections import defaultdict
from heapq import heappop, heappush

from mappings import HANZI, PLAIN, alphabet, decode1, masks, units
from optimize import capacity, certify
from cuts import proofs

LABELS = (
    # The corner quotes and separator are halfwidth Shift-JIS. The
    # ideographs are GB2312. These illustrative titles are literal strings.
    ('H', '｢山｣',      'a2c9bda3',           104, 69),
    ('Q', '｢山｣篇',    'a2c9bda3c6aa',       144, 98),
    ('M', '｢山･海｣',   'a2c9bda5baa3a3',     176, 118),
    ('L', '｢山･海｣篇', 'a2c9bda5baa3a3c6aa', 216, 147),
)


# The maximum base price, attained with all available bits at M and L.
# Even positions use Shift-JIS, odd positions use GB2312.
EDGE_LABELS = (
    LABELS[0],
    ('Q', '駅前･北',     '8977c7b0a5b1b1',       149, 103),
    ('M', '東京･大阪',   '938cbea9a5b4f38de3',   186, 128),
    ('L', '東京｢山｣篇',  '938cbea9a2c9bda3c6aa', 221, 152),
)


def copyable_caps():
    """Maximum saving for a base-copyable expanded spelling fitting v1.

    If all its Hanzi cells are strict, explicit plans can be copied with
    ECI 30 replaced by 29 (only native Hanzi and neutral modes use 30).
    Implicit Latin-1 and UTF-8 can be copied as well. For implicit SJIS,
    track only requests for S = Shift-JIS Byte or Kanji, and H = Hanzi.
    Ignore numeric and alphanumeric, which work under either assignment.
    Group consecutive equal requests. Declare 20 or 29 at the beginning
    of each group, paying at most 12 bits. S costs >= 20 in the original.
    H costs >= 29. An H group cheaper than 42 can only be a single Hanzi
    and its 29-bit segment can be rewritten as a 28-bit ECI-29 Byte
    segment before charging the declaration. All prices use v1-9 widths.

    Enumerate these alternating groups. Above the chosen group minima,
    the excess is 0, 5 or >=8. S can cost 20 (Byte), 25 (Kanji), or
    >=28. A non-singleton H costs 42 or >=55. Additional neutral modes
    cost >=18. This tightens the absolute base cap for H and Q, whose
    longest alternations leave only 3 and 6 bits of slack.
    """
    result = {}
    for level, _, _, before, after in EDGE_LABELS:
        cap = capacity(1, level)
        stack = [(0, 0, '')]
        best = absolute = 0
        while stack:
            cost, extra, last = stack.pop()
            if cost > cap:
                continue
            best = max(best, extra)
            room = cap - cost
            excess = room if room >= 8 else (5 if room >= 5 else 0)
            absolute = max(absolute, cost + excess + extra)
            if last != 'S':
                stack.append((cost + 20, extra + 12, 'S'))
            if last != 'H':
                stack.append((cost + 29, extra + 11, 'H'))
                stack.append((cost + 42, extra + 12, 'H'))
        assert absolute == before <= capacity(2, level)
        assert best == before - after
        result[level] = best
    return result


def _table(old, codec, direction):
    """Orient p and s so that |p|-|s| can increase by at most one."""
    table = defaultdict(set)
    for c, words in old.items():
        if c.isascii():
            assert words == {c.encode()}
            continue
        u = units(c)
        choices = [(4, u.get(codec)), (8, u.get(20)), (13, PLAIN.get(c))]
        for mode, y in choices:
            if not y or mode == 8 and len(y) != 2:
                continue
            bad = mode == 13 and HANZI.get(c) != y
            for x in words:
                assert not bad or x != y
                p, s = (y, x) if codec == 20 else (x, y)
                assert -2 <= len(p) - len(s) <= 1
                assert codec != 3 or abs(len(p) - len(s)) <= 1
                p, s = p[::direction], s[::direction]
                price = 8 * len(y) if mode == 4 else 13
                table[s[0]].add((p, s, mode, bad, price))
    return table


def _positive(table, codec, direction, cap):
    """Explore only one excursion from a zero lag. q is the unmatched p tail.

    If p has led s, a next pair must satisfy q+p_i = s_i+q'. Charge
    expanded payload bits and one header per mode run. Even a substring
    of a plan can afford these headers, as distinct runs require distinct
    original segments. Relax out all guessing restrictions. Treat ASCII
    as free identities, preserving the previous mode. Every further step
    shrinking the queue costs >=8 and removes <=2 bytes.
    """
    todo = [(0, b'', False, 0)]
    settled = set()
    while todo:
        cost, q, seen, last = heappop(todo)
        if cost > cap:
            break
        state = (q, seen, last)
        if state in settled:
            continue
        settled.add(state)
        # For SJIS/UTF-8 even a one-sided partial path cannot hit the cell.
        # Latin-1 can hit it, but must close the excursion in this direction.
        assert not seen or (codec == 3 and q), (codec, direction, cost, q)
        if len(q) > 2 * ((cap - cost) // 8):
            continue
        if q:
            if q[0] < 128:
                heappush(todo, (cost, q[1:] + q[:1], seen, last))
            if codec == 26:
                # Scalars absent from alphabet() have only UTF-8, so
                # x=y. For a k-byte identity, q+y must start with y,
                # forcing y to be the first k bytes of q repeated forever.
                for k in (2, 3, 4):
                    y = (q * 4)[:k]
                    if decode1(y[::direction], 'utf8') is not None:
                        step = 8 * k + 12 * (last != 4)
                        heappush(todo, (cost + step, (q + y)[k:], seen, 4))
            options = table[q[0]]
        else:
            options = (item for row in table.values() for item in row)
        for p, s, mode, bad, price in options:
            if not (z := q + p).startswith(s):
                continue
            tail = z[len(s):]
            if not tail and not (seen or bad):
                continue
            step = price + (16 if mode == 13 else 12) * (mode != last)
            if cost + step <= cap and (tail, seen or bad, mode) not in settled:
                heappush(todo, (cost + step, tail, seen or bad, mode))
    return len(settled)


def implicit_exclusion():
    """Rule out a noncopyable Hanzi in a <=152-bit implicit plan.

    Let x be the base unit for each scalar and y the implicit expanded
    unit. Equality holds on concatenation, with no alignment assumption.
    Orient (p,s) as (y,x) for SJIS, (x,y) otherwise. On any excursion
    between successive aligned boundaries, the prefix length difference
    |p|-|s| cannot jump from negative to positive (checked per unit). It
    can therefore have a positive prefix and a negative suffix, at most.

    An incompatible Hanzi is never aligned on both ends since x!=y.
    Nor can it itself flip the sign, since its two bytes differ in length
    by at most one from x. Thus the cell must appear on a positive
    prefix, or on a positive prefix after reversing words and order.
    Latin-1 cannot flip either way, so require closure in its orientation.
    """
    old = dict(alphabet())
    counts = {}
    for codec in (3, 20, 26):
        for direction in (1, -1):
            table = _table(old, codec, direction)
            counts[codec, direction] = _positive(table, codec, direction, 152)
    return counts


def _verify(text, raw, level, expected):
    reports = []
    for expanded, (version, bits) in zip((False, True), expected, strict=True):
        v, plan, _ = certify(text, raw, level, expanded)
        assert (v, plan.bits) == (version, bits)
        assert next(proofs(text, raw, expanded))['bits'] == bits
        reports.append(f'{bits} bits v{v}')
    print(level, text, ' -> '.join(reports))


def labels():
    for level, text, h, before, after in LABELS:
        raw = b''.join(c.encode('shift_jis' if c in '｢･｣' else 'gb2312') for c in text)
        assert raw == bytes.fromhex(h)
        _verify(text, raw, level, ((2, before), (1, after)))
    for level, text, h, before, after in EDGE_LABELS[1:]:
        raw = b''.join(c.encode('gb2312' if i % 2 else 'shift_jis')
                       for i, c in enumerate(text))
        assert raw == bytes.fromhex(h)
        _verify(text, raw, level, ((2, before), (1, after)))


def _shifted():
    """Search for short synthetic collisions after UTF-8 ط and ECI-30 Hanzi ·.

    The base prefix can use D8 B7, leaving A1 A4 pending from the expanded
    spelling. Continue with <=2 explicit single-byte pages. Keep a witness
    maximizing switches in one base factorization for each frontier state.
    This heuristic suggests candidates. cuts.proofs checks all factorizations.
    """
    old = dict(alphabet())
    labels = masks(old)
    options = defaultdict(list)
    for c, words in old.items():
        if c.isascii():
            continue
        for e, y in units(c).items():
            if len(y) == 1:
                for x in sorted(words):
                    options[x[0]].append((x, y, c, e, labels[c, x]))
    row = {(b'\xa1\xa4', None, 0, labels['·', b'\xb7']):
           (2, 'ط·', bytes.fromhex('d8b7a1a4'))}
    for length in range(1, 18):
        nxt = {}
        closed = []
        for (q, last, pages, mask), (runs, text, raw) in row.items():
            for x, y, c, e, allowed in options[q[0]]:
                count = pages + (last != e)
                if count > 2 or not (z := q + y).startswith(x):
                    continue
                key = z[len(x):], e, count, mask & allowed or allowed
                record = runs + (not mask & allowed), text + c, raw + y
                if not key[0]:
                    closed.append(record)
                elif key not in nxt or nxt[key] < record:
                    nxt[key] = record
        row = nxt
        if length in (12, 17):
            yield max(closed)[1:]


def synthetic():
    near, win = _shifted()
    _verify(*near, 'M', ((4, 368), (3, 225)))
    assert capacity(2, 'M') == 224
    for level, old, new in [('L', 4, 2), ('Q', 6, 3), ('H', 8, 4)]:
        _verify(*win, level, ((old, 576), (new, 265)))


if __name__ == '__main__':
    print('Copyable savings', copyable_caps())
    print('Implicit states', implicit_exclusion())
    labels()
    synthetic()
