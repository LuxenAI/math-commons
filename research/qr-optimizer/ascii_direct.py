"""Complete direct-exit prices with ASCII and a join cap. See ASCII_DIRECT.md."""
from collections import defaultdict
from math import inf
from pathlib import Path
from subprocess import run

from cuts import factors, proofs
from direct16 import exits, OPENINGS
from emit import render, stream
from larger import TMP, tables
from mappings import CODECS, SHARED, units
from nojoin38 import DOT, distances, inventory, word
from optimize import HEADER, band_of, certify, solve
from projection import floor
from rotated38 import ROTATED, rotations

# Rows are count-width bands. The last column permits unlimited joins.
PRICES = ((433, 425, 398, 390, 390, 390, 369, 361),
          (475, 467, 434, 426, 426, 410, 389, 381),
          (477, 469, 440, 432, 432, 414, 393, 385))
FIXED = tuple(13+12+h for h in HEADER[4])
RESERVE = tuple(FIXED[b]+24+HEADER[13][b]+HEADER[8][b]+13 for b in range(3))
ROOM = tuple(max(row[k]-r for r, row in zip(RESERVE, PRICES)) for k in range(8))


def fee(a):
    # A low letter must eventually be consumed in a non-ASCII base
    # word. No such letter is a digit. Relax all to letters A through Z.
    return min(8*a, 13+(11*a+1)//2)


def suffixes():
    assert RESERVE == (102, 114, 118)
    assert ROOM == (361, 353, 322, 314, 314, 296, 275, 267)
    _, rules = inventory()
    shared, by_last = defaultdict(list), defaultdict(list)
    for c, y in SHARED.items():
        for x in sorted(set(units(c).values())):
            assert min(x) >= 64
            shared[y].append(word(c, x, y))
    allows = distances(rules)
    front = {}
    for r in rules:
        assert min(r.x) >= 64
        by_last[r.y].append(r)
        if len(r.x) > 1 and r.x.endswith(r.y):
            front[r.x[:-1], r.v, r.d, 0] = 0
    best = dict(front)
    costs = defaultdict(lambda: [inf]*8)

    def shared_tail(q, v, u, bits, a):
        if 0xa4 not in q:
            return
        for z, n in rotations(q, inf):
            # The dot's A4 and at least one other byte are present.
            for x, y, w, _ in shared.get(z[-2:], ()):
                used = min(7, u+bool(v & w))
                value = bits+fee(a+n)
                if value > ROOM[used]:
                    continue
                t = x+z[:-2]
                if y == DOT:
                    for k in range(used, 8):
                        costs[t][k] = min(costs[t][k], value)
                # The marked dot may precede another dot.
                shared_tail(t, v & w or w, used, bits+13, a+n)

    for m in range(1, ROOM[0]//8+1):
        nxt = {}
        for (q, v, d, a), u in front.items():
            if d == 3:
                shared_tail(q, v, u, 8*m, a)
            for z, n in rotations(q, inf):
                for r in by_last.get(z[-1:], ()):
                    paid = d+r.d
                    if paid > 3:
                        continue
                    used = min(7, u+bool(v & r.v))
                    room = (ROOM[used]-fee(a+n))//8-m-1
                    if room < 0:
                        continue
                    t = r.x+z[:-1]
                    key = t, v & r.v or r.v, paid, a+n
                    if used < best.get(key, inf) and allows(t, 3-paid, room):
                        nxt[key] = best[key] = used
        front = nxt
    assert not front and (len(best), len(costs)) == (331596, 528)
    print('Inverse keys', len(best), 'pre-dot queues', len(costs), flush=True)
    for q, row in [('b77da7', [128]+[120]*7),
                   ('b78ba7', [inf, inf, 128]+[120]*5),
                   ('b7a1', [inf]*6+[210, 202])]:
        print('Prior', q, costs[bytes.fromhex(q)], flush=True)
        assert costs[bytes.fromhex(q)] == row
    return costs


def lower():
    costs = suffixes()
    TMP.mkdir(exist_ok=True)
    transitions, exe = TMP/'ascii-direct-words.txt', TMP/'ascii-direct'
    tables(transitions)
    run(['g++', '-std=c++20', '-O3', '-Wall', '-Wextra', 'direct16.cpp', '-o', exe],
        check=True)
    for b, bound in enumerate((268, 302, 304)):
        target = TMP/f'ascii-direct-{b}.txt'
        with target.open('w') as out:
            for q, row in sorted(costs.items()):
                p = bound+FIXED[b]+min(x-y for x, y in zip(row, PRICES[b]))
                assert isinstance(p, int) and p >= 0
                print(q.hex(), p, file=out)
        print('Width band', b, 'checking', PRICES[b], flush=True)
        with transitions.open('rb') as inp:
            run([exe, target, str(bound), str(len(costs))], stdin=inp, check=True)


def example(k, examples, higher):
    if k < 2:
        opening = ((29, 4, 'a1b1a7a2a1eca1af'), (15, 4, 'a7c0dda7c0c6a7'),
                   (28, 4, 'b77d'), (3, 4, 'a7'))
        body = ROTATED if k else ROTATED.replace('b1-c1', 'b1-c1 c1-c1')
        return opening, DOT, bytes.fromhex(''.join(t.split('-')[-1] for t in body.split()))
    if k == 5:
        opening = ((29, 13, 'a1b1a1c0'), (4, 4, 'a1a1b7'))
        return opening, bytes.fromhex('a1aea1a4a1aea1b1'), example(6, examples, False)[2]
    q = bytes.fromhex('b78ba7' if k <= 3 else 'b7a1')
    s, c = examples[q, k]
    opening = OPENINGS[q]
    if k <= 3 and higher:
        opening = ((26, 4, 'ce9ee6a88ac5a1'), (29, 13, 'bfb4a1bf'),
                   (6, 4, 'efb7'), (20, 8, '8ba7'))
    return opening, b''.join(r.y for r in s), b''.join(r.y for r in c)


def upper():
    out = Path('out/ascii-direct')
    out.mkdir(exist_ok=True, parents=True)
    _, examples = exits(False)
    for k in (0, 1, 2, 3, 5, 6, 7):
        variants = [(False, (0, 1, 2))] if k not in (2, 3) else [(False, (0,)), (True, (1, 2))]
        for higher, bands in variants:
            verify_input(out, k, examples, higher, bands)


def verify_input(out, k, examples, higher, bands):
    opening, s, c = example(k, examples, higher)
    pieces = tuple((p, m, bytes.fromhex(y)) for p, m, y in opening)
    pieces += ((30, 13, s), (22, 4, c))
    text = ''.join(y.decode('euc_kr' if p == 30 else CODECS[p]) for p, _, y in pieces)
    raw = b''.join(y for _, _, y in pieces)
    s = s[s.index(DOT):]
    ys = [s[j:j+2] for j in range(0, len(s), 2)]+[bytes([i]) for i in c]
    row, = {tuple(x for x, _ in a[-len(ys):]) for _, a in factors(text, raw, False)}
    q = b''.join(row)
    assert raw.endswith(q) and q.endswith(s+c)
    q = q[:-len(s+c)]
    mask = used = d = a = 0
    for ch, x, y in zip(text[-len(ys):], row, ys, strict=True):
        assert q and (q+y).startswith(x)
        q = (q+y)[len(x):]
        if ch.isascii():
            assert x == y
            a += 1
        else:
            r = word(ch, x, y)
            used += bool(mask & r.v)
            mask = mask & r.v or r.v
            if len(y) == 1:
                d += r.d
    assert not q and (used, d, a) == (k, 3, 5 if k < 2 else 0)
    print('Joins', k, 'ASCII', a, 'characters', len(text), 'bytes', len(raw))
    print(text, raw.hex(), flush=True)
    prices = tuple(p[k] for p in PRICES)
    for enabled in (False, True):
        plans = [solve(text, raw, b, enabled) for b in range(3)]
        bits = tuple(plan.bits for plan in plans)
        print('Expanded' if enabled else 'Base', bits, flush=True)
        if enabled:
            assert all(bits[b] == prices[b] for b in bands) and plans[0].segments == pieces
            assert tuple(floor(text, raw, b) for b in range(3)) == bits
            for b in bands:
                v, plan = (5, 10, 27)[b], plans[b]
                assert len(stream(v, plan.segments)) == plan.bits
                assert plan.segments[-2:] == pieces[-2:]
                (out/f'{k}-at-{v}-L.png').write_bytes(render(text, raw, 'L', v, plan.segments))
        else:
            assert bits == tuple(p['bits'] for p in proofs(text, raw, False))
    if k in (0, 1, 5) or higher:
        for level in 'LMQH':
            v, old, image = certify(text, raw, level, False)
            w, plan, png = certify(text, raw, level, True)
            assert w < v and plan.bits == solve(text, raw, band_of(w), True).bits
            print(level, old.bits, v, 'to', plan.bits, w, flush=True)
            (out/f'{k}-{level}-strict.png').write_bytes(image)
            (out/f'{k}-{level}-expanded.png').write_bytes(png)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    upper()
    lower()
