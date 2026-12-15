"""Sharp price for UTF-8 then declared Hanzi then a single-byte page at 10-Q."""
from collections import defaultdict
from math import inf
from pathlib import Path
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from cuts import factors, proofs
from hanzi_exit import check_exit
from larger import TMP, tables
from mappings import CODECS, HANZI, clean, units
from optimize import HEADER, capacity, certify, solve
from pair_l import DOT, PAGES, catalogue, checked_distances, predecessors
from projection import floor
from round_price import N, arcs, inspect
from v10_qh import example

CEILING = 462
USGC, MORE, UGSC = range(3)

# Map a price in twelfths of one bit to the bytes charged that price.
# Unlisted bytes cost zero. The C++ replay checks every inequality.
POTENTIALS = {
    3: (
        {60: 'a1', 72: '81'},
    ),
    4: (
        {60: '8e8f9fa1a5acaeb4bcc0c3c4c5c6cadddee3e5e6eafd', 72: '81'},
    ),
    5: (
        {30: 'a6c3c4', 60: 'a1', 72: '81'},
    ),
    6: (
        {60: 'a1a5c0c2c3c4', 72: '81'},
    ),
    7: (
        {12: '98', 30: '878fa7af', 60: '818388a1a3a8', 72: '84'},
    ),
    8: (
        {60: 'a1'},
    ),
    9: (
        {12: '81', 60: '8b9198a1ae', 72: '83'},
        {60: '91a1a6acaec0cee2', 72: '8183'},
    ),
    10: (
        {60: 'a1', 72: '81'},
    ),
    11: (
        {60: 'a1', 72: '81'},
    ),
    12: (
        {30: 'a1a5c0c2c3c4e3ebec', 72: '81'},
    ),
    13: (
        {},
    ),
    15: (
        {60: '808494a1a5b1b5c0', 72: '81'},
        {60: '8494a1a2a5b1b5b9c0c4e0e2', 72: '81'},
    ),
    16: (
        {60: '82a1', 72: '81'},
        {60: 'a1b8', 72: '81'},
    ),
    17: (
        {60: 'a1', 72: '81'},
    ),
    18: (
        {60: '8084a1a5c0', 72: '81'},
        {60: '84a1a5c0c3c4e2', 72: '81'},
    ),
    21: (
        {60: '87a1a6b5b7be', 132: '81'},
        {60: 'a1a6b5b7bec3c4cb', 72: '81'},
    ),
    22: (
        {5: '8289b7b9c7d7e0e7f0f7', 10: '8083858788a2a4b3b4b5b6bec3c5c6ced3d5d6dee3e5e6eef3f5f6fe', 15: '8d9eacbbcbdbebfb', 24: '90b1c1d1f2', 34: '98', 39: '8fa7afbdcdddedfd', 48: 'a6b2c2d2e2', 51: '8eab', 63: '8b', 68: 'b0c0d0', 72: '84a5', 77: '81a3a8', 118: 'a1ae'},
        {11: '80889ea2a4b5b7bbbec5c7cbced5d7dbdee5e7ebeef5f7fbfe', 21: 'b3b6c3c6d3d6e3e6f6', 31: '8f98af', 40: '8eab', 42: 'a7b1b4bdc1cdd1ddedfd', 62: 'e2', 72: '8b', 83: '8184a3a5a6a8b0b2c0c2d0d2', 122: 'a1ae'},
    ),
    23: (
        {60: 'a1', 72: '81'},
    ),
    24: (
        {60: '8ca1a5acbcc5', 72: '81be'},
        {60: 'a1aaacc1c3d7d8', 72: '81be'},
    ),
}


