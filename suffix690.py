"""Free the first three segments of the 701-bit suffix control. See SUFFIX690.md."""
from collections import defaultdict
from functools import cache
from pathlib import Path

from cuts import proofs, words
from emit import stream
from mappings import HANZI, ONE, SHARED, units
from optimize import band_of, capacity, certify, solve
from suffix701 import ENDING, check_data, label, moves, tail_price

TEXT = ''.join(text for _, _, text, _ in ENDING[1:])
RAW = b''.join(bytes.fromhex(data) for _, _, _, data in ENDING[1:])
OUT = Path('out/suffix690')
LIMIT = 689
EXAMPLES = (
    (4, '啊”北±±”馈崩”崩§崩∫崩÷崩”±馈薄览§', 'ĄĄŔ§ˇĄĄ§ˇ'),
    (6, '”北±±”馈崩”崩§崩∫崩÷崩”±馈薄览§ˇ', 'ĀĄĄėˇĄĄ§ˇ'),
)


def endings():
    assert (len(TEXT), len(RAW)) == (26, 30)
    text, payload = ENDING[2][2], bytes.fromhex(ENDING[2][3])
    assert len(text) == len(payload) == 22
    assert all(min(y) >= 0xa1 and len(y) == 2 for y in SHARED.values())
    children = defaultdict(list)
    for c, y in SHARED.items():
        for x, labels in words(c, False, 0).items():
            if min(x) < 0xa0:
                continue
            children[y].append((x, label(x, labels), c == '·'))
    for guess in (3, 26, 0):
        layer = [(b'', ())]
        for c in reversed(text):
            nxt = []
            for tail, path in layer:
                for x, labels in words(c, False, guess).items():
                    data = x + tail
                    if not (payload.endswith(data) or data.endswith(payload)):
                        continue
                    if any(v < 0xa0 for v in data[:-len(payload)]):
                        continue
                    nxt.append((data, ((x, labels),)+path))
            layer = nxt
        if guess:
            assert not layer
    assert len(layer) == 73
    current = []
    for data, path in layer:
        assert data.endswith(payload)
        q = data[:-len(payload)]
        steps = tuple(label(x, labels) for x, labels in path)
        if not q:
            assert tail_price(steps, 0)[0] == 21
            assert 4*(LIMIT - 104) - 12*2 - 24*21 < 1857
            continue
        current.append((q, steps, False))
    paths = defaultdict(list)
    stats = []
    for s in range(1, 6):
        nxt = []
        for q, steps, hit in current:
            assert len(q) >= 2
            for x, row, dot in children[q[-2:]]:
                r = x + q[:-2]
                new = (row,) + steps
                if hit or dot:
                    assert 3 <= len(r) <= 6
                    assert not any(m & (1 << 20) for m, _, _ in new)
                    joins, penalty = tail_price(new, 0)
                    assert joins >= 3 and penalty >= 20
                    paths[r].append((s, new))
                nxt.append((r, new, hit or dot))
        stats.append((len(nxt),sum(hit for q, steps, hit in nxt)))
        current = nxt
    print('C histories and S layers', len(layer), stats, flush=True)
    assert not current
    assert stats == [(72, 0), (16, 16), (24, 24), (24, 24), (0, 0)]
    assert len(paths) == 64
    return paths


def page_index(page, paths, depth):
    """The reverse sets ignore prices, joins and strict assignment masks."""
    by_x, by_y = defaultdict(list), defaultdict(set)
    for c, assignments in ONE.items():
        if ord(c) < 128 or page not in assignments:
            continue
        y = assignments[page]
        assert len(y) == 1 and y[0] >= 0xa0
        for x, labels in words(c, False, 0).items():
            if min(x) < 0xa0:
                continue
            mask, cost, h = label(x, labels)
            assert len(x) <= 2 and not mask & (1 << 20)
            by_x[x].append((y, mask, cost, h))
            by_y[y].add(x)
    inverse = [set(paths)]
    for _ in range(depth):
        inverse.append({x+q[:-1] for q in inverse[-1] for x in by_y[q[-1:]]})
    return inverse, by_x


