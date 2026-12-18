"""Forward F and reverse C endings at 104 opening bits. See LATE_F.md."""
from math import inf
from pathlib import Path
from tempfile import TemporaryDirectory

from end_h import closure
from forward_m import witness
from larger import tables
from pair_l import catalogue, checked_distances, predecessors
from short_labels import check


def after_shared(file):
    shared, pages = catalogue(file)
    starts = predecessors(shared)
    prices = {}
    for page, cells in pages.items():
        steps = [(x, y[0], 128*d+1) for x, y, d in cells]
        _, two = checked_distances(steps, {b'\xe4': 256, b'\xd1': 384})
        value = min(128*d+two.get((p, 0xa4, w), inf) for (p, w), d in starts.items())
        if value < inf:
            prices[page] = value
    assert prices == {5: 649, 6: 524, 7: 916, 15: 518, 18: 1031, 21: 777, 22: 423, 23: 1032}
    assert [p for p in prices if prices[p] == 423] == [22]
    assert 3*128+38 < min(prices.values())
    print('C before final H, costs 128d + C words', sorted(prices.items()))


def non_c(file):
    hanzi = set()
    shift = set()
    final = set()
    for line in file.read_text().splitlines():
        raw, new, p, m, _, _ = line.split()
        x, y = bytes.fromhex(raw), bytes.fromhex(new)
        page, mode = int(p), int(m)
        if page in (20, 26, 28, 29):
            assert len(x) <= len(y) or len(x) == 3
        if page == 29 and mode == 13:
            assert len(y) == 2
            if len(x) <= 2:
                hanzi.add((x, y))
        if page == 20 and mode == 4:
            if len(x) <= 2:
                shift.add((x, y))
            for i in range(1, len(x)-len(y)+1):
                if x[i:i+len(y)] == y:
                    assert len(x) == 3
                    final.add((x[:i], len(x)-i-len(y)))
    assert final == {(b'\xef\xbd', 0), (b'\xef', 1)}
    # A one-byte lead cannot grow at the remaining cost. For
    # two bytes include every high two-byte predecessor and check
    # low-byte rotations are never needed.
    def grow(old, rules):
        pending = list(old)
        seen = set()
        while pending:
            r = pending.pop()
            if r in seen:
                continue
            assert len(r) == 2 and min(r) >= 128
            seen.add(r)
            for x, y in rules:
                z = x+r
                if z.endswith(y) and len(z) == 2+len(y):
                    pending.append(z[:-len(y)])
        return seen

    leads = grow({b'\xef\xbd'}, shift)
    assert leads == {b'\xef\xbd', b'\xbd\xef'}
    leads = grow(leads, hanzi)
    assert sorted(q.hex() for q in leads) == ['82e5', '8bd2', 'a4e7', 'bdef', 'efbd']
    assert leads.isdisjoint(bytes.fromhex(k) for k in ('a1a4', 'a4a1', 'a4ae', 'a4b1', 'a4c1'))
    print('H before Shift JIS Byte, leads', sorted(q.hex() for q in leads))


def verify():
    witness()
    closure()
    with TemporaryDirectory() as tmp:
        file = Path(tmp)/'rules'
        tables(file)
        candidates = {s for s in check(file, False)[104] if s.startswith('F')}
        assert candidates == {'FHSB', 'FHSC', 'FSBH', 'FSCH', 'FSFH', 'FSHB', 'FSHC', 'FSKH', 'FSTH'}
        reverse = check(file, True)[104]
        assert {s for s in reverse if s.endswith(('C', 'U'))} == {'FHSC', 'FSHC'}
        non_c(file)
        after_shared(file)
        print('At d <= 3 with 128d + Byte words < 423, only FHSC and FSHC remain after F.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
