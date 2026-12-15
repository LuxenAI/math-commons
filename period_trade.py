"""Pareto-minimal strict and expanded bit prices. See PERIOD_TRADE.md."""
from collections import Counter

from cuts import factors, words
from kanji_cut import segments
from mappings import CODECS, SINGLE
from optimize import solve
from period import example, price, strict
from period_joint import narrow
from period_nine import SHORT
from period_strict import contacts, parse, score, rule
from strict_limits import least, witness, WIDE


def frontier(t, b):
    """Return (strict bits, expanded bits) pairs in increasing expanded price."""
    p = price(t, b)
    pairs = [(strict(t, b), p)]
    if b == 0:
        if t == 2:
            pairs.append((p+34, p+11))
        last = p+(16 if t < 3 else 11)
    else:
        if t == 2:
            pairs.append((280, p+19))
            last = p+27
        else:
            last = p+(19 if t < 4 or t%3 == 1 else 11)
    pairs.append((least(t, b), last))
    return pairs


def check_cases(b, two, lines):
    """Only the wider cases below the last price need extra exclusions."""
    cap = 26 if two else 18
    counts = Counter()
    reverse = False
    for line in lines:
        if line.startswith('result 1 '):
            reverse = True
        if not line.startswith('path ') or int(line.split()[1].split('+')[1]) > cap*3:
            continue
        assert not reverse
        row, k, y, a, m, tail = parse(line, b)
        delta = y-price(k, b)
        assert m == 4 and delta <= cap
        if tail:
            assert a == 13 and delta >= 11
            counts['crossing'] += 1
            continue
        assert row[-1][1] == {(26, 4)}
        x = segments(row, b)
        if two:
            assert k in (1, 2)
            assert a in SINGLE or (a == 29 and k == 2 and delta == 24)
            # If t=2 and k=1, a two-byte UTF-8 prefix is forced.
            cost = x + 48*(k == 1)
            if cost < y+16*(k == 1):
                assert k == 2 and delta == 19
                assert delta+8 > cap and x < y
                counts['cheaper strict'] += 1
                continue
            if delta == 24 and cost < 280:
                assert k == 2 and x == 256
                _, text, raw = SHORT[1]
                data = bytes.fromhex(raw)
                assert data == b''.join(z for z, _ in row)
                for c, label in zip(text, line.split()[3:-1], strict=True):
                    page, mode, _, z, _ = rule(label)
                    assert (page, mode) in words(c, True, 0)[z]
                assert solve(text, data, b).bits == 239+4*b < y
                assert any(chain == row and not g for g, chain in factors(text, data, False))
                counts['cheaper expanded'] += 1
                continue
            assert cost >= (328 if delta < 19 else 280)
            counts['priced'] += 1
        else:
            assert a in SINGLE
            if x < y:
                assert k == 3 and delta == 11
                # At t=3 even one high suffix fails the budget. At
                # t mod 3 = 1 the residue charge alone raises +11 to +19.
                assert delta+8 > cap and score(k, b)+33+16 > score(1, b)+3*cap
                counts['residue or copy'] += 1
                continue
            # T(t)-T(k) is at most the omitted UTF-8 body score.
            assert x >= strict(k, b)
            counts['priced'] += 1
    print('Band', b, 'through', cap, 't=2 only', two, sorted(counts.items()))
    if two:
        assert counts == {'cheaper strict': 1, 'cheaper expanded': 1,
                          'priced': 86, 'crossing': 96}
    else:
        assert counts == {'residue or copy': 1, 'priced': 68, 'crossing': 32}


def verify():
    for b in (1, 2):
        for two, limit in ((False, 677), (True, 701)):
            check_cases(b, two, contacts(b, limit).read_text().splitlines())
    for b in range(3):
        for t in range(1, 20):
            items = [example(t)]
            if t == 2:
                if not b:
                    items.append(narrow(t))
                else:
                    s, h = WIDE[0]
                    items.append(('߿'+s, '߿'.encode()+bytes.fromhex(h)))
            items.append(witness(t, b))
            pairs = frontier(t, b)
            assert all(x1 > x2 and y1 < y2 for (x1, y1), (x2, y2) in zip(pairs, pairs[1:]))
            for (text, raw), (x, y) in zip(items, pairs, strict=True):
                for flag, bits in ((False, x), (True, y)):
                    plan = solve(text, raw, b, flag)
                    options = list(factors(text, raw, flag))
                    assert all(not g for g, _ in options)
                    assert min(segments(row, b) for _, row in options) == bits == plan.bits
                assert plan.segments[1][:2] == (30, 13)
                assert sum(len(z)-len(z.decode(CODECS[a])) for a, m, z in plan.segments if m == 4) == t
            if t <= 7:
                print('Band', b, 't', t, 'frontier', pairs)
    print('Verified every frontier example through t=19')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