def budgets(limit):
    # j counts joins beyond the three guaranteed in the ending.
    for h in range(2, (limit - 280 - 8)//13 + 1):
        for s in (2, 3, 4):
            g = h - s
            if g <= 0:
                continue
            for b in range(1, (limit - 280 - 13*h)//8 + 1):
                copy = 704 + 40*h + 32*b - 24*3
                for j in range((copy - 1857)//24 + 1):
                    for k in range(min(g, (copy - 24*j - 1857)//3) + 1):
                        runs = h + b + 22 - 3 - j
                        room = 2192 - 8*(22 + 2*h + b) - 32*runs + 5*h + 4*k - 20
                        if room >= 0:
                            yield g, b, j, k, room, s


def thresholds(rows):
    """Permit a prefix whenever any relaxed completion can pay its charge."""
    before, after = defaultdict(lambda: -1), defaultdict(lambda: -1)
    for g, b, j, k, room, _ in rows:
        for joins in range(j+1):
            key = g, b, joins, k
            after[key] = max(after[key], room)
            for i in range(g+1):
                r = g - i
                for seen in range(max(0, k-r), min(k, i)+1):
                    for n in range(max(0, 3-r), min(i, 6+b+r)+1):
                        key = i, joins, seen, n
                        before[key] = max(before[key], room)
    return before, after


def exclude():
    check_data()
    for c in HANZI:
        for x, labels in words(c, False, 0).items():
            mask, _, _ = label(x, labels)
            assert not mask & (1 << 20) or (20, 8) in labels
    extend = moves()
    paths = endings()
    depth = 9
    index = {p: page_index(p, paths, depth) for p in (4, 6)}
    rows = list(budgets(LIMIT))
    before, after = thresholds(rows)
    lengths = defaultdict(set)
    for g, b, _, _, _, _ in rows:
        lengths[g].add(b)
    print('Ending queues', len(paths), 'count profiles', len(rows),
          'length pairs', sum(map(len, lengths.values())))
    print('Nine-step inverse queues', *(len(row[0][-1]) for row in index.values()))

    @cache
    def fixed(q, mask):
        return [(s, *tail_price(steps, mask)) for s, steps in paths[q]]

    visits = 0
    matches = 0

    def walk(q, mask, joins, k, cost, last, left):
        nonlocal visits, matches
        if left == 0:
            if q not in paths:
                return
            matches += 1
            for n, extra, penalty in fixed(q, mask):
                h = g + n
                if 280 + 13*h + 8*b > LIMIT:
                    continue
                runs = h + b + 22 - joins - extra
                body = 8*(22 + 2*h + b)
                x = body + 24*runs - 3*k
                z = body + 32*runs - 5*h - 4*k + cost + penalty
                if x >= 1857 and z <= 2192:
                    raise AssertionError((g, b, page, n, q.hex(), x, z))
            return
        if not 3 <= len(q) <= 6 + left:
            return
        if left <= depth and q not in inverse[left]:
            return
        visits += 1
        for i in (1, 2):
            for y, m, change, h in by_x.get(q[:i], ()):
                a = mask & m
                j = joins + bool(a)
                value = cost + change + 2*(last and h)
                if value <= after.get((g, b, j, k), -1):
                    walk(q[i:]+y, a or m, j, k, value, h, left-1)

    layer = {(b'', 0, 0, 0, False): 0}
    peak = 0
    for g in range(1, max(lengths)+1):
        nxt = {}
        for (q, mask, joins, k, last), cost in layer.items():
            for r, m, change, h in extend(q):
                a = mask & m
                j = joins + bool(a)
                seen = k + (change == -4)
                value = cost + max(0, change) + 2*(last and h)
                if value > before.get((g, j, seen, len(r)), -1):
                    continue
                key = r, a or m, j, seen, h
                if value < nxt.get(key, 10**9):
                    nxt[key] = value
        layer = nxt
        peak = max(peak, len(layer))
        for b in sorted(lengths[g]):
            for page, (inverse, by_x) in index.items():
                for (q, mask, j, k, last), cost in layer.items():
                    if cost <= after.get((g, b, j, k), -1):
                        walk(q, mask, j, k, cost, last, b)
    assert matches == 7
    print('Peak Hanzi states', peak, 'Byte visits', visits, 'ending matches', matches)


def verify():
    exclude()
    for page, g, a in EXAMPLES:
        assert (len(g), len(a)) == (22, 9)
        text = g + a + TEXT
        run1 = b''.join(HANZI[c] for c in g)
        run2 = b''.join(units(c)[page] for c in a)
        raw = run1 + run2 + RAW
        assert (len(text), len(raw)) == (57, 83)
        runs = ((29, 13, run1), (page, 4, run2)) + tuple(
            (p, m, bytes.fromhex(s)) for p, m, _, s in ENDING[1:])
        assert len(stream(1, runs)) == 332 + 13*len(g) + 8*len(a) == LIMIT+1
        for use, prices, version in ((False, (1857, 2185, 2213), 10),
                                     (True, (690, 710, 714), 5)):
            assert tuple(solve(text, raw, w, use).bits for w in range(3)) == prices
            assert tuple(c['bits'] for c in proofs(text, raw, use)) == prices
            v, plan, image = certify(text, raw, 'L', use)
            assert v == version and plan.bits == prices[band_of(v)]
            assert all(prices[band_of(i)] > capacity(i, 'L') for i in range(1, v))
            assert not use or runs == plan.segments
            name = 'expanded' if use else 'strict'
            folder = OUT / str(page)
            folder.mkdir(parents=True, exist_ok=True)
            (folder/(name+'.png')).write_bytes(image)
            (folder/(name+'.txt')).write_text(text+'\n'+raw.hex()+'\n'+''.join(
                f'{p} {m} {x.hex()}\n' for p, m, x in plan.segments))
            print('Page', page, name, prices, v, 'L both readers')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
