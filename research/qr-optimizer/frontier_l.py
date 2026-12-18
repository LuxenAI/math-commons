"""Synthetic witnesses and a small independent family check through 2-L.

Take the same reversible units, prescribed text and concatenated bytes as
the main optimizer. X is the optimal base price at v1-9 widths. Here Y
is the price of a particular expanded plan with the following structure.

* ECI 26 Byte ط followed by ECI 30 Hanzi beginning with ·.
* Any continuation of that same shared Hanzi segment.
* At most two declared Byte runs of non-ASCII singleton units.

This script proves the savings and absolute ceilings for this family.
It supplies witnesses for a broader bound, whose upper direction requires
a separate argument. Every listed spelling attains the minimum expanded
price even under the wider fixed-input projection assumptions.
"""
from collections import defaultdict
from itertools import product

from dot_starter import POINTS as SHORT
from mappings import SHARED, alphabet, masks, units

LIMIT = 272
BASE = {222: 392, 230: 424, 238: 480, 246: 512, 254: 544, 262: 576, 270: 584}


def _points():
    # Keep the U+00A0 in the prior witness, including before the suffix.
    price, text, h = SHORT[-1]
    yield price, text, h
    yield 230, text + 'я', h + 'ef'   # final assignment ISO-8859-5
    # Lengthen the two Cyrillic runs separately. The final assignment is
    # now CP1251. The first я forces the base to leave UTF-8, the second
    # can share its predecessor's declaration and header.
    for price, a, b, tail in ((238, 1, 1, 0), (246, 1, 2, 0), (254, 2, 2, 0),
                              (262, 2, 2, 1), (270, 2, 2, 2)):
        suffix = 'Б' * a + 'С' * b + 'џ' + 'я' * tail
        text = 'ط·”Ī§Ю§о§ю§ў' + suffix
        h = 'd8b7a1a4a1b1cea7dea7eea7fea7a2' + suffix.encode('cp1251').hex()
        yield price, text, h


POINTS = tuple(_points())
ROWS = tuple((p, BASE[p], text, h) for p, text, h in POINTS)


def _prefixes(old, labels):
    """Exhaust the allowable shared Hanzi run and its base spellings."""
    raw = bytes.fromhex('d8b7a1a4')
    initial = {(u, v) for u, v in product(old['ط'], old['·'])
               if raw.startswith(u + v) or (u + v).startswith(raw)}
    assert initial == {(b'\xd8', b'\xb7')}
    first = labels['ط', b'\xd8'] & labels['·', b'\xb7']
    assert first
    yield 81, 4, raw[2:], first, 1

    def more(q):
        return [(c, x, y) for c, y in SHARED.items()
                for x in old[c] if (q + y).startswith(x) or x.startswith(q + y)]

    choices = more(raw[2:])
    assert {(c, x) for c, x, _ in choices} == {('‘', b'\xa1'), ('”', b'\xa1')}
    for c, x, y in choices:
        q = (raw[2:] + y)[len(x):]
        assert not more(q) and not first & labels[c, x]
        yield 94, 6, q, labels[c, x], 2


def _cover(options, price, length, q, mask, count):
    """Upper bound X by a concrete greedy all-Byte base cover.

    A singleton y cannot increase the expanded lead q. At each scalar the
    base word x must consume a prefix of q+y. An overtake cannot be undone.
    Maintain the intersection of available base assignments since the last
    opening and start a new run if the intersection empties. Every opening
    costs 24, every raw byte costs 8. All words are declared and reversible,
    no scalar here is a BOM, and counts are well below 256.

    At fixed depth the key determines every future possible transition.
    The largest greedy count dominates for this upper bound. Once the lead
    closes all further x=y, so a whole aligned suffix on the second page
    needs at most one more base opening.
    """
    row = {(q, 0, 0, mask): count}
    bound = {}
    for n in range(1, (LIMIT - price - 24) // 8 + 1):
        nxt = {}
        for (q, prev, used, mask), runs in row.items():
            for x, y, page, allowed in options[q[0]]:
                pages = used + (prev != page)
                cost = price + 24 * pages + 8 * n
                if pages > 2 or cost > LIMIT:
                    continue
                z = q + y
                if not z.startswith(x):
                    continue
                tail = z[len(x):]
                common = mask & allowed
                total = runs + (not common)
                if tail:
                    key = tail, page, pages, common or allowed
                    if total > nxt.get(key, 0):
                        nxt[key] = total
                else:
                    assert pages == 2
                    for k in range((LIMIT - cost) // 8 + 1):
                        p = cost + 8 * k
                        cover = 8 * (length + n + k) + 24 * (total + (k > 0))
                        bound[p] = max(bound.get(p, 0), cover)
        row = nxt
    return bound


def family():
    old = dict(alphabet())
    labels = masks(old)
    options = defaultdict(list)
    for c, words in old.items():
        if c.isascii():
            continue
        for page, y in units(c).items():
            if len(y) == 1:
                assert c != '\ufeff'
                for x in words:
                    options[x[0]].append((x, y, page, labels[c, x]))
    tables = [_cover(options, *start) for start in _prefixes(old, labels)]
    for cap in range(224, LIMIT + 1):
        bounds = [(p, x) for table in tables for p, x in table.items() if p <= cap]
        assert max(x for p, x in bounds) == max(x for p, x in BASE.items() if p <= cap)
        assert max(x - p for p, x in bounds) == max(x - p for p, x in BASE.items() if p <= cap)
    print('49 family ceilings checked')


def verify():
    from cuts import proofs
    from optimize import certify
    from projection import floor

    assert tuple(p for p, *_ in POINTS) == tuple(BASE)
    for p, x, text, h in ROWS:
        raw = bytes.fromhex(h)
        assert floor(text, raw, 0) == p
        for expanded in (False, True):
            version, plan, _ = certify(text, raw, 'L', expanded)
            assert version == (2 if expanded else 3 if x <= 440 else 4)
            assert plan.bits == next(proofs(text, raw, expanded))['bits'] == (p if expanded else x)
            if expanded:
                first, second, *rest = plan.segments
                assert first == (26, 4, b'\xd8\xb7')
                assert second == (30, 13, b'\xa1\xa4\xa1\xb1')
                assert len(rest) == 2
                for e, m, data in rest:
                    assert m == 4 and min(data) >= 128
                assert sum(len(data) for _, _, data in rest) == len(text) - 3
        print('2-L', x, '->', p, 'bits, saving', x - p)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    family()
    verify()
