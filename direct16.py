"""A complete price bound through the marked S cell. See DIRECT16.md."""
from collections import defaultdict
from math import inf
from pathlib import Path
from subprocess import run

from cuts import factors, proofs
from projection import floor
from emit import stream
from entry_span import after_dot
from larger import TMP, tables
from mappings import CODECS
from nojoin38 import DOT, distances, inventory, word
from optimize import certify, solve

# Cap seven includes arbitrarily many joins.
PRICES = (398, 398, 398, 390, 390, 390, 369, 361)
OPENINGS = {
    bytes.fromhex('b78ba7'): (
        (29, 4, 'a1ae'), (15, 4, 'eae6bf'), (26, 4, 'c58b'),
        (29, 4, 'a7b7'), (20, 8, '8ba7')),
    bytes.fromhex('b7a1'): ((29, 13, 'a1b1a1c0'), (4, 4, 'b7a1'))}


def exits():
    shared, rules = inventory()
    allows = distances(rules)
    by_last = defaultdict(list)
    front = {}
    for r in rules:
        by_last[r.y[0]].append(r)
        if len(r.x) > 1 and r.x.endswith(r.y):
            front[r.x[:-1], r.v, r.d] = 0, (r,)
    best = {key: 0 for key in front}
    targets = defaultdict(lambda: [inf]*8)
    examples = {}
    for m in range(1, 38):
        nxt = {}
        for (q, v, d), (u, tail) in front.items():
            if d == 3:
                for z, path in after_dot(q, shared):
                    mask, used = v, u
                    for s in path[::-1]:
                        used += bool(mask & s.v)
                        mask = mask & s.v or s.v
                    assert z.endswith(DOT)
                    before = b'\xb7'+z[:-2]
                    value = 8*m+13*(len(path)-1)
                    for k in range(min(7, used), 8):
                        if value < targets[before][k]:
                            targets[before][k] = value
                            if before in OPENINGS:
                                examples[before, k] = path, tail
            if m == 37:
                continue
            for r in by_last[q[-1]]:
                paid = d+r.d
                if paid > 3:
                    continue
                used = min(7, u+bool(v & r.v))
                key = r.x+q[:-1], v & r.v or r.v, paid
                if used < best.get(key, inf) and allows(key[0], 3-paid, 36-m):
                    best[key] = used
                    nxt[key] = used, (r,)+tail
        front = nxt
    print('Inverse suffix keys', len(best), 'queues before dot', len(targets), flush=True)
    assert len(targets) == 314
    assert targets[bytes.fromhex('b78ba7')] == [inf, inf, 128, 120, 120, 120, 120, 120]
    assert targets[bytes.fromhex('b7a1')] == [inf]*6 + [210, 202]
    return targets, examples


def prefix(targets):
    table = TMP/'direct16-targets.txt'
    with table.open('w') as out:
        for q, costs in sorted(targets.items()):
            penalty = min(c+270-p for c, p in zip(costs, PRICES))
            assert isinstance(penalty, int) and penalty >= 0
            print(q.hex(), penalty, file=out)
    transitions = TMP/'direct16-words.txt'
    tables(transitions)
    exe = TMP/'direct16'
    run(['g++', '-std=c++20', '-O2', '-Wall', '-Wextra', 'direct16.cpp', '-o', exe],
        check=True)
    with transitions.open('rb') as inp:
        run([exe, table], stdin=inp, check=True)


def witness(q, path, tail, joins):
    pieces = tuple((p, m, bytes.fromhex(y)) for p, m, y in OPENINGS[q])
    pieces += ((30, 13, b''.join(r.y for r in path)),
               (22, 4, b''.join(r.y for r in tail)))
    text = ''.join(y.decode('euc_kr' if p == 30 else CODECS[p]) for p, _, y in pieces)
    raw = b''.join(y for _, _, y in pieces)
    suffix = path+tail
    assert {tuple(x for x, _ in line[-len(suffix):])
            for _, line in factors(text, raw, False)} == {tuple(r.x for r in suffix)}
    old = b''.join(r.x for r in suffix)
    assert raw.endswith(old) and old == q+b''.join(r.y for r in suffix)
    used = mask = 0
    for r in suffix:
        assert q and (q+r.y).startswith(r.x)
        q = (q+r.y)[len(r.x):]
        used += bool(mask & r.v)
        mask = mask & r.v or r.v
    assert not q and sum(s.d for s in suffix) == 3 and used == joins
    price = PRICES[joins]
    assert len(stream(1, pieces)) == price
    strict = tuple(solve(text, raw, n, False).bits for n in range(3))
    expanded = tuple(solve(text, raw, n, True).bits for n in range(3))
    assert strict == tuple(row['bits'] for row in proofs(text, raw, False))
    assert expanded == tuple(row['bits'] for row in proofs(text, raw, True))
    assert floor(text, raw, 0) == expanded[0] == price
    print('Joins', joins, 'C words', len(tail), 'strict', strict, 'expanded', expanded)
    print('Text', text)
    print('Raw', raw.hex())
    out = Path('out/direct16')
    out.mkdir(exist_ok=True, parents=True)
    for level in ('LMQH' if joins in (2, 7) else 'Q'):
        v, base, png = certify(text, raw, level, False)
        w, plan, picture = certify(text, raw, level, True)
        assert base.bits == strict[0] and plan.bits == price and w < v
        assert plan.segments == pieces
        (out/f'{price}-{level}-strict.png').write_bytes(png)
        (out/f'{price}-{level}-expanded.png').write_bytes(picture)
        print('Verified', level, v, 'to', w, flush=True)


def control():
    # Check both 374-bit equality cases on page 29 from BSC_PRICE.md.
    start = bytes.fromhex('a1b1a7a2bfb2d5e9a7b7a8a6a7b7a1a7a6a7a1a4a1a7')
    for b in ('88', 'a4'):
        tail = bytes.fromhex('b2c0'+b+'a1d0d088a1d0a3a1d3b1c1d19f')
        text = start[:18].decode('gb2312')+start[18:].decode('euc_kr')+tail.decode('cp1251')
        [(guess, chain)] = factors(text, start+tail, False)
        assert not guess and solve(text, start+tail, 0, True).bits == 374
        assert sum(word(c, x, bytes([y])).d for c, (x, _), y in
                   zip(text[-16:], chain[-16:], tail)) == 6
    print('Both 374-bit controls spend six d in C')


def verify():
    TMP.mkdir(exist_ok=True)
    targets, examples = exits()
    prefix(targets)
    for joins in (2, 3, 6, 7):
        q = bytes.fromhex('b78ba7' if joins <= 3 else 'b7a1')
        witness(q, *examples[q, joins], joins)
    control()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
