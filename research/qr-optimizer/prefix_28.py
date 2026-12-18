"""Sharp 10-L bound with only 28 prescribed characters. See PREFIX_28.md."""

from cuts import factors, packing, words
from emit import stream
from mappings import HANZI, PLAIN, alphabet, units
from near_miss import PAGES, catalogue, maximum
from optimize import capacity, solve
from shift_exit import backward
from v10_684 import HEAD, PREFIX, QUEUE, check_prefix, copy_bounds

TEXT, RAW = PREFIX[:-1], HEAD[:-2]
PENDING = RAW[47:]


def prefixes():
    """Allow an arbitrary extension, including a final word spanning the cut."""
    assert len(TEXT) == 28 and len(RAW) == 56
    assert PENDING == bytes.fromhex('c1a1aea1c0d4b1a1a1')
    for expanded in (False, True):
        for guess in ((0, 3, 26, 20) if expanded else (0, 3, 26)):
            ends = [0]
            for c in TEXT:
                new = []
                for i in ends:
                    for x in words(c, expanded, guess):
                        if RAW.startswith(x, i) or x.startswith(RAW[i:]):
                            assert i + len(x) <= len(RAW)
                            new.append(i + len(x))
                ends = new
            expected = [47] if not guess else []
            if expanded and guess in (0, 26):
                expected.append(56)
            assert sorted(ends) == expected

        [(guess, path)] = factors(TEXT, RAW[:47], expanded)
        assert not guess and path[0] == (b'\xd8', {(24, 4)})
        assert packing(path, guess, 0)['bits'] == 971
        if not expanded:
            assert packing(path, guess, 1)['bits'] == 1114
            assert path[-1][1] == {(29, 4), (29, 13)}

    plan = solve(TEXT, RAW[:47], 0, False)
    assert plan.bits == 971 and plan.segments[-1] == (29, 13, b'\xd4\xb1\xa1\xa1')
    alt = plan.segments[:-1] + ((29, 4, plan.segments[-1][2]),)
    assert len(stream(9, alt)) == 973
    (g, declared), (u, implicit) = factors(TEXT, RAW, True)
    assert g == 0 and u == 26
    assert declared[0][1] == {(26, 4)} and implicit[-1][1] == {(0, 13)}
    assert packing(implicit, u, 0)['bits'] == 395
    # Exact narrow prices on this one declared word path, by final label.
    prices = {(0, 0): 0}
    for x, labels in declared:
        prices = {(p, m): min(price + 12*(p != e)
                      + (16 if m == 13 else 12)*((p, m) != (e, n))
                      + (8*len(x) if m == 4 else 13)
                      for (e, n), price in prices.items())
                  for p, m in labels if p}
    assert prices == {(29, 4): 462, (29, 13): 447, (30, 13): 475}
    print('Declared prefix prices', prices, 'implicit 395, base 971 and 1114')


def implicit_alignment():
    """The only possible first return to alignment in implicit native modes."""
    assert all(units(c).get(29) == y for c, y in HANZI.items())
    hanzi = {(x, y, 0) for c, y in PLAIN.items() for x in units(c).values()}
    kanji = {(x, y, 0) for c, xs in alphabet()
             if len(y := units(c).get(20, b'')) == 2 for x in xs}
    assert len(hanzi) == 22366 and len(kanji) == 23282
    assert all(len(x) <= 3 and len(y) == 2 for x, y, _ in hanzi | kanji)

    def roots(row):
        return {x[:-2] for x, y, _ in row if len(x) > 2 and x.endswith(y)}

    assert not roots(kanji) and roots(hanzi) == {b'\xe4'}
    undo = backward(hanzi)
    seen, todo = set(), roots(hanzi)
    while todo:
        q = todo.pop()
        if q not in seen:
            seen.add(q)
            todo.update(r for r, _ in undo(q))
    assert seen == {b'\xd1', b'\xe4'} and PENDING not in seen and QUEUE not in seen
    print('Native alignment requires Hanzi. All inverse Hanzi queues',
          sorted(q.hex() for q in seen))


def arithmetic():
    x, z = capacity(9, 'L') + 1, capacity(10, 'L')
    need = x - 971 - 8*len(PENDING)
    assert need == 814
    assert all(13*fee <= 40*price for price, fee in
               [(3, 8), (13, 40)] + [(8*n, 8*n+24) for n in (2, 3, 4)])
    assert 40*(683-395-24) < 13*need
    assert 40*(683-447) < 13*need
    room = 683-447-24
    assert room == 212 and 4*(room-12) < need
    assert 4*(683-462-24) < need
    assert [(h, m, a) for h in range(17) for m in range(27) for a in range(m+1)
            if 13*h+8*m <= room and 40*h+32*m-24*a >= need] == [(0, 26, 0), (2, 23, 0)]
    first = {(c, e, w, y) for c, y in HANZI.items() for e, w in units(c).items()
             if PENDING.startswith(w)}
    assert first == {('薄', 28, b'\xc1\xa1', b'\xb1\xa1'),
                     ('痢', 29, b'\xc1\xa1', b'\xc1\xa1')}
    assert TEXT+'薄' == PREFIX and RAW+b'\xb1\xa1' == HEAD
    assert 973 + 8*9 + 40*2 + 32*23 - 24 < x
    assert 973 + 8*9 + 32*26 - 24 < x
    assert 1114 + 8*(9+26) + 32*26 - 25 == 2201 > z


def singletons():
    # Non-ASCII singletons in the other Byte assignments can occur only
    # on page 20. Every such base alternative has odd length.
    extras = set()
    for c, xs in alphabet():
        if c.isascii():
            continue
        for p, y in units(c).items():
            if len(y) == 1 and p not in PAGES:
                extras.add(p)
                assert all(len(x) in (1, 3) for x in xs)
    assert extras == {20} and len(PENDING) % 2
    possible = {}
    for page in PAGES:
        rules = {(x, y): (5*h + 9*k,) for (x, y), (h, k) in catalogue(page).items()}
        score = maximum(rules, 0, PENDING)
        if score >= 0:
            possible[page] = score
    assert possible == {22: 25}
    assert tuple(maximum(catalogue(22), i, PENDING) for i in (0, 1)) == (5, 1)
    print('Maximum middle native savings by possible page', possible)


def verify():
    check_prefix()
    copy_bounds()
    prefixes()
    implicit_alignment()
    arithmetic()
    singletons()
    print('10-L, all extensions of the first 28 scalars and 56 bytes require >=684 bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
