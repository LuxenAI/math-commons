"""Check the aligned ends of the direct 10-L family. See FORWARD_L_ENDS.md."""
from mappings import clean, units, PLAIN, HANZI
from pair_l import PAGES
from forward_l import X, Z


def arrival_bound(edges):
    # Only active U words. Positive lead rules out ASCII.
    from collections import Counter
    at = [set() for _ in range(10)]
    for row in edges.values():
        for x, y in row:
            if y.startswith(x) and x != y:
                at[len(y)].add(y[len(x):])
            assert len(x) <= len(y) and (len(x) < 3 or x[0] >= 0xc0)
    # All lengths of the U text, limiting only the nondecreasing lead.
    pending = set().union(*at)
    stack = list(pending)
    while stack:
        q = stack.pop()
        assert not q.startswith(bytes.fromhex('d8b7'))
        for x, y in edges[q[0]]:
            if len(q)+len(y)-len(x) <= 5 and (q+y).startswith(x):
                r = (q+y)[len(x):]
                if r not in pending:
                    pending.add(r)
                    stack.append(r)
    assert Counter(map(len, pending)) == {1: 9, 2: 34, 3: 262, 4: 2004, 5: 17259}

    for b in range(2, 8):
        for q in at[b]:
            assert q and q[0] not in (0xd7, 0xd8)
            for x, y in edges[q[0]]:
                if b+len(y) <= 9 and (q+y).startswith(x):
                    at[b+len(y)].add((q+y)[len(x):])
    def lengths(b):
        return Counter(len(q) for q in at[b] if q[0] in (0xd7, 0xd8))
    assert [len(s) for s in at[2:]] == [6, 3, 17, 30, 140, 220, 553, 1478]
    assert lengths(8) == {4:43} and lengths(9) == {4:27, 5:25}
    # Equality for the local prefix alone. No closing C claim.
    emitted = bytes.fromhex('d0a0 c2a0 d8a2 c2a0 d8b7 c2a2 c2a0 d8b7')
    base = 'd0 a0 c2 a0 d8 a2 c2a0 d8'.split()
    q = b''
    assert len(emitted) == 16
    for c, a in zip(emitted.decode(), base, strict=True):
        x = bytes.fromhex(a)
        assert x in units(c).values() and (q+c.encode()).startswith(x)
        q = (q+c.encode())[len(x):]
        assert q
    assert q.startswith(b'\xb7') and (q[1:]+b'\xa1\xa4').hex() == 'c2a2c2a0d8b7a1a4'
    print('First D7/D8 fronts at 8 bytes, local U threshold 16 attained', flush=True)


