"""The direct exit with ASCII rotations. See ROTATED38.md."""
from collections import defaultdict
from math import inf
from pathlib import Path

from cuts import proofs
from projection import floor
from emit import render, stream
from mappings import CODECS, SHARED, units
from nojoin38 import DOT, distances, inventory, word
from optimize import capacity, certify


def rotations(q, room):
    # Before the next inverse non-ASCII step, undo any available ASCII
    # rotations. One full turn would reproduce the same queue.
    yield q, 0
    for n in range(1, min(room+1, len(q))):
        if q[-1] >= 128:
            return
        q = q[-1:]+q[:-1]
        yield q, n


def shortest(shared, rules, allows, joins, ascii_cap, limit):
    def accepts(q, v, u, a):
        if 0xa4 not in q:
            return False
        for z, j in rotations(q, ascii_cap-a):
            for x, y, w, _ in shared.get(z[-2:], ()):
                used = u+bool(v & w)
                if used <= joins and (y == DOT or accepts(x+z[:-2], v & w or w, used, a+j)):
                    return True
        return False

    by_last, front = defaultdict(list), set()
    for r in rules:
        by_last[r.y[0]].append(r)
        if len(r.x) > 1 and r.x.endswith(r.y):
            front.add((r.x[:-1], r.v, r.d, 0, 0))
    seen = front.copy()
    for count in range(1, limit+1):
        if any(d == 3 and accepts(q, v, u, a) for q, v, d, u, a in front):
            print('ASCII cap', ascii_cap, 'join cap', joins,
                  'first C count', count, 'states', len(seen), flush=True)
            return count
        nxt = set()
        for q, v, d, u, a in front:
            for z, j in rotations(q, ascii_cap-a):
                for r in by_last[z[-1]]:
                    used = u+bool(v & r.v)
                    if d+r.d > 3 or used > joins:
                        continue
                    t = r.x+z[:-1]
                    key = t, v & r.v or r.v, d+r.d, used, a+j
                    if key not in seen and allows(t, 3-d-r.d, limit-count-1):
                        seen.add(key)
                        nxt.add(key)
        front = nxt
    print('No accepting suffix through', limit, 'states', len(seen))
    return inf


# Columns give first a base word and then the expanded word and page.
ASCII = [
    ('a1', 'a1a5', 28), ('a5', 'c4a8', 26), ('c4', 'a7a5', 29),
    ('a8a7', 'b6b9', 29), ('a5', 'c0', 15), ('b6', 'c6', 22),
    ('b9', 'fd', 11), ('c0c6', 'b77d', 28), ('fd', 'a7', 21)]
FOUR = [
    ('a1', 'a1b1', 29), ('b1', 'a1c0', 29), ('a1', 'a1ae', 29),
    ('c0', 'a1', 4), ('a1', 'b7', 6), ('aea1', 'eda7', 29)]
ROTATED = ('7d a7a1-c0 a4-a4 7d c0-d0 a4-88 7d d088-a3 7d a3-81 '
           '7d 817d-b1 b1-c1 c1-d1 d19f-9f')
HIGH = 'ed-fd a7a1-c0 a4-88 fd-fd c0-d0 88-88 fd-a7 d088-a3 a7a3-c2 c2bb-bb'


def pack(pieces, page, mode, data):
    if pieces and pieces[-1][:2] == (page, mode):
        data = pieces.pop()[2]+data
    pieces.append((page, mode, data))


def witness(name, opening, body, q0, target):
    text, raw = '', b''
    base, expanded = [], []

    def add(x, y, page):
        nonlocal text, raw
        c = y.decode('euc_kr' if page == 30 else CODECS[page])
        assert len(c) == 1
        options = units(c) if not c.isascii() else {22: y}
        assert (SHARED[c] if page == 30 else options[page]) == y
        e = min(j for j, z in options.items() if z == x)
        pack(base, e, 4, x)
        pack(expanded, page, 13 if page == 30 else 4, y)
        text += c
        raw += x
        return c

    for a, b, p in opening:
        add(bytes.fromhex(a), bytes.fromhex(b), p)
    q = bytes.fromhex(q0)
    assert b''.join(z for _, _, z in expanded) == raw+q
    used = paid = mask = letters = ascii_count = kanji = 0
    for i, token in enumerate(('b7-a1a4 '+body).split()):
        parts = token.split('-')
        x, y = bytes.fromhex(parts[0]), bytes.fromhex(parts[-1])
        c = add(x, y, 22 if i else 30)
        assert q and (q+y).startswith(x)
        q = (q+y)[len(x):]
        if c.isascii():
            ascii_count += 1
            assert x == y
        else:
            r = word(c, x, y)
            paid += r.d
            kanji += len(x) == 2 and bool(r.v & (1 << 20))
            used += bool(mask & r.v)
            mask = mask & r.v or r.v
            letters += i > 0
    assert not q and (paid, used, letters, ascii_count, kanji) == target
    print(name, 'd, joins, C words, ASCII, eligible Kanji', target)
    print('Text', text, 'payload', raw.hex())
    for kind, pieces, enabled in [('base', base, False), ('expanded', expanded, True)]:
        assert b''.join(z for _, _, z in pieces) == raw
        v = next(v for v in range(1, 41) if len(stream(v, pieces)) <= capacity(v, 'M'))
        image = render(text, raw, 'M', v, pieces)
        Path(f'out/rotated-{name}-{kind}.png').write_bytes(image)
        opt_v, plan, best = certify(text, raw, 'M', enabled)
        Path(f'out/rotated-{name}-{kind}-minimum.png').write_bytes(best)
        expected = {'five-zero': ((6, 757), (4, 497)), 'five-one': ((6, 701), (4, 489)),
                    'four-d': ((5, 560), (3, 292))}
        assert (opt_v, plan.bits) == expected[name][enabled]
        assert next(proofs(text, raw, enabled))['bits'] == plan.bits
        if enabled:
            assert floor(text, raw, 0) == plan.bits
        print(kind, 'M bits and version, shown', len(stream(v, pieces)), v,
              'minimum', plan.bits, opt_v, flush=True)


def verify():
    shared, rules = inventory()
    allows = distances(rules)
    for joins, minimum in [(0,38), (1,37), (2,16), (inf,15)]:
        assert shortest(shared, rules, allows, joins, 4, minimum) == minimum
    # For the fifth rotation, permit every possible inverse rotation even
    # if there are more than five in total.
    assert shortest(shared, rules, allows, 0, inf, 11) == 11
    # Restrict C only. The distance filter still allows every C rule.
    no_k = [r for r in rules if not (len(r.x) == 2 and r.v & (1 << 20))]
    print('No eligible base Kanji in C')
    assert shortest(shared, no_k, allows, 4, inf, 86) == inf
    assert shortest(shared, no_k, allows, 5, inf, 23) == 23
    assert shortest(shared, no_k, allows, inf, inf, 22) == 22
    Path('out').mkdir(exist_ok=True)
    witness('five-zero', ASCII, ROTATED.replace('b1-c1', 'b1-c1 c1-c1'),
            'b77da7', (3, 0, 11, 5, 1))
    witness('five-one', ASCII, ROTATED, 'b77da7', (3, 1, 10, 5, 1))
    witness('four-d', FOUR, HIGH, 'b7eda7', (4, 0, 10, 0, 0))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