def profiles(order):
    extra = order == MORE
    x, z = capacity(9, 'Q')+1, capacity(10, 'Q')
    assert (x, z) == (1057, 1232)
    headers = 4*12+2*(HEADER[4][0]+HEADER[13][0])
    assert headers == 104
    if extra:
        headers += 12+HEADER[13][0]
        assert headers == 132
    valid = []
    data = CEILING-headers
    for n in range(2+int(extra), data//13+1):
        for m in range(1, (data-13*n)//8+1):
            for b in range(2 if order == USGC else 0, (data-13*n-8*m)//8+1):
                q = data-13*n-8*(m+b)
                if not b and q < 8:  # A wholly ASCII U still needs a byte.
                    continue
                size = m+2*n+b
                assert size+3*q//10 < 256
                for s in range((b+3)//4, b//2+1):
                    count = m+n+s
                    if 8*size+24*count+(q if q >= 8 else 0) < x:
                        continue
                    excess = size-count
                    direct = 8*size+12*count+excess+20*(3*q//10)
                    runs = 8*size+24*min(count, 2*excess+1)+q
                    valid.append((b, min(direct, runs)))
    maximum = max(cost for b, cost in valid if b or order != UGSC)
    assert maximum < x
    result = len(valid), maximum, max(b for b, cost in valid)
    assert result == ((3362, 1046, 26), (726, 915, 16), (3555, 1046, 26))[order]
    print(len(valid), 'profiles, implicit at most', maximum, 'bits', flush=True)


def alignment(table):
    check_exit()
    shared, pages = catalogue(table)
    for i in range(128):
        c = chr(i)
        if clean(c):
            assert set(units(c)) == set(CODECS) and set(units(c).values()) == {c.encode()}
    for mode in (1, 2):
        for n in range(1, 256):
            body = (10*n+2)//3 if mode == 1 else (11*n+1)//2
            assert 3*body >= 10*n and 8 <= HEADER[mode][0]+body <= 20*n
    assert not any(len(x) > len(y) and (x.startswith(y) or x.endswith(y)) for x, y, _ in shared)
    starts = {y[len(x):] for x, y, _ in shared if len(x) < len(y) and y.startswith(x)}
    assert starts == {b'\xae', b'\xb1'}
    assert all(x[:1] not in starts for x, y, _ in shared)
    assert all(not y.startswith(x) for x, y, _ in shared if y == DOT)
    assert {x.hex() for x, y, _ in shared if y == DOT and min(x) >= 128} == {'b7', 'c2b7'}
    predecessors(shared)
    terminals = []
    for p, rules in pages.items():
        for x, y, d in rules:
            if min(x) >= 128 and len(x) > 1 and x.endswith(y):
                c = y.decode(CODECS[p])
                assert len(x) == 2 and d == 1
                assert {e for e, v in units(c).items() if v == x} == {26}
                terminals.append((p, x, y))
    assert len(terminals) == 313 and {p for p, x, y in terminals} == set(PAGES)
    departures, negative, first = set(), set(), set()
    with table.open() as rows:
        for row in rows:
            a, b, page, mode, mask, hit = row.split()
            x, y = bytes.fromhex(a), bytes.fromhex(b)
            p, mask = int(page), int(mask)
            if mode == '13':
                first.add(y[0])
                if y.startswith(x):
                    assert not mask & (1<<26)
                    if x != y:
                        assert x == b'\xa1' and not mask & (1<<3)
                if x.startswith(y) and x != y:
                    negative.add((a, b))
            if p == 26:
                assert len(x) <= len(y)
                assert (mask == 1<<26) if x == y else not mask & (1<<26)
                if len(x) < len(y) and y.startswith(x):
                    departures.add((x, y))
            if mask == 1<<29 and (p in PAGES or p == 26 or mode == '13'):
                c = y.decode('euc_kr' if p == 30 else CODECS[p])
                assert (HANZI.get(c) == x) == (161 <= x[0] <= 164 or 176 <= x[0] <= 250)
    assert negative == {('e7bc82', 'e7bc')} and 0x82 not in first
    assert len(departures) == 9
    print('Nine U starts and', len(terminals), 'C terminals', flush=True)
    return pages, direct_exit(shared, pages)


def native_ceilings(rules, wrap, combined, cap=25, *, mixed=False):
    """Maximum eligible C words over the direct-exit queue language.

    Use the two synchronized copies of the automaton from round_price.
    On an arc i -> j, keep the largest score for each exact C count.
    By default all active words contain only high bytes. The mixed
    extension in NATIVE_ROOM.md permits low bytes and free ASCII moves.
    """
    roots = set()
    for x, y, loss in rules:
        if len(x) > 1 and x.endswith(y):
            assert len(x) == 2 and x[0] >= 128 and loss == 1
            roots.add(x[0])
    moves = [(x, y[0], int(len(x) == 2 and not loss) + (len(x)-1 if combined else 0))
             for x, y, loss in rules if mixed or min(x) >= 128]
    if mixed:
        assert all(y >= 128 and max(x) >= 128 for x, y, _ in moves)
        moves = [(bytes(c if c >= 128 else 0 for c in x), y, v) for x, y, v in moves]
        moves.append((b'\0', 0, 0))
    accept = 6 if wrap else 2

    def blank():
        return defaultdict(lambda: defaultdict(dict))

    def store(matrix, i, j, count, score):
        if count < cap and score > matrix[i].get((j, count), -1):
            matrix[i][j, count] = score

    def product(left, right):
        out = defaultdict(dict)
        for i, row in left.items():
            for (j, d), k in row.items():
                for (end, e), v in right.get(j, {}).items():
                    store(out, i, end, d+e, k+v)
        return out

    # Untouched leaves on the first copy, the unique jump between
    # copies, and a single inverse step per rewritten leaf on the second.
    a = blank()
    for c in range(0 if mixed else 128, 256):
        for i, j in arcs(c, wrap):
            store(a[c], i, j, 0, 0)
            if j == accept:
                store(a[c], i, N, 0, 0)
    for x, y, score in moves:
        edges = list(arcs(x[0], wrap))
        for c in x[1:]:
            edges = [(i, v) for i, u in edges for j, v in arcs(c, wrap) if u == j]
        for i, j in edges:
            store(a[y], i+N, j+N, int(y >= 128), score)

    # The terminal itself costs one word and has no native credit.
    best = [-1]*(cap+1)
    for _ in range(cap):
        for c in roots:
            for i, row in a[c].items():
                for (j, count), v in row.items():
                    if j == i+N:
                        best[count+1] = max(best[count+1], v+int(combined))
        b = blank()
        for x, y, score in moves:
            matrix = a[x[0]]
            for c in x[1:]:
                matrix = product(matrix, a[c])
            for i, row in matrix.items():
                for (j, count), v in row.items():
                    store(b[y], i, j, count+int(y >= 128), score+v)
        a = b
    return best


def direct_exit(shared, pages):
    inspect(shared, pages)
    bounds, joint = [-1]*26, [-1]*26
    for page in (7, 21, 22, 23):
        for wrap in (False, True):
            bounds = list(map(max, bounds, native_ceilings(pages[page], wrap, False)))
            joint = list(map(max, joint, native_ceilings(pages[page], wrap, True)))
    assert bounds == [-1]*9+[0, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 5, 5, 6, 6]
    assert joint == [-1]*9+[5, 6, 9, 9, 11, 13, 13, 14, 14, 16, 17, 19, 21, 22, 24, 25, 26]
    assert bounds == sorted(bounds) and joint == sorted(joint)
    print('Direct exit, native ceilings for 9 through 25 words', bounds[9:], flush=True)
    print('Native count plus queue length', joint[9:], flush=True)
    return ''.join(map(str, bounds[9:])), ' '.join(map(str, joint[9:]))


def export(pages, prices, potentials):
    assert set(POTENTIALS) == set(pages) == set(PAGES)
    with prices.open('w') as out, potentials.open('w') as cert:
        for p, rules in sorted(pages.items()):
            for j in range(2):
                costs = [(x, y[0], d if j else 1) for x, y, d in rules if min(x) >= 128]
                single, pairs = checked_distances(costs)
                for c, t in enumerate(single):
                    if t < inf:
                        print(p, j, c, 0, 0, t, file=out)
                for (a, b, wrap), t in sorted(pairs.items()):
                    print(p, j, a, b, int(wrap), t, file=out)
                row = [0]*256
                for price, letters in POTENTIALS[p][j % len(POTENTIALS[p])].items():
                    for c in bytes.fromhex(letters):
                        assert c >= 128 and not row[c]
                        row[c] = price
                print(p, j, *row[128:], file=cert)


def witness():
    text, raw = example('Q')
    v, base, _ = certify(text, raw, 'Q', False)
    w, expanded, _ = certify(text, raw, 'Q', True)
    assert (v, w, base.bits, expanded.bits) == (10, 5, 1231, 463)
    assert solve(text, raw, 0, False).bits == 1058
    assert [row['bits'] for row in proofs(text, raw, False)][:2] == [1058, 1231]
    assert floor(text, raw, 0) == 463
    assert [(e, m) for e, m, _ in expanded.segments] == [(26, 4), (30, 13), (29, 13), (22, 4)]
    assert [len(data) for e, m, data in expanded.segments] == [2, 2, 36, 12]
    ((_, words),) = factors(text, raw, False)
    offset = sum(len(x) for x, labels in words[:-12])
    assert raw[offset:40].hex() == 'a1a5a1e3'
    loss = 0
    for c, (x, labels) in zip(text[-12:], words[-12:], strict=True):
        eligible = len(x) == 2 and x in (units(c).get(20), HANZI.get(c))
        loss += len(x)-1-int(eligible)
    assert loss == 3
    print('Control 1058 / 1231 / 463 bits, C loss', loss, flush=True)


def check_traversal(cap, output, order):
    lines = output.splitlines()
    assert lines[0] == 'Reverse controls 613 witness loss 3'
    contacts = [tuple(map(int, line.split()[1:])) for line in lines if line.startswith('Contact ')]
    layers = [line for line in lines if line.startswith('UTF-8 ')]
    assert len(lines) == 1+len(contacts)+len(layers)
    assert layers and int(layers[-1].split()[8]) == len(contacts)
    if order == UGSC:
        assert cap == 462 and not contacts
        assert layers[0].startswith('UTF-8 0 0 ')
        assert layers[-1].startswith('UTF-8 23 11 peak 12 visited 0 terminals 0 passed 0 of ')
        return
    if order == MORE:
        assert cap == 462 and len(layers) == 23 and not contacts
        assert layers[0].startswith('UTF-8 0 0 ')
        assert layers[-1] == 'UTF-8 15 7 peak 0 visited 0 terminals 0 passed 0 of 13920'
        return
    if cap == 463:
        assert len(layers) == 1 and len(contacts) == 6
        win = (2, 1, 19, 22, 12, 126, 209)
        assert win in contacts
        b, s, n, page, m, d, f = win
        assert 104+8*(b+m)+13*n == 463
        assert 8*(s+n+m)+d-f == 1231-1058 == 173
        return
    assert cap == 462 and len(layers) == 54
    assert layers[-1] == 'UTF-8 26 13 peak 403612 visited 35 terminals 2 passed 16 of 1566725'
    assert len(contacts) == 2 and set(contacts) == {
        (2, 1, 18, 22, 13, 74, 139), (2, 1, 18, 22, 13, 98, 171)}
    x, z = capacity(9, 'Q')+1, capacity(10, 'Q')
    for b, s, n, page, m, d, f in contacts:
        active = 104+8*(b+m)+13*n
        assert 0 <= cap-active < 8  # No omitted word can fit.
        gap = 8*(s+n+m)+d-f
        assert gap > z-x
        print('Terminal price', active, 'minimum width difference', gap, 'above', z-x)


def verify(folder):
    for order in (USGC, MORE, UGSC):
        profiles(order)
    witness()
    table, prices, cert = (folder/name for name in ('catalogue', 'pairs', 'potentials'))
    binary = folder/'forward-swap'
    run(['g++', '-O3', '-std=c++20', '-Wall', '-Wextra', '-D_GLIBCXX_ASSERTIONS',
         'forward_swap.cpp', '-o', binary], check=True)
    tables(table)
    pages, native = alignment(table)
    export(pages, prices, cert)
    for cap, b, order in [(463, 2, USGC), (CEILING, 16, MORE),
                          (CEILING, 26, UGSC), (CEILING, 26, USGC)]:
        print('Ceiling', cap, ('U S G C', 'extra Hanzi runs', 'U G S C')[order], flush=True)
        with table.open() as data:
            output = check_output([binary, str(cap), str(b), prices, cert, str(order), *native],
                                  stdin=data, text=True)
        print(output, end='', flush=True)
        check_traversal(cap, output, order)
    print('Verified forward Hanzi lower bound', CEILING+1, 'bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as folder:
        verify(Path(folder))