def counts_ext(table, Y=680):
    for i in range(128):
        c = chr(i)
        if not clean(c):
            continue
        assert set(units(c).values()) == {bytes([i])}
        assert set(PAGES)|{26} <= set(units(c)) and c not in PLAIN
    departures = set()
    edges = {i:[] for i in range(128, 256)}
    with table.open() as rows:
        for row in rows:
            a, b, pg, mode, mask, hit = row.split()
            if pg != '26':
                continue
            assert len(a) <= len(b)
            x = bytes.fromhex(a)
            if min(x) >= 128:
                edges[x[0]].append((x, bytes.fromhex(b)))
            if a == b:
                assert int(mask) == 1<<26
            elif b.startswith(a):
                departures.add(b)
    arrival_bound(edges)
    assert departures == set('c383 ce9e d0a0 d0b0 d8b7 d8b8 e0b980 e7bc82 e9acaf'.split())
    assert not any(x.startswith(bytes.fromhex('a1a4')) or bytes.fromhex('a1a4').startswith(x) for x in units('·').values())
    assert {x.hex() for x in units('ط').values()} == {'d7', 'd8', 'd8b7'}
    assert {x.hex() for x in units('·').values()} == {'b7', 'c2b7', 'a150'}
    assert units(chr(0x5f7)) == {26:bytes.fromhex('d7b7')}
    assert not set('ط·'+chr(0x5f7)) & set(HANZI)
    profiles = {}
    raw = set()
    for g in range(1, (Y-133)//13+1):
        for m in range(1, (Y-133-13*g)//8+1):
            n = 4+2*g+m
            A = 80+40*g+32*m
            R = Y-133-13*g-8*m
            for high in (0, 1):
                assert n-high+3*(R+8*high)//10 < 256
            L = max(8, X+24-A, 4*X-3*Z-8*n-15*(g+1))
            if L > R:
                continue
            assert 15 <= g <= 29 and 20 <= m <= 43
            assert A+R-X < 260
            assert A+R-24*(1+m-6) <= 1530 < X
            profiles[g, m] = (L, R)
            # Direct enumeration of offsets in either representation.
            for high in (0, 1):
                for body in range(8*(1+high), R+8*high+1):
                    if A-32*high+24*high+body-24 >= X and 8*(n-high)+15*(g+1)+body >= 4*X-3*Z:
                        raw.add((g, m, body-8*high, high))
    assert len(profiles) == 64 and sum(R-L+1 for L, R in profiles.values()) == 929
    assert raw == {(g, m, a, h) for (g, m), (L, R) in profiles.items() for a in range(L, R+1) for h in (0, 1)}
    check_credits(profiles)
    print('End allowance', len(profiles), 'profiles', len(raw)//2, 'offset cases, with or without a high prefix', flush=True)


def check_credits(profiles):
    # Compare the closed form in C with every admissible cost a.
    tests = 0
    for (g, m), (low, high) in profiles.items():
        A = 80+40*g+32*m-X
        for d in range(24, A+high+1):
            joins, rest = divmod(A+high-d, 24)
            choices = [(a, *divmod(A+a-d, 24)) for a in range(max(low, d-A), high+1)]
            for w in range(34):
                k = min(w, rest//3)
                cost = max(low, d+24*joins+3*k-A)
                value = 32*joins+4*k-cost
                assert value == max(32*j+4*min(w, r//3)-a for a, j, r in choices)
                tests += 1
    print('Offset credit comparisons', tests, flush=True)


def boundary_examples():
    """Realize the four relaxed contacts on the version-9 side of the cut."""
    from cuts import factors, proofs
    from mappings import CODECS
    from optimize import capacity, certify, solve
    from projection import floor

    first = bytes.fromhex(
        'a1aea4a1cba1a1cba1a6a1cba1afa1cba3aaa1b1cba3a1c1a1b1dcb9'
        'a1a6c1a1ecbaa1eda1a6b1a1ecbaa1d3a1a6a1c0a1eca1c2')
    last = bytes.fromhex(
        'a1aea4a1cba1a1cba1a6a1cba1afa1cba3aaa1b1cba3a1c1a1b1dcb9'
        'a1aec1a1ecbaa1eda1aeb1a1ecbaa1d3a1aea1c0a1eca1c2')
    tails = {
        23: 'b1a1b2a1c0a7a1b1a1c2b1a7a7a1b1a8a7a3a7a3c2c2a0',
        24: 'b1a1b2a1c0a7a1b1a1c2b1a7a7a1b1a8a1b1a3a7a3c2c2a0',
        25: 'b1a1a1b1a1eca1b1a1a7a7a1c1a1afc0d192c090d090c0d08f',
    }
    for s, prefix in ((23, 'é'), (24, ''), (24, 'é'), (25, '')):
        g = last if s == 25 else first
        p = 25-s-len(prefix)
        body = bytes.fromhex(tails[s])+b'\x90'*p+(b'' if prefix else b'a')
        head = (prefix+'ط').encode()
        text = prefix+'ط·'+g.decode(CODECS[29])+body.decode(CODECS[22])
        raw = head+b'\xa1\xa4'+g+body
        v, base, _ = certify(text, raw, 'L', False)
        w, expanded, _ = certify(text, raw, 'L', True)
        assert (v, w, base.bits, expanded.bits) == (9, 5, capacity(9, 'L'), 679)
        assert expanded.segments == ((26, 4, head), (30, 13, b'\xa1\xa4'),
                                      (29, 13, g), (22, 4, body))
        middle = solve(text, raw, 1, False).bits
        assert middle == (2186 if s == 25 else 2191)
        assert [item['bits'] for item in proofs(text, raw, False)][:2] == [1856, middle]
        assert floor(text, raw, 0) == 679
        # Explicit scalar boundaries locate the first alignment on C.
        ((_, path),) = factors(text, raw, False)
        end = 28+len(prefix)
        lag = len(head)+2+len(g)-sum(len(x) for x, _ in path[:end])
        assert lag > 0
        for i, (x, _) in enumerate(path[end:], 1):
            lag += 1-len(x)
            assert (lag > 0) if i < s else (lag == 0)
        print('Boundary', s, len(prefix), p, base.bits, middle, expanded.bits,
              '9-L to 5-L, both readers', flush=True)


def attached_examples():
    from cuts import proofs
    from optimize import certify, solve
    from v10_681 import example
    original, raw = example('L')
    for left, right, Xn, Zm, Y in (('', 'a', 1868, 2196, 689), ('é', '', 1900, 2236, 697)):
        text = left+original+right
        data = left.encode()+raw+right.encode()
        v, b, _ = certify(text, data, 'L', False)
        w, e, _ = certify(text, data, 'L', True)
        assert (v, w, solve(text, data, 0, False).bits, b.bits, e.bits) == (11, 5, Xn, Zm, Y)
        assert [entry['bits'] for entry in proofs(text, data, False)][:2] == [Xn, Zm]
        print('Attached example', Xn, Zm, Y, 'both readers', flush=True)


if __name__ == '__main__':
    from argparse import ArgumentParser
    from pathlib import Path
    from subprocess import check_output
    from tempfile import TemporaryDirectory
    from time import perf_counter
    from forward_l import SEARCH, compile_checker, inventory
    from forward_swap import export
    from larger import TMP, tables
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser = ArgumentParser()
    parser.add_argument('--boundary', action='store_true', help='check just the four boundary examples')
    if parser.parse_args().boundary:
        boundary_examples()
        raise SystemExit
    TMP.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=TMP) as temp:
        directory = Path(temp)
        table, pairs, prices = (directory/name for name in ('catalogue', 'pairs', 'potentials'))
        attached_examples()
        tables(table)
        counts_ext(table)
        export(inventory(table), pairs, prices)
        binary = compile_checker(directory)

        def check(page, lo, hi, parts):
            begin = perf_counter()
            stats = [0]*5
            for part in range(parts):
                args = [binary, *map(str, (680, page, lo, hi, part, parts)), pairs, prices, 'ascii']
                with table.open() as source:
                    lines = check_output(args, stdin=source, text=True).splitlines()
                assert lines and len(lines[-1].split()) == 6 and lines[-1].startswith('Counts ')
                assert int(lines[-1].split()[-1]) == len(lines)-1
                for row in lines[:-1]:
                    assert row.startswith('Contact ')
                    g, s, m, d, f = map(int, row.split()[1:])
                    # Outward rounding ignores all joins after alignment.
                    a = 680-133-13*g-8*m
                    upper = 80+40*g+32*m-d
                    assert 8 <= a < 28 and upper+8*(a//8) < X
                    print('Rounded', g, s, m, d, f, a, upper+8*(a//8), flush=True)
                for i, v in enumerate(lines[-1].split()[1:]):
                    stats[i] += int(v)
            assert stats[-1] == (4 if (page, lo) == (22, 26) else 0)
            print(page, lo, hi, parts, *stats, round(perf_counter()-begin, 2), flush=True)

        print('Page g-min g-max parts states candidates relaxed C-states before-rounding seconds', flush=True)
        for page in SEARCH:
            if page == 22:
                continue
            for lo, hi in ((15, 22), (23, 27), (28, 29)):
                check(page, lo, hi, 4 if (page, lo) == (7, 23) else 1)
        for lo, hi, parts in ((15, 22, 2), (23, 25, 4), (26, 29, 4)):
            check(22, lo, hi, parts)
        print('No attachment gives a total price below 681 bits.', flush=True)
