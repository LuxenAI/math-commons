"""Unbounded direct C exit. See the local results in FORWARD_L_USC.md."""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

from forward_76 import controls, pages_and_checks
from forward_l_usc import minimum_entry
from larger import TMP
from pair_l import DOT, catalogue
from round_price import WORDS


def closure(starts, rules):
    by_first = defaultdict(list)
    for x, y, _ in rules:
        assert min(x) >= 128 and len(y) == 1
        by_first[x[0]].append((x, y))
    seen = starts.copy()
    pending = list(starts)
    while pending:
        q = pending.pop()
        for x, y in by_first[q[0]]:
            z = q+y
            if z.startswith(x):
                r = z[len(x):]
                if not r:
                    return 0
                if r not in seen:
                    seen.add(r)
                    pending.append(r)
    return len(seen)


def verify(folder):
    table, words = folder/'catalogue', folder/'words'
    controls()
    pages = pages_and_checks(table, words)
    shared, all_pages = catalogue(table)
    minimum_entry(shared, all_pages)

    assert {x for x, y, _ in shared if y == DOT and min(x) >= 128} == {
        bytes.fromhex('b7'), bytes.fromhex('c2b7')}
    assert {y for x, y, _ in shared} == WORDS and all(y[0] != 0xa4 for y in WORDS)
    two = set()
    with words.open() as rows:
        for row in rows:
            p, _, payload, _ = row.split()
            if p == '26' and len(payload) == 4:
                two.add(bytes.fromhex(payload))
    starts = {y+DOT for y in two | WORDS} | {DOT+y for y in WORDS}
    assert len(two) == 442 and len(starts) == 669
    good = bytes.fromhex('a7a7a1a4')
    assert good not in starts and closure({good}, pages[22]) == 0
    assert bytes.fromhex('c382a1a4') in starts
    counts = {p: closure(starts, rules) for p, rules in sorted(pages.items())}
    assert counts == {7: 33682, 21: 84794, 22: 729734, 23: 20166}
    print('U S C four-byte starts', len(starts), 'closure sizes', counts)
    print('C entry after U S requires at least five bytes')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as directory:
        verify(Path(directory))
